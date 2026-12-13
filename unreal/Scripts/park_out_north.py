"""park_out_north: Uptown's one garage, kept but hidden (job 302 of the office swarm).

SWARM.md job table, row 302, word for word:
"Parking fix on out_north.py (base: main): hide the garage; see Parking"

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word:
"- **302 `park_out_north`** (`out_north.py`): **Keep it, hidden:** Uptown is a shopping hub: keep one garage,
  hidden (shop-wrapped street faces, rooftop garden), entrance off a side street."
"- **Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs 301-316 each
  change one script's standalone garage, same prefix and folder, base: main, nothing else changed"

Ryan's parking rule (SWARM.md top, Dec 13), word for word:
"One thing I am noticing is random parking structures way away from anything that would need it. No parking
downtown though. Parking has to be wise, not random... Oh, don't worry, up on the hill 3 miles away is a
parking structure."

This file is `out_north.py` (job 35) from main with only its garage changed: the one parking block keeps its
4-5 deck garage (same onorx_ prefix, same City/Outskirts/North folder, same court spot), but the open grille
screens come off. All four faces are wrapped as an Uptown stone building (stone piers, lit shopfronts with
awnings and signs on the ground floor, punched windows with stone surrounds above, string courses and a
dentilled cornice), the roof carries a garden (lawns with trees, a pergola terrace with cafe tables,
benches, planter beds, lamp posts and warm light) behind a stone parapet in place of the open deck screens
and rails, and the cars enter through a lit "P" portal in the garage's right-hand face, off the block's
right side street (a matching gap in that side's street wall, kept clear in its forecourt). Everything else
in the district (street walls, towers, lounge courts, park, forecourts, dome, cherub fountain) is unchanged
from out_north.py. On merge, move this file over `out_north.py` (the fix-job precedent, SWARM.md jobs
119-131) so the district has one builder; until then running it after `out_north.py` gives the same result,
as both destroy only onorx_ actors first.

SWARM.md job table, row 35 (the script this is based on), word for word:
"Uptown: lux towers, lounges, cigar and jazz, fine pubs (north district)"

SWARM.md, "35-39. District jobs", word for word (the parts that bind this job):
"Each district is now a different night out, so the mix below is replaced by its theme: build on
`district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]` (35 Uptown, ...). The
building rules in this section still hold: plinths, `EDGE_KEEP`, `outskirts_plan.seed(block)`, skip steep lots. Parks and
garages are the same as before."
"- **Park:** at least one per district: lawns, paths, trees, a playground, benches, a pond or fountain.
- **Parking:** at least one 4-6 deck garage per district (same look as job 24, own prefix).
Keep buildings `EDGE_KEEP` (15 m) inside the block line so sidewalks and job 34's lamps stay clear. Pick each block's use
with `outskirts_plan.seed(block)`, so a re-run gives the same district. Leave a block empty (logged) rather than force a
building onto steep or blocked ground."

SWARM.md, "The city direction", word for word:
"- **Uptown**: the classy end of nightlife, an older and richer crowd. Lounges, cigar and jazz, fine pubs, luxury
  residential towers above, a Rodeo Drive feel by the Marina. The north district (35) and its boulevard (68)."

SWARM.md, "Themes for 35, 37, 38 and 39", word for word:
"- **35 Uptown:** luxury residential towers (slim, tall, glass and white stone, big terraces, a lit crown) over a base of
  lounges, a cigar lounge, a jazz club and fine pubs with dark glass fronts and warm light. Quieter streets, wide planted
  sidewalks, valet drop-offs. **Picture to match (Dec 12): `references/city/uptown.png`**, "bougie and gangster",
  Rodeo Drive / Sunset Boulevard by the Marina. Along every Uptown street, a street wall of 4-7 storey white and cream
  classical stone buildings (carved cornices, balustraded balconies, tall arched windows, striped awnings over lit
  boutiques and cafes) with the towers set back behind it; one corner building with a copper-and-verdigris dome (it's in
  Ryan's picture, so it's the one exception to no browns); red carpets, gold stanchions and a canopy at each hotel and
  apartment entrance with a luxury car at the kerb; sidewalk cafe seating; topiary in stone planters; and a marble
  fountain plaza with cherub statues in Uptown's park block. Job 68 does the boulevard down to the Marina."

Ryan (Dec 12, SWARM.md): "this is the kind of shit that I want don't fall short of it."

What it builds (label prefix onorx_, folder City/Outskirts/North; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("uptown"). Each block gets one use from
district_plan.THEMES["uptown"] (whole blocks by share, every use at least one, placed with outskirts_plan.seed):
  every block but the parks: a street wall round all four sides of the block's buildable square (EDGE_KEEP in from
      the block line): 4-7 storey white or cream classical stone buildings 13 m deep, each on its own plinth and lot,
      with rusticated ground floors of lit shops set in real rooms behind glass, striped or cream awnings, tall arched
      piano-nobile windows with voussoirs and stone balconettes, hooded or pedimented upper windows with French
      mullions, pilasters or quoins, dentils, a three-course cornice and a balustraded parapet. The front side (facing
      the district centre) has a 10 m drive-in passage with a lit canopy, a red carpet with brass stanchions, a valet
      stand and a luxury saloon at the kerb. One corner building (on the block nearest the centre) carries a ribbed
      copper dome on a stone drum with a lantern.
  lux_tower:  behind the street wall, a slim 22-30 storey residential tower: double-height lit lobby facing the passage,
      white stone corner piers and floor bands, a curtain wall with mullions and lit panes, glass-railed balconies on
      two faces, big wrap-round corner terraces with topiary, a lit glass crown with stone fins, a mast.
  lounge_row: the street wall's ground floor is lounges (dark glass, warm rooms, black canopies with brass edges);
      the court behind is a private garden with a small marble fountain.
  fine_pub:   the same, with two headline venues on the corner buildings (a cigar lounge, a jazz club, a fine pub or a
      wine room, invented names on brass-framed fronts).
  parking:    the court holds the one 4-5 deck garage, hidden (job 302): shop-wrapped stone faces on all
              four sides (lit shops and awnings at street level, punched windows above, cornice, no open
              screens), a rooftop garden on the roof slab (lawns, trees, pergola cafe terrace, benches,
              planter beds, lamps) behind a stone parapet, cars on the decks inside, and the vehicle
              entrance a lit "P" portal with a barrier arm in its right-hand face off the right side
              street, through a gap in that side's street wall.
  park:       a marble fountain plaza on a stone plinth (a two-tier marble fountain, four marble cherubs on pedestals
      pouring into the basin, a black marble ring, benches and lanterns round it), walks to the four streets with an
      allee, benches and lanterns, four lawns edged with clipped hedges, specimen trees, a small playground, gate
      topiary and street trees round the edge.
  every block's 15 m band to the block line: herringbone paving tilted to the ground out to job 34's sidewalk, street
      trees by the sidewalk (job 34's kerb lamps light the band), topiary in carved stone planters along the
      shopfronts, cafe tables with cream umbrellas in front of the cafes, planter beds, paved corners with a specimen
      tree. Job 68 dresses the boulevard itself.
Every shop, lounge, venue and tower gets an invented name (lit TextRender signs). Whites, creams, greys, glass, black
and brass, warm light in windows, shops and signs; copper only on the dome.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with onorx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: buildings, courts, steps, trees, lanterns, planters, cafe tables, entrances, cars.
  Paving checks each tile. A spot that has no ground, is steeper than OP.SLOPE_BUILD or is in the way is skipped and
  logged. A block's street-wall buildings are claimed together once the wall is done (their plinths share party walls).
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest, so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line. Forecourt pieces stay LINE_KEEP inside it, so the street, job 34's
  sidewalks (their base course ends on the block line) and its lamps stay clear. The ring paving and the park walks
  run on to PAVE_KEEP (3 cm) inside the line, so they meet job 34's sidewalk with no bare strip between.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 34 out_roads):
    py "Scripts/park_out_north.py"
Log: park_out_north.txt next to this script.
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

P = "onorx_"
FOLDER = "City/Outskirts/North"
THEME = "uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "white_trim": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "marble": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass_body": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "int_boutique": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "int_jewel": [SF + "MI_SF_Panel_jewel", SF + "MI_SF_Panel_boutique"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_lounge": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "aviation": ["/Game/City/Rooftops/M_Roof_RedLight"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "spandrel": [SF + "MI_SF_BlackStone", "/Game/City/Rooftops/M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "copper": ["/Game/Bay/M_Bay_CopperRoof"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", "/Game/City/Rooftops/M_Roof_Grey"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", "/Game/City/Rooftops/M_Roof_Metal"],
    "awning_stripe": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_stripe2": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "carpet": ["/Game/City/RealBuildings/M_RBT_Awning2", LX + "M_Lifex_AwningRed"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "play_pad": [LX + "M_Lifex_PaverBorder", "/Game/City/Plazas/M_PLZ_Concrete"],
    "line_white": ["/Game/City/Plazas/M_PLZ_White"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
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
    "boutique": ["Maison Verlaine", "Atelier Corvane", "Halloran & Vey", "Sorrel & Pike", "Maison Ardelle",
                 "Linden Row Couture", "Ostrander Tailors", "Vireaux", "Calloway Atelier", "Belmaine",
                 "Hartwell Leather", "Sauvenne", "Pemberly & Lute", "Maison Orsini-Vale", "Thessaly"],
    "cafe": ["Cafe Orsolin", "The Linden Terrace", "Bramwell Cafe", "Cafe Sauvelle", "Petit Marchand",
             "The Gilded Spoon", "Cafe Marivaux", "Rowan & Rye", "The Morning Parlour", "Cafe Belvane",
             "Larkspur Patisserie", "The Ivory Cup"],
    "jeweller": ["Aldren Fine Jewels", "Maison Severin", "Kestwick Diamonds", "Orlov & Daine", "Vantelle Joaillier",
                 "Hallam Watches", "Cordell & Finch", "Maison Lisandre"],
    "lounge": ["Marlowe Room", "Hollis & Wren", "Ember Hall", "Tilden House", "The Quiet Parlour", "Sable Lane",
               "Ashcombe Bar", "Corvane", "The Long Table", "Northgate Cocktail Room", "Ormsby Dining",
               "Fenwick Lounge", "The Velvet Ledger", "Ashgrove Lounge", "The Brass Owl", "Wexley Supper Club"],
    "cigar": ["Halden Cigar Room", "The Varne Smoking Room", "Calloway & Son Cigar Lounge"],
    "jazz": ["Silverquay Jazz House", "The Dim Ember", "Cobalt Keys"],
    "pub": ["Harrow & Finch", "The Gilt Tankard", "Brindley Public House"],
    "wine": ["Vellum Wine Rooms", "Calder & Rowe", "The Ivory Cellar"],
    "tower": ["The Aurelian", "One Vellmont Park", "The Serelle", "Ostrander House", "The Corvina Residences",
              "Wrenfield Tower"],
}
# When a kind's list above runs out, more names are made from invented surnames and that kind's patterns, so every
# shop, lounge, venue and tower still gets a sign, and no name repeats anywhere in the district (all made up).
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly",
              "Albrecht", "Brisenden", "Calvane", "Delacourt", "Emberly", "Fenmore", "Gilroyd", "Hesketh", "Ilsley",
              "Kestrel", "Lavalliere", "Mordaunt", "Orrin", "Pemberton-Hale", "Rathmore", "Sinclaire", "Trevane"]
NAME_PATTERNS = {
    "boutique": ["Maison {s}", "Atelier {s}", "{s} & {t}", "{s} Couture", "{s} Tailors", "{s} Leather"],
    "cafe": ["Cafe {s}", "The {s} Terrace", "{s} Patisserie", "{s} & {t} Coffee", "The {s} Parlour"],
    "jeweller": ["{s} Fine Jewels", "Maison {s} Joaillier", "{s} & {t} Watches", "{s} Diamonds"],
    "lounge": ["The {s} Room", "{s} Lounge", "{s} & {t}", "{s} Supper Club", "The {s} Bar"],
    "cigar": ["{s} Cigar Room", "The {s} Smoking Room"],
    "jazz": ["The {s} Jazz House", "{s} Keys"],
    "pub": ["The {s} Arms", "{s} & {t} Public House"],
    "wine": ["{s} Wine Rooms", "The {s} Cellar"],
    "tower": ["The {s} Residences", "{s} Tower", "One {s} Park"],
}

# ================================================================== shared district kit (same in out_north/out_south/out_west)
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
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (job 34's base course ends on the line)
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting job 34's sidewalk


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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")   # material keys that never cast shadows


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


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = clear.ground(x, y)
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
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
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
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0, pitch=0.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a lantern with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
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


def red_carpet(f, lx, ly, z0, length, width=180.0, yaw=0.0):
    """A red carpet out from a door, with brass stanchions and ropes down both sides. Runs along local -y of yaw."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("carpet", "carpet", 0.0, -length / 2.0, 0.5, 2.0, width, length)
    n = max(2, int(length / 180.0) + 1)
    for sx in (-1.0, 1.0):
        x = sx * (width / 2.0 + 30.0)
        for i in range(n):
            y = -length * i / (n - 1)
            cf.cyl("stanchion", "brass", x, y, 0.0, 4.0, 16.0)
            cf.cyl("stanchion", "brass", x, y, 4.0, 92.0, 2.6)
            cf.ell("stanchion", "brass", x, y, 96.0, 5.0, 5.0, 5.0)
            if i:
                cf.rod("rope", "carpet", x, y + length / (n - 1) / 2.0, 86.0, length / (n - 1) - 8.0, 1.8,
                       roll=90.0)
    bump("red carpets")


def canopy(f, lx, ly, z, depth, width, posts=True, edge="brass", yaw=0.0, soffit="soffit_glow", post_z0=0.0):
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


def curtain_wall(f, rng, u0, u1, z0, z1, floor_h, bay, glass="glass", lit="window_lit", lit_share=0.25,
                 mull="mullion", spandrel="spandrel", depth=0.0):
    """A curtain wall on a face frame (local x out of the face, y along it) from u0 to u1, z0 to z1: glass panes
    (a share lit warm from inside at night), vertical mullions every bay, a transom and spandrel at every floor.
    depth is the face's x (the glass sits 4 cm in front of it)."""
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh
        for i in range(nb):
            u = u0 + bw * (i + 0.5)
            mk = lit if rng.random() < lit_share else glass
            f.box("cw_pane", mk, depth + 4.0, u, zb + 70.0, zb + fh - 4.0, 3.0, bw - 6.0)
        f.box("cw_spandrel", spandrel, depth + 5.0, (u0 + u1) / 2.0, zb, zb + 70.0, 4.0, u1 - u0)
        f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, zb + 66.0, zb + 74.0, 8.0, u1 - u0)
    for i in range(nb + 1):
        f.box("cw_mullion", mull, depth + 9.0, u0 + bw * i, z0, z1, 10.0, 7.0)
    f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, z1 - 4.0, z1 + 4.0, 8.0, u1 - u0)


def shopfront(f, rng, u0, u1, z0, z1, interior="interior_warm", glass="shop_glass", frame="black", depth=0.0,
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
        f.box("sf_door", "brass", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)   # pull handle


# ------------------------------------------------------------------ ground-following paving, spots, park parts, garage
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
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def cone_down(f, label, mk, lx, ly, z0, z1, r):
    """A cone standing on its point (the underside of a fountain bowl): base at z1, point at z0."""
    x, y = f.world(lx, ly)
    f.b.cone(label, mk, x, y, f.oz + (z0 + z1) / 2.0, z1 - z0, r, f.yaw, 180.0, 0.0)


def playground(b, clear, f, lx, ly, block):
    """A small fenced playground on a soft pad: a swing frame with two seats, a slide tower, a climbing dome."""
    z = spot_ok(clear, f, lx, ly, 520.0, 420.0, 400.0, f"playground {block}")
    if z is None:
        return
    pf = Frame(b, *f.world(lx, ly), z, f.yaw)
    pf.box("play_pad", "play_pad", 0.0, 0.0, -12.0, 4.0, 1040.0, 840.0)
    for sx in (-1.0, 1.0):                       # low railing round the pad
        pf.box("play_rail", "black", sx * 520.0, 0.0, 4.0, 90.0, 5.0, 840.0)
        pf.box("play_rail", "black", 0.0, sx * 420.0, 4.0, 90.0, 1040.0 if sx > 0 else 700.0, 5.0)
    for sy in (-1.0, 1.0):                       # swing A-frames and top bar
        for lean in (-1.0, 1.0):
            pf.rod("swing_leg", "black", -250.0 + lean * 45.0, sy * 200.0, 125.0, 260.0, 4.5, pitch=lean * 20.0)
    pf.rod("swing_bar", "black", -250.0, 0.0, 250.0, 420.0, 5.0, roll=90.0)
    for sy in (-90.0, 90.0):
        for cy in (-22.0, 22.0):
            pf.box("swing_chain", "steel", -250.0, sy + cy, 50.0, 248.0, 1.5, 1.5)
        pf.box("swing_seat", "black", -250.0, sy, 46.0, 52.0, 24.0, 50.0)
    pf.box("slide_deck", "steel", 200.0, -150.0, 150.0, 158.0, 140.0, 140.0)
    for dx in (-65.0, 65.0):
        for dy in (-65.0, 65.0):
            pf.box("slide_post", "black", 200.0 + dx, -150.0 + dy, 4.0, 250.0, 9.0, 9.0)
    pf.box("slide_roof", "awning_cream", 200.0, -150.0, 250.0, 256.0, 160.0, 160.0)
    for k in range(5):                           # ladder rungs
        pf.box("slide_rung", "steel", 125.0, -150.0, 25.0 + k * 28.0, 29.0 + k * 28.0, 4.0, 60.0)
    sl = math.hypot(260.0, 150.0)
    pf.boxc("slide_chute", "steel", 200.0, -150.0 + 70.0 + 130.0, 80.0, 60.0, sl, 4.0,
            roll=math.degrees(math.atan2(150.0, 260.0)))
    for dx in (-110.0, 110.0):                   # monkey bars: two ladders and the rungs between
        for dy in (-35.0, 35.0):
            pf.box("climb_post", "black", 250.0 + dx, 230.0 + dy, 4.0, 210.0, 6.0, 6.0)
        for k in range(6):
            pf.box("climb_rung", "steel", 250.0 + dx, 230.0, 30.0 + k * 32.0, 33.0 + k * 32.0, 3.0, 70.0)
    for dy in (-35.0, 35.0):
        pf.box("climb_rail", "black", 250.0, 230.0 + dy, 206.0, 212.0, 226.0, 6.0)
    for k in range(7):
        pf.box("climb_rung", "steel", 250.0 - 90.0 + k * 30.0, 230.0, 206.0, 209.0, 3.0, 70.0)
    bump("playgrounds")


def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white", names=None):
    """Job 302: the one Uptown garage, kept but hidden. Inside it is still a 4-5 deck garage (job 24's bones:
    slabs, a column grid, painted bays with parked cars, lit soffits, a ramp along one side and a stone stair
    core with a lit glass slot), but the open deck screens are gone. All four faces are wrapped as an Uptown
    stone shop building (stone piers, lit shopfronts with awnings and signs at street level, punched windows above,
    string courses and a dentilled cornice, in the street_wall look); the roof slab carries a garden (lawns
    with trees, a pergola cafe terrace, benches, planter beds, lamps) behind a stone parapet; and the cars
    come in through a lit "P" portal with a barrier arm in the right-hand face, off the block's right side
    street (build_street_wall leaves a matching gap in that side's wall on parking blocks). Local x is w,
    local +x faces the block's front street, local -y is its right-hand face. `names` is the run's name
    pools, for the shop signs."""
    lh = 320.0
    h = decks * lh + 160.0
    s = find_lot(clear, [(cx, cy)], w, d, h, yaw, what)
    if s is None:
        SKIPPED.append(what)
        return None
    f = site_frame(b, s)
    plinth(f, s)
    core = (-w / 2.0 + 300.0, d / 2.0 - 300.0, 300.0)            # stair core centre and half size
    ramp = (w / 2.0 - 200.0, d / 2.0 - 1000.0, 200.0, 600.0)     # ramp centre and half sizes (x, y)
    rz = decks * lh + 30.0                                      # top of the roof slab: the garden stands here
    top = rz                                                    # the wrapped facade ends at the roof slab

    def free(lx, ly, hx, hy):
        for ox, oy, ax, ay in ((core[0], core[1], core[2], core[2]), ramp):
            if abs(lx - ox) < hx + ax + 20.0 and abs(ly - oy) < hy + ay + 20.0:
                return False
        return True

    for k in range(decks + 1):
        z = k * lh
        f.box("gar_slab", "concrete", 0.0, 0.0, z, z + 30.0, w, d)
    nx = max(2, int(w // 750.0))
    ny = max(2, int(d // 1100.0))
    rows = [-d / 2.0 + 550.0 + i * 1100.0 for i in range(ny) if -d / 2.0 + 550.0 + i * 1100.0 < d / 2.0 - 400.0]
    for k in range(decks):
        z = k * lh + 30.0
        for i in range(nx + 1):
            lx = -w / 2.0 + 120.0 + (w - 240.0) * i / nx
            for j in range(ny + 1):
                ly = -d / 2.0 + 120.0 + (d - 240.0) * j / ny
                if k == 0 and (abs(lx) > w / 2.0 - 260.0 or abs(ly) > d / 2.0 - 260.0):
                    continue            # the wrapped shops' lit rooms stand along the ground-deck faces
                if free(lx, ly, 25.0, 25.0) and all(abs(ly - r) > 290.0 for r in rows):
                    f.box("gar_column", "concrete", lx, ly, z, (k + 1) * lh, 50.0, 50.0)
        for ly in rows:
            lx = -w / 2.0 + 400.0
            while lx < w / 2.0 - 300.0:
                near_face = k == 0 and (abs(lx) > w / 2.0 - 450.0 or abs(ly) > d / 2.0 - 450.0)
                if free(lx, ly, 100.0, 255.0) and not near_face:
                    if rng.random() < 0.72:
                        car(f, lx, ly, z, 90.0 if (ly < 0) else -90.0,
                            rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
                    f.box("gar_stripe", "line_white", lx + 140.0, ly, z, z + 0.6, 8.0, 500.0)
                lx += 280.0
        f.box("gar_light", "soffit_glow", 0.0, 0.0, (k + 1) * lh - 3.0, (k + 1) * lh, 40.0, d - 400.0)
    rl = math.hypot(2 * ramp[3], lh)
    f.boxc("gar_ramp", "concrete", ramp[0], ramp[1], lh / 2.0, 2 * ramp[2], rl, 25.0,
           roll=-math.degrees(math.atan2(lh, 2 * ramp[3])))
    f.box("gar_core", core_mk, core[0], core[1], 0.0, h, 2 * core[2], 2 * core[2])
    f.box("gar_core_glass", "window_lit", core[0] + core[2] + 1.0, core[1], 40.0, h - 60.0, 2.0, 140.0)

    # ---- the wrap: stone faces with shops at street level and punched windows above, on all four sides ----
    sign_k = [0]

    def next_name():
        if not names:
            return None
        kind = ("boutique", "cafe")[sign_k[0] % 2]
        sign_k[0] += 1
        pool = names.get(kind) or names.get("boutique")
        return pool.pop() if pool else None

    floor_rows = []
    zr, first = FLOOR_G, True
    while zr + (FLOOR_1 if first else FLOOR_U) <= top - 30.0:
        rh = FLOOR_1 if first else FLOOR_U
        floor_rows.append((zr, zr + rh, 265.0 if first else 215.0, 70.0 if first else 60.0))
        zr += rh
        first = False
    last_top = floor_rows[-1][1] if floor_rows else FLOOR_G
    faces = [("front", f.sub(w / 2.0 + 10.0, 0.0, 0.0), w, False),
             ("back", f.sub(-(w / 2.0 + 10.0), 0.0, 180.0), w, False),
             ("left", f.sub(0.0, d / 2.0 + 10.0, 90.0), d, False),
             ("right", f.sub(0.0, -(d / 2.0 + 10.0), -90.0), d, True)]
    for fname, ff, L, portal_face in faces:
        nb = 5 if portal_face else max(3, int(round(L / 420.0)))
        bw = L / nb
        divs = [-L / 2.0 + bw * i for i in range(nb + 1)]
        for i in range(nb + 1):
            u = divs[i] + (32.0 if i == 0 else (-32.0 if i == nb else 0.0))
            ff.box("gar_pier", core_mk, 8.0, u, 0.0, top, 16.0, 64.0)
        for ri, (z0, z1, wh, woff) in enumerate(floor_rows):
            ff.box("gar_band", core_mk, -5.0, 0.0, z0, z1, 10.0, L)
            ff.box("gar_string", "stone_trim", 7.0, 0.0, z0, z0 + 32.0, 34.0, L)
            for i in range(nb):
                window(ff, rng, (divs[i] + divs[i + 1]) / 2.0, z0 + woff, 170.0, wh,
                       hood=1 if ri == 0 else 0)
        if top > last_top:
            ff.box("gar_band", core_mk, -5.0, 0.0, last_top, top, 10.0, L)
        ff.box("gar_cornice", "stone_trim", 12.0, 0.0, top - 28.0, top, 48.0, L)
        n_d = int(L / 26.0)
        for i in range(n_d):
            ff.box("gar_dentil", "stone_trim", 15.0, -L / 2.0 + 13.0 + (L - 26.0) * i / max(1, n_d - 1),
                   top - 42.0, top - 28.0, 30.0, 12.0)
        for i in range(nb):
            u0 = divs[i] + (64.0 if i == 0 else 32.0)
            u1 = divs[i + 1] - (64.0 if i == nb - 1 else 32.0)
            uc, segw = (u0 + u1) / 2.0, u1 - u0
            if portal_face and abs(uc) < bw / 2.0:
                # the side-street vehicle entrance, in the middle bay of the right-hand face: a dark portal
                # with stone jambs and lintel, a lit "P", a threshold, a barrier arm and ticket post
                ff.box("gar_portal_dark", "black", -70.0, 0.0, 2.0, 292.0, 6.0, 436.0)
                for sgn in (-1.0, 1.0):
                    ff.box("gar_portal_jamb", core_mk, 0.0, sgn * 209.0, 0.0, FLOOR_G, 20.0, 18.0)
                ff.box("gar_portal_lintel", core_mk, -5.0, 0.0, 300.0, FLOOR_G, 10.0, 436.0)
                ff.box("gar_threshold", "concrete", -80.0, 0.0, -2.0, 3.0, 340.0, 400.0)
                ff.box("gar_portal_soffit", "soffit_glow", -20.0, 0.0, 292.0, 300.0, 120.0, 400.0)
                ff.text("garage_P", "P", 12.0, 0.0, 408.0, 110.0, (255, 220, 170))
                ff.box("gar_barrier_post", "black", 45.0, 265.0, 0.0, 110.0, 28.0, 28.0)
                ff.box("gar_ticket", "steel", 45.0, 265.0, 110.0, 126.0, 24.0, 24.0)
                ff.rod("gar_barrier_arm", "carpet", 45.0, 55.0, 102.0, 420.0, 5.0, roll=90.0)
                ff.box("gar_barrier_tip", "steel", 45.0, -165.0, 94.0, 110.0, 12.0, 30.0)
                ff.light("gar_portal_light", 30.0, 0.0, 260.0, 500.0, 1100.0)
                continue
            ff.box("gar_header", core_mk, -5.0, uc, 390.0, FLOOR_G, 10.0, segw)
            shopfront(ff, rng, u0, u1, 0.0, 390.0, interior="int_boutique" if i % 2 == 0 else "int_cafe",
                      frame="brass" if (fname == "front" and i % 3 == 1) else "black",
                      depth=0.0, recess=30.0, room=200.0, door_at=uc if i % 2 == 0 else None)
            if fname != "back":
                awning(ff, uc, segw + 20.0, 385.0, ("awning_stripe", "awning_cream", "awning_stripe2")[i % 3])
            nm = next_name()
            if nm:
                ff.text("sign_garage", nm, 12.0, uc, 524.0, 22.0, (40, 36, 30))
    for (z0, _z1, _wh, _woff) in floor_rows:      # corner blocks where the per-face string courses meet
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                f.box("gar_string", "stone_trim", sx * (w / 2.0 + 17.0), sy * (d / 2.0 + 17.0),
                      z0, z0 + 32.0, 34.0, 34.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("gar_cornice", "stone_trim", sx * (w / 2.0 + 23.0), sy * (d / 2.0 + 23.0),
                  top - 28.0, top, 46.0, 46.0)

    # ---- the rooftop garden on the roof slab, behind a stone parapet ----
    for sgn in (-1.0, 1.0):
        f.box("gar_parapet", core_mk, 0.0, sgn * (d / 2.0 - 25.0), rz, rz + 105.0, w, 50.0)
        f.box("gar_parapet_coping", "stone_trim", 0.0, sgn * (d / 2.0 - 25.0), rz + 105.0, rz + 117.0, w + 8.0, 64.0)
        f.box("gar_parapet", core_mk, sgn * (w / 2.0 - 25.0), 0.0, rz, rz + 105.0, 50.0, d - 100.0)
        f.box("gar_parapet_coping", "stone_trim", sgn * (w / 2.0 - 25.0), 0.0, rz + 105.0, rz + 117.0, 64.0, d - 114.0)
    f.box("gar_roof_terrace", "pavers", 0.0, 0.0, rz + 0.5, rz + 6.0, 1400.0, 1400.0)
    f.box("gar_roof_landing", "pavers", -975.0, 975.0, rz + 0.5, rz + 6.0, 500.0, 500.0)
    for sx, sy in ((1.0, 1.0), (1.0, -1.0), (-1.0, -1.0)):      # three lawns; the fourth corner is the stair core
        f.box("gar_lawn_edge", "planter", sx * 975.0, sy * 975.0, rz + 0.5, rz + 8.0, 500.0, 500.0)
        f.box("gar_lawn", "lawn", sx * 975.0, sy * 975.0, rz + 8.0, rz + 18.0, 450.0, 450.0)
        tree(f, rng, sx * 975.0, sy * 975.0, rz + 18.0, rng.uniform(700.0, 850.0), leaf="leaf2", grate=False)
    f.box("gar_core_door", "black", core[0] + core[2] + 3.0, core[1], rz, rz + 220.0, 4.0, 140.0)
    f.box("gar_core_door", "steel", core[0] + core[2] + 6.0, core[1] + 55.0, rz + 95.0, rz + 105.0, 3.0, 36.0)
    f.light("gar_core_light", core[0] + core[2] + 30.0, core[1], rz + 250.0, 400.0, 1000.0)
    topiary(f, -580.0, 780.0, rz, 1, 1.2)
    topiary(f, -580.0, 1120.0, rz, 1, 1.2)
    for px in (-450.0, 450.0):
        for py in (200.0, 600.0):
            f.cyl("gar_pergola_post", "black", px, py, rz + 6.0, rz + 300.0, 7.0)
    for py in (200.0, 600.0):
        f.box("gar_pergola_beam", "black", 0.0, py, rz + 288.0, rz + 300.0, 980.0, 14.0)
    for px in range(-450, 451, 150):
        f.box("gar_pergola_slat", "steel", float(px), 400.0, rz + 300.0, rz + 306.0, 8.0, 560.0)
    for tx in (-300.0, 0.0, 300.0):
        bistro_set(f, rng, tx, 400.0, rz + 6.0, umbrella="", chairs=3)
    for tx in (-300.0, 300.0):
        bistro_set(f, rng, tx, -400.0, rz + 6.0, chairs=2)
    bench(f, 950.0, 0.0, rz, 0.0)
    bench(f, -950.0, 0.0, rz, 180.0)
    bench(f, 0.0, 950.0, rz, 90.0)
    bench(f, 0.0, -950.0, rz, -90.0)
    planter_bed(f, rng, 100.0, 1150.0, rz, 800.0, 70.0)
    planter_bed(f, rng, 0.0, -1150.0, rz, 1200.0, 70.0)
    planter_bed(f.sub(1150.0, 0.0, 90.0), rng, 0.0, 0.0, rz, 1000.0, 70.0)
    planter_bed(f.sub(-1150.0, -200.0, 90.0), rng, 0.0, 0.0, rz, 800.0, 70.0)
    for lx, ly in ((650.0, 650.0), (650.0, -650.0), (-650.0, -650.0), (-600.0, 600.0)):
        lamp_post(f, lx, ly, rz + 6.0)
    f.light("gar_roof_light", 0.0, 400.0, rz + 260.0, 600.0, 1300.0)
    f.light("gar_roof_light", 0.0, -400.0, rz + 240.0, 400.0, 1100.0)
    bump("rooftop gardens")
    claim_site(clear, s, 20.0)
    bump("garage decks", decks)
    log(f"  {what}: {decks} decks, shop-wrapped faces, rooftop garden, side-street P portal")
    return s




# ================================================================== classical stone street buildings
FLOOR_G = 480.0        # ground floor (shops, lounges) floor to floor
FLOOR_1 = 430.0        # piano nobile
FLOOR_U = 345.0        # upper floors
BAY_G = 430.0          # shop bay
BAY_U = 340.0          # window bay above
ROOM = 280.0           # depth of the lit room behind a shopfront

GROUND_LOOKS = {       # interior, glass, awning (None: a flat canopy), sign colour, frame
    "boutique": {"interior": "int_boutique", "awning": "awning_stripe", "sign": (40, 36, 30), "frame": "black"},
    "jeweller": {"interior": "int_jewel", "awning": "awning_cream", "sign": (40, 36, 30), "frame": "brass"},
    "cafe": {"interior": "int_cafe", "awning": "awning_stripe2", "sign": (40, 36, 30), "frame": "black"},
    "lounge": {"interior": "int_lounge", "awning": None, "sign": (255, 214, 160), "frame": "black"},
    "venue": {"interior": "int_lounge", "awning": None, "sign": (255, 220, 170), "frame": "brass"},
}


def window(ff, rng, u, z0, ww, wh, arched=False, hood=0, mull="white_trim"):
    """A tall window on a face frame (x out of the wall, y along it): a recessed pane (lit, dim or dark), a stone
    architrave, a projecting sill, French mullions, and a hood: 0 none, 1 cornice, 2 triangular pediment."""
    r = rng.random()
    mk = "window_lit" if r < 0.34 else ("window_dim" if r < 0.55 else "window_dark")
    ff.box("win_pane", mk, 1.2, u, z0, z0 + wh, 2.0, ww)
    ff.box("win_mull", mull, 2.6, u, z0, z0 + wh, 3.0, 5.0)
    ff.box("win_mull", mull, 2.6, u, z0 + wh * 0.72, z0 + wh * 0.72 + 5.0, 3.0, ww)
    for s in (-1.0, 1.0):
        ff.box("win_surround", "stone_trim", 6.0, u + s * (ww / 2.0 + 7.0), z0 - 4.0, z0 + wh + 4.0, 12.0, 14.0)
    ff.box("win_sill", "stone_trim", 9.0, u, z0 - 14.0, z0 - 2.0, 18.0, ww + 44.0)
    top = z0 + wh
    if arched:
        ff.rod("win_arch", mk, 0.6, u, top, 2.0, ww / 2.0, pitch=90.0)
        for k in range(7):                       # voussoirs round the arch, the middle one the keystone
            a = math.radians(15.0 + k * 25.0)
            rr = ww / 2.0 + 8.0
            ff.boxc("win_voussoir", "stone_trim", 6.0, u + math.cos(a) * rr, top + math.sin(a) * rr,
                    12.0, 14.0, 22.0 if k == 3 else 16.0, roll=-(15.0 + k * 25.0 - 90.0))
    else:
        ff.box("win_surround", "stone_trim", 6.0, u, top, top + 16.0, 12.0, ww + 28.0)
        if hood == 1:
            ff.box("win_hood", "stone_trim", 12.0, u, top + 26.0, top + 40.0, 22.0, ww + 60.0)
            for s in (-1.0, 1.0):
                ff.box("win_console", "stone_trim", 10.0, u + s * (ww / 2.0 + 18.0), top + 4.0, top + 26.0, 16.0, 10.0)
        elif hood == 2:
            for s in (-1.0, 1.0):
                ff.boxc("win_pediment", "stone_trim", 11.0, u + s * (ww + 50.0) / 4.0, top + 44.0, 20.0,
                        (ww + 60.0) / 2.0 / math.cos(math.radians(18.0)), 9.0, roll=s * 18.0)
            ff.box("win_hood", "stone_trim", 11.0, u, top + 18.0, top + 30.0, 20.0, ww + 66.0)


def balconette(ff, u, z, width, depth=70.0):
    """A stone balcony on two corbels with turned balusters and a handrail, its floor at z."""
    ff.box("bal_slab", "stone_trim", depth / 2.0, u, z - 14.0, z, depth, width)
    for s in (-1.0, 1.0):
        ff.box("bal_corbel", "stone_trim", depth / 2.0 - 8.0, u + s * (width / 2.0 - 18.0), z - 50.0, z - 14.0,
               depth - 16.0, 16.0)
    n = max(3, int(width / 16.0))
    for i in range(n):
        y = u - width / 2.0 + 10.0 + (width - 20.0) * i / (n - 1)
        ff.cyl("baluster", "stone_trim", depth - 10.0, y, z, z + 72.0, 4.2)
    for s in (-1.0, 1.0):
        ff.box("bal_post", "stone_trim", depth / 2.0, u + s * (width / 2.0 - 7.0), z, z + 80.0, depth - 4.0, 14.0)
    ff.box("bal_rail", "stone_trim", depth - 10.0, u, z + 72.0, z + 82.0, 16.0, width)
    ff.box("bal_rail", "stone_trim", depth / 2.0, u, z + 72.0, z + 82.0, depth, 12.0)


def balustrade(ff, u0, u1, z, h=95.0, x=0.0):
    """A parapet balustrade along a face (x out, y along) at height z: plinth course, balusters, coping."""
    w = u1 - u0
    ff.box("par_base", "stone_trim", x, (u0 + u1) / 2.0, z, z + 16.0, 30.0, w)
    ff.box("par_coping", "stone_trim", x, (u0 + u1) / 2.0, z + h - 12.0, z + h, 34.0, w)
    n = int(w / 17.0)
    for i in range(n):
        y = u0 + 9.0 + (w - 18.0) * i / max(1, n - 1)
        if i % 10 == 0:
            ff.box("par_pier", "stone_trim", x, y, z + 16.0, z + h - 12.0, 26.0, 24.0)
        else:
            ff.cyl("baluster", "stone_trim", x, y, z + 16.0, z + h - 12.0, 4.6)


def awning(ff, u, width, z_top, mk, proj=150.0, slope=20.0):
    """A sloping fabric awning on a face frame: the cloth, a scalloped valance, and two slim arms."""
    p = math.radians(slope)
    ln = proj / math.cos(p)
    ff.boxc("awning", mk, proj / 2.0, u, z_top - math.tan(p) * proj / 2.0, ln, width, 2.0, pitch=-slope)
    zf = z_top - math.tan(p) * proj
    ff.box("awning_valance", mk, proj, u, zf - 28.0, zf, 2.0, width)
    for s in (-1.0, 1.0):
        ff.boxc("awning_arm", "black", proj / 2.0, u + s * (width / 2.0 - 6.0), z_top - math.tan(p) * proj / 2.0 - 14.0,
                ln, 2.5, 2.5, pitch=-slope)
    ff.box("awning_box", "black", 5.0, u, z_top - 6.0, z_top + 10.0, 10.0, width + 6.0)


def rustic_pier(ff, u, z0, z1, w, stone, proud=12.0):
    """A rusticated stone pier: a recessed core and stone blocks with shadow joints every 45 cm."""
    ff.box("pier_core", stone, proud / 2.0 - 2.0, u, z0, z1, proud - 4.0, w - 4.0)
    z = z0
    while z < z1 - 20.0:
        ff.box("pier_block", stone, proud / 2.0, u, z, min(z1, z + 41.0), proud, w)
        z += 45.0


def ground_floor(ff, rng, L, look, names, stone, lift=0.0, bays=None, door_every=2):
    """A ground floor on a face frame of length L (y -L/2..L/2): rusticated piers, lit shopfronts set back in
    rooms, a stone fascia with each unit's name, and an awning or canopy per bay."""
    g = GROUND_LOOKS[look]
    nb = bays or max(1, int(round((L - 120.0) / BAY_G)))
    bw = (L - 120.0) / nb
    for i in range(nb + 1):
        rustic_pier(ff, -L / 2.0 + 60.0 + bw * i, 0.0, FLOOR_G - 70.0, 70.0 if 0 < i < nb else 110.0, stone)
    unit = 0
    for i in range(nb):
        u0 = -L / 2.0 + 60.0 + bw * i + 35.0
        u1 = u0 + bw - 70.0
        uc = (u0 + u1) / 2.0
        shopfront(ff, rng, u0, u1, 0.0, FLOOR_G - 90.0, interior=g["interior"], frame=g["frame"],
                  recess=30.0, room=ROOM, door_at=uc if i % door_every == 0 else None, lift=lift)
        if g["awning"]:
            awning(ff, uc, u1 - u0 + 20.0, FLOOR_G - 95.0, g["awning"])
        else:
            canopy(ff.sub(0.0, uc, 90.0), 0.0, 0.0, FLOOR_G - 100.0, 120.0, u1 - u0 + 10.0, posts=False,
                   edge="brass")
        if i % door_every == 0:
            name = names.pop() if names else None
            if name:
                ff.text(f"sign_{look}", name, 13.0, uc + (bw / 2.0 if door_every > 1 and i + 1 < nb else 0.0),
                        FLOOR_G - 48.0, 30.0 if look in ("venue",) else 24.0, g["sign"])
                unit += 1
    ff.box("fascia", stone, 6.0, 0.0, FLOOR_G - 90.0, FLOOR_G - 5.0, 12.0, L)
    return unit


def street_building(b, clear, rng, spot, yaw, W, D, floors, stone, rich, look, names, what, dome=None,
                    entrance=False):
    """A 4-7 storey classical stone building: frame local +x faces the street, W along it, D deep. rich is the
    set of faces that get the full facade ("front", "left", "right", "back"); the rest get plain punched windows.
    Returns the site or None."""
    H = FLOOR_G + FLOOR_1 + (floors - 2) * FLOOR_U
    top = H + 150.0 + (1300.0 if dome else 0.0)
    s = find_lot(clear, [spot], D, W, top, yaw, what)
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    faces = {"front": (D / 2.0, 0.0, 0.0, W), "back": (-D / 2.0, 0.0, 180.0, W),
             "left": (0.0, W / 2.0, 90.0, D), "right": (0.0, -W / 2.0, -90.0, D)}
    ins = {k: (ROOM + 40.0 if k in rich else 0.0) for k in faces}
    cx0, cx1 = -D / 2.0 + ins["back"], D / 2.0 - ins["front"]
    cy0, cy1 = -W / 2.0 + ins["right"], W / 2.0 - ins["left"]
    f.box("bldg_core", stone, (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0, 0.0, FLOOR_G, cx1 - cx0, cy1 - cy0)
    f.box("bldg_body", stone, 0.0, 0.0, FLOOR_G, H, D, W)
    f.box("string_course", "stone_trim", 0.0, 0.0, FLOOR_G - 4.0, FLOOR_G + 22.0, D + 26.0, W + 26.0)
    f.box("string_course", "stone_trim", 0.0, 0.0, FLOOR_G + FLOOR_1 - 2.0, FLOOR_G + FLOOR_1 + 12.0,
          D + 14.0, W + 14.0)
    pilasters = rng.random() < 0.5
    hoods = rng.choice((1, 2))
    for k, (fx, fy, fyaw, L) in faces.items():
        ff = f.sub(fx, fy, fyaw)
        if k in rich:
            ground_floor(ff, rng, L, look, names, stone, lift=(0.0 if k in ("front", "back") else 0.7))
            nb = max(2, int(round((L - 160.0) / BAY_U)))
            bw = (L - 160.0) / nb
            for i in range(nb):
                u = -L / 2.0 + 80.0 + bw * (i + 0.5)
                z1 = FLOOR_G + 70.0
                window(ff, rng, u, z1, min(165.0, bw - 120.0), 265.0, arched=True)
                balconette(ff, u, z1 - 6.0, min(200.0, bw - 60.0))
                for fl in range(2, floors):
                    z = FLOOR_G + FLOOR_1 + (fl - 2) * FLOOR_U + 60.0
                    window(ff, rng, u, z, min(150.0, bw - 130.0), 215.0, hood=(hoods if fl == 2 else 0))
                    if fl == floors - 1 and floors >= 5:
                        balconette(ff, u, z - 6.0, min(190.0, bw - 70.0), 55.0)
            if pilasters:
                for i in range(nb + 1):
                    u = -L / 2.0 + 80.0 + bw * i
                    ff.box("pilaster", "stone_trim", 5.0, u, FLOOR_G + 22.0, H - 40.0, 10.0, 44.0)
                    ff.box("pilaster_cap", "stone_trim", 9.0, u, H - 60.0, H - 40.0, 18.0, 58.0)
            else:
                for s_ in (-1.0, 1.0):          # quoins at the corners
                    z = FLOOR_G + 22.0
                    n_q = 0
                    while z < H - 80.0:
                        ff.box("quoin", "stone_trim", 4.0, s_ * (L / 2.0 - (34.0 if n_q % 2 else 24.0)), z, z + 36.0,
                               8.0, 68.0 if n_q % 2 else 48.0)
                        z += 42.0
                        n_q += 1
            n_d = int(L / 26.0)
            for i in range(n_d):                 # dentils under the cornice
                ff.box("dentil", "stone_trim", 10.0, -L / 2.0 + 13.0 + (L - 26.0) * i / max(1, n_d - 1),
                       H - 34.0, H - 20.0, 20.0, 12.0)
            balustrade(ff, -L / 2.0 + 20.0, L / 2.0 - 20.0, H + 22.0, x=-10.0)
        else:
            nb = max(1, int(round((L - 200.0) / 420.0)))
            bw = (L - 200.0) / nb
            for i in range(nb):
                u = -L / 2.0 + 100.0 + bw * (i + 0.5)
                for fl in range(1, floors):
                    z = FLOOR_G + (fl - 1) * FLOOR_U + (90.0 if fl == 1 else 60.0)
                    r = rng.random()
                    ff.box("win_plain", "window_lit" if r < 0.25 else "window_dark", 1.2, u, z, z + 200.0, 2.0, 130.0)
                    ff.box("win_sill", "stone_trim", 6.0, u, z - 10.0, z, 12.0, 150.0)
            ff.box("par_solid", stone, -10.0, 0.0, H + 22.0, H + 117.0, 30.0, L)
    # the cornice: three projecting courses round the whole building, the roof on top
    f.box("cornice", "stone_trim", 0.0, 0.0, H - 40.0, H - 20.0, D + 24.0, W + 24.0)
    f.box("cornice", "stone_trim", 0.0, 0.0, H - 20.0, H, D + 44.0, W + 44.0)
    f.box("cornice", "stone_trim", 0.0, 0.0, H, H + 22.0, D + 84.0, W + 84.0)
    f.box("roof", "roof", 0.0, 0.0, H + 22.0, H + 40.0, D - 20.0, W - 20.0)
    if not dome:
        f.box("roof_plant", "roof_metal", -D * 0.15, W * 0.12, H + 40.0, H + 170.0, 320.0, 260.0)
        f.box("roof_plant_grille", "grille", -D * 0.15 + 161.0, W * 0.12, H + 50.0, H + 160.0, 2.0, 240.0)
    else:
        build_dome(f, dome[0], dome[1], H + 40.0, dome[2])
    log(f"  {what}: {floors} storeys, {look} below, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}"
        + (", copper dome" if dome else ""))
    return s


def build_dome(f, lx, ly, z0, r):
    """A copper dome on a stone drum at a corner: drum with pilasters and lit windows, a cornice ring, a ribbed
    copper dome, and a lantern with a finial."""
    dh = 330.0
    f.cyl("drum", "stone_trim", lx, ly, z0 - 10.0, z0 + dh, r)
    for k in range(12):
        a = k * 30.0
        x, y = rel(lx, ly, a, r + 4.0, 0.0)
        f.boxc("drum_pilaster", "stone_trim", x, y, z0 + dh / 2.0, 12.0, 34.0, dh, yaw=a)
        if k % 2:
            x, y = rel(lx, ly, a, r + 1.5, 0.0)
            f.boxc("drum_window", "window_lit", x, y, z0 + dh / 2.0 + 10.0, 2.0, 70.0, 170.0, yaw=a)
    f.cyl("drum_cornice", "stone_trim", lx, ly, z0 + dh, z0 + dh + 30.0, r + 30.0)
    f.ell("dome", "copper", lx, ly, z0 + dh + 30.0, r - 2.0, r - 2.0, r * 1.05)
    for k in range(12):                          # ribs, three pieces each following the curve
        a = k * 30.0 + 15.0
        for j in range(3):
            t0, t1 = math.radians(j * 26.0), math.radians((j + 1) * 26.0)
            tm = (t0 + t1) / 2.0
            rr = r + 2.0
            x, y = rel(lx, ly, a, math.cos(tm) * rr, 0.0)
            ln = rr * (t1 - t0) * 1.08
            f.boxc("dome_rib", "copper", x, y, z0 + dh + 30.0 + math.sin(tm) * r * 1.05, ln, 10.0, 8.0,
                   yaw=a, pitch=math.degrees(tm) + 90.0)
    zt = z0 + dh + 30.0 + r * 1.05
    f.cyl("lantern", "stone_trim", lx, ly, zt - 20.0, zt + 110.0, 70.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 71.0, 0.0)
        f.boxc("lantern_window", "window_lit", x, y, zt + 50.0, 2.0, 40.0, 80.0, yaw=k * 60.0)
    f.ell("lantern_dome", "copper", lx, ly, zt + 110.0, 80.0, 80.0, 70.0)
    f.cyl("finial", "brass", lx, ly, zt + 170.0, zt + 260.0, 5.0)
    f.ell("finial", "brass", lx, ly, zt + 262.0, 12.0, 12.0, 12.0)
    f.light("dome_light", lx, ly, z0 + dh * 0.5, 400.0, 1500.0)


# ================================================================== Uptown
SW_D = 1300.0          # street-wall depth (cm)
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
GAP = 1000.0           # the drive-in passage through the front street wall
SIDE_RUNS = {          # building widths along each side; None is the passage
    "front": [1400.0, 1100.0, None, 1100.0, 1400.0],
    "back": [1400.0, 1600.0, 1600.0, 1400.0],
    "left": [1700.0, 1700.0],
    "right": [1700.0, 1700.0],
}
LOOK_CYCLE = ["boutique", "cafe", "jeweller", "boutique", "cafe"]
FACE = HALF + RIM + 50.0   # forecourt paving starts here: past the wall's plinth rim and its 40 cm claim margin
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge for the ring: its tiles overrun their cell by 2 cm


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


def build_street_wall(b, clear, rng, block, use, names, dome_corner):
    """The 4-7 storey classical street wall round the block: per side, buildings of their own height and stone.
    Returns how many were built and the spots that were skipped."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    sites = []
    for side, yaw in side_yaws(fy).items():
        run = SIDE_RUNS[side]
        if use == "parking" and side == "right":
            run = [1200.0, None, 1200.0]   # job 302: a GAP in the right side wall for the garage entrance
        L = INNER if side in ("front", "back") else INNER - 2 * SW_D
        u = -L / 2.0
        for i, w in enumerate(run):
            if w is None:
                u += GAP
                continue
            uc = u + w / 2.0
            u += w
            first, last = i == 0, i == len(run) - 1
            rich = {"front"}
            if side in ("front", "back") and first:
                rich.add("right")
            if side in ("front", "back") and last:
                rich.add("left")
            if side == "front" and i in (1, 3):       # the passage walls are seen from the drive
                rich.add("left" if i == 1 else "right")
            if use == "parking" and side == "right" and w is not None:
                rich.add("left" if i == 0 else "right")   # the walls of the garage's side-street gap
            floors = rng.randint(4, 7)
            stone = "stone_white" if rng.random() < 0.55 else "stone_cream"
            if use in ("lounge_row", "fine_pub"):
                look = "lounge"
            else:
                look = LOOK_CYCLE[(i + len(side)) % len(LOOK_CYCLE)]
            if use == "fine_pub" and side in ("front", "left") and i == 0:
                look = "venue"
            spot = rel(cx, cy, yaw, HALF - SW_D / 2.0, uc)
            dome = None
            if dome_corner is not None and dome_corner == (side, i):
                # the dome sits over the street corner of this building (its local +x is the street)
                sy = -1.0 if first else 1.0
                dome = (SW_D / 2.0 - 560.0, sy * (w / 2.0 - 560.0), 470.0)
                floors = 5
                stone = "stone_white"
            if look == "venue":
                venues = names.get("venue") or []
                unit_names = [venues.pop(0)] * 6 if venues else []
            else:
                unit_names = names.get(look, names["boutique"])
            s = street_building(b, clear, rng, spot, yaw, w, SW_D, floors, stone, rich, look, unit_names,
                                f"{side} building {i + 1} on {block}", dome=dome)
            if s is not None:
                sites.append(s)
            else:
                SKIPPED.append(f"street wall {side} {i + 1} on {block}")
    # Neighbours in one street wall share party walls (each plinth rim runs under the next building), so a block's
    # buildings are checked against everything else first and claimed together once the wall is done.
    for s in sites:                            # steps from each plinth down to the forecourt, on the street side
        fr = site_frame(b, s)
        steps_down(fr.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 300.0,
                   what=f"steps at {block}")
    for s in sites:
        claim_site(clear, s, 40.0)
    return len(sites)


def build_tower(b, clear, rng, block, name):
    """A slim luxury residential tower in the court, set back behind the street wall: white stone corner piers, a
    silver curtain wall with stone floor bands, balconies on two faces, big corner terraces, a lit glass crown."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    T = 2300.0
    floors = rng.randint(22, 30)
    fh = 330.0
    lobby = 720.0
    H = lobby + floors * fh
    s = find_lot(clear, [(cx, cy)], T, T, H + 2 * fh + 720.0, fy, f"lux tower on {block}")
    if s is None:
        SKIPPED.append(f"lux tower on {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # lobby: two storeys of glass set back 4 m on the front, the tower above on stone piers
    f.box("tw_lobby_core", "stone_white", -200.0, 0.0, 0.0, lobby, T - 400.0, T)
    ff = f.sub(T / 2.0, 0.0, 0.0)
    shopfront(ff, rng, -T / 2.0 + 90.0, T / 2.0 - 90.0, 0.0, lobby - 30.0, interior="int_jewel", frame="brass",
              recess=60.0, room=320.0, door_at=0.0)
    f.box("tw_body", "glass_body", 0.0, 0.0, lobby, H, T - 20.0, T - 20.0)
    for fk, (fx, fyy, fyaw) in enumerate(((T / 2.0, 0.0, 0.0), (-T / 2.0, 0.0, 180.0), (0.0, T / 2.0, 90.0),
                                          (0.0, -T / 2.0, -90.0))):
        face = f.sub(fx, fyy, fyaw)
        curtain_wall(face, rng, -T / 2.0 + 70.0, T / 2.0 - 70.0, lobby, H, fh, 160.0, glass="window_dark",
                     lit="window_lit", lit_share=0.3, mull="mullion_light", spandrel="stone_white", depth=-10.0)
        if fk < 2:                              # balconies on the front and back, every floor
            for k in range(1, floors):
                z = lobby + k * fh
                face.box("tw_balcony", "stone_white", 90.0, 0.0, z - 14.0, z, 180.0, T * 0.56)
                face.box("tw_balcony_glass", "rail_glass", 176.0, 0.0, z, z + 105.0, 2.0, T * 0.56 - 10.0)
                face.box("tw_balcony_rail", "mullion_light", 176.0, 0.0, z + 105.0, z + 110.0, 6.0, T * 0.56)
    for sx in (-1.0, 1.0):                      # white stone corner piers
        for sy in (-1.0, 1.0):
            f.box("tw_pier", "stone_white", sx * (T / 2.0 - 25.0), sy * (T / 2.0 - 25.0), 0.0, H + 60.0, 90.0, 90.0)
    for k in range(4, floors, 4):               # big corner terraces, turning round the tower
        z = lobby + k * fh
        sx, sy = ((1, 1), (1, -1), (-1, -1), (-1, 1))[(k // 4) % 4]
        tx, ty = sx * (T / 2.0 + 60.0), sy * (T / 2.0 + 60.0)
        f.box("tw_terrace", "stone_white", sx * (T / 2.0 - 260.0), sy * (T / 2.0 - 260.0), z - 24.0, z,
              760.0, 760.0)
        for ax, ay, sxl, syl in ((tx + sx * 60.0, sy * (T / 2.0 - 260.0), 4.0, 760.0),
                                 (sx * (T / 2.0 - 260.0), ty + sy * 60.0, 760.0, 4.0)):
            f.box("tw_terrace_glass", "rail_glass", ax, ay, z, z + 110.0, sxl, syl)
        topiary(f, sx * (T / 2.0 + 20.0), sy * (T / 2.0 - 520.0), z, 0, 0.9)
        topiary(f, sx * (T / 2.0 - 520.0), sy * (T / 2.0 + 20.0), z, 1, 0.9)
    # the crown: two set-back lit glass storeys, white fins and a glowing cap, plant hidden inside
    c = T - 360.0
    f.box("tw_crown", "glass_body", 0.0, 0.0, H, H + 2 * fh, c - 20.0, c - 20.0)
    for fyaw in (0.0, 90.0, 180.0, 270.0):       # the crown glass, lit from inside
        cf = f.sub(*rel(0.0, 0.0, fyaw, c / 2.0, 0.0), fyaw)
        curtain_wall(cf, rng, -c / 2.0 + 30.0, c / 2.0 - 30.0, H + 20.0, H + 2 * fh, 2 * fh - 10.0, 210.0,
                     glass="window_dark", lit="window_lit", lit_share=0.8, mull="mullion_light",
                     spandrel="stone_white", depth=-10.0)
    n_f = 9
    for i in range(n_f):
        u = -c / 2.0 + c * i / (n_f - 1)
        for fx, fyy, sxl, syl in ((c / 2.0 + 12.0, u, 24.0, 18.0), (-c / 2.0 - 12.0, u, 24.0, 18.0),
                                  (u, c / 2.0 + 12.0, 18.0, 24.0), (u, -c / 2.0 - 12.0, 18.0, 24.0)):
            f.box("tw_crown_fin", "stone_white", fx, fyy, H, H + 2 * fh + 160.0, sxl, syl)
    f.box("tw_crown_cap", "crown_glow", 0.0, 0.0, H + 2 * fh + 160.0, H + 2 * fh + 180.0, c + 60.0, c + 60.0)
    f.box("tw_roof", "roof", 0.0, 0.0, H, H + 20.0, T, T)
    f.cyl("tw_mast", "mullion_light", 0.0, 0.0, H + 2 * fh + 180.0, H + 2 * fh + 700.0, 9.0)
    f.ell("tw_mast_light", "aviation", 0.0, 0.0, H + 2 * fh + 705.0, 10.0, 10.0, 10.0)
    f.text("tower_name", name, T / 2.0 + 13.0, 0.0, lobby + 40.0, 46.0, (240, 225, 200))
    log(f"lux tower '{name}' on {block}: {floors} floors over a double-height lobby, ground {s['mn']:.0f}..{s['mx']:.0f}")
    claim_site(clear, s, 20.0)
    return s


def build_garage(b, clear, rng, block, names=None):
    """Job 302: the one garage in the court, kept but hidden behind the street wall: shop-wrapped faces,
    a rooftop garden, and its entrance off the right side street (see garage())."""
    cx, cy = block_inner(block)
    return garage(b, clear, rng, cx, cy, front_yaw(block), 2500.0, 2500.0, rng.randint(4, 5),
                  f"garage on {block}", names=names)


def build_court_garden(b, clear, rng, block):
    """The lounge blocks' court: a private garden behind the street wall, four lawns with a tree each, paved
    cross walks, a small marble fountain in the middle, benches facing it."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    w = 2500.0
    s = find_lot(clear, [(cx, cy)], w, w, 1100.0, fy, f"court garden on {block}", slope=200.0)
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("court_pave", "pavers", 0.0, 0.0, 0.0, 3.0, w, w)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("court_lawn", "lawn", sx * w / 4.0 + sx * 65.0, sy * w / 4.0 + sy * 65.0, 3.0, 14.0,
                  w / 2.0 - 230.0, w / 2.0 - 230.0)
            f.box("court_edge", "planter", sx * w / 4.0 + sx * 65.0, sy * w / 4.0 + sy * 65.0, 0.0, 12.0,
                  w / 2.0 - 214.0, w / 2.0 - 214.0)
            tree(f, rng, sx * w / 4.0, sy * w / 4.0, 9.0, rng.uniform(800.0, 1000.0), grate=False)
    for lx, ly, yaw in ((420.0, 0.0, 0.0), (-420.0, 0.0, 180.0), (0.0, 420.0, 90.0), (0.0, -420.0, -90.0)):
        bench(f, lx, ly, 3.0, yaw)
    f.cyl("court_basin", "marble", 0.0, 0.0, 0.0, 55.0, 190.0)
    f.cyl("court_water", "water", 0.0, 0.0, 40.0, 50.0, 176.0)
    f.cyl("court_stem", "marble", 0.0, 0.0, 40.0, 130.0, 22.0)
    f.cyl("court_bowl", "marble", 0.0, 0.0, 120.0, 134.0, 70.0)
    f.cyl("court_jet", "jet", 0.0, 0.0, 134.0, 230.0, 3.0)
    claim_site(clear, s)
    return s


# ------------------------------------------------------------------ the forecourts: the planted 15 m band
def forecourt(b, clear, rng, block, side, yaw, use, entrance, gap=False):
    """One side's 15 m band between the street wall and the block line: herringbone paving out to job 34's sidewalk,
    a row of street trees by the sidewalk (job 34's kerb lamps light it), topiary in stone planters along the
    shopfronts, cafe tables with cream umbrellas in front of the cafes, and at the entrance a canopy, red carpet, valet
    stand and a car at the kerb. `gap` (job 302, the parking block's right side) keeps the middle of the band
    clear for the garage's side-street vehicle entrance, with no entrance dressing."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    line = OP.EDGE_KEEP + HALF - LINE_KEEP        # local x of the block line, less LINE_KEEP
    face = FACE                                   # just past the street wall's claimed plinth rim
    pave_strip(b, clear, f, face, PAVE_LINE, -FACE, FACE)
    gap_u = 0.0 if (entrance or gap) else None
    # street trees 9 m apart, a metre and a half in from the line. No lantern posts between them: job 34's kerb lamps
    # stand 6.5 m out from here every 25 m, and a second lamp line beside them only doubled them.
    u = -HALF + 450.0
    k = 0
    while u < HALF - 300.0:
        if (gap_u is None or abs(u - gap_u) > 800.0) and k % 2 == 0:
            lx = line - 150.0
            z = spot_ok(clear, f, lx, u, 120.0, 120.0, 1100.0, f"street tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(lx, u), z, yaw), rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1050.0),
                     leaf="leaf")
        u += 450.0
        k += 1
    # topiary pairs and cafe tables along the shopfronts
    u = -HALF + 300.0
    j = 0
    while u < HALF - 250.0:
        if gap_u is None or abs(u - gap_u) > GAP / 2.0 + 250.0:
            z = spot_ok(clear, f, face + 70.0, u, 60.0, 60.0, 260.0, f"topiary {block}")
            if z is not None:
                topiary(Frame(b, *f.world(face + 70.0, u), z, yaw), 0.0, 0.0, 0.0, kind=j % 3)
            if use not in ("lounge_row", "fine_pub") and j % 3 == 1:
                for dx in (330.0, 560.0):
                    zc = spot_ok(clear, f, face + dx, u + 130.0, 110.0, 110.0, 280.0, f"cafe table {block}")
                    if zc is not None:
                        bistro_set(Frame(b, *f.world(face + dx, u + 130.0), zc, yaw), rng, 0.0, 0.0, 0.0,
                                   chairs=rng.choice((2, 3, 4)))
        u += 430.0
        j += 1
    # planter beds between the cafes and the trees, 6 m long with 1.5 m gaps, each on its own ground
    u = -HALF + 200.0
    while u + 600.0 <= HALF - 200.0:
        uc = u + 300.0
        if not (entrance or gap) or abs(uc) > GAP / 2.0 + 800.0:
            z = spot_ok(clear, f, line - 420.0, uc, 40.0, 300.0, 120.0, f"planter bed {block}")
            if z is not None:
                planter_bed(Frame(b, *f.world(line - 420.0, uc), z, yaw + 90.0), rng, 0.0, 0.0, 0.0, 600.0, 70.0)
        u += 750.0
    if entrance:
        build_entrance(b, clear, rng, f, face, line, block, use)


def build_entrance(b, clear, rng, f, face, line, block, use):
    """The drive-in entrance at the passage: a canopy over the passage mouth, a red carpet out toward the kerb with
    brass stanchions, a valet stand, a pair of clipped cones, and a luxury car waiting at the kerb."""
    x1 = line - 250.0                             # the car's lay-by is beyond this
    z = spot_ok(clear, f, (face + x1) / 2.0, 0.0, (x1 - face) / 2.0, 160.0, 420.0, f"entrance {block}")
    if z is None:
        return
    ox = HALF + 40.0                              # the passage mouth, just out from the wall line
    ef = Frame(b, *f.world(ox, 0.0), z, f.yaw + 90.0)    # local -y points out to the street
    canopy(ef, 0.0, 0.0, 400.0, 600.0, GAP - 60.0, posts=True, edge="brass")
    ef.light("entrance_light", 0.0, -300.0, 360.0, 500.0, 1200.0)
    red_carpet(ef, 0.0, 0.0, 0.0, x1 - 10.0 - ox)
    ef.box("valet_stand", "black", 200.0, -320.0, 0.0, 110.0, 50.0, 40.0)
    ef.box("valet_stand", "brass", 200.0, -320.0, 110.0, 114.0, 58.0, 48.0)
    for sx in (-1.0, 1.0):                        # in the passage, clear of the neighbours' plinth rims
        topiary(ef, sx * (GAP / 2.0 - 200.0), 60.0, 0.0, kind=1, size=1.1)
    zc = spot_ok(clear, f, line - 120.0, 0.0, 110.0, 270.0, 160.0, f"valet car {block}")
    if zc is not None:
        car(Frame(b, *f.world(line - 120.0, 0.0), zc, f.yaw), 0.0, 0.0, 0.0, 90.0,
            rng.choice(("paint_nero", "paint_perla", "paint_argento")))


def corner_piece(b, clear, rng, block, k):
    """Each block corner's 15 m square: paving, a pair of clipped cones and a specimen tree."""
    cx, cy = block_inner(block)
    sx, sy = ((1, 1), (1, -1), (-1, -1), (-1, 1))[k]
    f = Frame(b, cx, cy, 0.0, 0.0)
    a0 = FACE
    a1 = HALF + OP.EDGE_KEEP - LINE_KEEP
    xs = sorted((sx * a0, sx * PAVE_LINE))
    ys = sorted((sy * a0, sy * PAVE_LINE))
    pave_strip(b, clear, f, xs[0], xs[1], ys[0], ys[1])
    lx, ly = sx * (a0 + a1) / 2.0, sy * (a0 + a1) / 2.0
    z = spot_ok(clear, f, lx, ly, 140.0, 140.0, 1200.0, f"corner tree {block}")
    if z is not None:
        tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0, 1150.0, leaf="leaf2")


# ------------------------------------------------------------------ the park: marble fountain plaza with cherubs
def cherub(f, lx, ly, z0, a):
    """A small marble cherub on a pedestal, facing out along yaw a: body, head, curls, wings, arms round an urn."""
    cf = f.sub(lx, ly, a, z0)
    cf.box("cherub_pedestal", "marble", 0.0, 0.0, 0.0, 70.0, 46.0, 46.0)
    cf.box("cherub_pedestal", "marble", 0.0, 0.0, 70.0, 78.0, 54.0, 54.0)
    cf.ell("cherub_leg", "marble", 6.0, -8.0, 92.0, 9.0, 8.0, 16.0)
    cf.ell("cherub_leg", "marble", 6.0, 8.0, 92.0, 9.0, 8.0, 16.0)
    cf.ell("cherub_body", "marble", 0.0, 0.0, 118.0, 14.0, 15.0, 21.0)
    cf.ell("cherub_head", "marble", 2.0, 0.0, 148.0, 10.5, 10.0, 11.0)
    cf.ell("cherub_hair", "marble", -1.0, 0.0, 154.0, 9.0, 9.5, 6.0)
    for s in (-1.0, 1.0):
        cf.ell("cherub_wing", "marble", -12.0, s * 13.0, 132.0, 4.0, 15.0, 13.0, yaw=s * 25.0)
        cf.ell("cherub_arm", "marble", 9.0, s * 11.0, 124.0, 13.0, 4.5, 4.5)
    cf.cyl("cherub_urn", "marble", 20.0, 0.0, 112.0, 130.0, 8.0)
    cf.rod("cherub_jet", "jet", 77.0, 0.0, 88.0, 130.0, 1.6, pitch=-125.0)   # from the urn down into the basin


def build_park(b, clear, rng, block):
    """Uptown's park block: a marble fountain plaza in the middle (a tiered fountain, cherubs on the basin rim,
    a black marble ring), four lawns edged with clipped hedges, paved walks to the four streets, an allee of trees,
    benches and lantern posts along the walks, topiary at the gates."""
    cx, cy = block_inner(block)
    P0 = 2800.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 900.0, 0.0, f"fountain plaza on {block}", slope=300.0)
    if s is None:
        SKIPPED.append(f"park on {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    R = P0 / 2.0
    f.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, P0, P0)
    n = 48
    for k in range(n):                           # black marble ring inlay
        a = k * 360.0 / n
        x, y = rel(0.0, 0.0, a, R - 160.0, 0.0)
        f.boxc("plaza_ring", "black_marble", x, y, 1.5, 22.0, 2 * math.pi * (R - 160.0) / n + 2.0, 2.0, yaw=a)
    rb = 560.0
    for k in range(32):                          # basin rim: marble segments round the pool
        a = k * 360.0 / 32
        x, y = rel(0.0, 0.0, a, rb, 0.0)
        f.boxc("basin_rim", "marble", x, y, 30.0, 56.0, 2 * math.pi * rb / 32 + 3.0, 60.0, yaw=a)
        f.boxc("basin_cap", "marble", x, y, 63.0, 68.0, 2 * math.pi * rb / 32 + 6.0, 6.0, yaw=a)
    f.cyl("basin_floor", "black_marble", 0.0, 0.0, 0.0, 10.0, rb - 20.0)
    f.cyl("basin_water", "water", 0.0, 0.0, 10.0, 46.0, rb - 26.0)
    f.cyl("fountain_stem", "marble", 0.0, 0.0, 40.0, 150.0, 70.0)
    cone_down(f, "fountain_bowl_under", "marble", 0.0, 0.0, 120.0, 170.0, 250.0)
    f.cyl("fountain_bowl", "marble", 0.0, 0.0, 168.0, 190.0, 260.0)
    f.cyl("fountain_bowl_water", "water", 0.0, 0.0, 190.0, 192.0, 245.0)
    f.cyl("fountain_stem", "marble", 0.0, 0.0, 190.0, 300.0, 34.0)
    cone_down(f, "fountain_bowl_under", "marble", 0.0, 0.0, 280.0, 310.0, 115.0)
    f.cyl("fountain_bowl", "marble", 0.0, 0.0, 308.0, 322.0, 120.0)
    f.ell("fountain_finial", "marble", 0.0, 0.0, 345.0, 22.0, 22.0, 30.0)
    f.cyl("fountain_jet", "jet", 0.0, 0.0, 360.0, 520.0, 5.0)
    for k in range(16):                          # water falling off the bowls
        a = k * 22.5
        x, y = rel(0.0, 0.0, a, 258.0, 0.0)
        f.boxc("fountain_fall", "jet", x, y, 108.0, 1.5, 34.0, 120.0, yaw=a)
        if k % 2 == 0:
            x, y = rel(0.0, 0.0, a, 118.0, 0.0)
            f.boxc("fountain_fall", "jet", x, y, 250.0, 1.5, 30.0, 116.0, yaw=a)
    for k in range(4):
        a = 45.0 + k * 90.0
        x, y = rel(0.0, 0.0, a, rb + 70.0, 0.0)
        cherub(f, x, y, 0.0, a + 180.0)
        f.light("fountain_light", *rel(0.0, 0.0, a, rb - 120.0, 0.0), 30.0, 300.0, 900.0, (230, 240, 255))
    for k in range(8):                           # benches round the plaza facing the fountain, lanterns between
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, R - 330.0, 0.0)
        bench(f, x, y, 2.0, a)
        x, y = rel(0.0, 0.0, a + 22.5, R - 330.0, 0.0)
        lamp_post(f, x, y, 2.0)
    claim_site(clear, s)
    for k in range(4):                           # steps down from the plaza on all four sides
        steps_down(Frame(b, s["cx"], s["cy"], s["base"], k * 90.0), clear, s, -1.0, 500.0, what=f"plaza steps {block}")
    # walks to the four streets with an allee, lawns hedged along the walks, specimen trees, street trees
    gf = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    WALK = 560.0
    pr = R + RIM + 10.0
    for qx in (-1.0, 1.0):                       # four lawns in the quadrants, laid first: trees stand in them
        for qy in (-1.0, 1.0):
            x0, x1 = sorted((qx * (WALK + 40.0), qx * (edge - 60.0)))
            ya, yb = sorted((qy * pr, qy * (edge - 60.0)))     # each lawn is an L round the plaza's corner
            xa, xb = sorted((qx * pr, qx * (edge - 60.0)))
            yc, yd = sorted((qy * (WALK + 40.0), qy * pr))
            pave_strip(b, clear, gf, x0, x1, ya, yb, mk="lawn", tile=300.0)
            pave_strip(b, clear, gf, xa, xb, yc, yd, mk="lawn", tile=300.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        pave_strip(b, clear, wf, R + RIM + 20.0, PAVE_LINE, -WALK, WALK, mk="pavers_light")   # on to the sidewalk
        for d in range(int(R + 900.0), int(edge - 200.0), 900):
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, float(d), sgn * 420.0, 90.0, 90.0, 1100.0, f"allee tree {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(float(d), sgn * 420.0), z, a), rng, 0.0, 0.0, 0.0, 950.0)
            if d + 450.0 < edge - 300.0:
                z = spot_ok(clear, wf, float(d) + 450.0, -300.0, 100.0, 40.0, 100.0, f"walk bench {block}")
                if z is not None:                 # faces the middle of the walk
                    bench(Frame(b, *wf.world(float(d) + 450.0, -300.0), z, a), 0.0, 0.0, 0.0, -90.0)
                z = spot_ok(clear, wf, float(d) + 450.0, 300.0, 30.0, 30.0, 470.0, f"walk lantern {block}")
                if z is not None:
                    lamp_post(Frame(b, *wf.world(float(d) + 450.0, 300.0), z, a), 0.0, 0.0, 0.0)
        for sgn in (-1.0, 1.0):                  # the gate: a pair of tall clipped cones
            z = spot_ok(clear, wf, edge - 120.0, sgn * 300.0, 60.0, 60.0, 260.0, f"gate topiary {block}")
            if z is not None:
                topiary(Frame(b, *wf.world(edge - 120.0, sgn * 300.0), z, a), 0.0, 0.0, 0.0, kind=1, size=1.2)
        u = WALK + 500.0                         # street trees round the park edge, between the walks
        while u < edge - 300.0:
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, edge - 150.0, sgn * u, 110.0, 110.0, 1100.0, f"edge tree {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(edge - 150.0, sgn * u), z, a), rng, 0.0, 0.0, 0.0,
                         rng.uniform(850.0, 1050.0), grate=False)
            u += 900.0
    for qx in (-1.0, 1.0):                       # the playground, park trees and hedges in the lawns
        for qy in (-1.0, 1.0):
            if qx > 0 > qy:
                playground(b, clear, gf, 2900.0, -2900.0, block)
            for i in range(3):
                lx = qx * rng.uniform(R + 800.0, edge - 700.0)
                ly = qy * rng.uniform(R + 800.0, edge - 700.0)
                z = spot_ok(clear, gf, lx, ly, 150.0, 150.0, 1300.0, f"park tree {block}")
                if z is not None:
                    tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0, rng.uniform(1000.0, 1350.0),
                         leaf=rng.choice(("leaf", "leaf2")), grate=False)
            k = 0                                # clipped hedges along both walks, 5 m pieces on their own ground
            for t in range(int(R + RIM + 300.0), int(edge - 600.0), 600):
                for hx, hy, hw, hd in ((qx * (t + 250.0), qy * (WALK + 70.0), 500.0, 60.0),
                                       (qx * (WALK + 70.0), qy * (t + 250.0), 60.0, 500.0)):
                    z = spot_ok(clear, gf, hx, hy, hw / 2.0, hd / 2.0, 100.0, f"hedge {block}")
                    if z is not None:
                        gf.box("hedge", "box_leaf", hx, hy, z - 10.0, z + 85.0, hw, hd)
                        k += 1
            bump("hedges", k)
    log(f"park on {block}: marble fountain plaza with four cherubs, walks, lawns, hedges and an allee")
    return s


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


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name from
    NAME_STEMS and the kind's NAME_PATTERNS (seeded, so a re-run names the same). `used` is shared by every pool, so no
    name repeats anywhere in the district. Always truthy, so `pool.pop() if pool else ...` always gets a name."""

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
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    pools = name_pools()
    centre = DP.DISTRICTS[THEME]["centre"]
    by_dist = sorted(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0], block_inner(bl)[1] - centre[1]))
    dome_block = next((bl for bl in by_dist if uses[bl] in ("lux_tower", "lounge_row")), None)
    venue_kinds = ["cigar", "jazz", "pub", "wine"]
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            if use == "park":
                ok = build_park(local, clear, rng, block) is not None
            else:
                names = {"boutique": pools["boutique"], "cafe": pools["cafe"], "jeweller": pools["jeweller"],
                         "lounge": pools["lounge"]}
                if use == "fine_pub":
                    kinds = [venue_kinds.pop(0), venue_kinds.pop(0)] if len(venue_kinds) >= 2 else ["pub"]
                    names["venue"] = [pools[k].pop() for k in kinds]
                    log(f"  {block} venues: {', '.join(names['venue'])} ({', '.join(kinds)})")
                dome_corner = ("front", 0) if block == dome_block else None
                built = build_street_wall(local, clear, rng, block, use, names, dome_corner)
                core = None
                if use == "lux_tower":
                    core = build_tower(local, clear, rng, block, pools["tower"].pop())
                elif use == "parking":
                    core = build_garage(local, clear, rng, block, names)
                else:
                    core = build_court_garden(local, clear, rng, block)
                fy = front_yaw(block)
                for side, yaw in side_yaws(fy).items():
                    forecourt(local, clear, rng, block, side, yaw, use, entrance=(side == "front"),
                              gap=(use == "parking" and side == "right"))
                for k in range(4):
                    corner_piece(local, clear, rng, block, k)
                ok = built > 0 or core is not None
                log(f"{use} on {block}: {built} street-wall buildings, core {'built' if core else 'skipped'}"
                    + (" (the copper dome is on this block)" if block == dome_block else ""))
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
