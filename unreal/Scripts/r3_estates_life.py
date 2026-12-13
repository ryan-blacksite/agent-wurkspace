"""r3_estates_life: The Estates life layer, ring 3 northwest (job 351 of the office swarm).

SWARM.md job table, row 351, word for word:
"| 351 | `r3_estates_life` | Estates life: lit drive gates, cars in drives, garden lighting, pool loungers, hedges
and topiary along the lanes | `estl_` | `City/Ring3/Estates/Life` | 193 | open |"

SWARM.md, "Ring 3 life (349-359, Dec 13): add-only", the intro that binds this job, word for word:
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the buildings 190-198
put up, loaded with places to hang out (Ryan's utopia rule). Read that district's script first (`r3_lakeside.py`
etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around them, never
through them. Stand everything on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot
and log it (ring 3's landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep kerbs,
crossings and building doors clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3`
(357-359 cover all of ring 3). Invented names only, no real brands, no people, no browns on furniture. 359
`r3_seams` works like 187 `r2_seams`: new pieces only, matching `ring3_roads_r.py`/`ring2_roads.py`. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."

What it builds (label prefix estl_, folder City/Ring3/Estates/Life; engine shapes and existing materials only,
no new assets). The Estates is H-K x N8-N9, eight 90 m blocks (district_plan.theme_blocks("estates")), built by
r3_estates.py (job 193, fixed by 264). This job finds what is there at run time and dresses it, never through it:
- lanes: on all four sides of every block, a clipped hedge line inside the block line with carved-stone topiary
  (ball, cone, two-ball) and warm garden lamp posts between them, each bay on its own traced ground. Gaps stay at
  gate piers, park walks and drive openings, and the sidewalk itself stays clear.
- drives: every estate drive r3_estates laid (found from its estx_ granite paving instances, clustered into
  runs): a clipped hedge down both sides, two lit gate lanterns and a warm light at the drive gate, and one
  parked luxury saloon aligned with the drive and set off its centre line.
- pools: every mansion pool (found from its estx_ pool water instances, with the water's own size and turn): a
  second pair of loungers with a side table at each end of the pool deck, on the deck's own top, and a soft
  light over the deck.

What it does not do:
- It never touches an actor it did not make: at the start it destroys only actors labelled estl_* (so a re-run
  gives the same estates), and it hides nothing, moves nothing and edits nothing else. Removes: nothing.
- It stays inside the Estates blocks (outskirts_plan.DISTRICTS_RING3["estates"]): never on a street, kerb,
  crossing or building door, and any spot with no land or over water is skipped and logged.
- Every piece is checked with one city_clear.Clearance (own prefix estl_) before it is placed and claimed after;
  a blocked spot is skipped and logged, never forced.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights
  never cast shadows. No people, no real brands, no browns.

Run in the live editor (PC session only, after job 193 r3_estates):
    py "Scripts/r3_estates_life.py"
Log: r3_estates_life.txt next to this script.

Dec 13 photoreal pass (job 453 `pass_r3_estates_life`, same prefix estl_, same folder
City/Ring3/Estates/Life, edits this script in place: real thickness and materials, lit glass, no browns,
no people). Nothing moves except the stem fix logged below; every footprint, claim box, light count and
placement is unchanged. What changed:
- topiary two-ball: the stem stopped at top + 70 while the upper ball starts at top + 89, so the upper
  ball floated 19 cm over the stem (same in r3_estates.py, which this job does not touch). The stem now
  runs to top + 95, buried in the upper ball. Same spot, same planter, same balls.
- topiary ball: two satellite leaf masses flank the crown so it reads as clipped growth, not one smooth
  sphere; the cone is now two stacked tiers (a clipped two-stage cone). Same planter, same footprint.
- hedges: a sheared top slab (lighter leaf) under the leaf clumps, so the bay reads as a clipped hedge
  with a cut top instead of a plain box with blobs on it.
- lamp posts: a warm bulb core inside the lantern glass (emissive, no new light actor), a finial ball on
  the cap, and the collar and upper base now overlap 1 cm into the parts above them instead of butt joints.
- gate lanterns: a mid-rail cross on the glass (front/back and left/right bars), so the lantern reads as
  framed panes.
- cars: chrome belt trim, door seams, side mirrors on stalks, a front grille and valance, and twin steel
  exhaust tips; the glasshouse, roof and footprint are unchanged.
- pool loungers: a folded pale towel on one lounger and a small emissive candle on the side table (no new
  light actor); the pair, table and deck spot are unchanged.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "estl_"
FOLDER = "City/Ring3/Estates/Life"
THEME = "estates"

# Existing materials only, first choice first (all checked under unreal/Content on this branch). A key with no
# loadable path stops the run before anything is destroyed (RULES checklist item 8).
RB = "/Game/City/RealBuildings/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
PLZ = "/Game/City/Plazas/"
TR = "/Game/City/Traffic/"
MATS = {
    "leaf": [LX + "M_Lifex_LeafA", PLZ + "M_PLZ_LeafA"],
    "leaf2": [LX + "M_Lifex_LeafB", PLZ + "M_PLZ_LeafA"],
    "bark": [LX + "M_Lifex_Bark"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "stone": [SF + "M_SF_Stone", PLZ + "M_PLZ_Stone"],
    "granite": [RB + "M_RB_PathGranite"],
    "stone_pale": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
}

# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"light": 0}          # keeps every light actor's label unique
M = {}                      # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

BLOCK_HALF = 4500.0      # a ring block is 90 m across
BAND = 3900.0           # the lane dressing stops this far from the block centre (600 from the corner)
LINE = 350.0            # hedge line inside the block line
BAY = 620.0             # spacing of the hedge bays along a side
WATER_TOL = 5.0         # ground this close to the bay's water height is water, not land
DRIVE_HEDGE = 560.0     # hedge rows this far off a drive's centre line
GATE_LANTERN = 430.0    # gate lanterns this far off the drive's centre line
MOUTH = 700.0          # keep the lane hedge this far from a gate pier (gate and park walk openings)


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


NO_SHADOW = ("lantern", "bulb", "head_lamp", "tail_lamp")     # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the point lights that go with them.
    flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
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

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.lights)} lights")
        self.q, self.lights = {}, []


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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground and spots
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 3's landscape is unchecked)."""
    z = clear.ground(x, y, z_top)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def ground_span(clear, x0, y0, x1, y1):
    """(lowest, highest) land at the ends and middle of a run, or None when any sample has no land."""
    zs = []
    for t in (0.0, 0.5, 1.0):
        z = land(clear, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        if z is None:
            return None
        zs.append(z)
    return min(zs), max(zs)


def spot_ok(clear, f, lx, ly, hx, hy, h, what, sink=1.0, margin=10.0):
    """Ground z at a local spot when a hx x hy footprint there stands clear up to h above it (then claimed),
    else None. sink is how far the check reaches into the surface it stands on."""
    wx, wy = f.world(lx, ly)
    z = land(clear, wx, wy)
    if z is None:
        log(f"skip {what}: no land or water")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - sink, z + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - sink, z + h)
    return z


def deck_spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """A spot on a deck whose top is exactly f.oz: the check starts at the deck top, so the deck itself (its top
    face is the ground) is not an obstacle, while anything standing on it still blocks. Claimed."""
    wx, wy = f.world(lx, ly)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, f.oz, f.oz + h, margin=10.0, what=what):
        return False
    clear.claim(x0, x1, y0, y1, f.oz, f.oz + h)
    return True


def in_block(block, x, y, pad=0.0):
    x0, x1, y0, y1 = OP.block(block)
    return x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad


def near_drive(drives, x0, x1, y0, y1):
    """True when the box touches a drive (its paving, grown 200 cm): the drive opening stays clear."""
    for d in drives:
        if x1 < d["x0"] - 200.0 or d["x1"] + 200.0 < x0 or y1 < d["y0"] - 200.0 or d["y1"] + 200.0 < y0:
            continue
        return True
    return False


# ------------------------------------------------------------------ small estate parts
def hedge_seg(b, clear, f, lx, ly, rng, length=600.0, depth=80.0, h=95.0):
    """One clipped hedge bay along f's y axis at (lx, ly): a leaf core with a leafy top, on traced ground. The
    ends are sampled so a bay on a slope is buried at its low end instead of floating. Checked and claimed."""
    wx0, wy0 = f.world(lx, ly - length / 2.0)
    wx1, wy1 = f.world(lx, ly + length / 2.0)
    gs = ground_span(clear, wx0, wy0, wx1, wy1)
    if gs is None:
        log("skip hedge: no land")
        return False
    if gs[1] - gs[0] > 120.0:
        log(f"skip hedge: ground varies {gs[1] - gs[0]:.0f} cm along the bay")
        return False
    wx, wy = f.world(lx, ly)
    top = gs[1] + h + 20.0                     # the leafy top's clumps stand 16 cm over the core
    x0, x1, y0, y1 = rect_bounds(wx, wy, depth, length, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gs[0] - 60.0, top, margin=10.0, what="hedge"):
        return False
    clear.claim(x0, x1, y0, y1, gs[0] - 60.0, top)
    f.box("hedge", "leaf", lx, ly, gs[0] - f.oz - 60.0, gs[1] - f.oz + h, depth, length - 10.0)
    f.box("hedge_top", "leaf2", lx, ly, gs[1] - f.oz + h - 14.0, gs[1] - f.oz + h + 2.0, depth - 12.0,
          length - 24.0)
    n = max(2, int(length // 90.0))
    for i in range(n):
        yy = ly - length / 2.0 + length * (i + 0.5) / n
        f.ell("hedge_top", "leaf2" if i % 2 else "leaf", lx, yy, gs[1] - f.oz + h - 8.0,
              depth * rng.uniform(0.45, 0.60), length / n * rng.uniform(0.55, 0.70), 24.0)
    bump("hedge bays")
    return True


def topiary(b, clear, f, lx, ly, kind=0, size=1.0):
    """A carved stone planter with a clipped topiary: a ball, a cone or a two-ball stack (as r3_estates').
    Checked and claimed."""
    z = spot_ok(clear, f, lx, ly, 75.0 * size, 75.0 * size, 260.0 * size, "topiary", sink=2.0)
    if z is None:
        return False
    tf = Frame(b, *f.world(lx, ly), z, f.yaw)
    s = 80.0 * size
    tf.box("planter_base", "planter", 0.0, 0.0, -2.0, 12.0, s + 16.0, s + 16.0)
    tf.box("planter_body", "planter", 0.0, 0.0, 12.0, 72.0 * size, s, s)
    tf.box("planter_lip", "planter", 0.0, 0.0, 72.0 * size, 82.0 * size, s + 12.0, s + 12.0)
    tf.box("planter_soil", "soil", 0.0, 0.0, 76.0 * size, 80.0 * size, s - 4.0, s - 4.0)
    top = 80.0 * size
    if kind == 0:
        tf.ell("topiary", "leaf", 0.0, 0.0, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
        for sx in (-1.0, 1.0):                                 # satellite masses: clipped, not a smooth ball
            tf.ell("topiary", "leaf2", sx * 35.0 * size, 0.0, top + 25.0 * size, 32.0 * size,
                   30.0 * size, 30.0 * size)
    elif kind == 1:
        tf.cone("topiary", "leaf", 0.0, 0.0, top - 5.0, top + 110.0 * size, 42.0 * size)
        tf.cone("topiary", "leaf2", 0.0, 0.0, top + 95.0 * size, top + 165.0 * size, 26.0 * size)
    else:
        tf.cyl("topiary_stem", "bark", 0.0, 0.0, top - 5.0, top + 95.0 * size, 3.0)
        tf.ell("topiary", "leaf", 0.0, 0.0, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        tf.ell("topiary", "leaf", 0.0, 0.0, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0)
    bump("topiaries")
    return True


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic garden lamp post: an anchor plate, a stepped base, a slim pole, a brass collar, a framed warm
    lantern and a cap. The base reaches 2 cm into the ground, never coplanar with it."""
    f.box("lamp_plate", "black", lx, ly, z0 - 2.0, z0 + 3.0, 44.0, 44.0)
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 39.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 43.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.ell("lamp_glow", "bulb", lx, ly, z0 + h - 14.0, 6.0, 6.0, 6.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 14.0, ly + sy * 14.0, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h - 48.0, z0 + h - 44.0, 36.0, 36.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 16.0, z0 + h + 46.0, 26.0)
    f.ell("lamp_finial", "black", lx, ly, z0 + h + 44.0, 5.0, 5.0, 5.0)
    bump("garden lamps")


def gate_lantern(b, x, y, z):
    """A lit gate lantern on traced ground: a stone plinth and band, a black post, a brass collar, framed warm
    glass, a cap and a finial."""
    f = Frame(b, x, y, z, 0.0)
    f.box("gate_lantern_base", "stone", 0.0, 0.0, -10.0, 34.0, 42.0, 42.0)
    f.box("gate_lantern_band", "granite", 0.0, 0.0, 32.0, 42.0, 34.0, 34.0)
    f.cyl("gate_lantern_post", "black", 0.0, 0.0, 40.0, 150.0, 5.0)
    f.cyl("gate_lantern_collar", "brass", 0.0, 0.0, 148.0, 160.0, 7.0)
    f.box("gate_lantern_glass", "lantern", 0.0, 0.0, 160.0, 220.0, 22.0, 22.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("gate_lantern_frame", "black", sx * 10.0, sy * 10.0, 160.0, 220.0, 2.5, 2.5)
    f.box("gate_lantern_rail", "black", 0.0, 0.0, 188.0, 193.0, 24.0, 2.5)
    f.box("gate_lantern_rail", "black", 0.0, 0.0, 188.0, 193.0, 2.5, 24.0)
    f.box("gate_lantern_cap", "black", 0.0, 0.0, 220.0, 226.0, 30.0, 30.0)
    f.cone("gate_lantern_finial", "black", 0.0, 0.0, 226.0, 250.0, 14.0)
    f.ell("gate_lantern_glow", "bulb", 0.0, 0.0, 190.0, 6.0, 6.0, 6.0)
    bump("gate lanterns")


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m: shaped body, glasshouse, wheels with rims, lit lamps (as
    r3_estates'). Its local +x is forward."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)          # bonnet
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                      # boot deck
    cf.box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    cf.box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    cf.box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for sy in (-1.0, 1.0):                                  # chrome belt trim, 1 cm proud of the body
        cf.box("car_belt", "steel", -25.0, sy * 95.0, 76.0, 82.0, 230.0, 4.0)
        cf.box("car_pillar", "black", -25.0, sy * 86.0, 78.0, 128.0, 10.0, 6.0)   # B-pillar over the glass
        for sx in (60.0, -110.0):                           # door seams, half a cm proud
            cf.box("car_seam", "black", sx, sy * 95.0, 30.0, 74.0, 2.0, 3.0)
        cf.box("car_mirror_arm", "black", 55.0, sy * 97.75, 108.0, 112.0, 10.0, 7.5)
        cf.box("car_mirror", paint, 55.0, sy * 104.0, 100.0, 122.0, 12.0, 8.0)
    cf.box("car_grille", "black", 248.0, 0.0, 34.0, 58.0, 6.0, 110.0)
    cf.box("car_valance", "black", 238.5, 0.0, 16.0, 30.0, 27.0, 190.0)
    for sy in (-1.0, 1.0):                                  # twin steel exhaust tips past the rear valance
        cf.rod("car_exhaust", "steel", -249.0, sy * 55.0, 30.0, 14.0, 4.0, pitch=90.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


def lounger_pair(f, lx, ly):
    """Two white pool loungers side by side with a small side table between them; f.oz is the deck top."""
    for sy in (-110.0, 110.0):
        lf = f.sub(lx, ly + sy, 180.0)
        lf.box("lounger_frame", "steel", 0.0, 0.0, 18.0, 26.0, 170.0, 60.0)
        lf.box("lounger_pad", "stone_pale", 0.0, 0.0, 25.0, 36.0, 165.0, 56.0)
        lf.box("lounger_back", "stone_pale", -78.0, 0.0, 34.0, 78.0, 40.0, 56.0, pitch=28.0)
        for dx, dy in ((-70.0, -24.0), (-70.0, 24.0), (70.0, -24.0), (70.0, 24.0)):
            lf.box("lounger_leg", "black", dx, dy, -2.0, 19.0, 4.0, 4.0)
    lf = f.sub(lx, ly - 110.0, 180.0)
    lf.box("lounger_towel", "stone_pale", -40.0, 0.0, 35.0, 43.0, 44.0, 52.0)
    f.cyl("side_table_top", "stone_pale", lx, ly, 40.0, 43.0, 22.0)
    f.cyl("side_table_stem", "black", lx, ly, -1.0, 41.0, 2.5)
    f.cyl("side_table_foot", "black", lx, ly, -1.0, 2.0, 14.0)
    f.ell("table_candle", "bulb", lx, ly, 47.0, 4.0, 4.0, 6.0)
    bump("pool loungers", 2)


# ------------------------------------------------------------------ finding what the district built
def find_drives():
    """Every estate drive r3_estates laid, read from its estx_ granite paving instances and grouped into runs:
    tiles of one drive are under 5 m apart, two drives are a block apart. Returns bounds and centre per run."""
    tiles = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("estx_") or "paving" not in label or "granite" not in label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                p = c.get_instance_transform(i, True).translation
                tiles.append((p.x, p.y))
    parent = list(range(len(tiles)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(tiles)):
        for j in range(i + 1, len(tiles)):
            if abs(tiles[i][0] - tiles[j][0]) < 700.0 and abs(tiles[i][1] - tiles[j][1]) < 700.0:
                parent[root(i)] = root(j)
    groups = {}
    for i, p in enumerate(tiles):
        groups.setdefault(root(i), []).append(p)
    drives = []
    for pts in groups.values():
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        drives.append({"cx": (min(xs) + max(xs)) / 2.0, "cy": (min(ys) + max(ys)) / 2.0,
                       "x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys)})
    log(f"drives found (estx_ granite paving runs): {len(drives)}")
    return drives


def find_pools():
    """Every mansion pool r3_estates made, read from its estx_ pool water instances: centre, water centre z,
    water length and width and the pool's turn. The deck top is z + 22, the water top z + 32."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("estx_") or "pool_water" not in label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                sc = t.scale3d
                rot = t.rotation.rotator() if hasattr(t.rotation, "rotator") else t.rotation
                out.append({"x": t.translation.x, "y": t.translation.y, "z": t.translation.z,
                            "length": abs(sc.x) * 100.0, "width": abs(sc.y) * 100.0, "yaw": rot.yaw})
    log(f"mansion pools found (estx_ pool water instances): {len(out)}")
    return out


def find_piers():
    """Every gate and park pier r3_estates made (one cap instance per pier), for keeping the lane hedge's
    openings at gates and park walks."""
    out = []
    for a in ea.get_all_level_actors():
        if not a.get_actor_label().startswith("estx_") or "pier_cap" not in a.get_actor_label():
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                p = c.get_instance_transform(i, True).translation
                out.append((p.x, p.y))
    log(f"gate and park piers found: {len(out)}")
    return out


# ------------------------------------------------------------------ the dressing
def band_life(b, clear, rng, block, drives, piers):
    """One block's four sides: a clipped hedge line with carved topiary and garden lamps, inside the block line.
    Openings stay at gate piers, park walks and drive mouths; the sidewalk itself stays clear."""
    n0 = sum(COUNT.values())
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for k in range(4):
        f = Frame(b, cx, cy, 0.0, k * 90.0)
        nb = int(2 * BAND // BAY)
        for i in range(nb):
            u = (i - (nb - 1) / 2.0) * BAY
            wx, wy = f.world(BLOCK_HALF - LINE, u)
            mouth = all(math.hypot(wx - px, wy - py) > MOUTH for px, py in piers)
            if not (mouth and not near_drive(drives, wx - 400.0, wx + 400.0, wy - 400.0, wy + 400.0)):
                continue
            if i % 4 == 0:
                z = spot_ok(clear, f, BLOCK_HALF - LINE, u, 26.0, 26.0, 470.0, f"garden lamp {block}")
                if z is not None:
                    lamp_post(Frame(b, *f.world(BLOCK_HALF - LINE, u), z, f.yaw), 0.0, 0.0, 0.0)
                    if i == 0:
                        f.light("garden_light", BLOCK_HALF - LINE, u, 400.0, 160.0, 650.0)
            elif i % 4 == 2:
                topiary(b, clear, f, BLOCK_HALF - LINE, u, kind=i % 3, size=rng.choice((0.85, 1.0, 1.15)))
            else:
                hedge_seg(b, clear, f, BLOCK_HALF - LINE, u, rng)
    return sum(COUNT.values()) - n0


def drive_life(b, clear, rng, d, idx):
    """One estate drive: hedges down both sides, two lit gate lanterns and a warm light at the gate, and one
    parked luxury saloon aligned with the drive and set off its centre line (every lot faces south, so the
    gate is the drive's south end)."""
    cx = d["cx"]
    gate, house = d["y0"], d["y1"]
    n0 = sum(COUNT.values())
    for sx in (-1.0, 1.0):
        u = gate + 800.0
        while u < house - 500.0:
            hedge_seg(b, clear, Frame(b, cx + sx * DRIVE_HEDGE, u, 0.0, 0.0), 0.0, 0.0, rng)
            u += BAY
    for sx in (-1.0, 1.0):
        x, y = cx + sx * GATE_LANTERN, gate + 560.0
        z = spot_ok(clear, Frame(b, x, y, 0.0, 0.0), 0.0, 0.0, 30.0, 30.0, 300.0, "gate lantern")
        if z is not None:
            gate_lantern(b, x, y, z)
    gz = land(clear, cx, gate + 300.0)
    if gz is not None and clear.is_clear(cx - 30.0, cx + 30.0, gate + 270.0, gate + 330.0, gz + 250.0,
                                        gz + 420.0, margin=10.0, what="gate light"):
        b.light("gate_light", cx, gate + 300.0, gz + 330.0, 380.0, 950.0, (255, 210, 160))
    z = spot_ok(clear, Frame(b, cx + 110.0, house - 700.0, 0.0, 0.0), 0.0, 0.0, 120.0, 280.0, 200.0,
                "drive car")
    if z is not None:
        car(Frame(b, cx + 110.0, house - 700.0, z, 0.0), 0.0, 0.0, 0.0, 90.0,
            "paint_nero" if idx % 2 else "paint_perla")
    if sum(COUNT.values()) != n0:
        bump("drives dressed")


def pool_life(b, clear, pool):
    """One mansion pool: a second pair of loungers with a side table at each end of the pool deck, on the
    deck's own top, and a soft light over the deck."""
    deck = pool["z"] + 23.0     # the deck top is z + 22: start the check 1 cm above it, so float error can't overlap
    pf = Frame(b, pool["x"], pool["y"], deck, pool["yaw"])
    half_w = pool["width"] / 2.0 + 260.0
    n0 = sum(COUNT.values())
    for side in (-1.0, 1.0):
        lx = side * pool["length"] / 3.0
        if deck_spot_ok(clear, pf, lx, half_w, 95.0, 145.0, 90.0, "pool loungers"):
            lounger_pair(pf, lx, half_w)
    if sum(COUNT.values()) != n0:
        pf.light("pool_light", 0.0, half_w - 80.0, 180.0, 220.0, 800.0, (210, 225, 255))
        bump("pools dressed")


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    drives = find_drives()
    pools = find_pools()
    piers = find_piers()
    blocks = DP.theme_blocks(THEME)
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        rng = random.Random(OP.seed("estl-" + block))
        local = Batch()
        snap = dict(COUNT)
        try:
            band_life(local, clear, rng, block, drives, piers)
            for idx, d in enumerate(drives):
                if in_block(block, d["cx"], d["cy"]):
                    drive_life(local, clear, rng, d, idx)
            for p in pools:
                if in_block(block, p["x"], p["y"]):
                    pool_life(local, clear, p)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        batch.merge(local)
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
