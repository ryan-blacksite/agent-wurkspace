"""741. par_lantern_canals (prefix plncx_, folder City/Paradise/LanternCanals).

Job (unreal/Jobs/SWARM.md table row 641, word for word): "Lantern canals through the old town:
narrow stone canals with floating paper lanterns, footbridges, canal-side wine bars | plncx_ |
City/Paradise/LanternCanals | | open".

Governing text read in full: RULES.md (incl. the City build-out rules), the "City build-out" and
"Outside cleanup" sections of SWARM.md (additions only, every spot checked with city_clear.Clearance,
real proportions, whites/greys/glass/dark metal, no browns, invented names, no people) and the Wave 2
intro (additions only, destroy only your own prefix). Rows 739-758 are add-only hangouts (Dec 13):
own prefix and folder, Clearance before every piece, stand on clear.ground(x, y), skip and log
where that finds nothing usable, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces. No final pass.

Where (nothing here invents its own water or its own blocks):
- Old Town ring-2 blocks from district_plan.theme_blocks("oldtown") (A-D x S7-S8), rects from
  outskirts_plan.ALL_COLS / ALL_ROWS. One canal reach per block at most, five canals at most over
  the whole district, each inside its block line (EDGE_KEEP 1500 cm), never on a street, never
  through a building: every box is clearance-checked first and skipped when blocked.
- Each canal is a straight reach, E-W (yaw 0) or N-S (yaw 90) along the block centre, 56 m long:
  twin stone walls with coping, a still water sheet inside, floating paper lanterns, one stepped
  stone footbridge at the middle, festoon posts with strings across the water, stone benches facing
  it, and one canal-side wine bar terrace (kiosk, tables, umbrellas, planters) on the side that is
  clear. The canal is built up from the ground (walls sit in a footing below the lowest ground),
  because only the PC session may cut landscape.

What it builds (every spot checked with city_clear.Clearance(own_prefix="plncx_") first, claimed
after, skipped and logged when blocked; nothing is hidden, moved or edited that is not plncx_*, and
vegetation clearing is never used, so no other job's tree is touched):
- Stone canal channel: walls, coping stones, end walls, still water, towpath paving both sides.
- Floating paper lanterns: small dark base discs with glowing amber/warm globes on the water.
- A stepped stone footbridge over the middle with parapets, cap stones, crown lanterns.
- Festoon posts on both towpaths with sagging wires across the canal hung with paper lanterns.
- Stone benches facing the water.
- A wine bar terrace: stone kiosk with counter, bottles, awning, hanging sign (invented name),
  cafe tables with chairs and cups, umbrellas, planters, one warm point light.

Rules kept: additions only; destroys only plncx_* actors at the start (existing materials are loaded
first, so a missing material stops the run before anything is destroyed); no people, no real brands
(the kiosks take invented names); no browns (stone, white, black, brushed steel, brass collars only,
warm/amber light); point lights cast no shadows (at most 40); repeated parts are instanced, one actor
per part/material/mesh; existing materials and engine shapes only, no new assets.

Run in the live editor (PC session only, after jobs 112-113 are in the level):
    py "Scripts/par_lantern_canals.py"
Log: par_lantern_canals.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Model: Muse Spark 1.3 Contributor.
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

P = "plncx_"
FOLDER = "City/Paradise/LanternCanals"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Existing materials only (RULES.md item 8). Every path was checked under unreal/Content/ on this branch.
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
    "awning": "/Game/City/Storefronts/MI/MI_SF_AwningCream",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "shrub": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a",
}
WATER_FALLBACK = "/Game/Bay/M_Bay_Water"
NO_SHADOW = ("bulb", "glass", "wire", "water", "sign")

# Canal geometry (local frame: lx along the canal, ly across, oz = site base).
CANAL_L = 5600.0        # reach length; fits the 60 m buildable square of a 90 m block inside EDGE_KEEP
HALF_WATER = 210.0      # still water half width (4.2 m of water)
WALL_T = 60.0           # stone wall thickness
WALL_TOP = 70.0         # wall top over the base
WATER_TOP = 30.0        # water surface over the base
WATER_T = 8.0           # water slab thickness
TOW_W = 200.0           # towpath paving width each side
HALF_SITE = HALF_WATER + WALL_T + TOW_W   # 470: half footprint across the canal
POST_LINE = 430.0       # festoon post line on each towpath (40 cm off its outer edge)
MAX_CANALS = 5
MAX_LIGHTS = 40

L = []
CNT = {}
SEQ = {"text": 0, "light": 0}
M = {}

NAMES = ["The Canal Cellar", "Lantern & Vine", "The Stone Barge", "Cuvee du Canal",
         "The Paper Moon", "Vino della Luna"]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run BEFORE anything is destroyed (item 8)."""
    for key, path in MATS.items():
        if key == "water" and not eal.does_asset_exist(path):
            path = WATER_FALLBACK
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"material path missing on main: {path} (key {key})")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material did not load: {path} (key {key})")
        M[key] = mat
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ instancing
def _xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx, sy, sz))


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


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights."""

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
            log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._put(label, CUBE, mk, _xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder by centre height z and length."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            log(f"WARNING: degenerate cylinder {label} at ({x:.0f},{y:.0f},{z:.0f}) len {length:.1f} r {r:.1f}")
            return
        self._put(label, CYL, mk, _xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cylb(self, label, mk, x, y, z0, z1, r, ry=None):
        """A vertical cylinder from height z0 to z1."""
        self.cyl(label, mk, x, y, (z0 + z1) / 2.0, abs(z1 - z0), r, 0.0, 0.0, 0.0, ry)

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            log(f"WARNING: degenerate ellipsoid {label} at ({x:.0f},{y:.0f},{z:.0f})")
            return
        self._put(label, SPHERE, mk, _xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, name, mk, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (wires, rails)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(name, CYL, mk, _xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights queued")
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []
        return n


B = Batch()


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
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

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def seg(self, label, mk, a, b, r, shadow=False):
        """A cylinder between two frame-local points ((lx, ly, z) each, z above the frame)."""
        pa = self.world(a[0], a[1]) + (self.oz + a[2],)
        pb = self.world(b[0], b[1]) + (self.oz + b[2],)
        self.b.seg(label, mk, pa, pb, r, shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_of(cx, cy, yaw, hx, hy):
    """Axis-aligned world box of a hx-by-hy half-size rect at (cx, cy) turned yaw (yaw is 0 or 90 here)."""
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


def sample_ground(clear, cx, cy, yaw, hl, hw, spread=250.0, nx=9, ny=3):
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
    """Ground heights along the outer kerb line (9 points); None when any sample misses."""
    pts = []
    for k in range(9):
        lx = -CANAL_L / 2.0 + CANAL_L * k / 8.0
        x, y = f.world(lx, side * (HALF_SITE - 15.0))
        z = clear.ground(x, y)
        if z is None:
            return None
        pts.append((lx, z))
    return pts


# ------------------------------------------------------------------ canal pieces
def build_channel(f, s, clear, rng):
    """Twin stone walls with coping, end walls, the still water sheet and towpath paving."""
    hl = CANAL_L / 2.0
    inner, outer = HALF_WATER, HALF_WATER + WALL_T
    low = s["mn"] - 100.0 - s["base"]   # footing starts a metre under the lowest ground
    for sgn in (-1.0, 1.0):
        mid = sgn * (inner + outer) / 2.0
        f.box("canal_wall", "stone", 0.0, mid, low, WALL_TOP, CANAL_L, WALL_T)
        # coping centred 10 cm toward the water: a nosing lip over the channel, flush outside
        f.box("canal_coping", "stone_white", 0.0, sgn * 230.0,
              WALL_TOP, WALL_TOP + 12.0, CANAL_L + 20.0, WALL_T + 20.0)
        # towpath paving: field slabs 2 cm proud of the base, a darker border band at the water side
        pmid = sgn * (outer + HALF_SITE) / 2.0
        f.box("canal_towpath", "granite", 0.0, pmid, -2.0, 2.0, CANAL_L, TOW_W)
        f.box("canal_towpath_band", "stone_dark", 0.0, sgn * (outer + 30.0), -2.0, 2.6, CANAL_L, 60.0)
        f.box("canal_kerb", "stone_white", 0.0, sgn * (HALF_SITE - 15.0), -2.0, 10.0, CANAL_L, 30.0)
        # pilaster strips on the water face every 14 m: rhythm on the long wall, feet in the water
        for px in (-2100.0, -700.0, 700.0, 2100.0):
            f.box("canal_pilaster", "stone", px, sgn * (inner - 22.0), low, WALL_TOP,
                  44.0, 44.0)
        # dark waterline band where the water meets the wall: a wet stone edge, no wake line
        f.box("canal_waterline", "stone_dark", 0.0, sgn * 208.5, 24.0, 34.0, CANAL_L - 40.0, 3.0)
        # skirt under the outer kerb, segmented to follow the ground so no towpath edge floats
        edge = edge_samples(clear, f, sgn)
        for (ax, az), (bx, bz) in zip(edge, edge[1:]):
            zmin = min(az, bz) - 30.0 - s["base"]
            f.box("canal_skirt", "stone", (ax + bx) / 2.0, sgn * (HALF_SITE - 15.0), zmin, 9.0,
                  abs(bx - ax) + 10.0, 34.0)
    # end walls close the channel (caps 1 cm proud of the coping so no faces are coplanar)
    for ex in (-hl, hl):
        f.box("canal_end", "stone", ex, 0.0, low, WALL_TOP, 60.0, 2 * outer)
        f.box("canal_end_cap", "stone_white", ex, 0.0, WALL_TOP, WALL_TOP + 13.0, 80.0, 2 * outer + 20.0)
    # still water: top at WATER_TOP, walls rise 40 cm above it so no wake line shows
    f.box("canal_water", "water", 0.0, 0.0, WATER_TOP - WATER_T, WATER_TOP, CANAL_L - 40.0, 2 * HALF_WATER)
    bump("canals")


def build_floaters(f, s, rng):
    """Paper lanterns floating on the water: dark base discs with glowing globes, two staggered rows."""
    n = 8
    for k in range(n):
        lx = -CANAL_L / 2.0 + 500.0 + (CANAL_L - 1000.0) * k / max(1, n - 1) + rng.uniform(-60.0, 60.0)
        ly = (105.0 if k % 2 == 0 else -105.0) + rng.uniform(-25.0, 25.0)
        mk = "bulb_amber" if k % 2 == 0 else "bulb_warm"
        f.cyl("float_base", "dark_metal", lx, ly, WATER_TOP - 3.0, WATER_TOP + 3.0, 15.0)
        f.ell("float_lantern", mk, lx, ly, WATER_TOP + 15.0, 13.0, 13.0, 12.0, yaw=rng.uniform(0.0, 180.0))
        f.cyl("float_cap", "dark_metal", lx, ly, WATER_TOP + 25.0, WATER_TOP + 29.0, 4.5)
    bump("floating_lanterns", n)


def build_bridge(f, s):
    """A stepped stone footbridge over the middle: three 30 cm rises a side, crown, parapets, lanterns."""
    steps = [(300.0, 350.0, 32.0), (350.0, 400.0, 62.0), (400.0, 450.0, 92.0)]
    f.box("bridge_crown", "stone", 0.0, 0.0, 90.0, 122.0, 260.0, 800.0)
    for sgn in (-1.0, 1.0):
        # abutment block under each crown end: the deck lands on the towpath, nothing floats
        f.box("bridge_abut", "stone", 0.0, sgn * 335.0, 2.0, 90.0, 260.0, 130.0)
        for y0, y1, top in steps:
            f.box("bridge_step", "stone", 0.0, sgn * (y0 + y1) / 2.0, top - 31.0, top, 260.0, y1 - y0)
        # parapet walls on both deck edges following the rises, with cap stones
        for ex in (-118.0, 118.0):
            f.box("bridge_parapet", "stone", ex, sgn * 150.0, 62.0, 177.0, 24.0, 300.0)
            f.box("bridge_parapet", "stone", ex, sgn * 375.0, 32.0, 147.0, 24.0, 150.0)
            f.box("bridge_cap", "stone_white", ex, sgn * 150.0, 177.0, 185.0, 34.0, 304.0)
            f.box("bridge_cap", "stone_white", ex, sgn * 375.0, 147.0, 155.0, 34.0, 154.0)
        # crown lanterns: steel posts on the parapet caps with glowing globes
        for ex in (-118.0, 118.0):
            f.cyl("bridge_lamp_post", "steel", ex, sgn * 150.0, 185.0, 285.0, 3.2)
            f.ell("bridge_lamp", "bulb_warm", ex, sgn * 150.0, 299.0, 12.0, 12.0, 14.0)
            f.cyl("bridge_lamp_cap", "dark_metal", ex, sgn * 150.0, 285.0, 291.0, 5.0)
    # dark string course along each parapet outer face: a shadow line over the long stone
    for sgn in (-1.0, 1.0):
        f.box("bridge_band", "stone_dark", sgn * 131.0, 0.0, 100.0, 110.0, 2.0, 800.0)
    # name plates on the parapet outer faces at the crown, text just off each face
    for sgn in (-1.0, 1.0):
        f.box("bridge_plate", "dark_metal", sgn * 134.0, 0.0, 120.0, 148.0, 8.0, 220.0)
        f.text("bridge_sign", "LANTERN BRIDGE", sgn * 140.0, 0.0, 134.0, 20.0, (255, 220, 170),
               yaw=0.0 if sgn > 0 else 180.0)
    f.light("bridge_light", 0.0, 0.0, 250.0, 22.0, 900.0)
    bump("bridges")


def festoon_post(f, lx, ly):
    """One festoon post on a towpath: plinth, shaft, brass collar, finial. Returns the hang point height."""
    f.box("post_base", "dark_metal", lx, ly, -2.0, 4.0, 44.0, 44.0)
    f.cyl("post_plinth", "black", lx, ly, 2.0, 20.0, 14.0)
    f.cyl("post_shaft", "black", lx, ly, 12.0, 392.0, 4.4)
    f.cyl("post_collar", "brass", lx, ly, 340.0, 348.0, 6.0)
    f.cyl("post_finial", "brass", lx, ly, 392.0, 402.0, 4.0)
    bump("festoon_posts")
    return 384.0


def hang_lantern(f, lx, ly, zc, span_yaw, warm):
    """One paper lantern hanging at (lx, ly, zc): drop rod, caps, ribbed globe."""
    mk = "bulb_warm" if warm else "bulb_amber"
    f.cyl("string_drop", "black", lx, ly, zc + 12.0, zc + 44.0, 1.2)
    f.cyl("string_cap", "black", lx, ly, zc + 8.0, zc + 12.0, 5.0)
    f.ell("string_lantern", mk, lx, ly, zc, 13.0, 13.0, 12.0, yaw=span_yaw)
    for dz in (-5.0, 1.0, 7.0):
        rr = 13.0 * math.sqrt(max(0.05, 1.0 - (dz / 12.0) ** 2)) + 0.4
        f.cyl("string_rib", "wire", lx, ly, zc + dz - 0.7, zc + dz + 0.7, rr)


def build_strings(f, s, clear, rng):
    """Wires across the canal between post pairs, each hung with three paper lanterns."""
    hxs = [-2200.0, -1100.0, 1100.0, 2200.0]
    n = 0
    for i, lx in enumerate(hxs):
        ax, ay = f.world(lx, POST_LINE)
        bx, by = f.world(lx, -POST_LINE)
        x0, x1 = min(ax, bx) - 40.0, max(ax, bx) + 40.0
        y0, y1 = min(ay, by) - 40.0, max(ay, by) + 40.0
        if not clear.is_clear(x0, x1, y0, y1, s["base"] + 300.0, s["base"] + 445.0, margin=10.0,
                              what=f"canal string x {lx:.0f}"):
            continue
        for sgn in (-1.0, 1.0):
            festoon_post(f, lx, sgn * POST_LINE)
        pa = (ax, ay, s["base"] + 384.0)
        pb = (bx, by, s["base"] + 384.0)
        dist = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        sag = min(70.0, dist * 0.07)
        nseg = 6
        pts = [(pa[0] + (pb[0] - pa[0]) * k / nseg, pa[1] + (pb[1] - pa[1]) * k / nseg,
                pa[2] + (pb[2] - pa[2]) * k / nseg - sag * 4.0 * (k / nseg) * (1.0 - k / nseg))
               for k in range(nseg + 1)]
        for a, b in zip(pts, pts[1:]):
            B.seg("string_wire", "wire", a, b, 1.2)
        span_yaw = math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))
        for k, t in enumerate((0.25, 0.5, 0.75)):
            pz = pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t)
            # hang point in local coords: lx stays, ly interpolates across the canal
            hang_lantern(f, lx, POST_LINE * (1.0 - 2.0 * t), pz - s["base"] - 44.0, span_yaw, warm=(i + k) % 2 == 0)
        clear.claim(x0, x1, y0, y1, s["base"] + 300.0, s["base"] + 445.0)
        n += 1
        if n == 3:
            mx, my = f.world(lx, 0.0)
            B.light("string_light", mx, my, s["base"] + 300.0, 16.0, 1000.0)
    bump("string_spans", n)


def build_bench(f, lx, ly, facing_yaw):
    """A stone bench facing the water: blade legs, seat slab, steel back slats, armrests."""
    bf = f.sub(lx, ly, facing_yaw)
    for sgn in (-1.0, 1.0):
        bf.box("bench_leg", "dark_metal", 0.0, sgn * 78.0, 2.0, 46.0, 44.0, 6.0)
        bf.box("bench_upright", "black", -25.0, sgn * 85.0, 42.0, 100.0, 6.0, 6.0)
        bf.box("bench_arm", "steel", -2.0, sgn * 88.0, 66.0, 70.0, 58.0, 6.0)
    bf.box("bench_seat", "stone", 0.0, 0.0, 42.0, 49.0, 58.0, 190.0)
    bf.box("bench_trim", "steel", 30.5, 0.0, 44.0, 49.0, 3.0, 190.0)
    for zc in (63.0, 79.0, 95.0):
        bf.boxc("bench_back", "steel", -30.0, 0.0, zc, 4.0, 182.0, 10.0)
    bump("benches")


# ------------------------------------------------------------------ wine bar terrace
def build_kiosk(f, kx, ky, yaw, name, rng):
    """A canal-side wine kiosk: plinth, counter with stone top, back shelf with bottles, awning,
    hanging sign with the invented name, lanterns under the sign board."""
    kf = f.sub(kx, ky, yaw)
    kf.box("kiosk_plinth", "granite", 0.0, 0.0, -60.0, 8.0, 620.0, 470.0)
    kf.box("kiosk_floor", "stone", 0.0, 0.0, 8.0, 14.0, 630.0, 480.0)
    fl = 14.0
    for sx in (-270.0, 270.0):
        for sy in (-190.0, 190.0):
            kf.box("kiosk_post", "black", sx, sy, fl - 2.0, 270.0, 9.0, 9.0)
    kf.box("kiosk_beam", "black", 0.0, 190.0, 258.0, 270.0, 560.0, 9.0)
    kf.box("kiosk_beam", "black", 0.0, -190.0, 258.0, 270.0, 560.0, 9.0)
    # counter on the water side, stone top, steel slat front; back shelf with bottles
    kf.box("kiosk_counter", "dark_metal", 0.0, 150.0, fl, 100.0, 540.0, 60.0)
    kf.box("kiosk_counter_top", "stone_white", 0.0, 152.0, 100.0, 107.0, 560.0, 76.0)
    for k in range(11):
        kf.box("kiosk_slat", "steel", -250.0 + k * 50.0, 181.0, 30.0, 96.0, 5.0, 3.0)
    kf.box("kiosk_back", "stone_white", 0.0, -186.0, fl, 120.0, 550.0, 8.0)
    kf.box("kiosk_back_glass", "glass", 0.0, -186.0, 120.0, 236.0, 550.0, 4.0)
    kf.box("kiosk_shelf", "steel", 0.0, -158.0, 128.0, 132.0, 500.0, 28.0)
    for lx in (-210.0, 0.0, 210.0):       # shelf brackets: back into the wall face, forward under the shelf
        kf.box("kiosk_bracket", "dark_metal", lx, -150.0, 108.0, 128.0, 6.0, 60.0)
    for k in range(7):
        bx = -210.0 + k * 70.0
        kf.cyl("kiosk_bottle", "glass", bx, -158.0, 132.0, 168.0, 7.0)
        kf.cyl("kiosk_bottle_cap", "brass", bx, -158.0, 168.0, 173.0, 3.0)
    # sloped awning over the front: panel falls from the back beam to two front posts
    kf.boxc("kiosk_awning", "awning", 0.0, 250.0, 243.0, 600.0, 190.0, 3.0, roll=-17.8)
    for sx in (-260.0, 260.0):
        kf.cyl("kiosk_awning_post", "black", sx, 330.0, 3.0, 216.0, 4.0)
        kf.seg("kiosk_arm", "steel", (sx, 165.0, 270.0), (sx, 335.0, 216.0), 3.0)
    # hanging sign under the front beam with the invented name, lit; menu board on the counter front
    kf.box("kiosk_sign", "black", 0.0, 196.0, 224.0, 258.0, 420.0, 8.0)
    kf.text("kiosk_sign", name, 0.0, 202.0, 240.0, 26.0, (255, 220, 170), yaw=90.0)
    kf.box("kiosk_menu", "black", -150.0, 182.0, 34.0, 90.0, 150.0, 4.0)
    kf.text("kiosk_menu", "WINE - POUR - TASTE", -150.0, 186.0, 62.0, 12.0, (255, 220, 170), yaw=90.0)
    for lx in (-170.0, 0.0, 170.0):
        kf.cyl("kiosk_drop", "black", lx, 196.0, 216.0, 224.0, 1.2)
        kf.ell("kiosk_lantern", "bulb_warm", lx, 196.0, 204.0, 12.0, 12.0, 11.0)
    kf.light("kiosk_light", 0.0, 0.0, 220.0, 26.0, 800.0)
    bump("wine_kiosks")


def build_table(f, lx, ly, rng):
    """A round cafe table with two chairs facing it, cups on top."""
    f.cyl("table_top", "tabletop", lx, ly, 86.0, 90.0, 42.0)
    f.cyl("table_stem", "steel", lx, ly, 2.0, 86.0, 4.0)
    f.cyl("table_foot", "dark_metal", lx, ly, -1.0, 4.0, 26.0)
    for sgn in (-1.0, 1.0):
        f.cyl("table_cup", "stone_white", lx + 14.0, ly + sgn * 14.0, 90.0, 98.0, 4.2)
    for sgn in (-1.0, 1.0):
        cf = f.sub(lx, ly + sgn * 78.0, yaw=(-90.0 if sgn > 0 else 90.0) + rng.uniform(-8.0, 8.0))
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 3.0, 44.0, 2.5, 2.5)
    bump("cafe_tables")


def build_planter(f, lx, ly, rng):
    """A stone planter with soil and three clipped shrubs."""
    f.box("ter_planter", "planter", lx, ly, 2.0, 46.0, 150.0, 54.0)
    f.box("ter_soil", "soil", lx, ly, 42.0, 46.0, 138.0, 44.0)
    for dx, s in ((-45.0, 30.0), (0.0, 38.0), (45.0, 28.0)):
        f.ell("ter_shrub", "shrub", lx + dx, ly, 46.0 + s * 0.7, s, s * 0.8, s * 0.75)
    bump("planters")


def terrace_ground(clear, f, side, base):
    """Ground heights over the terrace rect (centre + corners); None when a sample misses, the
    spread tops 120 cm, or the ground leaves the plinth's reach (below base-60 or above base+6)."""
    tcy = side * (HALF_SITE + 50.0 + 325.0)
    pts = [(0.0, tcy), (-740.0, tcy - 295.0), (740.0, tcy - 295.0),
           (-740.0, tcy + 295.0), (740.0, tcy + 295.0)]
    zs = []
    for lx, ly in pts:
        z = clear.ground(*f.world(lx, ly))
        if z is None:
            return None
        zs.append(z)
    if max(zs) - min(zs) > 120.0 or min(zs) < base - 60.0 or max(zs) > base + 6.0:
        return None
    return min(zs), max(zs)


def try_terrace(clear, f, s, name, rng):
    """A wine bar terrace on the canal side that is clear: slab, kiosk, tables, umbrella, planters.

    Tries +ly first, then -ly. Returns True when built."""
    for side in (1.0, -1.0):
        gs = terrace_ground(clear, f, side, s["base"])
        if gs is None:
            log(f"  wine terrace '{name}': skipped on {'+ly' if side > 0 else '-ly'} side, "
                f"terrace ground missing, steep or off the plinth")
            continue
        tcy = side * (HALF_SITE + 50.0 + 325.0)
        x0, x1, y0, y1 = rect_of(*f.world(0.0, tcy), f.yaw, 810.0, 365.0)
        if not clear.is_clear(x0, x1, y0, y1, s["base"] - 95.0, s["base"] + 340.0, margin=10.0,
                              what=f"wine terrace {name} side {'+ly' if side > 0 else '-ly'}"):
            continue
        tf = f.sub(0.0, tcy)
        # slab reaches 10 cm onto the towpath so no dirt gap shows; skirt closes the outer faces
        tf.box("ter_slab", "stone", 0.0, -side * 30.0, 0.0, 3.0, 1600.0, 710.0)
        zmin = gs[0] - 30.0 - s["base"]
        tf.box("ter_skirt", "stone", 0.0, side * 335.0, zmin, 2.0, 1660.0, 30.0)
        for ex in (-800.0, 800.0):
            tf.box("ter_skirt", "stone", ex, -side * 30.0, zmin, 2.0, 30.0, 700.0)
        # kiosk at the west end, facing the canal (front = -ly toward the water when side is +1)
        kyaw = 180.0 if side > 0 else 0.0
        build_kiosk(tf, -450.0, 0.0, kyaw, name, rng)
        build_table(tf, 250.0, -80.0, rng)
        build_table(tf, 250.0, 160.0, rng)
        # market umbrella over the first table
        tf.cyl("ter_umb_pole", "steel", 250.0, -80.0, 3.0, 235.0, 2.4)
        for k in range(4):
            a = f.yaw + kyaw + k * 90.0
            cx, cy = rel(*tf.world(250.0, -80.0), a, 75.0, 0.0)
            B.box("ter_umb_panel", "umbrella", cx, cy, tf.oz + 241.0, 155.0, 215.0, 2.0, yaw=a, pitch=-14.0)
        tf.cyl("ter_umb_finial", "steel", 250.0, -80.0, 231.0, 247.0, 4.0)
        build_planter(tf, 650.0, -220.0, rng)
        build_planter(tf, 650.0, 220.0, rng)
        clear.claim(x0, x1, y0, y1, s["base"] - 35.0, s["base"] + 340.0)
        bump("wine_terraces")
        log(f"  wine terrace '{name}': built on {'+ly' if side > 0 else '-ly'} side")
        return True
    log(f"  wine terrace '{name}': skipped, both sides blocked")
    return False


# ------------------------------------------------------------------ one canal
def build_canal(clear, cx, cy, yaw, block, idx, rng):
    """Clearance-check, claim and build one canal reach with bridge, strings, benches and terrace."""
    name = NAMES[idx % len(NAMES)]
    gs = sample_ground(clear, cx, cy, yaw, CANAL_L / 2.0 + 40.0, HALF_SITE + 10.0)
    if gs is None:
        log(f"skip canal {idx} on {block}: no level ground traced under the reach")
        return False
    mn, mx = gs
    base = mx + 20.0
    s = {"mn": mn, "mx": mx, "base": base}
    x0, x1, y0, y1 = rect_of(cx, cy, yaw, CANAL_L / 2.0 + 40.0, HALF_SITE + 40.0)
    if not clear.is_clear(x0, x1, y0, y1, mn - 100.0, base + 470.0, margin=30.0,
                          what=f"canal {idx} on {block}"):
        return False
    f = Frame(B, cx, cy, base, yaw=yaw)
    if edge_samples(clear, f, 1.0) is None or edge_samples(clear, f, -1.0) is None:
        log(f"skip canal {idx} on {block}: no ground traced along a towpath kerb line")
        return False
    build_channel(f, s, clear, rng)
    build_floaters(f, s, rng)
    build_bridge(f, s)
    # benches on the +ly towpath facing the water (frame yaw + 270 faces -ly, the water)
    for lx in (-1500.0, 1500.0):
        bx, by = f.world(lx, HALF_WATER + WALL_T + 100.0)
        x0b, x1b, y0b, y1b = rect_of(bx, by, yaw, 40.0, 100.0)
        if clear.is_clear(x0b, x1b, y0b, y1b, base - 5.0, base + 105.0, margin=15.0,
                          what=f"canal {idx} bench"):
            build_bench(f, lx, HALF_WATER + WALL_T + 100.0, 270.0)
            clear.claim(x0b, x1b, y0b, y1b, base - 5.0, base + 105.0)
    build_strings(f, s, clear, rng)
    try_terrace(clear, f, s, name, rng)
    x0, x1, y0, y1 = rect_of(cx, cy, yaw, CANAL_L / 2.0 + 40.0, HALF_SITE + 40.0)
    clear.claim(x0, x1, y0, y1, mn - 100.0, base + 470.0)
    bump("canal_reaches")
    log(f"canal {idx} on {block}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}, base {base:.0f}")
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
    blocks = DP.theme_blocks("oldtown")
    log(f"old town blocks: {blocks}")
    built = 0
    for idx, block in enumerate(blocks):
        if built >= MAX_CANALS:
            break
        try:
            x0, x1, y0, y1 = block_rect(block)
        except KeyError:
            log(f"skip block {block}: not in outskirts_plan.ALL_COLS/ALL_ROWS")
            continue
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        rng = random.Random(7100 + idx)
        # E-W reach first, then N-S; at most one reach per block
        if build_canal(clear, cx, cy, 0.0, block, built, rng):
            built += 1
        elif build_canal(clear, cx, cy, 90.0, block, built, rng):
            built += 1
        else:
            log(f"block {block}: no clear reach (E-W and N-S both blocked or unlevel)")
    B.flush()
    log(f"done: {CNT.get('canal_reaches', 0)} canal reaches, {CNT.get('bridges', 0)} footbridges, "
        f"{CNT.get('floating_lanterns', 0)} floating lanterns, {CNT.get('string_spans', 0)} lantern strings, "
        f"{CNT.get('benches', 0)} benches, {CNT.get('wine_terraces', 0)} wine terraces "
        f"({CNT.get('wine_kiosks', 0)} kiosks, {CNT.get('cafe_tables', 0)} tables), "
        f"{CNT.get('signs', 0)} signs, {CNT.get('lights', 0)} point lights, "
        f"{CNT.get('instances', 0)} instanced pieces in {CNT.get('ism_actors', 0)} actors; "
        f"clearance skipped {clear.skipped} spot(s)")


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
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
