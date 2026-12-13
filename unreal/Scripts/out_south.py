"""fix_out_south: fix job 119 on out_south.py (base: main), the Strip, the south district's night out.

Fixes the review finding on build_mall: it checked clearance only to block-local x 1050,
but the marquee reaches x 1480 and the arcade roof x 1270. Both projections are now checked
before they are queued, and their slabs and columns are claimed. Nothing else changed from
out_south.py on main: same label prefix osoux_, same folder City/Outskirts/South, same blocks
(district_plan.theme_blocks("strip")), same builders.

Second fix (job 132 `fix2_out_south`): in build_mall the arcade claim (block-local x 2000-2180, up to
base + g1 + 50) was made before the marquee check (x 2000-2420, from base + g1 + 10), so the marquee
always failed against the arcade's own claim. Both is_clear checks now run first, then both are claimed.
Same prefix, folder, blocks and builders.

SWARM.md job table, row 36, word for word:
"The Strip: fountain hotels, marquees, clubs on the boulevard (south district)"

SWARM.md, "## 36. The Strip (theme for job 36, plus 64 and 65)", word for word:
"**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent back.
The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge avenue.
Hotels on the S4 and S5 blocks face it, set back behind **fountain lakes** (a long pool between the hotel and the sidewalk,
with fountain heads in rows; they don't need to dance yet), lit porte-cocheres, marquee signs, a few low lit malls and
clubs between. The towers are tall, curved or stepped glass in white, silver and pale grey (no gold, no brown), lit at night.
`STRIP_ARENA_BLOCKS` and `STRIP_THEATER_BLOCK` are kept for 64 and 65."

SWARM.md, "The city direction", word for word:
"- **The Strip**: the Bellagio end of Las Vegas, never the trashy end. The south district (36), arena (64), theater (65)."

SWARM.md, "35-39. District jobs", word for word (the parts that bind this job):
"build on `district_plan.theme_blocks("<theme>")` with the uses in `district_plan.THEMES["<theme>"]` ... The building
rules in this section still hold: plinths, `EDGE_KEEP`, `outskirts_plan.seed(block)`, skip steep lots. Parks and garages
are the same as before."
"- **Park:** at least one per district: lawns, paths, trees, a playground, benches, a pond or fountain.
- **Parking:** at least one 4-6 deck garage per district (same look as job 24, own prefix)."

Ryan (Dec 12, SWARM.md): "this is the kind of shit that I want don't fall short of it."

What it builds (label prefix osoux_, folder City/Outskirts/South; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("strip"), which already leaves out STRIP_ARENA_BLOCKS and
STRIP_THEATER_BLOCK. Uses come from district_plan.THEMES["strip"] (whole blocks by share, every use with a share at
least one block; placed with outskirts_plan.seed). Hotels take the boulevard blocks (S4 and S5) first, then a mall;
the row behind (S6) gets the second mall, the club, the park and the garage.
  hotel_fountain: from the boulevard in: a palm promenade (uplit palms in two rows, benches facing the water, a
      marquee pylon with chase lights, a screen and the hotel's name), the fountain lake (a raised stone basin with
      a coping ring and a stone balustrade, black floor, still water, three rows of fountain heads with tall shooters
      and underwater uplights), a drive out to both side streets with cars waiting, a lit porte-cochere on slim
      columns, a two-level white podium (a lit lobby across the drive face, shops round the sides, a lit glass upper
      level between light lines, the name), and a tower over it: alternately a crescent bowed toward the boulevard
      (white fins at every facet, white stone end walls with lit slots) or three stepped slabs with half-round ends
      and palm terraces at the steps. Both are white, silver and pale-grey glass with mullions, lit panes and stone
      floor bands, 34-44 floors, with a lit glass crown and the name on it.
  marquee_mall: a two-level mall with a white colonnade and deep lit arcade, lit shopfronts set in real rooms, a
      three-storey glass entrance under a marquee with chase lights and the name, a lit glass upper level, roof
      signs, and a palm plaza with a round fountain in front.
  club: an upscale club in black stone and dark glass with lit fins and a glowing band, a canopy, a red carpet with
      brass stanchions and a queue rope, a host stand, a car at the kerb, and a palm terrace lounge with cabanas.
  park: a palm garden round a fountain pool (rings of jets, uplights), lawns, walks lined with palms, benches,
      trees, a playground.
  parking: a 4-6 deck garage (job 24's look), palms round it.
Every block's ring to the block line is paved, with palms along the block lines. Whites, silver, pale grey, glass,
black, warm light in lobbies, shops and signs, cool light on the water. No gold, no brown on the towers.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with osoux_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: podiums with their towers, lakes, pylons, malls, clubs, terraces, pools, garages,
  palms, cars, fountains. Paving checks each tile. A spot that has no ground, is steeper than OP.SLOPE_BUILD or is
  in the way is skipped and logged.
- Every building, lake and pylon sits on a stone plinth from under the lowest ground of its footprint and rim to a
  base above the highest, so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings, lakes and decks stay EDGE_KEEP inside the block line. Promenade and forecourt pieces stay LINE_KEEP
  inside it, so the street, job 34's sidewalks (their base course ends on the block line) and its lamps stay clear.
  The ring paving (drives, promenades, plazas, side and back bands, park walks) runs on to PAVE_KEEP (3 cm) inside the
  line, so it meets job 34's sidewalk with no bare strip between. The arena and theatre blocks are not touched.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 34 out_roads):
    py "Scripts/out_south.py"
Log: out_south.txt next to this script.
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

P = "osoux_"
FOLDER = "City/Outskirts/South"
THEME = "strip"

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
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "glass_silver": ["/Game/Bay/ReskinDetail/MI_Reskx_Silver_Flat", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "black_stone": [SF + "MI_SF_BlackStone", "/Game/Materials/Exterior/M_Ext_BlackMarble"],
    "glow_strip": ["/Game/Materials/Exterior/M_Ext_WarmStrip", "/Game/City/Signage/M_SGN_GlowWarm"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "screen": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "int_lobby": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "drive": ["/Game/City/RealBuildings/M_RB_PlazaDark", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "deck": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
}

# Invented names only (never a real business).
NAMES = {
    "hotel": ["The Solenne", "Vellaire Resort", "The Castavia", "Orsano Grand", "Belmonde Resort & Spa",
              "The Avelline", "Marisante Hotel", "The Cerulean Crown"],
    "mall": ["The Galleria Vellaro", "Promenade Ostara", "The Arcades Belmonde", "Corso Marisante"],
    "club": ["Opaline", "Club Noctara", "The Silver Room", "Halo Lounge & Club"],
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


def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white"):
    """A 4-6 deck garage (job 24's look): open decks behind metal screens and rails, a column grid, painted bays
    with parked cars, lit soffits, a ramp along one side and a stone stair core with a lit glass slot. Local x is w."""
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
                    f.box("gar_column", "concrete", lx, ly, z, (k + 1) * lh, 50.0, 50.0)
        for ly in rows:
            lx = -w / 2.0 + 400.0
            while lx < w / 2.0 - 300.0:
                if free(lx, ly, 100.0, 255.0):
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
    claim_site(clear, s, 20.0)
    bump("garage decks", decks)
    log(f"  {what}: {decks} decks")
    return s




# ================================================================== the Strip
INNER = 6000.0         # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge for the ring: its tiles overrun their cell by 2 cm
BLVD_Y = (OP.ROWS_OUT["S5"][1], OP.ROWS_OUT["S4"][0])   # the boulevard: the cross street between S5 and S4


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side a block faces: S4 blocks face south onto the boulevard, S5 north onto it, S6 north to S5's street."""
    row = block.split("-")[1]
    return -90.0 if row == "S4" else 90.0


def on_boulevard(block):
    return block.split("-")[1] in ("S4", "S5")


def low_balustrade(f, u0, u1, x, z, h=90.0, mk="stone_trim"):
    """A low stone balustrade along a frame's y from u0 to u1 at local x: plinth, balusters, piers, coping."""
    w = u1 - u0
    f.box("bal_base", mk, x, (u0 + u1) / 2.0, z, z + 14.0, 30.0, w)
    f.box("bal_coping", mk, x, (u0 + u1) / 2.0, z + h - 12.0, z + h, 36.0, w)
    n = int(w / 18.0)
    for i in range(n):
        y = u0 + 9.0 + (w - 18.0) * i / max(1, n - 1)
        if i % 12 == 0:
            f.box("bal_pier", mk, x, y, z + 14.0, z + h - 12.0, 30.0, 30.0)
        else:
            f.cyl("baluster", mk, x, y, z + 14.0, z + h - 12.0, 4.8)


# ------------------------------------------------------------------ hotel towers
def facets_arc(xc, R, span, n):
    """Facets (centre x, centre y, outward yaw, width) of an arc of radius R about (xc, 0), convex toward +x."""
    out = []
    for k in range(n):
        t = math.radians(-span / 2.0 + span * (k + 0.5) / n)
        w = 2.0 * R * math.sin(math.radians(span / n) / 2.0)
        out.append((xc + R * math.cos(t), R * math.sin(t), math.degrees(t), w))
    return out


def facets_round_slab(L, D, n_end=6):
    """Facets of a slab L long (local y) and D deep (local x) with half-round ends, centred on the origin."""
    s = (L - D) / 2.0
    out = [(D / 2.0, 0.0, 0.0, 2 * s), (-D / 2.0, 0.0, 180.0, 2 * s)]
    r = D / 2.0
    for sy in (1.0, -1.0):
        for k in range(n_end):
            a = 180.0 * (k + 0.5) / n_end                   # round the end: 0..180 deg (+y end), 180..360 (-y end)
            t = math.radians(a if sy > 0 else 180.0 + a)
            w = 2.0 * r * math.sin(math.radians(180.0 / n_end) / 2.0)
            cxp = r * math.cos(math.radians(180.0 / n_end) / 2.0)
            out.append((cxp * math.cos(t), sy * s + cxp * math.sin(t), math.degrees(t), w))
    return out


def glass_skin(f, rng, facets, z0, z1, fh, lit_share, fins=True):
    """Curtain walls on a list of facets (each a face frame: x out, y along), white fins at every facet joint, a
    stone floor band every 5th floor."""
    for (x, y, yaw, w) in facets:
        ff = f.sub(x, y, yaw)
        curtain_wall(ff, rng, -w / 2.0 + 4.0, w / 2.0 - 4.0, z0, z1, fh, min(160.0, w / max(1, round(w / 160.0))),
                     glass="window_dark", lit="window_lit", lit_share=lit_share, mull="mullion_light",
                     spandrel="glass_silver", depth=-12.0)
        if fins:
            ff.box("tw_fin", "white_panel", 30.0, w / 2.0, z0, z1 + 60.0, 60.0, 22.0)
        nfl = int(round((z1 - z0) / fh))
        for k in range(5, nfl, 5):
            ff.box("tw_band", "white_panel", 6.0, 0.0, z0 + k * fh - 30.0, z0 + k * fh + 20.0, 16.0, w + 2.0)


def crown(f, facets, z, h, name_facet=None, name="", rgb=(255, 248, 235)):
    """A lit crown over the top floors: a glass screen on every facet with white fins, a glowing line at its foot and
    top, and the hotel's name across the facet facing the boulevard."""
    for i, (x, y, yaw, w) in enumerate(facets):
        ff = f.sub(x, y, yaw)
        ff.box("crown_screen", "shop_glass", 8.0, 0.0, z, z + h, 3.0, w)
        ff.box("crown_line", "crown_glow", 12.0, 0.0, z - 10.0, z + 10.0, 6.0, w + 2.0)
        ff.box("crown_line", "crown_glow", 12.0, 0.0, z + h - 14.0, z + h, 6.0, w + 2.0)
        n = max(1, int(w / 220.0))
        for k in range(n + 1):
            ff.box("crown_fin", "white_panel", 14.0, -w / 2.0 + w * k / n, z, z + h + 120.0, 24.0, 14.0)
        if i == name_facet and name:
            ff.text("hotel_tower_name", name, 30.0, 0.0, z - 260.0, 420.0, rgb)


def hotel_tower(f, rng, kind, z0, floors, name):
    """The tower over the podium (frame at the podium roof). kind "arc": a crescent slab bowed toward the boulevard,
    fins at every facet; kind "steps": three stacked slabs with half-round ends, each tier set back, roof terraces
    with palms at each step. Both glass in white and silver, a lit crown with the hotel's name."""
    fh = 340.0
    if kind == "arc":
        R, Dt, span, n = 4500.0, 1500.0, 64.0, 14
        xc = -800.0 - R
        H = floors * fh
        outer = facets_arc(xc, R, span, n)
        inner = [(x, y, yaw + 180.0, w) for (x, y, yaw, w) in facets_arc(xc, R - Dt, span, n)]
        for (x, y, yaw, w), (xi, yi, _, wi) in zip(outer, inner):
            mx, my = (x + xi) / 2.0, (y + yi) / 2.0
            f.boxc("tw_body", "glass_body", mx, my, z0 + H / 2.0, Dt - 30.0, w + 10.0, H, yaw=yaw)
            f.boxc("tw_roof", "roof", mx, my, z0 + H + 15.0, Dt - 60.0, w, 30.0, yaw=yaw)
        for sgn in (-1.0, 1.0):                     # white stone end walls with a lit slot, the full height
            t = math.radians(sgn * span / 2.0)
            rm = R - Dt / 2.0
            ex, ey = xc + rm * math.cos(t), rm * math.sin(t)
            ef = f.sub(ex, ey, math.degrees(t) + sgn * 90.0)
            ef.box("tw_end", "white_panel", 20.0, 0.0, z0 - 20.0, z0 + H + 700.0, 80.0, Dt + 60.0)
            ef.box("tw_end_slot", "glow_strip", 61.0, 0.0, z0 + 200.0, z0 + H + 600.0, 3.0, 40.0)
        glass_skin(f, rng, outer, z0, z0 + H, fh, 0.32)
        glass_skin(f, rng, inner, z0, z0 + H, fh, 0.22, fins=False)
        crown(f, outer, z0 + H, 700.0, name_facet=n // 2, name=name)
        crown(f, inner, z0 + H, 700.0)
        return H + 820.0
    # stepped slabs with round ends
    tiers = [(5200.0, 1800.0, int(floors * 0.5)), (4200.0, 1600.0, int(floors * 0.3)), (3000.0, 1400.0, 0)]
    tiers[2] = (3000.0, 1400.0, floors - tiers[0][2] - tiers[1][2])
    z = z0
    xs = -1700.0
    last = None
    for ti, (L, D, nf) in enumerate(tiers):
        H = nf * fh
        cxp = xs - ti * 120.0
        tf = f.sub(cxp, 0.0, 0.0)
        tf.box("tw_body", "glass_body", 0.0, 0.0, z, z + H, D - 30.0, L - D)
        for sy in (-1.0, 1.0):
            tf.cyl("tw_body", "glass_body", 0.0, sy * (L - D) / 2.0, z, z + H,
                   D / 2.0 * math.cos(math.radians(15.0)) - 22.0)          # inside the facet planes of the ends
        fac = facets_round_slab(L, D)
        glass_skin(tf, rng, fac, z, z + H, fh, 0.3)
        if ti < 2:                                  # the terrace on top of this tier, round the next one
            tf.box("tw_terrace", "white_panel", 0.0, 0.0, z + H, z + H + 30.0, D + 60.0, L - D)
            for sy in (-1.0, 1.0):
                tf.cyl("tw_terrace", "white_panel", 0.0, sy * (L - D) / 2.0, z + H, z + H + 30.0, D / 2.0 + 30.0)
                tf.box("tw_terrace_rail", "rail_glass", D / 2.0 + 25.0, sy * (L - D) / 4.0, z + H + 30.0, z + H + 140.0,
                       3.0, (L - D) / 2.0)
                tf.box("tw_terrace_rail", "rail_glass", -D / 2.0 - 25.0, sy * (L - D) / 4.0, z + H + 30.0,
                       z + H + 140.0, 3.0, (L - D) / 2.0)
                palm(tf, rng, 0.0, sy * (L / 2.0 - 160.0), z + H + 30.0, 700.0, uplight=True)
        last = (tf, fac, z + H)
        z += H
    tf, fac, ztop = last
    crown(tf, fac, ztop, 700.0, name_facet=0, name=name)
    tf.box("tw_roof", "roof", 0.0, 0.0, ztop, ztop + 30.0, 1100.0, 1500.0)
    return ztop - z0 + 820.0


# ------------------------------------------------------------------ the hotel block
def fountain_lake(b, clear, rng, f, block):
    """The fountain lake between the drive and the promenade: a raised stone basin with a balustrade on its street
    side, a black basin floor, still water, three rows of fountain heads (thin jets of three heights, nozzles, foam
    at the foot), tall shooters on the middle row, and underwater uplights. Returns its site or None."""
    lx, w, d = 2050.0, 1600.0, 5800.0
    wx, wy = f.world(lx, 0.0)
    s = find_lot(clear, [(wx, wy)], w, d, 1900.0, f.yaw, f"fountain lake on {block}", slope=250.0)
    if s is None:
        return None
    lf = site_frame(b, s)
    lf.box("lake_wall", "plinth", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], 40.0, w + 2 * RIM, d + 2 * RIM)
    lf.box("lake_floor", "black_marble", 0.0, 0.0, 40.0, 44.0, w + 4.0, d + 4.0)
    lf.box("lake_water", "water", 0.0, 0.0, 66.0, 68.0, w + 4.0, d + 4.0)
    for sx in (-1.0, 1.0):                           # the coping ring round the water, 30 cm proud of it
        lf.box("lake_coping", "stone_trim", sx * (w / 2.0 + RIM / 2.0), 0.0, 40.0, 98.0, RIM, d + 2 * RIM)
        lf.box("lake_coping", "stone_trim", 0.0, sx * (d / 2.0 + RIM / 2.0), 40.0, 98.0, w, RIM)
    low_balustrade(lf, -d / 2.0 - RIM + 20.0, d / 2.0 + RIM - 20.0, w / 2.0 + RIM - 30.0, 98.0)
    rows = (-450.0, 0.0, 450.0)
    n = 0
    for ri, x in enumerate(rows):
        y = -d / 2.0 + 150.0
        k = 0
        while y < d / 2.0 - 140.0:
            tall = ri == 1 and k % 6 == 3
            h = 1500.0 if tall else (rng.choice((380.0, 520.0, 680.0)) if ri != 1 else 820.0)
            lf.cyl("lake_nozzle", "black", x, y, 60.0, 70.0, 7.0)
            lf.cyl("lake_jet", "jet", x, y, 68.0, 68.0 + h, 3.2 if not tall else 6.0)
            lf.cyl("lake_jet", "jet", x, y, 68.0 + h * 0.6, 68.0 + h * 0.98, 6.0 if not tall else 11.0)
            lf.ell("lake_foam", "jet", x, y, 70.0, 30.0, 30.0, 8.0)
            if k % 2 == 0:
                lf.cyl("lake_uplight", "uplight", x + 60.0, y, 44.0, 46.0, 12.0)
            y += 120.0
            k += 1
            n += 1
    for y in (-d / 3.0, 0.0, d / 3.0):
        lf.light("lake_light", 0.0, y, 300.0, 1200.0, 2400.0, (215, 230, 255))
    bump("fountain heads", n)
    claim_site(clear, s)
    return s


def marquee_pylon(b, clear, f, lx, ly, name, block, h=1900.0):
    """A marquee pylon: a stone base, two white columns, a lit sign cabinet with chase lights round its border and a
    screen below, the name on both faces (it faces up and down the boulevard)."""
    wx, wy = f.world(lx, ly)
    s = find_lot(clear, [(wx, wy)], 260.0, 1300.0, h + 120.0, f.yaw, f"marquee pylon on {block}", slope=200.0)
    if s is None:
        return None
    pf = site_frame(b, s)
    plinth(pf, s)
    pf.box("pylon_base", "stone_trim", 0.0, 0.0, 0.0, 120.0, 220.0, 1100.0)
    for sy in (-1.0, 1.0):
        pf.box("pylon_column", "white_panel", 0.0, sy * 420.0, 120.0, h - 600.0, 90.0, 120.0)
    pf.box("pylon_cabinet", "white_panel", 0.0, 0.0, h - 620.0, h, 110.0, 1260.0)
    for sx in (-1.0, 1.0):
        pf.box("pylon_face", "sign_glow", sx * 56.0, 0.0, h - 560.0, h - 60.0, 3.0, 1160.0)
        pf.box("pylon_screen", "screen", sx * 46.0, 0.0, h - 1300.0, h - 700.0, 3.0, 760.0)
        for k in range(30):                         # chase lights round the cabinet
            t = k / 30.0
            if t < 0.5:
                y, z = -580.0 + 2320.0 * t, h - 30.0
            else:
                y, z = 580.0 - 2320.0 * (t - 0.5), h - 590.0
            pf.ell("pylon_bulb", "bulb", sx * 58.0, y, z, 6.0, 6.0, 6.0)
        pf.text("pylon_name", name, sx * 60.0, 0.0, h - 310.0, 150.0, (40, 30, 20), yaw=0.0 if sx > 0 else 180.0)
    pf.box("pylon_screen_frame", "black", 0.0, 0.0, h - 1310.0, h - 690.0, 86.0, 780.0)
    claim_site(clear, s)
    bump("marquee pylons")
    return s


def porte_cochere_clear(clear, pc, base, rim, depth, width, top, block):
    """True when the porte-cochere's whole reach is clear: the part beyond the podium's own plinth claim (local y from
    about -rim out to -depth, full width), from the lowest ground under it up to its top. It is then claimed: the slab and
    its fascia as one band from 30 cm under the soffit to the top (so the drive, its paving and cars stay free under
    it), and each post's own column from the ground. False (logged) when the ground is missing or anything is in the
    way, and the hotel goes up without it."""
    zs = [clear.ground(*pc.world(lx, ly)) for lx in (-width / 2.0, 0.0, width / 2.0)
          for ly in (-rim - 2.0, -depth / 2.0, -depth)]
    if any(z is None for z in zs):
        log(f"skip porte-cochere on {block}: no ground under part of it")
        return False
    lo = min(zs) - 10.0
    near = rim + 12.0                     # 12 cm off the podium's claim, so the 10 cm check margin doesn't touch it
    cx, cy = pc.world(0.0, -(near + depth + 10.0) / 2.0)
    x0, x1, y0, y1 = rect_bounds(cx, cy, width + 20.0, depth + 10.0 - near, pc.yaw)
    if not clear.is_clear(x0, x1, y0, y1, lo, base + top, margin=10.0, what=f"porte-cochere on {block}"):
        return False
    clear.claim(x0, x1, y0, y1, base + 590.0, base + top)
    for sx in (-1.0, 1.0):
        px, py = pc.world(sx * (width / 2.0 - 25.0), -depth + 25.0)
        clear.claim(px - 25.0, px + 25.0, py - 25.0, py + 25.0, lo, base + top)
    bump("porte-cocheres")
    return True


def build_hotel(b, clear, rng, block, name, kind):
    """A Strip resort hotel facing the boulevard: from the street in, a palm promenade, the fountain lake, a drive
    with a lit porte-cochere, a two-level podium with a lit lobby and shops, and a curved or stepped glass tower."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    floors = rng.randint(34, 42) if kind == "arc" else rng.randint(36, 44)
    pod_h = 1650.0
    # the podium (and the tower over it) first: without it the block is skipped
    pw, pd, pcx = 2550.0, 5600.0, -1625.0
    wx, wy = f.world(pcx, 0.0)
    est = floors * 340.0 + 900.0
    s = find_lot(clear, [(wx, wy)], pw, pd, pod_h + est, fy, f"hotel podium and tower on {block}")
    if s is None:
        SKIPPED.append(f"hotel on {block}")
        return False
    pf = site_frame(b, s)
    plinth(pf, s)
    claim_site(clear, s)
    lobby = 750.0
    # podium: a lit glass lobby across the drive face, shops round the sides, a white upper level with a light line
    # the core stops short of the side faces by the side shops' depth (40 cm recess, 300 cm room, 2 cm back wall), so
    # their glass and rooms stay open; the side bands are filled round the shops below
    side_d = 40.0 + 300.0 + 2.0
    core_x0, core_x1 = -pw / 2.0, pw / 2.0 - 600.0          # back face to the front shops' back walls
    pf.box("pod_core", "white_panel", (core_x0 + core_x1) / 2.0, 0.0, 0.0, lobby, core_x1 - core_x0, pd - 2 * side_d)
    front = pf.sub(pw / 2.0, 0.0, 0.0)
    nb = 8
    for i in range(nb):
        u0 = -pd / 2.0 + 120.0 + (pd - 240.0) * i / nb + 25.0
        u1 = u0 + (pd - 240.0) / nb - 50.0
        shopfront(front, rng, u0, u1, 0.0, lobby - 40.0, interior=("int_lobby" if 2 <= i <= 5 else "int_boutique"),
                  frame="mullion_light", recess=40.0, room=560.0, door_at=(u0 + u1) / 2.0 if i in (3, 4) else None)
    for i in range(nb + 1):
        front.box("pod_pier", "white_panel", 8.0, -pd / 2.0 + 120.0 + (pd - 240.0) * i / nb, 0.0, lobby, 16.0, 50.0)
    # shops along both side faces, kept between the back corner and the front shops' rooms (podium x core_x0 + 150
    # to core_x1 - 50), with solid white bands between them, at the ends and over them
    sx0, sx1 = core_x0 + 150.0, core_x1 - 50.0
    spans = [(sx0 + (sx1 - sx0) * i / 4 + 25.0, sx0 + (sx1 - sx0) * (i + 1) / 4 - 25.0) for i in range(4)]
    front_room_y = pd / 2.0 - 120.0 - 25.0                   # the outer front shops' rooms reach this far along y
    for side in (1.0, -1.0):
        sf = pf.sub(0.0, side * pd / 2.0, side * 90.0)        # its local y runs along -x (side +1) or +x (side -1)
        for x0, x1 in spans:
            u0, u1 = (-x1, -x0) if side > 0 else (x0, x1)
            shopfront(sf, rng, u0, u1, 0.0, lobby - 60.0, interior=rng.choice(("int_boutique", "int_jewel", "int_cafe")),
                      frame="mullion_light", recess=40.0, room=300.0, lift=0.6)
        yc = side * (pd / 2.0 - side_d / 2.0)
        edges = [core_x0] + [e for sp in spans for e in sp] + [core_x1]
        for k in range(0, len(edges), 2):                     # the solid bits of the side band between the shops
            pf.box("pod_core", "white_panel", (edges[k] + edges[k + 1]) / 2.0, yc, 0.0, lobby,
                   edges[k + 1] - edges[k], side_d)
        pf.box("pod_core", "white_panel", (core_x0 + core_x1) / 2.0, yc, lobby - 60.0, lobby, core_x1 - core_x0,
               side_d)                                        # the band over the shops, up to the upper level
        yo = side * (front_room_y + (pd / 2.0 - front_room_y) / 2.0)
        pf.box("pod_core", "white_panel", (core_x1 + pw / 2.0) / 2.0, yo, 0.0, lobby, pw / 2.0 - core_x1,
               pd / 2.0 - front_room_y)                       # the front corner, beside the outer front shop
    pf.box("pod_upper", "white_panel", 0.0, 0.0, lobby, pod_h, pw, pd)
    for sgn, fx, L in ((0.0, pw / 2.0, pd), (180.0, -pw / 2.0, pd)):
        uf = pf.sub(fx, 0.0, sgn)
        uf.box("pod_light_line", "glow_strip", 3.0, 0.0, lobby + 30.0, lobby + 50.0, 4.0, L)
        uf.box("pod_light_line", "glow_strip", 3.0, 0.0, pod_h - 60.0, pod_h - 40.0, 4.0, L)
        curtain_wall(uf, rng, -L / 2.0 + 300.0, L / 2.0 - 300.0, lobby + 120.0, pod_h - 120.0, pod_h - lobby - 240.0,
                     300.0, glass="window_dark", lit="window_lit", lit_share=0.4, mull="mullion_light",
                     spandrel="white_panel", depth=0.0)
    front.text("hotel_podium_name", name, 14.0, 0.0, lobby + (pod_h - lobby) / 2.0, 140.0, (255, 246, 230))
    pf.box("pod_roof", "roof", 0.0, 0.0, pod_h, pod_h + 25.0, pw - 40.0, pd - 40.0)
    pf.box("pod_parapet", "white_panel", pw / 2.0 - 10.0, 0.0, pod_h, pod_h + 110.0, 20.0, pd)
    for sx in (-1.0, 1.0):                          # topiary on the plinth either side of the drive face
        topiary(Frame(b, *pf.world(pw / 2.0, 0.0), s["base"], fy + 90.0), sx * 1500.0, -60.0, 0.0, kind=1, size=1.2)
    tower_h = hotel_tower(Frame(b, cx, cy, s["base"], fy), rng, kind, pod_h + 25.0, floors, name)  # block axes
    log(f"  hotel '{name}' on {block}: {kind} tower, {floors} floors over a {pod_h / 100:.1f} m podium "
        f"(top about {(pod_h + tower_h) / 100:.0f} m), ground {s['mn']:.0f}..{s['mx']:.0f}")
    # the drive between the podium and the lake, out to both side streets
    pave_strip(b, clear, f, -150.0, 1050.0, -PAVE_LINE, PAVE_LINE, mk="drive", tile=300.0)
    # porte-cochere over the drive (after the drive paving, which is only ground to the clearance check), on slim
    # white columns on the lake side
    pc = Frame(b, *pf.world(pw / 2.0, 0.0), s["base"], fy + 90.0)       # its local -y points out over the drive
    if porte_cochere_clear(clear, pc, s["base"], RIM, 1250.0, 2600.0, 700.0, block):
        gz = clear.ground(*pc.world(0.0, -1225.0))
        canopy(pc, 0.0, 0.0, 620.0, 1250.0, 2600.0, posts=True, edge="mullion_light",
               post_z0=(gz - s["base"]) if gz is not None else -40.0)
        pc.box("pc_fascia_glow", "crown_glow", 0.0, -1252.0, 640.0, 650.0, 2600.0, 3.0)
        pc.light("porte_light", 0.0, -600.0, 560.0, 900.0, 1800.0)
        pc.text("porte_name", name, 0.0, -1256.0, 685.0, 70.0, (255, 246, 230), yaw=-90.0)
    lake = fountain_lake(b, clear, rng, f, block)
    for k, ly in enumerate((-700.0, 0.0, 700.0)):  # cars in the drive under the porte-cochere
        z = spot_ok(clear, f, 450.0, ly, 110.0, 260.0, 160.0, f"drive car {block}")
        if z is not None:
            car(Frame(b, *f.world(450.0, ly), z, fy), 0.0, 0.0, 0.0, 90.0 if k % 2 else -90.0,
                rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
    # the promenade between the lake and the street: paving, uplit palms, benches, the pylon at one end
    pave_strip(b, clear, f, HALF + 10.0, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers_light")
    pylon_y = (HALF + 600.0) * (1.0 if rng.random() < 0.5 else -1.0)
    marquee_pylon(b, clear, f, LINE - 350.0, pylon_y, name, block)
    ly = -LINE + 450.0
    k = 0
    while ly < LINE - 400.0:
        for lx in (HALF + 330.0, LINE - 250.0):
            z = spot_ok(clear, f, lx, ly, 70.0, 70.0, 1200.0, f"promenade palm {block}")
            if z is not None:
                palm(Frame(b, *f.world(lx, ly), z, fy), rng, 0.0, 0.0, 0.0, rng.uniform(950.0, 1250.0),
                     light=(k % 4 == 0 and lx < LINE - 300.0))
        if k % 2 == 1:
            z = spot_ok(clear, f, HALF + 330.0, ly + 400.0, 40.0, 100.0, 100.0, f"promenade bench {block}")
            if z is not None:
                bench(Frame(b, *f.world(HALF + 330.0, ly + 400.0), z, fy), 0.0, 0.0, 0.0, 0.0)   # faces the lake
        ly += 800.0
        k += 1
    # the sides and back: paving to the block line round the drive, palms along the side streets and the back
    grounds(b, clear, rng, f, block, HALF + 10.0, gaps=((-150.0, 1050.0),))
    if lake is None:
        log(f"  {block}: no fountain lake (logged above); the hotel stands without it")
    return True


# ------------------------------------------------------------------ malls, clubs
def grounds(b, clear, rng, f, block, x0, gaps=(), palms=("left", "right", "back")):
    """Paving over the rest of the block's ring to the block line, without overlaps: the front area from x0 out,
    the two side bands and the back band (skipping the x intervals in gaps), and palms along the chosen block lines."""
    def strips(xa, xb):
        cuts = sorted(g for g in gaps if g[1] > xa and g[0] < xb)
        out, x = [], xa
        for g0, g1 in cuts:
            if g0 > x:
                out.append((x, g0))
            x = max(x, g1)
        if x < xb:
            out.append((x, xb))
        return out
    for xa, xb in strips(-PAVE_LINE, x0):
        pave_strip(b, clear, f, xa, xb, FACE, PAVE_LINE)
        pave_strip(b, clear, f, xa, xb, -PAVE_LINE, -FACE)
    pave_strip(b, clear, f, -PAVE_LINE, -FACE, -FACE, FACE)
    for side, yaw in (("left", 90.0), ("right", -90.0), ("back", 180.0)):
        if side not in palms:
            continue
        sf = Frame(b, f.ox, f.oy, 0.0, f.yaw + yaw)
        u = -HALF + 450.0
        while u < HALF - 300.0:
            z = spot_ok(clear, sf, LINE - 220.0, u, 70.0, 70.0, 1200.0, f"edge palm {block}")
            if z is not None:
                palm(Frame(b, *sf.world(LINE - 220.0, u), z, sf.yaw), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1150.0))
            u += 900.0


def build_mall(b, clear, rng, block, name):
    """A low lit mall: a two-level arcade along the front with white columns and a deep canopy, lit shopfronts set in
    real rooms, a three-storey glass entrance under a marquee with chase lights and the mall's name, a lit glass upper
    level, roof signs, and a palm forecourt with a round fountain."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    w, d, mcx = 3600.0, 5600.0, -900.0
    g1, g2 = 620.0, 520.0
    H = g1 + g2
    wx, wy = f.world(mcx, 0.0)
    s = find_lot(clear, [(wx, wy)], w, d, H + 900.0, fy, f"mall on {block}")
    if s is None:
        SKIPPED.append(f"mall on {block}")
        return False
    mf = site_frame(b, s)
    plinth(mf, s)
    claim_site(clear, s, 40.0)
    # Fix 119: the arcade roof (front +370, to block-local 1270) and the marquee (front +580,
    # to block-local 1480) project past the podium claim (margin 40, to mf x 1990). Check the part
    # past that claim before queuing them, and claim their slabs and columns. The check rects start
    # 10 cm past the claim so its own boxes don't read as obstacles. When one is in the way it is
    # skipped and logged; the rest of the mall still goes up.
    nb_front = int(d // 650.0)
    bw_front = (d - 200.0) / nb_front
    col_us = [-d / 2.0 + 100.0 + bw_front * i for i in range(nb_front + 1)]
    CLAIM_X = w / 2.0 + RIM + 40.0        # mf x the podium claim already reaches (1990)
    # Fix 132: both is_clear checks run before either claim. The marquee (x 2000..2420, from g1 + 10) sits over
    # the arcade's own claim (x 2000..2180, up to g1 + 50), so claiming the arcade first always failed the marquee.
    arcade_ok = True
    ax_cx, ax_cy = mf.world(CLAIM_X + 100.0, 0.0)     # 2000..2180: roof edge and columns
    ax0, ax1, ay0, ay1 = rect_bounds(ax_cx, ax_cy, 180.0, d, mf.yaw)
    if not clear.is_clear(ax0, ax1, ay0, ay1, s["base"] - 10.0, s["base"] + g1 + 60.0, margin=10.0,
                           what=f"mall arcade on {block}"):
        arcade_ok = False
        log(f"  mall on {block}: arcade roof and columns skipped (in the way above); shops stay open-fronted")
    marquee_ok = True
    mq_cx, mq_cy = mf.world(CLAIM_X + 220.0, 0.0)     # 2000..2420: marquee, face, bulbs, name
    mq0, mq1, mq_y0, mq_y1 = rect_bounds(mq_cx, mq_cy, 420.0, 1800.0, mf.yaw)
    if not clear.is_clear(mq0, mq1, mq_y0, mq_y1, s["base"] + g1 + 10.0, s["base"] + g1 + 180.0, margin=10.0,
                           what=f"mall marquee on {block}"):
        marquee_ok = False
        log(f"  mall on {block}: marquee skipped (in the way above); entrance stays open-fronted")
    if arcade_ok:
        clear.claim(ax0, ax1, ay0, ay1, s["base"] + g1 - 30.0, s["base"] + g1 + 50.0)
        for u in col_us:
            px, py = mf.world(w / 2.0 + 330.0, u)
            clear.claim(px - 35.0, px + 35.0, py - 35.0, py + 35.0, s["base"] + 10.0, s["base"] + g1)
    if marquee_ok:
        clear.claim(mq0, mq1, mq_y0, mq_y1, s["base"] + g1 + 10.0, s["base"] + g1 + 180.0)
    mf.box("mall_core", "white_panel", -300.0, 0.0, 0.0, g1, w - 600.0, d - 600.0)
    for k, (fx, fyy, fyaw, L) in enumerate(((w / 2.0, 0.0, 0.0, d), (0.0, d / 2.0, 90.0, w), (0.0, -d / 2.0, -90.0, w))):
        ff = mf.sub(fx, fyy, fyaw)
        nb = int(L // 650.0)
        bw = (L - 200.0) / nb
        for i in range(nb):
            u0 = -L / 2.0 + 100.0 + bw * i + 30.0
            u1 = u0 + bw - 60.0
            uc = (u0 + u1) / 2.0
            if k == 0 and abs(uc) < 700.0:
                continue                             # the entrance portal goes here
            shopfront(ff, rng, u0, u1, 0.0, g1 - 80.0, interior=rng.choice(("int_boutique", "int_jewel", "int_cafe")),
                      frame="mullion_light", recess=30.0, room=300.0 if k else 420.0, door_at=uc,
                      lift=0.0 if k == 0 else 0.6)
        for i in range(nb + 1):
            u = -L / 2.0 + 100.0 + bw * i
            if k == 0 and arcade_ok:
                ff.cyl("mall_column", "white_panel", 330.0, u, 0.0, g1, 28.0)
            ff.box("mall_pier", "white_panel", 6.0, u, 0.0, g1, 12.0, 60.0)
        if k == 0 and arcade_ok:
            ff.box("mall_arcade_roof", "white_panel", 180.0, 0.0, g1 - 20.0, g1 + 40.0, 380.0, L)
            ff.box("mall_arcade_soffit", "soffit_glow", 180.0, 0.0, g1 - 22.0, g1 - 20.0, 360.0, L - 20.0)
        ff.box("mall_band", "white_panel", 3.0, 0.0, g1, g1 + 60.0, 8.0, L)
        curtain_wall(ff, rng, -L / 2.0 + 60.0, L / 2.0 - 60.0, g1 + 60.0, H - 80.0, H - g1 - 140.0, 250.0,
                     glass="window_dark", lit="window_lit", lit_share=0.55, mull="mullion_light",
                     spandrel="white_panel", depth=-30.0)
        ff.box("mall_frieze", "sign_glow" if k == 0 else "white_panel", 6.0, 0.0, H - 80.0, H + 40.0, 10.0, L)
    mf.box("mall_upper", "white_panel", -30.0, 0.0, g1, H, w - 60.0, d - 60.0)
    mf.box("mall_roof", "roof", 0.0, 0.0, H, H + 25.0, w, d)
    mf.box("mall_parapet", "white_panel", w / 2.0, 0.0, H + 25.0, H + 120.0, 20.0, d)
    # the entrance portal: three storeys of lit glass in a white frame, a marquee canopy with chase lights
    ef = mf.sub(w / 2.0, 0.0, 0.0)
    for sy in (-1.0, 1.0):                           # white piers and a lintel round a lit glass atrium front
        ef.box("portal_frame", "white_panel", 40.0, sy * 690.0, 0.0, H + 360.0, 80.0, 80.0)
    ef.box("portal_frame", "white_panel", 40.0, 0.0, H + 280.0, H + 360.0, 80.0, 1460.0)
    ef.box("portal_glass", "int_lobby", 20.0, 0.0, 0.0, H + 280.0, 3.0, 1300.0)
    for k in range(6):
        ef.box("portal_mullion", "mullion_light", 24.0, -650.0 + 260.0 * k, 0.0, H + 280.0, 6.0, 6.0)
    for zz in (g1, H):
        ef.box("portal_mullion", "mullion_light", 24.0, 0.0, zz - 4.0, zz + 4.0, 6.0, 1300.0)
    if marquee_ok:
        ef.box("marquee", "white_panel", 330.0, 0.0, g1 + 20.0, g1 + 170.0, 500.0, 1700.0)
        ef.box("marquee_face", "sign_glow", 581.0, 0.0, g1 + 40.0, g1 + 150.0, 2.0, 1660.0)
        ef.box("marquee_soffit", "soffit_glow", 330.0, 0.0, g1 + 18.0, g1 + 20.0, 480.0, 1680.0)
        for k in range(40):
            ef.ell("marquee_bulb", "bulb", 584.0, -820.0 + 1640.0 * k / 39.0, g1 + 160.0, 5.0, 5.0, 5.0)
            ef.ell("marquee_bulb", "bulb", 584.0, -820.0 + 1640.0 * k / 39.0, g1 + 30.0, 5.0, 5.0, 5.0)
        ef.text("mall_name", name, 590.0, 0.0, g1 + 95.0, 80.0, (40, 30, 20))
    ef.text("mall_roof_name", name, 90.0, 0.0, H + 220.0, 160.0, (255, 246, 230))
    ef.light("mall_light", 330.0, 0.0, g1 - 60.0, 800.0, 1600.0)
    # roof plant behind the parapet
    mf.box("mall_plant", "roof_metal", -600.0, 800.0, H + 25.0, H + 260.0, 700.0, 500.0)
    mf.box("mall_plant", "roof_metal", -600.0, -900.0, H + 25.0, H + 230.0, 500.0, 400.0)
    forecourt_plaza(b, clear, rng, f, block, mcx + w / 2.0 + RIM + 50.0)
    for sy in (-1.0, 1.0):                           # cafe tables either side of the entrance
        for i in range(2):
            for j in range(2):
                lx, ly = mcx + w / 2.0 + RIM + 450.0 + j * 300.0, sy * (1500.0 + i * 320.0)
                z = spot_ok(clear, f, lx, ly, 110.0, 110.0, 280.0, f"mall cafe table {block}")
                if z is not None:
                    bistro_set(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0, chairs=rng.choice((2, 3, 4)))
    for ly in (-1700.0, 1700.0):             # cars in the lay-by at the kerb
        z = spot_ok(clear, f, LINE - 120.0, ly, 110.0, 270.0, 160.0, f"mall car {block}")
        if z is not None:
            car(Frame(b, *f.world(LINE - 120.0, ly), z, f.yaw), 0.0, 0.0, 0.0, 90.0,
                rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
    log(f"  mall '{name}' on {block}: two levels, {d / 100:.0f} m front")
    return True


def forecourt_plaza(b, clear, rng, f, block, x0):
    """The plaza from a building's front (local x0) to the block line: paving, a round fountain on the axis, palms in
    lit planters, benches; the side and back bands get paving and a palm row."""
    pave_strip(b, clear, f, x0, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers_light")
    fx = (x0 + LINE) / 2.0
    z = spot_ok(clear, f, fx, 0.0, 420.0, 420.0, 600.0, f"plaza fountain {block}")
    if z is not None:
        pf = Frame(b, *f.world(fx, 0.0), z, f.yaw)
        # a low basin floor and a separate raised rim, so the water and the uplights lie open inside it
        pf.cyl("pf_basin", "stone_trim", 0.0, 0.0, -10.0, 30.0, 384.0)          # the floor, its edge in the rim
        for k in range(24):                                                    # the rim: 24 stones, 380..400 cm
            rx, ry = rel(0.0, 0.0, k * 15.0, 390.0, 0.0)
            pf.box("pf_rim", "stone_trim", rx, ry, -10.0, 55.0 + (0.4 if k % 2 else 0.0), 20.0, 105.4, yaw=k * 15.0)
        pf.cyl("pf_water", "water", 0.0, 0.0, 40.0, 50.0, 384.0)                # 5 cm under the rim's top
        pf.cyl("pf_bowl", "stone_trim", 0.0, 0.0, 40.0, 150.0, 40.0)
        for k in range(12):
            x, y = rel(0.0, 0.0, k * 30.0, 260.0, 0.0)
            pf.cyl("pf_jet", "jet", x, y, 50.0, 50.0 + (360.0 if k % 2 else 240.0), 3.0)
            pf.cyl("pf_uplight", "uplight", x * 1.2, y * 1.2, 50.0, 51.5, 10.0)   # just proud of the water
        pf.cyl("pf_jet", "jet", 0.0, 0.0, 150.0, 650.0, 6.0)
        pf.light("pf_light", 0.0, 0.0, 120.0, 600.0, 1200.0, (215, 230, 255))
    for ly in (-LINE + 400.0, -2400.0, -1200.0, 1200.0, 2400.0, LINE - 400.0):
        for lx in (x0 + 250.0, LINE - 250.0):
            z = spot_ok(clear, f, lx, ly, 70.0, 70.0, 1200.0, f"plaza palm {block}")
            if z is not None:
                pf = Frame(b, *f.world(lx, ly), z, f.yaw)
                pf.cyl("palm_planter", "planter", 0.0, 0.0, -2.0, 60.0, 90.0)
                pf.cyl("palm_planter_lip", "planter", 0.0, 0.0, 60.0, 70.0, 98.0)
                palm(pf, rng, 0.0, 0.0, 70.0, rng.uniform(900.0, 1150.0))
    grounds(b, clear, rng, f, block, x0)


def build_club(b, clear, rng, block, name):
    """An upscale nightclub: a black stone and dark glass hall with vertical light fins and a glowing band round the
    roof, a black canopy with a lit soffit, a red carpet with brass stanchions and a queue rope, a host stand, a
    car at the kerb, and a palm terrace lounge with cabanas beside it."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    w, d, ccx = 3000.0, 3800.0, -1300.0
    H = 1100.0
    wx, wy = f.world(ccx, -800.0)
    s = find_lot(clear, [(wx, wy)], w, d, H + 300.0, fy, f"club on {block}")
    if s is None:
        SKIPPED.append(f"club on {block}")
        return False
    cf = site_frame(b, s)
    plinth(cf, s)
    claim_site(clear, s, 40.0)
    # the black stone body, open round the entrance recess (the shopfront below: 1000 wide, glass 60 in from the
    # face, lit back wall 400 behind it, 420 high) so its glass, lounge and back wall show under the canopy
    ew, eh, xb = 1000.0, 420.0, w / 2.0 - 60.0 - 400.0 - 3.0
    cf.box("club_body", "black_stone", (xb - w / 2.0) / 2.0, 0.0, 0.0, H, xb + w / 2.0, d)
    for sy in (-1.0, 1.0):
        cf.box("club_body", "black_stone", (xb + w / 2.0) / 2.0, sy * (ew / 2.0 + d / 2.0) / 2.0, 0.0, H,
               w / 2.0 - xb, d / 2.0 - ew / 2.0)
    cf.box("club_body", "black_stone", (xb + w / 2.0) / 2.0, 0.0, eh, H, w / 2.0 - xb, ew)
    faces = ((w / 2.0, 0.0, 0.0, d), (-w / 2.0, 0.0, 180.0, d), (0.0, d / 2.0, 90.0, w), (0.0, -d / 2.0, -90.0, w))
    for k, (fx, fyy, fyaw, L) in enumerate(faces):
        ff = cf.sub(fx, fyy, fyaw)
        n = int(L // 300.0)
        for i in range(n + 1):
            u = -L / 2.0 + 60.0 + (L - 120.0) * i / n
            z0 = 470.0 if k == 0 and abs(u) < 700.0 else 0.0     # over the canopy only, in front of the door
            ff.box("club_fin", "black", 20.0, u, z0, H + 40.0, 40.0, 16.0)
            ff.box("club_fin_light", "glow_strip", 41.0, u, max(z0, 40.0), H, 3.0, 5.0)
        ff.box("club_band", "screen", 4.0, 0.0, H - 160.0, H - 40.0, 6.0, L)
        ff.box("club_upper_glass", "window_dim", 2.0, 0.0, 520.0, H - 220.0, 2.0, L - 200.0)
        if k == 0:
            ff.text("club_name", name, 12.0, 0.0, H - 100.0, 90.0, (255, 236, 210))
    ff = cf.sub(w / 2.0, 0.0, 0.0)
    shopfront(ff, rng, -500.0, 500.0, 0.0, 420.0, interior="int_lounge", frame="brass", recess=60.0, room=400.0,
              door_at=0.0)
    canopy(ff.sub(0.0, 0.0, 90.0), 0.0, 0.0, 440.0, 450.0, 1300.0, posts=False, edge="brass")
    ccx_, ccy_ = cf.world(w / 2.0 + 230.0, 0.0)                 # claim the canopy's band, so no palm grows through it
    x0, x1, y0, y1 = rect_bounds(ccx_, ccy_, 460.0, 1320.0, s["yaw"])
    clear.claim(x0, x1, y0, y1, s["base"] + 400.0, s["base"] + 480.0)
    ff.light("club_light", 200.0, 0.0, 380.0, 500.0, 1100.0)
    cf.box("club_roof", "roof", 0.0, 0.0, H, H + 20.0, w - 30.0, d - 30.0)
    # carpet out to the plaza and the kerb
    front_x = ccx + w / 2.0
    z = spot_ok(clear, f, (front_x + RIM + 60.0 + LINE - 300.0) / 2.0, -800.0, (LINE - 300.0 - front_x - RIM - 60.0) / 2.0,
                200.0, 300.0, f"club carpet {block}")
    if z is not None:
        kf = Frame(b, *f.world(front_x + RIM + 60.0, -800.0), z, fy + 90.0)
        red_carpet(kf, 0.0, 0.0, 0.0, LINE - 300.0 - front_x - RIM - 60.0)
        kf.box("host_stand", "black", 220.0, -200.0, 0.0, 115.0, 60.0, 45.0)
        kf.box("host_stand", "brass", 220.0, -200.0, 115.0, 119.0, 66.0, 50.0)
        for k in range(6):                          # the queue: stanchions along the facade
            kf.cyl("stanchion", "brass", 200.0 + k * 160.0, -60.0, 0.0, 92.0, 2.6)
            kf.ell("stanchion", "brass", 200.0 + k * 160.0, -60.0, 96.0, 5.0, 5.0, 5.0)
            kf.cyl("stanchion", "brass", 200.0 + k * 160.0, -60.0, 0.0, 4.0, 16.0)
            if k:
                kf.rod("rope", "carpet", 120.0 + k * 160.0, -60.0, 86.0, 150.0, 1.8, pitch=90.0)
    zc = spot_ok(clear, f, LINE - 120.0, -800.0, 110.0, 270.0, 160.0, f"club car {block}")
    if zc is not None:
        car(Frame(b, *f.world(LINE - 120.0, -800.0), zc, fy), 0.0, 0.0, 0.0, 90.0, "paint_nero")
    # the terrace lounge beside it: a deck, cabanas, loungers, palms in planters
    tw, td = 2400.0, 1300.0
    wx, wy = f.world(-1300.0, 2200.0)
    ts = find_lot(clear, [(wx, wy)], tw, td, 700.0, fy, f"club terrace on {block}", slope=200.0)
    if ts is not None:
        tf = site_frame(b, ts)
        plinth(tf, ts, mk="plinth", cap="deck")
        for k in range(3):
            x = -tw / 2.0 + 400.0 + k * 800.0
            for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                tf.box("cabana_post", "white_panel", x + sx * 140.0, sy * 140.0 - 300.0, 0.0, 260.0, 10.0, 10.0)
            tf.box("cabana_roof", "umbrella", x, -300.0, 260.0, 272.0, 310.0, 310.0)
            tf.box("cabana_curtain", "umbrella", x - 150.0, -300.0, 20.0, 260.0, 3.0, 300.0)
            tf.box("cabana_bed", "white_panel", x, -300.0, 0.0, 45.0, 220.0, 200.0)
            tf.box("cabana_cushion", "umbrella", x, -300.0, 45.0, 60.0, 210.0, 190.0)
        for k in range(4):
            x = -tw / 2.0 + 300.0 + k * 600.0
            tf.box("lounger", "white_panel", x, 450.0, 0.0, 40.0, 70.0, 190.0)
            tf.boxc("lounger_back", "white_panel", x, 380.0, 60.0, 70.0, 60.0, 8.0, roll=-40.0)
            palm(tf, rng, x + 300.0, 700.0, 0.0, rng.uniform(700.0, 950.0), light=(k == 1))
        claim_site(clear, ts)
    forecourt_plaza(b, clear, rng, f, block, front_x + RIM + 50.0)   # paving, a fountain, palms, the grounds
    log(f"  club '{name}' on {block}")
    return True


def build_park(b, clear, rng, block):
    """The Strip's palm garden: a round fountain pool with rings of jets and uplights in the middle, lawns, paved
    walks, palms along the walks and round the pool, benches, a playground, palms round the edge."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    P0 = 2400.0
    s = find_lot(clear, [(cx, cy)], P0, P0, 1200.0, fy, f"palm garden pool on {block}", slope=300.0)
    if s is None:
        SKIPPED.append(f"park on {block}")
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("pool_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, P0, P0)
    rp = 800.0
    # a low black basin floor and a separate raised rim of 48 stones (rp - 30 .. rp, alternate stones 4 mm higher so no
    # two tops share a plane), so the water lies open 5 cm under the rim's top
    f.cyl("pool_floor", "black_marble", 0.0, 0.0, 0.0, 40.0, rp - 26.0)      # its edge runs into the rim
    for k in range(48):
        rx, ry = rel(0.0, 0.0, k * 7.5, rp - 15.0, 0.0)
        f.box("pool_rim", "stone_trim", rx, ry, 0.0, 60.0 + (0.4 if k % 2 else 0.0), 30.0, 105.0, yaw=k * 7.5)
    wz = 55.0                                                                # the water's top
    f.cyl("pool_water", "water", 0.0, 0.0, 40.0, wz, rp - 26.0)
    for ring, (r, n, h) in enumerate(((600.0, 24, 420.0), (380.0, 16, 700.0), (160.0, 8, 1000.0))):
        for k in range(n):
            x, y = rel(0.0, 0.0, k * 360.0 / n, r, 0.0)
            f.cyl("pool_jet", "jet", x, y, wz, wz + h, 3.5)
            f.cyl("pool_uplight", "uplight", x * 1.08, y * 1.08, wz, wz + 1.5, 9.0)   # just proud of the water
    f.cyl("pool_jet", "jet", 0.0, 0.0, wz, 1300.0, 8.0)
    f.light("pool_light", 0.0, 0.0, 200.0, 900.0, 2000.0, (215, 230, 255))
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, rp + 220.0, 0.0)
        palm(f, rng, x, y, 2.0, rng.uniform(900.0, 1150.0), light=(k % 4 == 0))
        x, y = rel(0.0, 0.0, a + 22.5, rp + 260.0, 0.0)
        bench(f, x, y, 2.0, a + 22.5)          # faces the pool
    claim_site(clear, s)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    gf = Frame(b, cx, cy, 0.0, fy)
    R = P0 / 2.0
    pr = R + RIM + 10.0
    for qx in (-1.0, 1.0):                           # lawns first, so palms and trees never punch holes in them
        for qy in (-1.0, 1.0):
            xs = sorted((qx * 440.0, qx * (edge - 60.0)))
            ya = sorted((qy * pr, qy * (edge - 60.0)))
            xa = sorted((qx * pr, qx * (edge - 60.0)))
            yc = sorted((qy * 440.0, qy * pr))
            pave_strip(b, clear, gf, xs[0], xs[1], ya[0], ya[1], mk="lawn")
            pave_strip(b, clear, gf, xa[0], xa[1], yc[0], yc[1], mk="lawn")
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, fy + a)
        pave_strip(b, clear, wf, R + RIM + 20.0, PAVE_LINE, -400.0, 400.0, mk="pavers_light")   # on to the sidewalk
        d = R + 700.0
        while d < edge - 200.0:
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, d, sgn * 320.0, 70.0, 70.0, 1200.0, f"walk palm {block}")
                if z is not None:
                    palm(Frame(b, *wf.world(d, sgn * 320.0), z, wf.yaw), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1150.0))
            d += 800.0
        u = 900.0
        while u < edge - 300.0:
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, edge - 150.0, sgn * u, 70.0, 70.0, 1200.0, f"edge palm {block}")
                if z is not None:
                    palm(Frame(b, *wf.world(edge - 150.0, sgn * u), z, wf.yaw), rng, 0.0, 0.0, 0.0,
                         rng.uniform(900.0, 1150.0))
            u += 900.0
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            if qx > 0 > qy:
                playground(b, clear, gf, 2700.0, -2700.0, block)
            for i in range(3):
                lx, ly = qx * rng.uniform(R + 700.0, edge - 600.0), qy * rng.uniform(R + 700.0, edge - 600.0)
                z = spot_ok(clear, gf, lx, ly, 140.0, 140.0, 1300.0, f"park tree {block}")
                if z is not None:
                    tree(Frame(b, *gf.world(lx, ly), z, fy), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1200.0),
                         grate=False)
    log(f"  park on {block}: a palm garden round a fountain pool")
    return True


def build_parking(b, clear, rng, block):
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    s = garage(b, clear, rng, cx, cy, fy, 5000.0, 5000.0, rng.randint(4, 6), f"garage on {block}", core_mk="white_panel")
    if s is None:
        return False
    f = Frame(b, cx, cy, 0.0, fy)
    x0 = 2500.0 + RIM + 50.0
    pave_strip(b, clear, f, x0, PAVE_LINE, -PAVE_LINE, PAVE_LINE)
    grounds(b, clear, rng, f, block, x0)
    u = -HALF + 450.0
    while u < HALF - 300.0:                          # and along the front
        z = spot_ok(clear, f, LINE - 220.0, u, 70.0, 70.0, 1200.0, f"edge palm {block}")
        if z is not None:
            palm(Frame(b, *f.world(LINE - 220.0, u), z, fy), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1150.0))
        u += 900.0
    return True


# ------------------------------------------------------------------ uses per block, run
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least, the rest by largest
    remainder). Hotels take the boulevard blocks first, then a mall; the rest go to the row behind. Placed with
    outskirts_plan.seed, so a re-run gives the same district."""
    mix = {k: v for k, v in DP.THEMES[THEME].items() if v > 0}
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items()}       # shares of all uses; the arena and theater ones are 0 here
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    front = sorted((bl for bl in blocks if on_boulevard(bl)), key=OP.seed)
    back = sorted((bl for bl in blocks if not on_boulevard(bl)), key=OP.seed)
    pool = []
    for k in ("hotel_fountain", "marquee_mall", "club", "park", "parking"):
        pool += [k] * counts.get(k, 0)
    for k in counts:
        if k not in ("hotel_fountain", "marquee_mall", "club", "park", "parking"):
            pool += [k] * counts[k]
    uses = {}
    for bl in front + back:
        uses[bl] = pool.pop(0)
    return uses, counts


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)} (kept for jobs 64 and 65: {', '.join(DP.STRIP_ARENA_BLOCKS)}, "
        f"{DP.STRIP_THEATER_BLOCK}); boulevard y {BLVD_Y[0]:.0f}..{BLVD_Y[1]:.0f}")
    uses, counts = assign_uses(blocks)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed(k + "-names")).shuffle(names[k])
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    hotel_n = 0
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            if use == "hotel_fountain":
                ok = build_hotel(local, clear, rng, block, names["hotel"].pop(), ("arc", "steps")[hotel_n % 2])
                hotel_n += 1
            elif use == "marquee_mall":
                ok = build_mall(local, clear, rng, block, names["mall"].pop())
            elif use == "club":
                ok = build_club(local, clear, rng, block, names["club"].pop())
            elif use == "park":
                ok = build_park(local, clear, rng, block)
            elif use == "parking":
                ok = build_parking(local, clear, rng, block)
            else:
                log(f"{use} on {block}: no builder for this use, block left empty")
                ok = False
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(use)
            log(f"{use} on {block}: built")
        else:
            SKIPPED.append(f"{use} {block}")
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
