"""park_r3_market: parking fix on r3_market.py, the Night Market (job 314 of the office swarm). Base: main.

SWARM.md job table, row 314, word for word:
"| 314 | `park_r3_market` | Parking fix on r3_market.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `mktx_` | `City/Ring3/Market` |  | open |"

SWARM.md, "Parking, beaches and channel mansions (300-324, Dec 13)", word for word (the parts that bind this job):
"**Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs 301-316 each change one
script's standalone garage, same prefix and folder, base: main, nothing else changed:"
"- **314 `park_r3_market`** (`r3_market.py`): **Replace it:** the `parking` block gets a hangout plaza (the script's
park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage."

SWARM.md top, Ryan's parking rule (Dec 13), word for word:
"One thing I am noticing is random parking structures way away from anything that would need it. No parking downtown
though. Parking has to be wise, not random... Oh, don't worry, up on the hill 3 miles away is a parking structure."
"A district script's `parking` use becomes a hangout plaza unless the district is a hub. Jobs 300-317."

SWARM.md top, Ryan's utopia rule (Dec 13), word for word (what the plaza is for):
"We need to remember this needs to be utopia. Tons of places to hang out and talk like clubs, bars, pubs, lounges,
rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded
with places to hang out and enjoy the ambiance of that place while talking to others."

What changed from r3_market.py on main (everything else is that script, unchanged: fix 207's inset loft core and the
hall steps checked before the claim are both kept): the `parking` block no longer builds the 4-5 deck garage. The
`garage` builder is gone, with the `car` kit that only it used and the lit PARK totem, so no garage, parked cars or totem
are built on any block. In their place the block gets a hangout plaza: the script's own lantern garden (`build_park`:
a round pond with a jet, a ring path, lawns with specimen trees, a small open pavilion, benches, lantern posts,
hedged edges, a lit garden sign) with its north-east quadrant lawn paved as a terrace carrying a bar kiosk under an
invented bar name (stone counter body, steel top, glass serving front, bottle shelves with glowing bottles, brass
taps, a canopy with a lit sign band and a glowing soffit, stools), a pergola lounge round a stone fire pit (four
benches facing the fire, a rafter roof, a warm fire light), cafe tables with market umbrellas, stone planter beds,
topiary cones flanking the kiosk, and terrace lamp posts with festoon string lights round the terrace.
On merge, move this file over `r3_market.py` (the fix-job precedent, SWARM.md jobs 119-131) so the district has one
builder; until then running it after `r3_market.py` gives the same result, as both destroy only mktx_ actors first
and rebuild the district.

Original job, word for word. SWARM.md job table, row 195:
"| 195 | `r3_market` | The Night Market: covered market halls, a food hall, street food lanes, market lofts | `mktx_` | `City/Ring3/Market` | 190 (PC order) | done (#423) |"

SWARM.md, "Ring 3: new districts (190-198)", word for word (the parts that bind this job):
"The third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`,
`RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in `district_plan.DISTRICTS`.
Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)` finds nothing, or only water, skip that
spot and log it (a district with nothing to stand on logs that and ends cleanly). Every other rule of 112-118 holds:
follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only,
no people, no real brands, invented names, no browns on facades."
"191-198 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]`,
the way `r2_oldtown.py` builds Old Town (read it first; same quality bar). Each must read as its own place:"
"- **195 The Night Market (`market`):** covered market halls (steel and glass roofs), a food hall, street food lanes with
lantern strings and stalls, market lofts above shopfronts."

What it builds (label prefix mktx_, folder City/Ring3/Market; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("market"): J-K x S1-S4, eight 90 m blocks. Each block gets one
use from district_plan.THEMES["market"] (whole blocks by share, every use at least one, placed with
outskirts_plan.seed; the food hall is put on the block nearest the district centre as the anchor):
  night_market:   a covered market hall (steel columns and trusses, dark metal roof with a glowing monitor
      skylight, stone low walls with open entries, glass clerestory) with two stall aisles inside, hanging
      lantern strings over the aisles, plus court stall rows and tables outside under lantern posts.
  food_hall:      a two-storey food hall: glass front with entries, six food counters with menu boards and
      stools in real rooms behind glass, communal long tables, a mezzanine with a railing and tables, a setback
      upper floor, a roof terrace, an outdoor terrace with umbrellas, and a big lit hall sign.
  street_food_lane: a pedestrian lane of food stalls in two rows facing the lane, communal tables between,
      lantern strings zigzagging overhead on poles, and lit entry arches naming the lane at both ends.
  market_lofts:   two five-storey loft slabs over lit shopfronts with awnings and signs, punched windows with
      juliet balconies above, a planted court with trees, tables and festoon strings between them.
  park:           a lantern garden: a round pond with a jet, ring path, four lawns with specimen trees, a small
      open pavilion, lantern posts, benches and hedged edges.
  parking:        no garage. The block gets the lantern garden above as a hangout plaza: its north-east quadrant
      lawn is paved as a terrace carrying a bar kiosk with a lit sign, a pergola lounge round a stone fire pit,
      cafe tables with market umbrellas, planter beds, topiary, and terrace lamp posts with festoon lights.
  every block's 15 m band to the block line: paved forecourt out to job 190's sidewalk, street trees, glowing
  lantern posts, benches and planter beds.
Every hall, stall, counter, shop and lane gets an invented name (lit TextRender signs).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with mktx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. Ground with no land (ring 3 is not checked: clear.ground finds nothing, or only water
  at the bay's height) is skipped and logged. Paving checks each tile.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line; forecourt pieces stay LINE_KEEP inside it. Ring paving runs on
  to PAVE_KEEP inside the line, meeting job 190's sidewalk with no bare strip.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 190 ring3_roads) instead of r3_market.py:
    py "Scripts/park_r3_market.py"
Log: park_r3_market.txt next to this script.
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

P = "mktx_"
FOLDER = "City/Ring3/Market"
THEME = "market"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render", SF + "MI_SF_StoneLight"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", SF + "MI_SF_Stone"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone", SF + "MI_SF_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_GlassUpper"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass": [SF + "MI_SF_Glass"],
    "shop_glass": [SF + "MI_SF_Glass", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "int_food": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_cafe"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_IntCream"],
    "int_shop": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_DarkMetal", "/Game/City/Rooftops/M_Roof_Black"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", "/Game/City/Rooftops/M_Roof_DarkMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_red": [SF + "MI_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_green": [SF + "MI_SF_AwningGreen", LX + "M_Lifex_AwningRed"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BenchWood", LX + "M_Lifex_BrushedSteel"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
}

# Invented names only (never a real business). Signs take them in order, per run.
NAMES = {
    "hall": ["The Night Market Hall", "Lantern Court Hall", "The Ember Arcade", "Moonrise Market Hall",
             "The Cinder Hall"],
    "lane": ["Lantern Lane", "Ember Row", "The Night Bite Walk", "Paper Moon Lane", "Skewer Street"],
    "stall": ["The Gilded Skewer", "Cinder & Smoke", "Little Lotus", "The Copper Wok", "Salt & Char",
              "Mooncake House", "The Hungry Lantern", "Pepper & Pine", "The Midnight Bao", "Sizzle & Steam",
              "Pomelo & Rye", "The Brass Noodle", "Chili Blossom", "The Jade Dumpling", "Star Anise",
              "The Velvet Wok", "Golden Chopstick", "The Paper Crane", "Lychee & Lime", "The Red Lantern"],
    "food": ["House of Steam", "The Broth Pot", "Char & Vine", "The Dumpling Loft", "Smoke Signals",
             "The Noodle Atelier", "Bao Down", "The Fermentary", "Chop & Wok", "The Late Plate",
             "Umami Union", "The Sizzle Room"],
    "shop": ["Atelier Vey", "Sorrel & Pike", "Brindley Provisions", "The Brass Thimble", "Hollis Books",
             "Juniper & Co", "The Paper Lantern Shop", "Marlow Goods", "Fig & Fern", "The Tin Star"],
    "garden": ["Firefly Garden", "The Moon Garden", "Lantern Green", "The Night Jasmine Walk"],
}
# When a kind's list above runs out, more names are made from invented surnames and that kind's patterns, so every
# hall, stall, counter and shop still gets a sign, and no name repeats anywhere in the district (all made up).
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Westerly",
              "Brisenden", "Calvane", "Delacourt", "Emberly", "Fenmore", "Gilroyd", "Hesketh", "Ilsley"]
NAME_PATTERNS = {
    "hall": ["The {s} Market Hall", "{s} Night Hall"],
    "lane": ["{s} Lane", "{s} Row"],
    "stall": ["{s} Bites", "The {s} Skewer", "{s} & {t} Kitchen", "Little {s}"],
    "food": ["{s} Kitchen", "The {s} Table", "{s} & {t}"],
    "shop": ["{s} & {t}", "{s} Goods", "The {s} Rooms"],
    "garden": ["{s} Garden", "{s} Green"],
}

# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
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
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (job 190's base course ends on the line)
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting job 190's sidewalk
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land

FLOOR_G = 450.0        # market ground floor, floor to floor
FLOOR_U = 330.0        # loft upper floors
ROOM = 280.0           # depth of the lit room behind a shopfront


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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign")   # material keys that never cast shadows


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
        self.texts.append((f"{label}_{len(self.texts)}", text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((f"{label}_{len(self.lights)}", x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        for t in other.texts:
            self.texts.append((f"{t[0]}_m{len(self.texts)}",) + t[1:])
        for li in other.lights:
            self.lights.append((f"{li[0]}_m{len(self.lights)}",) + li[1:])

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


# ------------------------------------------------------------------ ground, lots, plinths
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 3 has not all been checked for land)."""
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


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no land."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on land that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no land"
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
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = land(clear, x, y)
    if gz is None:
        return 0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front; steps capped at 24")
        n = 24
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, gz - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, gz - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 30.0, s["base"])
    bump("step flights")
    return n


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A street or park tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a,
              pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        sc = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, sc, sc * rng.uniform(0.85, 1.1), sc * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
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


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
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
    """A classic black lamp post: a stepped base, a pole, a lantern with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def lantern_post(f, lx, ly, z0, h=460.0):
    """A night-market lantern post: a black post with a curved arm and a glowing paper lantern hanging over the walk."""
    f.cyl("post_base", "black", lx, ly, z0 - 2.0, z0 + 30.0, 14.0)
    f.cyl("post_pole", "black", lx, ly, z0 + 28.0, z0 + h, 5.5)
    f.rod("post_arm", "black", lx, ly + 55.0, z0 + h - 8.0, 120.0, 3.5, roll=90.0)
    f.cyl("post_drop", "black", lx, ly + 110.0, z0 + h - 40.0, z0 + h - 8.0, 1.8)
    f.ell("post_lantern", "bulb_amber", lx, ly + 110.0, z0 + h - 78.0, 26.0, 26.0, 32.0)
    f.cyl("post_cap", "brass", lx, ly + 110.0, z0 + h - 48.0, z0 + h - 40.0, 8.0)
    f.cyl("post_foot", "brass", lx, ly + 110.0, z0 + h - 112.0, z0 + h - 104.0, 8.0)
    bump("lantern posts")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def awning(ff, u, width, z_top, mk, proj=150.0, slope=20.0):
    """A sloping fabric awning on a face frame: the cloth, a scalloped valance, and two slim arms."""
    p = math.radians(slope)
    ln = proj / math.cos(p)
    ff.boxc("awning", mk, proj / 2.0, u, z_top - math.tan(p) * proj / 2.0, ln, width, 2.0, pitch=-slope)
    zf = z_top - math.tan(p) * proj
    ff.box("awning_valance", mk, proj, u, zf - 28.0, zf, 2.0, width)
    for s in (-1.0, 1.0):
        ff.boxc("awning_arm", "black", proj / 2.0, u + s * (width / 2.0 - 6.0),
                z_top - math.tan(p) * proj / 2.0 - 14.0, ln, 2.5, 2.5, pitch=-slope)
    ff.box("awning_box", "black", 5.0, u, z_top - 6.0, z_top + 10.0, 10.0, width + 6.0)


def shopfront(f, rng, u0, u1, z0, z1, interior="int_shop", glass="shop_glass", frame="black", depth=0.0,
              recess=35.0, room=260.0, sill=40.0, door_at=None, lift=0.0):
    """A lit shopfront on a face frame (x out, y along): a stall riser, glass in a slim black frame set back
    `recess` cm, and a warm room `room` cm deep behind it (back wall, ceiling glow), so it reads as a lit room."""
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    gx = depth - recess
    f.box("sf_riser", frame, gx + 4.0, uc, z0, z0 + sill, 10.0, w)
    f.box("sf_glass", glass, gx, uc, z0 + sill, z1 - 8.0, 2.0, w - 8.0)
    f.box("sf_frame", frame, gx + 3.0, uc, z1 - 10.0, z1, 8.0, w)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        f.box("sf_frame", frame, gx + 3.0, u0 + w * i / n, z0 + sill, z1 - 10.0, 7.0, 6.0)
    f.box("sf_room", interior, gx - room, uc, z0, z1, 6.0, w)                       # lit back wall
    f.box("sf_floor", "interior_floor", gx - room / 2.0, uc, z0 - 2.0 + lift, z0 + 1.0 + lift, room, w)
    f.box("sf_ceiling", "soffit_glow", gx - room / 2.0, uc, z1 - 2.0 + lift, z1 + 4.0 + lift, room, w)
    for s in (-1.0, 1.0):                                                           # reveals
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        dw = 100.0
        for s in (-1.0, 1.0):
            f.box("sf_door_jamb", frame, gx + 2.0, door_at + s * (dw / 2.0 + 3.0), z0, z1 - 8.0, 6.0, 6.0)
        f.box("sf_door_head", frame, gx + 2.0, door_at, z1 - 20.0, z1 - 8.0, 6.0, dw + 12.0)
        f.box("sf_door_glass", glass, gx + 1.0, door_at, z0 + 6.0, z1 - 22.0, 2.0, dw)
        f.box("sf_door", "brass", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)   # pull handle


def wall_lamp(f, ly, z, glow=False):
    """A wrought-iron wall lantern on the facade: bracket, arm, glowing lantern, cap (a point light only if glow)."""
    f.box("wall_bracket", "black", 35.0, ly, z, z + 6.0, 70.0, 6.0)
    f.box("wall_arm", "black", 70.0, ly, z + 2.0, z + 8.0, 6.0, 6.0)
    f.box("wall_lantern", "lantern", 72.0, ly, z - 42.0, z + 6.0, 26.0, 26.0)
    f.cone("wall_lantern_cap", "black", 72.0, ly, z + 6.0, z + 22.0, 20.0)
    if glow:
        f.light("wall_light", 72.0, ly, z - 20.0, 220.0, 600.0, (255, 196, 130))


def hanging_sign(f, text, ly, z, rgb=(255, 220, 170), size=10.0):
    """A bracket with a hanging board and its lit name, set square to the facade so it reads along the street."""
    f.box("sign_bracket", "black", 55.0, ly, z + 42.0, z + 46.0, 110.0, 5.0)
    f.cyl("sign_hook", "black", 100.0, ly, z + 10.0, z + 42.0, 2.5)
    f.box("sign_board", "black", 60.0, ly, z - 46.0, z + 8.0, 100.0, 6.0)
    f.box("sign_edge", "brass", 60.0, ly, z - 46.0, z - 42.0, 102.0, 3.0)
    f.text("sign_text", text, 60.0, ly - 5.0, z - 20.0, size, rgb, yaw=-90.0)


def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the land under it, sunk to stay closed."""
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                                  ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = land(clear, wx, wy)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            bx0, bx1, by0, by1 = rect_bounds(wx, wy, tx, ty, f.yaw)
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))      # pitch up: local x rises
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))     # roll up: local y falls, so negate
            zj = ((i * 7 + j * 13) % 5) * 0.12      # a hair of height difference so edge overlaps never flicker
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Land z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = land(clear, wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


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
        b.box("festoon_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    return pts


def lantern_run(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=260.0, every=2):
    """A festoon wire with glowing paper lanterns hung along it (inside this job's own claimed volume)."""
    pts = festoon(b, x0, y0, z0, x1, y1, z1, sag=sag, step=step)
    mids = pts[1:-1]
    for i, p in enumerate(mids):
        if i % every:
            continue
        mk = "bulb_amber" if i % 4 else "bulb_warm"
        b.cyl("lantern_drop", "black", p[0], p[1], p[2] - 26.0, 24.0, 1.5)
        b.ell("paper_lantern", mk, p[0], p[1], p[2] - 58.0, 24.0, 24.0, 30.0)
        b.cyl("lantern_cap", "brass", p[0], p[1], p[2] - 30.0, 26.0, 7.0)
        b.cyl("lantern_foot", "brass", p[0], p[1], p[2] - 94.0, 12.0, 7.0)
        bump("paper lanterns")


def string_pole(f, clear, lx, ly, h=500.0, what="string pole"):
    """A slim festoon pole at a local spot (checked and claimed): returns its top world (x, y, z) or None."""
    z = spot_ok(clear, f, lx, ly, 30.0, 30.0, h + 40.0, what)
    if z is None:
        return None
    f.cyl("string_pole", "black", lx, ly, z - f.oz, z - f.oz + h, 5.0)
    f.cyl("string_collar", "brass", lx, ly, z - f.oz + h - 14.0, z - f.oz + h - 6.0, 7.0)
    wx, wy = f.world(lx, ly)
    return wx, wy, z + h


def bar_kiosk(kf, rng, name):
    """A night-market bar kiosk, its serving front (+x of kf) facing the terrace: a stone counter body with a
    steel top, a glass serving front, an internal back bar with bottle shelves and glowing bottles, brass taps,
    a canopy on posts with a lit sign band naming the bar and a glowing soffit, and three stools at the counter."""
    kf.box("kiosk_body", "stone", -50.0, 0.0, 0.0, 110.0, 380.0, 700.0)
    kf.box("kiosk_top", "steel", -40.0, 0.0, 110.0, 118.0, 440.0, 740.0)
    kf.box("kiosk_glass", "shop_glass", 136.0, 0.0, 118.0, 210.0, 3.0, 640.0)
    for u in (-240.0, -80.0, 80.0, 240.0):                       # slim mullions over the serving glass
        kf.box("kiosk_mull", "black", 136.0, u, 118.0, 210.0, 5.0, 6.0)
    kf.box("kiosk_rail", "brass", 152.0, 0.0, 30.0, 36.0, 4.0, 600.0)   # foot rail off the counter front
    kf.box("kiosk_back", "int_cafe", -232.0, 0.0, 0.0, 300.0, 8.0, 700.0)
    for sy in (-1.0, 1.0):                                        # side walls closing the serving bay
        kf.box("kiosk_wall", "stone", -50.0, sy * 346.0, 0.0, 300.0, 380.0, 8.0)
    kf.box("kiosk_roof", "black", -30.0, 0.0, 300.0, 318.0, 460.0, 740.0)
    kf.box("kiosk_roof_glow", "soffit_glow", -30.0, 0.0, 292.0, 300.0, 420.0, 700.0)
    for z0 in (150.0, 210.0):                                    # back-bar shelves with glowing bottles
        kf.box("kiosk_shelf", "steel", -200.0, 0.0, z0, z0 + 6.0, 24.0, 600.0)
        for i in range(8):
            u = -262.0 + i * 75.0
            kf.box("kiosk_bottle", "bulb_amber" if i % 2 else "bulb_warm", -200.0, u, z0 + 6.0, z0 + 40.0,
                   12.0, 12.0)
    for u in (-60.0, 0.0, 60.0):                                 # brass taps on the counter
        kf.cyl("kiosk_tap", "brass", 40.0, u, 118.0, 150.0, 3.0)
    for sx in (-1.0, 1.0):                                       # canopy posts at the front corners
        kf.cyl("kiosk_post", "black", 300.0, sx * 330.0, 0.0, 330.0, 6.0)
    kf.box("kiosk_canopy", "black", 300.0, 0.0, 330.0, 348.0, 400.0, 760.0)
    kf.box("kiosk_canopy_glow", "soffit_glow", 300.0, 0.0, 324.0, 330.0, 380.0, 740.0)
    kf.box("kiosk_fascia", "black", 496.0, 0.0, 300.0, 368.0, 8.0, 760.0)
    kf.box("kiosk_band", "crown_glow", 503.0, 0.0, 292.0, 298.0, 8.0, 758.0)
    kf.text("kiosk_sign", name, 508.0, 0.0, 334.0, 18.0, (255, 214, 150), yaw=0.0)
    for u in (-180.0, 0.0, 180.0):                               # stools facing the counter
        kf.cyl("stool_post", "black", 330.0, u, 0.0, 62.0, 3.0)
        kf.cyl("stool_seat", "bench_wood", 330.0, u, 62.0, 70.0, 20.0)
    kf.light("kiosk_light", 100.0, 0.0, 260.0, 500.0, 1500.0)
    bump("bar kiosks")


def pergola_lounge(pf, rng):
    """A pergola lounge round a stone fire pit: four posts, side beams and a rafter roof, a ringed fire with a
    glowing ember bed and a warm light, and four benches facing the fire."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.cyl("perg_post", "black", sx * 380.0, sy * 380.0, 0.0, 320.0, 8.0)
    for sx in (-1.0, 1.0):
        pf.box("perg_beam", "dark_metal", sx * 380.0, 0.0, 320.0, 336.0, 12.0, 820.0)
    for k in range(5):
        pf.box("perg_rafter", "dark_metal", 0.0, -380.0 + k * 190.0, 336.0, 348.0, 820.0, 12.0)
    pf.cyl("perg_fire_ring", "stone", 0.0, 0.0, 0.0, 55.0, 95.0)
    pf.cyl("perg_fire_inner", "black", 0.0, 0.0, 50.0, 58.0, 68.0)
    pf.ell("perg_ember", "bulb_amber", 0.0, 0.0, 66.0, 58.0, 58.0, 12.0)
    pf.light("perg_fire", 0.0, 0.0, 120.0, 350.0, 900.0, (255, 150, 80))
    bench(pf, 260.0, 0.0, 0.0, 0.0)          # east bench faces -x, toward the fire
    bench(pf, -260.0, 0.0, 0.0, 180.0)       # west bench faces +x
    bench(pf, 0.0, 260.0, 0.0, 90.0)         # north bench faces -y
    bench(pf, 0.0, -260.0, 0.0, -90.0)       # south bench faces +y
    bump("pergolas")
    bump("fire pits")


# ================================================================== the Night Market kit
def stall(sf, rng, name, canopy_mk):
    """A 3.2 m market stall, its front (+x of sf) facing the aisle: four posts, a striped canopy, a
    counter with crates of goods, and a hanging name board on the canopy fascia."""
    for sx, sy in ((-110.0, -150.0), (-110.0, 150.0), (110.0, -150.0), (110.0, 150.0)):
        sf.box("stall_post", "dark_metal", sx, sy, 0.0, 266.0, 8.0, 8.0)
    sf.boxc("stall_canopy", canopy_mk, 0.0, 0.0, 268.0, 300.0, 380.0, 3.0, pitch=0.0, roll=0.0)
    sf.box("stall_valance", canopy_mk, 148.0, 0.0, 232.0, 266.0, 3.0, 360.0)
    for sy in (-150.0, 150.0):
        sf.boxc("stall_arm", "black", 0.0, sy, 250.0, 300.0, 3.0, 3.0, pitch=0.0)
    sf.box("stall_counter", "table_top", 40.0, 0.0, 86.0, 94.0, 120.0, 300.0)
    sf.box("stall_counter_front", "dark_metal", 96.0, 0.0, 0.0, 86.0, 8.0, 300.0)
    sf.box("stall_shelf", "table_top", -80.0, 0.0, 120.0, 126.0, 60.0, 280.0)
    for i in range(3):
        u = -100.0 + i * 100.0
        sf.box("stall_crate", "table_top", 40.0, u, 94.0, 118.0, 60.0, 80.0)
        goods = rng.choice(("leaf", "leaf2", "flower_red", "flower_white"))
        sf.ell("stall_goods", goods, 40.0, u, 128.0, 26.0, 32.0, 16.0)
        if i != 1:
            sf.box("stall_crate", "table_top", -80.0, u + 40.0, 126.0, 146.0, 50.0, 60.0)
            sf.ell("stall_goods", rng.choice(("leaf", "flower_red", "flower_white", "leaf2")),
                   -80.0, u + 40.0, 154.0, 20.0, 24.0, 12.0)
    sf.box("stall_board", "black", 148.0, 0.0, 150.0, 210.0, 4.0, 220.0)
    sf.box("stall_board_edge", "brass", 148.0, 0.0, 206.0, 210.0, 5.0, 222.0)
    sf.text("stall_sign", name, 151.0, 0.0, 180.0, 9.0, (255, 214, 150), yaw=0.0)
    sf.box("stall_glow", "soffit_glow", 0.0, 0.0, 262.0, 266.0, 200.0, 300.0)
    bump("stalls")


def food_counter(sf, rng, name):
    """A food counter: a dark front with a steel top, a menu board with the stall's name, stools, a heat strip."""
    sf.box("counter_front", "black", 0.0, 0.0, 0.0, 95.0, 90.0, 360.0)
    sf.box("counter_top", "steel", 0.0, 0.0, 95.0, 101.0, 110.0, 380.0)
    sf.box("counter_back", "int_food", -220.0, 0.0, 0.0, 300.0, 8.0, 360.0)
    sf.box("counter_shelf", "table_top", -200.0, 0.0, 140.0, 146.0, 40.0, 340.0)
    for i in range(4):
        u = -135.0 + i * 90.0
        sf.ell("counter_pot", "steel", -200.0, u, 168.0, 22.0, 22.0, 20.0)
    sf.box("menu_board", "black", -214.0, 0.0, 200.0, 290.0, 4.0, 220.0)
    sf.text("counter_sign", name, -210.0, 0.0, 245.0, 11.0, (255, 214, 150), yaw=0.0)
    sf.box("heat_strip", "soffit_glow", -40.0, 0.0, 210.0, 214.0, 30.0, 340.0)
    for sy in (-160.0, 160.0):
        sf.rod("heat_rod", "black", -40.0, sy, 155.0, 190.0, 2.5, pitch=90.0)
    for i in range(4):
        u = -135.0 + i * 90.0
        cf = sf.sub(90.0, u, 0.0)
        cf.cyl("stool_post", "black", 0.0, 0.0, 0.0, 62.0, 3.0)
        cf.cyl("stool_seat", "bench_wood", 0.0, 0.0, 62.0, 70.0, 20.0)
    bump("food counters")


def long_table(f, lx, ly, yaw, length=420.0):
    """A communal long table with two backless benches."""
    tf = f.sub(lx, ly, yaw)
    tf.box("hall_table", "table_top", 0.0, 0.0, 72.0, 78.0, length, 100.0)
    for sx in (-length / 2.0 + 30.0, length / 2.0 - 30.0):
        tf.box("hall_table_leg", "black", sx, 0.0, 0.0, 72.0, 8.0, 80.0)
    for sy in (-95.0, 95.0):
        tf.box("hall_bench", "bench_wood", 0.0, sy, 44.0, 50.0, length - 40.0, 32.0)
        for sx in (-length / 2.0 + 50.0, length / 2.0 - 50.0):
            tf.box("hall_bench_leg", "black", sx, sy, 0.0, 44.0, 6.0, 24.0)
    bump("long tables")


def market_hall(b, f, rng, pools, W=4600.0, D=2600.0):
    """The covered hall on a plinth-top frame f: steel columns and trusses, stone low walls with open entries,
    glass clerestory, a dark roof with a glowing monitor skylight, two stall aisles and lantern strings inside."""
    WALL = 700.0
    name = pools["hall"].pop()
    f.box("hall_floor", "interior_floor", 0.0, 0.0, 0.0, 4.0, W, D)
    # columns and trusses: seven bays along x
    nb = 7
    for i in range(nb + 1):
        xk = -W / 2.0 + 200.0 + (W - 400.0) * i / nb
        for sy in (-1.0, 1.0):
            f.box("hall_column", "steel", xk, sy * (D / 2.0 - 100.0), 4.0, WALL - 60.0, 30.0, 30.0)
            f.box("hall_bracket", "dark_metal", xk, sy * (D / 2.0 - 100.0), WALL - 90.0, WALL - 60.0, 44.0, 44.0)
        f.box("hall_truss", "dark_metal", xk, 0.0, WALL - 70.0, WALL - 50.0, 24.0, D - 120.0)
        f.box("hall_king", "dark_metal", xk, 0.0, WALL - 50.0, WALL + 120.0, 16.0, 16.0)
    for sy in (-1.0, 1.0):                       # purlins along x, resting on the truss tops
        for py in (0.0, sy * D / 4.0):
            f.box("hall_purlin", "dark_metal", 0.0, py, WALL - 50.0, WALL - 38.0, W - 200.0, 12.0)
    # long walls: low stone panels with three open entries each, glass band and frieze above
    entries = {1, 3, 5}
    for sy in (-1.0, 1.0):
        ff = f.sub(0.0, sy * D / 2.0, 90.0 if sy > 0 else -90.0)
        for i in range(nb):
            u0 = -W / 2.0 + 200.0 + (W - 400.0) * i / nb
            u1 = -W / 2.0 + 200.0 + (W - 400.0) * (i + 1) / nb
            uc = (u0 + u1) / 2.0
            if i in entries:
                ff.box("hall_lintel", "stone", 0.0, uc, 450.0, WALL, 40.0, u1 - u0 - 40.0)
                ff.box("hall_entry_glow", "soffit_glow", -6.0, uc, 444.0, 450.0, 8.0, u1 - u0 - 60.0)
            else:
                ff.box("hall_panel", "stone", 0.0, uc, 0.0, 420.0, 36.0, u1 - u0 - 40.0)
                ff.box("hall_glass", "shop_glass", -4.0, uc, 420.0, 640.0, 3.0, u1 - u0 - 60.0)
                for m in (-1.0, 0.0, 1.0):
                    ff.box("hall_mullion", "dark_metal", -4.0, uc + m * (u1 - u0 - 60.0) / 4.0, 420.0, 640.0,
                           5.0, 8.0)
                ff.box("hall_transom", "dark_metal", -4.0, uc, 524.0, 532.0, 5.0, u1 - u0 - 60.0)
                ff.box("hall_frieze", "stone_light", 0.0, uc, 640.0, WALL, 40.0, u1 - u0 - 40.0)
        ff.box("hall_fascia", "stone_light", 20.0, 0.0, 640.0, WALL, 12.0, W)
        ff.text("hall_sign", name, 27.0, 0.0, WALL - 32.0, 30.0, (255, 214, 150))
        ff.box("hall_sign_glow", "crown_glow", 20.0, 0.0, 636.0, 640.0, 8.0, W - 100.0)
    # gable ends: stone piers, full glass, a door, and the hall's mark on a board
    for sx in (-1.0, 1.0):
        ff = f.sub(sx * W / 2.0, 0.0, 0.0 if sx > 0 else 180.0)
        ff.box("hall_end_glass", "shop_glass", -2.0, 0.0, 60.0, 640.0, 3.0, D - 240.0)
        for k in range(12):
            u = -(D - 240.0) / 2.0 + 100.0 + ((D - 440.0) / 11.0) * k
            ff.box("hall_end_mull", "dark_metal", -1.0, u, 60.0, 640.0, 5.0, 8.0)
        ff.box("hall_end_transom", "dark_metal", -1.0, 0.0, 340.0, 348.0, 5.0, D - 240.0)
        for sy in (-1.0, 1.0):
            ff.box("hall_pier", "stone", 0.0, sy * (D / 2.0 - 60.0), 0.0, WALL, 40.0, 120.0)
        ff.box("hall_end_door", "dark_metal", 0.0, 0.0, 0.0, 300.0, 30.0, 220.0)
        ff.box("hall_end_door_glass", "shop_glass", 16.0, 0.0, 40.0, 280.0, 3.0, 180.0)
        ff.box("hall_end_board", "black", 20.0, 0.0, WALL - 90.0, WALL - 10.0, 8.0, 600.0)
        ff.text("hall_end_sign", name, 25.0, 0.0, WALL - 32.0, 20.0, (255, 214, 150))
    # roof: two slopes falling to ±y (positive roll drops the +y end), a glowing monitor on the ridge
    a = math.degrees(math.atan2(280.0, 1110.0))
    sl = math.hypot(1110.0, 280.0) + 10.0
    for sy in (-1.0, 1.0):
        f.boxc("hall_roof", "roof_dark", 0.0, sy * 805.0, 840.0, W + 240.0, sl, 10.0, roll=sy * a)
        for k in range(12):                       # standing seams up each slope, 3 cm proud of the sheet
            f.boxc("hall_seam", "roof_metal", -W / 2.0 + 200.0 + ((W - 400.0) / 11.0) * k, sy * 805.0, 846.0,
                   8.0, sl - 20.0, 4.0, roll=sy * a)
        f.box("hall_eave", "roof_metal", 0.0, sy * (D / 2.0 + 55.0), 694.0, 706.0, W + 240.0, 14.0)
    f.box("hall_ridge", "roof_metal", 0.0, 0.0, 972.0, 986.0, W + 240.0, 60.0)
    f.box("hall_monitor", "window_lit", 0.0, 0.0, 960.0, 1070.0, W - 600.0, 560.0)
    for i in range(9):
        u = -(W - 600.0) / 2.0 + 100.0 + ((W - 800.0) / 8.0) * i
        for sy in (-1.0, 1.0):
            f.box("hall_monitor_mull", "dark_metal", u, sy * 282.0, 960.0, 1070.0, 10.0, 6.0)
    f.box("hall_mcap", "roof_dark", 0.0, 0.0, 1070.0, 1084.0, W - 560.0, 600.0)
    # aisles: two stall rows facing the centre aisle, lantern strings over each aisle
    for sy in (-1.0, 1.0):
        yaw = 90.0 if sy < 0 else -90.0
        for i in range(5):
            lx = -1760.0 + i * 880.0
            stall(f.sub(lx, sy * 560.0, yaw), rng, pools["stall"].pop(),
                  rng.choice(("awning_cream", "awning_red", "awning_green")))
    x0, y0 = f.world(-2200.0, 0.0)
    x1, y1 = f.world(2200.0, 0.0)
    lantern_run(b, x0, y0, f.oz + 560.0, x1, y1, f.oz + 560.0, sag=70.0)
    f.light("hall_light_w", -1150.0, 0.0, 560.0, 700.0, 2600.0)
    f.light("hall_light_e", 1150.0, 0.0, 560.0, 700.0, 2600.0)
    bump("market halls")


def lane_arch(f, rng, lx, name, yaw):
    """A lit entry arch over the food lane: two stone piers, a steel beam, hanging lanterns and the lane's name
    on a board facing outward along the lane."""
    for sy in (-1.0, 1.0):
        f.box("arch_pier", "stone_light", lx, sy * 1250.0, 0.0, 620.0, 120.0, 120.0)
        f.box("arch_cap", "stone", lx, sy * 1250.0, 620.0, 650.0, 150.0, 150.0)
        f.box("arch_lantern", "lantern", lx, sy * 1250.0, 420.0, 500.0, 60.0, 60.0)
    f.box("arch_beam", "dark_metal", lx, 0.0, 620.0, 660.0, 120.0, 2620.0)
    f.box("arch_beam_glow", "soffit_glow", lx, 0.0, 614.0, 620.0, 60.0, 2500.0)
    f.box("arch_sign_board", "black", lx, 0.0, 500.0, 620.0, 6.0, 2000.0)
    out = 4.0 if yaw == 0.0 else -4.0
    f.text("arch_sign", name, lx + out, 0.0, 560.0, 34.0, (255, 196, 130), yaw=yaw)
    for i in range(3):
        u = -800.0 + i * 800.0
        f.cyl("arch_drop", "black", lx, u, 560.0, 614.0, 1.8)
        f.ell("arch_lantern", "bulb_amber" if i % 2 else "bulb_warm", lx, u, 526.0, 26.0, 26.0, 32.0)
    bump("lane arches")


def pavilion(f, rng):
    """A small open lantern pavilion: a stone deck, slim columns, a flat roof with a glowing edge, hanging lanterns."""
    W, D = 900.0, 700.0
    f.box("pav_deck", "pavers_light", 0.0, 0.0, 0.0, 18.0, W, D)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("pav_column", "steel", sx * (W / 2.0 - 60.0), sy * (D / 2.0 - 60.0), 18.0, 420.0, 24.0, 24.0)
    f.box("pav_roof", "roof_dark", 0.0, 0.0, 420.0, 446.0, W + 80.0, D + 80.0)
    f.box("pav_glow", "soffit_glow", 0.0, 0.0, 414.0, 420.0, W - 40.0, D - 40.0)
    f.box("pav_fascia", "dark_metal", 0.0, 0.0, 446.0, 470.0, W + 80.0, D + 80.0)
    for i in range(3):
        u = -260.0 + i * 260.0
        f.cyl("pav_drop", "black", u, 0.0, 360.0, 414.0, 1.8)
        f.ell("pav_lantern", "bulb_amber" if i % 2 else "bulb_warm", u, 0.0, 326.0, 26.0, 26.0, 32.0)
    bench(f, 0.0, 0.0, 18.0, 0.0)
    bump("pavilions")


def pond(f, rng, r=550.0):
    """A round pond: a stone rim, still water, a centre jet and a warm light on the water."""
    f.cyl("pond_rim", "stone", 0.0, 0.0, 0.0, 60.0, r)
    f.cyl("pond_water", "water", 0.0, 0.0, 48.0, 56.0, r - 40.0)
    f.cyl("pond_jet_base", "stone", 0.0, 0.0, 56.0, 110.0, 60.0)
    f.cyl("pond_jet", "jet", 0.0, 0.0, 110.0, 260.0, 14.0)
    f.ell("pond_foam", "flower_white", 0.0, 0.0, 112.0, 70.0, 70.0, 18.0)
    f.light("pond_light", 0.0, 0.0, 200.0, 450.0, 1400.0, (255, 220, 180))
    bump("ponds")


# ================================================================== the blocks
SW_D = 1500.0         # loft slab depth (cm)
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0                       # forecourt paving starts here: past the wall's plinth rim and claim
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge: its tiles overrun their cell by 2 cm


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


def side_yaws(fy):
    return {"front": fy, "left": fy + 90.0, "back": fy + 180.0, "right": fy - 90.0}


def build_night_market(b, clear, rng, block, fy, pools):
    """A covered market hall on a plinth at the block centre, court stall rows and tables round it."""
    cx, cy = block_inner(block)
    spots = [(cx, cy), (cx - 900.0, cy), (cx + 900.0, cy), (cx, cy - 900.0), (cx, cy + 900.0)]
    s = find_lot(clear, spots, 4800.0, 2800.0, 1400.0, fy, f"market hall on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    market_hall(b, f, rng, pools)
    # Fix (b): the entrance steps are checked and built before the hall's claim exists. The claim runs
    # 20 cm past the plinth while the steps start 4 cm out, so claiming first rejects the steps outright.
    steps_down(f, clear, s, 1.0, 500.0, what=f"hall steps {block}")
    steps_down(f, clear, s, -1.0, 500.0, what=f"hall steps {block}")
    claim_site(clear, s, 20.0)
    # court stall rows facing the hall and table rows between them, kept clear of the hall's claim
    for side, yaw in side_yaws(fy).items():
        cf = Frame(b, cx, cy, 0.0, yaw)
        for u in (-1800.0, -600.0, 600.0, 1800.0):
            z = spot_ok(clear, cf, 2450.0, u, 170.0, 200.0, 380.0, f"court stall {block}")
            if z is not None:
                stall(Frame(b, *cf.world(2450.0, u), z, yaw + 180.0), rng, pools["stall"].pop(),
                      rng.choice(("awning_cream", "awning_red", "awning_green")))
        for v in (-1200.0, 0.0, 1200.0):
            z = spot_ok(clear, cf, 2000.0, v, 140.0, 140.0, 300.0, f"court table {block}")
            if z is not None:
                bistro_set(Frame(b, *cf.world(2000.0, v), z, yaw), rng, 0.0, 0.0, 0.0,
                           umbrella="umbrella", chairs=rng.choice((2, 3)))
    forecourt(b, clear, rng, block, fy)
    log(f"market hall on {block}: hall, court stalls and tables")
    return True


def build_food_hall(b, clear, rng, block, fy, pools):
    """A two-storey food hall with counters, long tables, a mezzanine and a roof terrace, plus an outdoor terrace."""
    cx, cy = block_inner(block)
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy - 800.0), (cx, cy + 800.0)]
    W, D = 4200.0, 2400.0
    s = find_lot(clear, spots, W, D, 1500.0, fy, f"food hall on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["food"].pop()
    f.box("fh_floor", "interior_floor", 0.0, 0.0, 0.0, 4.0, W, D)
    # ground floor: stone piers and a glass front with two entries, counters along the back and sides
    ff = f.sub(0.0, D / 2.0, 90.0)
    nb = 5
    bw = (W - 200.0) / nb
    for i in range(nb):
        u0 = -W / 2.0 + 100.0 + bw * i + 14.0
        u1 = u0 + bw - 28.0
        uc = (u0 + u1) / 2.0
        shopfront(ff, rng, u0, u1, 0.0, FLOOR_G - 90.0, interior="int_food", recess=30.0, room=ROOM,
                  door_at=uc if i % 2 == 0 else None)
        awning(ff, uc, u1 - u0 + 16.0, FLOOR_G - 100.0, rng.choice(("awning_red", "awning_cream", "awning_green")))
    ff.box("fh_fascia", "stone_light", 6.0, 0.0, FLOOR_G - 90.0, FLOOR_G - 16.0, 12.0, W)
    ff.text("fh_sign", name, 13.0, 0.0, FLOOR_G - 54.0, 22.0, (255, 214, 150))
    ff.box("fh_sign_glow", "crown_glow", 6.0, 0.0, FLOOR_G - 94.0, FLOOR_G - 90.0, 8.0, W - 100.0)
    for sx in (-1.0, 1.0):
        ef = f.sub(sx * W / 2.0, 0.0, 0.0 if sx > 0 else 180.0)
        ef.box("fh_end_glass", "shop_glass", -2.0, 0.0, 60.0, FLOOR_G - 90.0, 3.0, D - 200.0)
        ef.box("fh_end_pier", "stone", 0.0, 0.0, 0.0, FLOOR_G - 90.0, 40.0, 140.0)
    bf = f.sub(0.0, -D / 2.0, -90.0)
    bf.box("fh_back", "stone", 0.0, 0.0, 0.0, FLOOR_G - 90.0, 40.0, W)
    for i in range(4):
        u = -W / 2.0 + 500.0 + (W - 1000.0) * i / 3.0
        food_counter(f.sub(u, -D / 2.0 + 250.0, 90.0), rng, pools["food"].pop())
    for i in range(2):
        u = -W / 2.0 + 700.0 + (W - 1400.0) * i
        food_counter(f.sub(u, -D / 2.0 + 260.0, 90.0), rng, pools["food"].pop())
    for i in range(3):
        long_table(f, -1100.0 + i * 1100.0, 100.0, 0.0)
    x0, y0 = f.world(-1500.0, 100.0)
    x1, y1 = f.world(1500.0, 100.0)
    lantern_run(b, x0, y0, f.oz + 480.0, x1, y1, f.oz + 480.0, sag=60.0)
    f.light("fh_light_w", -1000.0, 100.0, 440.0, 650.0, 2400.0)
    f.light("fh_light_e", 1000.0, 100.0, 440.0, 650.0, 2400.0)
    # mezzanine over the back half with a railing, tables and a stair up
    f.box("fh_mez", "concrete", 0.0, -575.0, FLOOR_G - 90.0, FLOOR_G - 60.0, W - 200.0, 1150.0)
    f.box("fh_mez_edge", "dark_metal", 0.0, 0.0, FLOOR_G - 60.0, FLOOR_G + 40.0, 10.0, W - 200.0)
    for i in range(12):
        u = -(W - 200.0) / 2.0 + 60.0 + ((W - 320.0) / 11.0) * i
        f.box("fh_rail", "dark_metal", u, 0.0, FLOOR_G - 60.0, FLOOR_G + 40.0, 5.0, 5.0)
    for i in range(3):
        long_table(f.sub(0.0, -D / 4.0, 0.0, FLOOR_G - 60.0), -1100.0 + i * 1100.0, 0.0, 0.0)
    for k in range(9):                        # straight stair flight up to the mezzanine along the west end
        f.box("fh_stair", "stone_light", -W / 2.0 + 200.0 + k * 62.0, -D / 2.0 + 300.0, k * 46.0, (k + 1) * 46.0,
              62.0, 220.0)
    # setback upper floor, its glass front at y 200, and a roof sign standing on the parapet
    f.box("fh_upper", "render", 0.0, -350.0, FLOOR_G - 60.0, FLOOR_G + 320.0, W - 800.0, D - 1300.0)
    for i in range(8):
        u = -(W - 800.0) / 2.0 + 260.0 + ((W - 1320.0) / 7.0) * i
        uf = f.sub(u, 200.0, 90.0)
        uf.box("fh_win", "window_lit" if rng.random() < 0.5 else "window_dark", 1.2, 0.0, FLOOR_G + 40.0,
               FLOOR_G + 240.0, 2.0, 150.0)
        uf.box("fh_sill", "stone_light", 6.0, 0.0, FLOOR_G + 28.0, FLOOR_G + 40.0, 12.0, 170.0)
    for sx in (-1.0, 1.0):                        # punched windows on the setback ends
        ef = f.sub(sx * (W - 800.0) / 2.0, -350.0, 0.0 if sx > 0 else 180.0)
        for i in range(3):
            u = -260.0 + i * 260.0
            ef.box("fh_win", "window_dim" if rng.random() < 0.5 else "window_dark", 1.2, u, FLOOR_G + 40.0,
                   FLOOR_G + 240.0, 2.0, 150.0)
            ef.box("fh_sill", "stone_light", 6.0, u, FLOOR_G + 28.0, FLOOR_G + 40.0, 12.0, 170.0)
    bf2 = f.sub(0.0, -900.0, -90.0)               # dim windows on the setback back wall
    for i in range(8):
        u = -(W - 800.0) / 2.0 + 260.0 + ((W - 1320.0) / 7.0) * i
        bf2.box("fh_win", "window_dim", 1.2, u, FLOOR_G + 40.0, FLOOR_G + 240.0, 2.0, 150.0)
    f.box("fh_cornice", "stone_light", 0.0, -350.0, FLOOR_G + 320.0, FLOOR_G + 344.0, W - 760.0, D - 1260.0)
    f.box("fh_parapet", "render", 0.0, -350.0, FLOOR_G + 344.0, FLOOR_G + 434.0, W - 760.0, D - 1260.0)
    f.box("fh_roof_sign_back", "black", 0.0, -350.0, FLOOR_G + 434.0, FLOOR_G + 534.0, 6.0, 1500.0)
    f.text("fh_roof_sign", name, 0.0, -346.0, FLOOR_G + 484.0, 26.0, (255, 214, 150), yaw=90.0)
    claim_site(clear, s, 20.0)
    # outdoor terrace in front of the glass: tables with umbrellas and lantern posts
    cf = Frame(b, cx, cy, 0.0, fy)
    for i, u in enumerate((-1500.0, -500.0, 500.0, 1500.0)):
        z = spot_ok(clear, cf, D / 2.0 + RIM + 500.0, u, 150.0, 150.0, 300.0, f"food terrace table {block}")
        if z is not None:
            bistro_set(Frame(b, *cf.world(D / 2.0 + RIM + 500.0, u), z, fy), rng, 0.0, 0.0, 0.0,
                       umbrella="umbrella", chairs=3)
    forecourt(b, clear, rng, block, fy)
    log(f"food hall on {block}: {name}, counters, mezzanine, terrace")
    return True


def build_food_lane(b, clear, rng, block, fy, pools):
    """A pedestrian food lane along the block: two stall rows, tables, lantern strings overhead, entry arches."""
    cx, cy = block_inner(block)
    W, D = 5600.0, 2400.0
    s = find_lot(clear, [(cx, cy)], W, D, 1400.0, fy, f"food lane on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["lane"].pop()
    f.box("lane_floor", "pavers_light", 0.0, 0.0, 0.0, 3.0, W, D)
    f.box("lane_inlay", "pavers", 0.0, 0.0, 3.0, 5.0, W - 400.0, 120.0)
    for sy in (-1.0, 1.0):
        yaw = 90.0 if sy < 0 else -90.0
        for i in range(6):
            lx = -2200.0 + i * 880.0
            stall(f.sub(lx, sy * 700.0, yaw), rng, pools["stall"].pop(),
                  rng.choice(("awning_red", "awning_cream", "awning_green")))
        for i in range(5):
            lx = -1760.0 + i * 880.0
            long_table(f, lx, sy * 240.0, 90.0, length=360.0)
    tops = []
    for i in range(7):
        lx = -2640.0 + i * 880.0
        for sy in (-1.0, 1.0):
            f.cyl("lane_pole", "black", lx, sy * 1100.0, 3.0, 503.0, 5.0)
            f.cyl("lane_collar", "brass", lx, sy * 1100.0, 489.0, 497.0, 7.0)
            tops.append(f.world(lx, sy * 1100.0))
    for i in range(6):
        x0, y0 = tops[2 * i]
        x1, y1 = tops[2 * i + 1]
        lantern_run(b, x0, y0, f.oz + 503.0, x1, y1, f.oz + 503.0, sag=70.0)
    x0, y0 = f.world(-2200.0, 0.0)
    x1, y1 = f.world(2200.0, 0.0)
    lantern_run(b, x0, y0, f.oz + 460.0, x1, y1, f.oz + 460.0, sag=60.0, every=3)
    lane_arch(f, rng, -W / 2.0 + 150.0, name, 180.0)
    lane_arch(f, rng, W / 2.0 - 150.0, name, 0.0)
    f.light("lane_light_w", -1400.0, 0.0, 440.0, 600.0, 2200.0)
    f.light("lane_light_e", 1400.0, 0.0, 440.0, 600.0, 2200.0)
    for sx in (-1.0, 1.0):
        tf = f.sub(sx * (W / 2.0 - 500.0), 0.0, 0.0)
        tree(tf, rng, 0.0, 0.0, 3.0, rng.uniform(800.0, 1000.0))
    claim_site(clear, s, 20.0)
    forecourt(b, clear, rng, block, fy)
    log(f"food lane on {block}: {name}, 12 stalls, tables, lantern strings, arches")
    return True


def loft_row(f, rng, ly, facing, pools):
    """One five-storey loft slab along x at local ly, its shopfront face toward `facing` (+1 faces +y)."""
    W, D = 5200.0, SW_D
    H = FLOOR_G + 4 * FLOOR_U
    nb = 4
    bw = (W - 160.0) / nb
    ff = f.sub(0.0, ly + facing * D / 2.0, 90.0 if facing > 0 else -90.0)
    # Fix (a), no full-size core cube: the ground-floor core is a rear block whose front sits SHOP_BACK
    # behind the face (past the glass recess, the lit shop room and its back wall, as r2_oldtown insets its
    # bldg_core), with full-depth piers between the shopfront bays and end walls closing the front strip,
    # so the recessed shopfront glass, rooms and doors show instead of solid render.
    SHOP_BACK = 32.0 + ROOM + 30.0   # glass recess + lit room + back wall
    f.box("loft_core", "render", 0.0, ly - facing * SHOP_BACK / 2.0, 0.0, FLOOR_G, W, D - SHOP_BACK)
    for i in range(nb + 1):          # piers at every bay line, flush with the face, buried 10 cm into the rear block
        ff.box("loft_core_pier", "render", -SHOP_BACK / 2.0 - 5.0, -W / 2.0 + 80.0 + bw * i, 0.0,
               FLOOR_G - 80.0, SHOP_BACK + 10.0, 44.0)
    for sx in (-1.0, 1.0):           # end walls close the front strip; outer face 2 cm back so it
        f.box("loft_core_end", "render", sx * (W / 2.0 - 47.0),   # shares no plane with the rear block's end face
              ly + facing * (D / 2.0 - SHOP_BACK / 2.0 - 21.0), 0.0, FLOOR_G - 80.0, 90.0, SHOP_BACK + 38.0)
    f.box("loft_body", "render", 0.0, ly, FLOOR_G, H, W, D)
    for i in range(nb):
        u0 = -W / 2.0 + 80.0 + bw * i + 14.0
        u1 = u0 + bw - 28.0
        uc = (u0 + u1) / 2.0
        shopfront(ff, rng, u0, u1, 0.0, FLOOR_G - 80.0, interior=rng.choice(("int_shop", "int_cafe", "int_food")),
                  recess=32.0, room=ROOM, door_at=uc if i % 2 == 0 else None)
        awning(ff, uc, u1 - u0 + 16.0, FLOOR_G - 92.0, rng.choice(("awning_cream", "awning_red", "awning_green")))
        if i:
            ff.box("loft_pier", "stone", 6.0, u0 - 7.0, 0.0, FLOOR_G - 80.0, 14.0, 42.0)
    ff.box("loft_fascia", "stone_light", 6.0, 0.0, FLOOR_G - 80.0, FLOOR_G - 6.0, 12.0, W)
    nm = pools["shop"].pop()
    ff.text("loft_sign", nm, 13.0, 0.0, FLOOR_G - 44.0, 15.0, (255, 214, 150))
    hanging_sign(ff, nm, -W / 2.0 + 200.0, FLOOR_G + 120.0, (255, 214, 150))
    wall_lamp(ff, W / 2.0 - 300.0, FLOOR_G - 10.0, glow=(rng.random() < 0.4))
    bf = f.sub(0.0, ly - facing * D / 2.0, -90.0 if facing > 0 else 90.0)
    for i in range(6):
        u = -W / 2.0 + 400.0 + (W - 800.0) * i / 5.0
        bf.box("loft_back_win", "window_dim", 1.2, u, 120.0, 320.0, 2.0, 130.0)
        bf.box("loft_back_sill", "stone_light", 6.0, u, 108.0, 120.0, 12.0, 150.0)
    for fl in range(1, 5):
        z = FLOOR_G + (fl - 1) * FLOOR_U + 60.0
        for i in range(12):
            u = -W / 2.0 + 220.0 + (W - 440.0) * i / 11.0
            win = "window_lit" if rng.random() < 0.4 else ("window_dim" if rng.random() < 0.6 else "window_dark")
            ff.box("loft_win", win, 1.2, u, z, z + 200.0, 2.0, 120.0)
            ff.box("loft_mull", "dark_metal", 2.6, u, z, z + 200.0, 3.0, 6.0)
            ff.box("loft_sill", "stone_light", 8.0, u, z - 12.0, z, 16.0, 140.0)
            if fl >= 2 and i % 2 == 0:
                ff.box("loft_juliet_slab", "dark_metal", 16.0, u, z - 6.0, z, 32.0, 150.0)
                ff.box("loft_juliet", "dark_metal", 30.0, u, z - 6.0, z + 90.0, 4.0, 150.0)
                ff.box("loft_juliet_rail", "dark_metal", 32.0, u, z + 90.0, z + 96.0, 8.0, 150.0)
                for sx in (-1.0, 1.0):
                    ff.box("loft_juliet_side", "dark_metal", 32.0, u + sx * 73.0, z - 6.0, z + 96.0, 8.0, 4.0)
        ff.box("loft_band", "stone_light", 4.0, 0.0, z + 210.0, z + 222.0, 8.0, W)
    ff.box("loft_cornice", "stone_light", 4.0, 0.0, H - 20.0, H, 16.0, W + 16.0)
    f.box("loft_parapet", "render", 0.0, ly, H, H + 90.0, W + 16.0, D + 16.0)
    for i in range(3):
        lx = -W / 2.0 + 800.0 + (W - 1600.0) * i / 2.0
        f.box("loft_bulkhead", "render", lx, ly, H + 90.0, H + 340.0, 500.0, 300.0)
        f.box("loft_bulkhead_cap", "roof_metal", lx, ly, H + 340.0, H + 352.0, 520.0, 320.0)
    for i in range(4):
        lx = -W / 2.0 + 500.0 + (W - 1000.0) * i / 3.0
        f.box("loft_roof_box", "planter", lx, ly + facing * (D / 2.0 - 120.0), H + 90.0, H + 150.0, 220.0, 80.0)
        f.ell("loft_roof_green", "box_leaf", lx, ly + facing * (D / 2.0 - 120.0), H + 190.0, 100.0, 36.0, 40.0)
    return nm


def build_lofts(b, clear, rng, block, fy, pools):
    """Two market loft slabs facing a planted court with trees, tables and festoon strings."""
    cx, cy = block_inner(block)
    s = find_lot(clear, [(cx, cy)], 5600.0, 4200.0, 2300.0, fy, f"market lofts on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("court_pave", "pavers", 0.0, 0.0, 0.0, 2.0, 5600.0, 1100.0)
    f.box("court_lawn", "lawn", 0.0, 0.0, 2.0, 4.0, 2000.0, 800.0)
    nm1 = loft_row(f, rng, 1350.0, -1.0, pools)
    nm2 = loft_row(f, rng, -1350.0, 1.0, pools)
    for i in range(4):
        lx = -1500.0 + i * 1000.0
        tree(f, rng, lx, 0.0, 4.0, rng.uniform(850.0, 1050.0))
    for i in range(3):
        bistro_set(f, rng, -1100.0 + i * 1100.0, 0.0, 4.0, umbrella="umbrella", chairs=rng.choice((2, 3)))
    tops = []
    for lx in (-2100.0, 0.0, 2100.0):
        for sy in (-1.0, 1.0):
            f.cyl("court_pole", "black", lx, sy * 500.0, 2.0, 452.0, 5.0)
            tops.append(f.world(lx, sy * 500.0))
    for i in range(3):
        x0, y0 = tops[2 * i]
        x1, y1 = tops[2 * i + 1]
        lantern_run(b, x0, y0, f.oz + 452.0, x1, y1, f.oz + 452.0, sag=60.0)
    f.light("court_light", 0.0, 0.0, 420.0, 550.0, 2000.0)
    claim_site(clear, s, 20.0)
    forecourt(b, clear, rng, block, fy)
    log(f"market lofts on {block}: {nm1} / {nm2}, court trees, tables, lantern strings")
    return True


def build_park(b, clear, rng, block, fy, pools):
    """A lantern garden: a round pond with a jet, a ring path, lawns with specimen trees, a pavilion."""
    cx, cy = block_inner(block)
    s = find_lot(clear, [(cx, cy)], 5200.0, 5200.0, 1600.0, fy, f"lantern garden on {block}", slope=300.0)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["garden"].pop()
    f.box("garden_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, 5200.0, 5200.0)
    f.box("garden_inlay", "pavers", 0.0, 0.0, 2.0, 4.0, 2000.0, 120.0)
    f.box("garden_inlay", "pavers", 0.0, 0.0, 2.0, 4.0, 120.0, 2000.0)
    pond(f, rng)
    for a in (45.0, 135.0, 225.0, 315.0):
        lx, ly = rel(0.0, 0.0, a, 900.0, 0.0)
        bench(f, lx, ly, 2.0, a + 180.0)
        lx, ly = rel(0.0, 0.0, a + 22.5, 1500.0, 0.0)
        lantern_post(f, lx, ly, 2.0)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            f.box("garden_lawn", "lawn", qx * 1550.0, qy * 1550.0, 2.0, 4.5, 1900.0, 1900.0)
            placed = 0
            for _ in range(8):                    # two specimen trees per lawn, never on the pavilion
                if placed >= 2:
                    break
                lx = qx * rng.uniform(900.0, 2100.0)
                ly = qy * rng.uniform(900.0, 2100.0)
                if abs(lx + 1500.0) < 750.0 and abs(ly + 1500.0) < 700.0:
                    continue
                tree(f, rng, lx, ly, 4.0, rng.uniform(950.0, 1300.0),
                     leaf=rng.choice(("leaf", "leaf2")), grate=False)
                placed += 1
            f.box("garden_hedge", "box_leaf", qx * 650.0, qy * 1550.0, 2.0, 84.0, 60.0, 1900.0)
            f.box("garden_hedge", "box_leaf", qx * 1550.0, qy * 650.0, 2.0, 84.0, 1900.0, 60.0)
    pavilion(f.sub(-1500.0, -1500.0, 0.0, 2.0), rng)
    f.text("garden_sign", name, 0.0, 2481.0, 110.0, 22.0, (255, 214, 150), yaw=90.0)
    f.box("garden_sign_stone", "stone_light", 0.0, 2450.0, 2.0, 200.0, 700.0, 60.0)
    claim_site(clear, s, 20.0)
    forecourt(b, clear, rng, block, fy)
    log(f"lantern garden on {block}: {name}, pond, pavilion, lawns, lantern posts")
    return True


def build_plaza_block(b, clear, rng, block, fy, pools):
    """A hangout plaza (job 314: no garage): the lantern garden with its north-east quadrant lawn paved as a
    terrace carrying a bar kiosk, a pergola lounge round a fire pit, cafe tables, planters and festoon lights."""
    cx, cy = block_inner(block)
    s = find_lot(clear, [(cx, cy)], 5200.0, 5200.0, 1600.0, fy, f"hangout plaza on {block}", slope=300.0)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["garden"].pop()
    bar = pools["food"].pop()
    f.box("garden_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, 5200.0, 5200.0)
    f.box("garden_inlay", "pavers", 0.0, 0.0, 2.0, 4.0, 2000.0, 120.0)
    f.box("garden_inlay", "pavers", 0.0, 0.0, 2.0, 4.0, 120.0, 2000.0)
    pond(f, rng)
    for a in (135.0, 225.0, 315.0):           # the 45-degree bench would stand on the terrace: skipped
        lx, ly = rel(0.0, 0.0, a, 900.0, 0.0)
        bench(f, lx, ly, 2.0, a + 180.0)
    for a in (67.5, 157.5, 247.5, 337.5):
        lx, ly = rel(0.0, 0.0, a, 1500.0, 0.0)
        lantern_post(f, lx, ly, 2.0)
    for qx, qy in ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0)):
        f.box("garden_lawn", "lawn", qx * 1550.0, qy * 1550.0, 2.0, 4.5, 1900.0, 1900.0)
        placed = 0
        for _ in range(8):                    # two specimen trees per lawn, never on the pavilion
            if placed >= 2:
                break
            lx = qx * rng.uniform(900.0, 2100.0)
            ly = qy * rng.uniform(900.0, 2100.0)
            if abs(lx + 1500.0) < 750.0 and abs(ly + 1500.0) < 700.0:
                continue
            tree(f, rng, lx, ly, 4.0, rng.uniform(950.0, 1300.0),
                 leaf=rng.choice(("leaf", "leaf2")), grate=False)
            placed += 1
        f.box("garden_hedge", "box_leaf", qx * 650.0, qy * 1550.0, 2.0, 84.0, 60.0, 1900.0)
        f.box("garden_hedge", "box_leaf", qx * 1550.0, qy * 650.0, 2.0, 84.0, 1900.0, 60.0)
    # the north-east quadrant is the terrace: its top stands 3 cm proud of the garden paving
    f.box("plaza_terrace", "pavers_light", 1550.0, 1550.0, 1.0, 5.0, 1800.0, 1800.0)
    bar_kiosk(f.sub(1550.0, 2160.0, -90.0, 5.0), rng, bar)      # front faces -y, onto the terrace
    pergola_lounge(f.sub(1200.0, 1100.0, 0.0, 5.0), rng)
    bistro_set(f, rng, 2050.0, 950.0, 5.0, umbrella="umbrella", chairs=3)
    bistro_set(f, rng, 2050.0, 1600.0, 5.0, umbrella="umbrella", chairs=3)
    topiary(f, 1100.0, 1900.0, 5.0, kind=1)                    # cones flanking the kiosk front
    topiary(f, 2000.0, 1900.0, 5.0, kind=1)
    planter_bed(f.sub(2330.0, 1200.0, 90.0, 5.0), rng, 0.0, 0.0, 0.0, 500.0, 70.0,
                flowers="flower_white")
    planter_bed(f.sub(2330.0, 1800.0, 90.0, 5.0), rng, 0.0, 0.0, 0.0, 500.0, 70.0,
                flowers="flower_red")
    tops = []
    for lx, ly in ((760.0, 760.0), (2340.0, 760.0), (2340.0, 2340.0), (760.0, 2340.0)):
        lamp_post(f, lx, ly, 5.0)
        wx, wy = f.world(lx, ly)
        tops.append((wx, wy))
    for (x0, y0), (x1, y1) in zip(tops, tops[1:] + tops[:1]):
        festoon(b, x0, y0, f.oz + 425.0, x1, y1, f.oz + 425.0, sag=60.0)
    pavilion(f.sub(-1500.0, -1500.0, 0.0, 2.0), rng)
    f.text("garden_sign", name, 0.0, 2481.0, 110.0, 22.0, (255, 214, 150), yaw=90.0)
    f.box("garden_sign_stone", "stone_light", 0.0, 2450.0, 2.0, 200.0, 700.0, 60.0)
    claim_site(clear, s, 20.0)
    forecourt(b, clear, rng, block, fy)
    log(f"hangout plaza on {block}: {name}, bar {bar}, kiosk, pergola lounge, tables, festoons")
    return True


# ------------------------------------------------------------------ the forecourt: the 15 m band
def forecourt(b, clear, rng, block, fy):
    """One block's 15 m band between the buildable square and the block line: paving out to job 190's
    sidewalk, street trees, glowing lantern posts, benches and planter beds. Each side owns the corner square
    on its +y hand, so the four sides cover all four corners exactly once."""
    cx, cy = block_inner(block)
    for side, yaw in side_yaws(fy).items():
        f = Frame(b, cx, cy, 0.0, yaw)
        line = OP.EDGE_KEEP + HALF - LINE_KEEP
        # paving runs in from HALF - 100 (tiles hitting the plinth are rejected by the clearance check, so the
        # paving meets each building's plinth with no bare ring) out to PAVE_LINE, owning the corner on its +y hand
        pave_strip(b, clear, f, HALF - 100.0, PAVE_LINE, -FACE, PAVE_LINE, mk="pavers", tile=240.0)
        u = -HALF + 450.0
        k = 0
        while u < HALF - 300.0:                     # street trees, 9 m apart, every other one
            if k % 2 == 0:
                z = spot_ok(clear, f, line - 400.0, u, 110.0, 110.0, 1150.0, f"street tree {block}")
                if z is not None:
                    tree(Frame(b, *f.world(line - 400.0, u), z, yaw), rng, 0.0, 0.0, 0.0,
                         rng.uniform(850.0, 1050.0))
            u += 450.0
            k += 1
        u = -HALF + 700.0
        while u < HALF - 500.0:                     # lantern posts along the walk
            z = spot_ok(clear, f, line - 700.0, u, 40.0, 40.0, 520.0, f"lantern post {block}")
            if z is not None:
                lantern_post(Frame(b, *f.world(line - 700.0, u), z, yaw), 0.0, 0.0, 0.0)
            u += 1400.0
        u = -HALF + 200.0
        while u + 600.0 <= HALF - 200.0:            # planter beds by the kerb, between the trees
            uc = u + 300.0
            z = spot_ok(clear, f, line - 90.0, uc, 40.0, 300.0, 120.0, f"planter bed {block}")
            if z is not None:
                planter_bed(Frame(b, *f.world(line - 90.0, uc), z, yaw + 90.0), rng, 0.0, 0.0, 0.0, 600.0, 70.0)
            u += 750.0
        u = -HALF + 700.0
        while u < HALF - 500.0:                     # benches facing the street
            z = spot_ok(clear, f, line - 1050.0, u, 100.0, 30.0, 120.0, f"bench {block}")
            if z is not None:
                bench(Frame(b, *f.world(line - 1050.0, u), z, yaw), 0.0, 0.0, 0.0, 180.0)
            u += 1400.0


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district. The food hall is then forced onto the
    block nearest the district centre as the anchor, the way the clock tower anchors Old Town."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    anchor = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                   block_inner(bl)[1] - centre[1]))
    if out.get(anchor) != "food_hall":
        other = next(bl for bl in out if out[bl] == "food_hall")
        out[anchor], out[other] = "food_hall", out[anchor]
    return out, counts


def build_block(b, clear, rng, block, use, pools, centre):
    """One block by its use. Returns True when something was built."""
    fy = front_yaw(block)
    if use == "night_market":
        return build_night_market(b, clear, rng, block, fy, pools)
    if use == "food_hall":
        return build_food_hall(b, clear, rng, block, fy, pools)
    if use == "street_food_lane":
        return build_food_lane(b, clear, rng, block, fy, pools)
    if use == "market_lofts":
        return build_lofts(b, clear, rng, block, fy, pools)
    if use == "park":
        return build_park(b, clear, rng, block, fy, pools)
    if use == "parking":
        return build_plaza_block(b, clear, rng, block, fy, pools)
    log(f"unknown use {use} on {block}")
    return False


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name from
    NAME_STEMS and the kind's NAME_PATTERNS (seeded, so a re-run names the same). `used` is shared by every pool, so no
    name repeats anywhere in the district. Always truthy, so `names.pop()` always gets a name."""

    def __init__(self, kind, names, used):
        super().__init__(names)
        self.kind, self.used = kind, used
        self.rng = random.Random(OP.seed(kind + "-more-names"))

    def __bool__(self):
        return True

    def pop(self, *a):
        while list.__len__(self):
            n = list.pop(self, *a)
            if n not in self.used:
                self.used.add(n)
                return n
        pats = NAME_PATTERNS.get(self.kind, ["{s} & {t}"])
        for k in range(1000):
            s, t = self.rng.sample(NAME_STEMS, 2)
            n = self.rng.choice(pats).format(s=s, t=t)
            if k >= 500:                     # (only once the stems are nearly all used) a numbered house
                n = f"{n} No. {k - 498}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError(f"no free {self.kind} name")


def name_pools():
    pools, used = {}, set()
    for kind, names in NAMES.items():
        lst = list(names)
        random.Random(OP.seed(kind + "-names")).shuffle(lst)
        pools[kind] = NamePool(kind, lst, used)
    return pools


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    centre = DP.DISTRICTS[THEME]["centre"]
    uses, counts = assign_uses(blocks, centre)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    pools = name_pools()
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            ok = build_block(local, clear, rng, block, use, pools, centre)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(use)
        else:
            SKIPPED.append(f"{use} {block} (nothing fitted)")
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
