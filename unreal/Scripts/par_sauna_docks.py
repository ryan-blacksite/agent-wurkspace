"""par_sauna_docks (SWARM.md job 1121, label prefix psdx_, folder City/Paradise/SaunaDocks):
Sauna docks: wooden floating saunas on the water with plunge ladders and a fire-pit lounge.

Ryan's request (SWARM.md job table row 1121, word for word): "Sauna docks: wooden floating
saunas on the water with plunge ladders and a fire-pit lounge".

Governing sections (SWARM.md / RULES.md): additions only; spawn and change only psdx_* actors;
new materials only in this job's own folder (/Game/City/Paradise/SaunaDocks); every spot checked
with city_clear.Clearance (allow_water=True, as every over-water bay job does) before building
and claimed after; the River Walk keep-out (rw_keepout.py) and city_ocean.py's shipping lane
checked on every candidate; stay clear of the marina, the port search area and the east/north
pad slabs; never Ryan's tower or the office. Invented names, no people, no real brands.
Furniture stays in cream/sage/teal/white (no browns on furniture); the timber is the deck,
cabin walls and benches the job asks for, in desaturated grey-timber tones.

What it builds and where (each spot checked at run time; a blocked dock is skipped and logged):
five floating sauna docks in open bay water, each 20 m (lx) x 12 m (ly), deck top 65 cm over
the water (WZ -3750, tower_city_bay.WZ):
  A "LOHI SAUNA"   (9500, -4600, yaw 90)   west shore gap between the swim platforms;
  B "KOTI SAUNA"   (10200, 4200, yaw 90)   west shore gap north of the swim platforms,
                                            south of the marina exclusion;
  C "ARNI SAUNA"   (12100, -7300, yaw 0)   south shore gap between swim platforms 1 and 2;
  D "SIELU SAUNA"  (17000, -7300, yaw 0)   south shore gap between swim platforms 2 and 3;
  E "VAARA SAUNA"  (1800, 20200, yaw 0)    water B, clear of the lagoon-villa and north-pad
                                            slabs and of the floating-spa coves.
Each dock, in its local frame (lx along the dock, +lx toward the fire lounge and the plunge
ladder, ly across, z up from the deck top):
  - a planked timber deck (alternating plank shades, no coplanar tops) on cross beams over a
    dark steel hull, with two long float drums at the sides, dark edge fascia and corner
    bollards;
  - a wooden sauna cabin at the rear (-lx) end: stone plinth, timber floor, battened rear and
    side walls, a glazed front with framed posts, glass bays and a glass door (handle on
    mounts), two bench tiers and backrest slats, a stone heater with flue, a steel bucket,
    an overhanging dark roof with fascia, roof cap and vent stack, a wall lantern and the
    dock's lit invented name on the front header board;
  - a cold plunge tub amidships on the +ly side: stone walls, pale coping, entry steps on
    its rear side, a steel ladder on its walkway side, open water inside with ice discs;
  - a plunge ladder into the bay at the front (+lx) edge: two steel rails outside the deck
    edge running from grab height over the water down below the surface, top grab bars back
    to deck stanchions, rungs the whole way (above and below the waterline), and a wet pad
    on the deck at its foot; the front rail is open at the ladder bay;
  - a fire-pit lounge at the front end under a slatted pergola: pit mat, steel bowl with
    stone rim, coals, flames and stacked logs, four lounge chairs facing the pit, a side
    table, festoon string lights under the pergola beams, sagging between the posts;
  - a rain shower and towel bench in the centre walkway, a storage box, planter shrubs at
    the clear corners, bollard lanterns flanking the boarding gap, and warm shadowless
    point lights (sauna front + fire pit).
Rails (posts, top/mid/bottom rails) run round all four edges, open only at the front plunge
ladder bay and at a boarding gap in the -ly side rail midships, where a low floating step
pontoon with connector bars floats just off the deck edge. Four mooring piles stand outside
the corners, run down into the water, capped, with rope lines to deck bollards; fenders hang
on both long edges. All pieces are instanced: one ISM actor per part and material (Batch).

Siting, checked for every dock before anything is queued for it: the River Walk keep-out at
the centre and corners, the shipping lane, the marina/port/east-pad/north-pad rectangles, then
city_clear.Clearance over a box covering deck, cabin, piles, ladder and step pontoon
(WZ-220 .. deck+330, margin 50). The box is claimed after the dock is built into the batch, so
this run's own docks cannot land on each other. A dock whose spot is blocked is logged and
skipped; the run still ends cleanly.

Helpers read and reused: city_clear.py (Clearance is_clear/claim, allow_water=True) and
rw_keepout.py (rw_keepout on every candidate point); the Batch/Frame/ism_actor instancing,
own-material creation, text and light spawning follow par_party_barges.py, and the cabin,
plunge tub, shower, towel bench, festoon and bollard pieces follow par_floating_spas.py's
proven dimensions. Every mesh is an engine basic shape; every material is made in this job's
own folder. The ship-channel constants are cited from city_ocean.py, not imported (that
script builds on import).

Safety: the ONLY actors ever destroyed are psdx_* from a previous run of this script, and that
happens only after every material has been made/loaded, so a failure leaves the old build
intact. Nothing existing is moved, hidden, re-materialled or deleted. No save calls.

Run in the live editor (PC session only):  py "Scripts/par_sauna_docks.py"
Log: par_sauna_docks.txt next to this script. Never saves. Safe to re-run (destroys only
psdx_* first). Units are cm, z is up. Bay water surface z -3750 (tower_city_bay.WZ).
Model: Muse Ember 1.1 Free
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
import rw_keepout as RWK  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

P = "psdx_"
FOLDER = "City/Paradise/SaunaDocks"
ASSETS = "/Game/City/Paradise/SaunaDocks"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0                 # bay water surface
DECK = WZ + 65.0             # deck plank top, 65 cm over the water
MARGIN = 50.0                # clearance margin, cm
MAX_LIGHTS = 12

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

# Big zones other jobs own: a dock footprint must not touch them (cm). Actual built pieces in
# between (swim platforms, barges, spas) are caught by city_clear's obstacle boxes.
EXCL = (
    ("city_marina (job 29)", 6400.0, 17600.0, 5500.0, 12100.0),
    ("port_entry search (job 61)", 9000.0, 25000.0, 11000.0, 33000.0),
    ("east pad slab (job 43)", 24000.0, 40000.0, -10000.0, 12000.0),
    ("north pad slab (job 46)", -4000.0, 9000.0, 24000.0, 40000.0),
)

# tag, invented name, centre x, centre y, yaw (local +lx along the dock)
DOCKS = (
    ("lohi", "LOHI SAUNA", 9500.0, -4600.0, 90.0),
    ("koti", "KOTI SAUNA", 10200.0, 4200.0, 90.0),
    ("arni", "ARNI SAUNA", 12100.0, -7300.0, 0.0),
    ("sielu", "SIELU SAUNA", 17000.0, -7300.0, 0.0),
    ("vaara", "VAARA SAUNA", 1800.0, 20200.0, 0.0),
)

# Checked footprint in the dock frame (covers piles, ladder and boarding step).
FOOT = (-1300.0, 1200.0, -850.0, 850.0)

L = []
STAT = {}
M = {}
TEXT_Q = []                  # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                 # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[psdx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own folder only)
# key: (asset name, rgb linear, roughness, metallic, emissive strength)
MAT_SPEC = {
    "timber_light": ("M_Psdx_TimberLight", (0.34, 0.29, 0.23), 0.85, 0.0, 0.0),
    "timber_mid": ("M_Psdx_TimberMid", (0.19, 0.17, 0.15), 0.85, 0.0, 0.0),
    "timber_dark": ("M_Psdx_TimberDark", (0.075, 0.07, 0.065), 0.80, 0.0, 0.0),
    "stone_pale": ("M_Psdx_StonePale", (0.55, 0.54, 0.50), 0.70, 0.0, 0.0),
    "stone_dark": ("M_Psdx_StoneDark", (0.10, 0.10, 0.105), 0.65, 0.0, 0.0),
    "hull": ("M_Psdx_HullSteel", (0.05, 0.055, 0.06), 0.45, 0.80, 0.0),
    "steel": ("M_Psdx_BrushedSteel", (0.45, 0.47, 0.48), 0.35, 0.90, 0.0),
    "dark_metal": ("M_Psdx_DarkMetal", (0.03, 0.03, 0.035), 0.45, 0.70, 0.0),
    "glass": ("M_Psdx_Glass", (0.02, 0.04, 0.06), 0.08, 0.30, 0.0),
    "plunge_water": ("M_Psdx_PlungeWater", (0.03, 0.14, 0.17), 0.12, 0.0, 0.3),
    "steam": ("M_Psdx_Steam", (0.72, 0.75, 0.78), 1.0, 0.0, 0.4),
    "bulb": ("M_Psdx_BulbWarm", (1.0, 0.72, 0.42), 0.4, 0.0, 8.0),
    "led": ("M_Psdx_WarmStrip", (1.0, 0.62, 0.30), 0.5, 0.0, 6.0),
    "flame": ("M_Psdx_Flame", (0.85, 0.38, 0.06), 0.3, 0.0, 5.0),
    "coal": ("M_Psdx_Coal", (0.03, 0.025, 0.025), 0.95, 0.0, 0.0),
    "cushion_cream": ("M_Psdx_CushionCream", (0.62, 0.60, 0.54), 0.90, 0.0, 0.0),
    "cushion_sage": ("M_Psdx_CushionSage", (0.25, 0.38, 0.28), 0.90, 0.0, 0.0),
    "cushion_teal": ("M_Psdx_CushionTeal", (0.06, 0.22, 0.26), 0.90, 0.0, 0.0),
    "towel": ("M_Psdx_Towel", (0.80, 0.79, 0.75), 0.95, 0.0, 0.0),
    "leaf": ("M_Psdx_Leaf", (0.04, 0.10, 0.03), 0.70, 0.0, 0.0),
    "soil": ("M_Psdx_Soil", (0.03, 0.025, 0.02), 0.95, 0.0, 0.0),
    "rope": ("M_Psdx_Rope", (0.45, 0.44, 0.40), 0.90, 0.0, 0.0),
    "sign_panel": ("M_Psdx_SignPanel", (0.02, 0.03, 0.045), 0.35, 0.20, 0.2),
    "mat_dark": ("M_Psdx_LoungeMat", (0.06, 0.07, 0.08), 0.95, 0.0, 0.0),
    "white_paint": ("M_Psdx_WhitePaint", (0.72, 0.72, 0.70), 0.60, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    for prop, val in (("used_with_instanced_static_meshes", True), ("two_sided", True)):
        try:
            m.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    """Make/load every material in this job's own folder. Runs before any actor is destroyed,
    so a failure here leaves a previous build intact."""
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} made/loaded in {ASSETS}; no shared material touched")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)            # first: a failure below still cleans up next run
    a.set_folder_path(FOLDER)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glass", "steam", "bulb", "led", "flame", "plunge_water", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mk, t):
        if mk not in MAT_SPEC:
            raise KeyError(f"material key {mk!r} is not in MAT_SPEC")
        self.q.setdefault((key, mesh, mk), []).append(t)

    def box(self, key, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}), skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mk, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mk, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mk, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.5:
            return
        self._add(key, SPHERE, mk, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mk) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mk), ts in sorted(self.q.items()):
            label = key if names[key] == 1 else f"{key}_{mk}"
            ism_actor(label, mesh, M[mk], ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: lx along the dock, ly across, z up from oz (the deck plank top).
    Parts take a centre z (box/ell) or bottom..top (cyl/slab), all relative to oz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def at3(self, lx, ly, lz):
        x, y = self.w(lx, ly)
        return x, y, self.oz + lz

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mk, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mk, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mk, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mk, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mk, a, b_, w, h=None):
        """A straight bar of square section w (x h) between local points a and b_ (lx, ly, lz)."""
        h = w if h is None else h
        dx, dy, dz = b_[0] - a[0], b_[1] - a[1], b_[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mk, (a[0] + b_[0]) / 2.0, (a[1] + b_[1]) / 2.0, (a[2] + b_[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def rope_cyl(self, key, mk, a, b_, r):
        """A round rod (cylinder) between local points a and b_ (lx, ly, lz)."""
        wa, wb = self.at3(*a), self.at3(*b_)
        dx, dy, dz = wb[0] - wa[0], wb[1] - wa[1], wb[2] - wa[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        mz = (wa[2] + wb[2]) / 2.0
        self.b.cyl(key, mk, (wa[0] + wb[0]) / 2.0, (wa[1] + wb[1]) / 2.0,
                   mz - ln / 2.0, mz + ln / 2.0, r, yaw, pitch, 0.0)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def light(self, label, lx, ly, lz, intensity, radius):
        x, y = self.w(lx, ly)
        LIGHT_Q.append((label, x, y, self.oz + lz, intensity, radius))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))


def spawn_texts():
    n = 0
    text_mat = unreal.load_asset(TEXT_MAT) if eal.does_asset_exist(TEXT_MAT) else None
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            for prop, val in (("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                              ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
                try:
                    c.set_editor_property(prop, val)
                except Exception as e:  # noqa: BLE001
                    log(f"  text {prop} not set for {label}: {e}")
            if text_mat is not None:
                try:
                    c.set_editor_property("text_material", text_mat)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: text material not set for {label}: {e}")
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        if n >= MAX_LIGHTS:
            log(f"light cap reached; {label} skipped")
            break
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            try:
                c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            except Exception:  # noqa: BLE001
                pass
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("light_color", unreal.Color(r=255, g=205, b=150, a=255))
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ siting checks
def in_shipping_lane(x, y):
    """city_ocean.py's channel: heading 40 deg, half width 12 deg + 10 deg falloff, from 400 m out."""
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rect_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def spot_ok(f, name, clear):
    """True when centre/corners pass the keep-out, lane and big-zone checks and the whole
    footprint box passes city_clear. Logs the reason otherwise."""
    cx, cy = f.ox, f.oy
    for lx, ly in ((0.0, 0.0), (FOOT[0], FOOT[2]), (FOOT[0], FOOT[3]), (FOOT[1], FOOT[2]), (FOOT[1], FOOT[3])):
        x, y = f.w(lx, ly)
        try:
            if RWK.rw_keepout(x, y):
                log(f"skip {name}: inside the River Walk keep-out at ({x:.0f},{y:.0f})")
                return False
        except Exception as e:  # noqa: BLE001
            log(f"  note: rw_keepout check failed ({e}); relying on city_clear")
            break
        if in_shipping_lane(x, y):
            log(f"skip {name}: in the ship channel at ({x:.0f},{y:.0f})")
            return False
    x0, x1, y0, y1 = f.aabb(*FOOT)
    for zname, zx0, zx1, zy0, zy1 in EXCL:
        if rect_overlap((x0, x1, y0, y1), (zx0, zx1, zy0, zy1)):
            log(f"skip {name}: footprint touches {zname}")
            return False
    if not clear.is_clear(x0, x1, y0, y1, WZ - 220.0, DECK + 330.0, margin=MARGIN,
                          what=f"sauna dock {name} at ({cx:.0f},{cy:.0f})"):
        return False
    return True


# ------------------------------------------------------------------ small pieces (all in a Frame)
def bollard_lantern(f, lx, ly):
    """A short deck bollard lantern: dark base, steel post, warm globe, cap."""
    f.cyl("bollard_base", "dark_metal", lx, ly, 0.0, 8.0, 13.0)
    f.cyl("bollard_post", "steel", lx, ly, 8.0, 78.0, 4.5)
    f.ell("bulb_bollard", "bulb", lx, ly, 88.0, 10.0, 10.0, 12.0)
    f.cyl("bollard_cap", "dark_metal", lx, ly, 96.0, 104.0, 14.0)
    count("bollard lanterns")


def lounge_chair(f, cushion_mk, lx, ly, face):
    """A lounge chair facing `face` (its local +lx): legs, frame, cushion, stepped back."""
    g = f.sub(lx, ly, face)
    for sx in (-30.0, 30.0):
        for sy in (-26.0, 26.0):
            g.box("lounge_leg", "dark_metal", sx, sy, 10.0, 5.0, 5.0, 20.0)
    g.slab("lounge_frame", "timber_dark", -36.0, 36.0, -32.0, 32.0, 20.0, 26.0)
    g.slab("lounge_cushion", cushion_mk, -34.0, 34.0, -30.0, 30.0, 26.0, 40.0)
    g.box("lounge_back", cushion_mk, -40.0, 0.0, 54.0, 12.0, 60.0, 28.0)
    g.box("lounge_back", cushion_mk, -50.0, 0.0, 78.0, 12.0, 60.0, 24.0)
    g.box("lounge_frame", "timber_dark", -42.0, 0.0, 40.0, 16.0, 62.0, 6.0)
    count("lounge chairs")


def side_table(f, lx, ly):
    """A small round side table between lounge chairs, with a lantern on it."""
    f.cyl("side_table_foot_c", "dark_metal", lx, ly, 0.0, 5.0, 16.0)
    f.cyl("side_table_stem_c", "dark_metal", lx, ly, 5.0, 52.0, 3.0)
    f.cyl("side_table_top_c", "stone_pale", lx, ly, 52.0, 57.0, 27.0)
    f.cyl("lantern_base_c", "dark_metal", lx, ly, 57.0, 59.0, 6.5)
    f.cyl("glass_lantern", "glass", lx, ly, 59.0, 75.0, 5.5)
    f.cyl("bulb_lantern_flame", "flame", lx, ly, 60.0, 66.0, 2.0)
    f.cyl("lantern_cap_c", "dark_metal", lx, ly, 75.0, 76.5, 5.0)
    count("side tables")


def planter(f, lx, ly):
    """A square stone planter with soil and two leafy shrubs, standing on the deck."""
    f.box("planter_lip", "stone_dark", lx, ly, 6.0, 124.0, 124.0, 12.0)
    f.box("planter_body", "stone_pale", lx, ly, 32.0, 108.0, 108.0, 52.0)
    f.box("planter_soil", "soil", lx, ly, 58.0, 64.0, 92.0, 92.0)
    f.ell("leaf_shrub", "leaf", lx, ly, 88.0, 44.0, 44.0, 34.0)
    f.ell("leaf_shrub", "leaf", lx + 20.0, ly - 14.0, 104.0, 30.0, 30.0, 24.0)
    count("planters")


def festoon(f, p0, p1, sag=42.0):
    """A sagging festoon wire with warm bulbs between two frame-local points (lx, ly, lz)."""
    w0, w1 = f.at3(*p0), f.at3(*p1)
    ln = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    n = max(4, int(math.ceil(ln / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    w0[2] + (w1[2] - w0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "dark_metal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0,
                (a[2] + c[2]) / 2.0, math.hypot(hl, c[2] - a[2]), 1.4, 1.4,
                math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])),
                -math.degrees(math.atan2(c[2] - a[2], hl)), 0.0)
    for p in pts[1:-1]:
        f.b.cyl("festoon_drop", "dark_metal", p[0], p[1], p[2] - 6.0, p[2], 1.6)
        f.b.ell("bulb_festoon", "bulb", p[0], p[1], p[2] - 11.0, 4.2, 4.2, 5.8)
    count("festoon spans")


# ------------------------------------------------------------------ the sauna cabin
def sauna_cabin(f, tag, name):
    """The wooden sauna at the rear end, centred (-630,-180), front face lx -300 facing the
    deck: plinth, floor, battened walls, glazed front and door, benches, heater, roof, sign."""
    # plinth and floor
    f.box("sauna_plinth", "stone_dark", -630.0, -180.0, 5.0, 680.0, 640.0, 10.0)
    f.box("sauna_floor", "timber_dark", -630.0, -180.0, 13.0, 660.0, 620.0, 6.0)
    # rear wall (lx -950..-930, full cabin width) and side walls (outer faces ly -480 / +120)
    f.box("sauna_rear_wall", "timber_mid", -940.0, -180.0, 133.0, 20.0, 600.0, 234.0)
    for sgn, cyy in ((-1.0, -470.0), (1.0, 110.0)):
        f.box("sauna_side_wall", "timber_light", -630.0, cyy, 133.0, 640.0, 20.0, 234.0)
    # battens standing proud outside the rear and side faces
    for k in range(8):
        f.box("sauna_batten_rear", "timber_dark", -953.0, -445.0 + k * 76.0, 133.0, 6.0, 12.0, 228.0)
    for sgn, cyy in ((-1.0, -483.0), (1.0, 123.0)):
        for k in range(7):
            f.box("sauna_batten_side", "timber_dark", -880.0 + k * 84.0, cyy, 133.0, 12.0, 6.0, 228.0)
    # glazed front on plane lx -300: sill, header, posts, glass bays, centre glass door
    f.box("sauna_sill", "timber_dark", -300.0, -180.0, 28.0, 16.0, 600.0, 24.0)
    f.box("sauna_header", "timber_dark", -300.0, -180.0, 234.0, 16.0, 600.0, 32.0)
    posts = (-465.0, -315.0, -225.0, -135.0, -45.0, 105.0)
    for rel_ly in posts:
        f.box("sauna_front_post", "dark_metal", -300.0, rel_ly, 129.0, 14.0, 14.0, 178.0)
    for a_, b_ in ((-465.0, -315.0), (-315.0, -225.0), (-135.0, -45.0), (-45.0, 105.0)):
        f.box("glass_sauna_bay", "glass", -300.0, (a_ + b_) / 2.0, 129.0, 4.0, (b_ - a_) - 14.0, 178.0)
    # door bay (posts -225/-135, opening 76 wide): glass door, rails, handle on mounts
    f.box("glass_sauna_door", "glass", -300.0, -180.0, 128.0, 4.0, 72.0, 164.0)
    f.box("sauna_door_rail", "dark_metal", -300.0, -180.0, 48.0, 10.0, 90.0, 10.0)
    f.box("sauna_door_rail", "dark_metal", -300.0, -180.0, 206.0, 10.0, 90.0, 10.0)
    f.cyl("sauna_door_handle", "steel", -290.0, -152.0, 95.0, 135.0, 2.5)
    for hz in (102.0, 128.0):
        f.box("sauna_handle_mount", "steel", -295.0, -152.0, hz, 10.0, 3.0, 3.0)
    # interior, glimpsed through the glass: backrest slats, two bench tiers, heater and stones
    for zc in (130.0, 156.0, 182.0):
        f.box("sauna_backrest", "timber_light", -924.0, -180.0, zc, 6.0, 520.0, 12.0)
    f.box("sauna_bench_upper", "timber_light", -825.0, -180.0, 104.0, 110.0, 520.0, 8.0)
    f.box("sauna_bench_lower", "timber_light", -712.0, -180.0, 60.0, 100.0, 520.0, 8.0)
    for py in (-400.0, 40.0):
        f.box("sauna_bench_support", "timber_dark", -825.0, py, 58.0, 84.0, 14.0, 92.0)
        f.box("sauna_bench_support", "timber_dark", -712.0, py, 32.0, 76.0, 14.0, 52.0)
    f.box("sauna_heater", "dark_metal", -375.0, -395.0, 48.0, 55.0, 55.0, 64.0)
    for dx, dy in ((-12.0, -10.0), (12.0, -8.0), (0.0, 12.0), (-10.0, 14.0), (14.0, 12.0)):
        f.ell("sauna_heater_stone", "stone_dark", -375.0 + dx, -395.0 + dy, 88.0, 15.0, 13.0, 11.0)
    f.cyl("sauna_flue", "steel", -375.0, -395.0, 80.0, 256.0, 5.0)
    # roof: overhanging slab, fascia round the edge, raised cap, vent stack
    f.slab("sauna_roof", "timber_dark", -990.0, -270.0, -510.0, 150.0, 250.0, 262.0)
    f.box("sauna_fascia", "dark_metal", -986.0, -180.0, 250.0, 8.0, 660.0, 24.0)
    f.box("sauna_fascia", "dark_metal", -274.0, -180.0, 250.0, 8.0, 660.0, 24.0)
    for cyy in (-506.0, 146.0):
        f.box("sauna_fascia", "dark_metal", -630.0, cyy, 250.0, 720.0, 8.0, 24.0)
    f.box("sauna_roof_cap", "dark_metal", -630.0, -180.0, 266.0, 300.0, 380.0, 8.0)
    f.cyl("sauna_vent", "steel", -800.0, -350.0, 270.0, 310.0, 9.0)
    f.cyl("sauna_vent_cap", "dark_metal", -800.0, -350.0, 310.0, 318.0, 15.0)
    # wall lantern by the door and the lit name board on the header face
    f.box("bulb_sauna_lantern", "bulb", -290.0, 105.0, 200.0, 8.0, 12.0, 20.0)
    f.box("sauna_name_board", "sign_panel", -288.0, -180.0, 234.0, 6.0, 360.0, 22.0)
    size = min(15.0, 320.0 / max(1.0, len(name) * 0.72))
    f.text(f"psdx_sign_{tag}", name, -282.0, -180.0, 234.0, 0.0, size,
           unreal.Color(r=255, g=238, b=205, a=255))
    # steel bucket with a ladle resting across it, just outside the door
    f.cyl("sauna_bucket", "steel", -235.0, -415.0, 0.0, 34.0, 16.0)
    f.box("sauna_ladle", "timber_light", -235.0, -415.0, 37.0, 64.0, 3.0, 3.0, yaw=35.0)
    count("saunas")


# ------------------------------------------------------------------ plunge tub, shower, bench
def plunge_tub(f):
    """The cold plunge tub amidships (+ly side), outer lx -100..460, ly 90..570: stone walls,
    pale coping, steps on the rear side, a ladder on the walkway side, cold water, ice discs."""
    f.box("tub_wall", "stone_pale", 180.0, 99.0, 39.0, 560.0, 18.0, 78.0)
    f.box("tub_wall", "stone_pale", 180.0, 561.0, 39.0, 560.0, 18.0, 78.0)
    f.box("tub_wall", "stone_pale", -91.0, 330.0, 39.0, 18.0, 462.0, 78.0)
    f.box("tub_wall", "stone_pale", 451.0, 330.0, 39.0, 18.0, 462.0, 78.0)
    f.slab("tub_coping", "white_paint", -118.0, 478.0, 72.0, 106.0, 78.0, 88.0)
    f.slab("tub_coping", "white_paint", -118.0, 478.0, 554.0, 588.0, 78.0, 88.0)
    f.slab("tub_coping", "white_paint", -118.0, -84.0, 106.0, 554.0, 78.0, 88.0)
    f.slab("tub_coping", "white_paint", 444.0, 478.0, 106.0, 554.0, 78.0, 88.0)
    f.box("tub_floor", "stone_dark", 180.0, 330.0, 31.0, 524.0, 424.0, 10.0)
    f.box("plunge_water_tub", "plunge_water", 180.0, 330.0, 59.0, 524.0, 424.0, 10.0)
    # entry steps on the rear (-lx) side, butted to the coping outer face at lx -118
    f.box("tub_step_high", "timber_dark", -148.0, 330.0, 45.0, 60.0, 150.0, 30.0)
    f.box("tub_step_low", "timber_dark", -208.0, 330.0, 15.0, 60.0, 150.0, 30.0)
    # ladder on the walkway (-ly) side: rails stand on the deck outside the coping (face ly 72)
    for lx_r in (140.0, 220.0):
        f.cyl("tub_ladder_rail", "steel", lx_r, 49.0, 0.0, 108.0, 2.6)
    for zc in (24.0, 54.0, 84.0):
        f.box("tub_ladder_rung", "steel", 180.0, 49.0, zc, 76.0, 4.0, 4.0)
    # ice discs on the cold water and a curl of steam off the warm edge of the coping
    for dx, dy in ((-120.0, -60.0), (60.0, 40.0), (150.0, -90.0), (-40.0, 110.0)):
        f.ell("tub_ice", "towel", 180.0 + dx, 330.0 + dy, 65.0, 22.0, 15.0, 2.5)
    for dx, dy, rx in ((0.0, 0.0, 90.0), (110.0, 90.0, 60.0)):
        f.ell("steam_tub_wisp", "steam", 180.0 + dx, 330.0 + dy, 78.0, rx, rx * 0.7, 6.0)
    count("plunge tubs")


def rain_shower(f, lx, ly):
    """An outdoor rain shower in the centre walkway: post, arm over a dark drip pad, head disc."""
    f.cyl("shower_pad", "stone_dark", lx, ly, 0.0, 3.0, 52.0)
    f.cyl("shower_post", "steel", lx - 40.0, ly, 0.0, 232.0, 4.0)
    f.box("shower_base", "dark_metal", lx - 40.0, ly, 5.0, 26.0, 26.0, 10.0)
    f.box("shower_arm", "steel", lx - 20.0, ly, 230.0, 48.0, 6.0, 6.0)
    f.cyl("shower_head", "dark_metal", lx + 2.0, ly, 220.0, 232.0, 16.0)
    count("rain showers")


def towel_bench(f, lx, ly):
    """A towel bench in the sauna-front walkway: stone seat on legs, rolled towels, a stack."""
    for dx in (-18.0, 18.0):
        for dy in (-95.0, 95.0):
            f.box("towel_bench_leg", "dark_metal", lx + dx, ly + dy, 21.0, 8.0, 8.0, 42.0)
    f.box("towel_bench_seat", "stone_pale", lx, ly, 46.0, 52.0, 260.0, 8.0)
    for dy in (-80.0, -8.0, 40.0):
        f.ell("towel_roll", "towel", lx, ly + dy, 60.0, 11.0, 32.0, 11.0)
    for k in range(3):
        f.box("towel_stack", "towel", lx, ly + 95.0, 53.5 + k * 8.0, 40.0, 44.0, 7.0)
    count("towel benches")


# ------------------------------------------------------------------ fire-pit lounge
def fire_lounge(f):
    """The fire-pit lounge at the front end under a slatted pergola: mat, pit with coals,
    flames and logs, four chairs facing the pit, a side table, festoons under the beams."""
    f.slab("lounge_mat", "mat_dark", 380.0, 860.0, -460.0, 20.0, 0.0, 2.0)
    # pergola posts, beams and slats over the lounge (posts inside the mat corners)
    for px, py in ((400.0, -400.0), (400.0, 0.0), (830.0, -400.0), (830.0, 0.0)):
        f.cyl("pergola_base", "stone_dark", px, py, 2.0, 10.0, 13.0)
        f.cyl("pergola_post", "timber_dark", px, py, 10.0, 252.0, 5.0)
    for py in (-400.0, 0.0):
        f.box("pergola_beam", "timber_dark", 615.0, py, 256.0, 470.0, 10.0, 12.0)
        f.box("led_pergola_beam", "led", 615.0, py, 249.0, 460.0, 2.0, 2.0)
    for px in (400.0, 830.0):
        f.box("pergola_beam", "timber_dark", px, -200.0, 262.0, 10.0, 420.0, 10.0)
    lx = 412.0
    while lx <= 828.0:
        f.box("pergola_slat", "timber_light", lx, -200.0, 268.0, 12.0, 440.0, 6.0)
        lx += 42.0
    # the pit
    f.cyl("pit_base", "dark_metal", 620.0, -220.0, 2.0, 8.0, 34.0)
    f.cyl("pit_bowl", "dark_metal", 620.0, -220.0, 8.0, 34.0, 48.0)
    f.cyl("pit_rim", "stone_dark", 620.0, -220.0, 32.0, 38.0, 52.0)
    f.ell("pit_coals", "coal", 620.0, -220.0, 36.0, 36.0, 36.0, 7.0)
    f.ell("flame_pit_main", "flame", 620.0, -220.0, 46.0, 17.0, 17.0, 13.0)
    f.ell("flame_pit_side", "flame", 605.0, -205.0, 43.0, 9.0, 9.0, 9.0)
    f.ell("flame_pit_side", "flame", 636.0, -233.0, 43.0, 9.0, 9.0, 9.0)
    for k, ang in enumerate((15.0, 75.0, 135.0)):
        f.box("pit_log", "coal", 620.0, -220.0, 40.0 + k * 5.0, 68.0, 9.0, 8.0, yaw=ang)
    # four chairs facing the pit + a side table between two of them
    lounge_chair(f, "cushion_sage", 515.0, -220.0, 0.0)
    lounge_chair(f, "cushion_cream", 725.0, -220.0, 180.0)
    lounge_chair(f, "cushion_teal", 620.0, -115.0, -90.0)
    lounge_chair(f, "cushion_sage", 620.0, -325.0, 90.0)
    side_table(f, 742.0, -118.0)
    # festoon strings under the pergola, corner post to corner post
    festoon(f, (400.0, -400.0, 246.0), (830.0, 0.0, 246.0))
    festoon(f, (400.0, 0.0, 246.0), (830.0, -400.0, 246.0))
    count("fire-pit lounges")


# ------------------------------------------------------------------ rails and the plunge ladder
def deck_rails(f):
    """Steel rails (posts, top/mid/bottom rails) round all four edges. Open only at the front
    plunge-ladder bay (ly 170..310 on the +lx edge) and the midships boarding gap in the -ly
    side rail (lx 85..265). Corner posts are shared between edges (placed once)."""
    placed = set()

    def post(lx, ly):
        key = (round(lx), round(ly))
        if key in placed:
            return
        placed.add(key)
        f.cyl("rail_post", "steel", lx, ly, 0.0, 105.0, 3.0)
        count("rail posts")

    def run(along_x, fixed, stations, skip=None):
        for s in stations:
            if along_x:
                post(s, fixed)
            else:
                post(fixed, s)
        for a_, b_ in zip(stations, stations[1:]):
            mid = (a_ + b_) / 2.0
            if skip is not None and skip[0] <= mid <= skip[1]:
                continue
            gap = b_ - a_
            if along_x:
                f.box("rail_top", "steel", mid, fixed, 102.0, gap, 7.0, 6.0)
                f.box("rail_mid", "steel", mid, fixed, 57.0, gap, 5.0, 4.0)
                f.box("rail_low", "steel", mid, fixed, 14.0, gap, 5.0, 4.0)
            else:
                f.box("rail_top", "steel", fixed, mid, 102.0, 7.0, gap, 6.0)
                f.box("rail_mid", "steel", fixed, mid, 57.0, 5.0, gap, 4.0)
                f.box("rail_low", "steel", fixed, mid, 14.0, 5.0, gap, 4.0)
            count("rail bays")

    front_st = (-585.0, -400.0, -200.0, 0.0, 170.0, 310.0, 450.0, 585.0)
    rear_st = (-585.0, -400.0, -200.0, 0.0, 200.0, 400.0, 585.0)
    side_st = (-985.0, -790.0, -590.0, -390.0, -195.0, 0.0, 85.0, 265.0, 390.0, 590.0, 790.0, 985.0)
    side_st_board = (-985.0, -790.0, -590.0, -390.0, -195.0, 0.0, 85.0, 265.0, 390.0, 590.0, 790.0, 985.0)
    run(False, 985.0, front_st, skip=(170.0, 310.0))     # front (+lx): plunge-ladder gap
    run(False, -985.0, rear_st)                          # rear (-lx, behind the cabin): full rail
    run(True, 585.0, side_st)                            # +ly side: full rail
    run(True, -585.0, side_st_board, skip=(85.0, 265.0))  # -ly side: boarding gap
    count("deck rails")


def plunge_ladder(f):
    """The plunge ladder into the bay at the front (+lx) edge, centred ly 240: two steel rails
    just outside the deck edge run from grab height down below the waterline, grab bars tie
    them back to deck stanchions, rungs run the whole drop, wet pad at the foot on deck."""
    for ly_r in (205.0, 275.0):
        f.cyl("plunge_rail", "steel", 1045.0, ly_r, -150.0, 150.0, 3.0)
        f.cyl("plunge_stanchion", "steel", 985.0, ly_r, 0.0, 150.0, 3.0)
        f.box("plunge_grab", "steel", 1015.0, ly_r, 147.0, 66.0, 6.0, 6.0)
        f.box("plunge_grab_low", "steel", 1015.0, ly_r, 60.0, 66.0, 5.0, 5.0)
    for zc in (-120.0, -85.0, -50.0, -15.0, 20.0, 55.0, 90.0, 125.0):
        f.box("plunge_rung", "steel", 1045.0, 240.0, zc, 76.0, 4.0, 4.0, yaw=90.0)
    f.box("plunge_pad", "stone_dark", 958.0, 240.0, 1.5, 84.0, 110.0, 3.0)
    count("plunge ladders")


# ------------------------------------------------------------------ one whole dock
def build_dock(b, clear, tag, name, cx, cy, yaw):
    """One floating sauna dock: hull, deck, cabin, plunge tub + ladder, fire lounge, rails,
    piles, step pontoon, lights. Returns True when built (and claimed), False when skipped."""
    f = Frame(b, cx, cy, DECK, yaw)
    if not spot_ok(f, name, clear):
        return False

    # hull and floats under the deck (deck top is local z 0; the waterline is z -65)
    f.slab("hull", "hull", -980.0, 980.0, -560.0, 560.0, -66.0, -18.0)
    for bx in (-800.0, 0.0, 800.0):
        f.box("deck_beam", "timber_dark", bx, 0.0, -12.0, 20.0, 1220.0, 12.0)
    for sy in (-580.0, 580.0):
        f.rope_cyl("float_drum", "hull", (-980.0, sy, -48.0), (980.0, sy, -48.0), 38.0)
    # planked deck: strips butted edge to edge, alternating shades, top at local z 0
    k = 0
    ly = -600.0
    while ly < 600.0:
        mk = ("timber_light", "timber_mid", "timber_light", "timber_mid")[k % 4]
        f.box("deck_plank", mk, 0.0, ly + 13.5, -3.0, 2000.0, 27.0, 6.0)
        ly += 29.0
        k += 1
    # dark edge fascia just under the plank ends, all round
    f.box("deck_fascia", "dark_metal", 0.0, -606.0, -11.0, 2024.0, 12.0, 10.0)
    f.box("deck_fascia", "dark_metal", 0.0, 606.0, -11.0, 2024.0, 12.0, 10.0)
    f.box("deck_fascia_end", "dark_metal", -1006.0, 0.0, -11.0, 12.0, 1224.0, 10.0)
    f.box("deck_fascia_end", "dark_metal", 1006.0, 0.0, -11.0, 12.0, 1224.0, 10.0)

    sauna_cabin(f, tag, name)
    plunge_tub(f)
    rain_shower(f, -60.0, -120.0)
    towel_bench(f, -170.0, -330.0)
    # storage box with a lid, east of the cabin front corner
    f.box("storage_box", "timber_dark", -220.0, 180.0, 22.0, 120.0, 60.0, 44.0)
    f.box("storage_lid", "timber_mid", -220.0, 180.0, 47.0, 128.0, 66.0, 6.0)
    fire_lounge(f)
    deck_rails(f)
    plunge_ladder(f)

    # planters at the corners the cabin, tub and pergola leave clear
    planter(f, 900.0, -480.0)
    planter(f, 900.0, 480.0)
    planter(f, -900.0, 470.0)
    # bollard lanterns flanking the boarding gap, and at the plunge ladder
    bollard_lantern(f, 85.0, -540.0)
    bollard_lantern(f, 265.0, -540.0)
    bollard_lantern(f, 940.0, 120.0)

    # boarding step pontoon just off the -ly side rail gap, with connector bars to the deck
    f.box("board_step", "timber_dark", 180.0, -692.0, -23.0, 190.0, 140.0, 18.0)
    for lx_c in (120.0, 240.0):
        f.box("board_link", "dark_metal", lx_c, -630.0, -12.0, 8.0, 70.0, 5.0)
    f.rope_cyl("board_float", "hull", (100.0, -692.0, -52.0), (260.0, -692.0, -52.0), 30.0)

    # mooring: four piles outside the corners, down into the water, capped, roped to deck
    # bollards placed on clear deck (never in a planter, the cabin or the pergola posts)
    for px, py, ex, ey in ((-1150.0, -750.0, -700.0, -540.0), (-1150.0, 750.0, -880.0, 350.0),
                           (1150.0, -750.0, 880.0, -350.0), (1150.0, 750.0, 880.0, 350.0)):
        f.cyl("moor_pile", "hull", px, py, -300.0, 90.0, 18.0)
        f.cyl("moor_cap", "dark_metal", px, py, 90.0, 98.0, 21.0)
        f.cyl("moor_bollard", "dark_metal", ex, ey, 0.0, 26.0, 7.0)
        f.cyl("moor_bollard_cap", "steel", ex, ey, 26.0, 30.0, 8.5)
        f.rope_cyl("moor_rope", "rope", (px, py, 70.0), (ex, ey, 28.0), 3.5)
    # fenders hanging on both long edges, clear of the boarding step
    for py in (-612.0, 612.0):
        for px in (-700.0, -250.0, 450.0, 800.0):
            if py < 0 and 40.0 < px < 320.0:
                continue
            f.box("fender", "white_paint", px, py, -38.0, 55.0, 16.0, 70.0)

    # warm light over the sauna front and over the fire pit
    f.light(f"psdx_light_sauna_{tag}", -160.0, -180.0, 210.0, 260.0, 950.0)
    f.light(f"psdx_light_fire_{tag}", 620.0, -220.0, 150.0, 380.0, 900.0)

    x0, x1, y0, y1 = f.aabb(*FOOT)
    clear.claim(x0, x1, y0, y1, WZ - 220.0, DECK + 330.0)
    count("docks")
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, deck top {DECK:.0f}")
    return True


def clear_old():
    """Destroy only this job's own actors from a previous run. Called after the materials are
    made, so a materials failure leaves the old build intact."""
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for tag, name, cx, cy, yaw in DOCKS:
        if build_dock(b, clear, tag, name, cx, cy, yaw):
            made += 1
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(DOCKS)} sauna docks; skipped {len(DOCKS) - made} blocked spots")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_sauna_docks")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[psdx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
