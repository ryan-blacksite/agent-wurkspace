"""fix_rw_lounge_interiors (SWARM row 1145): fit out six River Walk outer-bank units as real lounges.

SWARM.md row 1145, word for word:
"River Walk (medium). Where: the outer-bank buildings of the River Walk, starting with the unit round
(15000, -18000). Wrong: inside, the units are empty shells with a blurred glowing picture for windows, so a
visitor who walks in finds nothing. Do: fit out six units as real lounges under your prefix: bar counter, back
bar, sofas and low tables, pendant lights, rugs and plants, all inside the shell and clear of the doors. Done:
from inside the unit at (15000, -18000, -3300) a furnished lounge is visible, and six units are logged.
Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check
each spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (prefix frlix_, folder City/Fix/RiverWalk/Interiors, new materials only in
/Game/City/Fix/RiverWalk/Interiors):
- The outer-bank units are job 56's (rw_lounges.py, prefix rwl_): 18 units planned on district_plan's
  OUTER_PLOTS, each a lounge, pub, coffee shop or shop. This script recomputes that same unit plan (the way
  rw_streets.py does) and fits out the six lounge-kind units in ring order starting at the lounge unit nearest
  (15000, -18000). Their river-level shells already stand in the level; this job only adds furniture inside
  them. It destroys only its own frlix_ actors on a re-run and touches nothing else.
- Each fitted unit gets, inside its shell and clear of the entrance bays: a bar counter with fluted front,
  stone top, foot rail and stools; a back bar against the side wall with three lit shelves and bottles;
  pendant lights over the bar; two or three separate seating groups (sofa, armchairs, low table, rug, side
  table, floor lamp); a fireplace with a fireside group on the back wall; a banquette with tables along the
  other side wall where the room is wide enough; a host stand and potted plants; warm low point lights.
- Every group footprint is checked with city_clear.Clearance (allow_water=True, as rw_lounges does: the
  River Walk sits inside city_clear's coarse bay-water box, and an in-site guard keeps pieces south of the
  bay shore) before anything is queued for it, and claimed afterwards so this run's own pieces never overlap.
  A group whose spot is blocked (existing furniture, a missing shell) is skipped and logged with the blocker.
  Pieces stand on the floor traced by clear.ground() just under the room ceiling (never from the sky); a spot
  whose traced floor is not the room floor (FZ) is skipped and logged.
- Positions in the Fable notes are good to about 20 m (SWARM.md), so the exact units are found from the
  district_plan unit plan and verified against traced ground in the level, as above.

Run in the live editor (PC session only):
    py "Scripts/fix_rw_lounge_interiors.py"
Log: fix_rw_lounge_interiors.txt next to this script.
Worker model: Muse Ember 1.1 (swarm row 1145).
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "frlix_"
FOLDER = "City/Fix/RiverWalk/Interiors"
ASSETS = "/Game/City/Fix/RiverWalk/Interiors"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LEAF_A = "/Game/City/StreetLife/SM_Lifex_LeafA"
LEAF_B = "/Game/City/StreetLife/SM_Lifex_LeafB"

# The plan, mirrored from rw_lounges.py plan_units (job 56): same plots, same unit split, same frames.
FRONT = DP.RING["outer_walk"]                # 1500: shopfront line (back edge of the outer walkway)
PLOTS = DP.OUTER_PLOTS
G = DP.G                                     # street level, -3800
WALK_Z = DP.RW_WALK_Z                        # river walkway, -4260
FZ = WALK_Z + 3.0                            # lounge room floor top (walkway + 3 cm threshold)
CEIL = G - 45.0                              # room ceiling underside (4.1 m rooms)
XB = 1480.0                                  # lounge room depth (back lining face, local frame)
UNIT_TARGET = 1750.0
START = (15000.0, -18000.0)                  # the Fable-notes point: start at the lounge unit round it
START_Z = -3300.0                            # the notes' done-check camera height (logged, for reference)

ORDER = ["cocktail", "coffee1", "wine", "shop1", "pub1", "whisky", "rooftop", "coffee2", "piano", "shop2",
         "champagne", "pub2", "jazz", "coffee3", "gin", "shop3", "cocktail2", "pub3"]
NAMES = {
    "cocktail": "The Lapis Room", "wine": "Verdance", "whisky": "Fennick Whisky Room", "rooftop": "Altair",
    "piano": "Nocturne", "champagne": "Halcyra", "jazz": "Blue Lantern", "gin": "Juniper & Slate",
    "cocktail2": "Cascade",
}
LOUNGE_KEYS = set(NAMES)
# cloth, accent, rug, bar top, bar front: a different vibe per unit, stone/grey/black/navy/green only.
PALETTES = {
    "cocktail": ("cnavy", "linen", "charcoal", "blackstone", "stone_lt"),
    "wine": ("cgreen", "linen", "charcoal", "stone_lt", "stone_lt"),
    "whisky": ("charcoal", "cgreen", "cnavy", "blackstone", "blackstone"),
    "rooftop": ("linen", "cnavy", "charcoal", "blackstone", "stone_lt"),
    "piano": ("charcoal", "cnavy", "cnavy", "blackstone", "blackstone"),
    "champagne": ("linen", "cgreen", "charcoal", "stone_lt", "stone_lt"),
    "jazz": ("cnavy", "charcoal", "charcoal", "blackstone", "blackstone"),
    "gin": ("cgreen", "linen", "charcoal", "blackstone", "stone_lt"),
    "cocktail2": ("cnavy", "linen", "cnavy", "blackstone", "stone_lt"),
}

L = []
CNT = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (this job's own, in ASSETS)
# key: (material name, rgb, roughness, metallic, emissive). Specs follow rw_lounges' palette.
MAT_SPEC = {
    "stone_lt": ("M_FRLIX_StoneLight", (0.70, 0.69, 0.66), 0.60, 0.0, 0.0),
    "stone_mid": ("M_FRLIX_StoneMid", (0.52, 0.52, 0.50), 0.65, 0.0, 0.0),
    "blackstone": ("M_FRLIX_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "bmetal": ("M_FRLIX_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "steel": ("M_FRLIX_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "black": ("M_FRLIX_Black", (0.012, 0.012, 0.013), 0.35, 0.0, 0.0),
    "glass": ("M_FRLIX_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "glass_up": ("M_FRLIX_GlassUpper", (0.02, 0.04, 0.07), 0.04, 0.4, 0.0),
    "strip": ("M_FRLIX_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "disc": ("M_FRLIX_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "bottle": ("M_FRLIX_Bottle", (0.04, 0.12, 0.06), 0.15, 0.0, 0.6),
    "flame": ("M_FRLIX_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 2.5),
    "planter": ("M_FRLIX_Planter", (0.03, 0.03, 0.032), 0.50, 0.0, 0.0),
    "soil": ("M_FRLIX_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "leaf": ("M_FRLIX_Leaf", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "cnavy": ("M_FRLIX_ClothNavy", (0.07, 0.09, 0.15), 0.80, 0.0, 0.0),
    "cgreen": ("M_FRLIX_ClothGreen", (0.10, 0.18, 0.12), 0.80, 0.0, 0.0),
    "charcoal": ("M_FRLIX_Charcoal", (0.05, 0.053, 0.058), 0.92, 0.0, 0.0),
    "linen": ("M_FRLIX_Linen", (0.72, 0.71, 0.68), 0.88, 0.0, 0.0),
}
M = {}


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
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} made in {ASSETS}")


LEAF_OK = [False]


def leaf_meshes_ok():
    LEAF_OK[0] = (unreal.EditorAssetLibrary.does_asset_exist(LEAF_A)
                  and unreal.EditorAssetLibrary.does_asset_exist(LEAF_B))
    if not LEAF_OK[0]:
        log(f"  note: leaf meshes missing ({LEAF_A} / {LEAF_B}): plants use leaf clumps instead")


# ------------------------------------------------------------------ instancing (one ISM actor per part)
_sds = [None]


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def ism_actor(label, sm, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (material, mesh, shadow); each queue becomes one ISM actor. Sizes in cm."""

    def __init__(self):
        self.q = {}

    def add(self, mk, mesh, t, shadow=True):
        self.q.setdefault((mk, mesh, shadow), []).append(t)

    def box(self, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return                                      # never a zero-size piece
        self.add(mk, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mk, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.05:
            return
        self.add(mk, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def sph(self, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add(mk, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def mesh(self, mk, path, x, y, z, yaw=0.0, s=1.0, sz=None, pitch=0.0, roll=0.0, shadow=True):
        self.add(mk, path, tf(x, y, z, yaw, pitch, roll, s, s, s if sz is None else sz), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1]),
                                                                           str(kv[0][2]))):
            short = (mesh.split("/")[-1] if isinstance(mesh, str) else mesh.get_name()).replace("SM_", "")
            head = mk or "own"
            mats = [M[mk]] if mk else []
            label = f"{head}_{short}" + ("" if shadow else "_ns")
            ism_actor(label, mesh, mats, ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        self.q = {}


B = Batch()


# ------------------------------------------------------------------ lights
def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")
    return lamp


# ------------------------------------------------------------------ ring geometry and local frames
def rp(th, o):
    x, y, _n = DP.at(th, o)
    return (x, y)


def nyaw(th):
    return DP.at(th, 0.0)[2]


def in_site(x, y):
    x0, x1, y0, y1 = DP.RW_SITE
    return x0 <= x <= x1 and y0 <= y <= y1 and y < -9000.0


class Fr:
    """A local frame: +x into the building (away from the river), +y to its left, z absolute."""

    def __init__(self, x, y, yaw):
        self.x, self.y, self.yaw = x, y, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return (self.x + self.c * lx - self.s * ly, self.y + self.s * lx + self.c * ly)

    def local(self, wx, wy):
        dx, dy = wx - self.x, wy - self.y
        return (dx * self.c + dy * self.s, -dx * self.s + dy * self.c)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.w(lx, ly)
        return Fr(x, y, self.yaw + yaw)

    def box(self, mk, x0, x1, y0, y1, z0, z1, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        B.box(mk, x, y, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), self.yaw, pitch, roll, shadow)

    def boxc(self, mk, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w(lx, ly)
        B.box(mk, x, y, lz, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, mk, lx, ly, z0, z1, r, shadow=True):
        x, y = self.w(lx, ly)
        B.cyl(mk, x, y, z0, z1, r, shadow)

    def hcyl(self, mk, lx, ly, lz, length, r, along="y", shadow=True):
        """A horizontal cylinder centred at lx, ly, lz, its axis along the frame's y (or x)."""
        x, y = self.w(lx, ly)
        if along == "y":
            B.add(mk, CYL, tf(x, y, lz, self.yaw, 0.0, 90.0, r / 50.0, r / 50.0, length / 100.0), shadow)
        else:
            B.add(mk, CYL, tf(x, y, lz, self.yaw, 90.0, 0.0, r / 50.0, r / 50.0, length / 100.0), shadow)

    def sph(self, mk, lx, ly, lz, rx, ry, rz, shadow=True):
        x, y = self.w(lx, ly)
        B.sph(mk, x, y, lz, rx, ry, rz, self.yaw, shadow)

    def mesh(self, mk, path, lx, ly, lz, yaw=0.0, s=1.0, sz=None, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.w(lx, ly)
        B.mesh(mk, path, x, y, lz, self.yaw + yaw, s, sz, pitch, roll, shadow)

    def light(self, label, lx, ly, z, cd, radius, color=(255, 190, 130)):
        x, y = self.w(lx, ly)
        return point_light(label, x, y, z, cd, radius, color)

    def aabbs(self, x0, x1, y0, y1, z0, z1, step=400.0):
        """Plan-axis-aligned boxes tiling a local rectangle."""
        nx = max(1, int(math.ceil(abs(x1 - x0) / step)))
        ny = max(1, int(math.ceil(abs(y1 - y0) / step)))
        out = []
        for i in range(nx):
            for j in range(ny):
                a0, a1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                b0, b1 = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
                pts = [self.w(a, b) for a in (a0, a1) for b in (b0, b1)]
                out.append((min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts),
                            max(p[1] for p in pts), z0, z1))
        return out


class Unit:
    pass


def plan_units():
    """Job 56's units as rw_lounges.py plans them (plan_units): frame, interior half width, key and name."""
    units = []
    for (a0, a1) in PLOTS:
        pts = [rp(a0 + (a1 - a0) * i / 40.0, FRONT) for i in range(41)]
        arc = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(40))
        n = max(1, int(round(arc / UNIT_TARGET)))
        for k in range(n):
            u = Unit()
            u.th0 = a0 + (a1 - a0) * k / n
            u.th1 = a0 + (a1 - a0) * (k + 1) / n
            u.thm = (u.th0 + u.th1) / 2.0
            p0, p1 = rp(u.th0, FRONT), rp(u.th1, FRONT)
            u.wf = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            ox, oy = rp(u.thm, FRONT)
            u.f = Fr(ox, oy, nyaw(u.thm))
            u.yi = u.wf / 2.0 - 50.0
            units.append(u)
    for i, u in enumerate(units):
        u.key = ORDER[i % len(ORDER)]
        u.kind = "lounge" if u.key in LOUNGE_KEYS else "other"
        u.name = NAMES.get(u.key, u.key)
        u.rng = random.Random(114500 + i)
        u.idx = i
    return units


def six_lounges(units):
    """The six lounge-kind units in ring order, starting at the one nearest the notes point (15000, -18000)
    (room centre = 740 cm behind the shopfront line, the middle of the 14.8 m lounge rooms)."""
    lounges = [u for u in units if u.kind == "lounge"]
    def room_centre(u):
        return u.f.w(740.0, 0.0)
    start = min(range(len(lounges)),
                key=lambda j: (room_centre(lounges[j])[0] - START[0]) ** 2
                + (room_centre(lounges[j])[1] - START[1]) ** 2)
    return [lounges[(start + i) % len(lounges)] for i in range(6)]


# ------------------------------------------------------------------ furniture (each faces its frame's +x)
def legs4(f, mk, x0, x1, y0, y1, z0, z1, t=4.0):
    for lx in (x0 + t, x1 - t):
        for ly in (y0 + t, y1 - t):
            f.box(mk, lx - t / 2, lx + t / 2, ly - t / 2, ly + t / 2, z0, z1, shadow=False)


def sofa(f, z, length, cloth, cush=None, depth=92.0, back_h=78.0):
    cush = cush or cloth
    arm = 18.0
    hl = length / 2.0
    hd = depth / 2.0
    legs4(f, "bmetal", -hd + 4, hd - 4, -hl + 4, hl - 4, z, z + 9)
    f.box(cloth, -hd, hd, -hl, hl, z + 9, z + 30)
    n = max(1, int(round((length - 2 * arm) / 80.0)))
    cw = (length - 2 * arm) / n
    for i in range(n):
        y0 = -hl + arm + i * cw + 0.5
        f.box(cush, -hd + 24, hd - 1, y0, y0 + cw - 1.0, z + 30, z + 44)
        f.box(cush, -hd + 9, -hd + 25, y0, y0 + cw - 1.0, z + 44, z + back_h - 4)
    f.box(cloth, -hd, -hd + 10, -hl + arm, hl - arm, z + 30, z + back_h)
    for sgn in (-1.0, 1.0):
        f.box(cloth, -hd, hd, sgn * (hl - arm), sgn * hl, z + 30, z + 62)
    count("seats", n)


def armchair(f, z, cloth, cush=None):
    sofa(f, z, 88.0, cloth, cush, depth=86.0, back_h=80.0)


def low_table(f, z, sx, sy, top="blackstone", base="bmetal", h=40.0, round_=False):
    if round_:
        f.cyl(top, 0.0, 0.0, z + h - 4.0, z + h, sx / 2.0)
        f.cyl(base, 0.0, 0.0, z, z + h - 4.0, sx * 0.18, shadow=False)
        f.cyl(base, 0.0, 0.0, z, z + 2.0, sx * 0.30, shadow=False)
    else:
        f.box(top, -sx / 2, sx / 2, -sy / 2, sy / 2, z + h - 4.0, z + h)
        f.box(base, -sx / 2 + 12, sx / 2 - 12, -sy / 2 + 12, sy / 2 - 12, z, z + h - 4.0, shadow=False)


def chair(f, z, seat="charcoal", frame="bmetal"):
    """Dining or cafe chair facing +x."""
    legs4(f, frame, -22, 22, -22, 22, z, z + 43, t=3.0)
    f.box(seat, -22, 22, -22, 22, z + 43, z + 49)
    f.box(seat, -24, -19, -21, 21, z + 49, z + 88)


def stool(f, z, seat="charcoal", h=76.0):
    """Backed bar stool facing +x (back on the -x side)."""
    f.cyl("bmetal", 0.0, 0.0, z, z + 1.5, 21.0, shadow=False)
    f.cyl("steel", 0.0, 0.0, z + 1.5, z + h - 6.0, 2.5, shadow=False)
    f.cyl("steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0, shadow=False)
    f.cyl(seat, 0.0, 0.0, z + h - 6.0, z + h, 19.0)
    f.box(seat, -20, -16, -14, 14, z + h, z + h + 24.0)


def rug(f, x0, x1, y0, y1, z, mk):
    f.box(mk, x0, x1, y0, y1, z + 0.3, z + 1.3, shadow=False)


def pendant(f, lx, ly, ceil_z, drop=95.0, r=16.0, shade="bmetal"):
    f.cyl("bmetal", lx, ly, ceil_z - drop + 22.0, ceil_z, 0.6, shadow=False)
    f.cyl(shade, lx, ly, ceil_z - drop, ceil_z - drop + 22.0, r, shadow=False)
    f.cyl("disc", lx, ly, ceil_z - drop - 0.6, ceil_z - drop, r - 2.0, shadow=False)


def floor_lamp(f, lx, ly, z, h=165.0):
    f.cyl("bmetal", lx, ly, z, z + 2.0, 16.0, shadow=False)
    f.cyl("bmetal", lx, ly, z + 2.0, z + h - 30.0, 1.4, shadow=False)
    f.cyl("linen", lx, ly, z + h - 34.0, z + h, 22.0, shadow=False)
    f.cyl("disc", lx, ly, z + h - 35.0, z + h - 34.0, 20.0, shadow=False)


def plant(f, lx, ly, z, rng, h=170.0, r=28.0):
    f.cyl("planter", lx, ly, z, z + 62.0, r)
    f.cyl("soil", lx, ly, z + 62.0, z + 63.0, r - 3.0, shadow=False)
    f.cyl("black", lx, ly, z + 63.0, z + h * 0.55, 2.2, shadow=False)
    if LEAF_OK[0]:
        for i in range(4):
            s = rng.uniform(0.55, 0.85)
            f.mesh("leaf", LEAF_A if i % 2 else LEAF_B, lx + rng.uniform(-12, 12), ly + rng.uniform(-12, 12),
                   z + h * (0.55 + 0.13 * i), yaw=rng.uniform(0, 360), s=s, sz=s * 0.9, shadow=False)
    else:
        for i in range(3):
            f.sph("leaf", lx + rng.uniform(-14, 14), ly + rng.uniform(-14, 14),
                  z + h * (0.6 + 0.12 * i), r * 0.95, r * 0.95, r * 0.8, shadow=False)
    count("plants")


def bar(f, z, length, top, front, ceil_z, rng):
    """Bar counter along the frame's y, customers on +x. Back bar 185 cm behind (frame x -185 is the wall)."""
    hl = length / 2.0
    f.box("black", -32, 26, -hl, hl, z, z + 8)                               # recessed black plinth
    f.box(front, -35, 28, -hl, hl, z + 8, z + 101)                          # counter body
    n = int(length / 13.0)
    for i in range(n):                                                      # fluted front
        y = -hl + (i + 0.5) * length / n
        f.box(front, 28, 31, y - 4.0, y + 4.0, z + 12, z + 98, shadow=False)
    f.box(top, -40, 36, -hl - 3, hl + 3, z + 101, z + 106)                   # stone top, overhang
    f.box("strip", 31.5, 32.5, -hl + 10, hl - 10, z + 99, z + 100.5, shadow=False)   # glow under the overhang
    for y in (-hl + 20, 0.0, hl - 20):                                        # foot-rail brackets
        f.box("steel", 30, 44, y - 1.5, y + 1.5, z + 20.5, z + 23.5, shadow=False)
    f.hcyl("steel", 44, 0.0, z + 22.0, length - 30.0, 2.5)                   # foot rail along the counter
    # back bar against the wall: cabinet, three lit shelves, a smoked mirror, bottles
    f.box("black", -185, -130, -hl, hl, z, z + 92)
    f.box(top, -187, -126, -hl - 2, hl + 2, z + 92, z + 96)
    f.box("glass_up", -186, -183, -hl, hl, z + 96, z + 236, shadow=False)
    for k, sz in enumerate((132.0, 172.0, 212.0)):
        f.box("glass", -183, -158, -hl + 10, hl - 10, z + sz, z + sz + 2.0, shadow=False)
        f.box("strip", -183, -181, -hl + 10, hl - 10, z + sz - 1.5, z + sz, shadow=False)
        nb = int((length - 30) / 11.0)
        for i in range(nb):
            if rng.random() < 0.12:
                continue
            y = -hl + 15 + i * 11.0
            hb = rng.uniform(24.0, 31.0)
            dx = rng.uniform(-4, 4)
            f.cyl("bottle", -170 + dx, y, z + sz + 2.0, z + sz + 2.0 + hb, 3.6, shadow=False)
            f.cyl("bottle", -170, y, z + sz + 2.0 + hb, z + sz + 10.0 + hb, 1.3, shadow=False)
            count("bottles")
    f.box("bmetal", -186, -130, -hl - 4, -hl, z, z + 240)
    f.box("bmetal", -186, -130, hl, hl + 4, z, z + 240)
    for gy in (-hl + 55.0, 0.0, hl - 55.0):                                  # a bottle set down on the counter
        f.cyl("bottle", 8.0, gy, z + 106.0, z + 132.0, 3.6, shadow=False)
        f.cyl("bottle", 8.0, gy, z + 132.0, z + 140.0, 1.3, shadow=False)
    for i in range(int(length / 140.0)):
        pendant(f, 0.0, -hl + 70 + i * 140.0, ceil_z, drop=105.0, r=13.0)
    # stools facing the counter
    k = int((length - 40) / 62.0)
    for i in range(k):
        y = -hl + 20 + (i + 0.5) * (length - 40) / k
        stool(f.sub(82, y, 180.0), z)
    count("bar_stools", k)


def fireplace(f, z, ceil_z, stone="stone_lt"):
    """Chimney breast against a wall behind the frame origin (frame x 0 is its face, the room is +x)."""
    f.box(stone, -60, 0, -150, 150, z, ceil_z)
    f.box("black", -1, 1.5, -95, 95, z + 42, z + 112)                        # black glass firebox
    f.box("flame", 1.5, 2.2, -82, 82, z + 50, z + 66, shadow=False)          # flame line
    f.box("strip", 1.5, 2.5, -84, 84, z + 46, z + 49, shadow=False)          # embers
    f.box("blackstone", 0, 50, -170, 170, z, z + 10)                         # hearth
    f.box(stone, 0, 14, -165, 165, z + 140, z + 147)                         # mantel shelf
    for ly in (-120.0, 120.0):
        f.box("bmetal", 3, 6, ly - 10, ly + 10, z + 175, z + 205, shadow=False)   # sconces
        f.box("disc", 6, 6.6, ly - 7, ly + 7, z + 178, z + 202, shadow=False)


def seating_group(f, z, cloth, accent, rugm, facing=-1.0):
    """Sofa, two armchairs, a low table and a rug: the sofa faces the frame's +x * facing."""
    sgn = facing
    rug(f, -170, 170, -150, 150, z, rugm)
    sofa(f.sub(120 * -sgn, 0.0, 0.0 if sgn > 0 else 180.0), z, 220.0, cloth)
    for s2 in (-1.0, 1.0):
        armchair(f.sub(-115 * -sgn, s2 * 60.0, 180.0 if sgn > 0 else 0.0), z, accent)
    low_table(f, z, 120.0, 62.0)
    f.cyl("bottle", 0.0, 16.0, z + 40.0, z + 58.0, 3.2, shadow=False)        # a decanter on the table
    f.cyl("bottle", 0.0, 16.0, z + 58.0, z + 64.0, 1.2, shadow=False)
    f.cyl("blackstone", 120 * -sgn, 140.0, z, z + 50.0, 22.0)               # side table
    floor_lamp(f, 120 * -sgn, -142.0, z)
    count("groups")


def banquette(f, z, length, cloth, ceil_z, table_top="blackstone"):
    """Banquette against a wall behind the frame origin (room on +x): bench, tables, chairs opposite."""
    hl = length / 2.0
    f.box("black", 0, 58, -hl, hl, z, z + 10)
    f.box(cloth, 0, 62, -hl, hl, z + 10, z + 46)
    f.box(cloth, 0, 16, -hl, hl, z + 46, z + 118)
    n = int(length / 55.0)
    for i in range(n):                                                      # tufted back panels
        y0 = -hl + i * length / n + 0.5
        f.box(cloth, 16, 22, y0, y0 + length / n - 1.0, z + 50, z + 114)
    f.box("bmetal", 0, 18, -hl, hl, z + 118, z + 121, shadow=False)
    k = int(length / 165.0)
    for i in range(k):
        y = -hl + (i + 0.5) * length / k
        tf_ = f.sub(108, y)
        tf_.box(table_top, -32, 32, -32, 32, z + 72, z + 76)
        tf_.cyl("bmetal", 0.0, 0.0, z, z + 72, 4.0, shadow=False)
        tf_.box("bmetal", -22, 22, -22, 22, z, z + 2, shadow=False)
        chair(f.sub(178, y, 180.0), z)
        pendant(f, 108, y, ceil_z, drop=120.0, r=11.0, shade="steel")
        count("booth_tables")


# ------------------------------------------------------------------ fit-out
def fit_unit(clear, u):
    """Fit one lounge shell out under frlix_. Returns the number of groups fitted (0 = nothing clear)."""
    f, yi, rng = u.f, u.yi, u.rng
    cloth, accent, rugm, top, front = PALETTES[u.key]
    tag = f"unit {u.idx} {u.name}"

    def floor_at(lx, ly):
        """Floor top traced just under the ceiling at a room point: the room floor (FZ) or None."""
        wx, wy = f.w(lx, ly)
        if not in_site(wx, wy):
            return None
        g = clear.ground(wx, wy, z_top=CEIL - 10.0)
        return g if (g is not None and abs(g - FZ) <= 60.0) else None

    def group_ok(name, x0, x1, y0, y1):
        for t in f.aabbs(x0, x1, y0, y1, FZ + 2.0, CEIL - 12.0):
            if not clear.is_clear(*t, margin=5.0, what=f"{tag}: {name}"):
                return False
        return True

    def claim_group(x0, x1, y0, y1):
        for t in f.aabbs(x0, x1, y0, y1, FZ + 2.0, CEIL - 12.0):
            clear.claim(*t)

    if floor_at(740.0, 0.0) is None:
        log(f"{tag}: no lounge floor traced at the room centre (want about {FZ:.0f}): shell missing or "
            f"not excavated, skipped")
        return 0

    fitted = 0
    has_booths = yi >= 780.0
    ym0 = -yi + 330.0
    ym1 = yi - (235.0 if has_booths else 70.0)
    ym = (ym0 + ym1) / 2.0
    wm = ym1 - ym0

    # --- bar along the -y wall (back bar against the lining, counter and stools toward the room) ---
    blen = min(720.0, XB - 380.0 - 260.0)
    bx0, bx1, by0, by1 = 405.0, 1155.0, -yi + 10.0, -yi + 310.0
    zb = floor_at(780.0, -yi + 197.0)
    if zb is None:
        log(f"{tag}: bar spot has no traced floor, skipped")
    elif group_ok("bar", bx0, bx1, by0, by1):
        bar(f.sub(780.0, -yi + 197.0, 90.0), zb, blen, top, front, CEIL, rng)
        claim_group(bx0, bx1, by0, by1)
        f.light(f"u{u.idx}_bar", 780.0, -yi + 200.0, CEIL - 45.0, 32.0, 620.0)
        fitted += 1
        count("bars")
        plant_z = floor_at(390.0 + blen + 90.0, -yi + 60.0)
        if plant_z is not None and group_ok("bar-end plant", 1155.0, 1245.0, -yi + 15.0, -yi + 105.0):
            plant(f, 390.0 + blen + 90.0, -yi + 60.0, plant_z, rng, h=180.0)
            claim_group(1155.0, 1245.0, -yi + 15.0, -yi + 105.0)

    # --- fireplace on the back wall + fireside group facing it ---
    fx0, fx1, fy0, fy1 = XB - 125.0, XB - 12.0, ym - 175.0, ym + 175.0
    zf = floor_at(XB - 300.0, ym)
    if zf is None:
        log(f"{tag}: fireplace spot has no traced floor, skipped")
    elif group_ok("fireplace", fx0, fx1, fy0, fy1):
        fireplace(f.sub(XB - 60.0, ym, 180.0), zf, CEIL, "stone_lt")
        claim_group(fx0, fx1, fy0, fy1)
        f.light(f"u{u.idx}_fire", XB - 170.0, ym, zf + 60.0, 18.0, 380.0, (255, 140, 70))
        fitted += 1
        count("fireplaces")
    gx0, gx1, gy0, gy1 = XB - 575.0, XB - 215.0, ym - 245.0, ym + 245.0
    zg = floor_at(XB - 395.0, ym)
    if zg is None:
        log(f"{tag}: fireside spot has no traced floor, skipped")
    elif group_ok("fireside group", gx0, gx1, gy0, gy1):
        rug(f, XB - 560.0, XB - 230.0, ym - 230.0, ym + 230.0, zg, rugm)
        sofa(f.sub(XB - 500.0, ym, 0.0), zg, 220.0, cloth)
        for sgn in (-1.0, 1.0):
            armchair(f.sub(XB - 330.0, ym + sgn * 150.0, -sgn * 90.0), zg, accent)
        low_table(f.sub(XB - 330.0, ym), zg, 110.0, 64.0, round_=True)
        claim_group(gx0, gx1, gy0, gy1)
        fitted += 1
        count("groups")

    # --- front-of-room seating groups (the entrance lane at the centre front stays clear) ---
    if wm < 900.0:
        ys = [ym]
    elif wm < 1400.0:
        ys = [ym - wm / 4.0, ym + wm / 4.0]
    else:
        ys = [ym - wm / 3.0, ym, ym + wm / 3.0]
    for gy in ys:
        x0, x1, y0, y1 = 435.0, 805.0, gy - 165.0, gy + 165.0
        gz = floor_at(620.0, gy)
        if gz is None:
            log(f"{tag}: seating spot at y {gy:.0f} has no traced floor, skipped")
            continue
        if group_ok("seating group", x0, x1, y0, y1):
            seating_group(f.sub(620.0, gy), gz, cloth, accent, rugm, facing=-1.0)
            claim_group(x0, x1, y0, y1)
            fitted += 1

    # --- banquette along the +y wall, where the room is wide enough ---
    if has_booths:
        ux0, ux1, uy0, uy1 = 315.0, 1305.0, yi - 240.0, yi - 10.0
        zu = floor_at(810.0, yi - 120.0)
        if zu is None:
            log(f"{tag}: banquette spot has no traced floor, skipped")
        elif group_ok("banquette", ux0, ux1, uy0, uy1):
            banquette(f.sub(810.0, yi - 10.0, -90.0), zu, 960.0, cloth, CEIL)
            claim_group(ux0, ux1, uy0, uy1)
            f.light(f"u{u.idx}_booth", 810.0, yi - 120.0, CEIL - 50.0, 20.0, 560.0)
            fitted += 1
            count("banquettes")

    # --- host stand by the door (side wall, clear of the entrance lane) and corner plants ---
    zh = floor_at(220.0, -yi + 200.0)
    if zh is None:
        log(f"{tag}: host-stand spot has no traced floor, skipped")
    elif group_ok("host stand", 190.0, 250.0, -yi + 155.0, -yi + 245.0):
        hs = f.sub(220.0, -yi + 200.0, 180.0)
        hs.box("black", -22, 22, -35, 35, zh, zh + 112)
        hs.box(top, -25, 25, -38, 38, zh + 112, zh + 116)
        claim_group(190.0, 250.0, -yi + 155.0, -yi + 245.0)
        fitted += 1
        count("host_stands")
    for (lx, ly) in ((XB - 70.0, -yi + 70.0), (XB - 70.0, yi - 70.0),
                     (110.0, -yi + 60.0), (110.0, yi - 60.0)):
        zp = floor_at(lx, ly)
        if zp is None:
            log(f"{tag}: plant spot ({lx:.0f}, {ly:.0f}) has no traced floor, skipped")
            continue
        if group_ok("plant", lx - 45.0, lx + 45.0, ly - 45.0, ly + 45.0):
            plant(f, lx, ly, zp, rng, h=200.0, r=30.0)
            claim_group(lx - 45.0, lx + 45.0, ly - 45.0, ly + 45.0)

    # --- warm room lights over the middle of the room ---
    if fitted:
        f.light(f"u{u.idx}_a", 620.0, ym, CEIL - 45.0, 24.0, 700.0)
        f.light(f"u{u.idx}_b", 1000.0, ym, CEIL - 45.0, 24.0, 700.0)
        pendant(f, 620.0, ym, CEIL, drop=110.0, r=15.0)
        pendant(f, 1000.0, ym, CEIL, drop=110.0, r=15.0)
    return fitted


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    log(f"fix_rw_lounge_interiors (row 1145): fitting out six outer-bank lounge units, starting at the unit "
        f"round ({START[0]:.0f}, {START[1]:.0f}); done-check point ({START[0]:.0f}, {START[1]:.0f}, {START_Z:.0f})")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else is touched)")
    units = plan_units()
    log(f"{len(units)} outer-bank units on {len(PLOTS)} plots")
    targets = six_lounges(units)
    for u in targets:
        cx, cy = u.f.w(740.0, 0.0)
        lx, ly = u.f.local(START[0], START[1])
        log(f"target unit {u.idx} {u.name} ({u.key}, th {u.th0:.1f}..{u.th1:.1f}, front {u.wf / 100.0:.1f} m, "
            f"room centre {cx:.0f},{cy:.0f}, notes point local {lx:.0f},{ly:.0f})")
    # allow_water: the River Walk sits inside city_clear's coarse bay-water box (x > 6500); in_site() keeps
    # every piece inside RW_SITE and south of the real bay shore instead (rw_lounges' guard).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    build_materials()
    leaf_meshes_ok()
    fitted_units = 0
    for u in targets:
        n = 0
        try:
            n = fit_unit(clear, u)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on unit {u.idx} {u.name}: {e}\n{traceback.format_exc()[-1500:]}")
        if n:
            fitted_units += 1
            log(f"unit {u.idx} {u.name}: fitted {n} groups (bar/back bar, seating, pendants, rugs, plants)")
        else:
            log(f"unit {u.idx} {u.name}: nothing fitted (shell missing or every spot blocked; see skips above)")
    B.flush()
    log("counts: " + ", ".join(f"{k} {v}" for k, v in sorted(CNT.items())))
    log(f"fix_rw_lounge_interiors: {fitted_units} of 6 units fitted; {len(targets)} units logged above")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
