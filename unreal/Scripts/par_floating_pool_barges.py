"""1034. par_floating_pool_barges (prefix pfpbx_, folder City/Paradise/PoolBarges).

Job (unreal/Jobs/SWARM.md, table row 1034, word for word): "Floating pool barges: pool barges
moored in the bay with a bar, loungers and a gangway to the quay".

Governing rules (SWARM.md add-only hangouts + RULES.md city build-out): additions only, destroy
only pfpbx_* actors from a previous run, every spot checked with Scripts/city_clear.py before
placing and claimed after, stand on clear.ground(x, y) for the gangway landing (deck height is
the traced bay water surface WZ -3750, tower_city_bay.WZ), skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces and every boat lane. No final pass.

What it builds (up to four pool barges, each found at run time: preferred centre first, then
offsets along the quay and offshore, nearest first; the first candidate passing every check
wins its quay, a quay with no passing candidate is logged and skipped): a steel pontoon barge
(28 x 16 m, deck 75 cm over the water, boot stripe at the waterline, rub strake, porthole glow
dots, deck-edge LED lines) moored parallel to a quay with its gangway side (+ly) toward the
quay, carrying
  - a rectangular pool amidships let into the deck: pale coping ring, turquoise water surface
    10 cm below the coping top, an entry bench breaking the surface at the stern end, a steel
    ladder on the quay-side coping, warm LED strips at the waterline, two float mats and a
    beach ball, and a small canopy umbrella standing in the bow corner of the pool;
  - a stern deck bar under a slatted pergola: granite counter with marble top, LED line,
    footrail and brackets, back bar with mirror glass, two lit bottle shelves, five stools,
    three pendants, and the barge's lit invented name on the pergola header facing the pool;
  - four loungers with cushions, pillows and towels along the open-water side facing the bay,
    two umbrellas over them, side tables with lanterns;
  - two sunpads with a lantern table on the bow deck, a bow swim ladder down to the bay water,
    a rain shower on the quay walkway, planters and two palm planters at the bow corners,
    festoon string lights on corner posts, railings round the deck (open only at the gangway
    and the swim ladder), a lifebuoy on the stern rail, navigation lights, mooring piles with
    rope lines to deck bollards, fenders, and warm shadowless point lights over the bar and
    the bow deck;
  - an inclined steel gangway from the deck's quay edge to a traced dry quay landing (cleated
    tread plate on stringers, hinge plate, handrail posts with top and mid rails, bollard
    lanterns at the root): the tread meets the deck at the root and rests on the quay at the
    landing end, so the slope is whatever the traced landing height makes it. As on the bay
    piers, the quay rail still runs across the gangway head; this script touches nothing
    existing, so the PC opens a gate there.

Where (preferred centre, yaw deg; local +lx is the barge's long axis toward the bow, +ly is the
gangway/quay side, deck edge 700 cm off the quay face):
  NW quay (west bank of water B, quay face x -2500): "LAZY TIDE" (-1000, 9200, 90);
  north quay (south shore of water B, quay face y 6500): "AZURE DRIFT" (1200, 8000, 180);
  north pad south face (slab face y 24000): "SOLACE POOL CLUB" (0, 22500, 0);
  west quay (bay boardwalk, quay face x 6500): "CORAL CURRENT" (8000, -50, 90).
The west quay is the tightest stretch (bay piers, swim platforms and the boardwalk pier stand
off it), so that barge is searched last and may be skipped cleanly with the reason logged.

Siting, checked for every candidate before anything is queued: traced landing ground at the
gangway foot (clear.ground, dry land above or below the water band, never the water surface
itself, drop within -320..260 cm of deck level), bay water under the deck corners and centre,
the River Walk keep-out (rw_keepout.py), the ship-channel lane (city_ocean.py's heading, as
par_swim_platforms.py checks it), hard exclusion rectangles for the neighbouring floating jobs
(marina, port search water, party barges, floating cinema barges, island clubs, swim platforms,
bay piers, boardwalk pier, floating spas, lagoon villas, sunset piers, water taxis, boat spots
and the far-shore slabs), and city_clear.Clearance boxes (allow_water=True, as every over-water
bay job from 29 on does): the deck-and-piles box with the usual 50 cm margin, and the
gangway-over-water box edge-on at the quay face with margin 0 at tread height. All checks pass
first, then the barge is queued and both boxes are claimed together.

Helpers read and reused: city_clear.py (Clearance for every box, ground() for the landing) and
rw_keepout.py (every candidate point), and the builders of par_party_barges.py (Batch/Frame
instancing in the same proven form, pontoon hull look, bar with bottle shelves, festoon strands,
TextRender signs, shadowless warm lights, mooring piles with ropes and fenders). Everything is
instanced: one ISM actor per part and material. New flat materials only in
/Game/City/Paradise/PoolBarges (made here, loaded if they already exist); engine shapes only.

Safety: the ONLY actors ever destroyed are pfpbx_* from a previous run of this script, destroyed
after every material is built, so a failure leaves the old build intact. Nothing existing is
moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_floating_pool_barges.py"
Log: par_floating_pool_barges.txt next to this script. Never saves. Safe to re-run (destroys
only pfpbx_* first). Units are cm, z is up. Water surface z -3750.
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

P = "pfpbx_"
FOLDER = "City/Paradise/PoolBarges"
ASSETS = "/Game/City/Paradise/PoolBarges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = -3750.0            # bay water surface (tower_city_bay.WZ)
DECK = WZ + 75.0        # barge deck top, 75 cm over the water
MARGIN = 50.0           # cm clearance margin on the deck box

BL = 1400.0             # barge half length (lx)
BW = 800.0              # barge half width (ly)
GANG_LX = 1100.0        # gangway centre along lx (bow deck, quay side)
GANG_W = 150.0          # gangway tread width
GANG_LAND_IN = 250.0    # how far the tread rests inland past the quay face
POOL_LX0, POOL_LX1 = -700.0, 900.0     # pool opening, lx
POOL_LY0, POOL_LY1 = -350.0, 450.0     # pool opening, ly

L = []
STAT = {}
TEXT_Q = []             # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []            # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pfpbx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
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
        raise RuntimeError(f"mesh for {label} did not load")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below is still cleaned up on the next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "glass", "flame", "navlite",
             "pool_water", "porthole")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +lx along the barge (stern -1400 .. bow +1400), +ly toward the quay side,
    z up from oz (the deck top); yaw is the barge heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


def spawn_texts():
    n = 0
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
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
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
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials (ours only)
# key: (name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("M_Pfpbx_DeckPave", (0.40, 0.41, 0.42), 0.65, 0.0, 0.0),
    "joint": ("M_Pfpbx_Joint", (0.07, 0.07, 0.08), 0.80, 0.0, 0.0),
    "hull": ("M_Pfpbx_HullSteel", (0.15, 0.16, 0.18), 0.45, 0.85, 0.0),
    "white": ("M_Pfpbx_White", (0.85, 0.86, 0.87), 0.35, 0.0, 0.0),
    "dark": ("M_Pfpbx_DarkMetal", (0.09, 0.10, 0.11), 0.45, 0.80, 0.0),
    "black": ("M_Pfpbx_Black", (0.015, 0.015, 0.016), 0.50, 0.0, 0.0),
    "steel": ("M_Pfpbx_Steel", (0.55, 0.57, 0.60), 0.30, 0.90, 0.0),
    "glass": ("M_Pfpbx_Glass", (0.03, 0.05, 0.08), 0.06, 0.30, 0.0),
    "granite": ("M_Pfpbx_Granite", (0.03, 0.03, 0.035), 0.20, 0.0, 0.0),
    "marble": ("M_Pfpbx_Marble", (0.87, 0.87, 0.85), 0.15, 0.0, 0.0),
    "coping": ("M_Pfpbx_Coping", (0.80, 0.82, 0.80), 0.25, 0.0, 0.0),
    "tile": ("M_Pfpbx_PoolTile", (0.45, 0.68, 0.72), 0.30, 0.0, 0.0),
    "pool_water": ("M_Pfpbx_PoolWater", (0.08, 0.50, 0.58), 0.08, 0.0, 0.45),
    "led": ("M_Pfpbx_LedGlow", (1.0, 0.72, 0.42), 0.50, 0.0, 9.0),
    "bulb": ("M_Pfpbx_Bulb", (1.0, 0.80, 0.55), 0.40, 0.0, 11.0),
    "wire": ("M_Pfpbx_Wire", (0.02, 0.02, 0.02), 0.60, 0.0, 0.0),
    "flame": ("M_Pfpbx_Flame", (0.85, 0.42, 0.08), 0.30, 0.0, 3.0),
    "bottle": ("M_Pfpbx_BottleGlass", (0.05, 0.12, 0.09), 0.12, 0.0, 0.0),
    "amber": ("M_Pfpbx_LiqAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.0),
    "greenliq": ("M_Pfpbx_LiqGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.7),
    "leaf": ("M_Pfpbx_Leaf", (0.04, 0.09, 0.03), 0.65, 0.0, 0.0),
    "bark": ("M_Pfpbx_Bark", (0.13, 0.13, 0.13), 0.90, 0.0, 0.0),
    "soil": ("M_Pfpbx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "cushion": ("M_Pfpbx_Cushion", (0.76, 0.75, 0.72), 0.90, 0.0, 0.0),
    "towel": ("M_Pfpbx_Towel", (0.92, 0.92, 0.90), 0.95, 0.0, 0.0),
    "accent_teal": ("M_Pfpbx_FabricTeal", (0.04, 0.34, 0.37), 0.85, 0.0, 0.0),
    "accent_coral": ("M_Pfpbx_FabricCoral", (0.82, 0.32, 0.22), 0.85, 0.0, 0.0),
    "accent_navy": ("M_Pfpbx_FabricNavy", (0.04, 0.09, 0.28), 0.85, 0.0, 0.0),
    "fender": ("M_Pfpbx_Fender", (0.78, 0.79, 0.80), 0.50, 0.0, 0.0),
    "rope": ("M_Pfpbx_Rope", (0.70, 0.69, 0.66), 0.90, 0.0, 0.0),
    "sign": ("M_Pfpbx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.20, 0.12),
    "navred": ("M_Pfpbx_NavRed", (0.90, 0.05, 0.03), 0.40, 0.0, 6.0),
    "navgrn": ("M_Pfpbx_NavGreen", (0.03, 0.80, 0.10), 0.40, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    M = {}
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} made (or re-made) in {ASSETS}; engine meshes loaded")
    return M


# ------------------------------------------------------------------ small furniture
def lantern(f, M, lx, ly, z):
    f.cyl("lantern_base", M["black"], lx, ly, z, z + 1.5, 6.5)
    f.cyl("lantern_glass", M["glass"], lx, ly, z + 1.5, z + 16.0, 5.5)
    f.cyl("lantern_flame", M["flame"], lx, ly, z + 2.0, z + 8.0, 2.0)
    f.cyl("lantern_cap", M["black"], lx, ly, z + 16.0, z + 17.5, 5.0)


def side_table(f, M, lx, ly, with_lantern=False):
    f.cyl("table_base", M["dark"], lx, ly, 0.0, 5.0, 17.0)
    f.cyl("table_stem", M["dark"], lx, ly, 5.0, 52.0, 3.0)
    f.cyl("table_top", M["marble"], lx, ly, 52.0, 56.0, 27.0)
    if with_lantern:
        lantern(f, M, lx, ly, 56.0)


def lounger(f, M, lx, ly, face, accent):
    """Pool lounger: head and stepped back at the sub-frame's -lx end, feet at +lx."""
    g = f.sub(lx, ly, face)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box("lounger_leg", M["dark"], sx, sy, 11.0, 6.0, 6.0, 22.0)
    g.slab("lounger_frame", M["dark"], -90.0, 90.0, -33.0, 33.0, 20.0, 25.0)
    g.slab("lounger_pad", M["cushion"], -86.0, 86.0, -30.0, 30.0, 25.0, 37.0)
    g.box("lounger_back", M["cushion"], -82.0, 0.0, 47.0, 16.0, 58.0, 20.0)
    g.box("lounger_back", M["cushion"], -90.0, 0.0, 62.0, 14.0, 58.0, 16.0)
    g.box("lounger_pillow", M[accent], -72.0, 0.0, 52.0, 12.0, 40.0, 15.0)
    g.slab("lounger_towel", M["towel"], -10.0, 64.0, -20.0, 20.0, 37.0, 40.0)
    g.rod("lounger_towelroll", M["towel"], (58.0, -20.0, 44.0), (58.0, 20.0, 44.0), 9.0)
    count("loungers")


def sunpad(f, M, lx, ly, face, accent):
    """Bow-deck sunpad, bolster at the head (-lx of its sub-frame)."""
    g = f.sub(lx, ly, face)
    for sx in (-85.0, 85.0):
        for sy in (-45.0, 45.0):
            g.box("sunpad_leg", M["dark"], sx, sy, 8.0, 8.0, 8.0, 16.0)
    g.slab("sunpad_frame", M["dark"], -95.0, 95.0, -55.0, 55.0, 16.0, 21.0)
    g.slab("sunpad_pad", M["cushion"], -92.0, 92.0, -52.0, 52.0, 21.0, 33.0)
    g.rod("sunpad_bolster", M[accent], (-78.0, -48.0, 41.0), (-78.0, 48.0, 41.0), 15.0)
    g.slab("sunpad_towel", M["towel"], -30.0, 50.0, -30.0, 30.0, 33.0, 36.0)
    count("sunpads")


def bar_stool(f, M, lx, ly):
    f.cyl("stool_base", M["dark"], lx, ly, 0.0, 3.0, 19.0)
    f.cyl("stool_stem", M["steel"], lx, ly, 3.0, 62.0, 2.6)
    f.cyl("stool_seat", M["cushion"], lx, ly, 62.0, 68.0, 21.0)


def umbrella(f, M, lx, ly, accent, rad=118.0):
    """Deck umbrella: weighted base, pole, eight pitched canopy panels with ribs and edge bulbs."""
    g = f.sub(lx, ly, 22.5)
    g.cyl("umbrella_base", M["granite"], 0.0, 0.0, 0.0, 7.0, 24.0)
    g.cyl("umbrella_pole", M["steel"], 0.0, 0.0, 4.0, 245.0, 2.4)
    slope = 15.0
    h = 210.0
    apo = rad * math.cos(math.radians(22.5))
    for k in range(8):
        a = k * 45.0
        mid = apo / 2.0
        zc = h + 4.0 + (apo - mid) * math.tan(math.radians(slope))
        x, y = mid * math.cos(math.radians(a)), mid * math.sin(math.radians(a))
        width = 2.0 * rad * math.sin(math.radians(22.5)) + 1.0
        g.box("umbrella_canopy", M[accent], x, y, zc, apo / math.cos(math.radians(slope)), width, 1.8,
              yaw=a, pitch=-slope)
        ra = a + 22.5
        rx, ry = rad * math.cos(math.radians(ra)), rad * math.sin(math.radians(ra))
        g.rod("umbrella_rib", M["dark"], (0.0, 0.0, h + 22.0), (rx * 0.97, ry * 0.97, h + 2.0), 1.2)
        g.ell("bulb_edge", M["bulb"], rx * 0.62, ry * 0.62, h + 12.0, 2.6, 2.6, 3.4)
    g.cyl("umbrella_finial", M["dark"], 0.0, 0.0, h + 33.0, h + 45.0, 5.5)
    count("umbrellas")


def planter(f, M, lx, ly, length):
    """A hollow steel planter along lx (butted walls, stone coping, three shrubs) on the deck."""
    hw = length / 2.0
    f.box("planter_wall", M["dark"], lx, ly - 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["dark"], lx, ly + 18.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["dark"], lx - hw + 2.0, ly, 28.0, 4.0, 32.0, 56.0)
    f.box("planter_wall", M["dark"], lx + hw - 2.0, ly, 28.0, 4.0, 32.0, 56.0)
    f.slab("planter_soil", M["soil"], lx - hw + 4.0, lx + hw - 4.0, ly - 16.0, ly + 16.0, 42.0, 47.0)
    f.box("planter_coping", M["granite"], lx, ly - 18.0, 58.0, length + 4.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], lx, ly + 18.0, 58.0, length + 4.0, 7.0, 4.0)
    for i, dx in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        f.ell("leaf_shrub", M["leaf"], lx + dx, ly, 70.0, 24.0, 20.0, 24.0, yaw=(i * 120.0) % 360.0)
    f.ell("bulb_shrub", M["bulb"], lx + 10.0, ly, 60.0, 3.0, 3.0, 3.0)
    count("planters")


def palm_planter(f, M, lx, ly, h=470.0):
    """A square stone planter with a segmented palm: leaning trunk, drooping frond rods, crown."""
    f.box("palm_planter", M["granite"], lx, ly, 26.0, 88.0, 88.0, 52.0)
    f.slab("palm_soil", M["soil"], lx - 36.0, lx + 36.0, ly - 36.0, ly + 36.0, 52.0, 57.0)
    lean = 28.0
    top_z = h - 52.0
    segs = 5
    segh = (top_z - 57.0) / segs
    for k in range(segs):
        cx = lx + lean * (k + 0.5) / segs
        f.cyl("palm_trunk", M["bark"], cx, ly, 57.0 + k * segh - 2.0, 57.0 + (k + 1) * segh + 2.0,
              11.0 - k * 1.3)
    tx, ty, tz = lx + lean, ly, top_z
    f.ell("leaf_crown", M["leaf"], tx, ty, tz + 6.0, 58.0, 58.0, 26.0)
    for k in range(9):
        a = math.radians(k * 40.0 + 10.0)
        f.rod("leaf_frond", M["leaf"], (tx, ty, tz + 4.0),
              (tx + 120.0 * math.cos(a), ty + 120.0 * math.sin(a), tz - 56.0), 3.0)
    for dx, dy in ((-16.0, 8.0), (12.0, -14.0), (4.0, 18.0)):
        f.ell("palm_nut", M["dark"], tx + dx, ty + dy, tz - 8.0, 9.0, 9.0, 11.0)
    count("palms")


def bottle_row_y(f, M, lx, z, ys, phase):
    for i, ly in enumerate(ys):
        liq = M["amber"] if (i + phase) % 3 else M["greenliq"]
        f.cyl("bottle_body", M["bottle"], lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", liq, lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", M["bottle"], lx, ly, z + 21.0, z + 29.0, 1.7)


def strand(b, M, f, a, b_, top=258.0):
    ax, ay = f.w(*a)
    bx, by = f.w(*b_)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ pool and bar
def pool_unit(f, M, accent):
    """The deck pool: coping ring, water 10 cm below the coping top, entry bench, ladder,
    waterline LED strips, floats, a beach ball and a canopy umbrella standing in the water."""
    f.box("pool_coping", M["coping"], -720.0, 50.0, 6.0, 40.0, 880.0, 12.0)
    f.box("pool_coping", M["coping"], 920.0, 50.0, 6.0, 40.0, 880.0, 12.0)
    f.box("pool_coping", M["coping"], 100.0, -370.0, 6.0, 1600.0, 40.0, 12.0)
    f.box("pool_coping", M["coping"], 100.0, 470.0, 6.0, 1600.0, 40.0, 12.0)
    f.box("pool_water", M["pool_water"], 100.0, 50.0, -3.0, 1600.0, 800.0, 10.0)
    # entry bench breaking the surface at the stern end of the pool
    f.box("pool_bench", M["tile"], -660.0, -200.0, -4.0, 80.0, 300.0, 20.0)
    # steel ladder on the quay-side coping: rails from below the water to grab height, rungs above it
    for lx in (465.0, 535.0):
        f.cyl("pool_ladder_rail", M["steel"], lx, 430.0, -14.0, 95.0, 3.0)
    for z in (20.0, 50.0, 80.0):
        f.rod("pool_ladder_rung", M["steel"], (465.0, 430.0, z), (535.0, 430.0, z), 4.0)
    # warm LED strips flush on the coping faces just above the waterline
    f.box("led_pool", M["led"], 100.0, 448.0, 5.0, 1500.0, 4.0, 3.0)
    f.box("led_pool", M["led"], -696.0, 50.0, 5.0, 4.0, 700.0, 3.0)
    # floats and a beach ball drifting on the surface (water top z +2)
    f.ell("pool_float", M[accent], 250.0, 80.0, 9.0, 100.0, 62.0, 7.0, yaw=15.0)
    f.ell("pool_float", M["towel"], -350.0, -160.0, 9.0, 85.0, 58.0, 7.0, yaw=-25.0)
    f.ell("pool_ball", M[accent], 580.0, -190.0, 32.0, 38.0, 38.0, 33.0)
    f.ell("pool_ballcap", M["white"], 580.0, -190.0, 60.0, 15.0, 15.0, 8.0)
    # canopy umbrella standing in the bow corner of the pool
    f.cyl("pool_umb_pole", M["steel"], 790.0, 310.0, -14.0, 200.0, 3.0)
    rad, h = 78.0, 182.0
    apo = rad * math.cos(math.radians(22.5))
    for k in range(8):
        a = k * 45.0
        mid = apo / 2.0
        zc = h + 4.0 + (apo - mid) * math.tan(math.radians(15.0))
        x, y = 790.0 + mid * math.cos(math.radians(a)), 310.0 + mid * math.sin(math.radians(a))
        width = 2.0 * rad * math.sin(math.radians(22.5)) + 1.0
        f.box("pool_umb_canopy", M[accent], x, y, zc, apo / math.cos(math.radians(15.0)), width, 1.8,
              yaw=a, pitch=-15.0)
    f.cyl("pool_umb_hub", M["dark"], 790.0, 310.0, 178.0, 188.0, 6.0)
    f.cyl("pool_umb_finial", M["dark"], 790.0, 310.0, 200.0, 210.0, 4.0)
    count("pools")


def bar_unit(f, M, tag, name):
    """The stern deck bar: counter, back bar with bottle shelves, stools, slatted pergola,
    pendants and the lit name sign on the pergola header facing the pool."""
    f.box("bar_counter", M["granite"], -990.0, 0.0, 54.0, 80.0, 1150.0, 108.0)
    f.box("bar_counter_top", M["marble"], -990.0, 0.0, 110.0, 100.0, 1190.0, 4.0)
    for ly in range(-540, 541, 90):
        f.box("bar_reveal", M["dark"], -949.0, float(ly), 55.0, 2.0, 4.0, 90.0)
    f.box("bar_led", M["led"], -948.0, 0.0, 102.0, 3.0, 1120.0, 3.0)
    f.rod("bar_footrail", M["steel"], (-918.0, -540.0, 28.0), (-918.0, 540.0, 28.0), 4.0)
    for ly in (-450.0, 0.0, 450.0):
        f.box("bar_footbracket", M["dark"], -934.0, ly, 20.0, 32.0, 4.0, 26.0)
    f.box("bar_backcab", M["granite"], -1280.0, 0.0, 52.0, 90.0, 1100.0, 104.0)
    f.box("bar_backtop", M["marble"], -1280.0, 0.0, 106.0, 110.0, 1140.0, 4.0)
    f.box("glass_mirror", M["glass"], -1228.0, 0.0, 160.0, 3.0, 1000.0, 110.0)
    for sy in (-520.0, 520.0):
        f.box("bar_shelfpost", M["dark"], -1245.0, sy, 160.0, 5.0, 5.0, 112.0)
    for z in (150.0, 192.0):
        f.slab("bar_shelf", M["granite"], -1255.0, -1210.0, -520.0, 520.0, z, z + 3.0)
    ys = [float(v) for v in range(-480, 481, 40)]
    bottle_row_y(f, M, -1232.0, 153.0, ys, 1)
    bottle_row_y(f, M, -1232.0, 195.0, ys, 2)
    for ly in (-440.0, -220.0, 0.0, 220.0, 440.0):
        bar_stool(f, M, -880.0, ly)
    # slatted pergola over the whole stern bar zone
    for px in (-1360.0, -780.0):
        for py in (-730.0, 730.0):
            f.box("bar_post", M["white"], px, py, 130.0, 9.0, 9.0, 260.0)
        f.box("bar_beam", M["white"], px, 0.0, 258.0, 10.0, 1470.0, 10.0)
    for lx in range(-1340, -799, 45):
        f.box("bar_slat", M["white"], float(lx), 0.0, 266.0, 28.0, 1470.0, 6.0)
    # lit name sign hung on the pergola header, facing the pool (+lx)
    f.box("sign_panel", M["sign"], -775.0, 0.0, 230.0, 6.0, 920.0, 54.0)
    f.box("sign_led", M["led"], -771.0, 0.0, 201.5, 2.0, 880.0, 2.0)
    size = min(17.0, 820.0 / max(1.0, len(name) * 0.78))
    f.text(f"{tag}_bar", name, -770.0, 0.0, 230.0, 0.0, size, WHITE_TEXT)
    count("signs")
    for ly in (-360.0, 0.0, 360.0):
        f.rod("bar_pendant_wire", M["black"], (-990.0, ly, 262.0), (-990.0, ly, 214.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], -990.0, ly, 206.0, 7.0, 7.0, 8.0)


def gangway_unit(f, M, gap, land_rel):
    """Inclined gangway from the deck quay edge (ly +800) to the quay landing: cleated tread
    plate on stringers in a sub-frame whose +lx runs from the deck toward the quay."""
    run = gap + GANG_LAND_IN
    g = f.sub(GANG_LX, BW, yaw=90.0)
    # hinge plate and its support brackets at the deck root
    f.box("gang_hinge", M["dark"], GANG_LX, BW + 12.0, 1.5, GANG_W + 20.0, 24.0, 3.0)
    for lx in (GANG_LX - 70.0, GANG_LX + 70.0):
        f.box("gang_bracket", M["dark"], lx, BW - 5.0, -20.0, 8.0, 30.0, 40.0)
    drop = land_rel                      # shore-end centre z minus deck-end centre z (both +3)
    slope_len = math.hypot(run, drop)
    pitch = math.degrees(math.atan2(drop, run))
    mid_z = 3.0 + land_rel / 2.0
    g.box("gang_slab", M["dark"], run / 2.0, 0.0, mid_z, slope_len, GANG_W, 6.0, pitch=pitch)
    for sgn in (-1.0, 1.0):
        g.box("gang_stringer", M["dark"], run / 2.0, sgn * 82.0, mid_z - 8.0, slope_len, 8.0, 10.0,
              pitch=pitch)
    n = max(3, int(run // 28.0))
    for i in range(1, n):
        t = i / float(n)
        g.box("gang_cleat", M["steel"], run * t, 0.0, 3.0 + land_rel * t + 4.0, 5.0, GANG_W, 2.0,
              pitch=pitch)
    # threshold plate the tread end rests on, flat on the quay
    g.box("gang_plate", M["dark"], run - 70.0, 0.0, land_rel - 0.5, 140.0, GANG_W + 20.0, 2.0)
    # handrail posts standing on the tread, top and mid rails following the slope
    for t in (0.06, 0.36, 0.66, 0.94):
        surf = 3.0 + land_rel * t
        for sgn in (-72.0, 72.0):
            g.cyl("gang_post", M["steel"], run * t, sgn, surf - 2.0, surf + 96.0, 2.6)
    for sgn in (-72.0, 72.0):
        g.rod("gang_rail", M["steel"], (0.0, sgn, 99.0), (run, sgn, land_rel + 99.0), 3.5)
        g.rod("gang_rail", M["steel"], (0.0, sgn, 55.0), (run, sgn, land_rel + 55.0), 3.0)
    # bollard lanterns flanking the root on the deck
    for lx in (GANG_LX - 110.0, GANG_LX + 110.0):
        f.cyl("bollard_base", M["dark"], lx, BW - 65.0, 0.0, 10.0, 8.0)
        f.cyl("bollard_post", M["steel"], lx, BW - 65.0, 10.0, 72.0, 3.0)
        f.ell("bulb_bollard", M["bulb"], lx, BW - 65.0, 82.0, 9.0, 9.0, 11.0)
        f.cyl("bollard_cap", M["black"], lx, BW - 65.0, 92.0, 96.0, 10.0)
    count("gangways")


# ------------------------------------------------------------------ the barge
PILES = [(-1550.0, -950.0), (-1550.0, 950.0), (1550.0, -950.0), (1550.0, 950.0)]


def build_barge(b, M, tag, name, accent, cx, cy, yaw, gap, land_rel):
    """One pool barge. Frame: lx stern -1400 .. bow +1400, ly open water -800 .. quay +800, oz deck top."""
    f = Frame(b, cx, cy, DECK, yaw)

    # hull: dark steel box floating with its boot stripe at the waterline (local z -75)
    f.slab("hull", M["hull"], -BL, BL, -BW, BW, -245.0, -14.0)
    for sy in (-BW, BW):
        f.box("hull_boot", M["white"], 0.0, sy + math.copysign(1.0, sy), -72.0, 2800.0, 2.0, 12.0)
        f.box("hull_strake", M["black"], 0.0, sy + math.copysign(4.0, sy), -38.0, 2808.0, 8.0, 16.0)
        f.box("led_deckedge", M["led"], 0.0, sy + math.copysign(2.0, sy), -6.0, 2800.0, 4.0, 3.0)
    for sx in (-BL, BL):
        f.box("hull_boot", M["white"], sx + math.copysign(1.0, sx), 0.0, -72.0, 2.0, 1600.0, 12.0)
        f.box("hull_strake", M["black"], sx + math.copysign(4.0, sx), 0.0, -38.0, 8.0, 1608.0, 16.0)
    # warm porthole dots along both hull sides
    for px in range(-1225, 1226, 350):
        for sy in (-1.0, 1.0):
            f.box("porthole_rim", M["dark"], float(px), sy * 802.0, -52.0, 20.0, 3.0, 20.0)
            f.box("porthole", M["bulb"], float(px), sy * 803.5, -52.0, 14.0, 3.0, 14.0)

    # deck slabs round the pool opening (deck top z 0), then joint strips standing 0.7 cm proud
    f.slab("deck", M["deck"], -BL, -740.0, -BW, BW, -14.0, 0.0)
    f.slab("deck", M["deck"], 940.0, BL, -BW, BW, -14.0, 0.0)
    f.slab("deck", M["deck"], -740.0, 940.0, 490.0, BW, -14.0, 0.0)
    f.slab("deck", M["deck"], -740.0, 940.0, -BW, -390.0, -14.0, 0.0)
    for ly in range(-750, 751, 150):
        f.box("deck_joint", M["joint"], -1070.0, float(ly), 0.35, 660.0, 2.5, 0.7)
        f.box("deck_joint", M["joint"], 1170.0, float(ly), 0.35, 460.0, 2.5, 0.7)
    for lx in (-1300.0, -1000.0):
        f.box("deck_joint", M["joint"], lx, 0.0, 0.35, 2.5, 1600.0, 0.7)
    for lx in (1060.0, 1360.0):
        f.box("deck_joint", M["joint"], lx, 0.0, 0.35, 2.5, 1600.0, 0.7)
    for ly in (550.0, 650.0, 750.0):
        f.box("deck_joint", M["joint"], 100.0, ly, 0.35, 1680.0, 2.5, 0.7)
    for ly in (-750.0, -650.0, -550.0, -450.0):
        f.box("deck_joint", M["joint"], 100.0, ly, 0.35, 1680.0, 2.5, 0.7)
    for lx in range(-600, 881, 280):
        f.box("deck_joint", M["joint"], float(lx), 645.0, 0.35, 2.5, 310.0, 0.7)
        f.box("deck_joint", M["joint"], float(lx), -595.0, 0.35, 2.5, 410.0, 0.7)

    pool_unit(f, M, accent)
    bar_unit(f, M, tag, name)

    # loungers along the open-water side (heads toward the pool, feet toward the rail), umbrellas between
    for lx in (-500.0, -100.0, 300.0, 700.0):
        lounger(f, M, lx, -575.0, -90.0, accent)
    umbrella(f, M, -300.0, -575.0, accent)
    umbrella(f, M, 500.0, -575.0, accent)
    side_table(f, M, -300.0, -730.0, with_lantern=True)
    side_table(f, M, 500.0, -730.0, with_lantern=True)

    # bow deck: two sunpads facing the pool, lantern table between, swim ladder at the bow face
    sunpad(f, M, 1150.0, -330.0, 180.0, accent)
    sunpad(f, M, 1150.0, 330.0, 180.0, accent)
    side_table(f, M, 1180.0, 0.0, with_lantern=True)
    for ly in (-38.0, 38.0):
        f.cyl("swim_rail", M["steel"], BL + 35.0, ly, -70.0, 98.0, 3.2)
        f.rod("swim_standoff", M["steel"], (BL, ly, 50.0), (BL + 35.0, ly, 50.0), 3.0)
    for z in (-45.0, -15.0, 15.0, 45.0, 75.0):
        f.rod("swim_rung", M["steel"], (BL + 35.0, -38.0, z), (BL + 35.0, 38.0, z), 4.0)

    # rain shower on the quay walkway below the pool's bow end
    f.cyl("shower_pad", M["dark"], 750.0, 560.0, 0.0, 3.0, 48.0)
    f.cyl("shower_post", M["steel"], 790.0, 620.0, 0.0, 235.0, 4.0)
    f.box("shower_base", M["dark"], 790.0, 620.0, 5.0, 26.0, 26.0, 10.0)
    f.rod("shower_arm", M["steel"], (790.0, 620.0, 232.0), (750.0, 560.0, 232.0), 3.5)
    f.cyl("shower_head", M["dark"], 750.0, 560.0, 222.0, 232.0, 15.0)

    # planters: low shrubs at the stern corners under the pergola, palms at the bow corners
    planter(f, M, -1250.0, -620.0, 280.0)
    planter(f, M, -1250.0, 620.0, 280.0)
    palm_planter(f, M, 1250.0, -620.0)
    palm_planter(f, M, 1250.0, 620.0)

    # rails: posts plus two rails round all four sides; gaps only at the gangway and the swim ladder
    for px in range(-1400, 1401, 200):
        f.box("rail_post", M["steel"], float(px), -790.0, 52.0, 5.0, 5.0, 105.0)
        if not (950.0 < px < 1250.0):
            f.box("rail_post", M["steel"], float(px), 790.0, 52.0, 5.0, 5.0, 105.0)
    for py in range(-800, 801, 200):
        if abs(py) > 70:
            f.box("rail_post", M["steel"], BL, float(py), 52.0, 5.0, 5.0, 105.0)
        f.box("rail_post", M["steel"], -BL, float(py), 52.0, 5.0, 5.0, 105.0)
    for hz in (100.0, 55.0):
        f.box("rail", M["steel"], 0.0, -790.0, hz, 2800.0, 5.0, 4.0)
        f.box("rail", M["steel"], -225.0, 790.0, hz, 2350.0, 5.0, 4.0)
        f.box("rail", M["steel"], 1325.0, 790.0, hz, 150.0, 5.0, 4.0)
        f.box("rail", M["steel"], BL, -435.0, hz, 5.0, 730.0, 4.0)
        f.box("rail", M["steel"], BL, 435.0, hz, 5.0, 730.0, 4.0)
        f.box("rail", M["steel"], -BL, 0.0, hz, 5.0, 1600.0, 4.0)
    # navigation lights on the bow rail corners
    f.box("navlite_red", M["navred"], BL + 2.0, -790.0, 112.0, 9.0, 9.0, 11.0)
    f.box("navlite_grn", M["navgrn"], BL + 2.0, 790.0, 112.0, 9.0, 9.0, 11.0)

    # lifebuoy ring on the stern rail: eight segments, accent at the diagonals, two straps
    for k in range(8):
        a = math.radians(k * 45.0)
        mat = M[accent] if k in (1, 5) else M["white"]
        f.box("lifebuoy", mat, -1388.0, 52.0 * math.cos(a), 152.0 + 52.0 * math.sin(a),
              8.0, 24.0, 16.0, roll=float(90 - k * 45))
    for sy in (-28.0, 28.0):
        f.rod("lifebuoy_strap", M["dark"], (-BL, sy, 102.0), (-1392.0, sy, 196.0), 3.0)
    count("lifebuoys")

    # bow name sign facing forward (+lx) on two posts over the swim ladder
    for sy in (-240.0, 240.0):
        f.box("sign_post", M["dark"], 1385.0, sy, 70.0, 5.0, 5.0, 140.0)
    f.box("sign_panel", M["sign"], 1385.0, 0.0, 168.0, 5.0, 560.0, 54.0)
    f.box("sign_led", M["led"], 1388.0, 0.0, 139.5, 2.0, 540.0, 2.0)
    f.text(f"{tag}_bow", name, 1390.0, 0.0, 168.0, 0.0, 14.0, WHITE_TEXT)
    count("signs")

    # festoon posts and strands (the quay-side strand stops at the gangway gap)
    for px, py in ((-1350.0, -720.0), (-1350.0, 720.0), (1350.0, -720.0), (1350.0, 720.0),
                   (0.0, -720.0), (950.0, 720.0)):
        f.cyl("festoon_base", M["dark"], px, py, 0.0, 3.0, 12.0)
        f.cyl("festoon_post", M["black"], px, py, 3.0, 258.0, 2.3)
        f.ell("festoon_cap", M["black"], px, py, 259.0, 3.2, 3.2, 3.2)
    strand(b, M, f, (-1350.0, -720.0), (-1350.0, 720.0))
    strand(b, M, f, (1350.0, -720.0), (1350.0, 720.0))
    strand(b, M, f, (-1350.0, -720.0), (0.0, -720.0))
    strand(b, M, f, (0.0, -720.0), (1350.0, -720.0))
    strand(b, M, f, (-1350.0, 720.0), (950.0, 720.0))
    count("string_strands", 5)

    # mooring: four piles outside the corners, deck bollards, rope lines, fenders both sides
    for px, py in PILES:
        wx, wy = f.w(px, py)
        b.cyl("moor_pile", M["hull"], wx, wy, WZ - 250.0, DECK + 85.0, 17.0)
        b.cyl("moor_cap", M["dark"], wx, wy, DECK + 85.0, DECK + 93.0, 20.0)
        ex, ey = f.w(px * 0.84, py * 0.72)
        b.cyl("moor_bollard", M["hull"], ex, ey, DECK, DECK + 26.0, 7.0)
        b.cyl("moor_bollard_cap", M["dark"], ex, ey, DECK + 26.0, DECK + 30.0, 8.5)
        world_rod(b, "rope", M["rope"], (wx, wy, DECK + 75.0), (ex, ey, DECK + 28.0), 4.0)
    for py in (-812.0, 812.0):
        for px in (-900.0, 0.0, 900.0):
            f.box("fender", M["fender"], px, py, -55.0, 70.0, 20.0, 55.0)
            f.rod("rope", M["rope"], (px, math.copysign(790.0, py), 95.0), (px, py, -28.0), 2.5)

    gangway_unit(f, M, gap, land_rel)

    wx, wy = f.w(-1000.0, 0.0)
    LIGHT_Q.append((f"bar_{tag}", wx, wy, DECK + 225.0, 800.0, 1500.0))
    wx2, wy2 = f.w(1150.0, 0.0)
    LIGHT_Q.append((f"bow_{tag}", wx2, wy2, DECK + 200.0, 500.0, 1200.0))

    count("barges")
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, gangway gap {gap:.0f} cm, "
        f"landing {land_rel:+.0f} cm vs deck")
    return True


# ------------------------------------------------------------------ siting
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0), (-2500.0, 6500.0, 6500.0, 60000.0))
MARINA_EXCL = (6400.0, 17600.0, 5500.0, 12100.0)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0        # city_ocean.py ship channel, cited not imported

# Neighbouring floating jobs' footprints (rect x0, x1, y0, y1, cm): deck and gangway boxes must
# not touch them. Rectangles are those jobs' own siting fields, widened where their scripts widen them.
EXCL = (
    ("marina",) + MARINA_EXCL,
    ("port search",) + PORT_EXCL,
    ("party barge A", 20100.0, 23900.0, 1200.0, 3800.0),
    ("party barge B", 18600.0, 22400.0, -4800.0, -2200.0),
    ("party barge C", 20100.0, 23900.0, -8800.0, -6200.0),
    ("party barge D", 18600.0, 22400.0, 4200.0, 6800.0),
    ("cinema barge 1", 300.0, 2700.0, 13800.0, 18200.0),
    ("cinema barge 2", 2800.0, 4200.0, 9400.0, 12600.0),
    ("cinema barge 3", 15800.0, 20200.0, -6700.0, -4300.0),
    ("cinema barge 4", 16800.0, 21200.0, 7300.0, 9700.0),
    ("island club A", 12250.0, 17750.0, -7500.0, -3500.0),
    ("island club B", 17250.0, 22750.0, -3500.0, 500.0),
    ("island club C", 18750.0, 24250.0, 1500.0, 5500.0),
    ("swim platform W1", 7400.0, 8800.0, -7600.0, -5800.0),
    ("swim platform W2", 7400.0, 8800.0, -3400.0, -1600.0),
    ("swim platform W3", 7400.0, 8800.0, 800.0, 2600.0),
    ("swim platform S1", 8800.0, 10500.0, -8100.0, -6800.0),
    ("swim platform S2", 13700.0, 15400.0, -8100.0, -6800.0),
    ("swim platform S3", 18600.0, 20300.0, -8100.0, -6800.0),
    ("bay pier 1", 6500.0, 10700.0, 1500.0, 1900.0),
    ("bay pier 2", 6500.0, 9900.0, -4500.0, -4100.0),
    ("boardwalk pier stem", 6500.0, 10200.0, 2800.0, 4000.0),
    ("boardwalk pier head", 10200.0, 13000.0, 2100.0, 4700.0),
    ("floating spa A", -1600.0, 0.0, 18400.0, 20600.0),
    ("floating spa B", 4400.0, 6000.0, 7100.0, 9300.0),
    ("floating spa C", 7400.0, 9000.0, 3200.0, 5400.0),
    ("floating spa D", 4100.0, 6300.0, 21500.0, 23100.0),
    ("lagoon villas preferred", -1200.0, 5200.0, 10800.0, 17200.0),
    ("sunset pier north", 19500.0, 24100.0, 7300.0, 9100.0),
    ("sunset pier south", 19500.0, 24100.0, -6400.0, -4600.0),
    ("water taxi north", 6300.0, 9300.0, 14500.0, 17500.0),
    ("water taxi bayfront", 6700.0, 9700.0, -9100.0, -6100.0),
    ("boat spot 13000,3500", 11500.0, 14500.0, 2000.0, 5000.0),
    ("boat spot 16500,-2500", 15000.0, 18000.0, -4000.0, -1000.0),
    ("boat spot 19000,11000", 17500.0, 20500.0, 9500.0, 12500.0),
    ("east pad slab", 24000.0, 40000.0, -10000.0, 12000.0),
    ("north pad slab", -4000.0, 9000.0, 24000.0, 40000.0),
)

ALONG_SEQ = (0.0, 300.0, -300.0, 600.0, -600.0, 900.0, -900.0, 1200.0, -1200.0,
             1500.0, -1500.0, 1800.0, -1800.0, 2100.0, -2100.0, 2400.0, -2400.0)
OFF_SEQ = (0.0, 300.0, -300.0, 600.0, -600.0, 900.0, -450.0)

# tag, invented name, accent material key, preferred centre, yaw deg, preferred gangway gap
SITES = (
    ("nw", "LAZY TIDE", "accent_navy", -1000.0, 9200.0, 90.0, 700.0),
    ("north", "AZURE DRIFT", "accent_teal", 1200.0, 8000.0, 180.0, 700.0),
    ("pad", "SOLACE POOL CLUB", "accent_coral", 0.0, 22500.0, 0.0, 700.0),
    ("west", "CORAL CURRENT", "accent_coral", 8000.0, -50.0, 90.0, 700.0),
)


def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def excl_hit(box):
    for name, x0, x1, y0, y1 in EXCL:
        if rects_overlap(box, (x0, x1, y0, y1)):
            return name
    return None


def find_site(clear, tag, name, pcx, pcy, yaw, pref_gap):
    """First passing candidate for one quay: (cx, cy, gap, land_rel, deck_box, gang_box, gz) or None.
    Every check runs before anything is queued; refusals are counted, not logged one by one."""
    r = math.radians(yaw)
    along = (math.cos(r), math.sin(r))
    gang = (-math.sin(r), math.cos(r))          # local +ly in world: toward the quay
    tried = 0
    refused = {}
    for off_along in ALONG_SEQ:
        for off in OFF_SEQ:
            gap = pref_gap + off
            if gap < 250.0 or gap > 1600.0:
                continue
            tried += 1
            cx = pcx + off_along * along[0] - off * gang[0]
            cy = pcy + off_along * along[1] - off * gang[1]
            f = Frame(None, cx, cy, DECK, yaw)
            why = None
            corners = [f.w(a, b) for a in (-BL, BL) for b in (-BW, BW)]
            if not all(on_water(x, y) for x, y in corners) or not on_water(cx, cy):
                why = "not open bay water"
            elif any(RWK.rw_keepout(x, y) for x, y in corners + [(cx, cy)]):
                why = "River Walk keep-out"
            elif in_shipping_lane(cx, cy) or any(in_shipping_lane(x, y) for x, y in corners):
                why = "ship channel lane"
            deck_box = f.aabb(-1550.0, 1550.0, -950.0, 950.0)
            gang_box = f.aabb(GANG_LX - 100.0, GANG_LX + 100.0, BW - 10.0, BW + gap)
            if why is None:
                hit = excl_hit(deck_box) or excl_hit(gang_box)
                if hit:
                    why = f"overlaps {hit}"
            gz = None
            land_rel = None
            if why is None:
                lx_w, ly_w = f.w(GANG_LX, BW + gap + 200.0)
                gz = clear.ground(lx_w, ly_w)
                if gz is None:
                    why = "no quay landing ground traced"
                elif WZ - 10.0 <= gz <= WZ + 25.0:
                    why = "gangway landing is in the water"
                else:
                    land_rel = gz - DECK
                    if land_rel < -320.0 or land_rel > 260.0:
                        why = f"landing drop {land_rel:.0f} cm out of range"
            if why is None:
                if not clear.is_clear(deck_box[0], deck_box[1], deck_box[2], deck_box[3],
                                      WZ - 260.0, DECK + 760.0, margin=MARGIN, what=""):
                    why = "deck box blocked"
            if why is None:
                gz0 = min(DECK, gz) - 30.0
                if not clear.is_clear(gang_box[0], gang_box[1], gang_box[2], gang_box[3],
                                      gz0, DECK + 200.0, margin=0.0, what=""):
                    why = "gangway span blocked"
            if why is None:
                log(f"site {tag} '{name}': candidate ({cx:.0f},{cy:.0f}) gap {gap:.0f} passed "
                    f"after {tried} tries; landing ground {gz:.0f} (deck {land_rel:+.0f})")
                return cx, cy, gap, land_rel, deck_box, gang_box, gz
            refused[why] = refused.get(why, 0) + 1
    log(f"site {tag} '{name}': no clear candidate in {tried} tries "
        f"({', '.join(f'{k}: {v}' for k, v in sorted(refused.items()))}); skipped")
    return None


def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    M = build_materials()          # first: a failure here leaves any old build intact
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    made = 0
    for tag, name, accent, pcx, pcy, yaw, pref_gap in SITES:
        found = find_site(clear, tag, name, pcx, pcy, yaw, pref_gap)
        if found is None:
            continue
        cx, cy, gap, land_rel, deck_box, gang_box, gz = found
        build_barge(b, M, tag, name, accent, cx, cy, yaw, gap, land_rel)
        clear.claim(deck_box[0], deck_box[1], deck_box[2], deck_box[3], WZ - 260.0, DECK + 760.0)
        clear.claim(gang_box[0], gang_box[1], gang_box[2], gang_box[3],
                    min(DECK, gz) - 30.0, DECK + 200.0)
        made += 1
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(SITES)} pool barges; skipped {len(SITES) - made} blocked quays")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_floating_pool_barges")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pfpbx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
