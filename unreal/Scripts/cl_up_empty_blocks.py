"""cl_up_empty_blocks: fill the empty block centres on Uptown B-N5 and C-N5 (job 239 of the office swarm).

SWARM.md job table, row 239, word for word:
"Cleanup: Uptown B-N5/C-N5: fill the empty block centres" (prefix cl239x_, folder City/Cleanup/Uptown).

CLEANUP_NOTES.md, "Uptown: Block centres are empty", word for word:
- Where: B-N5 and C-N5. Shot 06_uptown_top.jpg.
- What's wrong: Each block has one building on one side. The rest is bare dirt inside a ring of trees.
- Done looks like: Each block is filled with buildings or a finished park.

Governing rules (SWARM.md "City cleanup (209-262, Dec 13)" plus the City build-out rules at the end of
RULES.md and the Outside cleanup look rules, which the cleanup section inherits):
- Fix it at the source is not possible here (job 35 out_north.py owns the blocks' street walls, and this job
  must not edit another script), so this script builds the missing centres itself with its own prefix.
- Additions only. It destroys only actors whose label starts with cl239x_ and nothing else; it never
  moves, hides, deletes or re-materials another actor, and it hides nothing.
- Every spot is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and
  full height) and claimed after. A spot with no ground, steeper than OP.SLOPE_BUILD or in the way is
  skipped and logged. Everything stands on clear.ground(...), never on a guessed height.
- It stays inside its two blocks (B-N5: x -28330..-19330, C-N5: x -40330..-31330, both y 49500..58500),
  15 m (EDGE_KEEP) inside each block line, so streets, sidewalks and job 34's lamps stay clear.
- Look: the good side (whites, creams, greys, glass, black metal, brass, warm lit interiors). No browns
  on facades, real proportions, invented names only, no real brands, no people.
- Ryan (Dec 13, utopia rule): cleanup jobs that fill empty blocks give a good share of their new lots to
  hangout places. Each court centres on a garden lounge pavilion with cafe seating, so both blocks read
  as places to sit and talk, not just infill.

What it builds (label prefix cl239x_, folder City/Cleanup/Uptown; engine shapes and existing materials
only, no new assets): on each of B-N5 and C-N5, where the centre is clear, one finished garden court on
its own stone terrace: a garden lounge pavilion (white stone piers, tall glass front with a lit room
behind it, cornice, balustraded parapet, lit invented name, terrace canopy with cafe tables), a central
fountain built as a rim ring so the water shows, two lawns with clipped hedge edging, layered leafy
trees (no single balls), topiary in stone planters, benches facing the water, classic lamp posts, bistro
sets with cream umbrellas under a small pergola with lanterns, and three warm point lights (no shadows).
A court whose centre is occupied, steep, or groundless is skipped and logged; the block keeps whatever
job 35 built.

Run in the live editor (PC session only, after jobs 34 out_roads and 35 out_north):
    py "Scripts/cl_up_empty_blocks.py"
Log: cl_up_empty_blocks.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

P = "cl239x_"
FOLDER = "City/Cleanup/Uptown"
BLOCKS = ("B-N5", "C-N5")

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
PARK = "/Game/Bay/ParkDetail/"
SGN = "/Game/City/Signage/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES.md checklist item 8: every path checked under unreal/Content on this branch).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_trim": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "concrete": [PLZ + "M_PLZ_Concrete", RB + "M_RB_Pavers"],
    "glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper", LX + "M_Lifex_BulbWarm"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "soffit_glow": [SGN + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "sign_glow": [SGN + "M_SGN_GlowWhite", LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "lawn": [PARK + "MI_ParkX_Grass"],
    "leaf": [PARK + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PARK + "MI_ParkX_Leaf_lime", PARK + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PARK + "MI_ParkX_Leaf_shrub_a"],
    "bark": [PARK + "MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "flower": [LX + "M_Lifex_FlowerWhite"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet"],
}

# Invented names only (never a real business or brand).
NAMES = ["The Marlowe Garden Room", "Cafe Vellmont Terrace"]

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

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
EDGE_KEEP = 1500.0     # courts stay 15 m inside the block line (streets, sidewalks, lamps stay clear)
COURT_W = 4400.0       # garden court footprint (x)
COURT_D = 3600.0       # garden court footprint (y)
COURT_H = 1400.0       # clearance height checked above the terrace (trees, lamps, pergola)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "lantern")  # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has none."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that
    varies by no more than slope and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h, "yaw": yaw}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("terrace_plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("terrace_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


# ------------------------------------------------------------------ small parts (all in a terrace Frame, z from the floor)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark"):
    """A leafy tree: a tapering trunk, four limbs, and a crown of overlapping leaf masses (never one ball)."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0)
    crown = h * 0.33
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    bump("trees")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a pole, a lantern with warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, chairs=2):
    """A round cafe table with bistro chairs facing it and a square cream market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        wx, wy = rel(lx, ly, a, 62.0, 0.0)
        cf = f.sub(wx, wy, yaw=a + 180.0, z=z0)
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        f.boxc("umb_panel", "umbrella", cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
    f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def lawn_panel(f, lx, ly, z0, length, width):
    """A lawn panel edged with a low stone kerb: kerb walls, soil, and a grass top just under the kerb lip."""
    f.box("lawn_kerb_n", "plinth_cap", lx, ly + width / 2.0 - 8.0, z0 - 2.0, z0 + 16.0, length, 16.0)
    f.box("lawn_kerb_s", "plinth_cap", lx, ly - width / 2.0 + 8.0, z0 - 2.0, z0 + 16.0, length, 16.0)
    f.box("lawn_kerb_e", "plinth_cap", lx + length / 2.0 - 8.0, ly, z0 - 2.0, z0 + 16.0, 16.0, width)
    f.box("lawn_kerb_w", "plinth_cap", lx - length / 2.0 + 8.0, ly, z0 - 2.0, z0 + 16.0, 16.0, width)
    f.box("lawn_soil", "soil", lx, ly, z0 - 2.0, z0 + 9.0, length - 20.0, width - 20.0)
    f.box("lawn_grass", "lawn", lx, ly, z0 + 9.0, z0 + 13.0, length - 20.0, width - 20.0)
    bump("lawns")


def fountain(f, lx, ly, z0, half=350.0):
    """A square fountain built as a rim ring (four side walls) so the water shows: a still basin, a centre
    column with an upper bowl, and a lit jet. Rim top 70 cm, water top 48 cm, never a solid slab over water."""
    for sx, sy, horiz in ((0.0, 1.0, True), (0.0, -1.0, True), (1.0, 0.0, False), (-1.0, 0.0, False)):
        w = half * 2.0 if horiz else 40.0
        d = 40.0 if horiz else half * 2.0
        f.box("fountain_rim", "stone_trim", lx + sx * (half - 20.0), ly + sy * (half - 20.0),
              z0, z0 + 70.0, w, d)
    f.box("fountain_basin", "concrete", lx, ly, z0 - 6.0, z0 + 20.0, half * 2.0 - 60.0, half * 2.0 - 60.0)
    f.box("fountain_water", "water", lx, ly, z0 + 20.0, z0 + 48.0, half * 2.0 - 80.0, half * 2.0 - 80.0)
    f.cyl("fountain_column", "stone_white", lx, ly, z0 + 20.0, z0 + 220.0, 40.0)
    f.cyl("fountain_bowl", "stone_white", lx, ly, z0 + 220.0, z0 + 262.0, 150.0)
    f.box("fountain_bowl_water", "water", lx, ly, z0 + 258.0, z0 + 266.0, 260.0, 260.0)
    f.cyl("fountain_jet", "jet", lx, ly, z0 + 266.0, z0 + 430.0, 6.0)
    f.light("fountain_light", lx, ly, z0 + 320.0, 700.0, 1100.0)
    bump("fountains")


def pergola(f, rng, lx, ly, z0, length=700.0, width=420.0):
    """A small white pergola over the south seating: four posts, side beams, open rafters, hanging lanterns."""
    h = 300.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("perg_post", "stone_white", lx + sx * (length / 2.0 - 20.0), ly + sy * (width / 2.0 - 20.0),
                  z0, z0 + h, 16.0, 16.0)
            f.box("perg_foot", "plinth", lx + sx * (length / 2.0 - 20.0), ly + sy * (width / 2.0 - 20.0),
                  z0 - 2.0, z0 + 20.0, 40.0, 40.0)
    for sy in (-1.0, 1.0):
        f.box("perg_beam", "stone_white", lx, ly + sy * (width / 2.0 - 20.0), z0 + h, z0 + h + 22.0, length, 14.0)
    n = max(3, int(length / 110.0))
    for i in range(n):
        x = lx - length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        f.box("perg_rafter", "stone_white", x, ly, z0 + h + 22.0, z0 + h + 34.0, 10.0, width)
    for i in range(3):
        x = lx - length / 4.0 + i * length / 4.0
        f.cyl("perg_cord", "black", x, ly, z0 + h - 40.0, z0 + h + 22.0, 1.2)
        f.box("perg_lantern", "lantern", x, ly, z0 + h - 78.0, z0 + h - 40.0, 22.0, 22.0)
    bump("pergolas")


def pavilion(t, rng, name, pw=2200.0, pd=1000.0):
    """A garden lounge pavilion at the court's north side (front faces -y): stone piers, a tall glass front
    with a lit room behind it, a stone fascia with the name, a cornice and a balustraded parapet."""
    gh = 480.0
    # side and back walls, corner piers, floor and lit back wall of the room
    t.box("pav_back", "stone_white", 0.0, pd / 2.0 - 15.0, 0.0, gh, pw, 30.0)
    t.box("pav_room", "interior_warm", 0.0, pd / 2.0 - 160.0, 0.0, gh, pw - 60.0, 6.0)
    t.box("pav_floor", "interior_floor", 0.0, 0.0, -2.0, 3.0, pw, pd)
    t.box("pav_ceiling", "soffit_glow", 0.0, 0.0, gh - 2.0, gh + 4.0, pw - 40.0, pd - 40.0)
    for sx in (-1.0, 1.0):
        t.box("pav_side", "stone_white", sx * (pw / 2.0 - 15.0), 0.0, 0.0, gh, 30.0, pd)
    npier = max(3, int(round(pw / 430.0)) + 1)
    for i in range(npier):
        u = -pw / 2.0 + pw * i / (npier - 1)
        t.box("pav_pier", "stone_cream", u, -pd / 2.0 + 20.0, 0.0, gh, 44.0, 60.0)
        t.box("pav_pier", "stone_cream", u, pd / 2.0 - 20.0, 0.0, gh, 44.0, 60.0)
    # glass front between the piers, set 30 cm behind the pier faces, with slim black frames
    for i in range(npier - 1):
        u0 = -pw / 2.0 + pw * i / (npier - 1) + 30.0
        u1 = -pw / 2.0 + pw * (i + 1) / (npier - 1) - 30.0
        t.box("pav_glass", "glass", (u0 + u1) / 2.0, -pd / 2.0 + 28.0, 40.0, gh - 12.0, u1 - u0, 2.0)
        t.box("pav_frame", "mullion", (u0 + u1) / 2.0, -pd / 2.0 + 30.0, gh - 22.0, gh - 8.0, u1 - u0, 8.0)
        t.box("pav_sill", "stone_trim", (u0 + u1) / 2.0, -pd / 2.0 + 24.0, 0.0, 40.0, u1 - u0, 14.0)
        if i == (npier - 1) // 2:
            t.box("pav_handle", "brass", u0 + 60.0, -pd / 2.0 + 34.0, 95.0, 100.0, 40.0, 3.0)
    # side windows (punched, lit or dim) on both flanks
    for sx in (-1.0, 1.0):
        for k in range(3):
            ly = -pd / 4.0 + k * pd / 4.0
            mk = "window_lit" if rng.random() < 0.5 else "glass"
            t.box("pav_sidewin", mk, sx * (pw / 2.0 + 1.0), ly, 120.0, 360.0, 2.0, 130.0)
            t.box("pav_sidesill", "stone_trim", sx * (pw / 2.0 + 6.0), ly, 106.0, 118.0, 12.0, 160.0)
    # fascia with the name, cornice, parapet with balusters, roof slab set below the parapet top
    t.box("pav_fascia", "stone_white", 0.0, -pd / 2.0 + 12.0, gh, gh + 90.0, pw, 16.0)
    t.text("pav_sign", name, 0.0, -pd / 2.0 + 2.0, gh + 45.0, 24.0, (255, 220, 170), yaw=270.0)
    t.box("pav_cornice", "stone_trim", 0.0, 0.0, gh + 90.0, gh + 118.0, pw + 40.0, pd + 40.0)
    for sx, sy, horiz in ((0.0, 1.0, True), (0.0, -1.0, True), (1.0, 0.0, False), (-1.0, 0.0, False)):
        w = pw + 20.0 if horiz else 14.0
        d = 14.0 if horiz else pd + 20.0
        px = sx * (pw / 2.0 + 3.0) if not horiz else 0.0
        py = sy * (pd / 2.0 + 3.0) if horiz else 0.0
        t.box("pav_par_base", "stone_trim", px, py, gh + 118.0, gh + 132.0, w, d)
        t.box("pav_par_cap", "stone_trim", px, py, gh + 196.0, gh + 208.0, w, d)
        n = int((pw if horiz else pd) / 26.0)
        for i in range(n):
            q = -(pw if horiz else pd) / 2.0 + 12.0 + ((pw if horiz else pd) - 24.0) * i / max(1, n - 1)
            if i % 8 == 0:
                t.box("pav_par_pier", "stone_trim", (px + q) if horiz else px, (py) if horiz else (py + q),
                      gh + 132.0, gh + 196.0, 20.0, 20.0)
            else:
                t.cyl("pav_baluster", "stone_trim", (px + q) if horiz else px, (py) if horiz else (py + q),
                      gh + 132.0, gh + 196.0, 4.0)
    t.box("pav_roof", "concrete", 0.0, 0.0, gh + 118.0, gh + 126.0, pw - 30.0, pd - 30.0)
    t.light("pav_light", 0.0, 0.0, gh - 60.0, 1500.0, 2200.0)
    bump("pavilions")


def build_court(clear, lock_batch, block, name):
    """One finished garden court in the centre of block, or None (logged) when the centre is not buildable."""
    rng = random.Random(OP.seed(block) + 239)
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy - 800.0), (cx, cy + 800.0),
             (cx - 800.0, cy - 800.0), (cx + 800.0, cy + 800.0)]
    # keep every candidate inside the block's EDGE_KEEP interior
    spots = [(sx, sy) for sx, sy in spots
             if x0 + EDGE_KEEP + COURT_W / 2.0 <= sx <= x1 - EDGE_KEEP - COURT_W / 2.0
             and y0 + EDGE_KEEP + COURT_D / 2.0 <= sy <= y1 - EDGE_KEEP - COURT_D / 2.0]
    s = find_lot(clear, spots, COURT_W, COURT_D, COURT_H, 0.0, f"court {block}")
    if s is None:
        SKIPPED.append(block)
        return False
    claim_site(clear, s)
    b = Batch()
    f = site_frame(b, s)
    plinth(f, s)
    # terrace floor frame (cap top is +0.5 above the site base)
    t = Frame(b, s["cx"], s["cy"], s["base"] + 0.5, s["yaw"])
    # pale paving field with a darker border inlay (inlay top 0.6 above the cap: no flicker)
    t.box("court_field", "pavers", 0.0, 0.0, 0.0, 1.5, COURT_W - 60.0, COURT_D - 60.0)
    t.box("court_inlay_n", "concrete", 0.0, COURT_D / 2.0 - 190.0, 1.5, 2.1, COURT_W - 260.0, 40.0)
    t.box("court_inlay_s", "concrete", 0.0, -COURT_D / 2.0 + 190.0, 1.5, 2.1, COURT_W - 260.0, 40.0)
    # pavilion on the north side, front facing the fountain (-y)
    pav = t.sub(0.0, 1150.0)
    pavilion(pav, rng, name)
    # forecourt canopy with cafe tables in front of the pavilion
    t.box("court_canopy", "black", 0.0, 480.0, 330.0, 352.0, 900.0, 420.0)
    t.box("court_canopy_soffit", "soffit_glow", 0.0, 480.0, 328.5, 330.0, 870.0, 390.0)
    for sx in (-1.0, 1.0):
        t.cyl("court_canopy_post", "black", sx * 420.0, 290.0, 0.0, 330.0, 6.0)
        t.cyl("court_canopy_post", "black", sx * 420.0, 670.0, 0.0, 330.0, 6.0)
    bistro_set(t, rng, -260.0, 480.0, 2.1)
    bistro_set(t, rng, 260.0, 480.0, 2.1)
    # central fountain, lawns east and west, benches facing the water
    fountain(t, 0.0, -450.0, 2.1)
    lawn_panel(t, -1400.0, -450.0, 2.1, 1200.0, 1400.0)
    lawn_panel(t, 1400.0, -450.0, 2.1, 1200.0, 1400.0)
    bench(t, -1400.0, -1250.0, 2.1, 270.0)
    bench(t, 1400.0, -1250.0, 2.1, 270.0)
    bench(t, -700.0, -1250.0, 2.1, 270.0)
    bench(t, 700.0, -1250.0, 2.1, 270.0)
    # pergola with lanterns over the south seating, more cafe tables under it
    pergola(t, rng, 0.0, -1350.0)
    bistro_set(t, rng, -200.0, -1350.0, 2.1)
    bistro_set(t, rng, 200.0, -1350.0, 2.1)
    # leafy trees round the court's edges (never one ball: nine crown masses each)
    for i, (lx, ly) in enumerate(((-1900.0, 1400.0), (1900.0, 1400.0), (-1900.0, -1400.0), (1900.0, -1400.0),
                                  (-1900.0, 0.0), (1900.0, 0.0))):
        tree(t, rng, lx, ly, 2.1, 700.0 + (i % 3) * 80.0, leaf="leaf" if i % 2 == 0 else "leaf2")
    # topiary, planter beds, lamps at the corners
    topiary(t, -1000.0, 150.0, 2.1, kind=0)
    topiary(t, 1000.0, 150.0, 2.1, kind=1)
    topiary(t, -1000.0, -1050.0, 2.1, kind=2)
    topiary(t, 1000.0, -1050.0, 2.1, kind=0)
    planter_bed(t, rng, -1400.0, 450.0, 2.1, 900.0, 120.0)
    planter_bed(t, rng, 1400.0, 450.0, 2.1, 900.0, 120.0)
    lamp_post(t, -2000.0, 1600.0, 2.1)
    lamp_post(t, 2000.0, 1600.0, 2.1)
    lamp_post(t, -2000.0, -1600.0, 2.1)
    lamp_post(t, 2000.0, -1600.0, 2.1)
    t.light("court_light", 0.0, -450.0, 500.0, 1200.0, 2600.0)
    lock_batch.merge(b)
    log(f"court {block}: terrace {COURT_W:.0f}x{COURT_D:.0f} cm at ({s['cx']:.0f}, {s['cy']:.0f}), "
        f"base {s['base']:.0f}, pavilion '{name}', fountain, 2 lawns, 6 trees, pergola, 4 lamps")
    bump("courts")
    return True


def main():
    try:
        load_materials()
    except Exception as ex:
        log(f"FATAL before any destroy: {ex}\n{traceback.format_exc()}")
        write_log()
        raise

    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception as ex:  # noqa: BLE001
            log(f"could not remove {a}: {ex}")
    log(f"removed {removed} actors with prefix {P}")

    try:
        clear = CC.Clearance(own_prefix=P, log=log)
        built = Batch()
        for i, block in enumerate(BLOCKS):
            try:
                build_court(clear, built, block, NAMES[i % len(NAMES)])
            except Exception as ex:  # noqa: BLE001
                log(f"court {block} failed: {ex}\n{traceback.format_exc()}")
                SKIPPED.append(block + " (error)")
        built.flush()
        log(f"done: courts built, skipped blocks: {SKIPPED or 'none'}")
        for k in sorted(COUNT):
            log(f"count {k}: {COUNT[k]}")
        log(f"clearance skips: {clear.skipped}; vegetation cleared: {clear.cleared}")
    except Exception as ex:  # noqa: BLE001
        log(f"FATAL: {ex}\n{traceback.format_exc()}")
    write_log()


def write_log():
    try:
        path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
        print(f"log written to {path}")
    except Exception as ex:  # noqa: BLE001
        print(f"could not write log: {ex}")


main()
