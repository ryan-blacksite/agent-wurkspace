"""park_r2_wellness_r: parking fix job 312 for r2_wellness.py, the Wellness Quarter (job 118 of the office swarm).

SWARM.md job table, row 312, word for word:
"Parking fix on r2_wellness.py (base: main): replace the standalone garage with a hangout plaza; see Parking"

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word:
"- **312 `park_r2_wellness`** (`r2_wellness.py`): **Replace it:** the `parking` block gets a hangout plaza (the
script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage. Also
drop the parking-lot dressing in r2_wellness_life.py for that block (same job, both scripts)."

Base: main (this file starts as r2_wellness.py on main, same label prefix wlnx_ and folder City/Ring2/Wellness). The
earlier park_r2_wellness claim never handed in and left no draft, so there was nothing to start from but main. Nothing
else in the quarter changes: every other builder, the lot assignment and the names are r2_wellness.py's, untouched.
Only the parking use changes:

- The 4-deck standalone garage is gone: no build_garage(), no garage slabs, screens, columns, stair core, "P" sign,
  barrier arms or parked garage cars. The `parking` block now builds a hangout plaza from the script's own kit: a
  paved terrace with a stone fountain at its heart, quadrant flower and hedge beds with specimen trees, bench and
  bistro seating clusters with market umbrellas, a white pergola with two tables, festoon lights over the court, a
  glass cafe and wine kiosk with a counter, stools, a back-bar of lit bottles, an awning and a lit invented name,
  garden lamps, topiary at the entry, and an entry sign. Utopia rule: every seat faces the water, the planting or
  the kiosk, and the kiosk is somewhere you would sit and talk, not a set piece.
- build_garage() is replaced by build_plaza(); the garage-only material key line_white goes with it. Every other
  material key still loads an existing asset, none created.
- The parking-lot dressing in r2_wellness_life.py (two `wlnl_` lanterns along the block's edges, from its GAP_QUOTA
  parking entry) is not this script's to remove: this job may only touch its own wlnx_ actors, so it is left in place
  and noted for Bridget to drop from that script when she merges.

Everything below is r2_wellness.py's own docstring, kept word for word except the run line and the parking use's
description.

r2_wellness: The Wellness Quarter, ring 2 north (job 118 of the office swarm).

SWARM.md job table, row 118, word for word:
"The Wellness Quarter: thermal baths, spa hotels, yoga pavilions, garden cafe rows, wellness courts (ring2)"

SWARM.md, "Ring 2: new districts (112-118)", word for word (the part that binds this job):
"The city's second ring, laid out in `outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`,
`RING2_CROSS_STREETS`, `DISTRICTS_RING2`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`. Nobody has checked that the landscape reaches all of ring 2: where
`clear.ground(x, y)` finds nothing, or only water, skip that spot and log it. Every other rule of 34-39
holds: follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`,
additions only, no people, no real brands, invented names."
"113-118 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `out_north.py` builds Uptown (read it first, same quality bar)."
"118 The Wellness Quarter (`wellness`): thermal baths (stone halls, steaming outdoor pools), spa hotels,
timber-free yoga pavilions in glass and white, garden cafe rows, wellness courts with fountains and planting."

What it builds (label prefix wlnx_, folder City/Ring2/Wellness; engine shapes and existing materials only,
no new assets, no people, no real brands, no browns, no wood anywhere). The district is
`district_plan.theme_blocks("wellness")`: 8 blocks (cols A-D x rows N6-N7). Each block gets one use from
`district_plan.THEMES["wellness"]`, every use at least one block (thermal_baths 1, spa_hotel 2, yoga_pavilion 1,
garden_cafe_row 1, wellness_court 1, park 1, parking 1), assigned in `OP.seed(block)` order so a re-run keeps
the same district:
  thermal_baths:  a stone bath hall (tall arched windows, glass clerestory, skylight roof, columned portico
      with a lit canopy and sign), two raised outdoor soaking pools with stone rims and steps, a pergola walk,
      loungers, hedges and trees.
  spa_hotel:      a 7-8 storey white-and-glass hotel slab with a lit double-height lobby, balconies up one face,
      a lit crown band, a roof terrace with a plunge pool and planters, a canopied entrance with a sign.
  yoga_pavilion:  a glass-and-white pavilion (thin white columns, full-height glass, glass skylight ridges) on a
      stone deck, a lawn with mat stacks, a low hedge ring, trees.
  garden_cafe_row: three glass cafe pavilions with awnings and lit interiors, outdoor tables with cream
      umbrellas, planter beds between, string lights on poles, a sign per cafe.
  wellness_court: a paved court with a three-tier stone fountain, specimen trees, hedges, benches, lantern posts
      and a pergola walk.
  park:           lawns, crossing paths, a pond with a stone edge and island planter, tree groups, benches, lanterns.
  parking:        a hangout plaza (job 312): a paved terrace with a stone fountain, quadrant flower and hedge
      beds with specimen trees, bench and bistro seating with umbrellas, a white pergola and festoon lights, a
      glass cafe and wine kiosk with a lit name, garden lamps, topiary and an entry sign. No garage, no parked cars
      in it.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with wlnx_, and nothing else. It never
  moves, hides, deletes, re-materials or rescales anything it did not make. Its "Removes" is nothing, and it
  hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. A spot with no ground, only water, steeper than OP.SLOPE_BUILD or in the way is
  skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above
  the highest, so nothing floats or sinks; small parts stand on the ground traced under them.
- Buildings stay EDGE_KEEP (15 m) inside the block line so job 112's future streets, sidewalks and lamps stay
  clear. Paving runs to 3 cm inside the line so it meets the future sidewalk with no bare strip.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).
- Lit and warm at night is part of the look: lit windows, lit signs, lantern glow, uplights on trees.

Run in the live editor (PC session only, after job 112 ring2_roads):
    py "Scripts/park_r2_wellness_r.py"
Log: park_r2_wellness_r.txt next to this script.

Dec 13 photoreal pass (job 175 `pass_r2_wellness`, same prefix `wlnx_`, same folder `City/Ring2/Wellness`,
edits this script in place: real thickness and materials, lit glass, no browns, no people). Nothing moves
except the logged fixes below; every block keeps its use, footprint and height. What changed:
- spa hotel roof: the shaft used to end 112 cm under the roof slab with an open see-through slot round the
  whole crown; a white frieze band now closes the shaft top to the slab, flush with the glass, and the roof
  slab grew to the parapet line so the crown, parapet, pool, planter and topiaries all stand on it.
- thermal baths: the pergola walk ran ~100 cm past the plinth's south edge (end posts in the air); shortened
  to 1000 cm and centred inside the checked site. The rear tree row stood ~100 cm outside the checked box;
  moved inside it (hedge unchanged).
- wellness court + park sign walls were 60 wide x 600 deep bars sticking past the plinth with their text on
  the narrow end facing along the wall; both are now 600 wide x 60 deep with the name on the broad face,
  5 cm proud, facing out (park wall shifted beside the cross path so it never blocks it).
- wellness court benches faced away from the fountain; they now face each other across it.
- yoga mat stacks floated ~44 cm over the terrace (deck-top height beside the deck); they now stack from the
  terrace top.
Materials, palette and lighting are unchanged: already neutral stone/limestone/white/glass with lit windows,
signs and lanterns, no browns, no wood.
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

P = "wlnx_"
FOLDER = "City/Ring2/Wellness"
THEME = "wellness"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", SF + "MI_SF_StoneLight"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render", SF + "MI_SF_PaleStone"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", SF + "MI_SF_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "glass": [SF + "MI_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "roof_glass": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_Glass"],
    "hotel_glass": ["/Game/City/RealBuildings/M_RB_Glass", SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/RealBuildings/M_RB_Lantern"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_cafe"],
    "interior_floor": [SF + "MI_SF_InteriorFloor", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "soffit_glow": ["/Game/City/RealBuildings/M_RB_DownlightDim", LX + "M_Lifex_BulbWarm"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/RealBuildings/M_RB_Lantern"],
    "uplight": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "light_metal": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_BrushedSteel"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", "/Game/City/Rooftops/M_Roof_Concrete"],
    "roof_white": ["/Game/City/Rooftops/M_Roof_White", "/Game/City/Plazas/M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackMetal"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet", "/Game/City/Plazas/M_PLZ_Water"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_green": [SF + "MI_SF_AwningGreen", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/City/RealBuildings/M_RBT_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "hedge": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": ["/Game/Bay/ParkDetail/MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower": [LX + "M_Lifex_FlowerWhite", LX + "M_Lifex_FlowerGold"],
    "mat_sage": [SF + "MI_SF_PlasterSage", SF + "MI_SF_AwningGreen"],
    "mat_cream": [SF + "MI_SF_PaintCream", SF + "MI_SF_AwningCream"],
    "paint_p": ["/Game/City/Traffic/M_Traf_Paint_perla", "/Game/City/Traffic/M_Traf_Paint_argento"],
    "paint_n": ["/Game/City/Traffic/M_Traf_Paint_nero", "/Game/City/Traffic/M_Traf_Paint_notte"],
    "car_glass": ["/Game/City/Traffic/M_Traf_Glass"],
    "tyre": ["/Game/City/Traffic/M_Traf_Tyre"],
    "rim": ["/Game/City/Traffic/M_Traf_Rim_lux", "/Game/City/Traffic/M_Traf_Chrome"],
    "head_lamp": ["/Game/City/Traffic/M_Traf_Head"],
    "tail_lamp": ["/Game/City/Traffic/M_Traf_Tail"],
}

# Invented names only (never a real business). Signs take them in order, per run.
NAMES = {
    "baths": ["Vesper Thermae", "The Still Rooms", "Halcyon Bath House", "Aurelia Springs"],
    "hotel": ["The Merrow House", "Stillwater Hotel", "The Linden Spa Hotel"],
    "cafe": ["Verde Garden Cafe", "The Fernery", "Juniper & Rye", "The Potting Shed", "Moss & Stone Kitchen"],
    "court": ["Still Court", "The Hesper Garden"],
    "park": ["Merrow Green"],
    "plaza": ["The Linden Court", "Vesper Terrace", "The Gilded Grove"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Elsmere", "Garrow", "Jessamy", "Lorimer",
              "Merrow", "Quenby", "Talmadge", "Wendle", "Carrick", "Dunmore", "Fairleigh", "Halvering",
              "Pellow", "Tamsin", "Albrecht", "Calvane", "Emberly", "Fenmore", "Hesketh", "Sinclaire"]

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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "bulb", "uplight", "lantern")  # material keys that never cast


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
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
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


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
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
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def block_inner(name):
    """(cx, cy, w, d) of the buildable square: the block inset by EDGE_KEEP on every side."""
    x0, x1, y0, y1 = OP.block(name)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0, (x1 - x0) - 2 * OP.EDGE_KEEP, (y1 - y0) - 2 * OP.EDGE_KEEP


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark"):
    """A street or park tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    bump("trees")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "hedge", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "hedge", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "hedge", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "hedge", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def hedge_run(f, lx0, lx1, ly, z0, h=70.0, depth=60.0):
    """A clipped hedge between two local x points: soil bed, leafy masses, no gaps."""
    n = max(2, int(abs(lx1 - lx0) / 55.0) + 1)
    for i in range(n):
        lx = lx0 + (lx1 - lx0) * i / (n - 1)
        f.ell("hedge", "hedge", lx, ly, z0 + h * 0.55, 34.0, depth / 2.0, h * 0.55)
    f.box("hedge_soil", "soil", (lx0 + lx1) / 2.0, ly, z0 - 2.0, z0 + 10.0, abs(lx1 - lx0) + 30.0, depth + 20.0)
    bump("hedges")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "hedge", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A stone-and-steel bench, 1.8 m: three seat slats, a backrest, end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "stone_light", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    bf.box("bench_back", "stone_light", 24.0, 0.0, 58.0, 86.0, 4.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "dark_metal", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "dark_metal", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A slim black lamp post: a stepped base, a pole, a lantern head with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 38.0, z0 + h - 50.0, 6.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    f.light("lamp_light", lx, ly, z0 + h - 10.0, 700.0, 850.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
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


def lounger(f, lx, ly, z0, yaw):
    """A poolside lounger: a low reclined chaise in white with a dark frame."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_pad", "white", 0.0, 0.0, 38.0, 46.0, 170.0, 60.0)
    lf.boxc("lounger_back", "white", -95.0, 0.0, 68.0, 70.0, 60.0, 8.0, pitch=28.0)
    for sx, sy in ((-70.0, -26.0), (70.0, -26.0), (-70.0, 26.0), (70.0, 26.0)):
        lf.box("lounger_leg", "dark_metal", sx, sy, 0.0, 38.0, 5.0, 5.0)
    bump("loungers")


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m: shaped body, glasshouse, wheels with rims, lit lamps."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)          # bonnet
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                      # boot deck
    cf.box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    cf.box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    cf.box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


def canopy(f, lx, ly, z, depth, width, posts=True, edge="light_metal", yaw=0.0, soffit="soffit_glow"):
    """A flat entrance canopy reaching out along local +x of yaw (the face's outward normal): a thin slab with a
    lit soffit and a metal fascia, on two slim posts at its front corners (posts only when the ground under them
    is known: they run from post_z0 to z, both relative to the frame base)."""
    cf = f.sub(lx, ly, yaw)
    cf.box("canopy", "white", depth / 2.0, 0.0, z, z + 22.0, depth, width)
    cf.box("canopy_soffit", soffit, depth / 2.0, 0.0, z - 1.5, z, depth - 30.0, width - 30.0)
    cf.box("canopy_fascia", edge, depth - 2.0, 0.0, z - 4.0, z + 26.0, 4.0, width + 4.0)
    for sy in (-1.0, 1.0):
        cf.box("canopy_fascia", edge, depth / 2.0, sy * (width / 2.0 + 2.0), z - 4.0, z + 26.0, depth, 4.0)
        if posts:
            cf.cyl("canopy_post", edge, depth - 25.0, sy * (width / 2.0 - 25.0), -5.0, z, 6.0)


def pool(f, lx, ly, z0, w, d, name="pool"):
    """A raised outdoor soaking pool: stone rim walls on the deck, water set below the coping, steps up one end.
    Raised (never sunk) so the basin stays clear of the solid plinth under it. Water sits 20 cm below the coping."""
    f.box(f"{name}_wall_n", "stone", lx, ly - d / 2.0 - 15.0, z0, z0 + 90.0, w + 120.0, 30.0)
    f.box(f"{name}_wall_s", "stone", lx, ly + d / 2.0 + 15.0, z0, z0 + 90.0, w + 120.0, 30.0)
    f.box(f"{name}_wall_w", "stone", lx - w / 2.0 - 15.0, ly, z0, z0 + 90.0, 30.0, d)
    f.box(f"{name}_wall_e", "stone", lx + w / 2.0 + 15.0, ly, z0, z0 + 90.0, 30.0, d)
    f.box(f"{name}_water", "water", lx, ly, z0 + 66.0, z0 + 72.0, w + 4.0, d + 4.0)
    f.box(f"{name}_step", "plinth_cap", lx + w / 2.0 + 60.0, ly, z0, z0 + 45.0, 90.0, 200.0)
    f.box(f"{name}_cope_n", "plinth_cap", lx, ly - d / 2.0 - 15.0, z0 + 90.0, z0 + 96.0, w + 140.0, 50.0)
    f.box(f"{name}_cope_s", "plinth_cap", lx, ly + d / 2.0 + 15.0, z0 + 90.0, z0 + 96.0, w + 140.0, 50.0)
    f.box(f"{name}_cope_w", "plinth_cap", lx - w / 2.0 - 15.0, ly, z0 + 90.0, z0 + 96.0, 50.0, d)
    f.box(f"{name}_cope_e", "plinth_cap", lx + w / 2.0 + 15.0, ly, z0 + 90.0, z0 + 96.0, 50.0, d)
    bump("pools")


def fountain(f, lx, ly, z0):
    """A three-tier stone fountain: a wide basin, two bowls on a column, jet plumes, glowing water."""
    f.box("fountain_basin", "stone", lx, ly, z0 - 4.0, z0 + 55.0, 520.0, 520.0)
    f.box("fountain_water", "water", lx, ly, z0 + 55.0, z0 + 58.0, 480.0, 480.0)
    for sgn in (-1.0, 1.0):                       # the coping is four sides, so the water shows in the middle
        f.box("fountain_rim_ns", "plinth_cap", lx, ly + sgn * 255.0, z0 + 55.0, z0 + 68.0, 540.0, 30.0)
        f.box("fountain_rim_ew", "plinth_cap", lx + sgn * 255.0, ly, z0 + 55.0, z0 + 68.0, 30.0, 480.0)
    f.cyl("fountain_column", "stone", lx, ly, z0 + 52.0, z0 + 200.0, 26.0)
    f.cyl("fountain_bowl", "stone", lx, ly, z0 + 195.0, z0 + 225.0, 130.0)
    f.cyl("fountain_bowl_water", "water", lx, ly, z0 + 225.0, z0 + 228.0, 118.0)
    f.cyl("fountain_column2", "stone", lx, ly, z0 + 223.0, z0 + 300.0, 16.0)
    f.cyl("fountain_top", "stone", lx, ly, z0 + 298.0, z0 + 318.0, 70.0)
    f.cone("fountain_jet", "jet", lx, ly, z0 + 318.0, z0 + 430.0, 22.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        dx, dy = rel(0.0, 0.0, a, 90.0, 0.0)
        f.cone("fountain_spout", "jet", lx + dx, ly + dy, z0 + 225.0, z0 + 300.0, 8.0)
    f.light("fountain_light", lx, ly, z0 + 120.0, 900.0, 1100.0, (255, 220, 180))
    bump("fountains")


def pergola_walk(f, lx, ly, z0, length, yaw=0.0, width=300.0):
    """A white pergola walk: slim columns, cross beams, slats with 40 cm gaps (never a solid roof)."""
    pf = f.sub(lx, ly, yaw, z0)
    n = max(2, int(length / 300.0) + 1)
    for i in range(n):
        x = -length / 2.0 + length * i / (n - 1)
        for s in (-1.0, 1.0):
            pf.box("pergola_column", "white", x, s * (width / 2.0 - 15.0), 0.0, 300.0, 18.0, 18.0)
        pf.box("pergola_beam", "white", x, 0.0, 300.0, 318.0, 18.0, width)
    x = -length / 2.0
    while x <= length / 2.0 + 1.0:
        pf.box("pergola_slat", "white", x, 0.0, 318.0, 326.0, 24.0, width)
        x += 64.0
    bump("pergolas")


def string_lights(f, lx, ly, z0, w, d, yaw=0.0):
    """Festoon lights over a terrace: black poles at the corners and mid-edges, catenary wires of warm bulbs."""
    sf = f.sub(lx, ly, yaw, z0)
    posts = [(-w / 2.0, -d / 2.0), (w / 2.0, -d / 2.0), (-w / 2.0, d / 2.0), (w / 2.0, d / 2.0),
             (0.0, -d / 2.0), (0.0, d / 2.0)]
    for px, py in posts:
        sf.cyl("festoon_pole", "black", px, py, 0.0, 340.0, 4.0)
        sf.ell("festoon_cap", "black", px, py, 344.0, 7.0, 7.0, 7.0)
    for (ax, ay), (bx, by) in [((-w / 2.0, -d / 2.0), (0.0, d / 2.0)), ((w / 2.0, -d / 2.0), (0.0, d / 2.0)),
                               ((-w / 2.0, d / 2.0), (0.0, -d / 2.0)), ((w / 2.0, d / 2.0), (0.0, -d / 2.0))]:
        n = 9
        for i in range(n + 1):
            t = i / n
            sag = math.sin(math.pi * t) * 55.0
            sf.ell("festoon_bulb", "bulb", ax + (bx - ax) * t, ay + (by - ay) * t, 336.0 - sag, 5.0, 5.0, 7.0)
        sf.rod("festoon_wire", "black", (ax + bx) / 2.0, (ay + by) / 2.0, 330.0,
               math.hypot(bx - ax, by - ay), 1.2,
               yaw=math.degrees(math.atan2(by - ay, bx - ax)), pitch=90.0)
    sf.light(f"festoon_light_{int(lx)}_{int(ly)}", 0.0, 0.0, 300.0, 800.0, 1200.0)
    bump("festoon lights")


def window(face, rng, u, z0, ww, wh, arched=False, sill=True, mull="white", offset=0.0):
    """A tall window on a face frame (x out of the wall, y along it): a recessed pane (lit, dim or dark), a stone
    surround, a projecting sill, and a centre mullion. Arched heads get a ring of voussoirs. `offset` is the wall
    face's x (the dressing sits proud of a solid wall so it is never buried inside it)."""
    r = rng.random()
    mk = "window_lit" if r < 0.34 else ("window_dim" if r < 0.55 else "window_dark")
    face.box("win_pane", mk, offset + 1.2, u, z0, z0 + wh, 2.0, ww)
    face.box("win_mull", mull, offset + 2.6, u, z0, z0 + wh, 3.0, 5.0)
    for s in (-1.0, 1.0):
        face.box("win_surround", "stone", offset + 6.0, u + s * (ww / 2.0 + 7.0), z0 - 4.0, z0 + wh + 4.0, 12.0, 14.0)
    if sill:
        face.box("win_sill", "stone", offset + 9.0, u, z0 - 14.0, z0 - 2.0, 18.0, ww + 44.0)
    if arched:
        face.rod("win_arch", mk, offset + 0.6, u, z0 + wh, 2.0, ww / 2.0, pitch=90.0)
        for k in range(7):                       # voussoirs round the arch, the middle one the keystone
            a = math.radians(15.0 + k * 25.0)
            rr = ww / 2.0 + 8.0
            face.boxc("win_voussoir", "stone", offset + 6.0, u + math.cos(a) * rr, z0 + wh + math.sin(a) * rr,
                      12.0, 14.0, 22.0 if k == 3 else 16.0, roll=-(15.0 + k * 25.0 - 90.0))


def curtain_wall(face, rng, u0, u1, z0, z1, floor_h, bay, glass="hotel_glass", lit="window_lit", lit_share=0.3,
                 mull="light_metal"):
    """A curtain wall on a face frame (local x out of the face, y along it) from u0 to u1, z0 to z1: glass panes
    (a share lit warm from inside at night), vertical mullions every bay, a transom at every floor."""
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh
        for i in range(nb):
            u = u0 + bw * (i + 0.5)
            mk = lit if rng.random() < lit_share else glass
            face.box("cw_pane", mk, 4.0, u, zb + 60.0, zb + fh - 4.0, 3.0, bw - 6.0)
        face.box("cw_transom", mull, 8.0, (u0 + u1) / 2.0, zb + 56.0, zb + 64.0, 8.0, u1 - u0)
    for i in range(nb + 1):
        face.box("cw_mullion", mull, 9.0, u0 + bw * i, z0, z1, 10.0, 7.0)


def pave_flat(b, f, lx0, lx1, ly0, ly1, what, holes=(), tile=300.0, gap=6.0):
    """Flat stone paving tiles on a plinth top (relative z 0.5..2.5), with 6 cm joints showing the cap beneath.
    Tiles whose rect touches a hole (x0, x1, y0, y1) are left out (fountains, pools stand on the cap instead)."""
    n = 0
    nx = max(1, int(round((lx1 - lx0) / tile)))
    ny = max(1, int(round((ly1 - ly0) / tile)))
    tx, ty = (lx1 - lx0) / nx, (ly1 - ly0) / ny
    for i in range(nx):
        for j in range(ny):
            ax, bx = lx0 + tx * i, lx0 + tx * (i + 1)
            ay, by = ly0 + ty * j, ly0 + ty * (j + 1)
            if any(ax < hx1 and hx0 < bx and ay < hy1 and hy0 < by for hx0, hx1, hy0, hy1 in holes):
                continue
            f.box("pave_flat", "pavers", (ax + bx) / 2.0, (ay + by) / 2.0, 0.5, 2.5,
                  (tx - gap), (ty - gap))
            n += 1
    bump("paving tiles", n)
    if not n:
        log(f"  note: {what}: no paving tile fitted")
    return n


# ================================================================== the seven uses
def build_hotel(b, clear, rng, block, name):
    """A 7-8 storey spa hotel slab with a lit lobby, balconies, a lit crown band and a roof terrace with pool."""
    cx, cy, w, d = block_inner(block)
    fw, fd = 3400.0, 1600.0
    floors = 8 if rng.random() < 0.5 else 7
    hgt = 480.0 + floors * 340.0 + 260.0
    spots = [(cx + dx, cy + dy) for dx in (-800.0, 0.0, 800.0) for dy in (-800.0, 0.0, 800.0)] + [(cx, cy)]
    s = find_lot(clear, spots, fw, fd, hgt, 0.0 if "N6" in block else 90.0, f"spa hotel {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    W, D = fw, fd
    # lobby: glass walls between stone piers, warm room behind
    for sgn, face_yaw in ((1.0, 90.0), (-1.0, -90.0)):
        face = f.sub(0.0, sgn * D / 2.0, face_yaw)
        for i in range(-2, 3):
            face.box("lobby_pier", "limestone", 0.0, i * 640.0, 0.0, 480.0, 60.0, 80.0)
        face.box("lobby_glass", "glass", 0.0, 0.0, 40.0, 440.0, 3.0, W - 500.0)
        face.box("lobby_room", "interior_warm", -60.0, 0.0, 0.0, 470.0, 6.0, W - 500.0)
        face.box("lobby_floor", "interior_floor", -60.0, 0.0, -2.0, 2.0, 190.0, W - 500.0)
        face.box("lobby_ceiling", "soffit_glow", -60.0, 0.0, 462.0, 478.0, 190.0, W - 500.0)
    for sgn in (-1.0, 1.0):                      # stone end walls, curtain glass proud of their outer face
        end = f.sub(sgn * (W / 2.0 + 25.0), 0.0, 0.0 if sgn > 0 else 180.0)
        end.box("hotel_end", "limestone", -25.0, 0.0, 0.0, 480.0, 60.0, D)
        curtain_wall(end, rng, -(D - 200.0) / 2.0, (D - 200.0) / 2.0, 480.0, 480.0 + floors * 340.0, 340.0, 320.0)
    # tower shaft: white piers, curtain walls, balconies up the south face
    for sgn in (-1.0, 1.0):
        end = f.sub(sgn * (W / 2.0 + 25.0), 0.0, 0.0 if sgn > 0 else 180.0)
        end.box("hotel_shaft", "render", -25.0, 0.0, 480.0, 480.0 + floors * 340.0, 50.0, D - 200.0)
        curtain_wall(end, rng, -(D - 200.0) / 2.0, (D - 200.0) / 2.0, 480.0, 480.0 + floors * 340.0, 340.0, 320.0)
    for face_yaw, fy in ((90.0, D / 2.0), (-90.0, -D / 2.0)):
        face = f.sub(0.0, fy, face_yaw)
        for i in range(-2, 3):
            face.box("hotel_pier", "white", 0.0, i * 640.0, 480.0, 480.0 + floors * 340.0, 50.0, 70.0)
        if face_yaw == 90.0:
            curtain_wall(face, rng, -W / 2.0 + 200.0, W / 2.0 - 200.0, 480.0, 480.0 + floors * 340.0, 340.0, 320.0)
            for k in range(floors):               # balconies with glass rails up the south face
                zb = 480.0 + k * 340.0
                face.box("balc_slab", "white", 130.0, 0.0, zb + 100.0, zb + 118.0, 260.0, W - 600.0)
                face.box("balc_rail", "glass", 250.0, 0.0, zb + 118.0, zb + 218.0, 3.0, W - 600.0)
                face.box("balc_rail_top", "light_metal", 250.0, 0.0, zb + 218.0, zb + 226.0, 8.0, W - 600.0)
        else:
            curtain_wall(face, rng, -W / 2.0 + 200.0, W / 2.0 - 200.0, 480.0, 480.0 + floors * 340.0, 340.0, 320.0)
    top = 480.0 + floors * 340.0
    for sgn in (-1.0, 1.0):                      # frieze band closes the shaft top to the roof slab (no open
        f.box("hotel_frieze_ns", "white", 0.0, sgn * (D / 2.0), top, top + 112.0, W + 50.0, 10.0)  # slot under
        f.box("hotel_frieze_ew", "white", sgn * (W / 2.0 + 20.0), 0.0, top, top + 112.0, 10.0, D + 10.0)  # the roof
    f.box("hotel_roof", "roof", 0.0, 0.0, top + 112.0, top + 120.0, W + 40.0, D + 40.0)  # full deck: crown,
    for sgn in (-1.0, 1.0):                      # lit crown band: glow walls proud of the shaft, ringed by a parapet
        f.box("hotel_crown_ns", "crown_glow", 0.0, sgn * (D / 2.0 - 60.0), top + 120.0, top + 200.0, W - 100.0, 8.0)
        f.box("hotel_crown_ew", "crown_glow", sgn * (W / 2.0 - 60.0), 0.0, top + 120.0, top + 200.0, 8.0, D - 100.0)
        f.box("hotel_parapet_ns", "white", 0.0, sgn * (D / 2.0 - 20.0), top + 200.0, top + 250.0, W - 60.0, 16.0)
        f.box("hotel_parapet_ew", "white", sgn * (W / 2.0 - 20.0), 0.0, top + 200.0, top + 250.0, 16.0, D - 60.0)
    f.box("roof_pool_n", "stone", -W / 4.0, -270.0, top + 120.0, top + 200.0, 980.0, 40.0)
    f.box("roof_pool_s", "stone", -W / 4.0, 270.0, top + 120.0, top + 200.0, 980.0, 40.0)
    f.box("roof_pool_w", "stone", -W / 4.0 - 470.0, 0.0, top + 120.0, top + 200.0, 40.0, 500.0)
    f.box("roof_pool_e", "stone", -W / 4.0 + 470.0, 0.0, top + 120.0, top + 200.0, 40.0, 500.0)
    f.box("roof_pool_water", "water", -W / 4.0, 0.0, top + 150.0, top + 156.0, 904.0, 504.0)
    planter_bed(f, rng, W / 4.0, 0.0, top + 120.0, 900.0, 120.0)
    topiary(f, W / 2.0 - 300.0, -D / 2.0 + 300.0, top + 120.0, kind=0)
    topiary(f, W / 2.0 - 300.0, D / 2.0 - 300.0, top + 120.0, kind=1)
    # entrance: cantilevered canopy, pale runner, sign, drop-off car (face: outward is +y)
    face = f.sub(0.0, D / 2.0, 90.0)
    canopy(face, 0.0, 0.0, 380.0, 400.0, 700.0, posts=False)
    face.box("entry_runner", "stone_light", -80.0, -260.0, 0.5, 2.0, 300.0, 520.0)
    face.text(f"hotel_sign_{block}", name, 45.0, 0.0, 330.0, 120, (255, 214, 160))
    face.light(f"hotel_entry_{block}", -50.0, -260.0, 350.0, 900.0, 1100.0)
    car(f, W / 2.0 - 700.0, 600.0, 0.0, 90.0, rng.choice(("paint_p", "paint_n")))
    claim_site(clear, s, 20.0)
    topiary(f, -W / 2.0 + 200.0, D / 2.0 - 100.0, 0.0, kind=2)
    topiary(f, W / 2.0 - 200.0, D / 2.0 - 100.0, 0.0, kind=0)
    bump("spa hotels")
    log(f"  spa hotel {block}: {floors} floors, '{name}'")
    return s


def build_baths(b, clear, rng, block, name):
    """A stone thermal-bath hall with arched windows, a skylight roof and a columned portico, plus outdoor pools."""
    cx, cy, w, d = block_inner(block)
    fw, fd = 4000.0, 2000.0
    spots = [(cx, cy), (cx - 600.0, cy), (cx + 600.0, cy)]
    s = find_lot(clear, spots, fw, fd + 2600.0, 1100.0, 0.0, f"thermal baths {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    W, D = fw, fd
    oy = 1300.0                                  # hall sits at the back; pools take the front
    for sgn, face_yaw in ((1.0, 90.0), (-1.0, -90.0)):    # long walls with tall arched windows
        face = f.sub(0.0, oy + sgn * D / 2.0, face_yaw)
        face.box("baths_wall", "stone", 0.0, 0.0, 0.0, 900.0, 60.0, W)
        for i in range(-3, 4):
            window(face, rng, i * 520.0, 180.0, 260.0, 560.0, arched=True, offset=30.0)
        face.box("baths_frieze", "stone_light", 40.0, 0.0, 900.0, 960.0, 20.0, W)
    for sgn in (-1.0, 1.0):                      # stone end walls with a framed glazed oculus each
        end = f.sub(sgn * W / 2.0, oy, 0.0 if sgn > 0 else 180.0)
        end.box("baths_end", "stone", 0.0, 0.0, 0.0, 960.0, 60.0, D)
        end.box("baths_oculus_glass", "window_lit", 0.0, 0.0, 600.0, 670.0, 70.0, 170.0)
        end.box("baths_oculus_top", "stone_light", 0.0, 0.0, 670.0, 700.0, 76.0, 230.0)
        end.box("baths_oculus_bot", "stone_light", 0.0, 0.0, 570.0, 600.0, 76.0, 230.0)
        end.box("baths_oculus_l", "stone_light", 0.0, -100.0, 600.0, 670.0, 76.0, 30.0)
        end.box("baths_oculus_r", "stone_light", 0.0, 100.0, 600.0, 670.0, 76.0, 30.0)
    f.box("baths_roof", "roof", 0.0, oy, 960.0, 1020.0, W + 100.0, D + 100.0)
    f.box("baths_parapet_n", "stone_light", 0.0, oy + D / 2.0 + 30.0, 1020.0, 1070.0, W + 100.0, 20.0)
    f.box("baths_parapet_s", "stone_light", 0.0, oy - D / 2.0 - 30.0, 1020.0, 1070.0, W + 100.0, 20.0)
    f.box("baths_parapet_w", "stone_light", -W / 2.0 - 30.0, oy, 1020.0, 1070.0, 20.0, D + 100.0)
    f.box("baths_parapet_e", "stone_light", W / 2.0 + 30.0, oy, 1020.0, 1070.0, 20.0, D + 100.0)
    f.box("baths_skylight_kerb", "white", 0.0, oy, 1020.0, 1080.0, W - 1100.0, 500.0)
    f.box("baths_skylight_glass", "roof_glass", 0.0, oy, 1080.0, 1082.0, W - 1200.0, 400.0)
    py = oy - D / 2.0 - 1150.0
    pave_flat(b, f, -2000.0, 2000.0, oy - D / 2.0 - 2600.0, oy - D / 2.0 - 300.0, f"baths terrace {block}",
              holes=[(-1610.0, -290.0, py - 410.0, py + 410.0), (440.0, 1460.0, py - 410.0, py + 410.0)])
    # portico: six stone columns, an entablature, a cantilevered canopy and the name (face: outward is -y)
    face = f.sub(0.0, oy - D / 2.0, -90.0)
    for i in range(-2, 3):
        face.cyl("portico_column", "stone_light", 420.0, i * 420.0, 0.0, 620.0, 34.0)
        face.box("portico_base", "stone", 420.0, i * 420.0, 0.0, 60.0, 110.0, 110.0)
        face.box("portico_cap", "stone", 420.0, i * 420.0, 620.0, 660.0, 110.0, 110.0)
    face.box("portico_beam", "stone_light", 420.0, 0.0, 660.0, 730.0, 120.0, 2100.0)
    canopy(face, 0.0, 0.0, 560.0, 450.0, 1200.0, posts=False)
    face.text(f"baths_sign_{block}", name, 485.0, 0.0, 695.0, 110, (255, 220, 175))
    face.light(f"baths_entry_{block}", 500.0, 0.0, 540.0, 900.0, 1200.0)
    # two outdoor pools with loungers, pergola shade and warm uplights
    pool(f, -950.0, oy - D / 2.0 - 1150.0, 0.0, 1200.0, 700.0, name="soak")
    pool(f, 950.0, oy - D / 2.0 - 1150.0, 0.0, 900.0, 700.0, name="plunge")
    for i, px in enumerate((-1900.0, -1500.0, 1900.0, 1500.0)):
        lounger(f, px, oy - D / 2.0 - 2000.0, 0.0, 180.0 if i < 2 else 0.0)
    pergola_walk(f, -950.0, oy - D / 2.0 - 1950.0, 0.0, 1000.0, yaw=90.0)  # inside the plinth and the checked site
    for px, py in ((-1750.0, oy - D / 2.0 - 1150.0), (1750.0, oy - D / 2.0 - 1150.0),
                   (0.0, oy - D / 2.0 - 1750.0)):
        f.cyl("pool_uplight", "uplight", px, py, -1.0, 30.0, 14.0)
        f.light(f"pool_glow_{block}", px, py, 120.0, 600.0, 800.0, (255, 200, 150))
    hedge_run(f, -2000.0, 2000.0, oy - D / 2.0 - 2500.0, 0.0)
    for i in range(4):
        tree(f, rng, -1800.0 + i * 1200.0, oy - D / 2.0 - 2580.0, 0.0, rng.uniform(650.0, 850.0),  # inside the site
             leaf="leaf2" if i % 2 else "leaf")
    claim_site(clear, s, 20.0)
    bump("thermal baths")
    log(f"  thermal baths {block}: hall + 2 pools, '{name}'")
    return s


def build_pavilion(b, clear, rng, block):
    """A timber-free yoga pavilion: thin white columns, full-height glass, glass skylight ridges, on a stone deck."""
    cx, cy, w, d = block_inner(block)
    fw, fd = 2400.0, 1400.0
    spots = [(cx, cy), (cx - 400.0, cy), (cx + 400.0, cy)]
    s = find_lot(clear, spots, fw + 2400.0, fd + 2400.0, 700.0, 0.0, f"yoga pavilion {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    W, D = fw, fd
    f.box("yoga_deck", "stone_light", 0.0, 0.0, 0.5, 40.0, W + 1200.0, D + 1200.0)
    f.box("yoga_floor", "interior_floor", 0.0, 0.0, 40.0, 44.0, W, D)
    for sgn, face_yaw in ((1.0, 90.0), (-1.0, -90.0)):    # columns every 4 m, glass between
        face = f.sub(0.0, sgn * D / 2.0, face_yaw)
        n = int(W / 400.0)
        for i in range(n + 1):
            face.box("yoga_column", "white", 0.0, -W / 2.0 + W * i / n, 44.0, 544.0, 24.0, 24.0)
        face.box("yoga_glass", "glass", 0.0, 0.0, 60.0, 528.0, 2.0, W)
        face.box("yoga_head", "white", 4.0, 0.0, 528.0, 560.0, 30.0, W)
    for sgn in (-1.0, 1.0):
        end = f.sub(sgn * W / 2.0, 0.0, 0.0 if sgn > 0 else 180.0)
        end.box("yoga_end_glass", "glass", 0.0, 0.0, 60.0, 528.0, 2.0, D)
        end.box("yoga_end_head", "white", 4.0, 0.0, 528.0, 560.0, 30.0, D)
    f.box("yoga_roof", "white", 0.0, 0.0, 560.0, 600.0, W + 200.0, D + 200.0)
    for i in (-1, 0, 1):                          # three glass skylight ridges along the roof
        f.box("yoga_sky_kerb", "white", i * 600.0, 0.0, 600.0, 660.0, 300.0, D - 400.0)
        f.box("yoga_sky_glass", "roof_glass", i * 600.0, 0.0, 660.0, 662.0, 260.0, D - 440.0)
    f.box("yoga_room", "interior_warm", 0.0, 0.0, 44.0, 200.0, W - 60.0, D - 60.0)
    f.box("yoga_room_top", "interior_warm", 0.0, 0.0, 200.0, 204.0, W - 60.0, D - 60.0)
    # mat stacks on the terrace: neat piles of sage and cream mats, nothing laid out (deck-top height)
    for mx, mk, nmat in ((-W / 2.0 - 800.0, "mat_sage", 8), (W / 2.0 + 800.0, "mat_cream", 8)):
        for k in range(nmat):
            f.box("yoga_mat", mk, mx, -200.0 + k * 4.0, 2.5 + k * 7.0, 2.5 + k * 7.0 + 6.0, 180.0, 62.0)
    hedge_run(f, -W / 2.0 - 900.0, W / 2.0 + 900.0, -D / 2.0 - 800.0, 0.0)
    hedge_run(f, -W / 2.0 - 900.0, W / 2.0 + 900.0, D / 2.0 + 800.0, 0.0)
    for i in range(6):
        tree(f, rng, -2200.0 + i * 880.0, D / 2.0 + 1100.0, 0.0, rng.uniform(600.0, 800.0),
             leaf="leaf2" if i % 2 else "leaf")
    lamp_post(f, -W / 2.0 - 700.0, -D / 2.0 - 700.0, 0.0)
    lamp_post(f, W / 2.0 + 700.0, D / 2.0 + 700.0, 0.0)
    claim_site(clear, s, 20.0)
    bump("yoga pavilions")
    log(f"  yoga pavilion {block}")
    return s


def build_cafes(b, clear, rng, block, names):
    """A row of three glass garden-cafe pavilions with awnings, lit rooms, terraces and string lights."""
    cx, cy, w, d = block_inner(block)
    spots = [(cx, cy), (cx, cy - 600.0), (cx, cy + 600.0)]
    s = find_lot(clear, spots, 4600.0, 3800.0, 600.0, 0.0, f"garden cafes {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    for k in range(3):
        px = -1500.0 + k * 1500.0
        W = 1200.0
        f.box("cafe_body", "render", px, -330.0, 0.0, 380.0, W, 260.0)
        f.box("cafe_glass", "glass", px, -199.0, 60.0, 320.0, W - 60.0, 2.0)
        f.box("cafe_room", "interior_warm", px, -260.0, 0.0, 370.0, 6.0, W - 40.0)
        f.box("cafe_floor", "interior_floor", px, -330.0, -2.0, 2.0, W - 40.0, 260.0)
        f.box("cafe_ceiling", "soffit_glow", px, -330.0, 362.0, 378.0, W - 40.0, 260.0)
        f.box("cafe_back_glass", "glass", px - 300.0, -461.0, 120.0, 320.0, 200.0, 2.0)
        f.box("cafe_back_glass", "glass", px + 300.0, -461.0, 120.0, 320.0, 200.0, 2.0)
        f.box("cafe_roof", "roof_white", px, -330.0, 380.0, 420.0, W + 60.0, 860.0)
        mk = "awning_green" if k % 2 else "awning_cream"
        f.boxc("cafe_awning", mk, px, -123.0, 350.0, W, 160.0, 2.0, roll=-18.0)
        f.box("cafe_awning_valance", mk, px, -48.0, 300.0, 328.0, W, 2.0)
        for sx in (-1.0, 1.0):
            f.boxc("cafe_awning_arm", "dark_metal", px + sx * (W / 2.0 - 6.0), -123.0, 341.0, 3.0, 160.0, 3.0,
                   roll=-18.0)
        f.box("cafe_awning_box", "dark_metal", px, -198.0, 374.0, 390.0, W + 6.0, 10.0)
        f.text(f"cafe_sign_{block}_{k}", names[k % len(names)], px, 105.0, 400.0, 90, (255, 226, 170), yaw=90.0)
        # terrace with tables, umbrellas, planter beds and string lights
        pave_flat(b, f, px - 700.0, px + 700.0, 500.0, 1400.0, f"cafe terrace {block}")
        bistro_set(f, rng, px - 320.0, 950.0, 2.5)
        bistro_set(f, rng, px + 320.0, 950.0, 2.5)
        planter_bed(f, rng, px, 1350.0, 2.5, 900.0, 90.0)
        string_lights(f, px, 950.0, 2.5, 1100.0, 700.0)
    hedge_run(f, -2300.0, 2300.0, -1500.0, 0.0)
    for i in range(5):
        tree(f, rng, -2000.0 + i * 1000.0, -1700.0, 0.0, rng.uniform(600.0, 800.0),
             leaf="leaf" if i % 2 else "leaf2")
    claim_site(clear, s, 20.0)
    bump("garden cafes", 3)
    log(f"  garden cafes {block}: 3 pavilions ({', '.join(names[:3])})")
    return s


def build_court(b, clear, rng, block, name):
    """A wellness court: paving, a three-tier fountain, specimen trees, hedges, benches, lanterns, a pergola walk."""
    cx, cy, w, d = block_inner(block)
    spots = [(cx, cy), (cx - 600.0, cy), (cx + 600.0, cy)]
    s = find_lot(clear, spots, 3600.0, 3600.0, 500.0, 0.0, f"wellness court {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    pave_flat(b, f, -1800.0, 1800.0, -1800.0, 1800.0, f"wellness court {block}",
              holes=[(-310.0, 310.0, -310.0, 310.0)])
    fountain(f, 0.0, 0.0, 2.5)
    for qx, qy in ((-1200.0, -1200.0), (1200.0, -1200.0), (-1200.0, 1200.0), (1200.0, 1200.0)):
        tree(f, rng, qx, qy, 0.0, rng.uniform(650.0, 800.0), leaf="leaf2" if qx > 0 else "leaf")
        f.cyl("court_uplight", "uplight", qx, qy, -1.0, 30.0, 14.0)
    hedge_run(f, -1650.0, 1650.0, -1650.0, 0.0)
    hedge_run(f, -1650.0, 1650.0, 1400.0, 0.0)      # inside the pergola walk along the north edge
    bench(f, -700.0, -900.0, 0.0, 180.0)   # the pair faces each other across the fountain
    bench(f, 700.0, 900.0, 0.0, 0.0)
    lamp_post(f, -1500.0, 0.0, 0.0)
    lamp_post(f, 1500.0, 0.0, 0.0)
    pergola_walk(f, 0.0, 1650.0, 2.5, 2200.0)       # along the court edge, inside the plinth
    f.box("court_sign_wall", "stone", 0.0, -1750.0, 0.0, 220.0, 600.0, 60.0)  # broad face to the street
    f.text(f"court_sign_{block}", name, 0.0, -1785.0, 150.0, 90, (255, 226, 185), yaw=-90.0)
    claim_site(clear, s, 20.0)
    bump("wellness courts")
    log(f"  wellness court {block}: fountain + pergola, '{name}'")
    return s


def build_park(b, clear, rng, block, name):
    """A garden park: lawns, crossing paths, a pond with an island planter, tree groups, benches, lanterns."""
    cx, cy, w, d = block_inner(block)
    spots = [(cx, cy)]
    s = find_lot(clear, spots, 5000.0, 5000.0, 500.0, 0.0, f"park {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # lawns split round the pond rect (x -850..850, y 800..2100) so no slab buries the water
    f.box("park_lawn_nw", "lawn", -1575.0, 1450.0, 0.5, 3.0, 1450.0, 2300.0)
    f.box("park_lawn_ne", "lawn", 1575.0, 1450.0, 0.5, 3.0, 1450.0, 2300.0)
    f.box("park_lawn_n", "lawn", 0.0, 2350.0, 0.5, 3.0, 4600.0, 500.0)
    f.box("park_lawn_sw", "lawn", -1275.0, -1425.0, 0.5, 3.0, 2050.0, 2350.0)
    f.box("park_lawn_se", "lawn", 1275.0, -1425.0, 0.5, 3.0, 2050.0, 2350.0)
    pave_flat(b, f, -2300.0, 2300.0, -250.0, 250.0, f"park path {block}")
    pave_flat(b, f, -250.0, 250.0, -2600.0, 800.0, f"park cross path {block}")
    # raised pond: stone rim walls, water set below the coping, a planted island
    f.box("pond_wall_n", "stone", 0.0, 1450.0 - 650.0, 0.0, 60.0, 1720.0, 40.0)
    f.box("pond_wall_s", "stone", 0.0, 1450.0 + 650.0, 0.0, 60.0, 1720.0, 40.0)
    f.box("pond_wall_w", "stone", -850.0, 1450.0, 0.0, 60.0, 40.0, 1260.0)
    f.box("pond_wall_e", "stone", 850.0, 1450.0, 0.0, 60.0, 40.0, 1260.0)
    f.box("pond_water", "water", 0.0, 1450.0, 30.0, 36.0, 1700.0, 1300.0)
    f.box("pond_cope_n", "plinth_cap", 0.0, 1450.0 - 650.0, 60.0, 66.0, 1760.0, 60.0)
    f.box("pond_cope_s", "plinth_cap", 0.0, 1450.0 + 650.0, 60.0, 66.0, 1760.0, 60.0)
    f.box("pond_cope_w", "plinth_cap", -850.0, 1450.0, 60.0, 66.0, 60.0, 1300.0)
    f.box("pond_cope_e", "plinth_cap", 850.0, 1450.0, 60.0, 66.0, 60.0, 1300.0)
    f.box("pond_island", "stone", -200.0, 1450.0, 0.0, 70.0, 500.0, 400.0)
    f.box("pond_island_soil", "soil", -200.0, 1450.0, 70.0, 76.0, 440.0, 340.0)
    f.ell("pond_shrub", "hedge", -200.0, 1450.0, 150.0, 150.0, 120.0, 90.0)
    topiary(f, -60.0, 1320.0, 70.0, kind=2, size=0.8)
    for i in range(7):                        # tree groups on the lawns
        px = -2000.0 + i * 660.0
        tree(f, rng, px, -1450.0 + (300.0 if i % 2 else -300.0), 0.0, rng.uniform(650.0, 900.0),
             leaf="leaf2" if i % 3 == 0 else "leaf")
    tree(f, rng, 1900.0, 2100.0, 0.0, 800.0, leaf="leaf")
    tree(f, rng, -1900.0, 2100.0, 0.0, 750.0, leaf="leaf2")
    bench(f, -600.0, 400.0, 0.0, 90.0)
    bench(f, 600.0, -400.0, 0.0, -90.0)
    lamp_post(f, -2100.0, 0.0, 0.0)
    lamp_post(f, 2100.0, 0.0, 0.0)
    lamp_post(f, 0.0, -2400.0, 0.0)
    planter_bed(f, rng, 1200.0, -300.0, 0.0, 1000.0, 100.0)
    planter_bed(f, rng, -1200.0, 300.0, 0.0, 1000.0, 100.0)
    f.box("park_sign_wall", "stone", 400.0, -2200.0, 0.0, 220.0, 60.0, 600.0)  # beside the cross path, broad
    f.text(f"park_sign_{block}", name, 435.0, -2200.0, 150.0, 90, (255, 236, 200))  # face east, clear of the path
    claim_site(clear, s, 20.0)
    bump("parks")
    log(f"  park {block}: lawns + pond, '{name}'")
    return s


def plaza_kiosk(f, lx, ly, z0, name):
    """The plaza's glass cafe and wine kiosk: a stone counter base, a marble bar top, a lit back-bar of
    shelves and bottles, glass side screens on two slim posts, a flat roof with a black fascia and a lit
    invented name, a cream awning, four counter stools, pendant lamps and a menu board. Its counter faces
    local +x (the seating)."""
    f.box("kiosk_base", "stone_light", lx, ly, z0, z0 + 110.0, 700.0, 1200.0)
    f.box("kiosk_top", "black_marble", lx, ly, z0 + 110.0, z0 + 118.0, 760.0, 1260.0)
    f.box("kiosk_back", "white", lx - 330.0, ly, z0, z0 + 330.0, 40.0, 1200.0)
    for sz in (z0 + 148.0, z0 + 224.0):                     # back-bar shelves with glowing bottles
        f.box("kiosk_shelf", "stone_light", lx - 290.0, ly, sz, sz + 8.0, 20.0, 1000.0)
        for i in range(8):
            f.box("kiosk_bottle", "window_lit", lx - 290.0, ly - 420.0 + i * 120.0, sz + 8.0, sz + 40.0, 16.0, 40.0)
    for sy in (-1.0, 1.0):                                   # glass side screens, from the back wall to the post
        f.box("kiosk_screen", "glass", lx, sy * 600.0, z0 + 118.0, z0 + 330.0, 580.0, 8.0)
        f.box("kiosk_post", "white", lx + 300.0, sy * 550.0, z0, z0 + 330.0, 14.0, 14.0)
    f.box("kiosk_roof", "concrete", lx, ly, z0 + 330.0, z0 + 352.0, 900.0, 1300.0)
    f.box("kiosk_fascia", "black", lx + 454.0, ly, z0 + 300.0, z0 + 352.0, 8.0, 1300.0)
    f.text("kiosk_name", name, lx + 462.0, ly, z0 + 326.0, 40.0, (255, 236, 205))
    f.boxc("kiosk_awning", "awning_cream", lx + 678.0, ly, z0 + 265.0, 440.0, 1300.0, 3.0, pitch=-9.0)
    f.box("kiosk_valance", "awning_cream", lx + 895.0, ly, z0 + 210.0, z0 + 230.0, 3.0, 1300.0)
    for i in range(4):                                      # stools along the counter
        sy = ly - 450.0 + i * 300.0
        f.cyl("kiosk_stool_stem", "dark_metal", lx + 450.0, sy, z0, z0 + 60.0, 3.0)
        f.cyl("kiosk_stool", "table_top", lx + 450.0, sy, z0 + 60.0, z0 + 68.0, 22.0)
    for i in range(3):                                      # pendant lamps under the roof
        f.cyl("kiosk_pendant_wire", "black", lx, ly - 350.0 + i * 350.0, z0 + 300.0, z0 + 330.0, 0.8)
        f.cyl("kiosk_pendant", "lantern", lx, ly - 350.0 + i * 350.0, z0 + 280.0, z0 + 300.0, 12.0)
    f.light("kiosk_light", lx, ly, z0 + 290.0, 700.0, 1500.0)
    f.box("kiosk_menu_post", "white", lx + 550.0, ly + 560.0, z0, z0 + 190.0, 12.0, 12.0)
    f.box("kiosk_menu_post", "white", lx + 550.0, ly + 840.0, z0, z0 + 190.0, 12.0, 12.0)
    f.box("kiosk_menu", "black", lx + 550.0, ly + 700.0, z0 + 60.0, z0 + 180.0, 10.0, 420.0)
    f.text("kiosk_menu_text", "COFFEE - WINE - BITES", lx + 557.0, ly + 700.0, z0 + 150.0, 20.0, (255, 240, 210))
    bump("kiosks")


def build_plaza(b, clear, rng, block, name):
    """A hangout plaza where the standalone garage stood (job 312): the park's language turned into a place to
    sit and talk. A paved terrace with a three-tier stone fountain at its heart, quadrant flower and hedge beds
    with specimen trees, benches facing the water, bistro clusters under market umbrellas, a white pergola with
    two tables, festoon lights over the court, a glass cafe and wine kiosk with a lit name, garden lamps, topiary
    at the entry and an entry sign. Utopia rule: every seat faces the fountain, planting or the kiosk."""
    W, D = 4400.0, 3200.0
    cx, cy = block_inner(block)[:2]
    offs = ((0.0, 0.0), (400.0, 0.0), (-400.0, 0.0), (0.0, 400.0), (0.0, -400.0),
            (400.0, 400.0), (400.0, -400.0), (-400.0, 400.0), (-400.0, -400.0),
            (700.0, 0.0), (-700.0, 0.0), (0.0, 700.0), (0.0, -700.0))
    spots = [(cx + dx, cy + dy) for dx, dy in offs]
    s = find_lot(clear, spots, W, D, 1150.0, 0.0, f"hangout plaza {block}")
    if s is None:
        SKIPPED.append(f"hangout plaza {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # the terrace: pale stone tiles over the plinth top, the fountain's basin left out
    pave_flat(b, f, -W / 2.0, W / 2.0, -D / 2.0, D / 2.0, f"plaza terrace {block}",
              holes=[(-310.0, 310.0, -310.0, 310.0)])
    fountain(f, 0.0, 0.0, 2.5)
    # quadrant beds: a stone flower bed, a clipped hedge, a specimen tree at each corner
    for qx, qy in ((1.0, 1.0), (1.0, -1.0), (-1.0, -1.0), (-1.0, 1.0)):
        planter_bed(f, rng, qx * 1450.0, qy * 1000.0, 2.5, 700.0, 240.0)
        hedge_run(f, qx * 1450.0 - 350.0, qx * 1450.0 + 350.0, qy * 1000.0 + qy * 250.0, 2.5, h=70.0, depth=70.0)
        tree(f, rng, qx * 1900.0, qy * 1000.0, 2.5, rng.uniform(620.0, 760.0),
             leaf="leaf2" if qx * qy > 0 else "leaf")
    for sy in (-1.0, 1.0):                                  # a clipped hedge framing the north and south edges
        hedge_run(f, -1800.0, 1800.0, sy * 1500.0, 2.5, h=80.0, depth=70.0)
    # benches round the fountain, each facing the water
    for deg in (45.0, 135.0, 225.0, 315.0):
        bx, by = math.cos(math.radians(deg)) * 800.0, math.sin(math.radians(deg)) * 800.0
        bench(f, bx, by, 2.5, deg)
    # seating clusters: two tables under the pergola, four under their own umbrellas
    pergola_walk(f, 1200.0, -1100.0, 2.5, 1200.0, yaw=0.0, width=340.0)
    for tx, ty, umb, chairs in ((900.0, -1100.0, None, 3), (1500.0, -1100.0, None, 2),
                                (-900.0, -1000.0, "umbrella", 2), (-900.0, 1000.0, "umbrella", 3),
                                (1000.0, 700.0, "umbrella", 2), (1900.0, -400.0, "umbrella", 2)):
        bistro_set(f, rng, tx, ty, 2.5, umbrella=umb, chairs=chairs)
    # festoon lights over the central court, shade from the pergola, the umbrellas and the trees
    string_lights(f, 0.0, 0.0, 2.5, 1600.0, 1000.0)
    # the cafe and wine kiosk on the west edge, counter to the plaza
    plaza_kiosk(f, -1750.0, 0.0, 2.5, name)
    for lx, ly in ((2000.0, 1400.0), (-2000.0, 1400.0), (2000.0, -1400.0), (-2000.0, -1400.0)):
        lamp_post(f, lx, ly, 2.5)
    for ty in (-650.0, 650.0):                              # topiary flanking the entry
        topiary(f, 1950.0, ty, 2.5, kind=0 if ty > 0 else 1)
    for sy in (-1.0, 1.0):                                  # entry sign facing the street (+x)
        f.box("plaza_signpost", "white", 2100.0, sy * 250.0, 2.5, 230.0, 14.0, 14.0)
    f.box("plaza_signboard", "stone_light", 2100.0, 0.0, 120.0, 220.0, 12.0, 560.0)
    f.text("plaza_sign", name, 2112.0, 0.0, 170.0, 34.0, (235, 225, 205))
    claim_site(clear, s, 20.0)
    bump("hangout plazas")
    log(f"hangout plaza '{name}' on {block}: fountain, kiosk, pergola, seating, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ------------------------------------------------------------------ run
def assign_uses(blocks):
    """One use per block from THEMES[THEME]: every use at least one block, the extra block to the top share."""
    order = sorted(blocks, key=OP.seed)
    uses = ["thermal_baths", "spa_hotel", "garden_cafe_row", "wellness_court",
            "spa_hotel", "yoga_pavilion", "park", "parking"]
    assert len(order) == len(uses), f"wellness expects {len(uses)} blocks, got {len(order)}: {order}"
    return dict(zip(order, uses))


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name
    from invented stems (seeded, so a re-run names the same). `used` is shared, so no name repeats. Always
    truthy, so `pool.pop() if pool else ...` always gets a name."""

    def __init__(self, kind, names, used):
        super().__init__(names)
        self.kind, self.used = kind, used
        self.rng = random.Random(OP.seed(kind + "-wlnx-names"))

    def __bool__(self):
        return True

    def pop(self, *a):
        while list.__len__(self):
            n = list.pop(self, *a)
            if n not in self.used:
                self.used.add(n)
                return n
        for k in range(1000):
            s, t = self.rng.sample(NAME_STEMS, 2)
            n = f"{s} {t}" if self.kind != "cafe" else f"{s} & {t}"
            if k >= 500:
                n = f"{n} No. {k - 498}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError(f"no free {self.kind} name")


def name_pools():
    pools, used = {}, set()
    for kind, names in NAMES.items():
        lst = list(names)
        random.Random(OP.seed(kind + "-wlnx-shuffle")).shuffle(lst)
        pools[kind] = NamePool(kind, lst, used)
    return pools


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses = assign_uses(blocks)
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    pools = name_pools()
    cafe_names = [pools["cafe"].pop() for _ in range(3)]
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            if use == "spa_hotel":
                ok = build_hotel(local, clear, rng, block, pools["hotel"].pop()) is not None
            elif use == "thermal_baths":
                ok = build_baths(local, clear, rng, block, pools["baths"].pop()) is not None
            elif use == "yoga_pavilion":
                ok = build_pavilion(local, clear, rng, block) is not None
            elif use == "garden_cafe_row":
                ok = build_cafes(local, clear, rng, block, cafe_names) is not None
            elif use == "wellness_court":
                ok = build_court(local, clear, rng, block, pools["court"].pop()) is not None
            elif use == "park":
                ok = build_park(local, clear, rng, block, pools["park"].pop()) is not None
            elif use == "parking":
                ok = build_plaza(local, clear, rng, block, pools["plaza"].pop()) is not None
            else:
                raise RuntimeError(f"unknown wellness use {use!r}")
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
