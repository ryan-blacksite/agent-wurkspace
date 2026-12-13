"""park_r3_fashion: parking fix on r3_fashion.py, Fashion Row (job 305 of the office swarm). Base: main.

This file is r3_fashion.py from main with only its garage changed, handed in under this job's name for
Bridget to move over r3_fashion.py on merge (as with the earlier fix copies). Run it instead of
r3_fashion.py, never alongside it: it rebuilds the same district under the same fshx_ prefix.

SWARM.md job table, row 305, word for word:
"| 305 | `park_r3_fashion` | Parking fix on r3_fashion.py (base: main): hide the garage; see Parking
| `fshx_` | `City/Ring3/Fashion` | | open |"

SWARM.md, "Parking, beaches and channel mansions (300-324, Dec 13)", word for word (the parts that bind
this job): "**Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs
301-316 each change one script's standalone garage, same prefix and folder, base: main, nothing else changed:"
"- **305 `park_r3_fashion`** (`r3_fashion.py`): **Keep it, hidden:** Fashion Row is a shopping hub: keep one
garage, hidden (boutique-wrapped faces, rooftop terrace)."

What changed from r3_fashion.py (everything else is that script, unchanged): the parking block's garage
keeps its decks, columns, cars, ramp and stair core, but its open grille faces are hidden behind a
boutique liner skin -- pale-stone piers, lit ground-floor shopfronts with lit rooms behind the glass
(the rooms stand in the deck edge zone, clear of the parked car rows), punched lit/dim upper windows
with perimeter frames and sills, spandrel bands, a sign fascia with invented names, and a framed
entry portal with a barrier arm on the front face -- and its plain roof slab becomes a rooftop terrace
(glass rails, bar with stools, planters, festoon lights) offset clear of the stair core that pokes
through the roof. The skin stands 70 cm outside the deck edges, so the checked and claimed footprint
grows by only 70 cm a side and still clears the street wall's claims in the court.

Original job, word for word. SWARM.md job table, row 194:
"| 194 | `r3_fashion` | Fashion Row: glass flagship stores, boutique rows, a design hotel, rooftop terraces
| `fshx_` | `City/Ring3/Fashion` | 190 (PC order) | open |"

SWARM.md, "Ring 3: new districts (190-198, Dec 13)", word for word (the parts that bind this job):
"A third ring round ring 2's outer edge roads, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`,
`RING3_AVENUES`, `RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`. Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)`
finds nothing, or only water, skip that spot and log it (a district with nothing to stand on logs that and ends
cleanly). Every other rule of 112-118 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`,
`EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names, no browns
on facades."
"- **190 `ring3_roads`:** build `RING3_AVENUES` and `RING3_CROSS_STREETS` the way `ring2_roads.py` (job 112) does:
same asphalt, kerbs, sidewalks, street trees and crossings, joined cleanly to ring 2's edge roads with no gap,
overlap or step. Read `ring2_roads.py` and reuse its look exactly; drop exact repeats in the plan lists as it does."
"- **191-198 districts:** build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `r2_oldtown.py` builds Old Town (read it first; same quality bar).
Each must read as its own place:"
"- **194 Fashion Row (`fashion`):** tall glass flagship stores with lit display windows and invented brand names,
boutique rows, a design hotel, rooftop terraces with glass rails."

What it builds (label prefix fshx_, folder City/Ring3/Fashion; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("fashion"): J-K x N1-N7, fourteen 90 m blocks. Each block gets
one use from district_plan.THEMES["fashion"] (whole blocks by share, every use at least one, placed with
outskirts_plan.seed; a re-run gives the same district):
  flagship_store: a 6-storey glass flagship on a stone base: full-height curtain glass with metal fins and floor
      transoms, lit display windows with glowing vitrines at ground, a lit crown band carrying the house name, an
      entrance canopy with a car waiting, and a setback rooftop terrace with glass rails, a bar pavilion, planters
      and festoon lights.
  boutique_row:   a street wall of 2-4 storey modern boutiques of varied widths round the buildable square: white
      render and pale stone fronts, full glass ground floors with lit interiors, entries, cream awnings, parapet
      signs with invented names, punched upper windows with dark frames and sills, glass oriel bays, flat roofs
      with metal copings.
  design_hotel:   a 10-storey design hotel slab: double-height lit lobby behind glass with stone piers, a porte-
      cochere canopy with a car at the kerb, white panel upper floors with strip windows and fins, a lit crown with
      the hotel name, and a rooftop terrace with glass rails, a bar, a pergola and planters.
  rooftop_terrace: a 2-storey glass gallery pavilion under a floating white roof: lit gallery rooms inside, and a
      full roof terrace with glass rails, a shade pergola, a bar with stools, planters and festoon lights.
  park:           a pocket park: a central fountain plaza, cross walks, four lawns edged with hedges, specimen
      trees, benches, lanterns and stone gate piers.
  parking:        a 4-5 deck garage in the court behind the street wall, cars on every deck, hidden behind
                    the boutique liner skin described at the top and carrying the rooftop terrace.
  every built block's 15 m band to the block line: pale paving out toward the future sidewalk, street trees,
      topiary in stone planters along the shopfronts, lit display vitrines, planter beds, benches.
Every flagship, boutique and hotel gets an invented fashion-house name (lit TextRender signs). No real brands,
no people, no browns on facades (whites, pale stone, glass, black and brushed metal).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fshx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. Paving checks each tile. Ground at bay-water height counts as water and is skipped;
  a spot with no ground, or steeper than OP.SLOPE_BUILD, is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line; forecourt pieces stay LINE_KEEP inside the line. The ring paving
  runs on to PAVE_KEEP inside the line, meeting the future sidewalk with no bare strip.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part per material).

Run in the live editor (PC session only, after job 190 ring3_roads) instead of r3_fashion.py:
    py "Scripts/park_r3_fashion.py"
Log: park_r3_fashion.txt next to this script.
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

P = "fshx_"
FOLDER = "City/Ring3/Fashion"
THEME = "fashion"

WATER_Z = -3750.0        # bay water surface: ground this close to it is water, not land
WATER_TOL = 5.0

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render", SF + "MI_SF_PaleStone"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", SF + "MI_SF_Stone"],
    "stone_trim": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "white_trim": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone", SF + "MI_SF_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "marble": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "glass_silver": ["/Game/Bay/SkylineDetail/MI_Sky_Silver_Flat",
                     "/Game/Bay/SkylineDetail/MI_Sky_BlueGrey_Flat"],
    "glass_blue": ["/Game/Bay/SkylineDetail/MI_Sky_BlueGrey_Flat",
                   "/Game/Bay/SkylineDetail/MI_Sky_Silver_Flat"],
    "glass_dark": ["/Game/Bay/SkylineDetail/MI_Sky_Dark_Flat",
                   "/Game/Bay/SkylineDetail/MI_Sky_BlueGrey_Flat"],
    "spandrel": ["/Game/Bay/SkylineDetail/MI_Sky_Spandrel_Flat", SF + "MI_SF_BlackMetal"],
    "window_lit": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "MI_SF_Panel_upper"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass": ["/Game/City/Shops/M_SHOP_Glass", SF + "MI_SF_Glass"],
    "shop_glass": ["/Game/City/Shops/M_SHOP_Glass", SF + "MI_SF_Glass"],
    "int_boutique": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_cream": [SF + "MI_SF_IntCream", SF + "MI_SF_Panel_upper"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_CrownGlow"],
    "sign_warm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/RealBuildings/M_RB_CrownGlow"],
    "vitrine_glow": ["/Game/City/StreetLife/M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_DarkMetal", "/Game/City/Rooftops/M_Roof_Black"],
    "roof_white": ["/Game/City/Rooftops/M_Roof_White", "/Game/City/Plazas/M_PLZ_White"],
    "grille": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "umbrella_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbCream"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pavers_inlay": [LX + "M_Lifex_PaverInlay", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_band": [LX + "M_Lifex_PaverBand", LX + "M_Lifex_PaverBorder"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/City/Plazas/M_PLZ_Shrub"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/City/Plazas/M_PLZ_Trunk"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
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

# Invented names only (never a real fashion house). Signs take them in order, per run.
NAMES = {
    "flagship": ["MAISON VELOURA", "ATELIER LUMEN", "ODE STUDIO", "NOIR ESSENTIEL", "VESPER & GREY",
                 "OPALINE", "THE GILDED SEAM", "ATELIER ONYX"],
    "boutique": ["Maison Celeste", "Atelier Brume", "Vela Moda", "The Ivory Hanger", "Sable & Silk",
                 "Ondine Atelier", "Marlowe & Grey", "Ciel Couture", "The Velvet Rail", "Aurelle",
                 "Studio Meridian", "Blanc Atelier", "Isolde", "The Pressed Rose"],
    "hotel": ["HOTEL LUMIERE", "THE RUNWAY HOUSE", "MAISON DEFILÉ", "HOTEL MINUIT NOIR", "THE ATELIER HOTEL"],
    "gallery": ["GALERIE FORME", "THE WHITE SEAM", "ATELIER VITRINE"],
    "square": ["Couture Square", "Vela Plaza", "Lumen Court"],
}
# When a kind's list above runs out, more names are made from invented surnames and that kind's patterns, so every
# shop and hotel still gets a sign, and no name repeats anywhere in the district (all made up).
NAME_STEMS = ["Vellore", "Ostrane", "Belvane", "Corvane", "Dusane", "Ellmere", "Favelle", "Giselle", "Harvelle",
              "Ivane", "Jovelle", "Kestrel", "Lavelle", "Mirelle", "Novelle", "Oriane", "Perelle", "Quivelle",
              "Roselle", "Sovelle", "Tivelle", "Umbrelle", "Vianne", "Wavelle", "Xavelle", "Ysolde", "Zavelle",
              "Alouette", "Briselle", "Calvane", "Dorelle", "Emelle", "Farone", "Gavrelle", "Honelle", "Ivelle"]
NAME_PATTERNS = {
    "flagship": ["MAISON {s}", "ATELIER {s}", "{s} & {t}"],
    "boutique": ["{s} Atelier", "Maison {s}", "{s} & {t}", "The {s} Rail"],
    "hotel": ["HOTEL {s}", "THE {s} HOUSE", "MAISON {s}"],
    "gallery": ["GALERIE {s}", "THE {s} ROOMS"],
    "square": ["{s} Square", "{s} Court"],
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
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (the future base course ends on the line)
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting the sidewalk

FLOOR_G = 520.0        # flagship / hotel ground floor, floor to floor
FLOOR_U = 380.0        # upper floors
BTQ_G = 460.0          # boutique ground floor, floor to floor
BTQ_U = 360.0          # boutique upper floors
ROOM = 260.0           # depth of the lit room behind a shopfront
BAY_G = 420.0          # boutique shop bay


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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "vitrine")  # never cast shadows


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
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground
    or is water (ring 3 is unchecked: the landscape may not reach it)."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None or abs(z - WATER_Z) <= WATER_TOL:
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
            why = "no land (no ground or water)"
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
    gz = clear.ground(x, y)
    if gz is None or abs(gz - WATER_Z) <= WATER_TOL:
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
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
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
    """A slim black lamp post: a stepped base, a pole, a collar and a warm glowing head."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "mullion_light", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_head", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.box("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 24.0, 34.0, 34.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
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


def canopy(f, lx, ly, z, depth, width, posts=True, edge="mullion_light", yaw=0.0, soffit="soffit_glow", post_z0=0.0):
    """A flat entrance canopy reaching out along local -y of yaw: a thin slab with a lit soffit and a metal fascia,
    on two slim posts at its front corners (posts start at local z post_z0, the ground under them)."""
    cf = f.sub(lx, ly, yaw)
    cf.box("canopy", "black", 0.0, -depth / 2.0, z, z + 22.0, width, depth)
    cf.box("canopy_soffit", soffit, 0.0, -depth / 2.0, z - 1.5, z, width - 30.0, depth - 30.0)
    cf.box("canopy_fascia", edge, 0.0, -depth + 2.0, z - 4.0, z + 26.0, width + 4.0, 4.0)
    for sx in (-1.0, 1.0):
        cf.box("canopy_fascia", edge, sx * (width / 2.0 + 2.0), -depth / 2.0, z - 4.0, z + 26.0, 4.0, depth)
        if posts:
            cf.cyl("canopy_post", edge, sx * (width / 2.0 - 25.0), -depth + 25.0, post_z0 - 5.0, z, 6.0)


def awning(ff, u, width, z_top, mk, proj=150.0, slope=20.0):
    """A sloping fabric awning on a face frame: the cloth, a straight hem, and two slim arms."""
    p = math.radians(slope)
    ln = proj / math.cos(p)
    ff.boxc("awning", mk, proj / 2.0, u, z_top - math.tan(p) * proj / 2.0, ln, width, 2.0, pitch=-slope)
    zf = z_top - math.tan(p) * proj
    ff.box("awning_hem", mk, proj, u, zf - 14.0, zf, 2.0, width)
    for s in (-1.0, 1.0):
        ff.boxc("awning_arm", "black", proj / 2.0, u + s * (width / 2.0 - 6.0),
                z_top - math.tan(p) * proj / 2.0 - 14.0, ln, 2.5, 2.5, pitch=-slope)
    ff.box("awning_box", "black", 5.0, u, z_top - 6.0, z_top + 10.0, 10.0, width + 6.0)


def shopfront(f, rng, u0, u1, z0, z1, interior="int_boutique", glass="shop_glass", frame="black", depth=0.0,
              recess=35.0, room=260.0, sill=40.0, door_at=None, lift=0.0):
    """A lit shopfront on a face frame (x out, y along): a stall riser, glass in a slim frame set back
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
    f.box("sf_floor", "stone_white", gx - room / 2.0, uc, z0 - 2.0 + lift, z0 + 1.0 + lift, room, w)
    f.box("sf_ceiling", "soffit_glow", gx - room / 2.0, uc, z1 - 2.0 + lift, z1 + 4.0 + lift, room, w)
    for s in (-1.0, 1.0):                                                           # reveals
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        dw = 100.0
        for s in (-1.0, 1.0):
            f.box("sf_door_jamb", frame, gx + 2.0, door_at + s * (dw / 2.0 + 3.0), z0, z1 - 8.0, 6.0, 6.0)
        f.box("sf_door_head", frame, gx + 2.0, door_at, z1 - 20.0, z1 - 8.0, 6.0, dw + 12.0)
        f.box("sf_door_glass", glass, gx + 1.0, door_at, z0 + 6.0, z1 - 22.0, 2.0, dw)
        f.box("sf_door", "mullion_light", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)   # pull handle


def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed."""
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
                pts[key] = clear.ground(wx, wy)
            if any(v is None or abs(v - WATER_Z) <= WATER_TOL for v in pts.values()):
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
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None or abs(z - WATER_Z) <= WATER_TOL:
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
    bump("festoon spans")


def festoon_post(b, clear, f, lx, ly, h=430.0, z0=None):
    """A slim black festoon post at a local spot (on the ground, or on z0 on a plinth); its top (x, y, z) or None."""
    if z0 is None:
        z = spot_ok(clear, f, lx, ly, 20.0, 20.0, h, "festoon post")
        if z is None:
            return None
    else:
        z = f.oz + z0
    pf = Frame(b, *f.world(lx, ly), z, f.yaw)
    pf.cyl("festoon_post", "black", 0.0, 0.0, -2.0, h - 20.0, 5.0)
    pf.cyl("festoon_cap", "black", 0.0, 0.0, h - 20.0, h - 12.0, 8.0)
    pf.ell("festoon_finial", "bulb_warm", 0.0, 0.0, h - 4.0, 5.0, 5.0, 6.0)
    x, y = f.world(lx, ly)
    return x, y, z + h - 14.0


def fountain(f, lx, ly, z0, r=380.0):
    """A stone fountain: a round basin with water, a two-tier stem and bowls, falling water and a jet."""
    f.cyl("fnt_base", "plinth", lx, ly, z0 - 10.0, z0 + 30.0, r)
    f.cyl("fnt_rim", "marble", lx, ly, z0 + 30.0, z0 + 55.0, r)
    f.cyl("fnt_water", "water", lx, ly, z0 + 40.0, z0 + 48.0, r - 36.0)
    f.cyl("fnt_stem", "marble", lx, ly, z0 + 48.0, z0 + 190.0, 60.0)
    cone_down(f, "fnt_bowl_under", "marble", lx, ly, z0 + 120.0, z0 + 180.0, 140.0)
    f.cyl("fnt_bowl", "marble", lx, ly, z0 + 180.0, z0 + 200.0, 150.0)
    f.cyl("fnt_water2", "water", lx, ly, z0 + 198.0, z0 + 203.0, 136.0)
    f.cyl("fnt_stem2", "marble", lx, ly, z0 + 200.0, z0 + 290.0, 26.0)
    f.ell("fnt_finial", "marble", lx, ly, z0 + 310.0, 20.0, 20.0, 28.0)
    f.cyl("fnt_jet", "jet", lx, ly, z0 + 320.0, z0 + 430.0, 4.0)
    for k in range(8):
        a = k * 45.0
        x, y = rel(lx, ly, a, r - 30.0, 0.0)
        f.boxc("fnt_fall", "jet", x, y, z0 + 44.0, 4.0, 22.0, 6.0, yaw=a)
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(lx, ly, a, 150.0, 0.0)
        f.boxc("fnt_fall2", "jet", x, y, z0 + 186.0, 4.0, 18.0, 5.0, yaw=a)
    bump("fountains")


def cone_down(f, label, mk, lx, ly, z0, z1, r):
    """A cone standing on its point (the underside of a fountain bowl): base at z1, point at z0."""
    x, y = f.world(lx, ly)
    f.b.cone(label, mk, x, y, f.oz + (z0 + z1) / 2.0, z1 - z0, r, f.yaw, 180.0, 0.0)


def glass_rail(f, lx0, lx1, ly, z0, h=110.0, step=150.0):
    """A glass balustrade along local x at ly, on z0: steel posts, glass panels, a steel top rail."""
    ln = abs(lx1 - lx0)
    n = max(1, int(round(ln / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box("rail_post", "steel", lx, ly, z0, z0 + h, 6.0, 6.0)
    for i in range(n):
        lx = lx0 + (lx1 - lx0) * (i + 0.5) / n
        pw = ln / n - 10.0
        f.box("rail_glass", "glass", lx, ly, z0 + 8.0, z0 + h - 6.0, pw, 2.0)
    f.box("rail_top", "steel", (lx0 + lx1) / 2.0, ly, z0 + h - 4.0, z0 + h + 2.0, ln, 10.0)
    bump("glass rails")


def vitrine(f, lx, ly, z0, kind=0):
    """A lit display vitrine on the forecourt: a stone plinth, a glass case, a glowing abstract piece inside."""
    f.box("vit_plinth", "stone", lx, ly, z0 - 2.0, z0 + 110.0, 130.0, 130.0)
    f.box("vit_cap", "stone_trim", lx, ly, z0 + 110.0, z0 + 118.0, 140.0, 140.0)
    f.box("vit_glass", "glass", lx, ly, z0 + 118.0, z0 + 268.0, 110.0, 110.0)
    f.box("vit_lid", "black", lx, ly, z0 + 268.0, z0 + 278.0, 120.0, 120.0)
    if kind == 0:
        f.box("vit_piece", "vitrine_glow", lx, ly, z0 + 118.0, z0 + 208.0, 34.0, 34.0)
        f.box("vit_piece", "mullion_light", lx, ly, z0 + 208.0, z0 + 220.0, 44.0, 44.0)
    elif kind == 1:
        f.ell("vit_piece", "vitrine_glow", lx, ly, z0 + 168.0, 30.0, 30.0, 48.0)
        f.cyl("vit_stand", "mullion_light", lx, ly, z0 + 118.0, z0 + 140.0, 8.0)
    else:
        for k in range(3):
            f.box("vit_piece", "vitrine_glow", lx, ly - 28.0 + k * 28.0, z0 + 118.0, z0 + 168.0 + k * 22.0, 22.0, 22.0)
    bump("vitrines")


def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white"):
    """A 4-6 deck garage kept, but hidden (park_r3_fashion, job 305): the decks, column grid, parked cars, ramp
    and stone stair core are exactly as r3_fashion built them, behind metal screens, and a boutique liner skin
    70 cm outside the deck edges wraps every face -- pale-stone piers, lit ground shopfronts, punched upper
    windows, spandrels, a sign fascia and a framed entry portal -- with a rooftop terrace on the top slab.
    Local x is w."""
    lh = 320.0
    h = decks * lh + 160.0
    skin = 70.0                                   # liner skin stands this far outside the deck edges
    ow, od = w + 2.0 * skin, d + 2.0 * skin       # wrapped footprint (checked and claimed, plinth under it)
    roof = decks * lh + 30.0                      # top of the top deck slab: the terrace stands here
    s = find_lot(clear, [(cx, cy)], ow, od, roof + 530.0, yaw, what)
    if s is None:
        SKIPPED.append(what)
        return None
    f = site_frame(b, s)
    plinth(f, s)
    core = (-w / 2.0 + 300.0, d / 2.0 - 300.0, 300.0)            # stair core centre and half size
    ramp = (w / 2.0 - 200.0, d / 2.0 - 1000.0, 200.0, 600.0)     # ramp centre and half sizes (x, y)

    def free(lx, ly, hx, hy):
        for ox, oy, ax, ay in ((core[0], core[1], core[2], core[2]), ramp):
            if abs(lx - ox) < hx + ax + 20.0 and abs(ly - oy) < hy + ay + 20.0:
                return False
        return True

    for k in range(decks + 1):
        z = k * lh
        f.box("gar_slab", "concrete", 0.0, 0.0, z, z + 30.0, w, d)
        if k:
            for sx in (-1.0, 1.0):
                f.box("gar_screen", "grille", sx * (w / 2.0 - 4.0), 0.0, z + 30.0, z + 140.0, 8.0, d)
                f.box("gar_screen", "grille", 0.0, sx * (d / 2.0 - 4.0), z + 30.0, z + 140.0, w, 8.0)
                f.box("gar_rail", "concrete", sx * (w / 2.0 - 10.0), 0.0, z + 140.0, z + 150.0, 20.0, d)
                f.box("gar_rail", "concrete", 0.0, sx * (d / 2.0 - 10.0), z + 140.0, z + 150.0, w, 20.0)
    nx = max(2, int(w // 750.0))
    ny = max(2, int(d // 1100.0))
    rows = [-d / 2.0 + 550.0 + i * 1100.0 for i in range(ny) if -d / 2.0 + 550.0 + i * 1100.0 < d / 2.0 - 400.0]
    for k in range(decks):
        z = k * lh + 30.0
        for i in range(nx + 1):
            lx = -w / 2.0 + 120.0 + (w - 240.0) * i / nx
            for j in range(ny + 1):
                ly = -d / 2.0 + 120.0 + (d - 240.0) * j / ny
                if free(lx, ly, 25.0, 25.0) and all(abs(ly - r) > 290.0 for r in rows):
                    # on the ground deck the perimeter columns and the centre-aisle pair stand where the liner
                    # shopfront rooms and the entry portal now are: the skin piers and the portal columns
                    # (added with the wrap below) stand there instead
                    if k == 0 and (abs(lx) > w / 2.0 - 360.0 or abs(ly) > d / 2.0 - 360.0 or abs(ly) < 1.0):
                        continue
                    f.box("gar_column", "concrete", lx, ly, z, (k + 1) * lh, 50.0, 50.0)
        for ly in rows:
            lx = -w / 2.0 + 400.0
            while lx < w / 2.0 - 300.0:
                if free(lx, ly, 100.0, 255.0):
                    if rng.random() < 0.72:
                        car(f, lx, ly, z, 90.0 if (ly < 0) else -90.0,
                            rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
                    f.box("gar_stripe", "stone_trim", lx + 140.0, ly, z, z + 0.6, 8.0, 500.0)
                lx += 280.0
        f.box("gar_light", "soffit_glow", 0.0, 0.0, (k + 1) * lh - 3.0, (k + 1) * lh, 40.0, d - 400.0)
    rl = math.hypot(2 * ramp[3], lh)
    f.boxc("gar_ramp", "concrete", ramp[0], ramp[1], lh / 2.0, 2 * ramp[2], rl, 25.0,
           roll=-math.degrees(math.atan2(lh, 2 * ramp[3])))
    f.box("gar_core", core_mk, core[0], core[1], 0.0, h, 2 * core[2], 2 * core[2])
    f.box("gar_core_glass", "window_lit", core[0] + core[2] + 1.0, core[1], 40.0, h - 60.0, 2.0, 140.0)

    # ---- boutique liner skin: stone piers, slab-edge strips closing the skin-to-deck gap, a metal coping --
    for k in range(1, decks + 1):
        z = k * lh
        top = roof if k == decks else z + 30.0
        f.box("gar_wrap_slab", "concrete", w / 2.0 + skin / 2.0, 0.0, z, top, skin, od)
        f.box("gar_wrap_slab", "concrete", -w / 2.0 - skin / 2.0, 0.0, z, top, skin, od)
        f.box("gar_wrap_slab", "concrete", 0.0, d / 2.0 + skin / 2.0, z, top, w, skin)
        f.box("gar_wrap_slab", "concrete", 0.0, -d / 2.0 - skin / 2.0, z, top, w, skin)
    f.box("gar_wrap_coping", "mullion_light", ow / 2.0 - 15.0, 0.0, roof, roof + 12.0, 30.0, od)
    f.box("gar_wrap_coping", "mullion_light", -ow / 2.0 + 15.0, 0.0, roof, roof + 12.0, 30.0, od)
    f.box("gar_wrap_coping", "mullion_light", 0.0, od / 2.0 - 15.0, roof, roof + 12.0, ow - 60.0, 30.0)
    f.box("gar_wrap_coping", "mullion_light", 0.0, -od / 2.0 + 15.0, roof, roof + 12.0, ow - 60.0, 30.0)
    for gx in (-1.0, 1.0):                        # corner piers, butt-jointed to the face piers below
        for gy in (-1.0, 1.0):
            f.box("gar_wrap_corner", "stone_white", gx * (ow / 2.0 - 22.0), gy * (od / 2.0 - 22.0),
                  0.0, decks * lh, 72.0, 72.0)

    wrap_names = ["Maison Cendre", "Atelier Voisin", "Vela Forma", "The Gilded Rail", "Sable Atelier",
                  "Ondine Maison", "Marlowe Forme", "Ciel Atelier", "The Ivory Seam", "Aurelle Studio",
                  "Blanc Forme", "Studio Voisin"]
    sign_i = 0                                    # next wrap shop name, in face order: front, back, left, right
    for fname, (fx, fy, fyaw, L) in {"front": (ow / 2.0, 0.0, 0.0, od), "back": (-ow / 2.0, 0.0, 180.0, od),
                                     "left": (0.0, od / 2.0, 90.0, ow), "right": (0.0, -od / 2.0, -90.0, ow)}.items():
        ff = f.sub(fx, fy, fyaw)
        corner = 80.0
        nb = max(3, int(round((L - 2.0 * corner) / 420.0)))
        bw = (L - 2.0 * corner) / nb
        portal_i = min(range(nb), key=lambda i: abs(-L / 2.0 + corner + bw * (i + 0.5))) if fname == "front" else -1
        ff.box("gar_wrap_fascia", "stone_trim", 6.0, 0.0, 260.0, 320.0, 12.0, L)
        ff.box("gar_wrap_cornice", "stone_trim", 6.0, 0.0, decks * lh, roof, 12.0, L)
        for i in range(nb + 1):
            ff.box("gar_wrap_pier", "stone_white", 6.0, -L / 2.0 + corner + bw * i, 0.0, decks * lh, 14.0, 44.0)
        for i in range(nb):
            u0 = -L / 2.0 + corner + bw * i + 18.0
            u1 = u0 + bw - 36.0
            uc = (u0 + u1) / 2.0
            if i == portal_i:
                # the entry: an open bay in the ground shops, stone jambs, a lit soffit, lane stripes on the
                # deck slab, a barrier arm just inside, and two columns framing the drive just past it
                for su in (-1.0, 1.0):
                    ff.box("gar_portal_jamb", "stone_white", -skin / 2.0, uc + su * ((u1 - u0) / 2.0 - 3.0),
                           0.0, 260.0, skin, 6.0)
                ff.box("gar_portal_soffit", "soffit_glow", -120.0, uc, 248.0, 258.0, 240.0, u1 - u0)
                for su in (-1.0, 1.0):
                    ff.box("gar_portal_lane", "stone_trim", -(skin + 140.0), uc + su * 100.0, 30.0, 31.6, 280.0, 8.0)
                    f.box("gar_portal_col", "concrete", w / 2.0 - 700.0, uc + su * 210.0, 30.0, lh, 50.0, 50.0)
                ff.box("gar_portal_post", "black", -160.0, uc - (u1 - u0) / 2.0 + 20.0, 30.0, 150.0, 24.0, 24.0)
                arm0 = uc - (u1 - u0) / 2.0 + 34.0
                arm_len = (u1 - u0) - 68.0
                for seg in range(4):
                    ff.box("gar_portal_arm", "mullion_light" if seg % 2 == 0 else "black", -160.0,
                           arm0 + arm_len * (seg + 0.5) / 4.0, 104.0, 116.0, 10.0, arm_len / 4.0 - 4.0)
                ff.text("gar_portal_sign", "PARKING", 14.0, uc, 290.0, 13.0, (255, 244, 228))
            elif fname in ("left", "right", "back") and i in (0, nb - 1):
                # corner bay on a side/back face: a shallow display window, never a full shopfront room -- a
                # room here would run into the front corner shop's room at the building corner (coplanar
                # floors and ceilings would flicker). Lit back panel, glass, riser, frame and a glowing piece.
                interior = ("int_boutique", "int_cafe", "int_cream")[sign_i % 3]
                ff.box("gar_wrap_dsp_back", interior, -120.0, uc, 0.0, 260.0, 6.0, u1 - u0)
                ff.box("gar_wrap_dsp_glass", "shop_glass", -32.0, uc, 40.0, 252.0, 2.0, u1 - u0 - 8.0)
                ff.box("gar_wrap_dsp_riser", "black", -28.0, uc, 0.0, 40.0, 10.0, u1 - u0)
                ff.box("gar_wrap_dsp_top", "black", -29.0, uc, 252.0, 260.0, 8.0, u1 - u0)
                for su in (-1.0, 1.0):
                    ff.box("gar_wrap_dsp_frame", "black", -29.0, uc + su * ((u1 - u0) / 2.0 - 3.0), 40.0, 252.0,
                           8.0, 6.0)
                ff.box("gar_wrap_dsp_piece", "vitrine_glow", -90.0, uc, 100.0, 190.0, 30.0, 60.0)
                ff.text("gar_wrap_sign", wrap_names[sign_i % len(wrap_names)], 14.0, uc, 290.0, 12.0,
                        (255, 242, 224))
                sign_i += 1
            else:
                interior = ("int_boutique", "int_cafe", "int_cream")[sign_i % 3]
                door = uc if (fname == "front" and i % 2 == 0) or (fname in ("left", "right") and i == nb // 2) else None
                shopfront(ff, rng, u0, u1, 0.0, 260.0, interior=interior, door_at=door)
                ff.text("gar_wrap_sign", wrap_names[sign_i % len(wrap_names)], 14.0, uc, 290.0, 12.0,
                        (255, 242, 224))
                sign_i += 1
            for lvl in range(1, decks):           # punched windows between the piers, frames as perimeter bars
                # glass, apron, sill and spandrel all run pier face to pier face (bw - 44), so the skin has
                # no slot into the cavity behind it at any height
                z = lvl * lh + 70.0
                mk = "window_lit" if rng.random() < 0.4 else ("window_dim" if rng.random() < 0.5 else "window_dark")
                ff.box("gar_wrap_apron", "stone_white", 2.0, uc, lvl * lh, z - 14.0, 4.0, bw - 44.0)
                ff.box("gar_wrap_win", mk, 2.0, uc, z, z + 170.0, 4.0, bw - 52.0)
                for su in (-1.0, 1.0):
                    ff.box("gar_wrap_win_frame", "mullion", 5.0, uc + su * (bw / 2.0 - 25.0), z - 2.0, z + 166.0,
                           6.0, 6.0)
                ff.box("gar_wrap_win_frame", "mullion", 5.0, uc, z + 166.0, z + 176.0, 6.0, bw - 40.0)
                ff.box("gar_wrap_sill", "stone_trim", 6.0, uc, z - 14.0, z - 2.0, 12.0, bw - 44.0)
                ff.box("gar_wrap_spandrel", "stone_white", 4.0, uc, z + 176.0, (lvl + 1) * lh, 8.0, bw - 44.0)
    bump("garage wrap bays", sign_i)
    bump("garage portals")
    # rooftop terrace on the top slab, offset from the stair core corner (the core pokes through the roof
    # at -x, +y; the terrace deck stops 100 cm clear of it on both axes)
    roof_terrace_deck(f, 300.0, -300.0, 900.0, 900.0, roof, rng)
    claim_site(clear, s, 20.0)
    bump("garage decks", decks)
    log(f"  {what}: {decks} decks, boutique-wrapped, rooftop terrace")
    return s


# ================================================================== Fashion Row kit
def curtain_face(ff, L, z0, z1, glass="glass_blue", floors=1):
    """A curtain-glass face (x out, y along) L cm wide: glass, slim vertical fins, floor transoms, a spandrel band."""
    ff.box("cur_glass", glass, 1.5, 0.0, z0, z1, 3.0, L)
    n = max(2, int(round(L / 200.0)))
    for i in range(n + 1):
        u = -L / 2.0 + L * i / n
        ff.box("cur_fin", "mullion", 6.0, u, z0, z1, 10.0, 14.0)
        ff.box("cur_fin_cap", "mullion_light", 12.0, u, z0, z1, 3.0, 16.0)
    for k in range(floors + 1):
        z = z0 + (z1 - z0) * k / max(1, floors)
        ff.box("cur_transom", "mullion", 5.0, 0.0, z - 7.0, z + 7.0, 8.0, L)
    ff.box("cur_spandrel", "spandrel", 3.0, 0.0, z0, z0 + 55.0, 5.0, L)


def display_window(ff, rng, u, width, z0, z1, interior="int_boutique"):
    """A flagship display window: deep glass, a lit boutique room behind, glowing display pieces on plinths."""
    ff.box("dsp_glass", "shop_glass", 1.5, u, z0, z1, 3.0, width)
    ff.box("dsp_room", interior, -ROOM, u, z0, z1, 6.0, width)
    ff.box("dsp_floor", "stone_white", -ROOM / 2.0, u, z0 - 2.0, z0 + 1.0, ROOM, width)
    ff.box("dsp_ceiling", "soffit_glow", -ROOM / 2.0, u, z1 - 2.0, z1 + 4.0, ROOM, width)
    for s in (-1.0, 1.0):
        ff.box("dsp_pier", "stone", 4.0, u + s * (width / 2.0 - 4.0), z0, z1, 12.0, 16.0)
    for k in range(2):
        du = u - width / 4.0 + k * width / 2.0
        ff.box("dsp_plinth", "stone_trim", -120.0, du, z0, z0 + 100.0, 60.0, 60.0)
        ff.box("dsp_piece", "vitrine_glow", -120.0, du, z0 + 100.0, z0 + 190.0, 30.0, 30.0)
    if rng.random() < 0.5:
        ff.ell("dsp_piece", "vitrine_glow", -180.0, u + width / 4.0, z0 + 220.0, 26.0, 26.0, 40.0)
    bump("display windows")


def roof_terrace_deck(f, cx, cy, hw, hd, z0, rng, bar=True):
    """A rooftop terrace on a flat deck: pale deck, glass rails on all sides, a bar pavilion, planters, festoon."""
    f.box("ter_deck", "pavers_light", cx, cy, z0, z0 + 6.0, 2 * hw, 2 * hd)
    f.box("ter_inlay", "pavers_inlay", cx, cy, z0 + 6.0, z0 + 7.5, 2 * hw - 120.0, 90.0)
    glass_rail(f, cx - hw, cx + hw, cy + hd, z0 + 6.0)
    glass_rail(f, cx - hw, cx + hw, cy - hd, z0 + 6.0)
    gf = f.sub(cx, cy, 90.0, z0 + 6.0)
    glass_rail(gf, -hd, hd, hw, 0.0)
    glass_rail(gf, -hd, hd, -hw, 0.0)
    if bar:
        f.box("ter_bar", "stone", cx - hw + 320.0, cy, z0 + 6.0, z0 + 116.0, 420.0, 120.0)
        f.box("ter_bar_top", "stone_trim", cx - hw + 320.0, cy, z0 + 116.0, z0 + 122.0, 440.0, 140.0)
        f.box("ter_bar_glow", "vitrine_glow", cx - hw + 320.0, cy + 62.0, z0 + 60.0, z0 + 100.0, 400.0, 2.0)
        for k in range(4):
            sx = cx - hw + 180.0 + k * 95.0
            f.cyl("ter_stool", "black", sx, cy + 130.0, z0 + 6.0, z0 + 66.0, 18.0)
            f.cyl("ter_stool_top", "chair", sx, cy + 130.0, z0 + 66.0, z0 + 72.0, 22.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            topiary(f, cx + sx * (hw - 160.0), cy + sy * (hd - 160.0), z0 + 6.0, kind=(0 if sx > 0 else 2))
    corners = []
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            wx, wy = f.world(cx + sx * (hw - 120.0), cy + sy * (hd - 120.0))
            pf = Frame(f.b, wx, wy, f.oz + z0 + 6.0, 0.0)
            pf.cyl("ter_post", "black", 0.0, 0.0, -2.0, 410.0, 5.0)
            pf.ell("ter_bulb", "bulb_warm", 0.0, 0.0, 426.0, 5.0, 5.0, 6.0)
            corners.append((wx, wy, f.oz + z0 + 416.0))
    if len(corners) == 4:
        festoon(f.b, *corners[0], *corners[1], sag=60.0)
        festoon(f.b, *corners[2], *corners[3], sag=60.0)
    bump("roof terraces")


def flagship_tower(b, clear, rng, cx, cy, yaw, name, what):
    """A 6-storey glass flagship: stone base with display windows, curtain tiers with fins, a lit crown with the
    house name, an entrance canopy with a car, and a setback roof terrace with glass rails."""
    W, D = 3400.0, 2600.0        # W along local y (the street face), D along local x (the depth)
    tier1 = FLOOR_G + FLOOR_U                      # ground + mezzanine behind the base glass
    upper = 4 * FLOOR_U                            # four curtain floors
    H = tier1 + upper
    s = find_lot(clear, [(cx, cy)], D, W, H + 700.0, yaw, what)
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # stone base: a solid core set back ROOM+40 from every face, piers between the bays, and a fascia band on top,
    # so the display windows read as lit rooms behind glass instead of glass on solid stone
    core_in = ROOM + 40.0
    f.box("flg_core_base", "stone", 0.0, 0.0, 0.0, tier1, D - 2 * core_in, W - 2 * core_in)
    faces = {"front": (D / 2.0, 0.0, 0.0, W), "back": (-D / 2.0, 0.0, 180.0, W),
             "left": (0.0, W / 2.0, 90.0, D), "right": (0.0, -W / 2.0, -90.0, D)}
    f.box("flg_floor", "stone_white", 0.0, 0.0, 0.0, 40.0, D, W)
    for k, (fx, fy, fyaw, L) in faces.items():
        ff = f.sub(fx, fy, fyaw)
        nb = max(2, int(round((L - 200.0) / 700.0)))
        bw = (L - 200.0) / nb
        for i in range(nb):
            u = -L / 2.0 + 100.0 + bw * (i + 0.5)
            if k == "front" and i == nb // 2:
                ff.box("flg_entry", "shop_glass", 1.5, u, 0.0, tier1 - 60.0, 3.0, 220.0)
                for su in (-1.0, 1.0):          # a frame of perimeter bars, never a slab over the glass
                    ff.box("flg_entry_frame", "mullion", 6.0, u + su * 112.0, 0.0, tier1 - 110.0, 10.0, 12.0)
                ff.box("flg_entry_frame", "mullion", 6.0, u, tier1 - 122.0, tier1 - 110.0, 10.0, 236.0)
                continue
            display_window(ff, rng, u, bw - 60.0, 40.0, tier1 - 120.0)
            if i:
                ff.box("flg_pier", "stone", 6.0, u - bw / 2.0, 0.0, tier1 - 110.0, 14.0, 44.0)
        ff.box("flg_fascia", "stone_trim", 4.0, 0.0, tier1 - 110.0, tier1 - 10.0, 10.0, L)
    fn = f.sub(D / 2.0, 0.0, 0.0)
    fn.text("flag_sign", name, 12.0, 0.0, tier1 - 60.0, 17.0, (255, 240, 220))
    post_g = [clear.ground(*f.world(D / 2.0 + 295.0, sy * 255.0)) for sy in (-1.0, 1.0)]
    post_g = [z for z in post_g if z is not None]
    canopy(f.sub(D / 2.0, 0.0, 90.0), 0.0, 0.0, tier1 - 130.0, 320.0, 560.0, posts=True, edge="steel",
           post_z0=(min(post_g) - f.oz) if post_g else -40.0)
    # curtain tiers above the base
    f.box("flg_core", "glass_blue", 0.0, 0.0, tier1, tier1 + upper, D - 120.0, W - 120.0)
    for k, (fx, fy, fyaw, L) in faces.items():
        ff = f.sub(fx * (1.0 - 60.0 / max(D, W)), fy * (1.0 - 60.0 / max(D, W)), fyaw)
        curtain_face(ff, L - 120.0, tier1, tier1 + upper, glass="glass_blue", floors=4)
    f.box("flg_band", "mullion", 0.0, 0.0, tier1 + upper - 8.0, tier1 + upper + 8.0, D - 100.0, W - 100.0)
    # lit crown with the house name on two faces, then the setback roof terrace
    f.box("flg_crown", "stone_trim", 0.0, 0.0, H, H + 130.0, D - 200.0, W - 200.0)
    f.box("flg_crown_glow", "crown_glow", 0.0, 0.0, H + 30.0, H + 100.0, D - 196.0, W - 196.0)
    for fyaw, fx, fy in ((0.0, (D - 200.0) / 2.0, 0.0), (180.0, -(D - 200.0) / 2.0, 0.0)):
        ff = f.sub(fx, fy, fyaw)
        ff.text("flag_crown_sign", name, 4.0, 0.0, H + 65.0, 13.0, (255, 244, 228))
    f.light("flag_light", 0.0, 0.0, H + 200.0, 700.0, 1600.0, (255, 236, 210))
    roof_terrace_deck(f, 0.0, 0.0, (D - 200.0) / 2.0 - 120.0, (W - 200.0) / 2.0 - 120.0, H + 130.0, rng)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 400.0, what=f"flagship steps {what}")
    claim_site(clear, s, 20.0)
    log(f"  {what}: {name}, 6 storeys, crown + roof terrace, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ------------------------------------------------------------------ boutique street wall
def boutique_house(b, clear, rng, spot, yaw, W, D, floors, face_mk, name, what, exposed=("front", "back"),
                   claim=True):
    """A 2-4 storey modern boutique: local +x faces the street, W along it, D deep. Full glass ground floor with a
    lit room, entries, cream awnings and a parapet sign; punched upper windows with dark frames, glass oriel bays,
    a metal-coped parapet. Returns the site or None."""
    H = BTQ_G + (floors - 1) * BTQ_U
    s = find_lot(clear, [spot], D, W, H + 500.0, yaw, what)
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    faces = {"front": (D / 2.0, 0.0, 0.0, W), "back": (-D / 2.0, 0.0, 180.0, W),
             "left": (0.0, W / 2.0, 90.0, D), "right": (0.0, -W / 2.0, -90.0, D)}
    rich = {"front"}
    ins = {k: (ROOM + 40.0 if k in rich else 0.0) for k in faces}
    cx0, cx1 = -D / 2.0 + ins["back"], D / 2.0 - ins["front"]
    cy0, cy1 = -W / 2.0 + ins["right"], W / 2.0 - ins["left"]
    f.box("btq_core", face_mk, (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, 0.0, BTQ_G, cx1 - cx0, cy1 - cy0)
    f.box("btq_body", face_mk, 0.0, 0.0, BTQ_G, H, D, W)
    for k, (fx, fy, fyaw, L) in faces.items():
        ff = f.sub(fx, fy, fyaw)
        if k == "front":
            nb = max(1, int(round((W - 140.0) / BAY_G)))
            bw = (W - 140.0) / nb
            for i in range(nb):
                u0 = -W / 2.0 + 70.0 + bw * i + 18.0
                u1 = u0 + bw - 36.0
                uc = (u0 + u1) / 2.0
                shopfront(ff, rng, u0, u1, 0.0, BTQ_G - 80.0, interior="int_boutique", frame="black",
                          recess=32.0, room=ROOM, door_at=uc if i % 2 == 0 else None)
                if rng.random() < 0.55:
                    awning(ff, uc, u1 - u0 + 16.0, BTQ_G - 92.0, "awning_cream")
                if i:
                    ff.box("btq_pier", "stone_trim", 6.0, u0 - 9.0, 0.0, BTQ_G - 80.0, 14.0, 42.0)
            ff.box("btq_fascia", face_mk, 6.0, 0.0, BTQ_G - 80.0, BTQ_G - 6.0, 12.0, W)
            ff.text("btq_sign", name, 13.0, 0.0, BTQ_G - 44.0, 14.0, (255, 242, 224))
            nbw = max(2, int(round((W - 180.0) / 260.0)))
            bw = (W - 180.0) / nbw
            for i in range(nbw):
                u = -W / 2.0 + 90.0 + bw * (i + 0.5)
                for fl in range(1, floors):
                    z = BTQ_G + (fl - 1) * BTQ_U + 60.0
                    mk = "window_lit" if rng.random() < 0.4 else ("window_dim" if rng.random() < 0.5 else "window_dark")
                    ff.box("btq_win", mk, 1.2, u, z, z + 190.0, 2.0, 110.0)
                    for su in (-1.0, 1.0):      # perimeter frame: jambs beside the glass, a head over its top edge
                        ff.box("btq_win_frame", "mullion", 4.0, u + su * 56.0, z - 2.0, z + 186.0, 6.0, 6.0)
                    ff.box("btq_win_frame", "mullion", 4.0, u, z + 186.0, z + 192.0, 6.0, 118.0)
                    ff.box("btq_sill", "stone_trim", 9.0, u, z - 14.0, z - 2.0, 18.0, 150.0)
                if floors > 2 and i % 2 == 0:
                    ff.box("btq_oriel", "glass", 45.0, u, BTQ_G + 40.0, BTQ_G + BTQ_U + 200.0, 90.0, 150.0)
                    ff.box("btq_oriel_cap", "mullion_light", 45.0, u, BTQ_G + BTQ_U + 200.0, BTQ_G + BTQ_U + 212.0,
                           96.0, 156.0)
                    ff.box("btq_oriel_base", "mullion", 45.0, u, BTQ_G + 28.0, BTQ_G + 40.0, 96.0, 156.0)
            zc = BTQ_G + (floors - 1) * BTQ_U
            ff.box("btq_string", "stone_trim", 4.0, 0.0, zc - 6.0, zc + 4.0, 8.0, W)
        elif k in exposed:
            nb = max(1, int(round((L - 160.0) / 420.0)))
            bw = (L - 160.0) / nb
            for i in range(nb):
                u = -L / 2.0 + 80.0 + bw * (i + 0.5)
                for fl in range(1, floors):
                    z = BTQ_G + (fl - 1) * BTQ_U + 60.0
                    ff.box("btq_win_plain", "window_lit" if rng.random() < 0.22 else "window_dark", 1.2, u, z,
                           z + 190.0, 2.0, 110.0)
                    ff.box("btq_win_sill", "stone_trim", 6.0, u, z - 10.0, z, 12.0, 130.0)
    f.box("btq_cornice", "stone_trim", 0.0, 0.0, H - 18.0, H, D + 24.0, W + 24.0)
    f.box("btq_coping", "mullion_light", 0.0, 0.0, H, H + 8.0, D + 30.0, W + 30.0)
    f.box("btq_bulkhead", face_mk, -D / 4.0, 0.0, H, H + 260.0, 420.0, 520.0)
    f.box("btq_plant", "roof_dark", D / 4.0, -W / 4.0, H, H + 120.0, 180.0, 140.0)
    if claim:
        claim_site(clear, s, 20.0)
    log(f"  {what}: {floors} storeys, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s


SW_D = 1200.0          # street-wall depth (cm)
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


def split_run(rng, L, wmin=900.0, wmax=1750.0, gap=None):
    """Widths along a run of L cm, varied, with an optional gap (a None) exactly in the middle for a passage."""
    if not gap:
        widths = []
        rem = L
        while rem > 1.0:
            w = rng.uniform(wmin, wmax)
            if rem - w < wmin:
                w = rem
            widths.append(w)
            rem -= w
        return widths
    halves = []
    for _ in range(2):
        widths = []
        rem = (L - gap) / 2.0
        while rem > 1.0:
            w = rng.uniform(wmin, wmax)
            if rem - w < wmin:
                w = rem
            widths.append(w)
            rem -= w
        halves.append(widths)
    halves[1].reverse()                  # not a mirror copy, but the same total on each side of the passage
    return halves[0] + [None] + halves[1]


def build_street_wall(b, clear, rng, block, pools, sides=("front", "back", "left", "right")):
    """The boutique street wall round the block: 2-4 storey houses of their own width, white render, pale stone or
    limestone per side. Neighbours share party walls, so they are checked against everything else first and claimed
    together after."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    sites = []
    for side, yaw in side_yaws(fy).items():
        if side not in sides:
            continue
        L = INNER if side in ("front", "back") else INNER - 2.0 * SW_D
        run = split_run(rng, L, gap=(620.0 if side == "front" else None))
        u = -L / 2.0
        for i, w in enumerate(run):
            if w is None:
                u += 620.0
                continue
            uc = u + w / 2.0
            u += w
            first, last = i == 0, i == len(run) - 1
            exposed = {"front", "back"}
            if first:
                exposed.add("right")
            if last:
                exposed.add("left")
            floors = rng.randint(2, 4)
            face = rng.choice(("render", "stone_white", "limestone", "render"))
            name = pools["boutique"].pop()
            spot = rel(cx, cy, yaw, HALF - SW_D / 2.0, uc)
            s = boutique_house(b, clear, rng, spot, yaw, w, SW_D, floors, face, name,
                               f"street wall {side} {i + 1} on {block}", exposed=exposed, claim=False)
            if s is not None:
                sites.append(s)
            else:
                SKIPPED.append(f"street wall {side} {i + 1} on {block}")
    for s in sites:
        fr = site_frame(b, s)
        steps_down(fr.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 300.0,
                   what=f"steps at {block}")
    for s in sites:
        claim_site(clear, s, 40.0)
    return len(sites)


# ------------------------------------------------------------------ the forecourt: the 15 m band
def forecourt(b, clear, rng, block, side, yaw, entrance):
    """One side's 15 m band between the street wall and the block line: pale paving out toward the future sidewalk,
    street trees, topiary in stone planters along the shopfronts, lit display vitrines, planter beds, benches."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    line = OP.EDGE_KEEP + HALF - LINE_KEEP
    face = FACE
    # the strip runs out to PAVE_LINE on its +y hand too, so it owns the corner square there: each side owns the
    # corner on its +y hand, the four sides cover all four corners exactly once, and the band reaches the future
    # sidewalk with no bare square at the block corner
    pave_strip(b, clear, f, face, PAVE_LINE, -FACE, PAVE_LINE, mk="pavers_light", tile=240.0)
    gap_u = 0.0 if entrance else None
    u = -HALF + 450.0
    k = 0
    while u < HALF - 300.0:                     # street trees, 9 m apart, every other one
        if (gap_u is None or abs(u - gap_u) > 900.0) and k % 2 == 0:
            z = spot_ok(clear, f, line - 400.0, u, 110.0, 110.0, 1150.0, f"street tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(line - 400.0, u), z, yaw), rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1050.0))
        u += 450.0
        k += 1
    u = -HALF + 300.0
    j = 0
    while u < HALF - 250.0:                     # topiary pairs and vitrines along the shopfronts
        if gap_u is None or abs(u - gap_u) > 700.0:
            z = spot_ok(clear, f, face + 70.0, u, 60.0, 60.0, 260.0, f"topiary {block}")
            if z is not None:
                topiary(Frame(b, *f.world(face + 70.0, u), z, yaw), 0.0, 0.0, 0.0, kind=j % 3)
            if j % 2 == 1:
                zv = spot_ok(clear, f, face + 280.0, u + 130.0, 80.0, 80.0, 300.0, f"vitrine {block}")
                if zv is not None:
                    vitrine(Frame(b, *f.world(face + 280.0, u + 130.0), zv, yaw), 0.0, 0.0, 0.0, kind=j % 3)
        u += 430.0
        j += 1
    u = -HALF + 200.0
    while u + 600.0 <= HALF - 200.0:            # planter beds by the kerb, between the trees
        uc = u + 300.0
        if gap_u is None or abs(uc) > 1100.0:
            z = spot_ok(clear, f, line - 90.0, uc, 40.0, 300.0, 120.0, f"planter bed {block}")
            if z is not None:
                planter_bed(Frame(b, *f.world(line - 90.0, uc), z, yaw + 90.0), rng, 0.0, 0.0, 0.0, 600.0, 70.0,
                            flowers=rng.choice(("flower_white", "flower_gold")))
        u += 750.0
    u = -HALF + 700.0
    while u < HALF - 500.0:                     # benches facing the street
        if gap_u is None or abs(u - gap_u) > 800.0:
            z = spot_ok(clear, f, line - 630.0, u, 100.0, 30.0, 120.0, f"bench {block}")
            if z is not None:
                bench(Frame(b, *f.world(line - 630.0, u), z, yaw), 0.0, 0.0, 0.0, 180.0)
        u += 1400.0
    if entrance:
        entrance_stop(b, clear, rng, f, face, line, block)


def entrance_stop(b, clear, rng, f, face, line, block):
    """At the front passage: a pair of clipped cone topiaries and a saloon waiting at the kerb line."""
    zc = spot_ok(clear, f, line - 300.0, 0.0, 270.0, 110.0, 160.0, f"waiting car {block}")
    if zc is not None:
        car(Frame(b, *f.world(line - 300.0, 0.0), zc, f.yaw), 0.0, 0.0, 0.0, 90.0,
            rng.choice(("paint_nero", "paint_perla", "paint_argento")))
    for sy in (-1.0, 1.0):
        z = spot_ok(clear, f, face + 90.0, sy * 460.0, 55.0, 55.0, 260.0, f"entrance topiary {block}")
        if z is not None:
            topiary(Frame(b, *f.world(face + 90.0, sy * 460.0), z, f.yaw), 0.0, 0.0, 0.0, kind=1, size=1.1)


def build_apron(b, clear, rng, block, fy, tx=2100.0, ty=2100.0):
    """Pave the block interior out to just inside the forecourt band (tiles under buildings are skipped by the
    clearance check), then plant a small garden court: four trees, topiary, benches. Keeps freestanding towers
    from standing on bare ground. tx/ty keep the trees clear of wider footprints (the design hotel)."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, fy)
    ine = FACE - 8.0
    pave_strip(b, clear, f, -ine, ine, -ine, ine, mk="pavers_light", tile=280.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            z = spot_ok(clear, f, sx * tx, sy * ty, 130.0, 130.0, 1150.0, f"court tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(sx * tx, sy * ty), z, fy), rng, 0.0, 0.0, 0.0,
                     rng.uniform(900.0, 1100.0), leaf="leaf2", grate=False)
    for lx, ly in ((tx, 0.0), (-tx, 0.0), (0.0, ty), (0.0, -ty)):
        z = spot_ok(clear, f, lx, ly, 60.0, 60.0, 260.0, f"court topiary {block}")
        if z is not None:
            topiary(Frame(b, *f.world(lx, ly), z, fy), 0.0, 0.0, 0.0, kind=0)
    log(f"  apron court on {block}: paving, trees, topiary")


# ------------------------------------------------------------------ hotel, gallery, park, garage blocks
def build_hotel(b, clear, rng, block, fy, pools):
    """A 10-storey design hotel: double-height lit lobby behind glass with stone piers, a porte-cochere canopy with
    a car at the kerb, white-panel upper floors with strip windows and fins, a lit crown with the hotel name, and a
    rooftop terrace with glass rails, a bar, a pergola and planters."""
    W, D = 4200.0, 2000.0        # W along local y (the street face), D along local x (the depth)
    H = FLOOR_G + 9 * FLOOR_U
    cx, cy = block_inner(block)
    s = find_lot(clear, [(cx, cy)], D, W, H + 700.0, fy, f"design hotel on {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["hotel"].pop()
    core_in = ROOM + 40.0
    f.box("htl_core_base", "stone", 0.0, 0.0, 0.0, FLOOR_G, D - 2 * core_in, W - 2 * core_in)
    f.box("htl_floor", "stone_white", 0.0, 0.0, 0.0, 40.0, D, W)
    for k, (fx, fy2, fyaw, L) in {"front": (D / 2.0, 0.0, 0.0, W), "back": (-D / 2.0, 0.0, 180.0, W)}.items():
        ff = f.sub(fx, fy2, fyaw)
        nb = max(3, int(round((L - 200.0) / 700.0)))
        bw = (L - 200.0) / nb
        for i in range(nb):
            u = -L / 2.0 + 100.0 + bw * (i + 0.5)
            if k == "front" and i == nb // 2:
                ff.box("htl_entry", "shop_glass", 1.5, u, 0.0, FLOOR_G - 60.0, 3.0, 260.0)
                for su in (-1.0, 1.0):          # a frame of perimeter bars, never a slab over the glass
                    ff.box("htl_entry_frame", "mullion", 6.0, u + su * 132.0, 0.0, FLOOR_G - 110.0, 10.0, 12.0)
                ff.box("htl_entry_frame", "mullion", 6.0, u, FLOOR_G - 122.0, FLOOR_G - 110.0, 10.0, 276.0)
                continue
            display_window(ff, rng, u, bw - 60.0, 40.0, FLOOR_G - 120.0, interior="int_cream")
            if i:
                ff.box("htl_pier", "stone", 6.0, u - bw / 2.0, 0.0, FLOOR_G - 110.0, 14.0, 44.0)
        ff.box("htl_fascia", "stone_trim", 4.0, 0.0, FLOOR_G - 110.0, FLOOR_G - 10.0, 10.0, L)
    ff = f.sub(D / 2.0, 0.0, 0.0)
    ff.text("hotel_sign", name, 12.0, 0.0, FLOOR_G - 60.0, 17.0, (255, 240, 220))
    post_g = [clear.ground(*f.world(D / 2.0 + 315.0, sy * 295.0)) for sy in (-1.0, 1.0)]
    post_g = [z for z in post_g if z is not None]
    canopy(f.sub(D / 2.0, 0.0, 90.0), 0.0, 0.0, FLOOR_G - 130.0, 340.0, 640.0, posts=True, edge="steel",
           post_z0=(min(post_g) - f.oz) if post_g else -40.0)
    zc = spot_ok(clear, f, D / 2.0 + 520.0, 0.0, 270.0, 110.0, 160.0, f"hotel car {block}")
    if zc is not None:
        car(Frame(b, *f.world(D / 2.0 + 520.0, 0.0), zc, fy), 0.0, 0.0, 0.0, 90.0, "paint_notte")
    f.box("htl_body", "render", 0.0, 0.0, FLOOR_G, H, D - 80.0, W - 80.0)
    for k, (fx, fy2, fyaw, L) in {"front": ((D - 80.0) / 2.0, 0.0, 0.0, W - 80.0),
                                  "back": (-(D - 80.0) / 2.0, 0.0, 180.0, W - 80.0)}.items():
        ff = f.sub(fx, fy2, fyaw)
        for fl in range(9):
            z = FLOOR_G + fl * FLOOR_U + 90.0
            ff.box("htl_strip", "glass_dark", 1.5, 0.0, z, z + 200.0, 3.0, L)
            ff.box("htl_spandrel", "stone_white", 3.0, 0.0, z + 200.0, z + FLOOR_U - 90.0 + 90.0, 5.0, L)
        n = max(4, int(round(L / 260.0)))
        for i in range(n + 1):
            u = -L / 2.0 + L * i / n
            ff.box("htl_fin", "mullion_light", 8.0, u, FLOOR_G, H, 12.0, 18.0)
    f.box("htl_crown", "stone_trim", 0.0, 0.0, H, H + 120.0, D - 160.0, W - 160.0)
    f.box("htl_crown_glow", "sign_warm", 0.0, 0.0, H + 28.0, H + 92.0, D - 156.0, W - 156.0)
    for fyaw, fx in ((0.0, (D - 160.0) / 2.0), (180.0, -(D - 160.0) / 2.0)):
        ff = f.sub(fx, 0.0, fyaw)
        ff.text("hotel_crown_sign", name, 4.0, 0.0, H + 60.0, 13.0, (255, 236, 210))
    f.light("hotel_light", 0.0, 0.0, FLOOR_G + 100.0, 700.0, 1500.0, (255, 226, 190))
    roof_terrace_deck(f, 0.0, 0.0, (D - 160.0) / 2.0 - 120.0, (W - 160.0) / 2.0 - 120.0, H + 120.0, rng)
    claim_site(clear, s, 20.0)
    log(f"  design hotel on {block}: {name}, 10 storeys, crown + roof terrace")
    return s


def build_gallery(b, clear, rng, block, fy, pools):
    """A 2-storey glass gallery pavilion under a floating white roof: lit gallery rooms inside, a full roof terrace
    with glass rails, a shade pergola, a bar with stools, planters and festoon lights."""
    W, D = 3000.0, 2200.0        # W along local y (the street face), D along local x (the depth)
    H = 2 * 420.0
    cx, cy = block_inner(block)
    s = find_lot(clear, [(cx, cy)], D, W, H + 700.0, fy, f"gallery pavilion on {block}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    name = pools["gallery"].pop()
    f.box("gal_floor", "stone_white", 0.0, 0.0, 0.0, 12.0, D, W)
    f.box("gal_room", "int_cream", 0.0, 0.0, 12.0, H, D - 20.0, W - 20.0)
    for k, (fx, fy2, fyaw, L) in {"front": (D / 2.0, 0.0, 0.0, W), "back": (-D / 2.0, 0.0, 180.0, W),
                                  "left": (0.0, W / 2.0, 90.0, D), "right": (0.0, -W / 2.0, -90.0, D)}.items():
        ff = f.sub(fx, fy2, fyaw)
        ff.box("gal_glass", "shop_glass", 1.5, 0.0, 12.0, H, 3.0, L - 100.0)
        n = max(3, int(round((L - 100.0) / 260.0)))
        for i in range(n + 1):
            u = -(L - 100.0) / 2.0 + (L - 100.0) * i / n
            ff.box("gal_mull", "mullion", 5.0, u, 12.0, H, 8.0, 12.0)
        if k == "front":
            ff.box("gal_door", "shop_glass", 4.0, 0.0, 12.0, 320.0, 2.0, 220.0)
            ff.text("gallery_sign", name, 8.0, 0.0, H - 90.0, 15.0, (255, 242, 224))
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("gal_column", "mullion_light", sx * (D / 2.0 - 60.0), sy * (W / 2.0 - 60.0), H, H + 60.0, 24.0, 24.0)
    f.box("gal_roof", "roof_white", 0.0, 0.0, H + 60.0, H + 110.0, D + 260.0, W + 260.0)
    f.box("gal_roof_edge", "mullion_light", 0.0, 0.0, H + 60.0, H + 76.0, D + 268.0, W + 268.0)
    roof_terrace_deck(f, 0.0, 0.0, D / 2.0 + 40.0, W / 2.0 + 40.0, H + 110.0, rng)
    f.light("gallery_light", 0.0, 0.0, H - 60.0, 600.0, 1300.0, (255, 232, 205))
    claim_site(clear, s, 20.0)
    log(f"  gallery pavilion on {block}: {name}, roof terrace")
    return s


def hedge_line(b, clear, f, ax, ay, bx, by, h=95.0):
    """A clipped hedge from (ax, ay) to (bx, by) in frame f, each 5 m piece on its own ground and checked."""
    ln = math.hypot(bx - ax, by - ay)
    if ln < 200.0:
        return
    yaw = math.degrees(math.atan2(by - ay, bx - ax))      # in f's local frame
    n = max(1, int(ln // 500.0))
    step = ln / n
    for i in range(n):
        t = (i + 0.5) / n
        lx, ly = ax + (bx - ax) * t, ay + (by - ay) * t
        wx, wy = f.world(lx, ly)
        z = clear.ground(wx, wy)
        if z is None or abs(z - WATER_Z) <= WATER_TOL:
            continue
        x0, x1, y0, y1 = rect_bounds(wx, wy, step - 20.0, 80.0, f.yaw + yaw)
        if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what="hedge"):
            continue
        clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
        f.box("hedge", "box_leaf", lx, ly, z - 10.0, z + h, step - 20.0, 80.0, yaw=yaw)


def gate_pier(f, clear, lx, ly, h=190.0):
    z = spot_ok(clear, f, lx, ly, 50.0, 50.0, h + 40.0, "gate pier")
    if z is None:
        return
    f.box("pier", "plinth", lx, ly, z - 10.0, z + h, 90.0, 90.0)
    f.box("pier_cap", "plinth_cap", lx, ly, z + h, z + h + 14.0, 110.0, 110.0)
    f.ell("pier_finial", "stone_trim", lx, ly, z + h + 30.0, 24.0, 24.0, 24.0)


def build_park(b, clear, rng, block, pools):
    """A pocket park: a central square plaza with a fountain, cross walks to the four streets, four lawns edged
    with clipped hedges, specimen trees, benches, lanterns and stone gate piers."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    WALK = 560.0
    P0 = 2500.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 800.0, 0.0, f"park plaza on {block}", slope=300.0)
    if s is None:
        return False
    pf = site_frame(b, s)
    plinth(pf, s)
    R = P0 / 2.0
    pf.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, P0, P0)
    pf.box("plaza_inlay", "pavers_inlay", 0.0, 0.0, 2.0, 4.5, P0 - 300.0, 120.0)
    pf.box("plaza_inlay", "pavers_inlay", 0.0, 0.0, 2.0, 4.5, 120.0, P0 - 300.0)
    fountain(pf, 0.0, 0.0, 4.0, r=300.0)
    pf.light("park_light", 0.0, 0.0, 400.0, 450.0, 900.0, (255, 220, 180))
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, R - 260.0, 0.0)
        bench(pf, x, y, 2.0, a)                  # on the plaza slab, so no ground trace
        x, y = rel(0.0, 0.0, a + 22.5, R - 260.0, 0.0)
        lamp_post(pf, x, y, 2.0)
    claim_site(clear, s)
    for k in range(4):
        steps_down(Frame(b, s["cx"], s["cy"], s["base"], k * 90.0), clear, s, -1.0, 500.0,
                   what=f"park steps {block}")
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        pave_strip(b, clear, wf, R + RIM + 20.0, PAVE_LINE, -WALK / 2.0, WALK / 2.0, mk="pavers_light")
        for d in range(int(R + 700.0), int(edge - 600.0), 800):
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, float(d), sgn * 480.0, 90.0, 90.0, 1100.0, f"park allee tree {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(float(d), sgn * 480.0), z, a), rng, 0.0, 0.0, 0.0, 950.0)
        gate_pier(wf, clear, edge - 160.0, -WALK / 2.0 - 160.0)
        gate_pier(wf, clear, edge - 160.0, WALK / 2.0 + 160.0)
    for qx in (-1.0, 1.0):                       # four lawns in the quadrants, hedged along the walks
        for qy in (-1.0, 1.0):
            x0, x1 = sorted((qx * (WALK / 2.0 + 60.0), qx * (edge - 60.0)))
            y0, y1 = sorted((qy * (WALK / 2.0 + 60.0), qy * (edge - 60.0)))
            pave_strip(b, clear, f, x0, x1, y0, y1, mk="lawn", tile=300.0)
            for i in range(3):
                lx = qx * rng.uniform(WALK / 2.0 + 500.0, edge - 500.0)
                ly = qy * rng.uniform(WALK / 2.0 + 500.0, edge - 500.0)
                z = spot_ok(clear, f, lx, ly, 150.0, 150.0, 1300.0, f"park tree {block}")
                if z is not None:
                    tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0,
                         rng.uniform(1000.0, 1350.0), leaf=rng.choice(("leaf", "leaf2")), grate=False)
            hedge_line(b, clear, f, qx * (WALK / 2.0 + 60.0), qy * (WALK / 2.0 + 45.0), qx * (edge - 200.0),
                       qy * (WALK / 2.0 + 45.0))
            hedge_line(b, clear, f, qx * (WALK / 2.0 + 45.0), qy * (WALK / 2.0 + 60.0), qx * (WALK / 2.0 + 45.0),
                       qy * (edge - 300.0))
    log(f"park on {block}: fountain plaza, allee, lawns, hedges, benches and lanterns ({pools['square'].pop()})")
    return True


def build_garage_block(b, clear, rng, block):
    """A 4-5 deck garage in the court behind the street wall, kept and hidden: boutique-wrapped faces, a
    rooftop terrace, cars on every deck (park_r3_fashion, job 305)."""
    cx, cy = block_inner(block)
    return garage(b, clear, rng, cx, cy, front_yaw(block), 2600.0, 2600.0, rng.randint(4, 5),
                  f"garage on {block}")


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district."""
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
    return dict(zip(sorted(blocks, key=OP.seed), uses)), counts


def build_block(b, clear, rng, block, use, pools):
    """One block by its use. Returns True when something was built."""
    if use == "park":
        return build_park(b, clear, rng, block, pools)
    if use == "flagship_store":
        cx, cy = block_inner(block)
        fy = front_yaw(block)
        ok = flagship_tower(b, clear, rng, cx, cy, fy, pools["flagship"].pop(),
                            f"flagship on {block}") is not None
        if ok:
            build_apron(b, clear, rng, block, fy)
            for side, yaw in side_yaws(fy).items():
                forecourt(b, clear, rng, block, side, yaw, entrance=(side == "front"))
        return ok
    if use == "design_hotel":
        fy = front_yaw(block)
        ok = build_hotel(b, clear, rng, block, fy, pools) is not None
        if ok:
            build_apron(b, clear, rng, block, fy, tx=2100.0, ty=2700.0)
            for side, yaw in side_yaws(fy).items():
                forecourt(b, clear, rng, block, side, yaw, entrance=(side == "front"))
        return ok
    if use == "rooftop_terrace":
        ok = build_gallery(b, clear, rng, block, front_yaw(block), pools) is not None
        built = build_street_wall(b, clear, rng, block, pools, sides=("back",))
        fy = front_yaw(block)
        if ok:
            build_apron(b, clear, rng, block, fy)
        for side, yaw in side_yaws(fy).items():
            forecourt(b, clear, rng, block, side, yaw, entrance=(side == "front"))
        return ok or built > 0
    if use == "parking":
        built = build_street_wall(b, clear, rng, block, pools)
        core = build_garage_block(b, clear, rng, block)
        fy = front_yaw(block)
        for side, yaw in side_yaws(fy).items():
            forecourt(b, clear, rng, block, side, yaw, entrance=(side == "front"))
        return built > 0 or core is not None
    # boutique_row: the street wall round the block, a planted interior court, and the forecourt band
    built = build_street_wall(b, clear, rng, block, pools)
    fy = front_yaw(block)
    if built > 0:
        build_apron(b, clear, rng, block, fy)
    for side, yaw in side_yaws(fy).items():
        forecourt(b, clear, rng, block, side, yaw, entrance=(side == "front"))
    return built > 0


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
    uses, counts = assign_uses(blocks)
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
            ok = build_block(local, clear, rng, block, use, pools)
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
