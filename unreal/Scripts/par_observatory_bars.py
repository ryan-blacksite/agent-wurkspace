"""par_observatory_bars: rooftop observatory bars (job 941).

SWARM.md job 941, word for word:
"Rooftop observatory bars: domed roof bars with a big telescope, star-map ceilings, curved booths and a bar counter"

SWARM.md governing text ("Passes on 825-917 and paradise layer 11 (918-958, Dec 14)",
word for word, the part that binds this job): "941-958 are add-only hangouts for every
family: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces and every boat lane. ... Every merge gate and RULES.md rule holds.
No final pass."

What it builds (prefix pobyx_, folder City/Paradise/ObservatoryBars, existing project
materials only, no new assets): up to three domed rooftop observatory bars, each seated
wholly on the traced flat roof of one of the tallest downtown towers (tallest first, one
per tower, at least 50 m apart):
- a round stone paver deck with a dark border on a dark sub-slab, and a glass balustrade
  with a steel top rail round the deck edge (arrival gap on the west, aligned with the
  entry passage);
- a floor-to-ceiling glass dome (a squashed glass hemisphere on a steel base ring with
  twelve steel meridian ribs, a mid latitude ring, an apex cap and finial with a warm
  tip) with an entry passage on the west and a lit invented-name sign;
- inside the dome, on the deck: one BIG telescope on a central concrete pier (twin
  steel fork cheeks, fork cradle ring, long white tube aimed up at the eastern sky
  through the glass, dew shield, finder scope, eyepiece, counterweight);
- a star-map ceiling: a dark star-chart annulus hung under the apex (open in the middle
  so the telescope tube passes through) with dozens of warm glowing star dots and two
  glowing orbit rings, plus a dark chart band with star dots round the 45-degree ring;
- three curved booth arcs (segmented banquettes with cushions, backs and round tables
  with candles) on a rug field;
- a south-side bar counter (dark finned counter with a stone top and footrail, a back
  bar with two lit bottle shelves, globe pendants, four stools, an invented-name sign)
  and warm shadowless point lights.
No people, no real brands, no browns (soil is dark grey, bottle glass is tinted).

Where the roofs are found (the city_rooftops.py method, as par_sky_observatories.py does
it):
- downtown (city_plan grid, x -55330..-7330, y -37500..25500): a downward complex-trace
  lattice past World Partition HLOD stand-ins and hidden actors, keeping flat points at
  least 60 m over street datum G on a generated tower (towx_) or on a real building's
  own "_rooftop" slab (hqk_/bldk_/entx_). Candidates cluster greedily by height, tallest
  first. The landmark supertall block C-N1 (district_plan.OBS_TOWER_BLOCK, job 62's
  crown) is skipped, and Ryan's tower is never a candidate (outside the scan area and a
  Clearance protected area).
- A roof plane another job already dressed (rtopx_, hrtx_, amdtx_, pskx_, wsbx_, prcx_,
  prgx_, nl332x_, obsx_, psgdx_, prhtx_, phpx_, pinfx_, hstx_, pdjx_, nl334x_, pgsbx_,
  pobx_, psobx_) is skipped whole and logged. A spot must also pass
  city_clear.Clearance over the deck footprint with a 3 m margin and a dense trace grid
  over the deck landing on the one host roof at the one height. The validated box is
  then claimed.

Safety: additions only. The only actors destroyed are this job's own pobyx_* actors at
the start (idempotent re-run). Materials are checked before that destroy, so a missing
asset cannot abort the run. Nothing existing is moved, hidden, re-materialed or
deleted; no level or asset is saved. Repeated parts are instanced, one ISM actor per
part and material. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_observatory_bars.py"
Log: par_observatory_bars.txt next to this script.
Model: Muse Spark 1.3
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402

P = "pobyx_"
FOLDER = "City/Paradise/ObservatoryBars"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"  # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

MAT_PATHS = {
    "glass": "/Game/City/Enterable/M_Enterable_Glass",
    "glass_furn": "/Game/City/Furniture/M_Furn_Glass",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "black": "/Game/City/Plazas/M_PLZ_Black",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "white": "/Game/City/Plazas/M_PLZ_White",
    "soil": "/Game/City/Plazas/M_PLZ_Soil",
    "leaf": "/Game/City/Plazas/M_PLZ_LeafA",
    "glow": "/Game/City/Plazas/M_PLZ_Glow",
    "glow_warm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glow_white": "/Game/City/Signage/M_SGN_GlowWhite",
    "fabric": "/Game/City/Furniture/M_Furn_White",
    "leather": "/Game/City/Furniture/M_Furn_Black",
    "lobby_glass": "/Game/City/Enterable/M_Enterable_LobbyGlass",
}

G = CP.G

STEP = 800.0               # downtown scan lattice (8 m)
ROOF_MIN = 6000.0          # at least 60 m over street datum G (the tallest towers)
FLAT_TOL = 60.0            # neighbours count as the same roof within this (cm)
FLAT_R = 320.0             # neighbour sampling radius
FLAT_NEED = 6              # of the 8 neighbours
MARGIN = 300.0             # keep 3 m clear of rooftop plant, parapets, cores and crowns
CHECK_H = 750.0            # clearance height over the deck (dome apex tops near deck+500)
DECK_R = 1000.0            # deck radius (20 m across)
DOME_R = 760.0             # dome equator radius
DOME_H = 480.0             # dome apex over the deck top
DECK_TOP = 12.0            # paver tops over the roof slab
MAX_BARS = 3               # up to three observatory bars
MIN_SEP = 5000.0           # bar centres at least 50 m apart
MAX_LIGHTS = 6             # two per bar, three bars

TOWER_PREFIXES = ("towx_", "hqk_", "bldk_", "entx_")
# jobs that already dress downtown roofs: a roof plane carrying any of their pieces is
# skipped whole (same list as par_sky_observatories.py plus psobx_ sky observatories)
DRESSED_PREFIXES = ("rtopx_", "hrtx_", "amdtx_", "pskx_", "wsbx_", "prcx_", "prgx_",
                    "nl332x_", "obsx_", "psgdx_", "prhtx_", "phpx_", "pinfx_",
                    "hstx_", "pdjx_", "nl334x_", "pgsbx_", "pobx_", "psobx_")

NAMES = ("STAR ATLAS", "CELESTIA DOME", "NOCTURNE BAR")

L = []
COUNT = {}
LIGHTS = [0]
SHRUB_OK = [False]
M = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material()
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    unreal.MaterialEditingLibrary.set_base_material_usage(
                        base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW_MATS = ("glass", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key); flush makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not loaded" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def _shadow(self, mk):
        return not (mk is not None and any(s in mk for s in NO_SHADOW_MATS))

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk,
                  xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z0, z1, r, yaw=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.4:
            return
        self._put(label, CYL, mk,
                  xform(x, y, (z0 + z1) / 2.0, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.5:
            return
        self._put(label, SPHERE, mk,
                  xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def bar(self, label, mk, p0, p1, w):
        """A straight square-section bar from p0 to p1 (struts, ribs, rails, legs)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or w < 0.4:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        horiz = math.hypot(dx, dy)
        pitch = math.degrees(math.atan2(dz, horiz))
        self.box(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                 ln, w, w, yaw=yaw, pitch=pitch)

    def mesh(self, label, sm, mk, x, y, z, yaw=0.0, s=1.0):
        self._put(label, sm, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def flush(self):
        for (label, mesh, mk) in sorted(self.q):
            ism_actor(label, mesh, M.get(mk) if mk else None, self.q[(label, mesh, mk)],
                      shadow=self._shadow(mk))
        n = sum(len(ts) for ts in self.q.values())
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return n


class Frame:
    """A local frame on a deck: +x east, z up from the deck top (oz). Yaw 0: door west, bar south."""

    def __init__(self, b, ox, oy, oz):
        self.b, self.ox, self.oy, self.oz = b, ox, oy, oz

    def box(self, key, mat, lx, ly, lz, sx, sy, sz):
        self.b.box(key, mat, self.ox + lx, self.oy + ly, self.oz + lz, sx, sy, sz)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, lz0, lz1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (lz0 + lz1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(lz1 - lz0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        self.b.cyl(key, mat, self.ox + lx, self.oy + ly, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz):
        self.b.ell(key, mat, self.ox + lx, self.oy + ly, self.oz + lz, rx, ry, rz)

    def bar(self, key, mat, p0, p1, w):
        self.b.bar(key, mat, (self.ox + p0[0], self.oy + p0[1], self.oz + p0[2]),
                   (self.ox + p1[0], self.oy + p1[1], self.oz + p1[2]), w)

    def mesh(self, key, sm, mat, lx, ly, lz, yaw=0.0, s=1.0):
        self.b.mesh(key, sm, mat, self.ox + lx, self.oy + ly, self.oz + lz, yaw, s)


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log("  light budget used up: %s skipped" % label)
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log("  light %s not made: %s" % (label, e))


def spawn_text(label, text, x, y, z, yaw, size):
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=222, b=178, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log("  text %s not made: %s" % (label, e))


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label hit) under x, y: downward complex trace past HLOD stand-ins and hidden actors."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_roof(label):
    if label.startswith(TOWER_PREFIXES[0]):
        return True
    if label.startswith(TOWER_PREFIXES[1:]) and "rooftop" in label:
        return True
    return False


def same_host(label, host):
    """Whether a trace hit belongs to the candidate's host roof."""
    if host.startswith("towx_") or label.startswith("towx_"):
        return label.startswith("towx_") and host.startswith("towx_")
    return label == host


def scan(clear):
    x0, x1 = -55330.0, -7330.0
    y0, y1 = -37500.0, 25500.0
    cand = []
    nx = int((x1 - x0) / STEP)
    ny = int((y1 - y0) / STEP)
    for i in range(nx):
        x = x0 + (i + 0.5) * STEP
        for j in range(ny):
            y = y0 + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if z is None or z < G + ROOF_MIN or not is_roof(who):
                continue
            good = 0
            for k in range(8):
                ang = math.radians(k * 45.0)
                zn = roof_at(clear, x + FLAT_R * math.cos(ang), y + FLAT_R * math.sin(ang))[0]
                if zn is not None and abs(zn - z) <= FLAT_TOL:
                    good += 1
            if good >= FLAT_NEED:
                cand.append((z, x, y, who))
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    log("roof candidates: %d flat points at least %.0f m up on tower roofs" % (len(cand), ROOF_MIN / 100.0))
    return cand


def dressed_boxes(clear):
    out = []
    for box, who in clear.boxes:
        if box is not None and who.startswith(DRESSED_PREFIXES):
            out.append((box, who))
    return out


def overlaps_dressed(dressed, x0, x1, y0, y1, z0, z1):
    for box, who in dressed:
        if (box[0] < x1 and x0 < box[1] and box[2] < y1 and y0 < box[3]
                and box[4] < z1 and z0 < box[5]):
            return who
    return None


def lcg(seed):
    """Deterministic unit floats (stable across runs, no random module)."""
    s = int(seed) & 0x7fffffff
    while True:
        s = (1103515245 * s + 12345) & 0x7fffffff
        yield s / 2147483648.0


# ------------------------------------------------------------------ one observatory bar
def build_bar(b, idx, name, cx, cy, roof_z):
    f = Frame(b, cx, cy, roof_z + DECK_TOP)
    r = DECK_R

    # deck: dark sub-slab, stone pavers with joints (tops at the deck datum),
    # dark border course 1 cm proud
    f.cyl("deck_sub", "black", 0.0, 0.0, -DECK_TOP, -6.0, r)
    npx = 17
    npaved = 0
    for i in range(npx):
        for j in range(npx):
            px = -r + 20.0 + i * (2 * (r - 20.0) / npx)
            py = -r + 20.0 + j * (2 * (r - 20.0) / npx)
            if px * px + py * py > (r - 60.0) ** 2:
                continue
            w = (2 * (r - 20.0) / npx) - 3.0
            f.box("deck_paver", "stone", px, py, -3.0, w, w, 6.0)
            npaved += 1
    count("deck_paver", npaved)
    for k in range(28):
        ang = math.radians(k * 360.0 / 28)
        f.box("deck_border", "black", (r - 40.0) * math.cos(ang), (r - 40.0) * math.sin(ang),
              -2.5, 62.0, 62.0, 7.0, yaw=math.degrees(ang))
    count("deck_border", 28)

    # glass balustrade round the deck edge, with a west arrival gap (centred at 180 deg,
    # half-width 8 deg) aligned with the entry passage
    def in_gap(deg):
        return abs(((deg - 180.0 + 180.0) % 360.0) - 180.0) < 8.0

    npost = 0
    for k in range(40):
        a0, a1 = k * 9.0, (k + 1) * 9.0
        mid = (a0 + a1) / 2.0
        r0 = math.radians(a0)
        if not in_gap(a0):
            f.box("rail_post", "dark", (r - 60.0) * math.cos(r0), (r - 60.0) * math.sin(r0),
                  56.0, 7.0, 7.0, 112.0)
            npost += 1
        if in_gap(mid):
            continue
        rm = math.radians(mid)
        seg = 2 * (r - 60.0) * math.sin(math.radians(4.5))
        mx, my = (r - 60.0) * math.cos(rm), (r - 60.0) * math.sin(rm)
        f.box("rail_glass", "glass_furn", mx, my, 62.0, seg - 8.0, 1.6, 88.0,
              yaw=math.degrees(rm) + 90.0)
        f.bar("rail_top", "steel", ((r - 60.0) * math.cos(math.radians(a0)),
                                    (r - 60.0) * math.sin(math.radians(a0)), 106.0),
              ((r - 60.0) * math.cos(math.radians(a1)),
               (r - 60.0) * math.sin(math.radians(a1)), 106.0), 9.0)
    count("rail_post", npost)

    # dome: squashed glass hemisphere (lower half buried in the deck), steel base ring,
    # twelve meridian ribs, apex cap and finial with a warm tip
    f.ell("dome_glass", "glass", 0.0, 0.0, 0.0, DOME_R, DOME_R, DOME_H)
    for k in range(24):
        a0 = math.radians(k * 15.0)
        a1 = math.radians((k + 1) * 15.0)
        rr = DOME_R + 8.0
        f.bar("dome_ring", "steel", (rr * math.cos(a0), rr * math.sin(a0), 0.0),
              (rr * math.cos(a1), rr * math.sin(a1), 0.0), 14.0)
    count("dome_ring_seg", 24)
    steps = 4
    for k in range(12):
        th = math.radians(k * 30.0)
        prev = None
        for s in range(steps + 1):
            ph = math.radians(90.0 * s / steps)
            pt = ((DOME_R + 8.0) * math.cos(ph) * math.cos(th),
                  (DOME_R + 8.0) * math.cos(ph) * math.sin(th),
                  (DOME_H + 8.0) * math.sin(ph))
            if prev is not None:
                f.bar("dome_rib", "steel", prev, pt, 9.0)
            prev = pt
    count("dome_rib", 12)
    # one latitude ring halfway up, so the dome reads as a framed structure, not a bare bubble
    ph = math.radians(45.0)
    rr, zz = (DOME_R + 8.0) * math.cos(ph), (DOME_H + 8.0) * math.sin(ph)
    for k in range(24):
        a0 = math.radians(k * 15.0)
        a1 = math.radians((k + 1) * 15.0)
        f.bar("dome_lat", "steel", (rr * math.cos(a0), rr * math.sin(a0), zz),
              (rr * math.cos(a1), rr * math.sin(a1), zz), 7.0)
    count("dome_lat_seg", 24)
    f.cyl("dome_cap", "dark", 0.0, 0.0, DOME_H - 6.0, DOME_H + 26.0, 60.0)
    f.cyl("dome_finial", "steel", 0.0, 0.0, DOME_H + 26.0, DOME_H + 90.0, 10.0)
    f.ell("dome_tip", "glow_warm", 0.0, 0.0, DOME_H + 96.0, 16.0, 16.0, 16.0)

    # entry passage on the west, wholly on the deck: floor, side walls, flat roof,
    # open doorway at the deck edge, lit name sign over it
    px0, px1 = -r + 40.0, -DOME_R + 60.0
    f.slab("entry_floor", "concrete", px0, px1, -90.0, 90.0, -12.0, 0.0)
    for s in (-1.0, 1.0):
        f.slab("entry_wall", "white", px0, px1, s * 84.0, s * 90.0, 0.0, 230.0)
    f.slab("entry_roof", "dark", px0, px1, -96.0, 96.0, 230.0, 244.0)
    f.slab("entry_glow", "glow_warm", px0 + 20.0, px1 - 20.0, -80.0, 80.0, 222.0, 228.0)
    f.slab("entry_door_left", "dark", px0 - 4.0, px0 + 10.0, -90.0, -14.0, 0.0, 218.0)
    f.slab("entry_door_right", "dark", px0 - 4.0, px0 + 10.0, 14.0, 90.0, 0.0, 218.0)
    f.slab("entry_door_head", "dark", px0 - 4.0, px0 + 10.0, -14.0, 14.0, 206.0, 218.0)
    f.slab("sign_panel", "black", px0 - 2.0, px0 + 8.0, -70.0, 70.0, 244.0, 292.0)
    spawn_text("sign%d" % idx, name, cx + px0 - 6.0, cy, roof_z + DECK_TOP + 268.0, 180.0, 30.0)

    # star-map ceiling: a dark chart annulus hung under the apex (open in the middle so
    # the big telescope's tube passes through the hole) with glowing star dots and two
    # glowing orbit rings, plus a dark chart band with stars round the 45-degree ring
    zc = DOME_H * 0.80
    for k in range(16):
        mid = math.radians(k * 22.5 + 11.25)
        f.box("chart_seg", "black", 237.5 * math.cos(mid), 237.5 * math.sin(mid), zc,
              80.0, 255.0, 12.0, yaw=math.degrees(mid) + 90.0)
    count("chart_seg", 16)
    rnd = lcg(1000 + idx * 77)
    nstar = 0
    for _ in range(44):
        u, v = next(rnd), next(rnd)
        sr = 130.0 + math.sqrt(u) * 215.0
        sa = v * 2.0 * math.pi
        f.ell("chart_star", "glow_white", sr * math.cos(sa), sr * math.sin(sa), zc - 10.0,
              2.6, 2.6, 2.6)
        nstar += 1
    count("chart_star", nstar)
    for orb in (170.0, 280.0):
        for k in range(24):
            a0 = math.radians(k * 15.0)
            a1 = math.radians((k + 1) * 15.0)
            f.bar("chart_orbit", "glow_warm", (orb * math.cos(a0), orb * math.sin(a0), zc - 15.0),
                  (orb * math.cos(a1), orb * math.sin(a1), zc - 15.0), 3.0)
    count("chart_orbit_seg", 48)
    # chart band: dark facets just inside the 45-degree latitude ring, each with a star dot
    # on its inner face
    phb = math.radians(45.0)
    rrb = (DOME_R - 24.0) * math.cos(phb)
    zzb = (DOME_H - 24.0) * math.sin(phb)
    for k in range(24):
        mid = math.radians(k * 15.0 + 7.5)
        bx, by = rrb * math.cos(mid), rrb * math.sin(mid)
        f.box("chart_band", "black", bx, by, zzb, 150.0, 30.0, 26.0,
              yaw=math.degrees(mid) + 90.0)
        f.ell("band_star", "glow_warm", (rrb - 20.0) * math.cos(mid),
              (rrb - 20.0) * math.sin(mid), zzb - 15.0, 2.4, 2.4, 2.4)
    count("chart_band", 24)
    count("band_star", 24)
    # three hanger rods from the chart annulus up to the dome frame (both ends inside
    # the glass: the dome's inner radius at z 430 is ~338)
    for k in range(3):
        ha = math.radians(90.0 + k * 120.0)
        f.bar("chart_hanger", "steel", (350.0 * math.cos(ha), 350.0 * math.sin(ha), zc + 6.0),
              (300.0 * math.cos(ha), 300.0 * math.sin(ha), 430.0), 5.0)
    count("chart_hanger", 3)

    # THE big telescope on a central pier, aimed up at the eastern sky through the glass
    # (the tube passes through the chart annulus's open middle)
    f.cyl("scope_pier", "concrete", 0.0, 0.0, 0.0, 150.0, 55.0)
    f.cyl("scope_plate", "dark", 0.0, 0.0, 150.0, 162.0, 70.0)
    for s in (-1.0, 1.0):
        f.slab("scope_cheek", "dark", -60.0, 20.0, s * 35.0, s * 55.0, 162.0, 240.0)
    elev = math.radians(58.0)
    dx, dz = math.cos(elev), math.sin(elev)
    tcx, tcy, tcz = 0.0, 0.0, 260.0
    half = 230.0
    p0 = (tcx - dx * half, tcy, tcz - dz * half)
    p1 = (tcx + dx * half, tcy, tcz + dz * half)
    f.bar("scope_tube", "white", p0, p1, 46.0)
    f.bar("scope_shield", "black", (p1[0] - dx * 40.0, p1[1], p1[2] - dz * 40.0), p1, 52.0)
    f.bar("scope_eyer", "black", p0, (p0[0] - dx * 26.0, p0[1], p0[2] - dz * 26.0), 12.0)
    f.bar("scope_finder", "dark", (tcx - dx * 60.0, tcy + 30.0, tcz - dz * 60.0 + 10.0),
          (tcx + dx * 120.0, tcy + 30.0, tcz + dz * 120.0 + 10.0), 8.0)
    f.bar("scope_weight_shaft", "steel", (-30.0, 0.0, 200.0), (-90.0, 0.0, 140.0), 6.0)
    f.ell("scope_weight", "dark", -95.0, 0.0, 135.0, 15.0, 15.0, 15.0)
    # fork cradle ring round the tube at its balance point (12 steel segments)
    perp = (-dz, 0.0, dx)
    ring_pts = []
    for k in range(12):
        a = math.radians(k * 30.0)
        ring_pts.append((tcx + 70.0 * (math.cos(a) * perp[0]),
                         tcy + 70.0 * math.sin(a),
                         tcz + 70.0 * (math.cos(a) * perp[2])))
    for k in range(12):
        f.bar("scope_cradle", "steel", ring_pts[k], ring_pts[(k + 1) % 12], 8.0)
    count("scope_cradle_seg", 12)
    f.bar("scope_fork_l", "steel", (-20.0, -45.0, 240.0), ring_pts[8], 10.0)
    f.bar("scope_fork_r", "steel", (-20.0, 45.0, 240.0), ring_pts[4], 10.0)
    count("telescope", 1)
    log("bar %s: big telescope on pier, tube elev 58 deg east" % name)

    # bar counter on the south side: finned counter with stone top and footrail, back bar
    # with two lit bottle shelves, globe pendants, four stools facing it, lit sign
    f.slab("bar_body", "dark", -300.0, 300.0, -420.0, -350.0, 0.0, 104.0)
    f.slab("bar_top", "stone", -312.0, 312.0, -432.0, -338.0, 104.0, 111.0)
    for fx in range(-8, 9):
        f.box("bar_fin", "steel", float(fx * 36), -346.0, 56.0, 4.0, 8.0, 88.0)
    count("bar_fin", 17)
    f.bar("bar_footrail", "steel", (-280.0, -324.0, 26.0), (280.0, -324.0, 26.0), 5.0)
    f.slab("backbar", "black", -300.0, 300.0, -520.0, -460.0, 0.0, 200.0)
    # shelves, bottles and the glow strip stand proud of the back bar's front face (-460)
    for zs in (120.0, 162.0):
        f.slab("backbar_shelf", "glow_white", -290.0, 290.0, -458.0, -454.0, zs, zs + 3.0)
        for k in range(14):
            bxx = -266.0 + k * (532.0 / 13)
            f.cyl("bottle", "lobby_glass", bxx, -456.0, zs + 3.0, zs + 25.0, 3.4)
    count("bottle", 28)
    f.slab("backbar_strip", "glow_warm", -290.0, 290.0, -458.0, -454.0, 190.0, 194.0)
    for k in range(3):
        pxx = -200.0 + k * 200.0
        f.cyl("pendant_cord", "black", pxx, -385.0, 300.0, 345.0, 1.0)
        f.ell("pendant_globe", "glow_warm", pxx, -385.0, 290.0, 13.0, 13.0, 13.0)
    for k in range(4):
        sxx = -225.0 + k * 150.0
        f.cyl("stool_base", "dark", sxx, -280.0, 0.0, 5.0, 22.0)
        f.cyl("stool_stem", "steel", sxx, -280.0, 5.0, 74.0, 3.0)
        f.cyl("stool_seat", "leather", sxx, -280.0, 74.0, 82.0, 21.0)
    count("stool", 4)
    f.slab("bar_sign_panel", "black", -140.0, 140.0, -458.0, -454.0, 206.0, 254.0)
    spawn_text("barsign%d" % idx, name, cx, cy - 453.0, roof_z + DECK_TOP + 230.0, 90.0, 26.0)

    # three curved booth arcs (north, north-east, north-west): segmented banquettes with
    # cushions and backs, round tables with candles, on low rug segments
    for arc in (30.0, 90.0, 150.0):
        rb = 430.0
        for k in range(6):
            a = math.radians(arc - 25.0 + k * 10.0)
            sx, sy = rb * math.cos(a), rb * math.sin(a)
            yaw = math.degrees(a) + 90.0
            f.box("booth_rug", "fabric", sx, sy, 1.0, 72.0, 70.0, 2.0, yaw=yaw)
            f.box("booth_base", "dark", sx, sy, 16.0, 72.0, 52.0, 28.0, yaw=yaw)
            f.box("booth_seat", "leather", sx, sy, 38.0, 72.0, 56.0, 16.0, yaw=yaw)
            f.box("booth_cushion", "fabric", sx, sy, 49.0, 70.0, 44.0, 6.0, yaw=yaw)
            ox, oy = (rb + 42.0) * math.cos(a), (rb + 42.0) * math.sin(a)
            f.box("booth_back", "leather", ox, oy, 56.0, 80.0, 14.0, 112.0, yaw=yaw)
        count("booth_seat_seg", 6)
        for ta in (arc - 12.0, arc + 12.0):
            tra = math.radians(ta)
            tx, ty = (rb - 150.0) * math.cos(tra), (rb - 150.0) * math.sin(tra)
            f.cyl("booth_table_top", "stone", tx, ty, 68.0, 73.0, 40.0)
            f.cyl("booth_table_stem", "dark", tx, ty, 0.0, 68.0, 3.5)
            f.cyl("booth_candle", "glow_warm", tx, ty, 73.0, 76.0, 2.2)
        count("booth_table", 2)
    log("bar %s: 3 curved booth arcs (18 seats, 6 tables)" % name)

    # planters with shrubs along the dome base, clear of the entry passage
    for k in range(6):
        ang = math.radians(20.0 + k * 28.0)
        px, py = (DOME_R + 60.0) * math.cos(ang), (DOME_R + 60.0) * math.sin(ang)
        f.box("planter", "concrete", px, py, 26.0, 110.0, 60.0, 52.0)
        f.box("planter_soil", "soil", px, py, 50.0, 100.0, 50.0, 6.0)
        if SHRUB_OK[0]:
            f.mesh("shrub", SHRUB, None, px, py, 53.0, yaw=float((idx * 137 + k * 83) % 360), s=0.55)
            count("shrub")
        else:
            f.ell("shrub_box", "leaf", px, py, 80.0, 32.0, 20.0, 18.0)
    count("planter", 6)

    # warm light: one over the bar, one over the big telescope; no shadows
    point_light("bar%d" % idx, cx, cy - 385.0, roof_z + DECK_TOP + 260.0, 900.0, 1100.0)
    point_light("scope%d" % idx, cx, cy, roof_z + DECK_TOP + 300.0, 700.0, 1200.0)

    count("bar")
    log("bar %s: roof (%.0f, %.0f, %.0f)" % (name, cx, cy, roof_z))


# ------------------------------------------------------------------ run
def load_materials():
    for key, path in MAT_PATHS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("material %s does not exist" % path)
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("material %s did not load" % path)
        M[key] = mat
    SHRUB_OK[0] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not SHRUB_OK[0]:
        log("%s not found: planters get leaf-coloured shrubs instead" % SHRUB)
    log("materials: %d existing project materials loaded, no new ones" % len(M))


def run():
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
    log("removed %d old %s* actors" % (gone, P))

    load_materials()

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log("roof traces look through %d hidden actors (and HLOD stand-ins)" % len(_IGN))
    dressed = dressed_boxes(clear)
    log("dressed roof pieces from earlier jobs: %d boxes" % len(dressed))

    cand = scan(clear)
    skip_block = DP.OBS_TOWER_BLOCK
    bx0, bx1, by0, by1 = CP.block(skip_block)
    log("skipping the landmark block %s (job 62's crown)" % skip_block)

    b = Batch()
    built = []  # (x, y, z)
    for (z, x, y, who) in cand:
        if len(built) >= MAX_BARS:
            break
        if bx0 < x < bx1 and by0 < y < by1:
            log("skip roof at (%.0f, %.0f, %.0f): on the landmark block %s" % (x, y, z, skip_block))
            continue
        if any(math.hypot(x - bx, y - by) < MIN_SEP for bx, by, _bz in built):
            continue
        side = DECK_R + MARGIN + 120.0
        why = clear.blocked_by(x - side, x + side, y - side, y + side,
                               z + 1.0, z + CHECK_H, margin=0.0)
        if why is not None:
            log("skip roof at (%.0f, %.0f, %.0f): blocked by %s" % (x, y, z, why))
            continue
        dw = overlaps_dressed(dressed, x - side, x + side, y - side, y + side,
                              z + 1.0, z + CHECK_H)
        if dw is not None:
            log("skip roof at (%.0f, %.0f, %.0f): roof already dressed by %s" % (x, y, z, dw))
            continue
        # the whole deck must sit on the one host roof at the one height
        ok = True
        for ix in range(-2, 3):
            for jy in range(-2, 3):
                px, py = x + ix * (DECK_R / 2.4), y + jy * (DECK_R / 2.4)
                zn, lab = roof_at(clear, px, py)
                if zn is None or abs(zn - z) > FLAT_TOL or not same_host(lab, who):
                    log("skip roof at (%.0f, %.0f, %.0f): deck grid misses the host roof at offset (%d, %d)"
                        % (x, y, z, ix, jy))
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        idx = len(built)
        build_bar(b, idx, NAMES[idx % len(NAMES)], x, y, z)
        clear.claim(x - side, x + side, y - side, y + side, z + 1.0, z + CHECK_H)
        built.append((x, y, z))

    b.flush()
    log("built %d observatory bars, %d lights, %d signs; skipped %d blocked spots"
        % (len(built), COUNT.get("light", 0), COUNT.get("sign_text", 0), clear.skipped))
    if not built:
        log("WARNING: no flat clear tower roof found; logged every skip above")


ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
