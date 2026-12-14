"""909. par_light_tunnel_walks (prefix pltwx_, folder City/Paradise/LightTunnels).

Job (unreal/Jobs/SWARM.md table row 909, word for word): "Light tunnel walks in the parks:
arched tunnels of soft lights over a garden path with benches and a cafe | pltwx_ |
City/Paradise/LightTunnels | | open".

Governing text read in full: RULES.md (incl. the City build-out rules at the end: additions
only, Clearance before every piece, scripts only, no big files), the "City build-out",
"Outside cleanup" and "Wave 2 (Ryan, Dec 12 night): jobs 80-111" sections of SWARM.md (model
rule, look, layers, rules), the Dec 13 utopia rule ("Tons of places to hang out ... just add
that stuff in everywhere": this job only ADDS hangout places, never tears out or moves what
is built), and "Passes on 835-876 and paradise layer 10 (881-917, Dec 13)": add-only, your
own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. Anything in the bay
stays clear of every boat lane (this job builds nothing over water). Every RULES.md pass
holds. No final pass.

Where: the big parks, found at run time the way par_tropical_trails.py does: the bayfront
park (job 9's parkx_ park rect) and each landmark park job 92 built in the outskirts (found
by clustering oprk_ actors). Every candidate point is also gated on RWK.rw_keepout (the
River Walk keep-out), so nothing lands in the river dig, the inlet or the road-bridge box.

What it builds (every piece checked with city_clear.Clearance(own_prefix="pltwx_") first,
then claimed, skipped and logged when blocked; nothing is hidden, moved or edited that is
not pltwx_*, and vegetation clearing is never used, so no other job's tree is touched):
- Light tunnel walks: a straight 7-to-12-arch run over a garden path. Each arch is two dark
  metal posts with brass collars carrying a 5-chord arc rib; three wires run the length of
  the tunnel and hang alternating warm/amber glow globes (every fourth a framed glass
  lantern with a lit core) so the whole walk reads as a tunnel of soft light. Path: a soil
  bed with pale stone paver slabs and dark edge strips; small uplights wash the arches from
  the path edges; mulch beds with shrubs, climbing leaf cards and flower clumps dress every
  arch base; stone planters flank both entries and a lit invented name rides the end arches.
- Two ParkX slat benches per walk, set beside the path facing it.
- One garden cafe per park at most, beside the end of a walk: a stone-and-glass kiosk with
  a counter, back shelf with tea urns, cups and a pastry case, a hanging name board and a
  menu board (invented names), two cafe tables with stools, flanking planters and one warm
  point light inside.

Rules kept: additions only; destroys only pltwx_* actors at the start (existing materials
are loaded first, so a missing material stops the run before anything is destroyed);
hides/moves/edits nothing else; no people, no real brands, no browns (stone, white, black
and brushed steel, brass only as small collars, warm/amber light); point lights cast no
shadows; repeated parts are instanced, one actor per part/material/mesh; existing materials
and meshes only, no new assets.

Run in the live editor (PC session only):
    py "Scripts/par_light_tunnel_walks.py"
Log: par_light_tunnel_walks.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Model: Muse Spark 1.3.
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
import city_plan as CP  # noqa: E402 -- WATER_Z only, import-safe
import rw_keepout as RWK  # noqa: E402 -- import-safe: the audit only runs as __main__

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

P = "pltwx_"
FOLDER = "City/Paradise/LightTunnels"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

PD = "/Game/Bay/ParkDetail/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/MI/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"

# Existing materials only (RULES.md item 8). Every path was checked under unreal/Content/ on this branch.
MATS = {
    "pavers": PD + "MI_ParkX_Pave",
    "mulch": PD + "MI_ParkX_Mulch",
    "soil": LX + "M_Lifex_Soil",
    "stone": PLZ + "M_PLZ_Stone",
    "stone_dark": PLZ + "M_PLZ_StoneDark",
    "white": PLZ + "M_PLZ_White",
    "black_metal": PD + "M_ParkX_BlackMetal",
    "steel": LX + "M_Lifex_BrushedSteel",
    "brass": SF + "MI_SF_BrassGold",
    "bronze": SF + "MI_SF_Bronze",
    "glass": SF + "MI_SF_Glass",
    "glow_warm": SG + "M_SGN_GlowWarm",
    "glow_white": SG + "M_SGN_GlowWhite",
    "bulb": LX + "M_Lifex_BulbWarm",
    "amber": LX + "M_Lifex_BulbAmber",
    "wire": LX + "M_Lifex_Wire",
    "lens": LX + "M_Lifex_UplightLens",
    "shelf_glow": LX + "M_Lifex_ShelfGlow",
    "lantern": RB + "M_RB_Lantern",
    "leaf": PD + "MI_ParkX_Leaf_plane",
    "leaf2": PD + "MI_ParkX_Leaf_lime",
    "leaf3": PD + "MI_ParkX_Leaf_oak",
    "fern": PD + "MI_ParkX_Leaf_shrub_a",
    "shrub": PD + "MI_ParkX_Leaf_shrub_b",
    "shrub2": PD + "MI_ParkX_Leaf_shrub_c",
    "bloom": PD + "M_ParkX_Bloom",
    "flower_white": LX + "M_Lifex_FlowerWhite",
    "flower_red": LX + "M_Lifex_FlowerRed",
    "flower_gold": LX + "M_Lifex_FlowerGold",
    "bark": PD + "MI_ParkX_BarkDark",
    "planter": LX + "M_Lifex_PlanterStone",
    "tabletop": LX + "M_Lifex_TableTop",
    "umb": LX + "M_Lifex_UmbCream",
    "awning": LX + "M_Lifex_AwningTeal",
    "bench_slat": PD + "M_ParkX_BenchSlat",
    "bench_metal": PD + "M_ParkX_BlackMetal",
}

LEAF_A = PD + "SM_ParkX_LeafA"        # ~100 cm ball of crossed leaf cards, centred
LEAF_B = PD + "SM_ParkX_LeafB"
BENCH_SEAT = PD + "SM_ParkX_SlatSeat"  # 180 long y, 9 deep x, 4 thick z, centred
BENCH_BACK = PD + "SM_ParkX_SlatBack"  # 180 long y, 3 deep x, 8 tall z, centred
BENCH_BAR = PD + "SM_ParkX_Bar"        # 100 x 100 x 100 chamfered bar, centred
SHRUB_M = "/Game/Exterior/Props/SM_ext_shrub"   # ~1 m strap-leaf shrub, pivot at the soil

NO_SHADOW = ("glow", "bulb", "amber", "glass", "wire", "lens", "shelf", "lantern",
             "bloom", "flower")
MAX_LIGHTS = 24

WALK_NAMES = ["FIREFLY WALK", "MOONLIGHT ARCADE", "GLOWWORM LANE", "STARLIGHT ROW"]
CAFE_NAMES = ["THE FIREFLY CAFE", "MOONLIGHT TEA BAR", "THE GLOWWORM KIOSK", "STARLIGHT COFFEE"]

L = []
CNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
MESH = {}
NAME_I = [0]

PITCH = 300.0            # arch spacing along the walk
MIN_ARCHES = 7
MAX_ARCHES = 12
ARCH_HALF = 210.0        # arch posts at ly +-210
POST_TOP = 300.0         # arc spring height
CROWN = 390.0            # arc crown height
CROWN_WIRE_Z = 372.0
SIDE_WIRE_Z = 330.0
SIDE_WIRE_Y = 150.0
GLOBE_DX = 150.0         # globe spacing along each wire
GROUND_TOL = 60.0        # station/bay ground must sit this close to the site's median
BAYFRONT = (-3000.0, 5440.0, -12400.0, -3900.0)   # out_park.py X0..X1, Y0..Y1


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run BEFORE anything is destroyed (item 8)."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"material path missing on main: {path} (key {key})")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material did not load: {path} (key {key})")
        M[key] = mat
    log(f"materials: {len(M)} existing assets loaded, none created")


def load_meshes():
    paths = [("leafA", LEAF_A), ("leafB", LEAF_B), ("shrub", SHRUB_M),
             ("bench_seat", BENCH_SEAT), ("bench_back", BENCH_BACK), ("bench_bar", BENCH_BAR)]
    for key, path in paths:
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"mesh {key} missing: {path}")
        MESH[key] = unreal.load_asset(path)
    log(f"meshes: {len(MESH)} existing assets loaded")


# ------------------------------------------------------------------ instancing
def _xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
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


def mesh_tag(mesh):
    name = mesh if isinstance(mesh, str) else mesh.get_name()
    return name.rstrip("/").rsplit("/", 1)[-1].replace("SM_", "").replace("MI_", "")


class Batch:
    """Queues instances by (part key, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per queue, then the signs and lights. All pieces are queued only
    after their clearance check passed, so flushing what is queued after an error is safe."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, key, mesh, mk, t, shadow=True):
        self.q.setdefault((key, mesh, mk), [mesh, None if mk is None else M[mk], [], shadow])[2].append(t)

    def mesh(self, key, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None, shadow=None):
        if isinstance(mesh, str) and mesh in MESH:
            mesh = MESH[mesh]
        if shadow is None:
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
        self._put(key, mesh, mk, _xform(x, y, z, yaw, pitch, roll, sx, sy if sy is not None else sx,
                                        sz if sz is not None else sx), shadow)

    def box(self, key, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=None):
        if min(sx, sy, sz) < 0.4:
            return
        self.mesh(key, CUBE, mk, x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0, shadow)

    def cyl(self, key, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.25 or length < 0.4:
            return
        self.mesh(key, CYL, mk, x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0, shadow)

    def ell(self, key, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0, shadow=None):
        if min(rx, ry, rz) < 0.25:
            return
        self.mesh(key, SPHERE, mk, x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0, shadow)

    def cone(self, key, mk, x, y, z, length, r, yaw=0.0, shadow=None):
        if r < 0.25 or length < 0.4:
            return
        self.mesh(key, CONE, mk, x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0, shadow)

    def seg(self, key, mk, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (cables, arc chords, rails)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(key, CYL, mk, _xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                       yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0), shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= MAX_LIGHTS:
            return
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(v[2]) for v in self.q.values())

    def flush(self):
        n = 0
        for (key, mesh, mk), (_, mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            if not ts:
                continue
            ism_actor(f"{key}_{mk or 'own'}_{mesh_tag(mesh)}", mesh, mat, ts, shadow)
            n += len(ts)
        for label, text, x, y, z, yaw, size, rgb in self.texts:
            text_now(label, text, x, y, z, yaw, size, rgb)
        for label, x, y, z, intensity, radius, rgb in self.lights:
            light_now(label, x, y, z, intensity, radius, rgb)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor); yaw is the way the sign faces (the face normal)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if CNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rot_aabb(cx, cy, yaw, hx, hy):
    """Axis-aligned box (x0, x1, y0, y1) covering a hx-by-hy half-size rect at (cx, cy) turned yaw."""
    xs, ys = [], []
    for lx in (-hx, hx):
        for ly in (-hy, hy):
            x, y = rel(cx, cy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def box(self, key, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, key, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(key, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, key, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(key, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, key, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(key, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, key, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(key, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

    def mesh(self, key, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(key, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def seg(self, key, mk, a, b, r, shadow=False):
        """A cylinder between two frame-local points ((lx, ly, z) each, z above the frame)."""
        pa = self.world(a[0], a[1]) + (self.oz + a[2],)
        pb = self.world(b[0], b[1]) + (self.oz + b[2],)
        self.b.seg(key, mk, pa, pb, r, shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ ground
def land(clear, x, y):
    """Ground at x, y, or None over water, in the void, or in the River Walk keep-out."""
    if RWK.rw_keepout(x, y):
        return None
    z = clear.ground(x, y)
    if z is None or z < -10000.0 or abs(z - CP.WATER_Z) <= 5.0:
        return None
    return z


def site_ground(clear, rect, n=9):
    """The park's ground level: the median of a grid of traces, or None when the land is missing,
    wet, dug out or split (fewer than half the samples within 3 m of the median)."""
    zs = []
    for i in range(n):
        for j in range(n):
            x = rect[0] + (rect[1] - rect[0]) * (i + 0.5) / n
            y = rect[2] + (rect[3] - rect[2]) * (j + 0.5) / n
            z = land(clear, x, y)
            if z is not None:
                zs.append(z)
    if not zs:
        return None
    med = sorted(zs)[len(zs) // 2]
    near = [z for z in zs if abs(z - med) <= 300.0]
    if len(near) < max(6, int(len(zs) * 0.5)):
        return None
    return med


# ------------------------------------------------------------------ planting
def flower_clump(f, rng, lx, ly, z0):
    for _ in range(rng.randint(3, 6)):
        dx, dy = rel(0.0, 0.0, rng.uniform(0.0, 360.0), rng.uniform(0.0, 30.0), 0.0)
        h = rng.uniform(18.0, 40.0)
        f.cyl("flower_stem", "leaf2", lx + dx, ly + dy, z0 - 2.0, z0 + h, 0.8)
        f.ell("flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
              lx + dx, ly + dy, z0 + h + 2.0, rng.uniform(6.0, 11.0), rng.uniform(6.0, 11.0),
              rng.uniform(5.0, 8.0))
    bump("flower clumps")


def arch_planting(f, rng, side):
    """A mulch bed with a shrub, climbing leaf cards and flowers at one arch post (ly = +/-(ARCH_HALF+55))."""
    ly = side * (ARCH_HALF + 55.0)
    f.ell("mulch_bed", "mulch", 0.0, ly, 1.5, 75.0, 60.0, 2.0, yaw=rng.uniform(0.0, 360.0))
    f.mesh("arch_shrub", "shrub", None, 0.0, ly + side * 20.0, -1.0, yaw=rng.uniform(0.0, 360.0),
           sx=rng.uniform(0.9, 1.4), sy=rng.uniform(0.9, 1.4), sz=rng.uniform(0.8, 1.2))
    bump("shrubs")
    for k in range(3):          # leaf cards climbing the post: low and wide at the bottom, smaller higher up
        lh = 45.0 + k * 70.0
        f.mesh("arch_leaf", rng.choice(("leafA", "leafB")), rng.choice(("leaf", "leaf2", "fern")),
               side * -8.0, ly - side * 45.0, lh, yaw=rng.uniform(0.0, 360.0),
               sx=rng.uniform(0.55, 0.8) - k * 0.1, sy=rng.uniform(0.55, 0.8) - k * 0.1,
               sz=rng.uniform(0.4, 0.6) - k * 0.06)
    flower_clump(f, rng, 0.0, ly - side * 30.0, 0.0)
    bump("arch plantings")


def planter(f, lx, ly):
    """A stone planter with soil and three shrub clumps, standing on the frame's ground (z 0)."""
    f.box("planter", "planter", lx, ly, -2.0, 56.0, 130.0, 46.0)
    f.box("planter_rim", "black_metal", lx, ly, 56.0, 62.0, 140.0, 54.0)
    f.box("planter_soil", "soil", lx, ly, 60.0, 63.0, 118.0, 36.0)
    f.ell("planter_shrub", "shrub", lx, ly, 92.0, 34.0, 24.0, 26.0)
    f.ell("planter_shrub2", "shrub2", lx - 34.0, ly, 84.0, 22.0, 18.0, 20.0)
    f.ell("planter_shrub2", "shrub2", lx + 34.0, ly, 85.0, 24.0, 19.0, 21.0)
    bump("planters")


def uplight(f, lx, ly):
    """A small ground uplight washing an arch: black base, brass rim, emissive lens."""
    f.cyl("uplight_base", "black_metal", lx, ly, 0.0, 26.0, 9.0)
    f.cyl("uplight_rim", "brass", lx, ly, 24.0, 28.0, 10.0)
    f.box("uplight_lens", "lens", lx, ly, 28.0, 37.0, 13.0, 13.0)
    bump("uplights")


def bench(f, rng, lx, ly, z0, yaw):
    """A park bench, 1.8 m, on the real ParkX slat and bar meshes (the out_park bench recipe):
    five seat slats, two back slats and chamfered black bar frames; it faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(5):
        bf.mesh("bench_slat", "bench_seat", "bench_slat", -20.0 + k * 10.5, 0.0, 44.0)
    for k in range(2):
        bf.mesh("bench_slat_back", "bench_back", "bench_slat", -26.0, 0.0, 64.0 + k * 11.0)
    for side in (-80.0, 80.0):
        bf.mesh("bench_frame", "bench_bar", "bench_metal", 22.0, side, 22.0, sx=0.04, sy=0.05, sz=0.44)
        bf.mesh("bench_frame", "bench_bar", "bench_metal", -26.0, side, 39.0, sx=0.04, sy=0.05, sz=0.78)
        bf.mesh("bench_frame", "bench_bar", "bench_metal", -2.0, side, 42.0, sx=0.52, sy=0.04, sz=0.04)
    bf.mesh("bench_frame", "bench_bar", "bench_metal", -26.0, 0.0, 76.0, sx=0.035, sy=1.68, sz=0.04)
    bump("benches")


# ------------------------------------------------------------------ arches and globes
def arch_points():
    """Six (ly, z) points on the arc rib: an ellipse from one post top to the other through the crown."""
    pts = []
    for k in range(6):
        th = math.pi * k / 5.0
        pts.append((ARCH_HALF * math.cos(th), POST_TOP + (CROWN - POST_TOP) * math.sin(th)))
    return pts


def build_arch(f, rng, lx, gz):
    """One tunnel arch at path offset lx: base plates, dark posts with brass collars, the 5-chord
    arc rib, mulch beds with planting at both feet, and an uplight on the alternating side."""
    for side in (-1, 1):
        f.box("arch_plate", "stone_dark", lx, side * ARCH_HALF, gz - 2.0, gz + 4.0, 46.0, 46.0)
        f.box("arch_post", "black_metal", lx, side * ARCH_HALF, gz + 4.0, gz + POST_TOP, 12.0, 12.0)
        f.cyl("arch_collar", "brass", lx, side * ARCH_HALF, gz + 262.0, gz + 272.0, 8.0)
        f.cyl("arch_collar", "steel", lx, side * ARCH_HALF, gz + 282.0, gz + 288.0, 7.5)
        sub = f.sub(lx, 0.0, 0.0, gz)
        arch_planting(sub, rng, side)
    pts = arch_points()
    for a, b in zip(pts, pts[1:]):
        f.seg("arch_rib", "black_metal", (lx, -a[0], a[1]), (lx, -b[0], b[1]), 6.0, shadow=True)
    bump("arches")


def globe(f, idx, x, y, z, span_yaw):
    """One hanging globe at (x, y, z) (the wire point): drop rod, cap, emissive sphere; every
    fourth globe is a framed glass lantern with a lit core instead of a bare globe."""
    if idx % 4 == 3:
        f.b.cyl("glass_drop", "black_metal", x, y, z - 7.0, 14.0, 1.2)
        f.b.box("glass_cap", "black_metal", x, y, z - 15.5, 18.0, 18.0, 3.0, yaw=span_yaw)
        f.b.box("glass_cap", "black_metal", x, y, z - 39.5, 18.0, 18.0, 3.0, yaw=span_yaw)
        for sx in (-7.0, 7.0):
            for sy in (-7.0, 7.0):
                px, py = rel(x, y, span_yaw, sx, sy)
                f.b.box("glass_post", "black_metal", px, py, z - 27.0, 2.0, 2.0, 23.0, yaw=span_yaw)
        f.b.box("glass_core", "bulb", x, y, z - 27.0, 11.0, 11.0, 16.0, yaw=span_yaw)
        f.b.box("glass_shell", "glass", x, y, z - 27.0, 15.0, 15.0, 20.0, yaw=span_yaw)
        bump("glass lanterns")
    else:
        mk = "glow_warm" if idx % 2 == 0 else "amber"
        f.b.cyl("globe_drop", "black_metal", x, y, z - 16.0, 32.0, 1.2)
        f.b.cyl("globe_cap", "black_metal", x, y, z - 34.0, 4.0, 4.5)
        f.b.ell("globe", mk, x, y, z - 47.0, 14.0, 14.0, 12.0)
        bump("globes")


def build_wires(f, x0, x1, gz0, gz1, span_yaw):
    """Three light wires along the tunnel (crown + two sides), hung with globes every 150 cm."""
    lines = [(0.0, CROWN_WIRE_Z), (SIDE_WIRE_Y, SIDE_WIRE_Z), (-SIDE_WIRE_Y, SIDE_WIRE_Z)]
    idx = [0]
    for ly, wz in lines:
        a = f.world(x0, ly)
        b = f.world(x1, ly)
        za = gz0 + wz
        zb = gz1 + wz
        f.b.seg("tunnel_wire", "wire", (a[0], a[1], za), (b[0], b[1], zb), 1.2)
        dist = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(2, int(dist / GLOBE_DX))
        for k in range(n + 1):
            t = k / n
            globe(f, idx[0], a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t,
                  za + (zb - za) * t, span_yaw)
            idx[0] += 1
    bump("wire runs", 3)


# ------------------------------------------------------------------ path, entries, cafe
def build_bay(f, lx, gz):
    """One 3 m path bay at offset lx: a soil bed, four pale paver slabs with joints and dark edge strips."""
    f.box("path_bed", "soil", lx, 0.0, -8.0, 0.0, PITCH + 20.0, 400.0)
    for sx in (-75.0, 75.0):
        for sy in (-85.0, 85.0):
            f.boxc("path_slab", "pavers", lx + sx, sy, 4.0, 140.0, 160.0, 8.0)
    for sy in (-185.0, 185.0):
        f.box("path_edge", "stone_dark", lx, sy, 0.0, 9.0, PITCH + 10.0, 20.0)
    bump("path bays")


def build_entry(b, clear, f, rng, rect, lx_arch, lx_out, gz, yaw, name, outward_yaw):
    """A tunnel entry: the walk's name on the end arch, and stone planters flanking the path just
    outside it. Each planter is checked and claimed on its own; a blocked planter is skipped."""
    x, y = f.world(lx_arch, 0.0)
    b.text("walk_sign", name, x, y, gz + CROWN + 42.0, outward_yaw, 24.0, (255, 220, 170))
    for side in (-1, 1):
        px, py = f.world(lx_out, side * 300.0)
        if not (rect[0] + 100.0 <= px <= rect[1] - 100.0 and rect[2] + 100.0 <= py <= rect[3] - 100.0):
            log(f"entry {name}: planter at ({px:.0f},{py:.0f}) outside the park rect, skipped")
            continue
        pgz = land(clear, px, py)
        if pgz is None or abs(pgz - gz) > GROUND_TOL:
            log(f"entry {name}: planter at ({px:.0f},{py:.0f}) has no level ground, skipped")
            continue
        x0, x1, y0, y1 = rot_aabb(px, py, yaw, 75.0, 35.0)
        if not clear.is_clear(x0, x1, y0, y1, pgz - 5.0, pgz + 70.0, margin=20.0,
                              what=f"entry {name} planter"):
            continue
        planter(f.sub(lx_out, side * 300.0, 0.0, pgz), 0.0, 0.0)
        clear.claim(x0, x1, y0, y1, pgz - 5.0, pgz + 70.0)
    bump("walk entries")


def cafe_table(f, lx, ly):
    """A round cafe table with cups and two pedestal stools, standing on the frame's floor top (z 17)."""
    f.cyl("cafe_table_base", "black_metal", lx, ly, 15.0, 21.0, 26.0)
    f.cyl("cafe_table_stem", "steel", lx, ly, 19.0, 76.0, 4.0)
    f.cyl("cafe_table_top", "tabletop", lx, ly, 76.0, 80.0, 42.0)
    for sgn in (-1, 1):
        f.cyl("cafe_cup", "white", lx + sgn * 14.0, ly + 10.0, 80.0, 88.0, 4.2)
    for dx, dy in ((0.0, 68.0), (0.0, -68.0)):
        f.cyl("cafe_stool_base", "black_metal", lx + dx, ly + dy, 15.0, 20.0, 20.0)
        f.cyl("cafe_stool_post", "steel", lx + dx, ly + dy, 19.0, 48.0, 3.2)
        f.cyl("cafe_stool_seat", "awning", lx + dx, ly + dy, 48.0, 54.0, 20.0)
    bump("cafe tables")


def build_cafe(f, rng, cx, cy, yaw, gz, name):
    """A garden cafe at (cx, cy) turned yaw (front = +ly): stone plinth and floor, corner posts,
    stone-and-glass walls, a counter with a stone top and steel slats, a back shelf with tea urns,
    cups and a glass pastry case, a flat glass roof with a steel edge, a hanging name board and a
    menu board, two tables with stools, flanking planters and one warm light inside."""
    cf = Frame(f.b, cx, cy, gz, yaw=yaw)
    cf.box("cafe_plinth", "stone", 0.0, 40.0, -30.0, 10.0, 590.0, 560.0)
    cf.box("cafe_floor", "pavers", 0.0, 40.0, 10.0, 17.0, 605.0, 575.0)
    fl = 17.0
    for sx in (-262.0, 262.0):
        for sy in (-118.0, 118.0):
            cf.box("cafe_post", "black_metal", sx, sy, fl - 2.0, 276.0, 9.0, 9.0)
    cf.box("cafe_beam", "black_metal", 0.0, 118.0, 264.0, 276.0, 540.0, 9.0)
    cf.box("cafe_beam", "black_metal", 0.0, -118.0, 264.0, 276.0, 540.0, 9.0)
    cf.box("cafe_back", "stone", 0.0, -122.0, fl, 122.0, 530.0, 6.0)
    cf.box("cafe_back_glass", "glass", 0.0, -122.0, 122.0, 238.0, 530.0, 4.0)
    for lx in (-176.0, 0.0, 176.0):
        cf.box("cafe_mullion", "black_metal", lx, -118.0, fl, 238.0, 6.0, 3.0)
    for sx in (-265.0, 265.0):
        cf.box("cafe_side", "stone", sx, -30.0, fl, 92.0, 5.0, 180.0)
        cf.box("cafe_side_glass", "glass", sx, -30.0, 92.0, 238.0, 4.0, 180.0)
        cf.box("cafe_side_trim", "black_metal", sx, -30.0, 88.0, 96.0, 6.0, 184.0)
    cf.box("cafe_counter", "black_metal", 0.0, 108.0, fl, 96.0, 525.0, 56.0)
    cf.box("cafe_counter_top", "white", 0.0, 112.0, 96.0, 103.0, 548.0, 74.0)
    for k in range(11):
        cf.box("cafe_slat", "steel", -240.0 + k * 48.0, 137.5, 30.0, 92.0, 5.0, 3.0)
    cf.box("cafe_shelf", "steel", 0.0, -92.0, 128.0, 132.0, 480.0, 30.0)
    for lx in (-180.0, 0.0, 180.0):
        cf.box("cafe_bracket", "black_metal", lx, -108.0, 108.0, 128.0, 6.0, 22.0)
    for ux in (-150.0, 150.0):
        cf.cyl("cafe_urn", "steel", ux, -92.0, 132.0, 168.0, 17.0)
        cf.cyl("cafe_urn_lid", "black_metal", ux, -92.0, 168.0, 176.0, 18.0)
        cf.box("cafe_urn_tap", "brass", ux, -74.0, 140.0, 148.0, 5.0, 12.0)
    for k in range(6):
        cf.cyl("cafe_cup", "white", 60.0 + k * 26.0, 122.0, 103.0, 111.0, 4.6)
    cf.box("cafe_case_base", "black_metal", -170.0, 112.0, 103.0, 108.0, 150.0, 52.0)
    cf.box("cafe_case_glass", "glass", -170.0, 112.0, 108.0, 136.0, 146.0, 48.0)
    cf.box("cafe_case_top", "black_metal", -170.0, 112.0, 136.0, 140.0, 152.0, 54.0)
    for k in range(5):
        cf.cyl("cafe_plate", "white", -220.0 + k * 25.0, 112.0, 108.0, 110.0, 9.0)
        cf.ell("cafe_pastry", "umb", -220.0 + k * 25.0, 112.0, 115.0, 6.5, 6.5, 5.0)
    cf.box("cafe_crate", "black_metal", -215.0, -70.0, fl, fl + 34.0, 84.0, 56.0)
    for k in range(3):
        cf.cyl("cafe_bottle", "glass", -232.0 + k * 22.0, -68.0, fl + 34.0, fl + 60.0, 6.0)
    cf.box("cafe_roof", "glass", 0.0, 0.0, 276.0, 280.0, 600.0, 420.0)
    for lx in (-200.0, 0.0, 200.0):
        cf.box("cafe_roof_bar", "steel", lx, 0.0, 280.0, 284.0, 8.0, 420.0)
    cf.box("cafe_fascia", "steel", 0.0, 205.0, 268.0, 284.0, 610.0, 12.0)
    cf.box("cafe_fascia", "steel", 0.0, -205.0, 268.0, 284.0, 610.0, 12.0)
    cf.box("cafe_sign", "black_metal", 0.0, 152.0, 236.0, 272.0, 430.0, 10.0)
    for lx in (-150.0, 150.0):
        cf.cyl("cafe_sign_rod", "steel", lx, 152.0, 270.0, 277.0, 1.6)
    cf.text("cafe_sign", name, 0.0, 159.0, 254.0, 24.0, (255, 220, 170), yaw=90.0)
    cf.box("cafe_menu", "black_metal", 170.0, 139.0, 34.0, 90.0, 160.0, 4.0)
    cf.text("cafe_menu", "TEA - BROTH - RICE", 170.0, 143.0, 62.0, 8.0, (255, 220, 170), yaw=90.0)
    cafe_table(cf, -150.0, 245.0)
    cafe_table(cf, 150.0, 245.0)
    planter(cf, -380.0, 60.0)
    planter(cf, 380.0, 60.0)
    cf.light("cafe_light", 0.0, 20.0, 210.0, 28.0, 800.0)
    bump("cafes")
    log(f"cafe {name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, ground z {gz:.1f}")


# ------------------------------------------------------------------ planning
def plan_walk(clear, sx, sy, yaw, z_ref, rect):
    """Plan a walk from (sx, sy) along yaw: arch stations every PITCH plus a ground height per
    bay. Returns (stations, bays) with world (x, y, gz), or None when fewer than MIN_ARCHES
    arches fit. Checks only; nothing is claimed."""
    stations = []
    for i in range(MAX_ARCHES):
        x, y = rel(sx, sy, yaw, i * PITCH, 0.0)
        if not (rect[0] + 500.0 <= x <= rect[1] - 500.0 and rect[2] + 500.0 <= y <= rect[3] - 500.0):
            break
        cx, cy = x, y
        px, py = rel(sx, sy, yaw, i * PITCH, ARCH_HALF + 120.0)
        qx, qy = rel(sx, sy, yaw, i * PITCH, -ARCH_HALF - 120.0)
        if RWK.rw_keepout(cx, cy) or RWK.rw_keepout(px, py) or RWK.rw_keepout(qx, qy):
            log(f"walk from ({sx:.0f},{sy:.0f}): arch {i} inside the River Walk keep-out, walk ends here")
            break
        gz = land(clear, cx, cy)
        gp = land(clear, px, py)
        gq = land(clear, qx, qy)
        if gz is None or gp is None or gq is None:
            log(f"walk from ({sx:.0f},{sy:.0f}): arch {i} has no land ground, walk ends here")
            break
        if max(abs(gz - z_ref), abs(gp - z_ref), abs(gq - z_ref)) > GROUND_TOL:
            log(f"walk from ({sx:.0f},{sy:.0f}): arch {i} ground too far off park level, walk ends here")
            break
        x0, x1, y0, y1 = rot_aabb(cx, cy, yaw, 90.0, ARCH_HALF + 130.0)
        if not clear.is_clear(x0, x1, y0, y1, min(gz, gp, gq) - 10.0, max(gz, gp, gq) + CROWN + 60.0,
                              margin=20.0, what=f"walk arch {i} at ({cx:.0f},{cy:.0f})"):
            break
        stations.append((x, y, gz))
    if len(stations) < MIN_ARCHES:
        return None
    bays = []
    for i in range(len(stations) - 1):
        x, y = rel(sx, sy, yaw, i * PITCH + PITCH / 2.0, 0.0)
        gz = land(clear, x, y)
        if gz is None or abs(gz - z_ref) > GROUND_TOL:
            return None
        x0, x1, y0, y1 = rot_aabb(x, y, yaw, PITCH / 2.0 + 15.0, 200.0)
        if not clear.is_clear(x0, x1, y0, y1, gz - 12.0, gz + 40.0, margin=15.0,
                              what=f"walk path bay {i} at ({x:.0f},{y:.0f})"):
            return None
        # the wire band over the bay: wires and globes hang here, so a tree canopy at tunnel
        # height blocks the bay just as a trunk at ground level does
        if not clear.is_clear(x0, x1, y0, y1, gz + 250.0, gz + CROWN + 60.0, margin=15.0,
                              what=f"walk wire band {i} at ({x:.0f},{y:.0f})"):
            return None
        bays.append((x, y, gz))
    return stations, bays


def claim_box(clear, cx, cy, yaw, hx, hy, z0, z1):
    x0, x1, y0, y1 = rot_aabb(cx, cy, yaw, hx, hy)
    clear.claim(x0, x1, y0, y1, z0, z1)


def build_walk(b, clear, rng, rect, sx, sy, yaw, stations, bays, name):
    """Claim every arch and bay box, then queue the tunnel, benches and entry signs."""
    f = Frame(b, sx, sy, 0.0, yaw=yaw)
    for i, (x, y, gz) in enumerate(stations):
        claim_box(clear, x, y, yaw, 90.0, ARCH_HALF + 130.0, gz - 10.0, gz + CROWN + 60.0)
    for x, y, gz in bays:
        claim_box(clear, x, y, yaw, PITCH / 2.0 + 15.0, 200.0, gz - 12.0, gz + 40.0)
        claim_box(clear, x, y, yaw, PITCH / 2.0 + 15.0, 200.0, gz + 250.0, gz + CROWN + 60.0)
    for i, (x, y, gz) in enumerate(stations):
        build_arch(f.sub(i * PITCH, 0.0, 0.0, gz), rng, 0.0, 0.0)
        if i % 2 == 0:              # uplights alternate sides down the walk
            uplight(f.sub(i * PITCH, 0.0, 0.0, gz), 0.0, 260.0 if (i // 2) % 2 == 0 else -260.0)
    for i, (x, y, gz) in enumerate(bays):
        lx = i * PITCH + PITCH / 2.0
        build_bay(f.sub(lx, 0.0, 0.0, gz), 0.0, 0.0)
    x0 = 0.0
    x1 = (len(stations) - 1) * PITCH
    build_wires(f, x0, x1, stations[0][2], stations[-1][2], yaw)
    mid = bays[len(bays) // 2]
    mx, my = rel(sx, sy, yaw, (len(stations) - 1) * PITCH / 2.0, 0.0)
    b.light("tunnel_light", mx, my, mid[2] + 300.0, 20.0, 1100.0)
    build_entry(b, clear, f, rng, rect, 0.0, -150.0, stations[0][2], yaw, name, yaw + 180.0)
    build_entry(b, clear, f, rng, rect, x1, x1 + 150.0, stations[-1][2], yaw, name, yaw)
    for bi in (len(bays) // 3, 2 * len(bays) // 3):     # benches beside the path, facing it
        bx, by = rel(sx, sy, yaw, bi * PITCH + PITCH / 2.0, 480.0)
        bz = land(clear, bx, by)
        if bz is None or abs(bz - bays[bi][2]) > GROUND_TOL:
            log(f"walk {name}: bench {bi} has no level ground, skipped")
            continue
        x0b, x1b, y0b, y1b = rot_aabb(bx, by, yaw + 90.0, 60.0, 100.0)
        if not clear.is_clear(x0b, x1b, y0b, y1b, bz - 5.0, bz + 110.0, margin=20.0,
                              what=f"walk {name} bench {bi}"):
            continue
        bench(f.sub(bi * PITCH + PITCH / 2.0, 480.0, bz, 90.0), rng, 0.0, 0.0, 0.0, 0.0)
        clear.claim(x0b, x1b, y0b, y1b, bz - 5.0, bz + 110.0)
    bump("walks")
    log(f"walk {name}: {len(stations)} arches, {len(bays)} path bays from ({sx:.0f},{sy:.0f}) yaw {yaw:.0f}")


def try_cafe(b, clear, rng, rect, sx, sy, yaw, stations, z_ref, name):
    """Try one cafe beside the end of a walk: inside the park rect, flat, clear, then built."""
    ex, ey = rel(sx, sy, yaw, (len(stations) - 1) * PITCH + 950.0, 800.0)
    if not (rect[0] + 200.0 <= ex <= rect[1] - 200.0 and rect[2] + 200.0 <= ey <= rect[3] - 200.0):
        log(f"cafe {name}: spot outside the park rect, no cafe this site")
        return False
    if RWK.rw_keepout(ex, ey):
        log(f"cafe {name}: spot inside the River Walk keep-out, no cafe this site")
        return False
    gz = land(clear, ex, ey)
    if gz is None or abs(gz - z_ref) > GROUND_TOL:
        log(f"cafe {name}: no level park ground at ({ex:.0f},{ey:.0f}), no cafe this site")
        return False
    samples = [land(clear, px, py) for px, py in
               (rel(ex, ey, yaw, dx, dy) for dx in (-550.0, 550.0) for dy in (-450.0, 450.0))]
    if any(s is None or abs(s - gz) > 40.0 for s in samples):
        log(f"cafe {name}: ground not flat at ({ex:.0f},{ey:.0f}), no cafe this site")
        return False
    x0, x1, y0, y1 = rot_aabb(ex, ey, yaw, 620.0, 470.0)
    if not clear.is_clear(x0, x1, y0, y1, gz - 35.0, gz + 360.0, margin=20.0, what=f"cafe {name}"):
        return False
    f = Frame(b, 0.0, 0.0, 0.0)
    build_cafe(f, rng, ex, ey, yaw, gz, name)
    clear.claim(x0, x1, y0, y1, gz - 35.0, gz + 360.0)
    return True


# ------------------------------------------------------------------ sites
def park_sites():
    """The big parks to build in: the bayfront park, then each landmark park of job 92 (clusters
    of oprk_ actors). Returns (name, rect, max walks)."""
    sites = [("Bayfront park", BAYFRONT, 2)]
    pts = []
    for a in eas.get_all_level_actors():
        if a.get_actor_label().startswith("oprk_"):
            lc = a.get_location()
            pts.append((lc.x, lc.y))
    clusters = []
    for x, y in pts:
        for c in clusters:
            if math.hypot(x - c[0], y - c[1]) < 4000.0:
                c[2].append((x, y))
                break
        else:
            clusters.append([x, y, [(x, y)]])
    for i, c in enumerate(clusters):
        if len(c[2]) < 20:
            continue
        xs = [q[0] for q in c[2]]
        ys = [q[1] for q in c[2]]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sites.append((f"Landmark park {i + 1}", (mx - 2600.0, mx + 2600.0, my - 2600.0, my + 2600.0), 1))
    return sites


def start_spots(clear, rect, z_ref, rng):
    xs = []
    x = rect[0] + 1500.0
    while x <= rect[1] - 1500.0:
        xs.append(x)
        x += 900.0
    ys = []
    y = rect[2] + 1500.0
    while y <= rect[3] - 1500.0:
        ys.append(y)
        y += 900.0
    spots = [(x, y) for x in xs for y in ys]
    rng.shuffle(spots)
    out = []
    for x, y in spots:
        z = land(clear, x, y)
        if z is not None and abs(z - z_ref) <= GROUND_TOL:
            out.append((x, y))
    return out


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(eas.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            eas.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    bump("destroyed", n)


def run():
    load_materials()              # before anything is destroyed: a missing material stops the run intact
    load_meshes()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    rng = random.Random(909)
    total_walks = [0]
    for name, rect, max_walks in park_sites():
        if total_walks[0] >= 4:
            log("walk cap reached (4); further parks skipped")
            break
        z_ref = site_ground(clear, rect)
        if z_ref is None:
            log(f"skip {name}: no flat park ground traced")
            continue
        log(f"{name}: park ground z {z_ref:.1f}")
        made = 0
        tries = 0
        for sx, sy in start_spots(clear, rect, z_ref, rng):
            if made >= max_walks or tries >= 8 or total_walks[0] >= 4:
                break
            tries += 1
            headings = [0.0, 90.0, 180.0, 270.0]
            rng.shuffle(headings)
            for yaw in headings:
                plan = plan_walk(clear, sx, sy, yaw, z_ref, rect)
                if plan is None:
                    continue
                stations, bays = plan
                wname = WALK_NAMES[NAME_I[0] % len(WALK_NAMES)]
                cname = CAFE_NAMES[NAME_I[0] % len(CAFE_NAMES)]
                NAME_I[0] += 1
                build_walk(b, clear, rng, rect, sx, sy, yaw, stations, bays, wname)
                if made == 0:           # one garden cafe per park at most, beside the first walk
                    try_cafe(b, clear, rng, rect, sx, sy, yaw, stations, z_ref, cname)
                made += 1
                total_walks[0] += 1
                log(f"{name}: walk {made} from ({sx:.0f},{sy:.0f}) yaw {yaw:.0f}")
                break
            else:
                log(f"{name}: no heading fitted from ({sx:.0f},{sy:.0f})")
        if made == 0:
            log(f"skip {name}: no walk fitted in {tries} tries")
    b.flush()
    log(f"done: {CNT.get('walks', 0)} walks, {CNT.get('arches', 0)} arches, "
        f"{CNT.get('globes', 0)} glow globes, {CNT.get('glass lanterns', 0)} glass lanterns, "
        f"{CNT.get('path bays', 0)} path bays, {CNT.get('benches', 0)} benches, "
        f"{CNT.get('cafes', 0)} cafes, {CNT.get('planters', 0)} planters, "
        f"{CNT.get('uplights', 0)} uplights, {CNT.get('lights', 0)} point lights, "
        f"{CNT.get('signs', 0)} signs, {CNT.get('destroyed', 0)} old actors removed; "
        f"clearance skipped {clear.skipped} spot(s)")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
