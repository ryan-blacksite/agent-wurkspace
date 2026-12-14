"""1030. par_lantern_canal_walk (prefix plcwx_, folder City/Paradise/LanternCanal).

Job (unreal/Jobs/SWARM.md table row 1030, word for word): "Lantern canal walk: a narrow canal with
lantern-strung bridges, cafes on both banks and gondola docks | plcwx_ | City/Paradise/LanternCanal |
| open".

Governing text read in full: RULES.md (incl. the City build-out rules: additions only, every spot
checked with city_clear.Clearance, never save, destroy only your own prefix), the SWARM.md intro and
the Paradise sections. The row is an add-only hangout: own prefix and folder, Clearance before every
piece, stand on clear.ground(x, y), skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.

Where: Old Town ring-2 blocks first (district_plan.theme_blocks("oldtown"), rects from
outskirts_plan.ALL_COLS / ALL_ROWS), then the Garden District and Wellness blocks as fallback, since
the city is already dense. One canal reach per block at most, up to three reaches. Each reach is a
36 m straight canal (E-W or N-S) through the block centre, shifted +-12 m when the centre is blocked;
the block centre and both shifts are tried in both orientations. Nothing here invents its own water
or its own blocks: the canal is built up from the traced ground (only the PC session may cut
landscape), with a still water sheet between stone walls.

What it builds (every site checked with city_clear.Clearance(own_prefix="plcwx_") first and claimed
after; sub-pieces checked on their own boxes and skipped, logged, when blocked; the whole run is
wrapped so a failure writes its traceback to the log):
- A narrow canal channel: twin stone walls with coping, end walls with a dark culvert opening and a
  plaque carrying the invented name "LANTERN CANAL WALK", a still water sheet, and granite towpaths
  with a darker water-side band and a kerb on both banks. The canal is 5.2 m of water, 36 m long.
- Two lantern-strung bridges: stepped stone footbridges over the canal (four treads a side from each
  towpath to a flat crown), parapets with cap stones following the steps, glowing globe lanterns on
  the crown caps and a warm light under each bridge. Each bridge parapet carries a lit plate reading
  "LANTERN BRIDGE" on both faces.
- Lantern strings: festoon posts on both towpaths with sagging wires across the canal at three
  stations, each hung with five paper lanterns, plus along-bank strings between the posts hung with
  three lanterns each. Paper lanterns are emissive globes in warm and amber.
- Cafes on both banks: four cafe terraces (two per bank), each a granite terrace slab with a dark
  edge band, a pedestal cafe table with a marble top, two chairs facing their table, a cream market
  umbrella, a stone planter with a shrub, and one warm point light.
- Gondola docks: one on each bank mid-reach (one each side of the canal), a granite pontoon
  floating on the water with brass bollards and steel posts, a moored gondola alongside (black hull,
  velvet cockpit, gold trim, chrome ferro at the bow, an oar, a lit stern lantern), two striped
  mooring poles, and mooring ropes.
- Floating paper lanterns drifting on the water, kept clear of the moored gondolas and the bridges.

Rules kept: additions only; destroys only plcwx_* actors at the start; every actor label starts with
plcwx_; no new assets (all meshes are engine shapes or existing kit meshes, all materials exist on
main and none is edited or created); no people; no real brands (all names invented); no browns on
furniture; point lights cast no shadows (at most 40); repeated parts are instanced, one actor per
part/material/mesh; nothing is saved.

Run in the live editor (PC session only, after the city base jobs):
    py "Scripts/par_lantern_canal_walk.py"
Log: par_lantern_canal_walk.txt next to this script. Never saves. Safe to re-run: destroys every
plcwx_* actor first, then rebuilds to the same result.
Units are cm, z is up. Model: SubQ Savant 1.4.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "plcwx_"
FOLDER = "City/Paradise/LanternCanal"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# Existing materials only (RULES.md item 8). Every path was checked in unreal/Content/ on main.
MATS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_white": "/Game/City/Plazas/M_PLZ_White",
    "stone_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "dark_metal": "/Game/City/Storefronts/MI/MI_SF_BlackMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "bulb_warm": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bulb_amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "water": "/Game/City/Plazas/M_PLZ_Water",
    "tabletop": "/Game/City/StreetLife/M_Lifex_TableTop",
    "umbrella": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "velvet": "/Game/Materials/CEO/M_CEO_Velvet",
    "gold": "/Game/Materials/CEO/M_CEO_Gold",
    "chrome": "/Game/Materials/CEO/M_CEO_Chrome",
    "frost": "/Game/Materials/M_Glass_Frosted",
}
CAFE_MESHES = {  # existing hangout-kit furniture (pivots at the floor, chairs face +x)
    "table_top": "/Game/City/Hangout/Downtown/SM_Hrtx_DtableTop",
    "table_ped": "/Game/City/Hangout/Downtown/SM_Hrtx_DtablePed",
    "chair_fabric": "/Game/City/Hangout/Downtown/SM_Hrtx_DchairFabric",
    "chair_steel": "/Game/City/Hangout/Downtown/SM_Hrtx_DchairSteel",
    "umb_base": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbBase",
    "umb_pole": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbPole",
    "umb_canopy": "/Game/City/Hangout/Downtown/SM_Hrtx_UmbCanopy",
    "planter": "/Game/City/Hangout/Downtown/SM_Hrtx_PlanterStone",
    "planter_cope": "/Game/City/Hangout/Downtown/SM_Hrtx_PlanterCope",
    "planter_soil": "/Game/City/Hangout/Downtown/SM_Hrtx_PlanterSoil",
}
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MATS = ("/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text")
NO_SHADOW = ("bulb", "glass", "wire", "water", "frost")

# Canal geometry (local frame: lx along the canal, ly across, z above the site base).
CANAL_L = 3600.0          # 36 m reach
HALF_WATER = 260.0        # 5.2 m of water
WALL_T = 60.0
TOW_W = 260.0
HALF_SITE = HALF_WATER + WALL_T + TOW_W      # 580: outer towpath kerb
HALF_CHECK = 960.0                          # 580 + cafe terraces (to 902) + margin
POST_LINE = HALF_SITE - 60.0                 # festoon post line, 520
WATER_TOP = 18.0
WATER_T = 8.0
WALL_TOP = 42.0
COPE_TOP = 54.0
WALK_TOP = 2.0
BRIDGE_LX = 1200.0
SPAN_LX = (0.0, -1800.0, 1800.0)
CAFE_LX = 600.0
DOCK_LX = 600.0
MAX_REACHES = 3
MAX_LIGHTS = 40

L = []
CNT = {}
SEQ = {"text": 0, "light": 0}
M = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run BEFORE anything is destroyed (item 8)."""
    missing = [path for path in MATS.values() if not eal.does_asset_exist(path)]
    missing += [path for path in CAFE_MESHES.values() if not eal.does_asset_exist(path)]
    if missing:
        raise RuntimeError("asset path missing on main: " + ", ".join(sorted(set(missing))))
    for key, path in MATS.items():
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material did not load: {path} (key {key})")
        M[key] = mat
    if not eal.does_asset_exist(SHRUB):
        log(f"WARNING: shrub mesh missing ({SHRUB}); the planters stay bare")
    log(f"materials: {len(M)} existing assets loaded, none created or edited")


# ------------------------------------------------------------------ transforms and instancing
def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._put(label, CUBE, mk, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            log(f"WARNING: degenerate cylinder {label} at ({x:.0f},{y:.0f},{z:.0f}) len {length:.1f}")
            return
        self._put(label, CYL, mk, tf(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            log(f"WARNING: degenerate ellipsoid {label} at ({x:.0f},{y:.0f},{z:.0f})")
            return
        self._put(label, SPHERE, mk, tf(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, r, h, yaw=0.0):
        if h < 0.5 or r < 0.4:
            return
        self._put(label, CONE, mk, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def seg(self, label, mk, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (wires, rails, ropes, oars)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, tf((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                    yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def mesh(self, label, mk, path, t, shadow=True):
        self._put(label, path, mk, t)

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 200, 140)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], str(kv[0][1]), str(kv[0][2]))):
            shadow = True if mk is None else not any(w in mk for w in NO_SHADOW)
            short = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(f"{label}_{mk or 'own'}_{short}", mesh, M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} lights queued")
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []


B = Batch()


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    mat = unreal.load_asset(TEXT_MATS[0]) or unreal.load_asset(TEXT_MATS[1])
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception as e:  # noqa: BLE001
            log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER)
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if CNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the canal, ly across, z up from oz (the site base)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, zc, r, h):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + zc, r, h, self.yaw)

    def seg(self, label, mk, a, b, r, shadow=False):
        """A cylinder between two frame-local points ((lx, ly, z) each, z above the frame)."""
        pa = self.world(a[0], a[1]) + (self.oz + a[2],)
        pb = self.world(b[0], b[1]) + (self.oz + b[2],)
        self.b.seg(label, mk, pa, pb, r, shadow)

    def text(self, label, words, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 200, 140)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz, self.yaw + yaw)


def rect_of(cx, cy, yaw, hx, hy):
    """Axis-aligned world box of a hx-by-hy half-size rect at (cx, cy) turned yaw (0 or 90 here)."""
    xs, ys = [], []
    for lx in (-hx, hx):
        for ly in (-hy, hy):
            x, y = rel(cx, cy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ site search
def block_rect(name):
    """World rect (x0, x1, y0, y1) of an outskirts block like 'C-S8'."""
    col, row = name.split("-")
    cx0, cx1 = OP.ALL_COLS[col]
    ry0, ry1 = OP.ALL_ROWS[row]
    return (min(cx0, cx1), max(cx0, cx1), min(ry0, ry1), max(ry0, ry1))


def sample_ground(clear, cx, cy, yaw, hl, hw, spread=250.0, nx=9, ny=5):
    """Ground heights over a hl-by-hw (local) grid; None when a sample misses or the spread tops `spread`."""
    zs = []
    for i in range(nx):
        for j in range(ny):
            lx = -hl + 2.0 * hl * i / max(1, nx - 1)
            ly = -hw + 2.0 * hw * j / max(1, ny - 1)
            x, y = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    if max(zs) - min(zs) > spread:
        return None
    return min(zs), max(zs)


def edge_samples(clear, f, side):
    """Ground heights along a towpath kerb line (9 points); None when any sample misses."""
    pts = []
    for k in range(9):
        lx = -CANAL_L / 2.0 + CANAL_L * k / 8.0
        x, y = f.world(lx, side * (HALF_SITE - 15.0))
        z = clear.ground(x, y)
        if z is None:
            return None
        pts.append((lx, z))
    return pts


# ------------------------------------------------------------------ the canal channel
def build_channel(f, s, clear, rng):
    """Twin stone walls with coping, end walls with culverts and name plaques, still water, towpaths."""
    hl = CANAL_L / 2.0
    inner, outer = HALF_WATER, HALF_WATER + WALL_T
    low = s["mn"] - 100.0 - s["base"]   # footing starts a metre under the lowest ground
    for sgn in (-1.0, 1.0):
        mid = sgn * (inner + outer) / 2.0
        f.box("canal_wall", "stone", 0.0, mid, low, WALL_TOP, CANAL_L, WALL_T)
        # coping centred 15 cm toward the water: a nosing lip over the channel, inside the kerb line
        f.box("canal_coping", "stone_white", 0.0, sgn * 280.0, WALL_TOP, COPE_TOP, CANAL_L + 20.0,
              WALL_T + 30.0)
        # towpath strips butt edge to edge: dark band at the water, granite walk, kerb at the outside
        f.box("canal_towpath_band", "stone_dark", 0.0, sgn * (outer + 30.0), -2.0, WALK_TOP + 1.0,
              CANAL_L, 60.0)
        f.box("canal_towpath", "granite", 0.0, sgn * (outer + 145.0), -2.0, WALK_TOP,
              CANAL_L, 170.0)
        f.box("canal_kerb", "stone_white", 0.0, sgn * (HALF_SITE - 15.0), -2.0, 10.0, CANAL_L, 30.0)
        # pilaster strips on the water face: rhythm on the long wall, feet in the water
        for px in (-1500.0, -900.0, -300.0, 300.0, 900.0, 1500.0):
            f.box("canal_pilaster", "stone_white", px, sgn * (inner - 15.0), low, WALL_TOP - 4.0,
                  40.0, 30.0)
        # dark waterline band where the water meets the wall
        f.box("canal_waterline", "stone_dark", 0.0, sgn * (inner - 3.0), WATER_TOP - 2.0,
              WATER_TOP + 6.0, CANAL_L - 40.0, 6.0)
        # skirt under the outer kerb, segmented to follow the ground so no towpath edge floats
        edge = edge_samples(clear, f, sgn)
        for (ax, az), (bx, bz) in zip(edge, edge[1:]):
            zmin = min(az, bz) - 30.0 - s["base"]
            f.box("canal_skirt", "stone", (ax + bx) / 2.0, sgn * (HALF_SITE - 15.0), zmin, -2.0,
                  abs(bx - ax) + 10.0, 34.0)
    # end walls close the channel; the cap sits between the two side copings (butt joints, no overlap)
    for ex in (-hl, hl):
        sgn = 1.0 if ex > 0 else -1.0
        f.box("canal_end", "stone", ex, 0.0, low, WALL_TOP, 60.0, 2 * outer)
        f.box("canal_end_cap", "stone_white", ex, 0.0, WALL_TOP, COPE_TOP, 60.0, 2 * HALF_WATER - 50.0)
        # dark culvert mouth: the canal reads as continuing under the street
        f.box("canal_culvert", "black", ex - sgn * 33.0, 0.0, WATER_TOP, WALL_TOP - 2.0,
              6.0, 180.0)
        f.box("canal_culvert_lintel", "stone_white", ex - sgn * 34.0, 0.0, WALL_TOP - 2.0,
              WALL_TOP + 4.0, 8.0, 220.0)
        # invented-name plaque on the outer face, read along the canal
        f.box("canal_sign_frame", "brass", ex + sgn * 2.0, 0.0, 10.0, 52.0, 4.0, 300.0)
        f.box("canal_sign_plate", "dark_metal", ex + sgn * 5.0, 0.0, 13.0, 49.0, 2.0, 288.0)
        f.text("canal_sign", "LANTERN CANAL WALK", ex + sgn * 8.0, 0.0, 31.0, 18.0, (255, 224, 180),
               yaw=0.0 if sgn > 0 else 180.0)
    # still water: top at WATER_TOP, walls rise above it so no wake line shows
    f.box("canal_water", "water", 0.0, 0.0, WATER_TOP - WATER_T, WATER_TOP, CANAL_L - 120.0,
          2 * HALF_WATER - 12.0)
    bump("canals")


def build_floaters(f, s, rng):
    """Paper lanterns floating on the water: dark base discs with glowing globes, kept clear of the
    moored gondolas and the bridges."""
    for k in range(12):
        lx = rng.choice((rng.uniform(-120.0, 120.0), rng.uniform(1350.0, 1700.0),
                         rng.uniform(-1700.0, -1350.0)))
        ly = rng.uniform(-150.0, 150.0)
        warm = k % 2 == 0
        f.cyl("floater_base", "black", lx, ly, WATER_TOP, WATER_TOP + 3.0, 11.0)
        f.ell("floater_globe", "bulb_warm" if warm else "bulb_amber", lx, ly,
              WATER_TOP + 13.0, 14.0, 14.0, 12.0)
        f.cyl("floater_cap", "black", lx, ly, WATER_TOP + 24.0, WATER_TOP + 26.0, 5.0)
        bump("floating_lanterns")


# ------------------------------------------------------------------ bridges
def build_bridge(f, s, clear, bx, idx):
    """A stepped stone footbridge at lx bx: four treads a side to a flat crown, parapets with caps
    following the steps, globe lanterns and lit name plates. Returns True when built."""
    base = s["base"]
    x0, x1 = bx - 150.0, bx + 150.0
    if not clear.is_clear(x0, x1, -HALF_SITE - 20.0, HALF_SITE + 20.0, s["mn"] - 50.0, base + 360.0,
                          margin=10.0, what=f"bridge {idx}"):
        return False
    # (cy, sy, top): slabs butt edge to edge; the landing is solid from the towpath, the arch open
    treads = [(0.0, 520.0, 108.0),
              (-330.0, 140.0, 84.0), (330.0, 140.0, 84.0),
              (-450.0, 100.0, 60.0), (450.0, 100.0, 60.0),
              (-525.0, 50.0, 36.0), (525.0, 50.0, 36.0)]
    for cy, sy, top in treads:
        z0 = 2.0 if sy <= 50.0 else top - 22.0
        f.box("bridge_deck", "stone", bx, cy, z0, top, 260.0, sy)
        # parapet walls on both deck edges, sitting on the tread, with a cap stone
        for ex in (bx - 119.0, bx + 119.0):
            f.box("bridge_parapet", "stone", ex, cy, top, top + 90.0, 22.0, sy)
            f.box("bridge_cap", "stone_white", ex, cy, top + 90.0, top + 102.0, 32.0, sy + 4.0)
    # decorative arch ring on both faces, following a half-ellipse under the crown
    for ex in (bx - 136.0, bx + 136.0):
        prev = None
        n = 10
        for k in range(n + 1):
            yy = -540.0 + 1080.0 * k / n
            zz = 10.0 + 58.0 * math.sqrt(max(0.0, 1.0 - (yy / 560.0) ** 2))
            if prev is not None:
                dy, dz = yy - prev[0], zz - prev[1]
                ln = math.hypot(dy, dz)
                if ln >= 4.0:
                    f.box("bridge_arch_ring", "stone_white", ex, (yy + prev[0]) / 2.0,
                          (zz + prev[1]) / 2.0 - 9.0, 12.0, ln - 2.0, 18.0,
                          roll=math.degrees(math.atan2(dz, dy)))
            prev = (yy, zz)
        f.box("bridge_keystone", "stone_white", ex, 0.0, 68.0, 84.0, 12.0, 26.0)
    # globe lanterns on the crown caps (four corners)
    for ex in (bx - 119.0, bx + 119.0):
        for ey in (-230.0, 230.0):
            f.cyl("bridge_lamp_post", "steel", ex, ey, 210.0, 280.0, 3.2)
            f.ell("bridge_lamp_glass", "glass", ex, ey, 294.0, 12.0, 12.0, 14.0)
            f.ell("bridge_lamp", "bulb_warm", ex, ey, 294.0, 7.0, 7.0, 9.0)
            f.cone("bridge_lamp_cap", "dark_metal", ex, ey, 306.0, 8.0, 12.0)
    f.light("bridge_light", bx, 0.0, 60.0, 20.0, 500.0)
    # lit name plates on both parapet faces at the crown
    for ex, eyaw in ((bx - 132.0, 180.0), (bx + 132.0, 0.0)):
        out = 1.0 if eyaw == 0.0 else -1.0
        f.box("bridge_plate_frame", "brass", ex, 0.0, 124.0, 168.0, 4.0, 200.0)
        f.box("bridge_plate", "dark_metal", ex + out * 3.0, 0.0, 127.0, 165.0, 2.0, 190.0)
        f.text("bridge_sign", "LANTERN BRIDGE", ex + out * 6.0, 0.0, 146.0, 16.0,
               (255, 224, 180), yaw=eyaw)
    clear.claim(x0, x1, -HALF_SITE - 20.0, HALF_SITE + 20.0, s["mn"] - 50.0, base + 360.0)
    bump("bridges")
    log(f"  bridge {idx}: built at lx {bx:.0f}")
    return True


# ------------------------------------------------------------------ lantern strings
def festoon_post(f, lx, ly):
    """One festoon post on a towpath: plinth, shaft, brass collar, finial. Returns the hang height."""
    f.box("post_base", "dark_metal", lx, ly, -2.0, 4.0, 44.0, 44.0)
    f.cyl("post_plinth", "black", lx, ly, 2.0, 18.0, 14.0)
    f.cyl("post_shaft", "black", lx, ly, 10.0, 360.0, 4.4)
    f.cyl("post_collar", "brass", lx, ly, 310.0, 318.0, 6.0)
    f.cyl("post_finial", "brass", lx, ly, 360.0, 372.0, 4.0)
    bump("festoon_posts")
    return 352.0


def hang_lantern(f, lx, ly, zc, span_yaw, warm):
    """One paper lantern hanging at (lx, ly, zc): drop rod, caps, ribbed globe."""
    mk = "bulb_warm" if warm else "bulb_amber"
    f.cyl("string_drop", "black", lx, ly, zc + 12.0, zc + 44.0, 1.2)
    f.cyl("string_cap", "black", lx, ly, zc + 8.0, zc + 12.0, 5.0)
    f.ell("string_lantern", mk, lx, ly, zc, 13.0, 13.0, 12.0, yaw=span_yaw)
    for dz in (-5.0, 1.0, 7.0):
        rr = 13.0 * math.sqrt(max(0.05, 1.0 - (dz / 12.0) ** 2)) + 0.4
        f.cyl("string_rib", "wire", lx, ly, zc + dz - 0.7, zc + dz + 0.7, rr)


def _string(f, pa, pb, ns, sag_frac, lantern_ts, warm0):
    """A sagging wire between two frame-local points, with hanging lanterns at the given fractions."""
    dist = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    sag = min(80.0, dist * sag_frac)
    pts = [(pa[0] + (pb[0] - pa[0]) * k / ns, pa[1] + (pb[1] - pa[1]) * k / ns,
            pa[2] + (pb[2] - pa[2]) * k / ns - sag * 4.0 * (k / ns) * (1.0 - k / ns))
           for k in range(ns + 1)]
    for a, b in zip(pts, pts[1:]):
        f.seg("string_wire", "wire", a, b, 1.2)
    span_yaw = math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))
    for k, t in enumerate(lantern_ts):
        lx = pa[0] + (pb[0] - pa[0]) * t
        ly = pa[1] + (pb[1] - pa[1]) * t
        zc = pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t)
        hang_lantern(f, lx, ly, zc - 44.0, span_yaw, (k + warm0) % 2 == 0)


def build_strings(f, s, clear):
    """Wires across the canal at three stations (five lanterns each) and along each bank between
    the posts (three lanterns each), on festoon posts at both ends."""
    hang = 352.0
    ok = []
    for lx in SPAN_LX:
        ax, ay = f.world(lx, POST_LINE)
        bx, by = f.world(lx, -POST_LINE)
        x0, x1 = min(ax, bx) - 40.0, max(ax, bx) + 40.0
        y0, y1 = min(ay, by) - 40.0, max(ay, by) + 40.0
        if not clear.is_clear(x0, x1, y0, y1, s["base"] + 180.0, s["base"] + 420.0, margin=10.0,
                              what=f"canal string x {lx:.0f}"):
            continue
        for sgn in (-1.0, 1.0):
            festoon_post(f, lx, sgn * POST_LINE)
        _string(f, (lx, POST_LINE, hang), (lx, -POST_LINE, hang), 6, 0.07,
                (0.2, 0.35, 0.5, 0.65, 0.8), 0 if lx <= 0 else 1)
        bump("string_spans")
        ok.append(lx)
    for bank in (-1.0, 1.0):
        for a, b in ((SPAN_LX[1], SPAN_LX[0]), (SPAN_LX[0], SPAN_LX[2])):
            if a not in ok or b not in ok:
                continue
            _string(f, (a, bank * POST_LINE, hang), (b, bank * POST_LINE, hang), 8, 0.04,
                    (0.3, 0.5, 0.7), 1 if bank > 0 else 0)
            bump("string_spans")


# ------------------------------------------------------------------ cafes
def build_cafe(f, s, clear, lx, bank, idx):
    """One cafe terrace on a bank: slab with a dark edge, table, two chairs facing it, umbrella,
    planter with a shrub, one warm light. Checked and claimed on its own box."""
    cy = bank * 741.0
    y0, y1 = sorted((bank * 580.0, bank * 902.0))
    x0, x1 = lx - 280.0, lx + 280.0
    if not clear.is_clear(x0, x1, y0, y1, s["base"] - 5.0, s["base"] + 300.0, margin=15.0,
                          what=f"cafe {idx}"):
        return False
    gz = 6.0
    f.box("cafe_terrace", "granite", lx, cy, -2.0, gz, 560.0, 322.0)
    f.box("cafe_terrace_edge", "stone_dark", lx, bank * 893.0, -2.0, gz + 2.0, 560.0, 18.0)
    wx, wy = f.world(lx, cy)
    B.mesh("cafe_table_top", "tabletop", CAFE_MESHES["table_top"],
           tf(wx, wy, s["base"] + gz))
    B.mesh("cafe_table_ped", "black", CAFE_MESHES["table_ped"],
           tf(wx, wy, s["base"] + gz))
    B.cyl("cafe_table_collar", "black", wx, wy, s["base"] + gz + 68.0, s["base"] + gz + 73.0, 12.0)
    for sgn in (1, -1):          # two chairs facing the table across it
        fy = cy + sgn * 105.0
        face_yaw = -90.0 if sgn > 0 else 90.0
        fx, fy_w = f.world(lx, fy)
        B.mesh("cafe_chair_fabric", "velvet", CAFE_MESHES["chair_fabric"],
               tf(fx, fy_w, s["base"] + gz, face_yaw))
        B.mesh("cafe_chair_steel", "steel", CAFE_MESHES["chair_steel"],
               tf(fx, fy_w, s["base"] + gz, face_yaw))
        B.cyl("cafe_plate", "stone_white", wx + 12.0, wy + sgn * 16.0, s["base"] + gz + 78.0,
              s["base"] + gz + 79.0, 9.0)
    ux, uy = f.world(lx + 130.0, cy)
    B.mesh("cafe_umb_base", "stone_dark", CAFE_MESHES["umb_base"], tf(ux, uy, s["base"] + gz))
    B.mesh("cafe_umb_pole", "steel", CAFE_MESHES["umb_pole"], tf(ux, uy, s["base"] + gz))
    B.mesh("cafe_umb_canopy", "umbrella", CAFE_MESHES["umb_canopy"], tf(ux, uy, s["base"] + gz))
    px, py = f.world(lx - 200.0, cy)
    B.mesh("cafe_planter", "planter", CAFE_MESHES["planter"], tf(px, py, s["base"] + gz))
    B.mesh("cafe_planter_cope", "stone_white", CAFE_MESHES["planter_cope"], tf(px, py, s["base"] + gz))
    B.mesh("cafe_planter_soil", "soil", CAFE_MESHES["planter_soil"], tf(px, py, s["base"] + gz))
    if unreal.load_asset(SHRUB) is not None:
        B.mesh("cafe_shrub", None, SHRUB, tf(px, py, s["base"] + gz + 52.0, (idx * 47.0) % 360.0,
                                             0.0, 0.0, 0.45, 0.45, 0.45))
    f.light("cafe_light", lx, cy, 230.0, 16.0, 450.0)
    clear.claim(x0, x1, y0, y1, s["base"] - 5.0, s["base"] + 300.0)
    bump("cafes")
    return True


# ------------------------------------------------------------------ gondola docks
def build_gondola(f, lx, ly, yaw, idx):
    """A moored gondola: black lofted-looking hull (long ellipsoid), velvet cockpit, prow rise with
    a chrome ferro, stern platform and lit lantern, two seats, an oar and rope fenders."""
    g = f.sub(lx, ly, yaw)
    g.ell("gondola_hull", "black", 0.0, 0.0, 26.0, 450.0, 65.0, 32.0)
    g.ell("gondola_deck", "black", 0.0, 0.0, 42.0, 420.0, 54.0, 8.0)
    g.ell("gondola_cockpit", "velvet", 0.0, 0.0, 47.0, 270.0, 40.0, 6.0)
    # prow rise and the ferro (steel blade with teeth)
    g.cone("gondola_prow", "black", 440.0, 0.0, 52.0, 14.0, 70.0)
    g.box("ferro_blade", "chrome", 452.0, 0.0, 96.0, 176.0, 6.0, 3.5)
    for k in range(4):
        z0 = 102.0 + 14.0 * k
        g.box("ferro_tooth", "chrome", 440.0, 0.0, z0, z0 + 5.0, 22.0, 3.0)
    g.ell("ferro_curl", "chrome", 452.0, 0.0, 184.0, 12.0, 3.5, 14.0)
    # stern platform, risso curl and the lit lantern
    g.box("gondola_stern_deck", "stone_dark", -340.0, 0.0, 40.0, 44.0, 130.0, 74.0)
    g.cone("gondola_risso", "black", -442.0, 0.0, 56.0, 10.0, 52.0)
    g.cyl("gondola_lantern_post", "brass", -390.0, 28.0, 44.0, 92.0, 2.6)
    g.ell("gondola_lantern_glass", "frost", -390.0, 28.0, 100.0, 7.0, 7.0, 9.0)
    g.ell("gondola_lantern_core", "bulb_warm", -390.0, 28.0, 100.0, 4.0, 4.0, 5.5)
    g.cone("gondola_lantern_cap", "brass", -390.0, 28.0, 112.0, 6.0, 10.0)
    # seats, gold trim and the oar shipped on its forcola
    for sx in (-80.0, 80.0):
        g.ell("gondola_seat", "velvet", sx, 0.0, 54.0, 42.0, 30.0, 9.0)
        g.box("gondola_seat_back", "velvet", sx - 36.0, 0.0, 52.0, 78.0, 6.0, 46.0)
    g.seg("gondola_rail", "gold", (-420.0, 50.0, 44.0), (420.0, 50.0, 44.0), 1.4)
    g.seg("gondola_rail", "gold", (-420.0, -50.0, 44.0), (420.0, -50.0, 44.0), 1.4)
    g.seg("gondola_oar", "black", (-120.0, -40.0, 96.0), (-330.0, -12.0, 26.0), 3.0)
    g.box("gondola_oar_blade", "black", -362.0, -10.0, 20.0, 23.0, 60.0, 12.0, pitch=-32.0)
    for fx in (-210.0, 210.0):
        g.ell("gondola_fender", "wire", fx, 64.0, 38.0, 7.0, 7.0, 7.0)
    bump("gondolas")


def build_pole(f, px, py):
    """One striped mooring pole in the water: white shaft with three amber bands, brass collar, finial."""
    z = 2.0
    for b0, b1 in ((38.0, 60.0), (92.0, 114.0), (146.0, 168.0)):
        f.cyl("pole_shaft", "stone_white", px, py, z, b0, 9.0)
        f.cyl("pole_band", "bulb_amber", px, py, b0, b1, 9.3)
        z = b1
    f.cyl("pole_shaft", "stone_white", px, py, z, 218.0, 9.0)
    f.cyl("pole_collar", "brass", px, py, 218.0, 226.0, 10.5)
    f.ell("pole_finial", "gold", px, py, 234.0, 10.0, 10.0, 10.0)
    bump("mooring_poles")


def build_dock(f, s, clear, lx, bank, idx):
    """A granite pontoon on the water at one bank, with bollards, a moored gondola, striped poles,
    mooring ropes and a warm light. Checked and claimed on its own box."""
    y0, y1 = sorted((-bank * 90.0, bank * 280.0))
    x0, x1 = lx - 445.0, lx + 445.0
    if not clear.is_clear(x0, x1, y0, y1, s["base"] - 5.0, s["base"] + 260.0, margin=15.0,
                          what=f"gondola dock {idx}"):
        return False
    f.box("dock_deck", "granite", lx, bank * 150.0, 34.0, 44.0, 560.0, 170.0)
    for ey in (bank * 62.0, bank * 238.0):
        f.box("dock_edge", "black", lx, ey, 30.0, 46.0, 570.0, 6.0)
    for sx in (-250.0, 250.0):
        for ey in (bank * 95.0, bank * 205.0):
            f.cyl("dock_float", "dark_metal", lx + sx, ey, 16.0, 34.0, 18.0)
            f.cyl("dock_post", "steel", lx + sx, ey, 44.0, 96.0, 4.0)
            f.ell("dock_post_cap", "brass", lx + sx, ey, 99.0, 6.0, 6.0, 4.0)
    for sx in (-190.0, 190.0):
        f.cyl("dock_bollard", "brass", lx + sx, bank * 80.0, 44.0, 70.0, 6.0)
        f.ell("dock_bollard_cap", "gold", lx + sx, bank * 80.0, 74.0, 8.0, 8.0, 5.0)
    build_gondola(f, lx, -bank * 20.0, 0.0 if bank > 0 else 180.0, idx)
    for sx in (-190.0, 190.0):
        f.seg("dock_rope", "wire", (lx + sx, bank * 80.0, 68.0),
              (lx + sx * 1.4, -bank * 20.0, 50.0), 1.2)
    for px in (-310.0, 310.0):
        build_pole(f, lx + px, bank * 200.0)
    f.light("dock_light", lx, bank * 150.0, 220.0, 18.0, 500.0)
    clear.claim(x0, x1, y0, y1, s["base"] - 5.0, s["base"] + 260.0)
    bump("docks")
    return True


# ------------------------------------------------------------------ one reach
def build_reach(clear, cx, cy, yaw, block, idx):
    """Clearance-check, claim and build one canal reach with bridges, strings, cafes and docks."""
    gs = sample_ground(clear, cx, cy, yaw, CANAL_L / 2.0 + 40.0, HALF_CHECK + 20.0)
    if gs is None:
        log(f"skip canal {idx} on {block} yaw {yaw:.0f}: no level ground traced under the reach")
        return False
    mn, mx = gs
    base = mx + 20.0
    s = {"mn": mn, "mx": mx, "base": base}
    x0, x1, y0, y1 = rect_of(cx, cy, yaw, CANAL_L / 2.0 + 40.0, HALF_CHECK + 40.0)
    if not clear.is_clear(x0, x1, y0, y1, mn - 100.0, base + 470.0, margin=30.0,
                          what=f"canal {idx} on {block}"):
        return False
    f = Frame(B, cx, cy, base, yaw=yaw)
    if edge_samples(clear, f, 1.0) is None or edge_samples(clear, f, -1.0) is None:
        log(f"skip canal {idx} on {block}: no ground traced along a towpath kerb line")
        return False
    rng = random.Random(1030 + idx)
    build_channel(f, s, clear, rng)
    for k, blx in enumerate((-BRIDGE_LX, BRIDGE_LX)):
        build_bridge(f, s, clear, blx, 2 * idx + k)
    build_strings(f, s, clear)
    ci = 0
    for blx in (-CAFE_LX, CAFE_LX):
        for bank in (-1.0, 1.0):
            build_cafe(f, s, clear, blx, bank, 4 * idx + ci)
            ci += 1
    build_dock(f, s, clear, -DOCK_LX, 1.0, 2 * idx)
    build_dock(f, s, clear, DOCK_LX, -1.0, 2 * idx + 1)
    build_floaters(f, s, rng)
    clear.claim(x0, x1, y0, y1, mn - 100.0, base + 470.0)
    bump("canal_reaches")
    log(f"canal {idx} on {block}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, "
        f"ground {mn:.0f}..{mx:.0f}, base {base:.0f}")
    return True


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    bump("destroyed", n)


def run():
    load_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log)
    built = 0
    for district in ("oldtown", "gardens", "wellness"):
        if built >= MAX_REACHES:
            break
        try:
            blocks = DP.theme_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            continue
        log(f"{district} blocks: {blocks}")
        for block in blocks:
            if built >= MAX_REACHES:
                break
            try:
                x0, x1, y0, y1 = block_rect(block)
            except KeyError:
                log(f"skip block {block}: not in outskirts_plan.ALL_COLS/ALL_ROWS")
                continue
            done = False
            for yaw in (0.0, 90.0):
                for along, cross in ((0.0, 0.0), (1200.0, 0.0), (-1200.0, 0.0),
                                     (0.0, 1200.0), (0.0, -1200.0)):
                    if yaw == 0.0:
                        cx, cy = (x0 + x1) / 2.0 + along, (y0 + y1) / 2.0 + cross
                    else:
                        cx, cy = (x0 + x1) / 2.0 + cross, (y0 + y1) / 2.0 + along
                    if build_reach(clear, cx, cy, yaw, block, built):
                        built += 1
                        done = True
                        break
                if done:
                    break
            if not done:
                log(f"block {block}: no clear reach (both orientations, five shifts each)")
    B.flush()
    log(f"done: {CNT.get('canal_reaches', 0)} canal reaches, {CNT.get('bridges', 0)} bridges, "
        f"{CNT.get('cafes', 0)} cafes, {CNT.get('docks', 0)} gondola docks, "
        f"{CNT.get('gondolas', 0)} gondolas, {CNT.get('string_spans', 0)} lantern strings, "
        f"{CNT.get('floating_lanterns', 0)} floating lanterns, {CNT.get('signs', 0)} signs, "
        f"{CNT.get('lights', 0)} point lights, {CNT.get('instances', 0)} instanced pieces in "
        f"{CNT.get('ism_actors', 0)} actors; clearance skipped {clear.skipped} spot(s)")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        if B.q:
            try:
                B.flush()
            except Exception:  # noqa: BLE001
                log("flush after error failed:\n" + traceback.format_exc())
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w",
                      encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
