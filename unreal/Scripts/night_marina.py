"""335. night_marina (prefix nl335x_, folder City/Night/Marina).

Job (unreal/Jobs/SWARM.md, table row 335): "Night lights for the marina and bay front: string lights
over patios, uplit palms and trees, lit pool edges, lanterns, warm window glow on hangout spots".
Section "Wonders and night lights (327-338)": festoon strings between posts or buildings over patios
and terraces, uplights at the foot of palms and trees, lit edges on pools and water features, lanterns
on paths, and a warm emissive glow on windows of bars and restaurants that read flat at night. Lights
cast no shadows, and at most 150 real light actors; the rest is emissive.

Where (runtime-checked, nothing built blind): the marina (job 29 city_marina.py, prefix marx_: fixed
landing x 6510..7200 y 5700..8200 deck top -3690; floating walkway x 7202..16202 y 7800..8200 deck top
-3705; six finger piers y 8202..10000; fuel dock x 16204..17404 y 7600..8400; superyacht quay
x 6750..17248 y 11400..11800) and its hangout layer (job 270 hang_marina.py, prefix hmrx_: the SUNSET
DECK pontoon x 17406..19606 y 7520..8480 deck top -3705, the landing lounge strip, the promenade patio
stretches on the west deck x 5600..6440 y -7950..4950 and north deck y 5600..6440, paving top -3698.6,
and the north-pad harbour-walk patios x 8500..9000 y 26600..37200, walk top -3723). Every candidate
spot is traced to its known deck level (within 60 cm) and clearance-checked before anything is placed;
anything else is skipped and logged.

What it builds (all additive; never touches another job's actors):
- lit deck-edge strips (warm emissive) along the walkway, finger, fuel-dock, quay, landing and sunset
  deck edges (the marina answer to "lit pool edges");
- bollard lanterns (dark post + emissive head + cap) along the landing, walkway, promenade seating
  strips and harbour walk; a real warm point light on every fourth bollard only;
- uplight pucks (small emissive lens discs) at deck level where the promenade/landing/quay planting
  and palms stand; emissive only;
- festoon strands (two slim posts + sagging wire + emissive bulbs) over the landing lounge, the sunset
  deck, two promenade patios and the harbour-walk patios; one real warm point light per strand;
- glow pylons (dark totem + warm emissive face) marking the gangway head, fuel dock, quay west end,
  sunset-deck entrance and promenade stretch ends; emissive only (no faces are added onto other
  jobs' walls, so nothing can sit coplanar with existing glass).

Real lights: about two dozen warm shadowless points (bollards + festoon middles), far under the 150
cap. Everything else glows from emissive materials. Engine shapes only (Cube/Cylinder/Sphere, 100 cm
at scale 1, centred); materials reused from the StreetLife/Storefronts/Bay kits on main, fallbacks
made here in /Game/City/Night/Marina.

Run in the live editor (PC session only): py "Scripts/night_marina.py"
Log: night_marina.txt next to this script. Safe to re-run: destroys every nl335x_* actor first.
Units are cm, z is up, +x toward the bay, +y north.
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "nl335x_"
FOLDER = "City/Night/Marina"
ASSETS = "/Game/City/Night/Marina"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LOG = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

LAND_Z = -3690.0    # city_marina fixed landing deck top
DECK_Z = -3705.0    # city_marina floating pontoon deck top (walkway, fingers, fuel, quay, sunset deck)
PROM_Z = -3698.6    # out_promenade paving top on the west/north decks
PAD_Z = -3723.0     # north-pad harbour-walk top
TRACE_TOL = 60.0    # traced ground must be within this of the expected deck, else skip
MAX_LIGHTS = 150    # hard cap from the night-lights section

L = []
CNT = {}
LIGHT_Q = []        # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[nl335x] " + str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ transforms + instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError("mesh for %s did not load" % label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                             new_class=unreal.InstancedStaticMeshComponent,
                                                             blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    for t in transforms:
        comp.add_instance(t)
    try:
        comp.set_editor_property("cast_shadow", bool(shadow))
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(label)
    a.set_folder_path(FOLDER + "/Parts")
    return a


class Batch:
    """Queues (part key -> mesh + material + transforms); flushes to one ISM actor per key."""

    def __init__(self):
        self.q = {}
        self.mesh_of = {}
        self.mat_of = {}

    def add(self, key, mesh, mat, t, shadow=True):
        if key in self.q and (self.mesh_of[key] != mesh or self.mat_of[key] != mat):
            raise ValueError("nl335x part %s mixes meshes/materials" % key)
        self.mesh_of[key] = mesh
        self.mat_of[key] = mat
        self.q.setdefault(key, []).append((t, shadow))

    def flush(self):
        actors, inst = 0, 0
        for key in sorted(self.q):
            with_shadow = [t for t, s in self.q[key] if s]
            no_shadow = [t for t, s in self.q[key] if not s]
            if with_shadow:
                ism_actor(P + key, self.mesh_of[key], self.mat_of[key], with_shadow, shadow=True)
                actors += 1
                inst += len(with_shadow)
            if no_shadow:
                ism_actor(P + key + "_glow", self.mesh_of[key], self.mat_of[key], no_shadow, shadow=False)
                actors += 1
                inst += len(no_shadow)
        self.q.clear()
        return actors, inst


# ------------------------------------------------------------------ materials
_pos = [0]


def _const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("constant", unreal.LinearColor(float(r), float(g), float(b), 1.0))
    return e


def _const(m, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("r", float(v))
    return e


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: instanced flag not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb[0], rgb[1], rgb[2]), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, rgb[0] * emit, rgb[1] * emit, rgb[2] * emit), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def reuse_or_make(key, path, fallback_name, rgb, rough, metal=0.0, emit=0.0):
    if path and unreal.EditorAssetLibrary.does_asset_exist(path):
        mat = unreal.load_asset(path)
        if mat is not None:
            MAT[key] = mat
            bump("materials_reused")
            return mat
    log("material %s: %s missing, making %s" % (key, path, fallback_name))
    MAT[key] = make_mat(fallback_name, rgb, rough, metal, emit)
    bump("materials_made")
    return MAT[key]


MAT = {}


def build_materials():
    reuse_or_make("bulb", "/Game/City/StreetLife/M_Lifex_BulbWarm",
                  "M_Nl335x_Bulb", (1.0, 0.78, 0.50), 0.4, 0.0, 12.0)
    reuse_or_make("uplens", "/Game/City/StreetLife/M_Lifex_UplightLens",
                  "M_Nl335x_Uplens", (1.0, 0.85, 0.65), 0.5, 0.0, 8.0)
    reuse_or_make("wire", "/Game/City/StreetLife/M_Lifex_Wire",
                  "M_Nl335x_Wire", (0.02, 0.02, 0.02), 0.5)
    reuse_or_make("black", "/Game/City/StreetLife/M_Lifex_Black",
                  "M_Nl335x_Black", (0.012, 0.012, 0.013), 0.4)
    reuse_or_make("steel", "/Game/Bay/M_Bay_Steel",
                  "M_Nl335x_Steel", (0.45, 0.46, 0.47), 0.4, 0.85)
    reuse_or_make("strip", "/Game/City/Storefronts/MI/MI_SF_WarmStrip",
                  "M_Nl335x_Strip", (1.0, 0.60, 0.28), 0.5, 0.0, 10.0)
    reuse_or_make("disc", "/Game/City/Storefronts/MI/MI_SF_WarmDisc",
                  "M_Nl335x_Disc", (1.0, 0.85, 0.65), 0.5, 0.0, 8.0)
    log("materials: %d reused, %d made" % (CNT.get("materials_reused", 0), CNT.get("materials_made", 0)))


# ------------------------------------------------------------------ spot checks
def deck_ok(clear, x, y, expect, what):
    """Traced ground at x, y, or None (logged) when it is missing or not the expected deck."""
    z = clear.ground(x, y, z_top=expect + 6000.0)
    if z is None:
        log("skip %s: no ground at (%.0f, %.0f)" % (what, x, y))
        return None
    if abs(z - expect) > TRACE_TOL:
        log("skip %s: ground %.0f, expected deck %.0f at (%.0f, %.0f)" % (what, z, expect, x, y))
        return None
    return z


# ------------------------------------------------------------------ builders (all sizes in cm, engine shapes centred)
def edge_strip(bt, clear, x0, x1, y0, y1, deck, tag):
    """Warm emissive deck-edge strip: 8 wide, 2 tall, base 0.5 over the deck (never coplanar)."""
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    z = deck_ok(clear, cx, cy, deck, "edge strip " + tag)
    if z is None:
        return False
    lx, ly = abs(x1 - x0), abs(y1 - y0)
    if not clear.is_clear(x0, x1, y0, y1, z, z + 8.0, margin=10.0, what="edge strip " + tag):
        return False
    yaw = 0.0 if lx >= ly else 90.0
    length = max(lx, ly)
    bt.add("edge", CUBE, MAT["strip"],
           xform(cx, cy, z + 1.5, yaw=yaw, sx=length / 100.0, sy=0.08, sz=0.02), shadow=False)
    clear.claim(x0, x1, y0, y1, z, z + 8.0)
    bump("edge_strips")
    return True


def bollard(bt, clear, x, y, deck, tag, with_light):
    """Lantern bollard: 90 cm dark post, emissive head + cap. A real light only when asked."""
    z = deck_ok(clear, x, y, deck, "bollard " + tag)
    if z is None:
        return False
    if not clear.is_clear(x - 12, x + 12, y - 12, y + 12, z, z + 110.0, what="bollard " + tag):
        return False
    bt.add("bol_post", CYL, MAT["black"],
           xform(x, y, z + 45.5, sx=0.12, sy=0.12, sz=0.90), shadow=True)
    bt.add("bol_head", CUBE, MAT["bulb"],
           xform(x, y, z + 97.0, sx=0.16, sy=0.16, sz=0.12), shadow=False)
    bt.add("bol_cap", CYL, MAT["black"],
           xform(x, y, z + 106.5, sx=0.20, sy=0.20, sz=0.06), shadow=True)
    if with_light:
        LIGHT_Q.append(("bol_%s" % tag, x, y, z + 110.0, 500.0, 900.0))
    clear.claim(x - 12, x + 12, y - 12, y + 12, z, z + 110.0)
    bump("bollards")
    return True


def uplight(bt, clear, x, y, deck, tag):
    """Uplight puck at a palm/planter foot: low dark rim + emissive lens. Emissive only."""
    z = deck_ok(clear, x, y, deck, "uplight " + tag)
    if z is None:
        return False
    if not clear.is_clear(x - 10, x + 10, y - 10, y + 10, z, z + 8.0, margin=5.0,
                           what="uplight " + tag):
        return False
    bt.add("up_rim", CYL, MAT["black"],
           xform(x, y, z + 2.0, sx=0.18, sy=0.18, sz=0.03), shadow=True)
    bt.add("up_lens", CYL, MAT["uplens"],
           xform(x, y, z + 4.5, sx=0.13, sy=0.13, sz=0.01), shadow=False)
    clear.claim(x - 10, x + 10, y - 10, y + 10, z, z + 8.0)
    bump("uplights")
    return True


def festoon(bt, clear, x0, y0, x1, y1, deck, tag):
    """Two 260 cm posts + a sagging wire with 7 emissive bulbs + one warm light in the middle."""
    z0 = deck_ok(clear, x0, y0, deck, "festoon post A " + tag)
    z1 = deck_ok(clear, x1, y1, deck, "festoon post B " + tag)
    if z0 is None or z1 is None:
        return False
    if abs(z0 - z1) > TRACE_TOL:
        log("skip festoon %s: deck steps %.0f between posts" % (tag, abs(z0 - z1)))
        return False
    z = min(z0, z1)
    top = z + 260.0
    span = math.hypot(x1 - x0, y1 - y0)
    if span < 300.0 or span > 2400.0:
        log("skip festoon %s: span %.0f out of range" % (tag, span))
        return False
    if not clear.is_clear(min(x0, x1) - 20, max(x0, x1) + 20, min(y0, y1) - 20, max(y0, y1) + 20,
                           z, top + 10.0, what="festoon " + tag):
        return False
    for px, py in ((x0, y0), (x1, y1)):
        bt.add("fest_post", CYL, MAT["black"],
               xform(px, py, z + 130.5, sx=0.05, sy=0.05, sz=2.60), shadow=True)
        bt.add("fest_cap", SPHERE, MAT["steel"],
               xform(px, py, top + 1.5, sx=0.06, sy=0.06, sz=0.06), shadow=True)
    # wire points: both post tops plus the bulb points (sagging catenary between)
    pts = [(x0, y0, top)]
    n = 7
    for i in range(1, n + 1):
        f = i / (n + 1.0)
        sag = 45.0 * 4.0 * f * (1.0 - f)
        pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, top - sag))
        bt.add("fest_bulb", SPHERE, MAT["bulb"],
               xform(pts[-1][0], pts[-1][1], pts[-1][2], sx=0.06, sy=0.06, sz=0.06), shadow=False)
    pts.append((x1, y1, top))
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        mx, my, mz = (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0
        seg = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        if seg < 1.0:
            continue
        yaw = math.degrees(math.atan2(by - ay, bx - ax))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, (bz - az) / seg))))
        bt.add("fest_wire", CYL, MAT["wire"],
               xform(mx, my, mz, yaw=yaw, sx=0.012, sy=0.012, sz=seg / 100.0,
                     pitch=pitch), shadow=False)
    LIGHT_Q.append(("fest_%s" % tag, (x0 + x1) / 2.0, (y0 + y1) / 2.0, top - 30.0, 650.0, 1200.0))
    clear.claim(min(x0, x1) - 20, max(x0, x1) + 20, min(y0, y1) - 20, max(y0, y1) + 20, z, top + 10.0)
    bump("festoons")
    return True


def pylon(bt, clear, x, y, deck, yaw, tag):
    """Glow pylon: 220 cm dark totem with a warm emissive face toward the walkway. Emissive only."""
    z = deck_ok(clear, x, y, deck, "pylon " + tag)
    if z is None:
        return False
    if not clear.is_clear(x - 25, x + 25, y - 25, y + 25, z, z + 230.0, what="pylon " + tag):
        return False
    bt.add("py_body", CUBE, MAT["black"],
           xform(x, y, z + 110.5, yaw=yaw, sx=0.30, sy=0.30, sz=2.20), shadow=True)
    r = math.radians(yaw)
    fx, fy = x + math.cos(r) * 16.0, y + math.sin(r) * 16.0
    bt.add("py_face", CUBE, MAT["disc"],
           xform(fx, fy, z + 150.0, yaw=yaw, sx=0.02, sy=0.24, sz=0.90), shadow=False)
    bt.add("py_cap", CUBE, MAT["strip"],
           xform(x, y, z + 223.0, yaw=yaw, sx=0.32, sy=0.32, sz=0.04), shadow=False)
    clear.claim(x - 25, x + 25, y - 25, y + 25, z, z + 230.0)
    bump("pylons")
    return True


def spawn_lights():
    n = 0
    if len(LIGHT_Q) > MAX_LIGHTS:
        log("WARNING: %d lights queued, capping at %d (rest stay emissive-only)"
            % (len(LIGHT_Q), MAX_LIGHTS))
        del LIGHT_Q[MAX_LIGHTS:]
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as ex:  # noqa: BLE001
            log("light %s not made: %s" % (label, ex))
    bump("lights", n)
    log("real point lights: %d (cap %d), all warm 2700K, no shadows" % (n, MAX_LIGHTS))


# ------------------------------------------------------------------ sites
def build_marina_edges(bt, clear):
    # walkway south edge: six ~15 m segment strips, inset off the open edge
    for i in range(6):
        x0 = 7202.0 + i * 1500.0 + 20.0
        x1 = 7202.0 + (i + 1) * 1500.0 - 20.0
        if x1 > 16202.0:
            x1 = 16202.0 - 20.0
        edge_strip(bt, clear, x0, x1, 7826.0, 7834.0, DECK_Z, "walk_s%d" % i)
    # finger piers: one strip along each finger's east edge
    for i, fx in enumerate((7800.0, 9300.0, 10800.0, 12300.0, 13800.0, 15300.0)):
        edge_strip(bt, clear, fx + 63.0, fx + 71.0, 8220.0, 9980.0, DECK_Z, "finger_e%d" % i)
    # fuel dock: north + east edges
    edge_strip(bt, clear, 16224.0, 17384.0, 8326.0, 8334.0, DECK_Z, "fuel_n")
    edge_strip(bt, clear, 17326.0, 17334.0, 7620.0, 8380.0, DECK_Z, "fuel_e")
    # superyacht quay south (berthing) edge, per 15 m segment
    for i in range(7):
        x0 = 6750.0 + i * 1499.0 + 20.0
        x1 = 6750.0 + (i + 1) * 1499.0 - 20.0
        if x1 > 17248.0:
            x1 = 17248.0 - 20.0
        edge_strip(bt, clear, x0, x1, 11426.0, 11434.0, DECK_Z, "quay_s%d" % i)
    # landing east edge + sunset deck south/north/east edges
    edge_strip(bt, clear, 7126.0, 7134.0, 5800.0, 8100.0, LAND_Z, "landing_e")
    edge_strip(bt, clear, 17426.0, 19586.0, 7546.0, 7554.0, DECK_Z, "sunset_s")
    edge_strip(bt, clear, 17426.0, 19586.0, 8454.0, 8462.0, DECK_Z, "sunset_n")
    edge_strip(bt, clear, 19526.0, 19534.0, 7560.0, 8450.0, DECK_Z, "sunset_e")


def build_bollards(bt, clear):
    spots = []  # (x, y, deck, tag)
    # landing lounge strip + walkway north edge every ~30 m
    for i, y in enumerate((5900.0, 6300.0, 6700.0, 7100.0, 7500.0, 7900.0)):
        spots.append((6700.0, y, LAND_Z, "landing%d" % i))
    for i in range(10):
        spots.append((7500.0 + i * 950.0, 8120.0, DECK_Z, "walk%d" % i))
    # fuel dock corners + quay west end + sunset deck entrance
    spots += [(16260.0, 7660.0, DECK_Z, "fuel0"), (17340.0, 8340.0, DECK_Z, "fuel1"),
              (6820.0, 11470.0, DECK_Z, "quay0"), (10000.0, 11730.0, DECK_Z, "quay1"),
              (17480.0, 7600.0, DECK_Z, "sunset0"), (19530.0, 8400.0, DECK_Z, "sunset1")]
    # promenade west deck: club/patio strip x 5650..6100 (the paved walkway x 6100..6440
    # stays completely clear). Bollards on the strip's west edge, uplights on its east edge.
    for i, y in enumerate((-7400.0, -5900.0, -3600.0, -2800.0, -800.0, 0.0, 800.0, 3000.0, 4600.0)):
        spots.append((5680.0, y, PROM_Z, "promw%d" % i))
    for i, x in enumerate((5200.0, 4300.0, 3400.0, 2500.0, 1600.0, 700.0)):
        spots.append((x, 6180.0, PROM_Z, "promn%d" % i))
    # harbour walk east side every ~90 m (patio strip x 8500..9000, lane x 8500..8800 kept clear)
    for i in range(12):
        spots.append((8920.0, 26700.0 + i * 950.0, PAD_Z, "harb%d" % i))
    for i, (x, y, deck, tag) in enumerate(spots):
        bollard(bt, clear, x, y, deck, tag, with_light=(i % 4 == 0))


def build_uplights(bt, clear):
    spots = []
    # promenade palm/planter line: east edge of the club strip, off the walkway
    for y in (-7700.0, -7000.0, -6300.0, -5600.0, -3800.0, -3100.0, -2400.0, -1700.0,
              -1000.0, -300.0, 400.0, 1100.0, 2600.0, 3300.0, 4000.0, 4700.0):
        spots.append((6050.0, y, PROM_Z, "promw%d" % int(y)))
    for x in (5400.0, 4700.0, 4000.0, 3300.0, 2600.0, 1900.0, 1200.0, 500.0):
        spots.append((x, 6300.0, PROM_Z, "promn%d" % int(x)))
    # landing corners + quay west end + harbour walk planters
    spots += [(6580.0, 5800.0, LAND_Z, "landing0"), (6580.0, 8100.0, LAND_Z, "landing1"),
              (7100.0, 5800.0, LAND_Z, "landing2"),
              (6820.0, 11540.0, DECK_Z, "quay0"),
              (17500.0, 7620.0, DECK_Z, "sunset0")]
    for i in range(6):
        spots.append((8880.0, 27000.0 + i * 1900.0, PAD_Z, "harb%d" % i))
    for x, y, deck, tag in spots:
        uplight(bt, clear, x, y, deck, tag)


def build_festoons(bt, clear):
    sites = [
        (6700.0, 6200.0, 6700.0, 7000.0, LAND_Z, "landing"),      # over the landing lounge strip
        (17800.0, 7700.0, 18600.0, 7700.0, DECK_Z, "sunset0"),    # over the sunset deck lounge
        (18600.0, 8300.0, 19400.0, 8300.0, DECK_Z, "sunset1"),
        # promenade patio stretches: short cross-strip strands over the patios (posts at the
        # strip edges x 5700/6050, never in the walkway x 6100..6440)
        (5700.0, -7050.0, 6050.0, -7050.0, PROM_Z, "promA"),
        (5700.0, -2850.0, 6050.0, -2850.0, PROM_Z, "promB"),
        (5700.0, -50.0, 6050.0, -50.0, PROM_Z, "promC"),
        (5700.0, 3400.0, 6050.0, 3400.0, PROM_Z, "promD"),
        (4400.0, 6300.0, 3600.0, 6300.0, PROM_Z, "promN"),        # north deck patio
        (8880.0, 27200.0, 8880.0, 28000.0, PAD_Z, "harb0"),       # harbour-walk patios
        (8880.0, 34200.0, 8880.0, 35000.0, PAD_Z, "harb1"),
    ]
    for x0, y0, x1, y1, deck, tag in sites:
        festoon(bt, clear, x0, y0, x1, y1, deck, tag)


def build_pylons(bt, clear):
    sites = [
        (6650.0, 6050.0, LAND_Z, 90.0, "gangway"),    # beside the gangway head
        (16260.0, 7740.0, DECK_Z, 0.0, "fuel"),       # fuel dock west corner
        (6900.0, 11540.0, DECK_Z, 0.0, "quay"),       # quay west end
        (17560.0, 8000.0, DECK_Z, 180.0, "sunset"), # sunset-deck entrance (faces the fuel dock)
        (5630.0, -6750.0, PROM_Z, 0.0, "promA"),      # promenade stretch ends (face the strip/walkway)
        (5630.0, -2850.0, PROM_Z, 0.0, "promB"),
        (5630.0, -50.0, PROM_Z, 0.0, "promC"),
        (5630.0, 3850.0, PROM_Z, 0.0, "promD"),
        (8880.0, 26650.0, PAD_Z, 180.0, "harbS"),    # harbour-walk patio ends (face the lane)
        (8880.0, 37150.0, PAD_Z, 180.0, "harbN"),
    ]
    for x, y, deck, yaw, tag in sites:
        pylon(bt, clear, x, y, deck, yaw, tag)


# ------------------------------------------------------------------ run
def run():
    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log("destroyed %d old %s actors (only %s actors are ever destroyed; nothing hidden)" % (len(prior), P, P))

    build_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    bt = Batch()
    build_marina_edges(bt, clear)
    build_bollards(bt, clear)
    build_uplights(bt, clear)
    build_festoons(bt, clear)
    build_pylons(bt, clear)
    actors, inst = bt.flush()
    bump("actors", actors)
    bump("instances", inst)
    log("instanced %d pieces in %d ISM actors" % (inst, actors))
    spawn_lights()
    log("counts: %s" % dict(sorted(CNT.items())))
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)


try:
    run()
except Exception:  # noqa: BLE001
    log("FAILED:\n" + traceback.format_exc()[-2500:])
try:
    unreal.log("NL335X " + " | ".join(L))
except Exception:  # noqa: BLE001
    pass
try:
    with open(LOG, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
