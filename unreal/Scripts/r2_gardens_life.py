"""r2_gardens_life: Garden District life, ring 2 west of the city (job 145 of the office swarm).

Photoreal pass 182 (this edit, same prefix gdnl_, same folder City/Ring2/Gardens/Life):
"Detail and props" bar: real thickness and materials, lit glass, no browns, no people. Kept every piece where it
was unless plainly wrong. Moves and removals, all logged here:
- flower-cart spokes removed: they were centred a full wheel radius out from the hub, so six 27 cm spikes poked
  past every wheel rim; re-centred they would sit fully inside the solid wheel disc and be invisible. The carts
  keep clean solid disc wheels with a brass hub.
- lamp posts gain a 44 cm square anchor plate (was pole straight into the ground).
- pergola feet, bench end frames and cart legs now start 2 cm into the ground/deck (were exactly coplanar, a
  Map Check flicker risk). Lamp bases and the cafe foot already did.
Nothing else moved; all placements, spacings, counts and materials are unchanged.

Fix job 162 (base: main), SWARM.md word for word:
"162 fix_r2_gardens_life. Lily pads use the pond's centre height, so they sit inside the opaque water. Put them on the
water's top surface plus 0.5 cm."
What changed: find_ponds() now keeps the water ell's half height as well as its radii (read from the instance scale),
and pond_life() puts every lily pad, and its lotus flower with it, on the water's top surface + 0.5 cm instead of on
the water's centre plane.

SWARM.md job table, row 145, word for word:
"Garden District life: benches along paths, garden lamps, pergolas, flower carts, pond lily pads and stepping stones"

SWARM.md, "Ring 2 life (143-150, Dec 13)", the intro that binds this job, word for word:
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around
them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and moving cars
(149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

What it builds (label prefix gdnl_, folder City/Ring2/Gardens/Life; existing materials and engine shapes only, no new
assets). The Garden District is H-S1..H-S6 and I-S1..I-S6 (ring 2 west, south half), built by r2_gardens.py (job 115).
This job reads what is there at run time and dresses it:
  band (every block's 15 m strip inside the block line, where r2_gardens laid its paving):
      - garden lamps: classic black posts with brass collars and warm lanterns, spaced down every side;
      - benches: cast-frame park benches facing the planting, down every side;
      - one pergola: a white steel pergola with cross slats and climbing vines over a bistro table;
      - one flower cart: a white-and-black market cart with an awning, buckets of flowers and an invented name.
  ponds (the botanical parks' ponds, found by reading the gdnx_ pond-water instances):
      - lily pads with lotus flowers drifting on the water;
      - stepping stones across the water, a line of stone discs at one side;
      - benches round the pond deck facing the water, and a garden lamp at each deck corner.

What it does not do:
- It never touches an actor it did not make: at the start it destroys only actors labelled gdnl_* (so a re-run gives
  the same district), and it hides nothing.
- It never places anything on a street or crossing: every piece sits inside its block, on the band or on the pond
  deck, and the front side's entrance mouth (within 11 m of the building door) is left clear.
- Every piece is checked with one city_clear.Clearance (own prefix gdnl_) before it is placed and claimed after; a
  spot with no land, only water, or something in the way is skipped and logged.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights and
  lanterns never cast shadows. All names are invented.

Run in the live editor (PC session only, after job 115 r2_gardens):
    py "Scripts/r2_gardens_life.py"
Log: r2_gardens_life.txt next to this script.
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

P = "gdnl_"
FOLDER = "City/Ring2/Gardens/Life"
THEME = "gardens"

# Existing materials only (checked under unreal/Content on this branch), first choice first.
SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
MATS = {
    "stone_white": [PLZ + "M_PLZ_White", SF + "M_SF_PaleStone"],
    "stone_trim": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "plinth_cap": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_Stone"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_BlackMetal"],
    "dark_metal": [SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "M_SF_BrassGold", RB + "M_RB_LightMetal"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [PLZ + "M_PLZ_White", SF + "M_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "M_SF_BlackMetal"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "awning_sage": [LX + "M_Lifex_UmbSage"],
    "awning_cream": [LX + "M_Lifex_UmbCream"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_shrub_b"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
}

CART_NAMES = ["The Petal Cart", "Blossom Barrow", "The Cutting Cart", "Stem & Stone", "The Flower Trolley",
              "Petal & Post", "The Garden Barrow", "Bloom Cart", "The Posy Trolley", "Fern & Flower",
              "The Market Cart", "Violet Barrow"]
NAME_STEMS = ["Aldergrove", "Bramblewood", "Cedarwick", "Elmsworth", "Fernhollow", "Hazelford", "Ivybridge",
              "Juniper", "Larkspur", "Mossbank", "Nettlefold", "Orchard", "Parterre", "Rosewood", "Sagefield",
              "Willowmere", "Yarrow", "Quince"]

# ================================================================== shared kit (the same in r2_gardens.py)
LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}   # keeps every text and light actor's label unique
M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

LINE_KEEP = 60.0       # r2_gardens' forecourt pieces stay this far inside the block line (job 112's base course)
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land

INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side (r2_gardens)
HALF = INNER / 2.0
LINE = OP.EDGE_KEEP + HALF - LINE_KEEP       # 4440: r2_gardens' furniture line inside the block line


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


class Names:
    """Invented cart names that never run dry and never repeat (seeded, so a re-run names the same)."""

    def __init__(self, pool, stems):
        self.pool = list(pool)
        random.Random(OP.seed("gdnl-name-pool")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed("gdnl-name-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} Flower Cart"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free cart name")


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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "glass", "lantern")   # never cast shadows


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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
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

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ ground and spots
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 2 has not all been checked for land)."""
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


def spot_ok(clear, f, lx, ly, hx, hy, h, what, sink=1.0):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None.
    sink is how far the check reaches into the surface it stands on: 1 cm keeps a deck's own slab out of the check."""
    wx, wy = f.world(lx, ly)
    z = land(clear, wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - sink, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - sink, z + h)
    return z


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


# ------------------------------------------------------------------ small garden parts
def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames and arms. It faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 154.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, -2.0, 46.0, 46.0, 6.0)   # feet 2 cm into the ground, never coplanar
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
        bf.box("bench_arm", "black", 2.0, sy, 46.0, 50.0, 46.0, 5.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a brass collar, a warm lantern and a cap."""
    f.box("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 44.0, 44.0)   # anchor plate, 2 cm in
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    for sx in (-1.0, 1.0):                    # the lantern's black corner frame
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "black", lx + sx * 14.0, ly + sy * 14.0, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_frame", "black", lx, ly, z0 + h - 48.0, z0 + h - 44.0, 36.0, 36.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 16.0, z0 + h + 46.0, 26.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella=None, chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0 - 2.0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, -2.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A white steel pergola over a terrace: posts, paired beams, cross slats, climbing vines, and a bistro table."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_foot", "stone_trim", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), -2.0, 16.0, 28.0, 28.0)
            pf.box("perg_post", "white_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 16.0, h, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "white_metal", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / (n - 1)
        pf.box("perg_slat", "white_metal", x, 0.0, h - 1.0, h + 7.0, 6.0, d)
    for i in range(8):     # climbing vines over the slats
        x = rng.uniform(-w / 2.0, w / 2.0)
        for k in range(3):
            pf.ell("perg_vine", "box_leaf", x + rng.uniform(-6.0, 6.0), rng.uniform(-d / 2.0, d / 2.0),
                   h + rng.uniform(0.0, 18.0), 16.0, 20.0, 10.0)
    for sx in (-1.0, 1.0):  # and up the posts
        for sy in (-1.0, 1.0):
            for k in range(4):
                pf.ell("perg_vine", "box_leaf", sx * (w / 2.0 - 10.0) + rng.uniform(-4.0, 4.0),
                       sy * (d / 2.0 - 10.0) + rng.uniform(-4.0, 4.0), rng.uniform(40.0, h - 20.0), 10.0, 12.0, 8.0)
    bump("pergolas")
    bistro_set(pf, rng, 0.0, 0.0, 0.0, umbrella=None, chairs=2)
    pf.light("pergola_light", 0.0, 0.0, h - 40.0, 250.0, 900.0)   # a warm glow under the slats, no shadows


def flower_cart(f, rng, lx, ly, z0, yaw, name):
    """A market flower cart: white bed on a black chassis, two wheels, a handle, buckets of flowers, a striped
    sage-and-cream awning on four posts, a warm lamp and an invented name on its front sign."""
    cf = f.sub(lx, ly, yaw, z0)
    for sy in (-1.0, 1.0):
        cf.rod("cart_wheel", "black", -55.0, sy * 70.0, 34.0, 8.0, 34.0, roll=90.0)
        cf.rod("cart_hub", "brass", -55.0, sy * 74.0, 34.0, 10.0, 9.0, roll=90.0)
        # pass 182: the six spokes used to sit a full wheel radius out from the hub (ends ~27 cm past the rim);
        # centred they would hide fully inside the solid wheel disc, so the carts keep clean solid wheels + hub.
    cf.box("cart_chassis", "dark_metal", 0.0, 0.0, 38.0, 48.0, 240.0, 118.0)
    cf.box("cart_bed", "stone_white", 0.0, 0.0, 48.0, 66.0, 236.0, 126.0)
    for sy in (-1.0, 1.0):
        for k in range(3):
            cf.box("cart_side", "stone_white", 0.0, sy * 62.0, 66.0 + k * 14.0, 76.0 + k * 14.0, 228.0, 4.0)
    for sx in (-1.0, 1.0):
        cf.box("cart_end", "stone_white", sx * 116.0, 0.0, 66.0, 100.0, 4.0, 126.0)
    for sy in (-1.0, 1.0):
        cf.box("cart_leg", "dark_metal", 100.0, sy * 48.0, -2.0, 48.0, 6.0, 6.0)
        cf.rod("cart_handle", "dark_metal", 155.0, sy * 46.0, 85.0, 95.0, 3.0, pitch=71.6)
    cf.rod("cart_handle_bar", "brass", 200.0, 0.0, 100.0, 100.0, 3.0, roll=90.0)
    for i in range(6):                        # buckets of flowers on the bed
        bx = -78.0 + (i % 3) * 78.0
        by = -30.0 + (i // 3) * 60.0
        cf.cyl("cart_bucket", "steel", bx, by, 66.0, 98.0, 15.0)
        for _ in range(3):
            cf.ell("cart_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
                   bx + rng.uniform(-10.0, 10.0), by + rng.uniform(-10.0, 10.0), 108.0 + rng.uniform(0.0, 14.0),
                   11.0, 11.0, 12.0)
    for sx in (-1.0, 1.0):                    # awning posts and canopy
        for sy in (-1.0, 1.0):
            cf.box("cart_post", "black", sx * 102.0, sy * 60.0, 66.0, 214.0, 5.0, 5.0)
    for sy in (-1.0, 1.0):                    # pitched awning: ridge at y 0, z 226; eaves at y +-86, z 212
        cf.box("cart_awning", "awning_sage", 0.0, sy * 43.0, 217.5, 220.5, 264.0, 87.1, roll=-sy * 9.25)
        cf.box("cart_awning_stripe", "awning_cream", 0.0, sy * 43.0, 221.0, 221.6, 264.0, 12.0, roll=-sy * 9.25)
    cf.box("cart_ridge", "awning_cream", 0.0, 0.0, 226.0, 229.0, 264.0, 10.0)
    for sy in (-1.0, 1.0):
        cf.box("cart_valance", "awning_cream", 0.0, sy * 86.0, 204.0, 212.0, 264.0, 2.0)
    for sx in (-1.0, 1.0):
        cf.box("cart_valance", "awning_cream", sx * 132.0, 0.0, 204.0, 212.0, 2.0, 172.0)
    cf.cyl("cart_lamp_stem", "black", 0.0, 0.0, 210.0, 220.0, 1.0)
    cf.cyl("cart_lamp", "lantern", 0.0, 0.0, 198.0, 210.0, 8.0)
    cf.box("cart_sign", "black", 103.0, 0.0, 176.0, 204.0, 4.0, 110.0)
    cf.text("cart_name", name, 108.0, 0.0, 190.0, 13.0, (255, 236, 205))
    bump("flower carts")


def lily_pad(f, x, y, z, r, flower=None):
    """A flat lily pad floating on the water: z is its underside (the water's top surface plus the float gap),
    with an optional lotus flower rising from it."""
    f.cyl("lily_pad", "leaf2" if r > 20.0 else "leaf", x, y, z, z + 1.2, r)
    if flower:
        for k in range(6):
            a = k * 60.0
            px, py = rel(x, y, a, r * 0.28, 0.0)
            f.ell("lily_petal", flower, px, py, z + 4.0, r * 0.30, r * 0.16, 3.0, yaw=a)
        f.ell("lily_heart", "flower_gold", x, y, z + 4.6, 3.2, 3.2, 2.6)
    bump("lily pads")


def stepping_stone(f, x, y, ztop, r):
    """A flat stone disc, its top at ztop, rising out of the water (or sitting just proud of the lawn)."""
    f.cyl("step_stone", "plinth_cap", x, y, ztop - 48.0, ztop, r)
    f.ell("step_moss", "box_leaf", x + r * 0.45, y - r * 0.30, ztop + 0.6, r * 0.28, r * 0.20, 0.8)
    bump("stepping stones")


# ------------------------------------------------------------------ the block dressing
def try_place(b, clear, sf, radial, u, hx, hy, h, what, build, sink=1.0):
    """Place one piece at a local spot on sf if the spot is clear; returns True when it was built."""
    z = spot_ok(clear, sf, radial, u, hx, hy, h, what, sink)
    if z is None:
        return False
    build(Frame(b, *sf.world(radial, u), z, sf.yaw))
    return True


def band_life(b, clear, rng, block, names):
    """The 15 m band round one block: garden lamps and benches down every side, one pergola and one flower cart.
    The front side's entrance mouth (|u| < 11 m) is kept clear for the building door."""
    n0 = sum(COUNT.values())
    cx, cy = block_inner(block)
    fy = front_yaw(block)

    placed = False
    for k in (2, 1, 3, 0):                    # a pergola: back side first, away from the entrance
        if placed:
            break
        sf = Frame(b, cx, cy, 0.0, fy + k * 90.0)
        for u in (0.0, 450.0, -450.0, 900.0, -900.0):
            if abs(u) < (1100.0 if k == 0 else 700.0):   # the entrance mouth and the park walk mouths
                continue
            if try_place(b, clear, sf, LINE - 560.0, u, 280.0, 190.0, 380.0, f"pergola {block}",
                         lambda f: pergola(f, rng, 0.0, 0.0, 0.0, 520.0, 340.0, h=300.0)):
                placed = True
                break

    placed = False
    for k in (1, 3, 2, 0):                    # a flower cart
        if placed:
            break
        sf = Frame(b, cx, cy, 0.0, fy + k * 90.0)
        for u in (-1800.0, 1800.0, 0.0):
            if abs(u) < (1100.0 if k == 0 else 700.0):
                continue
            if try_place(b, clear, sf, LINE - 380.0, u, 210.0, 90.0, 250.0, f"flower cart {block}",
                         lambda f: flower_cart(f, rng, 0.0, 0.0, 0.0, 0.0, names.pop())):
                placed = True
                break

    for k in range(4):
        sf = Frame(b, cx, cy, 0.0, fy + k * 90.0)
        front = (k == 0)
        u = -HALF + 700.0
        while u < HALF - 500.0:               # garden lamps
            if abs(u) >= (1100.0 if front else 700.0):
                try_place(b, clear, sf, LINE - 200.0, u, 30.0, 30.0, 520.0, f"garden lamp {block}",
                          lambda f: lamp_post(f, 0.0, 0.0, 0.0, h=rng.choice((380.0, 420.0, 460.0))))
            u += 1500.0
        u = -HALF + 1100.0
        while u < HALF - 500.0:               # benches, facing the planting
            if abs(u) >= (1100.0 if front else 700.0):
                try_place(b, clear, sf, LINE - 430.0, u, 100.0, 120.0, 130.0, f"bench {block}",
                          lambda f: bench(f, 0.0, 0.0, 0.0, 180.0))
            u += 1800.0
    return sum(COUNT.values()) - n0


def find_ponds():
    """Every pond r2_gardens made, read from its gdnx_ pond-water instances: (x, y, z, rx, ry, rz) of the water ell,
    z its centre and rz its half height, so the water's top surface is z + rz."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("gdnx_") or "pond_water" not in label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                loc = t.transform_location(unreal.Vector(0.0, 0.0, 0.0))
                sc = t.scale3d
                out.append({"x": loc.x, "y": loc.y, "z": loc.z, "rx": sc.x * 50.0, "ry": sc.y * 50.0,
                            "rz": sc.z * 50.0})
    log(f"ponds found (gdnx_ pond water instances): {len(out)}")
    return out


def pond_in_block(block, pd, pad=400.0):
    x0, x1, y0, y1 = OP.block(block)
    return x0 - pad <= pd["x"] <= x1 + pad and y0 - pad <= pd["y"] <= y1 + pad


def pond_life(b, clear, rng, block, pd):
    """Lily pads and stepping stones on one pond, with benches on its deck facing the water and a lamp at each
    deck corner. Everything is checked and claimed; anything in the way is skipped."""
    n0 = sum(COUNT.values())
    wx, wy, rx, ry = pd["x"], pd["y"], pd["rx"], pd["ry"]
    top = pd["z"] + pd["rz"]                  # the water ell's top surface: its centre plus its half height
    float_z = top + 0.5                      # fix 162: lily pads float 0.5 cm proud of the opaque water, not inside it
    f = Frame(b, 0.0, 0.0, 0.0, 0.0)          # a world frame for the flat pieces

    ox = wx + rx * 0.45                       # stepping stones across the water, off the jet
    for k in range(7):
        t = -0.78 + 1.56 * k / 6.0
        x, y = ox, wy + t * ry
        if not clear.is_clear(x - 34.0, x + 34.0, y - 34.0, y + 34.0, top - 2.0, top + 8.0, margin=0.0,
                              what=f"stepping stone {block}"):
            continue
        clear.claim(x - 34.0, x + 34.0, y - 34.0, y + 34.0, top - 2.0, top + 8.0)
        stepping_stone(f, x, y, top + 3.0, 32.0)

    for _ in range(14):                      # lily pads, mostly on the far half from the stones
        ang = rng.uniform(100.0, 260.0)
        rr = rng.uniform(0.30, 0.88)
        x = wx + math.cos(math.radians(ang)) * rx * rr
        y = wy + math.sin(math.radians(ang)) * ry * rr
        r = rng.uniform(14.0, 30.0)
        if not clear.is_clear(x - r, x + r, y - r, y + r, float_z - 1.0, float_z + 34.0, margin=0.0,
                              what=f"lily pad {block}"):
            continue
        clear.claim(x - r, x + r, y - r, y + r, float_z - 1.0, float_z + 34.0)
        flower = rng.choice(("flower_white", "flower_red", "flower_gold")) if rng.random() < 0.35 else None
        lily_pad(f, x, y, float_z, r, flower)

    for lx, ly, yaw in ((-950.0, 0.0, 180.0), (950.0, 0.0, 0.0), (0.0, -760.0, -90.0), (0.0, 760.0, 90.0)):
        x, y = wx + lx, wy + ly               # benches on the deck, facing the water
        z = spot_ok(clear, f, x, y, 100.0, 120.0, 130.0, f"pond bench {block}")
        if z is not None:
            bench(Frame(b, x, y, z, yaw), 0.0, 0.0, 0.0, 0.0)

    for sx in (-1.0, 1.0):                    # a lamp at each deck corner
        for sy in (-1.0, 1.0):
            x, y = wx + sx * 980.0, wy + sy * 780.0
            z = spot_ok(clear, f, x, y, 30.0, 30.0, 470.0, f"pond lamp {block}")
            if z is not None:
                lamp_post(Frame(b, x, y, z, 0.0), 0.0, 0.0, 0.0, h=420.0)
    return sum(COUNT.values()) - n0


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    ponds = find_ponds()
    names = Names(CART_NAMES, NAME_STEMS)
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    blocks = OP.district_blocks("gardens")    # H/I x S1-S6: the Garden District's blocks (outskirts_plan)
    built = 0
    for block in blocks:
        rng = random.Random(OP.seed("gdnl-" + block))
        local = Batch()
        snap = dict(COUNT)
        try:
            n = band_life(local, clear, rng, block, names)
            for pd in ponds:
                if pond_in_block(block, pd):
                    n += pond_life(local, clear, rng, block, pd)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if n:
            batch.merge(local)
            built += 1
        else:
            SKIPPED.append(f"{block} (nothing fitted)")
    batch.flush()
    log(f"blocks dressed: {built}/{len(blocks)}")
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
