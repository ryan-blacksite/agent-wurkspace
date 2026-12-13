"""r3_campus_life: Campus street life, ring 3 north (job 350 of the office swarm).

SWARM.md job table, row 350, word for word:
"| 350 | `r3_campus_life` | Campus street life: quad benches and picnic lawns, bike racks, lit paths, a food-truck
row, outdoor study tables | `cmpl_` | `City/Ring3/Campus/Life` | 192 | open |"

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of places
to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago +
Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that place while
talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ... just add that stuff in
everywhere."

What it builds (label prefix cmpl_, folder City/Ring3/Campus/Life; existing materials and engine shapes only, no new
assets). The Campus is E-G x N8-N9 (ring 3 north, six 90 m blocks), built by r3_campus.py (job 192) and dressed by
hang_campus.py (job 283). This job reads what is there at run time and adds the street-life layer round and
between it, inside the blocks only:
  every block, on the lawn band inside the perimeter walk:
    - lit paths: flush warm-lit pavers set into the walk every few metres (a dark metal frame round a glow inset);
    - path bollards flanking each entrance path, black with a brass band and a warm head;
    - benches: a black cast frame with brushed-steel slats, facing out over the walk;
    - picnic sets: a striped blanket, cushions, a hamper, plates, glasses, a bottle and a low tray table;
    - study tables: a stone top on a black steel frame, four chairs facing it, a brass lamp, books and a cup
      (some under a cream parasol);
    - bike racks: galvanised staple hoops on a base rail;
    - stone planters with clipped shrubs and a ring of flowers.
  one block: a food-truck row: three trucks (cab, box body, wheels, a lit service window with a counter,
    awning, bulbs, a menu board and a lit invented name), bistro seating between them, festoon lights
    between posts and a lit row sign.
  the quad block (found by its cmpx_ quad labels, not guessed): extra benches facing the fountain, picnic
    blankets on the lawns and planters at the corners.

What it does not do:
- It never touches an actor it did not make: at the start it destroys only actors labelled cmpl_* (so a re-run
  gives the same district), and it hides nothing. Removes: nothing.
- It stays inside the campus blocks (outskirts_plan.DISTRICTS_RING3["campus"]): every piece is at most 44 m from
  its block centre, inside the 45 m block line.
- Every piece is checked with one city_clear.Clearance (own prefix cmpl_) before it is placed and claimed after; a
  spot with no land, only water, ground too steep for it or something in the way is skipped and logged.
- It stays off the roads: everything sits in the block band or on the quad lawns, never on a street or crossing,
  and the entrance mouth of each block is kept clear.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights cast
  no shadows. All names are invented.

Run in the live editor (PC session only, after job 192 r3_campus):
    py "Scripts/r3_campus_life.py"
Log: r3_campus_life.txt next to this script.

Photoreal pass (job 452, SWARM.md row 452, same prefix cmpl_, same folder): keeps everything
it places where it places it. Fixes, all logged in the hand-in: festoon wires used a negated
pitch so every span sloped the wrong way (now +atan2, matching amen_campus.py); festoon posts
were built at datum height instead of the ground under them (now a ground-relative sub-frame);
picnic blanket stripes were 0.4 cm thick so Batch dropped every one (now 0.5); the cab side
glass, service-window glass and frame, and the menu board floated 0.5-3 cm off the truck body
(now seated on it); the grille slats sat inside the grille box, invisible (now proud of it).
No moves, nothing hidden, no new pieces.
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

P = "cmpl_"
FOLDER = "City/Ring3/Campus/Life"
THEME = "campus"

# Existing materials only (checked under unreal/Content on this branch), first choice first.
SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
RF = "/Game/City/Rooftops/"
MATS = {
    "stone_white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_Stone"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "MI_SF_Concrete"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold", RB + "M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass", RF + "M_Roof_Glass"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "glow_white": [SG + "M_SGN_GlowWhite", SG + "M_SGN_GlowWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "fabric_cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_ClothA"],
    "fabric_sage": [LX + "M_Lifex_UmbSage", SF + "MI_SF_ClothB"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_ClothC"],
    "fabric_red": [SF + "MI_SF_AwningRed", LX + "M_Lifex_FlowerRed"],
    "table_top": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_shrub_b"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "soil": [LX + "M_Lifex_Soil", PD + "MI_ParkX_Mulch"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
}

TRUCK_NAMES = ["The Copper Ladle", "Ember & Rye", "The Gilded Bun", "Moonlight Noodles", "Salt & Citrus",
               "The Kettle Cart", "Smoke & Honey", "The Paper Cone", "Juniper Fry", "Golden Hour Grill",
               "The Little Ember", "Porch & Pepper"]
ROW_NAMES = ["The Commons Yard", "Kestrel Yard", "The Long Table", "Merrow Market", "Alder Court",
             "The Quad Yard", "Hollis Yard", "The Gathered Table"]
TRUCK_STEMS = ["Alder", "Copper", "Ember", "Juniper", "Marlow", "Nettle", "Saffron", "Vellum", "Quince",
               "Halcyon", "Orchard", "Sable", "Wren", "Cinder", "Fig", "Hazel", "Rook", "Tamarind"]
TRUCK_TAILS = ["Grill", "Cart", "Ladle", "Oven", "Canteen", "Kitchen"]
ACCENTS = ["fabric_navy", "fabric_sage", "fabric_red"]
AWNINGS = ["fabric_red", "fabric_cream", "fabric_sage"]

# Campus blocks are E-G x N8-N9; r3_campus.py's geometry inside a block (read from that script, not guessed):
HALF = 4500.0          # half a 90 m block
PAVE = 4497.0          # its perimeter walk's outer edge (3 cm inside the block line)
WALK_IN = 4197.0       # the walk's inner edge (the walk is 3 m wide)
BAND_IN = 2600.0       # the lawn band's inner edge: the core buildings live inside this
R_WALK = (WALK_IN + PAVE) / 2.0   # middle of the walk: flush path lights (4347)
R_RACK = 3780.0        # just inside r3_campus's street-tree line (trees from 3857)
R_PLANT = 3620.0
R_BENCH = 3500.0
R_TRUCK = 3520.0       # the food-truck row's centre line
R_PICNIC = 3400.0
R_TABLE = 3430.0
KEEP_MOUTH = 1100.0    # the entrance mouth of each block stays clear
WATER_TOL = 5.0       # ground this close to the bay's water height is water, not land
MAX_LIGHTS = 40

# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}   # keeps every text and light actor's label unique
M = {}            # material key -> loaded existing material (load_materials)
_capped = [False]  # the light cap was reported
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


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
    """Invented truck names that never run dry and never repeat (seeded, so a re-run names the same)."""

    def __init__(self, pool, stems, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(TRUCK_TAILS)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free truck name")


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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "glass")   # keys that never cast shadows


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
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above the frame) unless *c."""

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
    """Top z of the land at x, y: clear.ground, but None over water."""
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


def probe(clear, f, lx, ly, hx, hy, h, what, tol=25.0, sink=1.0, yaw=0.0):
    """Ground z at a local spot when the ground under the footprint is flat enough (tol) and the box is clear;
    nothing is claimed. Logs why it was skipped."""
    wx, wy = f.world(lx, ly)
    zs = []
    for ox, oy in ((-hx, -hy), (hx, -hy), (-hx, hy), (hx, hy), (0.0, 0.0)):
        z = land(clear, *f.world(lx + ox, ly + oy))
        if z is None:
            log(f"skip {what}: no ground")
            return None
        zs.append(z)
    if max(zs) - min(zs) > tol:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm")
        return None
    z = max(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw + yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - sink, z + h, margin=10.0, what=what):
        return None
    return z


def spot(clear, f, lx, ly, hx, hy, h, what, tol=25.0, sink=1.0, yaw=0.0):
    """probe(), then claim the box; returns the ground z or None."""
    z = probe(clear, f, lx, ly, hx, hy, h, what, tol, sink, yaw)
    if z is None:
        return None
    wx, wy = f.world(lx, ly)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw + yaw)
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


def actor_points(a):
    """World positions of an actor's pieces: every ISM instance (ISM actors sit at the origin), or the actor
    itself for a plain actor."""
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    if not comps:
        yield a.get_actor_location()
        return
    for c in comps:
        for i in range(c.get_instance_count()):
            yield c.get_instance_transform(i, True).transform_location(unreal.Vector(0.0, 0.0, 0.0))


def find_quad(blocks):
    """The block holding r3_campus's quad, from its cmpx_ quad labels (never guessed); None if not found."""
    counts = {b: 0 for b in blocks}
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("cmpx_") or "quad_" not in label:
            continue
        for loc in actor_points(a):
            for b in blocks:
                x0, x1, y0, y1 = OP.block(b)
                if x0 <= loc.x <= x1 and y0 <= loc.y <= y1:
                    counts[b] += 1
                    break
    best = max(counts, key=lambda k: counts[k])
    return best if counts[best] else None


# ------------------------------------------------------------------ shared small parts
def chair(f):
    """A cafe chair facing local +x: a seat, a back and four legs."""
    f.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 44.0, 44.0)
    f.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
    for dx in (-17.0, 17.0):
        for dy in (-17.0, 17.0):
            f.box("chair_leg", "black", dx, dy, -2.0, 44.0, 2.5, 2.5)
    bump("chairs")


def bench(f, lx, ly, z0, yaw):
    """A modern campus bench, 1.8 m: a cast black frame, brushed-steel seat and back slats, arms. Faces -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):                        # seat slats
        bf.box("bench_seat", "white_metal", -19.0 + k * 15.0, 0.0, 42.0, 45.5, 12.0, 172.0)
    for k in range(2):                       # back slats, leaning back a touch
        bf.box("bench_back", "white_metal", 24.0 + k * 3.0, 0.0, 58.0 + k * 17.0, 64.0 + k * 17.0, 3.0, 172.0,
               pitch=-6.0)
    for sy in (-78.0, 78.0):                  # cast ends: feet 2 cm into the ground, legs, arms
        bf.box("bench_leg", "black", -16.0, sy, -2.0, 44.0, 5.0, 5.0)
        bf.box("bench_leg", "black", 26.0, sy, -2.0, 84.0, 5.0, 5.0)
        bf.box("bench_rail", "black", 4.0, sy, 41.0, 45.0, 48.0, 4.0)
        bf.box("bench_arm", "black", 2.0, sy, 45.0, 49.0, 44.0, 5.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, chairs=2):
    """A round cafe table with bistro chairs facing it."""
    f.cyl("bis_top", "table_top", lx, ly, z0 + 70.0, z0 + 73.0, 32.0)
    f.cyl("bis_stem", "black", lx, ly, z0 - 2.0, z0 + 70.0, 2.8)
    f.cyl("bis_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 20.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-15.0, 15.0)
        cf = f.sub(*rel(lx, ly, a, 55.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        chair(cf)
    bump("bistro tables")


def parasol(f, lx, ly, z0, h=240.0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + h, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        # each panel a hair above the last: four coplanar panels flicker where they meet at the centre
        f.boxc("par_panel", mk, cx, cy, h - 8.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + h, z0 + h + 14.0, 3.0)
    bump("parasols")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_plinth", "granite", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)     # on the lip, so it shows
    f.ell("pl_shrub", "box_leaf", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")), x, y,
              z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def bench_spot(b, clear, f, u, what):
    z = spot(clear, f, R_BENCH, u, 30.0, 100.0, 130.0, what)
    if z is not None:
        bench(f, R_BENCH, u, z, yaw=180.0)   # faces out over the walk
    return z is not None


def block_life(b, clear, rng, block, is_quad=False):
    """One block's band: flush path lights round the walk, bollards at the entrance path, and a rhythm of
    benches, picnic sets, study tables, bike racks and planters on the lawn band."""
    n0 = sum(COUNT.values())
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    kinds = (["bench", "planter", "bench", "rack"] if is_quad
             else ["bench", "picnic", "planter", "table", "bench", "rack"])
    for k in range(4):
        f = Frame(b, cx, cy, 0.0, fy + k * 90.0)
        front = (k == 0)
        u = -HALF + 700.0
        while u < HALF - 600.0:               # flush lights set into the perimeter walk
            if abs(u) >= (900.0 if front else 400.0):
                z = spot(clear, f, R_WALK, u, 16.0, 16.0, 2.0, f"walk light {block}", sink=0.5)
                if z is not None:
                    walk_light(f, R_WALK, u, z)
            u += 1800.0
        for i, u in enumerate([-3200.0, -1100.0, 1000.0, 3100.0]):
            uu = u + rng.uniform(-260.0, 260.0)
            if front and abs(uu) < KEEP_MOUTH:
                continue
            kind = kinds[(i + k * 2) % len(kinds)]
            if kind == "bench":
                bench_spot(b, clear, f, uu, f"bench {block}")
            elif kind == "picnic":
                pyaw = 90.0 * (k % 2)
                z = spot(clear, f, R_PICNIC, uu, 120.0, 150.0, 45.0, f"picnic {block}", tol=18.0, yaw=pyaw)
                if z is not None:
                    picnic(f, rng, R_PICNIC, uu, z, yaw=pyaw)
            elif kind == "table":
                z = spot(clear, f, R_TABLE, uu, 140.0, 160.0, 330.0, f"study table {block}", tol=18.0)
                if z is not None:
                    study_table(f, R_TABLE, uu, z, yaw=0.0, umbrella=(i % 2 == 0))
            elif kind == "rack":
                z = spot(clear, f, R_RACK, uu, 40.0, 170.0, 90.0, f"bike rack {block}")
                if z is not None:
                    bike_rack(f, R_RACK, uu, z, yaw=0.0, n=5)
            else:
                z = spot(clear, f, R_PLANT, uu, 50.0, 50.0, 170.0, f"planter {block}")
                if z is not None:
                    planter(f, rng, R_PLANT, uu, z)
        if front:                            # bollards flanking the entrance path
            for sy in (-1.0, 1.0):
                for rr in (2800.0, 3400.0, 4000.0):
                    z = spot(clear, f, rr, sy * 520.0, 14.0, 14.0, 95.0, f"bollard {block}")
                    if z is not None:
                        bollard(f, rr, sy * 520.0, z)
    return sum(COUNT.values()) - n0


def quad_life(b, clear, rng, block):
    """The quad block: more benches facing the fountain, picnic blankets on the lawns, planters at the corners."""
    n0 = sum(COUNT.values())
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)          # the quad's own axes: spots are local, built pieces go to world
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 1700.0, 0.0)
        z = spot(clear, f, x, y, 30.0, 100.0, 130.0, "quad bench")
        if z is not None:
            # the bench faces its own -x; frame yaw f.yaw + a makes it face the fountain (that direction + 180)
            bench(Frame(b, *f.world(x, y), z, fy + a), 0.0, 0.0, 0.0, yaw=0.0)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            for i in range(2):
                x = qx * rng.uniform(1500.0, 3000.0)
                y = qy * rng.uniform(1500.0, 3000.0)
                pyaw = rng.uniform(-30.0, 30.0)
                z = spot(clear, f, x, y, 120.0, 150.0, 45.0, "quad picnic", tol=18.0, yaw=pyaw)
                if z is not None:
                    picnic(f, rng, x, y, z, yaw=pyaw)
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 3450.0, 0.0)
        z = spot(clear, f, x, y, 50.0, 50.0, 170.0, "quad planter")
        if z is not None:
            planter(f, rng, x, y, z)
    for k in range(4):                       # bollards where the crossing paths reach the walk
        for sgn in (-1.0, 1.0):
            x, y = rel(0.0, 0.0, k * 90.0, 4000.0, sgn * 520.0)
            z = spot(clear, f, x, y, 14.0, 14.0, 95.0, "quad bollard")
            if z is not None:
                bollard(f, x, y, z)
    return sum(COUNT.values()) - n0


def picnic(f, rng, lx, ly, z0, yaw):
    """A picnic set on the lawn: a striped blanket, cushions, a hamper, plates, glasses, a bottle and a tray table."""
    pf = f.sub(lx, ly, yaw, z0)
    W, D = 200.0, 260.0
    pf.box("pic_under", "fabric_red", 0.0, 0.0, 0.1, 0.6, W + 12.0, D + 12.0)   # red border under the blanket
    pf.box("pic_blanket", "fabric_cream", 0.0, 0.0, 0.2, 1.2, W, D)
    for i in range(4):                       # red stripes across the blanket (0.5 thick: Batch drops under 0.5)
        pf.box("pic_stripe", "fabric_red", 0.0, -D / 2.0 + 30.0 + i * 62.0, 1.15, 1.65, W - 6.0, 12.0)
    for i in range(3):                      # and along it
        pf.box("pic_stripe", "fabric_red", -W / 2.0 + 34.0 + i * 66.0, 0.0, 1.15, 1.65, 10.0, D - 6.0)
    for mk in rng.sample(("fabric_sage", "fabric_navy", "fabric_red"), 3):
        x, y = -60.0, -80.0 + ("fabric_sage", "fabric_navy", "fabric_red").index(mk) * 60.0
        pf.ell("pic_cushion", mk, x, y, 7.0, 20.0, 20.0, 6.0)
        pf.box("pic_cushion_base", mk, x, y, 1.0, 4.0, 34.0, 34.0)
    hx, hy = -56.0, 84.0
    pf.box("pic_hamper", "fabric_cream", hx, hy, 1.0, 24.0, 40.0, 30.0)
    pf.box("pic_hamper_rim", "black", hx, hy, 24.0, 26.0, 42.0, 32.0)
    pf.box("pic_hamper_strap", "brass", hx, hy, 26.0, 33.0, 3.0, 9.0)
    for i in range(2):
        px, py = 30.0, -70.0 + i * 80.0
        pf.cyl("pic_plate", "stone_white", px, py, 1.0, 2.4, 13.0)
        pf.cyl("pic_glass", "glass", px + 16.0, py + 10.0, 1.0, 10.0, 3.4)
    pf.cyl("pic_bottle", "bottle", 66.0, -30.0, 1.0, 20.0, 3.8)
    pf.cyl("pic_bottle_neck", "bottle", 66.0, -30.0, 20.0, 27.0, 1.6)
    pf.cyl("pic_bottle_cap", "brass", 66.0, -30.0, 27.0, 29.0, 1.9)
    tx, ty = 66.0, 60.0
    pf.cyl("pic_tray_top", "granite", tx, ty, 30.0, 33.0, 24.0)
    pf.cyl("pic_tray_stem", "black", tx, ty, 1.0, 30.0, 2.5)
    pf.cyl("pic_tray_foot", "black", tx, ty, 1.0, 3.5, 14.0)
    pf.box("pic_board", "table_top", tx, ty, 33.0, 35.0, 26.0, 14.0)
    bump("picnics")


def study_table(f, lx, ly, z0, yaw, umbrella=False):
    """An outdoor study table: a stone top on a black steel frame, four chairs facing it, a lamp or parasol,
    books and a cup."""
    tf = f.sub(lx, ly, yaw, z0)
    W, D, H = 220.0, 100.0, 74.0
    tf.box("study_top", "table_top", 0.0, 0.0, H, H + 4.0, W, D)
    tf.box("study_edge", "dark_metal", 0.0, 0.0, H - 3.0, H, W + 4.0, D + 4.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("study_leg", "black", sx * (W / 2.0 - 12.0), sy * (D / 2.0 - 10.0), -2.0, H - 3.0, 5.0, 5.0)
        tf.box("study_brace", "black", sx * (W / 2.0 - 12.0), 0.0, 18.0, 22.0, 4.0, D - 16.0)
    tf.box("study_stretcher", "black", 0.0, 0.0, 18.0, 22.0, W - 24.0, 4.0)
    for i in range(2):                        # two chairs each long side, facing the table
        for sy in (-1.0, 1.0):
            u = -70.0 + i * 140.0
            cf = tf.sub(u, sy * (D / 2.0 + 36.0), -90.0 if sy > 0 else 90.0)
            chair(cf)
    if umbrella:
        tf.cyl("study_umb_pole", "black", 0.0, 0.0, H + 4.0, H + 230.0, 2.2)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 66.0, 0.0)
            tf.boxc("study_umb_panel", "fabric_cream", cx, cy, H + 218.0 + k * 0.12, 140.0, 190.0, 2.0,
                    yaw=a, pitch=-12.0)   # a hair apart at the centre: no coplanar flicker
        tf.cyl("study_umb_finial", "brass", 0.0, 0.0, H + 230.0, H + 242.0, 3.0)
    else:
        tf.cyl("study_lamp_base", "brass", -78.0, 0.0, H + 4.0, H + 9.0, 8.0)
        tf.cyl("study_lamp_stem", "brass", -78.0, 0.0, H + 9.0, H + 46.0, 2.0)
        tf.cyl("study_lamp_shade", "glow_warm", -78.0, 0.0, H + 42.0, H + 58.0, 11.0)
        tf.light("study_lamp", -78.0, 0.0, H + 56.0, 90.0, 420.0, (255, 214, 160))
    tf.box("study_book", "fabric_red", 42.0, 22.0, H + 4.0, H + 7.5, 26.0, 18.0)
    tf.box("study_book2", "fabric_navy", 42.0, 22.0, H + 7.5, H + 10.5, 24.0, 16.0, yaw=6.0)
    tf.box("study_book3", "fabric_cream", 8.0, -24.0, H + 4.0, H + 6.5, 20.0, 15.0, yaw=-8.0)
    tf.cyl("study_cup", "stone_white", 66.0, -26.0, H + 4.0, H + 13.0, 4.2)
    tf.cyl("study_cup_rim", "black", 66.0, -26.0, H + 13.0, H + 14.0, 4.4)
    bump("study tables")


def bike_rack(f, lx, ly, z0, yaw, n=5):
    """A galvanised staple rack: a base rail and n U hoops (two posts and a rounded top)."""
    rf = f.sub(lx, ly, yaw, z0)
    L = n * 62.0
    rf.box("rack_foot", "steel", 0.0, 0.0, -2.0, 2.0, 10.0, L + 14.0)
    rf.rod("rack_rail", "steel", 0.0, 0.0, 7.0, L + 10.0, 2.8, roll=90.0)
    for i in range(n):
        y = -L / 2.0 + 31.0 + i * 62.0
        for sx in (-1.0, 1.0):
            rf.cyl("rack_post", "steel", sx * 28.0, y, -2.0, 72.0, 2.2)
            rf.ell("rack_corner", "steel", sx * 28.0, y, 73.0, 3.0, 3.0, 3.0)
        rf.rod("rack_top", "steel", 0.0, y, 73.0, 56.0, 2.2, roll=90.0)
    bump("bike racks")


def bollard(f, lx, ly, z0):
    """A slim black path bollard: base plate, pole, brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)   # 0.5 into the band, no coplanar faces
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)         # 0.5 over the glass
    bump("bollards")


def walk_light(f, lx, ly, z0):
    """A flush lit paver in the walk: a dark metal frame round a warm glow inset, 1.4 cm proud."""
    for sx in (-1.0, 1.0):
        f.box("wl_frame", "dark_metal", lx + sx * 13.0, ly, z0 + 0.2, z0 + 1.4, 5.0, 30.0)
    for sy in (-1.0, 1.0):
        f.box("wl_frame", "dark_metal", lx, ly + sy * 13.0, z0 + 0.2, z0 + 1.4, 21.0, 5.0)   # butts the side rails
    f.box("wl_glow", "glow_warm", lx, ly, z0 + 0.2, z0 + 1.2, 22.0, 22.0)
    bump("walk lights")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (hangs above head height; no clearance needed)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 2.0, p[2] + 1.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def festoon_post(b, clear, f, lx, ly, h=400.0):
    """A slim black festoon post at a local spot; its top (x, y, z) or None."""
    z = spot(clear, f, lx, ly, 16.0, 16.0, h, "festoon post")
    if z is None:
        return None
    pf = f.sub(lx, ly, 0.0, z)   # the frame carries oz 0, so build in a sub-frame at the ground, not at datum
    pf.cyl("fest_post", "black", 0.0, 0.0, -2.0, h, 3.5)
    pf.cyl("fest_cap", "brass", 0.0, 0.0, h - 4.0, h + 2.0, 5.0)
    pf.ell("fest_finial", "brass", 0.0, 0.0, h + 8.0, 4.0, 4.0, 6.0)
    bump("festoon posts")
    wx, wy = f.world(lx, ly)
    return wx, wy, z + h


# ------------------------------------------------------------------ the food truck
def food_truck(f, lx, ly, z0, name, accent, awning):
    """A food truck: cab, box body, wheels, a lit service window with a counter, an awning with bulbs,
    a menu board, roof vents and a lit name sign. Its service side faces local -x."""
    tf = f.sub(lx, ly, 0.0, z0)
    W = 230.0
    hx = W / 2.0
    for wy in (-190.0, 205.0):                # wheels, axis along x
        for wx in (-hx + 12.0, hx - 12.0):
            tf.rod("trk_tyre", "black", wx, wy, 34.0, 24.0, 34.0, pitch=90.0)
            tf.rod("trk_hub", "steel", wx + (14.0 if wx > 0 else -14.0), wy, 34.0, 6.0, 15.0, pitch=90.0)
    tf.box("trk_chassis", "dark_metal", 0.0, -20.0, 40.0, 58.0, W - 26.0, 570.0)
    tf.box("trk_body", "stone_white", 0.0, -75.0, 58.0, 282.0, W, 450.0)
    tf.box("trk_roof", "white_metal", 0.0, -75.0, 282.0, 294.0, W - 8.0, 442.0)
    tf.box("trk_skirt", "dark_metal", 0.0, -75.0, 58.0, 86.0, W + 4.0, 446.0)
    tf.box("trk_band", accent, 0.0, -75.0, 90.0, 116.0, W + 4.0, 446.0)
    tf.box("trk_cab", "stone_white", 0.0, 225.0, 58.0, 196.0, W - 20.0, 150.0)
    tf.box("trk_cab_roof", "white_metal", 0.0, 225.0, 196.0, 206.0, W - 26.0, 142.0)
    tf.box("trk_hood", "stone_white", 0.0, 292.0, 58.0, 92.0, W - 20.0, 24.0)
    tf.boxc("trk_windshield", "glass", 0.0, 301.0, 160.0, W - 40.0, 3.0, 62.0, pitch=-12.0)
    for sx in (-1.0, 1.0):
        tf.boxc("trk_cab_win", "glass", sx * (hx - 10.5), 228.0, 152.0, 2.0, 74.0, 52.0)
    tf.box("trk_bumper", "dark_metal", 0.0, 303.0, 46.0, 66.0, W - 8.0, 10.0)
    tf.box("trk_grille", "black", 0.0, 301.0, 70.0, 88.0, 90.0, 5.0)
    for k in range(3):
        tf.box("trk_grille_slat", "steel", 0.0, 303.0, 72.0 + k * 5.0, 75.0 + k * 5.0, 86.0, 2.0)
    for sx in (-1.0, 1.0):
        tf.box("trk_headlight", "glow_white", sx * 72.0, 301.5, 74.0, 86.0, 22.0, 3.0)
    # the service window, counter and interior
    sy0, sy1 = -250.0, -30.0
    tf.box("trk_win", "glow_warm", -hx - 0.5, (sy0 + sy1) / 2.0, 148.0, 236.0, 2.0, sy1 - sy0)
    tf.box("trk_win_head", "black", -hx - 1.5, (sy0 + sy1) / 2.0, 236.0, 244.0, 4.0, sy1 - sy0 + 14.0)
    tf.box("trk_win_sill", "black", -hx - 1.5, (sy0 + sy1) / 2.0, 140.0, 148.0, 4.0, sy1 - sy0 + 14.0)
    for sy in (sy0 - 4.0, sy1 + 4.0):
        tf.box("trk_win_jamb", "black", -hx - 1.5, sy, 148.0, 236.0, 4.0, 8.0)   # butts the sill and head
    for sy in (-180.0, -106.0):
        tf.box("trk_win_mull", "black", -hx - 1.5, sy, 148.0, 236.0, 3.0, 5.0)
    tf.box("trk_counter", "steel", -hx - 14.0, (sy0 + sy1) / 2.0, 140.0, 147.0, 30.0, sy1 - sy0 + 20.0)
    for i in range(6):                        # bottles standing on the counter, in front of the lit window
        sy = sy0 + 22.0 + i * 33.0
        tf.cyl("trk_bottle", "bottle", -hx - 20.0, sy, 147.0, 171.0, 4.5)
    # awning, bulbs and the striped valance
    n = 6
    for i in range(n):
        sy = sy0 + (i + 0.5) * (sy1 - sy0) / n
        mk = awning if i % 2 == 0 else "fabric_cream"
        tf.boxc("trk_awning", mk, -hx - 56.0, sy, 246.0, 112.0, (sy1 - sy0) / n, 2.0, pitch=10.0)
    tf.box("trk_valance", awning, -hx - 112.0, (sy0 + sy1) / 2.0, 228.0, 236.0, 2.0, sy1 - sy0)
    for i in range(7):
        sy = sy0 + 16.0 + i * (sy1 - sy0 - 32.0) / 6.0
        tf.ell("trk_bulb", "bulb_warm", -hx - 104.0, sy, 228.0, 3.0, 3.0, 4.0)
    # menu board on the body, beside the window
    tf.box("trk_menu", "black", -hx - 2.0, 55.0, 150.0, 226.0, 4.0, 70.0)
    for i in range(4):
        tf.box("trk_menu_line", "glow_white", -hx - 4.5, 55.0, 196.0 - i * 14.0, 199.0 - i * 14.0, 1.0, 46.0)
    # roof plant and the lit name sign
    tf.box("trk_vent", "steel", 40.0, 40.0, 294.0, 316.0, 40.0, 40.0)
    tf.box("trk_vent", "steel", 40.0, -20.0, 294.0, 310.0, 36.0, 36.0)
    tf.box("trk_ac", "steel", 20.0, 100.0, 294.0, 322.0, 70.0, 54.0)
    tf.box("trk_sign_frame", "black", -40.0, -160.0, 294.0, 330.0, 6.0, 200.0)
    tf.box("trk_sign_face", "glow_warm", -43.5, -160.0, 298.0, 326.0, 1.0, 190.0)
    tf.text("trk_name", name, -46.0, -160.0, 312.0, 13.0, (70, 42, 16), yaw=180.0)
    # stools at the counter, an A-frame menu on the ground, a warm light
    for sy in (-190.0, -110.0):
        tf.cyl("trk_stool", "steel", -hx - 60.0, sy, 60.0, 64.0, 15.0)
        tf.cyl("trk_stool_stem", "black", -hx - 60.0, sy, -2.0, 60.0, 3.0)
        tf.cyl("trk_stool_foot", "black", -hx - 60.0, sy, -2.0, 1.0, 11.0)
    af = tf.sub(-hx - 170.0, 80.0)
    for sx in (-1.0, 1.0):
        af.boxc("trk_aframe", "black", sx * 7.0, 0.0, 45.0, 3.0, 50.0, 88.0, pitch=sx * 10.0)
    af.box("trk_aframe_face", "glow_white", -9.0, 0.0, 12.0, 78.0, 1.0, 40.0)
    tf.light("trk_light", -hx - 90.0, -140.0, 250.0, 220.0, 650.0, (255, 200, 140))
    bump("food trucks")


def row_sign(b, clear, f, u, name):
    """A lit pylon sign at the end of the truck row: two posts and a glow-faced board."""
    z = spot(clear, f, 3300.0, u, 20.0, 140.0, 280.0, "truck row sign")
    if z is None:
        return
    sf = Frame(b, *f.world(3300.0, u), z, f.yaw)
    for sy in (-110.0, 110.0):
        sf.box("rs_post", "black", 0.0, sy, -2.0, 209.0, 8.0, 8.0)
    sf.box("rs_board", "black", 0.0, 0.0, 208.0, 262.0, 8.0, 250.0)
    sf.box("rs_face", "glow_warm", 4.5, 0.0, 214.0, 256.0, 1.0, 238.0)
    sf.text("rs_name", name, 6.5, 0.0, 235.0, 14.0, (60, 38, 14), yaw=0.0)   # faces out over the walk


def truck_row(b, clear, rng, block, names, yards):
    """Three food trucks in a row along one free side of a block, with seating between them, festoon lights
    over the row and a lit name. Returns True when the row was built."""
    n0 = sum(COUNT.values())
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    for k in (1, 3, 2, 0):
        sf = Frame(b, cx, cy, 0.0, fy + k * 90.0)
        us = (-2200.0, 0.0, 2200.0)
        if any(probe(clear, sf, R_TRUCK, u, 320.0, 330.0, 340.0, f"food truck {block}") is None for u in us):
            continue
        for i, u in enumerate(us):
            z = spot(clear, sf, R_TRUCK, u, 320.0, 330.0, 340.0, f"food truck {block}")
            if z is None:
                continue
            food_truck(Frame(b, *sf.world(R_TRUCK, u), z, sf.yaw), 0.0, 0.0, 0.0, names.pop(),
                       ACCENTS[i % len(ACCENTS)], AWNINGS[i % len(AWNINGS)])
        for gap in (-1100.0, 1100.0):          # bistro seating in the gaps between the trucks
            for du in (-160.0, 160.0):
                z = spot(clear, sf, R_TRUCK - 60.0, gap + du, 110.0, 110.0, 80.0, f"truck table {block}")
                if z is not None:
                    bistro_set(Frame(b, *sf.world(R_TRUCK - 60.0, gap + du), z, sf.yaw), rng, 0.0, 0.0, 0.0)
        posts = []
        for u in (-3400.0, 3400.0):            # two posts, one long string over the whole row
            p = festoon_post(b, clear, sf, 3240.0, u, h=460.0)
            if p is not None:
                posts.append(p)
        if len(posts) == 2:
            festoon(b, posts[0][0], posts[0][1], posts[0][2], posts[1][0], posts[1][1], posts[1][2], sag=70.0)
        row_sign(b, clear, sf, -3900.0, yards.pop())
        return sum(COUNT.values()) > n0
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = OP.district_blocks("campus")
    if not blocks:
        log("no campus blocks in the plan: nothing to build")
        return
    log(f"campus blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names(TRUCK_NAMES, TRUCK_STEMS, "cmpl-truck")
    yards = Names(ROW_NAMES, TRUCK_STEMS, "cmpl-yard")
    quad = find_quad(blocks)
    log(f"quad block: {quad}" if quad else "quad block: not found (no cmpx_ quad labels): no quad extras")

    row_done = False
    for block in sorted(blocks, key=OP.seed):     # the truck row first, so it gets the room it needs
        if block == quad:
            continue
        rng = random.Random(OP.seed("cmpl-truck-" + block))
        local = Batch()
        snap = dict(COUNT)
        try:
            if truck_row(local, clear, rng, block, names, yards):
                batch.merge(local)
                row_done = True
                log(f"food-truck row: {block}")
                break
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"food-truck row FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
    if not row_done:
        log("food-truck row: no block had room for three trucks")

    dressed = 0
    for block in sorted(blocks, key=OP.seed):
        rng = random.Random(OP.seed("cmpl-" + block))
        local = Batch()
        snap = dict(COUNT)
        try:
            n = block_life(local, clear, rng, block, is_quad=(block == quad))
            if block == quad:
                n += quad_life(local, clear, rng, block)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if n:
            batch.merge(local)
            dressed += 1
        else:
            SKIPPED.append(f"{block} (nothing fitted)")
    batch.flush()
    log(f"blocks dressed: {dressed}/{len(blocks)}")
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
