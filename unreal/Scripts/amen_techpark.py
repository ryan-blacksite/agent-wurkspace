"""amen_techpark: Tech Park apartment amenities (job 367 of the office swarm).

SWARM.md job table, row 367, word for word:
"Apartment amenities (add-only): Tech Park apartments: sky gardens and rooftop infinity pools on the towers,
a resident wave pool with a beach"
Label prefix amtpx_, folder City/Amenities/TechPark, needs 116 (r2_techpark, PC run order).

Ryan's apartment rule (Dec 13, top of SWARM.md): "Apartments can't be normal apartments... they have to be
fucking awesome to explore and have absurd amenities like lagunas/wave pools with beaches and water parks (that
the user can actually go on). all the ridiculous amenities of the top societies in the world. And everything
beautiful! LFG"
Same add-only rule: keep every built Tech Park building and add the amenities on top of them.

Apartment-amenity rules (SWARM.md 290-299, Dec 13) as they apply here:
- Additions only. Destroy only amtpx_ first. Never destroy, move, hide or re-material another job's actors.
  Removes: nothing. Hide list: nothing.
- Water that reads as water: the city's water material (M_PLZ_Water, else M_Bay_Water), tiled inner pool faces,
  stone coping strips round an open basin (never water buried in a solid deck), a sand beach sloping into the
  water, wet-edge darkening. Ground basins are built as perimeter strips with an open shaft (see fix 264).
- Rooftop pools only on flat free roofs at least 15 m x 15 m, found the way city_rooftops.py finds roofs, 4 m
  from rooftop plant, cranes, helipads and hatches, never on Ryan's tower (the scan only covers the Tech Park
  blocks, far west of the protected tower rectangle, and the clearance check blocks that rectangle anyway).
- No people, no real brands, no browns: whites, light greys, glass, brushed and black metal, brass trim; colour
  only in fabrics, bottles, flowers, the pool water and the sand.
- Rides (for job 290): this job builds no slides and no lazy rivers (the wave pool is not a ride), so it writes
  no unreal/Content/Rides/*.json and spawns no WurkRide actors.

What it builds (label prefix amtpx_, folder City/Amenities/TechPark; engine shapes and existing materials only,
no new assets). All on district_plan.theme_blocks("techpark") (outskirts_plan "techpark": H-I x N1-N5):
  1. a resident wave pool (the largest clear ground first, tried at three sizes down to 30 x 24 m): a stone deck
     ring built as perimeter strips round an open rectangular basin (basin floor, walls and coping, never a solid
     slab under the water), a sand beach sloping into the water at one end, visible submerged steps, a swim-up
     bar with stools standing in the water, four curtained cabanas with day beds, loungers under umbrellas,
     palms with uplights, a fire-pit lounge, a lifeguard stand, string lights over the water, and a lit entrance
     totem.
  2. up to four rooftop venues on r2_techpark's own roof slabs (the glass-wing slab "wing_roof" and the lab-block
     slab "lab_roof", actor labels tchx_wing_roof_roof_* / tchx_lab_roof_roof_): alternating rooftop infinity
     pools (a raised pool with tiled inner faces, a glass infinity edge on the view side, entry steps, loungers,
     umbrellas, cabanas, a drinks counter with a lit back-bar, string lights, a lit name sign, palms in
     planters) and sky gardens (a pergola lounge, a fire-pit cluster, cafe tables, planted rows, a bench, string
     lights, a lit name sign). One venue per connected flat roof plane; a venue is only built when a dense trace
     grid over the whole venue lands on that one slab at one height and the 4 m clearance check passes.
A place whose spot cannot be found is logged and skipped; a district with no room ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amtpx_, and nothing else.
- Every footprint passes Clearance.is_clear(...) before placement (footprint, plinth rim and full height, at the
  place's real yaw) and is claimed after. Ground comes from Clearance.ground(). Roof points come from downward
  traces that look past HLOD stand-ins and hidden actors.
- Every ground place sits on a stone plinth from under the lowest ground of its footprint and rim to a base above
  the highest (pool basins are built with an open shaft over the basin, so the floor, walls and water show), so
  nothing floats or sinks. Roof decks sit 0.5 cm above the roof slab they touch; no two new surfaces share a
  height over the same ground.
- Every piece stays inside its block, at least 12 m inside the block line, so streets, sidewalks, crossings,
  doors and the tram line are never touched. Roof venues only land on district (tchx_) roofs.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast no
  shadows (at most 40 point lights for the whole job). No people, no real brands, no browns.
- A place whose builder fails is logged with its traceback and its queued pieces are dropped.

Run in the live editor (PC session only, after job 116 in the PC order):
    py "Scripts/amen_techpark.py"
Log: amen_techpark.txt next to this script.
Model: Muse Spark 1.3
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

P = "amtpx_"
FOLDER = "City/Amenities/TechPark"
THEME = "techpark"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/). A key with no loadable
# path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "basin_wall": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin_floor": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "coping": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "tile": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_StoneLight"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "leaf": ["/Game/City/Plazas/M_PLZ_LeafA", LX + "M_Lifex_LeafA"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/City/Plazas/M_PLZ_Shrub"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/City/Plazas/M_PLZ_Trunk"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FruitRed"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "pool_water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "sand": ["/Game/Bay/M_Bay_Sand"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
}

SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal")
WAVE_NAMES = ["Helix Cove Club", "The Circuit Lagoon", "Quanta Shores"]
POOL_NAMES = ["CIRCUIT POOL", "VECTOR POOL DECK", "QUANTA SKY POOL", "HELIX POOL"]
SKY_NAMES = ["MERIDIAN SKY GARDEN", "TESSELLATE GARDEN", "THE OVERLOOK GARDEN"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}              # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalks clear)

# r2_techpark roof slabs, by their ISM actor labels (hang_techpark.py's ROOF_LABELS, same construction).
ROOF_LABELS = ("tchx_wing_roof_roof_", "tchx_lab_roof_roof_")
ROOF_STEP = 600.0      # roof scan lattice (6 m)
FLAT_TOL = 60.0        # neighbours count as the same roof within this (cm)
FLAT_R = 320.0         # neighbour sampling radius for the flat test
FLAT_NEED = 6          # of the 8 neighbours
MARGIN = 400.0         # keep 4 m clear of rooftop plant, stair cores, exhausts and parapets
ROOF_MIN_UP = 1500.0   # a roof must be at least 15 m above its block's street ground
MAX_ROOFS = 4          # at most four rooftop venues (the pool/sky alternation below)
MAX_LIGHTS = 40        # shadowless point lights, budget for the whole job
SEED = 36731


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


# ------------------------------------------------------------------ transforms and instancing (the district kit)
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


NO_SHADOW = ("bulb", "fire", "uplight", "soffit_glow", "pool_water")  # material keys that never cast shadows

LIGHTS = [0]


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        skipped = 0
        for li in self.lights:
            if not light_now(*li):
                skipped += 1
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights) - skipped} lights made ({skipped} over budget or failed)")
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
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return False
    try:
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
        LIGHTS[0] += 1
        bump("lights")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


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


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth rim stand on ground
    that varies by no more than slope and nothing is in the way up to h above the base. None (logged) if none of
    the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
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
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def basin_plinth(f, s, bcx, bcy, bhx, bhy):
    """A plinth like plinth(), but body and cap are four boxes round a shaft left open over the basin's outer faces
    (centre bcx, bcy; half sizes bhx, bhy, drawn inside the basin walls), so the basin floor, walls and water show
    instead of being buried in stone (see fix 264)."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    zb = s["mn"] - PLINTH_BELOW - s["base"]
    for w2, d2, z0, z1, label, mk in ((w, d, zb, -6.0, "plinth", "plinth"),
                                      (w + 8.0, d + 8.0, -6.0, 0.5, "plinth_cap", "plinth_cap")):
        f.box(label, mk, 0.0, (-d2 / 2.0 + bcy - bhy) / 2.0, z0, z1, w2, (bcy - bhy) - (-d2 / 2.0))
        f.box(label, mk, 0.0, (bcy + bhy + d2 / 2.0) / 2.0, z0, z1, w2, (d2 / 2.0) - (bcy + bhy))
        f.box(label, mk, (-w2 / 2.0 + bcx - bhx) / 2.0, bcy, z0, z1, (bcx - bhx) - (-w2 / 2.0), 2 * bhy)
        f.box(label, mk, (bcx + bhx + w2 / 2.0) / 2.0, bcy, z0, z1, (w2 / 2.0) - (bcx + bhx), 2 * bhy)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    gz = None
    n = run = 0
    foot = edge + sgn * 120.0
    for _ in range(6):                        # foot of the flight <-> its length, until they agree
        x, y = f.world(lx, foot)
        g = clear.ground(x, y)
        if g is None:
            return 0
        if gz is not None and abs(g - gz) < 2.0:
            gz = min(g, gz)
            break
        gz = g if gz is None else min(g, gz)
        drop = s["base"] - gz
        if drop < 25.0:
            return 0
        n = int(math.ceil(drop / 17.0))
        run = 34.0 * (n - 1)
        foot = edge + sgn * (run + 17.0)
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front, more than 24 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz                                  # lowest ground under the flight: treads and cheeks go down past it
    for k in range(5):
        x, y = f.world(lx, edge + sgn * run * k / 4.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, zlo - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, zlo - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights")
    return n


def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a 6 m lattice, keeping
    the footprint and its plinth rim at least INSET inside the block line. Sorted most interior first, with a
    seeded shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("amen_techpark-" + kind))
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))
                edge_dist, yaw = min(edges)
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    spots.append((cx, cy, yaw, block, edge_dist, rng.random()))
                cy += step
            cx += step
    spots.sort(key=lambda s: (-int(s[4] // 1200.0), s[5]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_ring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_ring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge. The length runs along local x."""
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
    """A park bench, 1.8 m: three seat slats, two back slats (their own batch key), cast end frames. Faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "steel", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "steel", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, umbrella_mk="umbrella", chairs=2, yaw0=0.0):
    """A round cafe table with bistro chairs facing it and, if umbrella_mk, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = yaw0 + k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella_mk:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella_mk, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def sofa(f, lx, ly, z0, yaw, mk, width=200.0):
    """A low lounge sofa facing local +x of its turn: base, backrest behind (-x), arms, two seat cushions."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", mk, 0.0, 0.0, 0.0, 40.0, 85.0, width)
    sf.box("sofa_back", mk, -36.0, 0.0, 40.0, 82.0, 16.0, width)
    sf.box("sofa_cushion", "linen_chalk", 6.0, -width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    sf.box("sofa_cushion", "linen_chalk", 6.0, width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", mk, 0.0, sy * (width / 2.0 - 9.0), 0.0, 62.0, 85.0, 18.0)
    for dx in (-34.0, 34.0):
        for dy in (-1.0, 1.0):
            sf.box("sofa_leg", "black", dx, dy * (width / 2.0 - 14.0), -8.0, 0.0, 5.0, 5.0)
    bump("sofas")


def bar_stool(f, lx, ly, z0, yaw=0.0):
    """A bar stool: round seat at 78 cm, a slim stem, a disc foot and a foot ring."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("stool_seat", "dark_metal", 0.0, 0.0, 74.0, 82.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, 4.0, 74.0, 3.0)
    sf.cyl("stool_foot", "black", 0.0, 0.0, 0.0, 4.0, 19.0)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, 24.0, 27.0, 17.0)
    bump("bar stools")


def bottles(f, rng, lx, ly, z0, width, n=7):
    """A row of back-bar bottles on a shelf along ly: small cylinders in amber, green and clear glass, steel necks."""
    mats = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        u = -width / 2.0 + width * (i + 0.5) / n + rng.uniform(-4.0, 4.0)
        f.cyl("bottle", mats[i % 3], lx, ly + u, z0, z0 + 26.0, 4.2)
        f.cyl("bottle_neck", "steel", lx, ly + u, z0 + 26.0, z0 + 33.0, 1.6)
    bump("bottles", n)


def string_lights(f, p0, p1, sag=55.0):
    """A festoon string between two points (lx, ly, z) in frame f: short wire segments on a sagging curve and a
    warm globe bulb every other joint."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    n = max(4, int(dist / 45.0))
    yaw = math.degrees(math.atan2(dy, dx))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + dx * t, p0[1] + dy * t, p0[2] + dz * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(n):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2.0, (pts[i][1] + pts[i + 1][1]) / 2.0
        mz = (pts[i][2] + pts[i + 1][2]) / 2.0
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2])
        f.boxc("string_wire", "black", mx, my, mz, seg + 4.0, 1.8, 1.8, yaw=yaw)
        if i % 2 == 0:
            f.ell("string_bulb", "bulb", pts[i][0], pts[i][1], pts[i][2] - 9.0, 5.5, 5.5, 7.0)
    bump("string lights")


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def fire_pit(f, rng, lx, ly, z0):
    """A round stone fire pit with a warm glow and four low sofas round it, backs outward, facing the fire."""
    f.cyl("firepit", "stone_white", lx, ly, z0, z0 + 40.0, 70.0)
    f.cyl("firepit_glow", "fire", lx, ly, z0 + 40.0, z0 + 44.0, 48.0)
    f.light("fire_light", lx, ly, z0 + 95.0, 260.0, 520.0, (255, 170, 110))
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(lx, ly, a, 215.0, 0.0)
        sofa(f, sx, sy, z0, a + 180.0, rng.choice(SOFA), width=190.0)
    bump("fire pits")


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger: a low white frame, a cushion with a raised back, facing local +x of its turn."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white_panel", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=40.0)
    bump("loungers")


def umbrella(f, lx, ly, z0, mk):
    """A round beach umbrella: a steel pole in a weighted base and an eight-panel canopy."""
    f.cyl("umb_base", "black", lx, ly, z0, z0 + 8.0, 22.0)
    f.cyl("umb_pole", "steel", lx, ly, z0 + 8.0, z0 + 250.0, 2.5)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc("umb_panel", mk, cx, cy, z0 + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    f.cyl("umb_finial", "steel", lx, ly, z0 + 248.0, z0 + 262.0, 4.0)
    bump("umbrellas")


def cabana(f, rng, lx, ly, z0, yaw):
    """A poolside cabana, 3 x 3 m: four white posts, a fabric roof with a valance, curtains tied back at the front
    (+x local) corners and drawn at the back, a cushioned day bed, a soft lantern glow under the roof."""
    cf = f.sub(lx, ly, yaw, z0)
    mk = rng.choice(("linen_chalk", "umbrella"))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white_panel", sx * 140.0, sy * 140.0, 0.0, 260.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 260.0, 268.0, 300.0, 300.0)
    for sx in (-1.0, 1.0):
        cf.box("cabana_valance", mk, sx * 150.0, 0.0, 238.0, 260.0, 2.0, 300.0)
        cf.box("cabana_valance", mk, 0.0, sx * 150.0, 238.0, 260.0, 296.0, 2.0)
    cf.box("cabana_curtain", "linen_chalk", -146.0, 0.0, 6.0, 238.0, 2.0, 270.0)     # drawn at the back
    for sy in (-1.0, 1.0):                                                           # tied back at the front
        cf.box("cabana_curtain", "linen_chalk", 146.0, sy * 120.0, 6.0, 238.0, 6.0, 30.0)
    cf.box("daybed", "white_panel", -10.0, 0.0, 0.0, 34.0, 200.0, 220.0)
    cf.box("daybed_cushion", "linen_chalk", -10.0, 0.0, 34.0, 50.0, 192.0, 212.0)
    for k in range(3):
        cf.box("cushion", rng.choice(SOFA), -95.0, -70.0 + k * 70.0, 50.0, 90.0, 16.0, 50.0, pitch=-10.0)
    cf.box("cabana_glow", "soffit_glow", 0.0, 0.0, 258.0, 259.5, 260.0, 260.0)
    cf.light("cabana_light", 0.0, 0.0, 220.0, 120.0, 450.0, (255, 214, 170))
    bump("cabanas")


def glass_rail(f, lx0, lx1, ly0, ly1, z0, gap=None):
    """A glass panel rail with a steel top rail along one straight edge from (lx0, ly0) to (lx1, ly1) at deck z0.
    gap, if given, is (lo, hi) along the edge's length to leave open (an entrance or roof access)."""
    length = math.hypot(lx1 - lx0, ly1 - ly0)
    yaw = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    segs = []
    if gap is None:
        segs = [(0.0, length)]
    else:
        if gap[0] > 30.0:
            segs.append((0.0, gap[0]))
        if length - gap[1] > 30.0:
            segs.append((gap[1], length))
    for (a, b) in segs:
        seg_len = b - a
        mid = (a + b) / 2.0
        mx, my = lx0 + (lx1 - lx0) * mid / length, ly0 + (ly1 - ly0) * mid / length
        f.boxc("rail_glass", "glass", mx, my, z0 + 57.0, seg_len, 3.0, 104.0, yaw=yaw)
        f.boxc("rail_top", "steel", mx, my, z0 + 112.0, seg_len, 7.0, 6.0, yaw=yaw)
        np_ = max(2, int(seg_len // 450.0) + 1)
        for i in range(np_):
            t = a + seg_len * i / (np_ - 1.0)
            px, py = lx0 + (lx1 - lx0) * t / length, ly0 + (ly1 - ly0) * t / length
            f.cyl("rail_post", "steel", px, py, z0, z0 + 112.0, 3.5)
    bump("glass rail runs")


def totem(f, name, lx, ly, z0, tag):
    """A freestanding entrance totem: a stone pier, a glowing name panel on both faces, a cap and an uplight."""
    f.box("totem_pier", "stone_white", lx, ly, z0, z0 + 260.0, 60.0, 220.0)
    for sgn in (-1.0, 1.0):
        f.box("totem_panel", "dark_metal", lx + sgn * 33.0, ly, z0 + 130.0, z0 + 230.0, 6.0, 200.0)
        f.text("totem_text", name, lx + sgn * 39.0, ly, z0 + 180.0, 34.0, (255, 238, 205))
    f.box("totem_cap", "stone_cream", lx, ly, z0 + 260.0, z0 + 272.0, 80.0, 240.0)
    f.cyl("totem_uplight", "uplight", lx, ly, z0, z0 + 5.0, 16.0)
    bump("totems")


def lifeguard(f, lx, ly, z0, yaw):
    """A lifeguard stand: four splayed legs, a high cab with a shaded seat, a footboard and a rescue board."""
    gf = f.sub(lx, ly, yaw, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.box("guard_leg", "white_panel", sx * 70.0, sy * 55.0, 0.0, 260.0, 12.0, 12.0)
    gf.box("guard_floor", "white_panel", 0.0, 0.0, 260.0, 272.0, 220.0, 170.0)
    gf.box("guard_back", "white_panel", -104.0, 0.0, 272.0, 420.0, 12.0, 170.0)
    gf.box("guard_seat", "linen_navy", -60.0, 0.0, 300.0, 316.0, 60.0, 120.0)
    gf.box("guard_roof", "umbrella", 0.0, 0.0, 420.0, 432.0, 260.0, 210.0)
    for sx in (-1.0, 1.0):
        gf.box("guard_roof_post", "steel", sx * 115.0, 80.0, 272.0, 420.0, 8.0, 8.0)
    gf.box("guard_board", "flower_red", 60.0, -40.0, 120.0, 240.0, 8.0, 46.0)   # rescue board on the side
    bump("lifeguard stands")


def swim_up_bar(f, rng, lx, ly, z0, yaw, width, name):
    """A swim-up bar in the water: a stone counter island with a pale top, stools standing in the water on the
    serving side, a back shelf with bottles, pendant globes and the name on the counter face. z0 is the deck top;
    the water surface is 100 cm below it."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("swim_counter", "stone_cream", 0.0, 0.0, -190.0, -40.0, 90.0, width)
    bf.box("swim_top", "table_top", 0.0, 0.0, -40.0, -32.0, 120.0, width + 20.0)
    bf.box("swim_shelf", "dark_metal", -70.0, 0.0, -120.0, -60.0, 30.0, width - 60.0)
    bottles(bf, rng, -70.0, 0.0, -60.0, width - 80.0, n=7)
    bf.text("swim_name", name, 48.0, 0.0, -100.0, 26.0, (255, 238, 205))
    for i in range(max(2, int(width // 130.0))):
        u = -width / 2.0 + width * (i + 0.5) / max(2, int(width // 130.0))
        bf.cyl("swim_stool_seat", "dark_metal", 130.0, u, -96.0, -74.0, 22.0)   # stools stand in the water
        bf.cyl("swim_stool_stem", "steel", 130.0, u, -190.0, -74.0, 3.0)
    for sgn in (-1.0, 1.0):                           # two posts in the water carry the pendant beam
        bf.box("swim_post", "dark_metal", 0.0, sgn * (width / 2.0 - 20.0), -190.0, 250.0, 14.0, 14.0)
    bf.box("swim_beam", "dark_metal", 0.0, 0.0, 250.0, 262.0, 14.0, width - 20.0)
    for i in range(3):
        u = -width / 3.0 + i * width / 3.0
        bf.cyl("swim_pendant_rod", "black", 0.0, u, 130.0, 250.0, 2.0)
        bf.ell("swim_pendant", "bulb", 0.0, u, 118.0, 10.0, 10.0, 12.0)
    bf.light("swim_light", 0.0, 0.0, 100.0, 350.0, 800.0)
    bump("swim-up bars")


# ------------------------------------------------------------------ water basins (open shafts, never solid slabs)
def basin(f, bcx, bcy, hx, hy, depth, beach=None):
    """An open rectangular pool basin: floor, four walls (coping laid by the caller), water with submerged steps.
    hx, hy are half sizes to the water faces; floor top is depth below the frame. beach, if given, is the half
    width (local x) of a sand wedge sloping from the deck into the water at the +x end, built as closed steps so
    no two sand faces share a height."""
    f.box("basin_floor", "basin_floor", bcx, bcy, -depth - 12.0, -depth, 2 * hx, 2 * hy)
    f.box("basin_wall_n", "basin_wall", bcx, bcy + hy - 15.0, -depth - 12.0, 0.5, 2 * hx, 30.0)
    f.box("basin_wall_s", "basin_wall", bcx, bcy - hy + 15.0, -depth - 12.0, 0.5, 2 * hx, 30.0)
    f.box("basin_wall_w", "basin_wall", bcx - hx + 15.0, bcy, -depth - 12.0, 0.5, 30.0, 2 * hy)
    f.box("basin_wall_e", "basin_wall", bcx + hx - 15.0, bcy, -depth - 12.0, 0.5, 30.0, 2 * hy)
    wl = -100.0                                   # water surface: 100 cm below the deck top
    f.box("basin_water", "pool_water", bcx, bcy, wl - 6.0, wl, 2 * hx - 56.0, 2 * hy - 56.0)
    # submerged steps down the west wall: four treads a swimmer can see under the surface
    for k in range(4):
        top = wl - 70.0 + k * 20.0
        f.box("basin_step", "basin_floor", bcx - hx + 60.0 + k * 34.0, bcy, top - 8.0, top, 34.0, 300.0)
    if beach is not None:
        bw = beach
        n = 6
        for k in range(n):                        # sand wedge: deck height down to the basin floor, closed steps
            t0, t1 = k / float(n), (k + 1) / float(n)
            x0 = bcx + hx - bw + bw * t0
            x1 = bcx + hx - bw + bw * t1
            ztop = 0.5 - (depth + 0.5) * (t1 ** 1.15)
            zbot = 0.5 - (depth + 0.5) * (t0 ** 1.15) if k else 0.5
            f.box("beach_sand", "sand", (x0 + x1) / 2.0, bcy, min(ztop, zbot) - 14.0, max(ztop, zbot),
                  x1 - x0 + 4.0, 2 * hy - 56.0)
    bump("basins")


def coping(f, bcx, bcy, hx, hy, over=45.0):
    """A pale stone coping rim round a basin: four strips, 0.5 cm proud of the deck, never over the water."""
    f.box("coping_n", "coping", bcx, bcy + hy + over / 2.0 - 15.0, 0.5, 6.0, 2 * hx + 2 * over, over)
    f.box("coping_s", "coping", bcx, bcy - hy - over / 2.0 + 15.0, 0.5, 6.0, 2 * hx + 2 * over, over)
    f.box("coping_w", "coping", bcx - hx - over / 2.0 + 15.0, bcy, 0.5, 6.0, over, 2 * hy - 30.0 + over)
    f.box("coping_e", "coping", bcx + hx + over / 2.0 - 15.0, bcy, 0.5, 6.0, over, 2 * hy - 30.0 + over)
    bump("copings")


# ------------------------------------------------------------------ the resident wave pool (ground)
def build_wave(b, clear, s, rng, name, tag):
    """A wave pool with a sand beach on its plinth: open basin, beach wedge, swim-up bar, cabanas, loungers,
    palms, fire pit, lifeguard stand, string lights over the water and an entrance totem."""
    f = site_frame(b, s)
    w, d = s["w"], s["d"]
    hx, hy = w / 2.0 - 700.0, d / 2.0 - 550.0
    depth = 190.0
    basin_plinth(f, s, 0.0, 0.0, hx + 10.0, hy + 10.0)
    basin(f, 0.0, 0.0, hx, hy, depth, beach=900.0)
    coping(f, 0.0, 0.0, hx, hy)
    # swim-up bar across the far (-x) end, standing in the water
    swim_up_bar(f, rng, -hx + 320.0, 0.0, 0.0, 0.0, min(1400.0, 2 * hy - 700.0), name)
    # deck dressing: cabanas along the north edge, loungers with umbrellas along the south, palms at the corners
    for k in range(4):
        cabana(f, rng, -hx / 2.0 + (k // 2) * (hx + 200.0), -hy - 330.0, 0.5, 180.0)
    for k in range(5):
        u = -hx / 2.0 + k * (hx / 2.0)
        lounger(f, u, hy + 330.0, 0.5, 180.0, rng.choice(SOFA))
        if k % 2 == 0:
            umbrella(f, u + 130.0, hy + 330.0, 0.5, "umbrella")
    for (px, py) in ((-hx - 330.0, -hy - 330.0), (hx + 330.0, -hy - 330.0),
                     (-hx - 330.0, hy + 330.0), (hx + 330.0, hy + 330.0)):
        palm(f, rng, px, py, 0.5, 720.0, uplight=True, light=(px < 0))
    fire_pit(f, rng, hx + 330.0, -hy - 330.0, 0.5)
    lifeguard(f, -hx - 330.0, hy + 200.0, 0.5, 90.0)
    for sy in (-1.0, 1.0):
        bench(f, hx + 60.0, sy * (hy - 260.0), 0.5, 90.0)
        planter_bed(f.sub(hx - 200.0, sy * (hy + 200.0), yaw=90.0), rng, 0.0, 0.0, 0.5, 700.0, 90.0,
                    flowers=rng.choice(("flower_red", "flower_white")))
    # string lights over the water on two tall posts on the deck at the beach end
    for sy in (-1.0, 1.0):
        f.cyl("string_post", "black", hx + 200.0, sy * (hy - 120.0), 0.5, 560.0, 5.0)
    string_lights(f, (hx + 200.0, -(hy - 120.0), 560.0), (hx + 200.0, hy - 120.0, 560.0))
    string_lights(f, (hx + 200.0, -(hy - 120.0), 560.0), (-hx + 200.0, 0.0, 420.0))
    string_lights(f, (hx + 200.0, hy - 120.0, 560.0), (-hx + 200.0, 0.0, 420.0))
    f.light("pool_light", 0.0, 0.0, 420.0, 500.0, 1400.0)
    totem(f, name, w / 2.0 - 260.0, -d / 2.0 + 420.0, 0.5, tag)
    bistro_set(f, rng, w / 2.0 - 700.0, d / 2.0 - 420.0, 0.5, umbrella_mk="umbrella", chairs=2)
    bistro_set(f, rng, -w / 2.0 + 700.0, -d / 2.0 - 420.0, 0.5, umbrella_mk=None, chairs=3)
    steps_down(f, clear, s, -1.0, 400.0, lx=w / 2.0 - 600.0, what="wave pool steps")
    bump("wave pools")
    log(f"  wave pool '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ rooftop venues
_IGN = []


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent) if actor is not None else []
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_roof(label):
    """One of r2_techpark's own roof slabs (the glass-wing slab or the lab-block slab): not a terrace deck, the
    food hall roof, the rooftop-bar deck, planting or plant on it."""
    return label.startswith(ROOF_LABELS)


def street_of(clear, block):
    """Street-level ground for a block: the lowest traced ground at its four inset corners, or None."""
    x0, x1, y0, y1 = OP.block(block)
    zs = []
    for (x, y) in ((x0 + INSET, y0 + INSET), (x1 - INSET, y0 + INSET),
                   (x0 + INSET, y1 - INSET), (x1 - INSET, y1 - INSET)):
        z = clear.ground(x, y)
        if z is None:
            return None
        zs.append(z)
    return min(zs)


def scan_roofs(clear, blocks):
    """Flat roof points on r2_techpark slabs, clustered by (host actor, height). Returns roof clusters with a
    bounding box (expanded by one lattice step: a flat point's roof extends past the sample)."""
    clusters = {}
    for block in blocks:
        street = street_of(clear, block)
        if street is None:
            log(f"roof scan {block}: no street ground, skipped")
            continue
        x0, x1, y0, y1 = OP.block(block)
        if x1 - x0 <= 2 * INSET or y1 - y0 <= 2 * INSET:
            log(f"roof scan {block}: block narrower than the scan inset, skipped")
            continue
        nx = max(1, int((x1 - x0 - 2 * INSET) / ROOF_STEP))
        ny = max(1, int((y1 - y0 - 2 * INSET) / ROOF_STEP))
        for i in range(nx):
            x = x0 + INSET + (i + 0.5) * (x1 - x0 - 2 * INSET) / nx
            for j in range(ny):
                y = y0 + INSET + (j + 0.5) * (y1 - y0 - 2 * INSET) / ny
                z, who = roof_at(clear, x, y)
                if z is None or z < street + ROOF_MIN_UP or not is_roof(who):
                    continue
                good = 0
                for k in range(8):
                    a = math.radians(k * 45.0)
                    zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                    if zn is not None and abs(zn - z) <= FLAT_TOL and wn == who:
                        good += 1
                if good < FLAT_NEED:
                    continue
                ckey = (who, int(round(z / 100.0)))
                c = clusters.setdefault(ckey, {"label": who, "zs": [], "pts": [], "block": block})
                c["zs"].append(z)
                c["pts"].append((x, y))
    out = []
    for c in clusters.values():
        xs = [p[0] for p in c["pts"]]
        ys = [p[1] for p in c["pts"]]
        zs = sorted(c["zs"])
        c["z"] = zs[len(zs) // 2]
        c["bbox"] = (min(xs) - ROOF_STEP, max(xs) + ROOF_STEP, min(ys) - ROOF_STEP, max(ys) + ROOF_STEP)
        c["npts"] = len(c["pts"])
        c["area"] = (c["bbox"][1] - c["bbox"][0]) * (c["bbox"][3] - c["bbox"][2])
        out.append(c)
    out.sort(key=lambda c: (-c["area"], -c["z"], c["label"]))
    log(f"roof clusters: {len(out)} flat tchx_ roof planes (>=15 m up)")
    for c in out[:12]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")
    return out


def support_ok(clear, cluster, cx, cy, z, ww, dd, yaw):
    """Dense trace grid over the venue: every sample must land on the host roof slab at the one height, so a
    venue never hangs over a parapet, a terrace deck, plant or the roof edge."""
    pts = []
    x = cx - ww / 2 + 75
    while x <= cx + ww / 2 - 74:
        y = cy - dd / 2 + 75
        while y <= cy + dd / 2 - 74:
            pts.append((x, y))
            y += 150.0
        x += 150.0
    nxx = max(2, int(ww / 150.0))
    nyy = max(2, int(dd / 150.0))
    for i in range(nxx + 1):
        pts.append((cx - ww / 2 + 20 + (ww - 40) * i / nxx, cy - dd / 2 + 20))
        pts.append((cx - ww / 2 + 20 + (ww - 40) * i / nxx, cy + dd / 2 - 20))
    for j in range(nyy + 1):
        pts.append((cx - ww / 2 + 20, cy - dd / 2 + 20 + (dd - 40) * j / nyy))
        pts.append((cx + ww / 2 - 20, cy - dd / 2 + 20 + (dd - 40) * j / nyy))
    for (gx, gy) in pts:
        zn, who = roof_at(clear, gx, gy)
        if zn is None or abs(zn - z) > FLAT_TOL or who != cluster["label"]:
            return False
    return True


def try_roof_spot(clear, cluster, w, d, yaw):
    """Search centre-out inside the traced flat area for one validated spot turned by yaw (0 or 90).
    Returns (cx, cy) or None."""
    ww = w if yaw == 0 else d
    dd = d if yaw == 0 else w
    bb = cluster["bbox"]
    cx0, cx1 = bb[0] + ww / 2, bb[1] - ww / 2
    cy0, cy1 = bb[2] + dd / 2, bb[3] - dd / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    cand = []
    x = cx0
    while x <= cx1 + 1.0:
        y = cy0
        while y <= cy1 + 1.0:
            cand.append((x, y))
            y += 150.0
        x += 150.0
    mx, my = (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0
    cand.sort(key=lambda p: (p[0] - mx) ** 2 + (p[1] - my) ** 2)
    for (cx, cy) in cand[:60]:
        why = clear.blocked_by(cx - ww / 2, cx + ww / 2, cy - dd / 2, cy + dd / 2,
                               cluster["z"] + 1.0, cluster["z"] + 420.0, margin=MARGIN)
        if why is not None:
            continue
        if not support_ok(clear, cluster, cx, cy, cluster["z"], ww, dd, yaw):
            continue
        return cx, cy
    return None


def roof_deck(f, w, d, z0=0.5):
    """Paver deck 0.5 cm above the roof slab (never coplanar with it) with a dark border, 5 cm thick."""
    f.box("roof_deck", "deck", 0.0, 0.0, z0, z0 + 5.0, w, d)
    bw = 22.0
    f.box("roof_border_n", "dark_metal", 0.0, d / 2 - bw / 2.0, z0 + 5.0, z0 + 6.0, w, bw)
    f.box("roof_border_s", "dark_metal", 0.0, -d / 2 + bw / 2.0, z0 + 5.0, z0 + 6.0, w, bw)
    f.box("roof_border_e", "dark_metal", w / 2 - bw / 2.0, 0.0, z0 + 5.0, z0 + 6.0, bw, d - 2 * bw)
    f.box("roof_border_w", "dark_metal", -w / 2 + bw / 2.0, 0.0, z0 + 5.0, z0 + 6.0, bw, d - 2 * bw)
    bump("roof decks")


def roof_rail(f, w, d, z0=5.5):
    """Glass rail round the deck, inset 12 cm from the deck edge, standing on the paver tops."""
    hw, hd = w / 2 - 12.0, d / 2 - 12.0
    glass_rail(f, -hw, hw, -hd, -hd, z0)
    glass_rail(f, -hw, hw, hd, hd, z0)
    glass_rail(f, -hw, -hw, -hd, hd, z0)
    glass_rail(f, hw, hw, -hd, hd, z0, gap=(hd - 300.0, hd - 120.0) if hd > 500.0 else None)


def build_roof_pool(b, f, w, d, idx, name, rng):
    """A rooftop infinity pool: a raised pool with tiled inner faces, a glass infinity edge on the north (+y)
    side where the water meets the glass, entry steps over the west wall, loungers, umbrellas, cabanas, a
    drinks counter with a lit back-bar, string lights and a lit name sign. f stands on the deck top."""
    # raised pool: walls 0..52 above the deck, water surface at 44, coping 52..58 on three sides
    pcx, pcy = -150.0, 120.0
    hx, hy = 620.0, 420.0
    wt, wh = 26.0, 52.0
    f.box("rpool_floor", "basin_floor", pcx, pcy, 0.5, 6.0, 2 * hx, 2 * hy)
    f.box("rpool_wall_s", "basin_wall", pcx, pcy - hy + 13.0, 0.5, wh, 2 * hx, wt)
    f.box("rpool_wall_w", "basin_wall", pcx - hx + 13.0, pcy, 0.5, wh, wt, 2 * hy)
    f.box("rpool_wall_e", "basin_wall", pcx + hx - 13.0, pcy, 0.5, wh, wt, 2 * hy)
    f.box("rpool_wall_n_low", "basin_wall", pcx, pcy + hy - 13.0, 0.5, 30.0, 2 * hx, wt)   # low weir wall
    f.box("rpool_tile_s", "tile", pcx, pcy - hy + wt + 1.5, 6.0, wh, 2 * hx - 2 * wt, 3.0)
    f.box("rpool_tile_w", "tile", pcx - hx + wt + 1.5, pcy, 6.0, wh, 3.0, 2 * hy - 2 * wt)
    f.box("rpool_tile_e", "tile", pcx + hx - wt - 1.5, pcy, 6.0, wh, 3.0, 2 * hy - 2 * wt)
    f.box("rpool_glass", "glass", pcx, pcy + hy - 2.0, 30.0, 60.0, 2 * hx - 2 * wt, 2.5)   # infinity edge
    f.box("rpool_water", "pool_water", pcx, pcy, 38.0, 44.0, 2 * hx - 2 * wt - 6.0, 2 * hy - 2 * wt - 6.0)
    f.box("rpool_cope_s", "coping", pcx, pcy - hy - 19.5, wh, wh + 6.0, 2 * hx + 90.0, 45.0)
    f.box("rpool_cope_w", "coping", pcx - hx - 19.5, pcy, wh, wh + 6.0, 45.0, 2 * hy - 52.0)
    f.box("rpool_cope_e", "coping", pcx + hx + 19.5, pcy, wh, wh + 6.0, 45.0, 2 * hy - 52.0)
    f.box("rpool_step1", "tile", pcx - hx - 45.0, pcy, 6.0, 24.0, 70.0, 300.0)             # entry steps over west wall
    f.box("rpool_step2", "tile", pcx - hx - 45.0, pcy, 24.0, 40.0, 70.0, 300.0)
    # loungers south of the pool facing the water, umbrellas over every other one
    for i in range(4):
        lx = pcx - 480 + i * 320
        lounger(f, lx, pcy - 620, 5.5, 0.0, rng.choice(SOFA))
        if i % 2 == 0:
            umbrella(f, lx, pcy - 790, 5.5, "umbrella")
    # two cabanas at the west end, open fronts (+x) to the pool
    for oy in (-330, 330):
        cabana(f, rng, -w / 2 + 260, pcy + oy, 5.5, 0.0)
    # drinks counter at the east end facing west, stools on its west side, lit sign above
    bf = f.sub(w / 2 - 200, pcy, 180.0)
    bf.box("rpool_bar", "dark_metal", 0.0, 0.0, 8.0, 104.0, 70.0, 560.0)
    bf.box("rpool_bar_top", "table_top", 0.0, 0.0, 104.0, 111.0, 92.0, 580.0)
    bf.box("rpool_backbar", "dark_metal", 160.0, 0.0, 0.0, 212.0, 40.0, 560.0)
    for sz_ in (58.0, 108.0, 158.0):
        bf.box("rpool_shelf", "dark_metal", 138.0, 0.0, sz_, sz_ + 4.0, 4.0, 520.0)
        bottles(bf, rng, 138.0, 0.0, sz_ + 4.0, 500.0, n=9)
    bf.box("rpool_bar_sign", "dark_metal", 160.0, 0.0, 216.0, 268.0, 6.0, 560.0)
    bf.text(f"rpool_bar_text{idx}", name, 166.0, 0.0, 242.0, 44.0, (255, 238, 205))
    for i in range(3):
        bar_stool(f, w / 2 - 320, pcy - 170 + i * 170, 5.5, 0.0)
    for oy in (-260, 260):
        f.cyl("rpool_sign_post", "black", w / 2 - 160, pcy + oy, 5.5, 317.0, 3.5)
    f.light(f"rpool_bar_light{idx}", w / 2 - 260, pcy, 280.0, 320.0, 800.0)
    f.light(f"rpool_light_a{idx}", pcx - 380, pcy, 270.0, 260.0, 900.0)
    f.light(f"rpool_light_b{idx}", pcx + 380, pcy, 270.0, 260.0, 900.0)
    # palms in planters at the east corners, string lights over the pool
    for py_ in (pcy + 480, -d / 2 + 320):
        planter_bed(f, rng, w / 2 - 420, py_, 5.5, 420.0, 90.0)
    for (px_, py_) in ((pcx - 700, pcy + 460), (pcx + 700, pcy + 460),
                       (pcx - 700, pcy - 460), (pcx + 700, pcy - 460)):
        f.cyl("rpool_festoon", "black", px_, py_, 5.5, 317.0, 3.5)
    string_lights(f, (pcx - 700, pcy + 460, 317.0), (pcx + 700, pcy + 460, 317.0))
    string_lights(f, (pcx - 700, pcy - 460, 317.0), (pcx + 700, pcy - 460, 317.0))
    bump("roof pools")
    log(f"  roof infinity pool '{name}'")


def build_roof_sky(b, f, w, d, idx, name, rng):
    """A rooftop sky garden: a pergola lounge, a fire-pit cluster, cafe tables, planted rows, a bench at the
    rail, festoon poles with string lights and a lit name sign on the pergola beam."""
    px, py = -w / 2 + 470, d / 2 - 380
    for sx in (-1.0, 1.0):                            # pergola: four posts, beams, open slats
        for sy in (-1.0, 1.0):
            f.box("rsky_perg_post", "black", px + sx * 340.0, py + sy * 250.0, 5.5, 287.5, 14.0, 14.0)
    f.box("rsky_perg_beam_a", "black", px, py + 250.0, 277.5, 295.5, 720.0, 10.0)
    f.box("rsky_perg_beam_b", "black", px, py - 250.0, 277.5, 295.5, 720.0, 10.0)
    for i in range(17):
        f.box("rsky_perg_slat", "black", px - 340.0 + i * 42.5, py, 295.5, 300.5, 5.0, 520.0)
    sofa(f, px - 90, py - 85, 5.5, 0.0, rng.choice(SOFA))
    sofa(f, px - 90, py + 85, 5.5, 0.0, rng.choice(SOFA))
    f.box("rsky_sign", "dark_metal", px + 362.0, py, 248.0, 300.0, 6.0, 420.0)
    f.text(f"rsky_sign_text{idx}", name, px + 368.0, py, 274.0, 38.0, (255, 238, 205))
    f.light(f"rsky_pergola{idx}", px, py, 245.0, 220.0, 800.0, (255, 205, 155))
    fx, fy = w * 0.08, -d * 0.08                      # fire-pit cluster centre-south
    fire_pit(f, rng, fx, fy, 5.5)
    bistro_set(f, rng, w / 2 - 330, d * 0.26, 5.5, umbrella_mk="umbrella", chairs=2)
    bench(f, w / 2 - 175, -d / 2 + 260, 5.5, 0.0)
    planter_bed(f, rng, -w / 2 + 330, d / 2 - 105, 5.5, w - 660.0, 90.0,
                flowers=rng.choice(("flower_red", "flower_white")))
    planter_bed(f, rng, -w / 2 + 105, -d / 2 + 330, 5.5, 90.0, d - 660.0)
    for (pxx, pyy) in ((-w / 2 + 210, -d * 0.05), (w * 0.18, -d / 2 + 210), (w / 2 - 210, -d * 0.05)):
        f.cyl("rsky_festoon", "black", pxx, pyy, 5.5, 317.0, 3.5)
    string_lights(f, (px + 350, py + 260, 300.5), (-w / 2 + 210, -d * 0.05, 317.0))
    string_lights(f, (-w / 2 + 210, -d * 0.05, 317.0), (w * 0.18, -d / 2 + 210, 317.0))
    string_lights(f, (w * 0.18, -d / 2 + 210, 317.0), (w / 2 - 210, -d * 0.05, 317.0))
    bump("roof sky gardens")
    log(f"  roof sky garden '{name}'")


ROOF_SIZES = {"pool": [(2500.0, 1700.0)], "sky": [(1900.0, 1500.0), (1500.0, 1300.0)]}


def build_roof_venue(kind, b, clear, cluster, name, idx):
    """Find one validated spot on the cluster for a kind venue and build it. Returns True when built."""
    for (w, d) in ROOF_SIZES[kind]:
        for yaw in (0.0, 90.0):
            spot = try_roof_spot(clear, cluster, w, d, yaw)
            if spot is None:
                continue
            cx, cy = spot
            ww = w if yaw == 0 else d
            dd = d if yaw == 0 else w
            local = Batch()
            rng = random.Random(SEED + idx * 733 + (11 if yaw else 0))
            f = Frame(local, cx, cy, cluster["z"], yaw)
            try:
                roof_deck(f, w, d)
                roof_rail(f, w, d)
                deck = Frame(local, cx, cy, cluster["z"] + 5.5, yaw)   # furniture stands on the paver tops
                if kind == "pool":
                    build_roof_pool(local, deck, w, d, idx, name, rng)
                else:
                    build_roof_sky(local, deck, w, d, idx, name, rng)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED roof {kind} '{name}' on {cluster['label']}: {e}\n{traceback.format_exc()[-1500:]}")
                SKIPPED.append(f"roof {kind} {name} (error)")
                return False   # nothing was spawned (the local batch is dropped), so the spot stays unclaimed
            b.merge(local)
            clear.claim(cx - ww / 2, cx + ww / 2, cy - dd / 2, cy + dd / 2,
                        cluster["z"] + 1.0, cluster["z"] + 420.0)
            log(f"  roof {kind} '{name}' on {cluster['label']} at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}")
            return True
    log(f"skip roof {kind} '{name}' on {cluster['label']}: no validated {w:.0f} x {d:.0f} cm spot")
    return False


# ------------------------------------------------------------------ run
def build_place(kind, b, clear, blocks, names):
    """Find and build one ground place of the given kind into batch b (its own Batch first, merged on success).
    Returns True when built. Sizes fall back in steps; every failed search is logged by find_site."""
    sizes = {"wave": [(4200.0, 3200.0, 950.0, 300.0), (3600.0, 2800.0, 950.0, 300.0),
                      (3000.0, 2400.0, 950.0, 300.0)]}[kind]
    max_tries = 260
    for (w, d, h, slope) in sizes:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, h, f"{kind} {w / 100:.0f} x {d / 100:.0f} m", slope, max_tries)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"amen-wave-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else "Helix Cove Club"
        try:
            build_wave(local, clear, s, rng, nm, s["block"])
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {kind} '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} {nm} (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        b.merge(local)
        return True
    SKIPPED.append(f"{kind} (no clear spot)")
    return False


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    names = list(WAVE_NAMES)
    random.Random(OP.seed("amen-techpark-names")).shuffle(names)
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    # the wave pool first (the largest ground footprint is the hardest to fit)
    try:
        if not build_place("wave", batch, clear, blocks, names):
            log("no wave pool built this round (see skip lines above)")
    except Exception as e:  # noqa: BLE001
        log(f"FAILED searching for the wave pool: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("wave (search error)")
    # then the rooftops: infinity pools and sky gardens alternating, one venue per roof plane
    try:
        clusters = scan_roofs(clear, blocks)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED roof scan: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("roof scan (error)")
        clusters = []
    kinds = ["pool", "sky", "pool", "sky"]
    pool_names = list(POOL_NAMES)
    sky_names = list(SKY_NAMES)
    random.Random(OP.seed("amen-techpark-roof-names")).shuffle(pool_names)
    random.Random(OP.seed("amen-techpark-sky-names")).shuffle(sky_names)
    built = 0
    used = set()
    for kind in kinds:
        if built >= MAX_ROOFS:
            break
        nm = (pool_names.pop() if pool_names else "CIRCUIT POOL") if kind == "pool" else \
             (sky_names.pop() if sky_names else "MERIDIAN SKY GARDEN")
        placed = False
        for ci, c in enumerate(clusters):
            if ci in used:
                continue
            try:
                if build_roof_venue(kind, batch, clear, c, nm, built):
                    used.add(ci)
                    built += 1
                    placed = True
                    break
            except Exception as e:  # noqa: BLE001
                log(f"FAILED roof {kind} '{nm}' on {c['label']}: {e}\n{traceback.format_exc()[-1500:]}")
                SKIPPED.append(f"roof {kind} {nm} (error)")
        if not placed:
            log(f"no roof {kind} '{nm}' built this round (no free roof plane)")
    batch.flush()
    log(f"done: {built} rooftop venues; counts: "
        + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    if SKIPPED:
        log(f"skipped ({len(SKIPPED)}): " + "; ".join(SKIPPED))


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FATAL: {e}\n{traceback.format_exc()[-3000:]}")
    SKIPPED.append(f"fatal: {e}")
finally:
    try:
        path = os.path.splitext(__file__)[0] + ".txt"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(LOG) + "\n")
        print(f"log written to {path}")
    except Exception as e:  # noqa: BLE001
        print(f"could not write log: {e}")
