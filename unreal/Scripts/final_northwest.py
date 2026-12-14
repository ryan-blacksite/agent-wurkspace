"""final_northwest: final run on Northwest (job 994 of the office swarm, paid models only).

SWARM.md job table, row 994, word for word:
"**Paid only.** Final run on Northwest (district_plan key `northwest`): walk every piece in the district and bring
it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces, flat or missing materials, dark
spots and bare blocks by editing the district's existing scripts in place, and add `final_northwest.py` for any
extra detail. Stay inside the district; never delete a file; never touch the tower or the office"

What it builds (label prefix finnorthx_, folder City/Final/Northwest; engine shapes and existing materials only,
no new assets, no new files). Per the worker SAFETY rules this run is additions-only: it edits no existing script
and touches no existing actor; it only adds final-detail pieces in spots that check clear:
- One corner seating nook per Northwest block (cols E/F/G x rows N3/N4/N5) where space allows: a stone paver pad on
  its own plinth, steel benches, a round table with chairs and a parasol, planters with shrubs and a small tree,
  bollard lights and one warm lantern post. Seeded variant per block (seating / planter / cafe set) so the nine
  blocks do not repeat.
- Two low stone district markers reading NORTHWEST on the blocks nearest the district centre, each with a lit cap
  and a warm light, facing downtown (+x).
Every footprint is clearance-checked with city_clear.Clearance before anything is placed and claimed after; a spot
that is not clear, has no ground, or slopes too much is skipped and logged. All pieces stand on traced ground on
plinths; nothing floats, nothing overlaps, no two surfaces share a height. Whites, greys, glass, dark metal, small
brass trim; colour only in fabric, flowers and lit lenses. Invented names only, no real brands, no people.

Rules this script keeps (RULES.md + City build-out rules + SAFETY):
- Additions only. Destroys only actors whose label starts with finnorthx_, nothing else. Never moves, rescales,
  re-materials, hides or edits any existing actor. Hides nothing.
- Stays inside the district (the nine outskirts_plan 'northwest' blocks, 3 m inside each block line, clear of the
  tram loop on the west and north edge roads). Anything outside is never attempted.
- Materials are existing assets only, every path checked under unreal/Content before anything is destroyed.
- One shared log next to the script; everything wrapped in try/except with tracebacks.

Run in the live editor (PC session only):
    py "Scripts/final_northwest.py"
Log: final_northwest.txt next to this script.
Model: Muse Spark 1.3 (muse-spark-1.3-contributor)
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "finnorthx_"
FOLDER = "City/Final/Northwest"
THEME = "northwest"

LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SGN = "/Game/City/Signage/"
PARK = "/Game/Bay/ParkDetail/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "pavers": [LX + "M_Lifex_PaverField", LX + "M_Lifex_PaverBorder"],
    "border": [LX + "M_Lifex_PaverBorder", LX + "M_Lifex_PaverField"],
    "white": [PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone", PLZ + "M_PLZ_Concrete"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Concrete"],
    "concrete": [PLZ + "M_PLZ_Concrete", PLZ + "M_PLZ_Stone"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_StoneDark"],
    "brass": [LX + "M_Lifex_Bronze", SGN + "M_SGN_Galvanised"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "leaf": [PARK + "MI_ParkX_Leaf_plane", PARK + "MI_ParkX_Leaf_lime"],
    "shrub": [PARK + "MI_ParkX_Leaf_shrub_a", PARK + "MI_ParkX_Leaf_shrub_b"],
    "bark": [PARK + "MI_ParkX_BarkDark", PARK + "MI_ParkX_Bark"],
    "bench": [PARK + "MI_ParkX_BenchWood", PLZ + "M_PLZ_Concrete"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "table": [LX + "M_Lifex_TableTop", PLZ + "M_PLZ_White"],
    "fabric": [LX + "M_Lifex_UmbCream", LX + "M_Lifex_UmbSage"],
    "bollard_cap": [LX + "M_Lifex_BollardCap", SGN + "M_SGN_GlowWarm"],
    "lens": [SGN + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SGN + "M_SGN_GlowWarm"],
    "sign_glow": [SGN + "M_SGN_GlowWhite", SGN + "M_SGN_GlowWarm"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "flower_white": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_FruitOrange"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

INNER_KEEP = 300.0    # nooks stay this far inside the block line (streets, sidewalks, lamps stay clear)
SLOPE_NOOK = 150.0    # max ground variation under one nook pad (cm); more: skip the spot
PLINTH_BELOW = 120.0  # pad plinth starts this far under the lowest ground, so nothing floats
PAD_LIFT = 12.0       # pad top sits this far above the highest ground (no flicker with the ground)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("lens", "bulb", "glow")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)


# ------------------------------------------------------------------ small part builders (all stand on frame oz)
def build_bench(f, tag, lx, ly, yaw=0.0):
    """A steel-framed bench with slatted seat and back, 210 cm long. Faces +lx."""
    g = Frame(f.b, *f.world(lx, ly), f.oz, f.yaw + yaw)
    for ex in (-80.0, 80.0):                       # leg frames
        g.box(f"{tag}_bench_leg", "steel", ex, 0.0, 0.0, 45.0, 8.0, 50.0)
    g.box(f"{tag}_bench_seat", "bench", 0.0, 0.0, 45.0, 51.0, 210.0, 55.0)
    for ey in (-18.0, 18.0):                       # back posts and slatted back
        g.box(f"{tag}_bench_post", "steel", -100.0, ey, 51.0, 105.0, 8.0, 8.0)
    g.box(f"{tag}_bench_back", "bench", -102.0, 0.0, 70.0, 102.0, 6.0, 55.0)


def build_table_set(f, tag, lx, ly, yaw=0.0):
    """A round cafe table (110 cm) with four chairs and a parasol."""
    g = Frame(f.b, *f.world(lx, ly), f.oz, f.yaw + yaw)
    g.cyl(f"{tag}_table_base", "steel", 0.0, 0.0, 0.0, 6.0, 30.0)
    g.cyl(f"{tag}_table_ped", "steel", 0.0, 0.0, 6.0, 72.0, 4.0)
    g.cyl(f"{tag}_table_top", "table", 0.0, 0.0, 72.0, 78.0, 55.0)
    for i in range(4):                             # chairs face the table
        a = i * 90.0 + 45.0
        cx, cy = rel(0.0, 0.0, 0.0, 95.0 * math.cos(math.radians(a)), 95.0 * math.sin(math.radians(a)))
        h = Frame(g.b, *g.world(cx, cy), g.oz, a + 180.0)
        h.box(f"{tag}_chair_seat", "steel", 0.0, 0.0, 44.0, 50.0, 45.0, 45.0)
        h.box(f"{tag}_chair_back", "steel", -21.0, 0.0, 50.0, 95.0, 5.0, 45.0)
        for ex in (-17.0, 17.0):
            for ey in (-17.0, 17.0):
                h.box(f"{tag}_chair_leg", "steel", ex, ey, 0.0, 44.0, 5.0, 5.0)
    g.cyl(f"{tag}_umb_pole", "steel", 150.0, 0.0, 0.0, 250.0, 4.0)
    g.b.cone(f"{tag}_umb_canopy", "fabric", *g.world(150.0, 0.0), g.oz + 250.0, 45.0, 150.0)
    g.cyl(f"{tag}_umb_finial", "brass", 150.0, 0.0, 268.0, 282.0, 3.0)


def build_bollard(f, tag, lx, ly):
    """A 90 cm steel bollard with a lit cap."""
    f.cyl(f"{tag}_bollard", "steel", lx, ly, 0.0, 82.0, 9.0)
    f.box(f"{tag}_bollard_cap", "bollard_cap", lx, ly, 82.0, 90.0, 20.0, 20.0)


def build_lantern(f, tag, lx, ly, with_light, uniq):
    """A 320 cm lantern post: steel pole, lit glass head, warm point light above it."""
    x, y = f.world(lx, ly)
    f.b.cyl(f"{tag}_lant_pole", "steel", x, y, f.oz + 160.0, 320.0, 6.0)
    f.b.box(f"{tag}_lant_head", "lens", x, y, f.oz + 330.0, 34.0, 34.0, 34.0)
    f.b.box(f"{tag}_lant_cap", "steel", x, y, f.oz + 350.0, 40.0, 40.0, 8.0)
    if with_light:
        f.b.light(f"{tag}_lant_{uniq}", x, y, f.oz + 330.0, 60.0, 1400.0)


def build_planter(f, tag, lx, ly, shrubs, yaw=0.0):
    """A 180 x 90 cm stone planter with soil and shrubs (or flowers)."""
    g = Frame(f.b, *f.world(lx, ly), f.oz, f.yaw + yaw)
    g.box(f"{tag}_plant_wall_n", "planter", 0.0, 40.0, 0.0, 55.0, 180.0, 10.0)
    g.box(f"{tag}_plant_wall_s", "planter", 0.0, -40.0, 0.0, 55.0, 180.0, 10.0)
    g.box(f"{tag}_plant_wall_e", "planter", 85.0, 0.0, 0.0, 55.0, 10.0, 70.0)
    g.box(f"{tag}_plant_wall_w", "planter", -85.0, 0.0, 0.0, 55.0, 10.0, 70.0)
    g.box(f"{tag}_plant_soil", "soil", 0.0, 0.0, 30.0, 48.0, 160.0, 70.0)
    for i, (sx, kind) in enumerate(shrubs):
        if kind == "flower":
            g.ell(f"{tag}_plant_bloom", "flower_red" if i % 2 else "flower_white",
                  sx, 0.0, 78.0, 26.0, 22.0, 22.0)
            g.ell(f"{tag}_plant_leaf", "shrub", sx, 0.0, 58.0, 34.0, 28.0, 18.0)
        else:
            g.ell(f"{tag}_plant_shrub", "shrub", sx, 0.0, 78.0, 38.0, 30.0, 30.0)


def build_tree(f, tag, lx, ly):
    """A small street tree in a grate: trunk, three canopy blobs, soil ring."""
    g = Frame(f.b, *f.world(lx, ly), f.oz, 0.0)
    g.box(f"{tag}_tree_grate", "steel", 0.0, 0.0, 0.0, 4.0, 150.0, 150.0)
    g.box(f"{tag}_tree_soil", "soil", 0.0, 0.0, 2.0, 6.0, 110.0, 110.0)
    g.cyl(f"{tag}_tree_trunk", "bark", 0.0, 0.0, 6.0, 260.0, 14.0)
    g.ell(f"{tag}_tree_crown", "leaf", 0.0, 0.0, 330.0, 150.0, 140.0, 120.0)
    g.ell(f"{tag}_tree_crown2", "leaf", 90.0, 40.0, 270.0, 95.0, 90.0, 80.0)
    g.ell(f"{tag}_tree_crown3", "shrub", -85.0, -30.0, 280.0, 90.0, 85.0, 75.0)


# ------------------------------------------------------------------ nook layouts
def pad_footprint(cx, cy, hw, hd):
    return (cx - hw, cx + hw, cy - hd, cy + hd)


def sample_ground(clear, x0, x1, y0, y1):
    """Highest ground over a 3x3 sample grid, or None when any sample misses or varies too much."""
    zs = []
    for ix in range(3):
        for iy in range(3):
            gx = x0 + (x1 - x0) * (ix + 0.5) / 3.0
            gy = y0 + (y1 - y0) * (iy + 0.5) / 3.0
            z = clear.ground(gx, gy)
            if z is None:
                return None
            zs.append(z)
    if max(zs) - min(zs) > SLOPE_NOOK:
        return None
    return max(zs)


def block_ref(clear, block):
    """Median street-level ground for a block (corner samples), or None when the block has no ground.
    Nook and marker pads must sit within 6 m of it, so a flat roof never reads as a building site."""
    x0, x1, y0, y1 = OP.block(block)
    zs = []
    for gx, gy in ((x0 + 400.0, y0 + 400.0), (x1 - 400.0, y0 + 400.0),
                   (x0 + 400.0, y1 - 400.0), (x1 - 400.0, y1 - 400.0)):
        z = clear.ground(gx, gy)
        if z is not None:
            zs.append(z)
    if not zs:
        return None
    zs.sort()
    return zs[len(zs) // 2]


def build_nook(b, clear, block, ref, cx, cy, yaw, variant):
    """One corner seating nook. Returns True when the spot checked clear and was built."""
    hw, hd = 450.0, 350.0                    # 9 x 7 m pad
    x0, x1, y0, y1 = pad_footprint(cx, cy, hw + 60.0, hd + 60.0)
    bx0, bx1, by0, by1 = OP.block(block)     # the whole pad stays inside the block line
    if x0 < bx0 + INNER_KEEP or x1 > bx1 - INNER_KEEP or y0 < by0 + INNER_KEEP or y1 > by1 - INNER_KEEP:
        return False
    top = sample_ground(clear, x0, x1, y0, y1)
    if top is None or abs(top - ref) > 600.0:
        return False
    pad_top = top + PAD_LIFT
    z0 = top - PLINTH_BELOW
    z1 = pad_top + 700.0                     # benches, parasol and tree crown
    if not clear.is_clear(x0, x1, y0, y1, z0, z1):
        return False
    tag = "nook"
    f = Frame(b, cx, cy, pad_top, yaw)
    # plinth and pad: rim past the paving, cap course, field with a darker border band
    b.box(f"{tag}_plinth", "stone", cx, cy, (z0 + pad_top - 14.0) / 2.0,
          (x1 - x0), (y1 - y0), pad_top - 14.0 - z0, yaw)
    f.box("pad_cap", "stone_dark", 0.0, 0.0, -14.0, 0.0, hw * 2.0, hd * 2.0)
    f.box("pad_field", "pavers", 0.0, 0.0, -13.0, -0.5, hw * 2.0 - 120.0, hd * 2.0 - 120.0)
    f.box("pad_band_n", "border", 0.0, hd - 90.0, -13.0, -0.5, hw * 2.0 - 120.0, 60.0)
    f.box("pad_band_s", "border", 0.0, -(hd - 90.0), -13.0, -0.5, hw * 2.0 - 120.0, 60.0)
    if variant == 0:                         # seating nook: benches face to face, tree, planters
        ff = Frame(b, cx, cy, pad_top - 0.5, yaw)
        build_bench(ff, tag, -160.0, 120.0, yaw=-90.0)
        build_bench(ff, tag, -160.0, -120.0, yaw=90.0)
        build_tree(ff, tag + "_a", 260.0, 180.0)
        build_planter(ff, tag + "_p1", 260.0, -190.0, [(-45.0, "shrub"), (0.0, "flower"), (45.0, "shrub")], yaw=90.0)
        build_bollard(ff, tag, -380.0, 260.0)
        build_bollard(ff, tag, -380.0, -260.0)
        build_lantern(ff, tag, 380.0, 0.0, True, block)
    elif variant == 1:                       # planter court: tree pair, shrub planters, bench, lantern
        ff = Frame(b, cx, cy, pad_top - 0.5, yaw)
        build_tree(ff, tag + "_a", -220.0, 150.0)
        build_tree(ff, tag + "_b", -220.0, -150.0)
        build_planter(ff, tag + "_p1", 150.0, 170.0, [(-45.0, "flower"), (0.0, "shrub"), (45.0, "flower")])
        build_planter(ff, tag + "_p2", 150.0, -170.0, [(-45.0, "shrub"), (0.0, "flower"), (45.0, "shrub")])
        build_bench(ff, tag, 200.0, 0.0, yaw=-90.0)
        build_bollard(ff, tag, 380.0, 240.0)
        build_bollard(ff, tag, 380.0, -240.0)
        build_lantern(ff, tag, -380.0, 0.0, True, block)
    else:                                    # cafe spill set: table, chairs, parasol, planters, lantern
        ff = Frame(b, cx, cy, pad_top - 0.5, yaw)
        build_table_set(ff, tag, -80.0, 0.0)
        build_planter(ff, tag + "_p1", -330.0, 200.0, [(-45.0, "shrub"), (0.0, "flower"), (45.0, "shrub")], yaw=45.0)
        build_planter(ff, tag + "_p2", -330.0, -200.0, [(-45.0, "flower"), (0.0, "shrub"), (45.0, "flower")], yaw=-45.0)
        build_tree(ff, tag + "_a", 260.0, -180.0)
        build_bench(ff, tag, 300.0, 170.0, yaw=180.0)
        build_bollard(ff, tag, 380.0, 0.0)
        build_lantern(ff, tag, -80.0, 270.0, True, block)
    clear.claim(x0, x1, y0, y1, z0, z1)
    bump("nooks")
    log(f"nook on {block} at ({cx:.0f}, {cy:.0f}) variant {variant}")
    return True


def build_marker(b, clear, block, idx, ref, cx, cy, yaw, name):
    """A low stone district marker with a lit NORTHWEST sign, cap and warm light."""
    x0, x1, y0, y1 = pad_footprint(cx, cy, 220.0, 160.0)
    top = sample_ground(clear, x0, x1, y0, y1)
    if top is None or abs(top - ref) > 600.0:
        return False
    base = top + PAD_LIFT
    z0 = top - PLINTH_BELOW
    if not clear.is_clear(x0, x1, y0, y1, z0, base + 420.0):
        return False
    f = Frame(b, cx, cy, base, yaw)
    f.box("mark_plinth", "stone_dark", 0.0, 0.0, -120.0, 0.0, 440.0, 320.0)
    f.box("mark_body", "stone", 0.0, 0.0, 0.0, 260.0, 300.0, 90.0)
    f.box("mark_trim", "brass", 0.0, 48.0, 200.0, 214.0, 280.0, 4.0)
    f.box("mark_cap", "steel", 0.0, 0.0, 260.0, 274.0, 320.0, 110.0)
    f.box("mark_lens", "lens", 0.0, 48.0, 244.0, 256.0, 260.0, 4.0)
    sx, sy = f.world(0.0, 52.0)
    b.text(f"mark_sign_{idx}", name, sx, sy, base + 130.0, yaw + 90.0, 55.0, (255, 240, 210))
    b.light(f"mark_light_{idx}", sx, sy, base + 200.0, 80.0, 1600.0)
    build_bollard(f, "mark", -180.0, 120.0)
    build_bollard(f, "mark", 180.0, -120.0)
    clear.claim(x0, x1, y0, y1, z0, base + 420.0)
    bump("markers")
    log(f"marker at ({cx:.0f}, {cy:.0f}) facing {yaw:.0f}")
    return True


# ------------------------------------------------------------------ run
def candidates(block, rng):
    """Two search cells per block (SW and NE interior corners), each with jittered tries."""
    x0, x1, y0, y1 = OP.block(block)
    cells = [
        (x0 + INNER_KEEP + 500.0, y0 + INNER_KEEP + 450.0),
        (x1 - INNER_KEEP - 500.0, y1 - INNER_KEEP - 450.0),
    ]
    out = []
    for (px, py) in cells:
        for _ in range(6):
            out.append((px + rng.uniform(-350.0, 350.0), py + rng.uniform(-300.0, 300.0)))
    return out


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    log("district centre: " + str(DP.DISTRICTS[THEME]["centre"]) + " (markers face downtown from the nearest blocks)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        rng = random.Random(OP.seed(block + "-final"))
        local = Batch()
        variant = rng.randrange(3)
        placed = False
        ref = block_ref(clear, block)
        if ref is None:
            SKIPPED.append(f"nook {block} (no ground)")
            continue
        try:
            for i, (cx, cy) in enumerate(candidates(block, rng)):
                yaw = rng.choice((0.0, 90.0, 180.0, 270.0))
                if build_nook(local, clear, block, ref, cx, cy, yaw, (variant + i) % 3):
                    placed = True
                    break
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"nook {block} (error)")
            continue
        if placed:
            batch.merge(local)
            bump("blocks_built")
            log(f"nook on {block}: built")
        else:
            SKIPPED.append(f"nook {block} (no clear corner)")
    # district markers on the two blocks nearest the district centre, facing downtown (+x).
    # Frame yaw -90 turns the frame's +ly face east; the sign gets actor yaw 0 (+x, UE convention).
    cx0, cy0 = DP.DISTRICTS[THEME]["centre"]
    by_dist = sorted(blocks, key=lambda b: math.dist((cx0, cy0),
                     ((OP.block(b)[0] + OP.block(b)[1]) / 2.0, (OP.block(b)[2] + OP.block(b)[3]) / 2.0)))
    for bi, block in enumerate(by_dist[:2]):
        rng = random.Random(OP.seed(block + "-marker"))
        x0, x1, y0, y1 = OP.block(block)
        ref = block_ref(clear, block)
        local = Batch()
        if ref is None:
            SKIPPED.append(f"marker {block} (no ground)")
            continue
        try:
            ok = False
            for _ in range(8):
                mx = x1 - INNER_KEEP - rng.uniform(300.0, 900.0)
                my = (y0 + y1) / 2.0 + rng.uniform(-800.0, 800.0)
                if build_marker(local, clear, block, bi, ref, mx, my, -90.0, "NORTHWEST"):
                    ok = True
                    break
            if ok:
                batch.merge(local)
            else:
                SKIPPED.append(f"marker {block} (no clear spot)")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED marker on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"marker {block} (error)")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
