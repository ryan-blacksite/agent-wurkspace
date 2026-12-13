"""r3_campus: The Campus, ring 3 north (job 192 of the office swarm).

SWARM.md job table, row 192, word for word:
"| 192 | `r3_campus` | The Campus: a green quad, lecture halls, a glass library, a student theatre, a beer garden,
dorm blocks | `cmpx_` | `City/Ring3/Campus` | 190 (PC order) | open |"

SWARM.md, "Ring 3: new districts (190-198, Dec 13)", word for word (the parts that bind this job):
"A third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`,
`RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`. Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)` finds
nothing, or only water, skip that spot and log it (a district with nothing to stand on logs that and ends cleanly).
Every other rule of 112-118 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`,
`outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names, no browns on facades."
"191-198 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `r2_oldtown.py` builds Old Town (read it first; same quality bar). Each
must read as its own place:"
"- **192 The Campus (`campus`):** a lawn quad with crossing paths and trees, stone and glass lecture halls, a glass
library, a student theatre, a beer garden with long tables and string lights, dorm blocks."

What it builds (label prefix cmpx_, folder City/Ring3/Campus; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("campus"): E-G x N8-N9, six 90 m blocks. Each block gets one use
from district_plan.THEMES["campus"] (whole blocks by share, placed with outskirts_plan.seed; the campus has more
uses than blocks, so the smallest shares drop out and that is logged; the quad is put on the block nearest the
district centre):
  quad:        the green quad: crossing paved paths, a round plaza with a fountain, four kerbed lawns, an allee of
               trees, benches and lanterns.
  lecture_hall: a stone and glass lecture hall: a colonnade portico with a name fascia, a double-height lit glass
               lobby, a curved glass drum on the roof, tall side windows, roof plant, steps down to the forecourt.
  library:     a glass library: a stone base, four glass faces with stone fins between them, warm lit floor bands,
               a projecting reading room, a roof terrace, a canopied entrance and a name sign.
  student_theater: a student theatre: a stone hall with a fly tower, a lit glass lobby, a bulb-lit marquee with the
               name, poster frames, brass doors, roof plant.
  beer_garden: a walled beer garden: a small glass bar pavilion, long stone-top tables with benches, festoon
               string lights on posts, hedges, trees and planters.
  dorm_block:  a dorm block: a U of four-storey wings round a courtyard, lit windows, balconies, glass entries, a
               courtyard lawn with benches and bike racks, roof plant.
  park:        a campus park: a pond ringed with stone, winding paths, lawns and a grove of trees.
  parking:     a small 3-deck campus garage behind a stone screen.
Every block's 15 m band to the block line: a pale stone perimeter walk, street trees, clipped hedge runs, benches,
bike racks and litter bins, with the lawn running in to the buildings.
Every lecture hall, library, theatre, dorm and the beer garden gets an invented name (lit TextRender signs).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with cmpx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. Paving checks each tile. A spot with no ground (ring 3 is not checked), with water, or
  steeper than OP.SLOPE_BUILD is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line; the band pieces stay inside it. The perimeter walk runs on to
  PAVE_KEEP inside the line, meeting job 190's sidewalk with no bare strip.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedMeshComponent actor per part, mesh and material).

Photoreal pass (job 451, Dec 13): edits r3_campus.py in place (prefix cmpx_, folder City/Ring3/Campus).
No footprint, door, plinth or claim moved: every building stands where it stood, so r3_campus_life.py still
dresses round it. What changed: deeper window mullions/sills/heads (win_band), parapet cap courses, HVAC lid
plates, canopy downlight dots, brass entry lanterns on the lecture/library/theatre fronts, centre handrails on
wide steps, under-marquee bulbs plus an explicit claim for the theatre marquee overhang, the library roof
shrunk inside the glass (its edge was coplanar with the glass skin and flickered), the pond water lifted off
its basin, reading-room glass mullions/head/sill, dorm balcony side glass, beer-garden bar foot rail, back-bar shelves with bottles, table edge bands and pier
menu boards, garage screen posts and deck edge glow, a brass trim ring on the quad disc, and sign light bars. No
new PointLights; night glow reads through emissive materials. No browns added, no people, no real brands.

Run in the live editor (PC session only, after job 190 ring3_roads):
    py "Scripts/r3_campus.py"
Log: r3_campus.txt next to this script.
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

P = "cmpx_"
FOLDER = "City/Ring3/Campus"
THEME = "campus"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone"],
    "stone_trim": ["/Game/City/Plazas/M_PLZ_White"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "marble": ["/Game/City/Plazas/M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "window_lit": [SF + "MI_SF_Panel_upper"],
    "window_dim": [SF + "MI_SF_DimCurtain"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass"],
    "glass": [SF + "MI_SF_Glass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "int_lobby": [SF + "MI_SF_IntCream"],
    "int_library": [SF + "MI_SF_Panel_upper_dining"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "aviation": ["/Game/City/Rooftops/M_Roof_RedLight"],
    "mullion": [SF + "MI_SF_BlackMetal"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_Black"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave"],
    "pavers_band": [LX + "M_Lifex_PaverBand"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "MI_Lifex_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BenchWood"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "chair": [LX + "M_Lifex_Black"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
}

# Invented names only (never a real business or school). Signs take them in order, per run.
NAMES = {
    "lecture": ["Meridian Hall", "Alder Auditorium", "Kestrel Lecture Theatre", "Hollis Hall", "Quenby Science Hall"],
    "library": ["The Vellum Library", "Hollis Library", "The Lantern Library", "Merrow Reading House"],
    "theater": ["The Marrow Theatre", "The Gilded Stage", "Kestrel Playhouse", "The Lantern Theatre"],
    "beer": ["The Copper Yard", "The Alder Garten", "The Gilded Hop", "The Brass Tap"],
    "dorm": ["Alder House", "Merrow Hall", "Sable Court", "Quenby Lodge", "Hesketh House", "Ivesby Hall"],
    "quad": ["The Great Quad", "Kestrel Green", "Merrow Quad", "The Long Lawn"],
    "park": ["The Grove", "Alder Park", "The Dell"],
    "parking": ["West Gate Garage", "Campus Garage"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly",
              "Albrecht", "Brisenden", "Calvane", "Delacourt", "Emberly", "Fenmore", "Gilroyd", "Hesketh", "Ilsley",
              "Kestrel", "Lavalliere", "Mordaunt", "Orrin", "Pemberton-Hale", "Rathmore", "Sinclaire", "Trevane"]
NAME_PATTERNS = {
    "lecture": ["{s} Hall", "The {s} Auditorium"],
    "library": ["The {s} Library", "{s} Reading House"],
    "theater": ["The {s} Theatre", "{s} Playhouse"],
    "beer": ["The {s} Yard", "The {s} Garten"],
    "dorm": ["{s} House", "{s} Hall", "{s} Court"],
    "quad": ["{s} Quad", "{s} Green"],
    "park": ["The {s} Grove", "{s} Park"],
    "parking": ["{s} Garage"],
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
PAVE_KEEP = 3.0        # the perimeter walk's outer edge stays this far inside the block line

HALF = 3000.0                       # half the 60 m buildable square (90 m block less EDGE_KEEP each side)
LINE = HALF + OP.EDGE_KEEP          # the block line, 4500 from the block centre
PAVE = LINE - PAVE_KEEP             # the walk's outer edge, 4497
WALK_W = 300.0                     # the perimeter walk width
WALK_IN = PAVE - WALK_W            # its inner edge
BAND_IN = 2600.0                   # the lawn band's inner edge: the core compositions live inside this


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
    if width >= 900.0:                         # stepped handrails that follow the flight down
        for ox in (-width / 4.0, width / 4.0):
            for t in range(n):
                ly = edge + sgn * (34.0 * t + 17.0)
                f.box("step_rail_post", "black", lx + ox, ly, gz - s["base"] - 30.0, -rise * (t + 1) + 103.0,
                      6.0, 6.0)
                if t < n - 1:
                    f.box("step_rail", "black", lx + ox, ly + sgn * 17.0, -rise * (t + 2) + 95.0,
                          -rise * (t + 1) + 103.0, 6.0, 40.0)
    clear.claim(x0, x1, y0, y1, gz - 30.0, s["base"])
    bump("step flights")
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


# ------------------------------------------------------------------ paving and lawns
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
            zj = ((i * 7 + j * 13) % 5) * 0.12      # a hair of height difference so edge overlaps never flicker
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def ground_slab(b, clear, f, mk, x0, x1, y0, y1, thick=20.0, lift=0.0):
    """One slab over a local rectangle, tilted to the ground under it. Returns its top z, or None (skipped)."""
    w, d = x1 - x0, y1 - y0
    if w < 50.0 or d < 50.0:
        return None
    nx, ny = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    pts = []
    for ox, oy in ((-w / 2.0, -d / 2.0), (w / 2.0, -d / 2.0), (-w / 2.0, d / 2.0), (w / 2.0, d / 2.0), (0.0, 0.0)):
        z = clear.ground(*f.world(nx + ox, ny + oy))
        if z is None:
            return None
        pts.append(z)
    if max(pts) - min(pts) > 160.0:
        return None
    z = pts[4]
    pitch = math.degrees(math.atan2(((pts[1] - pts[0]) + (pts[3] - pts[2])) / 2.0, w))
    roll = -math.degrees(math.atan2(((pts[2] - pts[0]) + (pts[3] - pts[1])) / 2.0, d))
    wx, wy = f.world(nx, ny)
    bx0, bx1, by0, by1 = rect_bounds(wx, wy, w, d, f.yaw)
    if clear.blocked_by(bx0, bx1, by0, by1, z - 10.0, z + thick + lift, margin=0.0):
        return None
    b.box(f"slab_{mk}", mk, wx, wy, z - thick / 2.0 + lift, w + 2.0, d + 2.0, thick, f.yaw, pitch, roll)
    return z


def lawn_bed(b, clear, f, x0, x1, y0, y1):
    """A lawn panel with a thin stone kerb round it, each piece following the ground. True when the lawn went in."""
    z = ground_slab(b, clear, f, "lawn", x0, x1, y0, y1, thick=22.0)
    if z is None:
        log(f"skip lawn {x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}: no ground, too steep or blocked")
        return False
    for ax0, ax1, ay0, ay1 in ((x0 - 22.0, x1 + 22.0, y0 - 22.0, y0), (x0 - 22.0, x1 + 22.0, y1, y1 + 22.0),
                              (x0 - 22.0, x0, y0, y1), (x1, x1 + 22.0, y0, y1)):
        ground_slab(b, clear, f, "plinth_cap", ax0, ax1, ay0, ay1, thick=16.0, lift=2.0)
    bump("lawns")
    return True


# ------------------------------------------------------------------ small parts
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


def litter_bin(f, lx, ly, z0):
    """A slim dark litter bin on a small base."""
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 92.0, 19.0)
    f.cyl("bin_rim", "black", lx, ly, z0 + 92.0, z0 + 98.0, 21.0)
    f.box("bin_slot", "black", lx, ly, z0 + 98.0, z0 + 103.0, 16.0, 8.0)
    bump("bins")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a lantern with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def fountain(f, lx, ly, z0, r=380.0):
    """A stone fountain: a round basin with water, a two-tier stem and bowls, falling water and a jet."""
    f.cyl("fnt_base", "plinth", lx, ly, z0 - 10.0, z0 + 30.0, r)
    f.cyl("fnt_rim", "marble", lx, ly, z0 + 30.0, z0 + 55.0, r)
    f.cyl("fnt_water", "water", lx, ly, z0 + 40.0, z0 + 48.0, r - 36.0)
    f.cyl("fnt_stem", "marble", lx, ly, z0 + 48.0, z0 + 190.0, 60.0)
    f.cyl("fnt_bowl", "marble", lx, ly, z0 + 180.0, z0 + 200.0, 150.0)
    f.cyl("fnt_water2", "water", lx, ly, z0 + 198.0, z0 + 203.0, 136.0)
    f.cyl("fnt_stem2", "marble", lx, ly, z0 + 200.0, z0 + 290.0, 26.0)
    f.ell("fnt_finial", "marble", lx, ly, z0 + 310.0, 20.0, 20.0, 28.0)
    f.cyl("fnt_jet", "jet", lx, ly, z0 + 320.0, z0 + 430.0, 4.0)
    for k in range(8):
        a = k * 45.0
        x, y = rel(lx, ly, a, r - 30.0, 0.0)
        f.boxc("fnt_fall", "jet", x, y, z0 + 44.0, 4.0, 22.0, 6.0, yaw=a)
    bump("fountains")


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
        if z is None:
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


def bike_rack(f, lx, ly, z0, yaw, n=4):
    """A row of steel bike hoops on a small base, at a local spot on ground z0."""
    bf = f.sub(lx, ly, yaw, z0)
    for i in range(n):
        u = (i - (n - 1) / 2.0) * 110.0
        bf.cyl("bike_leg", "steel", -28.0, u, -2.0, 74.0, 3.5)
        bf.cyl("bike_leg", "steel", 28.0, u, -2.0, 74.0, 3.5)
        bf.rod("bike_bar", "steel", 0.0, u, 74.0, 56.0, 3.5, pitch=90.0)
    bump("bike racks")


# ------------------------------------------------------------------ facade kit
def win_band(ff, rng, u0, u1, z0, z1, bay=180.0, mull="mullion", lit=0.35, sill=True, head=True):
    """A ribbon window between u0..u1 on a facade frame: panes per bay, shared mullions, a stone sill and head."""
    n = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / n
    for i in range(n):
        u = u0 + bw * (i + 0.5)
        r = rng.random()
        mk = "window_lit" if r < lit else ("window_dim" if r < lit + 0.3 else "window_dark")
        ff.box("win_pane", mk, 1.2, u, z0, z1, 2.0, bw - 10.0)
    for k in range(n + 1):
        ff.box("win_mull", mull, 3.5, u0 + bw * k, z0, z1, 6.0, 6.0)
    if sill:
        ff.box("win_sill", "stone_trim", 6.0, (u0 + u1) / 2.0, z0 - 10.0, z0, 16.0, u1 - u0 + 14.0)
    if head:
        ff.box("win_head", "stone_trim", 6.0, (u0 + u1) / 2.0, z1, z1 + 10.0, 16.0, u1 - u0 + 14.0)


def louver_band(ff, u0, u1, z0, z1, n=0):
    """A dark louvered vent band (fly towers, plant rooms): a back panel with slats in front of it."""
    ff.box("louver_back", "black", 0.0, (u0 + u1) / 2.0, z0, z1, 2.0, u1 - u0)
    n = n or max(2, int((z1 - z0) / 18.0))
    for k in range(n):
        z = z0 + (z1 - z0) * (k + 0.5) / n
        ff.box("louver_slat", "grille", 2.5, (u0 + u1) / 2.0, z - 3.0, z + 3.0, 3.0, u1 - u0 - 8.0)


def parapet(f, w, d, z, h=60.0, mk="stone_trim"):
    """A parapet ring on a w (x) by d (y) roof at z: two full-width strips and two that butt between them, with
    a proud cap course on top."""
    for sx in (-1.0, 1.0):
        f.box("parapet", mk, sx * (w / 2.0 - 10.0), 0.0, z, z + h, 20.0, d + 20.0)
    for sy in (-1.0, 1.0):
        f.box("parapet", mk, 0.0, sy * (d / 2.0 - 10.0), z, z + h, w - 20.0, 20.0)
    for sx in (-1.0, 1.0):
        f.box("parapet_cap", mk, sx * (w / 2.0 - 10.0), 0.0, z + h, z + h + 7.0, 28.0, d + 28.0)
    for sy in (-1.0, 1.0):
        f.box("parapet_cap", mk, 0.0, sy * (d / 2.0 - 10.0), z + h, z + h + 7.0, w - 28.0, 28.0)


def roof_plant(f, rng, w, d, z, n=3):
    """Rooftop plant behind the parapet: HVAC boxes on curbs, a louvred screen and a few pipes."""
    f.box("plant_curb", "concrete", 0.0, 0.0, z, z + 12.0, w * 0.5, d * 0.4)
    for i in range(n):
        lx = rng.uniform(-w * 0.2, w * 0.2)
        ly = rng.uniform(-d * 0.16, d * 0.16)
        sx, sy, sz = rng.uniform(120.0, 220.0), rng.uniform(90.0, 160.0), rng.uniform(60.0, 110.0)
        f.box("hvac", "steel", lx, ly, z + 12.0, z + 12.0 + sz, sx, sy)
        f.box("hvac_lid", "roof_metal", lx, ly, z + 12.0 + sz, z + 16.0 + sz, sx + 10.0, sy + 10.0)
        f.box("hvac_grille", "grille", lx, ly + sy / 2.0, z + 22.0, z + 12.0 + sz - 8.0, sx - 20.0, 3.0)
    for k in range(2):
        f.cyl("roof_pipe", "steel", -w * 0.3 + k * 60.0, d * 0.25, z, z + 70.0, 6.0)
    bump("roof plant")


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
    n = max(1, int(round(width / 300.0)))
    for i in range(n):
        u = -width / 2.0 + width * (i + 0.5) / n
        cf.box("canopy_downlight", soffit, u, -depth / 2.0, z - 4.0, z - 1.5, 14.0, 14.0)


def entry_lantern(ff, u, zc):
    """One brass wall lantern with warm glass on a facade face, centred at (u, zc). No light actor: the glass
    reads lit at night through its emissive material."""
    ff.box("entry_lantern_back", "dark_metal", 1.5, u, zc - 26.0, zc + 26.0, 3.0, 20.0)
    ff.box("entry_lantern_glass", "lantern", 4.5, u, zc - 20.0, zc + 20.0, 5.0, 14.0)
    ff.box("entry_lantern_cap", "dark_metal", 4.5, u, zc + 20.0, zc + 26.0, 7.0, 18.0)
    ff.box("entry_lantern_base", "dark_metal", 4.5, u, zc - 26.0, zc - 20.0, 7.0, 18.0)


def glass_doors(ff, u, z0, z1, w=220.0, mk="glass", frame="brass"):
    """A pair of glass doors with a metal frame, a centre stile and two pull handles. They sit just in front of a
    glass wall (x 4.5-6.5), so their leaves never share space with the wall's glass."""
    for s in (-1.0, 1.0):
        ff.box("door_frame", frame, 7.5, u + s * (w / 2.0 + 3.0), z0, z1, 5.0, 6.0)
        ff.box("door_glass", mk, 5.0, u + s * w / 4.0, z0 + 6.0, z1 - 8.0, 2.0, w / 2.0 - 8.0)
        ff.box("door_handle", frame, 9.0, u + s * 14.0, z0 + 90.0, z0 + 130.0, 3.0, 5.0)
    ff.box("door_head", frame, 7.5, u, z1, z1 + 8.0, 5.0, w + 12.0)
    ff.box("door_stile", frame, 7.5, u, z0, z1 - 8.0, 5.0, 5.0)


# ================================================================== campus buildings
def lecture_hall(b, clear, rng, f0, name):
    """A stone and glass lecture hall: a colonnade portico with a name fascia, a lit double-height lobby, a curved
    glass drum on the roof, tall side windows, roof plant and steps down to the forecourt."""
    W, D, H = 3000.0, 2800.0, 1500.0
    s = find_lot(clear, [(0.0, 0.0)], D + 1000.0, W, H + 280.0, f0.yaw, f"lecture hall {name}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("lec_body", "stone_white", 0.0, 0.0, 800.0, H, D, W)
    for sy in (-1.0, 1.0):
        f.box("lec_base", "plinth", 0.0, sy * (W / 2.0 + 6.0), 0.0, 90.0, D + 24.0, 24.0)
    f.box("lec_base", "plinth", -D / 2.0 - 6.0, 0.0, 0.0, 90.0, 24.0, W + 24.0)
    f.box("lec_band", "stone_trim", 0.0, 0.0, H - 60.0, H, D + 16.0, W + 16.0)
    lw = W - 900.0
    f.box("lec_pier", "stone_white", 1250.0, 1275.0, 0.0, 800.0, 300.0, 450.0)
    f.box("lec_pier", "stone_white", 1250.0, -1275.0, 0.0, 800.0, 300.0, 450.0)
    f.box("lec_back", "stone_white", -150.0, 0.0, 0.0, 800.0, 2500.0, W)
    ff = f.sub(D / 2.0, 0.0, 0.0)
    ff.box("lec_glass", "shop_glass", 2.0, 0.0, 0.0, 780.0, 3.0, lw)
    ff.box("lec_lobby", "int_lobby", -298.0, 0.0, 0.0, 760.0, 4.0, lw)
    ff.box("lec_floor", "interior_floor", -150.0, 0.0, -2.0, 2.0, 300.0, lw)
    ff.box("lec_ceiling", "soffit_glow", -150.0, 0.0, 748.0, 754.0, 300.0, lw)
    ff.box("lec_lintel", "stone_white", -150.0, 0.0, 780.0, 800.0, 300.0, lw)
    for k in range(7):
        ff.box("lec_mull", "mullion", 4.0, -lw / 2.0 + lw * k / 6.0, 0.0, 780.0, 4.0, 10.0)
    ff.box("lec_transom", "mullion", 4.0, 0.0, 386.0, 394.0, 4.0, lw)
    glass_doors(ff, 0.0, 0.0, 760.0, w=260.0)
    for s in (-1.0, 1.0):                        # lanterns on the portico pier faces
        entry_lantern(f.sub(D / 2.0 - 100.0, s * 1275.0, 0.0), 0.0, 420.0)
    for k in range(6):
        u = -1250.0 + k * 500.0
        f.cyl("lec_col", "marble", D / 2.0 + 360.0, u, 0.0, 1000.0, 38.0)
        f.cyl("lec_col_base", "plinth_cap", D / 2.0 + 360.0, u, 0.0, 44.0, 52.0)
        f.cyl("lec_col_cap", "plinth_cap", D / 2.0 + 360.0, u, 956.0, 1000.0, 48.0)
    f.box("lec_entab", "stone_trim", D / 2.0 + 120.0, 0.0, 1000.0, 1120.0, 520.0, 2900.0)
    f.box("lec_canopy", "stone_white", D / 2.0 + 260.0, 0.0, 1120.0, 1160.0, 760.0, 3000.0)
    for k in range(5):
        f.box("lec_canopy_downlight", "soffit_glow", D / 2.0 + 260.0, -1200.0 + k * 600.0, 1114.0, 1119.0, 16.0,
              16.0)
    f.box("lec_fascia", "black_marble", D / 2.0 + 505.0, 0.0, 1030.0, 1120.0, 30.0, 2760.0)
    f.text("lec_name", name, D / 2.0 + 525.0, 0.0, 1075.0, 26.0, (240, 232, 214))
    # the curved lecture theatre drum on the roof
    dcx, dcy = -D / 2.0 + 950.0, 0.0
    f.cyl("lec_drum_base", "stone_light", dcx, dcy, H, H + 60.0, 850.0)
    f.cyl("lec_drum_glass", "window_lit", dcx, dcy, H + 60.0, H + 200.0, 840.0)
    for k in range(12):
        a = k * 30.0
        x, y = rel(dcx, dcy, a, 842.0, 0.0)
        f.boxc("lec_drum_mull", "mullion", x, y, H + 130.0, 6.0, 10.0, 140.0, yaw=a)
    f.cyl("lec_drum_cap", "stone_trim", dcx, dcy, H + 200.0, H + 260.0, 870.0)
    # side and back windows
    for side_yaw in (90.0, -90.0):
        sf = f.sub(0.0, W / 2.0 if side_yaw > 0 else -W / 2.0, side_yaw)
        for k in range(4):
            u = -980.0 + k * 650.0
            win_band(sf, rng, u - 240.0, u + 240.0, 320.0, 1060.0, bay=240.0, lit=0.3)
    bf = f.sub(-D / 2.0, 0.0, 180.0)
    for k in range(5):
        win_band(bf, rng, -1200.0 + k * 600.0 - 180.0, -1200.0 + k * 600.0 + 180.0, 320.0, 1060.0, bay=180.0)
    parapet(f, D, W, H)
    hp = f.sub(700.0, 0.0)
    roof_plant(hp, rng, 1000.0, W * 0.6, H + 60.0)
    f.light("lec_light", 900.0, 0.0, 900.0, 300.0, 900.0, (255, 224, 180))
    claim_site(clear, s, 20.0)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 1400.0,
               what=f"lecture steps {name}")
    log(f"  lecture hall {name}: {H:.0f} cm, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s


def library(b, clear, rng, f0, name):
    """A glass library: a stone base, four glass faces with stone fins, warm floor bands, a projecting reading
    room, a roof terrace, a canopied entrance and a name sign."""
    W, D, H = 3200.0, 2800.0, 2000.0
    s = find_lot(clear, [(0.0, 0.0)], D + 500.0, W, H + 260.0, f0.yaw, f"library {name}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # the stone base, carved for a 250 deep entrance hall
    f.box("lib_base", "stone_white", -125.0, 0.0, 0.0, 720.0, D - 250.0, W)
    for sy in (-1.0, 1.0):
        f.box("lib_base", "stone_white", D / 2.0 - 125.0, sy * (W / 2.0 + 170.0) / 2.0, 0.0, 720.0, 250.0,
              W / 2.0 - 170.0)
    f.box("lib_base_lintel", "stone_white", D / 2.0 - 125.0, 0.0, 640.0, 720.0, 250.0, 340.0)
    f.box("lib_base_band", "stone_trim", 0.0, 0.0, 720.0, 760.0, D + 24.0, W + 24.0)
    GW, GD = W - 320.0, D - 320.0
    f.box("lib_core", "concrete", 0.0, 0.0, 760.0, H - 160.0, GD - 160.0, GW - 160.0)
    for sx in (-1.0, 1.0):                                          # glass skin on all four faces
        f.box("lib_glass", "glass", sx * GD / 2.0, 0.0, 760.0, H - 160.0, 3.0, GW)
        f.box("lib_band", "soffit_glow", sx * (GD / 2.0 - 6.0), 0.0, 800.0, 820.0, 8.0, GW - 120.0)
    for sy in (-1.0, 1.0):
        f.box("lib_glass", "glass", 0.0, sy * GW / 2.0, 760.0, H - 160.0, GD, 3.0)
        f.box("lib_band", "soffit_glow", 0.0, sy * (GW / 2.0 - 6.0), 800.0, 820.0, GD - 120.0, 8.0)
    for k in range(4):                                              # the lit floor bands read through the glass
        z = 900.0 + k * 260.0
        for sx in (-1.0, 1.0):
            f.box("lib_shelf", "int_library", sx * (GD / 2.0 - 40.0), 0.0, z, z + 90.0, 10.0, GW - 240.0)
        for sy in (-1.0, 1.0):
            f.box("lib_shelf", "int_library", 0.0, sy * (GW / 2.0 - 40.0), z, z + 90.0, GD - 240.0, 10.0)
    for k in range(9):                                              # vertical stone fins
        u = -GD / 2.0 + GD * k / 8.0
        for sy in (-1.0, 1.0):
            f.box("lib_fin", "stone_trim", u, sy * GW / 2.0, 760.0, H - 160.0, 26.0, 14.0)
    for k in range(1, 8):
        u = -GW / 2.0 + GW * k / 8.0
        for sx in (-1.0, 1.0):
            f.box("lib_fin", "stone_trim", sx * GD / 2.0, u, 760.0, H - 160.0, 14.0, 26.0)
    # projecting reading room on the front, within the base's face
    rf = f.sub(D / 2.0, -750.0, 0.0)
    rf.box("lib_read_floor", "stone_trim", -250.0, 0.0, 1060.0, 1100.0, 500.0, 1000.0)
    rf.box("lib_read_glass", "glass", 0.0, 0.0, 1100.0, 1560.0, 3.0, 960.0)
    for k in range(7):
        rf.box("lib_read_mull", "mullion", 2.0, -480.0 + k * 160.0, 1100.0, 1560.0, 5.0, 8.0)
    rf.box("lib_read_head", "stone_trim", -2.0, 0.0, 1560.0, 1572.0, 9.0, 990.0)
    rf.box("lib_read_sill", "stone_trim", -2.0, 0.0, 1088.0, 1100.0, 9.0, 990.0)
    rf.box("lib_read_side", "glass", -250.0, 480.0, 1100.0, 1560.0, 500.0, 3.0)
    rf.box("lib_read_side", "glass", -250.0, -480.0, 1100.0, 1560.0, 500.0, 3.0)
    rf.box("lib_read_glow", "soffit_glow", -250.0, 0.0, 1096.0, 1100.0, 480.0, 920.0)
    rf.box("lib_read_roof", "stone_trim", -270.0, 0.0, 1560.0, 1600.0, 520.0, 1040.0)
    ff = f.sub(D / 2.0, 0.0, 0.0)
    glass_doors(ff, 0.0, 0.0, 640.0, w=280.0)
    entry_lantern(ff, 600.0, 450.0)
    entry_lantern(ff, -600.0, 450.0)
    ff.box("lib_door_glow", "int_lobby", -170.0, 0.0, 0.0, 640.0, 4.0, 320.0)
    canopy(ff, 0.0, 0.0, 660.0, 300.0, 900.0, posts=True, edge="brass", yaw=90.0)
    f.light("lib_light", D / 2.0 + 150.0, 0.0, 550.0, 320.0, 900.0, (255, 226, 184))
    ff.text("lib_name", name, 12.0, 900.0, 500.0, 17.0, (245, 238, 220))
    parapet(f, GD, GW, H - 160.0)
    f.box("lib_roof", "concrete", 0.0, 0.0, H - 170.0, H - 160.0, GD - 24.0, GW - 24.0)
    for k in range(4):                                              # roof terrace planters and benches
        x, y = rel(0.0, 0.0, k * 90.0 + 45.0, GD / 2.0 - 350.0, 0.0)
        f.box("lib_terrace_planter", "planter", x, y, H - 160.0, H - 90.0, 160.0, 160.0)
        f.ell("lib_terrace_shrub", "box_leaf", x, y, H - 40.0, 60.0, 60.0, 45.0)
    roof_plant(f, rng, GD * 0.5, GW * 0.5, H - 160.0, n=2)
    claim_site(clear, s, 20.0)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 900.0, what=f"library steps {name}")
    log(f"  library {name}: {H:.0f} cm, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s


def student_theater(b, clear, rng, f0, name):
    """A student theatre: a stone hall with a fly tower, a lit glass lobby, a bulb-lit marquee with the name,
    poster frames, brass doors and roof plant."""
    W, D = 3600.0, 3200.0
    H, TH = 1250.0, 2300.0
    s = find_lot(clear, [(0.0, 0.0)], D, W, TH + 200.0, f0.yaw, f"student theatre {name}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("thr_hall", "stone_white", 700.0, 0.0, 820.0, H, 1800.0, W)
    f.box("thr_hall_back", "stone_white", 550.0, 0.0, 0.0, 820.0, 1500.0, W)
    for sy in (-1.0, 1.0):
        f.box("thr_pier", "stone_white", 1450.0, sy * 1550.0, 0.0, 820.0, 300.0, 500.0)
    f.box("thr_base", "plinth", 700.0, 0.0, 0.0, 80.0, 1820.0, W + 20.0)
    f.box("thr_tower", "concrete", -D / 2.0 + 700.0, 0.0, 0.0, TH, 1400.0, W - 500.0)
    f.box("thr_tower_band", "stone_trim", -D / 2.0 + 700.0, 0.0, TH - 60.0, TH, 1440.0, W - 460.0)
    tf = f.sub(-D / 2.0 + 700.0, W / 2.0 - 250.0, 90.0)
    louver_band(tf, -500.0, 500.0, TH - 520.0, TH - 120.0)
    tf = f.sub(-D / 2.0 + 700.0, -W / 2.0 + 250.0, -90.0)
    louver_band(tf, -500.0, 500.0, TH - 520.0, TH - 120.0)
    ff = f.sub(D / 2.0, 0.0, 0.0)
    lw = W - 1000.0
    ff.box("thr_glass", "shop_glass", 2.0, 0.0, 0.0, 800.0, 3.0, lw)
    ff.box("thr_lobby", "int_lobby", -298.0, 0.0, 0.0, 790.0, 6.0, lw)
    ff.box("thr_floor", "interior_floor", -150.0, 0.0, -2.0, 2.0, 300.0, lw)
    ff.box("thr_ceiling", "soffit_glow", -150.0, 0.0, 784.0, 790.0, 300.0, lw)
    ff.box("thr_lintel", "stone_white", -150.0, 0.0, 800.0, 820.0, 300.0, lw)
    for k in range(8):
        ff.box("thr_mull", "mullion", 4.0, -lw / 2.0 + lw * k / 7.0, 0.0, 800.0, 4.0, 10.0)
    glass_doors(ff, -lw / 2.0 + 300.0, 0.0, 800.0, w=240.0)
    glass_doors(ff, lw / 2.0 - 300.0, 0.0, 800.0, w=240.0)
    for k in (-1.0, 1.0):                                            # poster frames
        ff.box("thr_poster_frame", "black", 8.0, k * 1150.0, 170.0, 720.0, 4.0, 330.0)
        ff.box("thr_poster", "crown_glow", 11.0, k * 1150.0, 190.0, 700.0, 3.0, 300.0)
    ff.box("thr_marquee", "black_marble", 180.0, 0.0, 870.0, 930.0, 360.0, 2900.0)
    ff.box("thr_marquee_soffit", "soffit_glow", 180.0, 0.0, 858.0, 870.0, 330.0, 2840.0)
    ff.box("thr_fascia", "black_marble", 370.0, 0.0, 930.0, 1010.0, 20.0, 2900.0)
    ff.text("thr_name", name, 384.0, 0.0, 970.0, 22.0, (255, 236, 200))
    for k in range(15):
        ff.ell("thr_bulb", "bulb_warm", 362.0, -1400.0 + k * 200.0, 925.0, 8.0, 8.0, 8.0)
    for k in range(14):
        ff.ell("thr_bulb_under", "bulb_warm", 180.0, -1300.0 + k * 200.0, 850.0, 7.0, 7.0, 7.0)
    entry_lantern(ff, 1550.0, 420.0)
    entry_lantern(ff, -1550.0, 420.0)
    f.light("thr_light", D / 2.0 + 250.0, 0.0, 700.0, 380.0, 1000.0, (255, 222, 176))
    # the hall roof's parapet round its free edge, and the fly tower's own
    f.box("thr_parapet", "stone_trim", D / 2.0 - 10.0, 0.0, H, H + 50.0, 20.0, W + 20.0)
    for sy in (-1.0, 1.0):
        f.box("thr_parapet", "stone_trim", 690.0, sy * (W / 2.0 - 10.0), H, H + 50.0, 1780.0, 20.0)
    tt = f.sub(-D / 2.0 + 700.0, 0.0)
    parapet(tt, 1400.0, W - 500.0, TH, h=50.0)
    tt.box("thr_tower_roof", "roof_dark", 0.0, 0.0, TH - 8.0, TH, 1360.0, W - 560.0)
    tt.cyl("thr_beacon_mast", "steel", 0.0, 0.0, TH + 50.0, TH + 190.0, 3.0)
    tt.ell("thr_beacon", "aviation", 0.0, 0.0, TH + 196.0, 9.0, 9.0, 9.0)
    f.box("thr_roof", "concrete", 700.0, 0.0, H - 10.0, H, 1800.0, W)
    hf = f.sub(700.0, 0.0)
    roof_plant(hf, rng, 1400.0, W * 0.4, H, n=2)
    claim_site(clear, s, 20.0)
    mx0, my0 = rel(s["cx"], s["cy"], s["yaw"], D / 2.0 - 10.0, -1450.0)   # the marquee cantilevers past the
    mx1, my1 = rel(s["cx"], s["cy"], s["yaw"], D / 2.0 + 390.0, 1450.0)   # site box: claim its strip too
    clear.claim(min(mx0, mx1), max(mx0, mx1), min(my0, my1), max(my0, my1), s["base"] + 840.0, s["base"] + 1030.0)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 1200.0, what=f"theatre steps {name}")
    log(f"  theatre {name}: hall {H:.0f}, tower {TH:.0f} cm, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


def dorm_wing(f, rng, lx, ly, w, d, floors, faces, balconies=False, entrance=False):
    """One dorm wing on the courtyard plinth: a stone base, floor bands, lit window rows on the given faces and
    (optionally) a balcony row and a glass entrance. w is along x, d along y."""
    H = 120.0 + floors * 330.0
    f.box("dorm_body", "stone_white", lx, ly, 0.0, H, w, d)
    f.box("dorm_base", "stone", lx, ly, 0.0, 100.0, w + 12.0, d + 12.0)
    for k in range(1, floors + 1):
        z = 100.0 + (k - 1) * 330.0
        f.box("dorm_band", "stone_trim", lx, ly, z, z + 10.0, w + 8.0, d + 8.0)
    f.box("dorm_cornice", "stone_trim", lx, ly, H - 30.0, H, w + 20.0, d + 20.0)
    for face in faces:
        if face == "front":
            ff = f.sub(lx + w / 2.0, ly, 0.0)
            length = d
        elif face == "back":
            ff = f.sub(lx - w / 2.0, ly, 180.0)
            length = d
        elif face == "left":
            ff = f.sub(lx, ly + d / 2.0, 90.0)
            length = w
        else:
            ff = f.sub(lx, ly - d / 2.0, -90.0)
            length = w
        for k in range(floors):
            z0 = 130.0 + k * 330.0
            win_band(ff, rng, -length / 2.0 + 60.0, length / 2.0 - 60.0, z0, z0 + 170.0, bay=170.0, lit=0.42)
            if balconies and k and face == "front":
                for m in range(max(1, int(length // 340.0))):
                    u = -length / 2.0 + 170.0 + m * 340.0
                    if abs(u) < length / 2.0 - 120.0:
                        ff.box("dorm_balc", "stone_trim", 50.0, u, z0 - 10.0, z0 + 2.0, 100.0, 240.0)
                        ff.box("dorm_balc_glass", "glass", 92.0, u, z0 + 2.0, z0 + 72.0, 3.0, 230.0)
                        for s in (-1.0, 1.0):
                            ff.box("dorm_balc_side", "glass", 50.0, u + s * 117.0, z0 + 2.0, z0 + 72.0, 96.0, 3.0)
                        ff.box("dorm_balc_rail", "black", 94.0, u, z0 + 72.0, z0 + 76.0, 5.0, 234.0)
    if entrance:
        ef = f.sub(lx + w / 2.0, ly, 0.0)
        ef.box("dorm_door_glass", "shop_glass", 3.0, 0.0, 0.0, 240.0, 3.0, 360.0)
        ef.box("dorm_door_frame", "mullion", 5.0, 0.0, 0.0, 244.0, 4.0, 6.0)
        ef.box("dorm_door_transom", "soffit_glow", 4.0, 0.0, 244.0, 254.0, 3.0, 360.0)
        canopy(ef, 0.0, 0.0, 260.0, 120.0, 460.0, posts=False, edge="steel", yaw=90.0)
    bump("dorm wings")


def dorm_block(b, clear, rng, f0, name):
    """A dorm block: a U of four-storey wings round a courtyard with a lawn, benches, bike racks and a glass entry."""
    W, D, H = 3600.0, 3400.0, 1400.0
    s = find_lot(clear, [(0.0, 0.0)], D, W, H + 200.0, f0.yaw, f"dorm block {name}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    f.box("dorm_court", "pavers", 0.0, 550.0, 0.0, 3.0, 1160.0, 2460.0)
    # wings: front (street), back, and the west side
    dorm_wing(f, rng, D / 2.0 - 550.0, 0.0, 1100.0, W, 4, ("front", "back"), balconies=True, entrance=True)
    dorm_wing(f, rng, -D / 2.0 + 550.0, 0.0, 1100.0, W, 4, ("front", "back"))
    dorm_wing(f, rng, 0.0, -W / 2.0 + 550.0, D - 2200.0, 1100.0, 4, ("front", "back"))
    # courtyard dressing on the plinth
    cf = f
    cf.box("court_lawn_edge", "plinth_cap", -150.0, 300.0, 3.0, 6.0, 900.0, 1100.0)
    cf.box("court_lawn", "lawn", -150.0, 300.0, 6.0, 8.0, 860.0, 1060.0)
    for k in range(3):
        x, y = rel(-150.0, 300.0, k * 110.0 + 30.0, 240.0, 0.0)
        tree(cf, rng, x, y, 8.0, rng.uniform(420.0, 520.0), grate=False)
    for k in range(2):
        bench(cf, 450.0, -500.0 + k * 900.0, 3.0, -90.0)
    bike_rack(cf, 250.0, 1450.0, 3.0, 0.0, n=5)
    bench(cf, -300.0, 1600.0, 3.0, 180.0)
    for k in range(3):
        lamp_post(cf, 480.0, -450.0 + k * 850.0, 3.0, h=380.0)
    f.text("dorm_name", name, D / 2.0 + 6.0, 0.0, 330.0, 18.0, (245, 238, 220))
    for k in range(4):
        f.box("dorm_plant", "steel", 1150.0 + (k % 2 - 0.5) * 500.0, (k // 2 - 0.5) * 1600.0, 1440.0, 1510.0,
              140.0, 110.0)
    claim_site(clear, s, 20.0)
    steps_down(f.sub(0.0, 0.0, -90.0), clear, dict(s, w=s["d"], d=s["w"]), 1.0, 500.0, what=f"dorm steps {name}")
    log(f"  dorm block {name}: 3 wings, courtyard, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s


def beer_garden(b, clear, rng, f0, name):
    """A walled beer garden: a glass bar pavilion, long stone-top tables with benches, festoon string lights on
    posts, hedges, trees and planters, all on the block's open ground."""
    n0 = b.count()
    cx, cy = f0.ox, f0.oy
    f = Frame(b, cx, cy, 0.0, f0.yaw)
    # terrace paving
    pave_strip(b, clear, f, -2400.0, 2400.0, -2400.0, 2400.0, mk="pavers", tile=300.0)
    # bar pavilion at the back
    pw, pd = 1800.0, 760.0
    px, py = -1300.0, 0.0
    pz = spot_ok(clear, f, px, py, pw / 2.0 + 60.0, pd / 2.0 + 60.0, 520.0, "beer pavilion")
    if pz is not None:
        pf = Frame(b, *f.world(px, py), pz, f.yaw)
        gw = pw - 420.0
        pf.box("beer_body", "stone_white", -120.0, 0.0, 0.0, 380.0, pw - 240.0, pd)
        for sy in (-1.0, 1.0):
            pf.box("beer_pier", "stone_white", pw / 2.0 - 150.0, sy * (gw / 2.0 + 105.0), 0.0, 380.0, 300.0, 210.0)
        pf.box("beer_lintel", "stone_white", pw / 2.0 - 150.0, 0.0, 330.0, 380.0, 300.0, gw)
        pf.box("beer_base", "plinth", 0.0, 0.0, 0.0, 40.0, pw + 16.0, pd + 16.0)
        ff = pf.sub(pw / 2.0, 0.0, 0.0)
        ff.box("beer_glass", "shop_glass", 2.0, 0.0, 60.0, 330.0, 3.0, gw)
        ff.box("beer_glow", "int_lobby", -235.0, 0.0, 60.0, 326.0, 4.0, gw)
        ff.box("beer_counter", "marble", -160.0, 0.0, 90.0, 110.0, 80.0, gw - 80.0)
        ff.box("beer_footrail", "brass", -113.0, 0.0, 28.0, 34.0, 6.0, gw - 120.0)
        for by in (-400.0, 0.0, 400.0):
            ff.box("beer_rail_bracket", "brass", -116.0, by, 28.0, 34.0, 8.0, 4.0)
        ff.box("beer_shelf", "marble", -226.0, 0.0, 150.0, 158.0, 24.0, gw - 160.0)
        ff.box("beer_shelf", "marble", -226.0, 0.0, 230.0, 238.0, 24.0, gw - 160.0)
        for k in range(12):
            ff.box("beer_bottle", "bulb_amber" if k % 2 else "glass", -226.0, -495.0 + k * 90.0, 158.0, 190.0,
                   10.0, 10.0)
        for s in (-1.0, 1.0):
            pf.box("beer_menu", "black", pw / 2.0 + 4.0, s * (gw / 2.0 + 105.0), 120.0, 260.0, 4.0, 160.0)
            pf.text("beer_menu_text", "TAP LIST", pw / 2.0 + 8.0, s * (gw / 2.0 + 105.0), 190.0, 11.0,
                    (255, 236, 200))
        for k in range(4):
            ff.box("beer_mull", "mullion", 4.0, -gw / 2.0 + gw * k / 3.0, 60.0, 330.0, 4.0, 8.0)
        pf.box("beer_roof", "roof_metal", 0.0, 0.0, 380.0, 404.0, pw + 120.0, pd + 120.0)
        pf.box("beer_fascia", "black_marble", pw / 2.0 + 10.0, 0.0, 330.0, 380.0, 20.0, pw - 200.0)
        pf.text("beer_name", name, pw / 2.0 + 25.0, 0.0, 355.0, 16.0, (255, 236, 200))
        pf.light("beer_light", 0.0, 0.0, 250.0, 350.0, 900.0, (255, 210, 160))
    # long tables
    for i in range(3):
        for j in range(2):
            lx, ly = 250.0 + j * 1100.0, -1500.0 + i * 1100.0
            z = spot_ok(clear, f, lx, ly, 260.0, 400.0, 90.0, "beer table")
            if z is None:
                continue
            tf = Frame(b, *f.world(lx, ly), z, f.yaw + 90.0)
            tf.box("beer_table_top", "table_top", 0.0, 0.0, 72.0, 78.0, 700.0, 140.0)
            tf.box("beer_table_edge", "steel", 0.0, 0.0, 64.0, 72.0, 706.0, 146.0)
            tf.box("beer_table_frame", "black", 0.0, 0.0, 0.0, 72.0, 620.0, 60.0)
            for s in (-1.0, 1.0):
                tf.box("beer_bench", "chair", 0.0, s * 120.0, 42.0, 48.0, 700.0, 38.0)
                tf.box("beer_bench_leg", "black", 0.0, s * 120.0, 0.0, 42.0, 620.0, 30.0)
    # festoon posts round the terrace and the spans between them
    tops = {}
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 2150.0, 0.0)
        tp = festoon_post(b, clear, f, x, y, h=430.0)
        if tp is not None:
            tops[k] = tp
    for k in range(8):
        if k in tops and (k + 1) % 8 in tops:
            festoon(b, *tops[k], *tops[(k + 1) % 8], sag=90.0)
    for k in range(4):
        if k * 2 in tops and (k * 2 + 2) % 8 in tops:
            festoon(b, *tops[k * 2], *tops[(k * 2 + 2) % 8], sag=140.0)
    # hedges and trees round the terrace
    for k in range(4):
        sf = Frame(b, cx, cy, 0.0, f.yaw + k * 90.0)
        hedge_line(b, clear, sf, -2500.0, 2600.0, -450.0, 2600.0)
        hedge_line(b, clear, sf, 450.0, 2600.0, 2500.0, 2600.0)
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, 2900.0, 0.0)
        z = spot_ok(clear, f, x, y, 140.0, 140.0, 1200.0, "beer garden tree")
        if z is not None:
            tree(Frame(b, *f.world(x, y), z, 0.0), rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1100.0),
                 leaf=rng.choice(("leaf", "leaf2")))
    for k in range(6):
        a = k * 60.0 + 10.0
        x, y = rel(0.0, 0.0, a, 1750.0, 0.0)
        z = spot_ok(clear, f, x, y, 100.0, 60.0, 260.0, "beer planter")
        if z is not None:
            planter_bed(Frame(b, *f.world(x, y), z, 0.0), rng, 0.0, 0.0, 0.0, 500.0, 70.0,
                        flowers=rng.choice(("flower_white", "flower_red")))
    log(f"  beer garden {name}: terrace, pavilion, 6 long tables, festoon lights")
    return b.count() > n0


def campus_garage(b, clear, rng, f0, name):
    """A small campus garage: three open decks behind metal screens, a stone stair core and a lit entry."""
    W, D, decks = 2600.0, 2200.0, 3
    lh = 320.0
    H = decks * lh + 160.0
    s = find_lot(clear, [(0.0, 0.0)], D, W, H, f0.yaw, f"garage {name}")
    if s is None:
        return None
    f = site_frame(b, s)
    plinth(f, s)
    for k in range(decks + 1):
        z = k * lh
        f.box("gar_slab", "concrete", 0.0, 0.0, z, z + 30.0, D, W)
        if k:
            for sx in (-1.0, 1.0):
                f.box("gar_screen", "grille", sx * (D / 2.0 - 4.0), 0.0, z + 30.0, z + 140.0, 8.0, W)
                f.box("gar_screen", "grille", 0.0, sx * (W / 2.0 - 4.0), z + 30.0, z + 140.0, D, 8.0)
                for i in range(-2, 3):
                    f.box("gar_post", "dark_metal", sx * (D / 2.0 - 4.0), i * 430.0, z + 30.0, z + 140.0, 12.0, 12.0)
                    f.box("gar_post", "dark_metal", i * 430.0, sx * (W / 2.0 - 4.0), z + 30.0, z + 140.0, 12.0, 12.0)
                f.box("gar_deck_glow", "soffit_glow", sx * (D / 2.0 + 1.0), 0.0, z + 118.0, z + 126.0, 6.0, W - 200.0)
                f.box("gar_deck_glow", "soffit_glow", 0.0, sx * (W / 2.0 + 1.0), z + 118.0, z + 126.0, D - 200.0, 6.0)
                f.box("gar_rail", "concrete", sx * (D / 2.0 - 10.0), 0.0, z + 140.0, z + 150.0, 20.0, W)
                f.box("gar_rail", "concrete", 0.0, sx * (W / 2.0 - 10.0), z + 140.0, z + 150.0, D, 20.0)
    for k in range(decks):
        z = k * lh + 30.0
        for i in range(4):
            for j in range(3):
                lx = -D / 2.0 + 250.0 + (D - 500.0) * i / 3.0
                ly = -W / 2.0 + 250.0 + (W - 500.0) * j / 2.0
                if abs(lx - 780.0) < 320.0 and abs(ly - 700.0) < 320.0:
                    continue
                f.box("gar_column", "concrete", lx, ly, z, (k + 1) * lh - 5.0, 50.0, 50.0)
        f.box("gar_light", "soffit_glow", 0.0, 0.0, (k + 1) * lh - 3.0, (k + 1) * lh, 40.0, W - 400.0)
    core = (D / 2.0 - 320.0, W / 2.0 - 400.0)
    f.box("gar_core", "stone_white", core[0], core[1], 0.0, 990.0, 520.0, 520.0)
    f.box("gar_core_glass", "window_lit", core[0] + 262.0, core[1], 40.0, 920.0, 2.0, 140.0)
    f.box("gar_entry", "black_marble", D / 2.0 + 6.0, -400.0, 0.0, 300.0, 10.0, 700.0)
    f.box("gar_entry_glow", "soffit_glow", D / 2.0 + 1.0, -400.0, 300.0, 312.0, 12.0, 660.0)
    f.text("gar_name", name, D / 2.0 + 14.0, -400.0, 250.0, 12.0, (245, 238, 220))
    f.box("gar_roof", "roof_metal", 0.0, 0.0, decks * lh + 30.0, decks * lh + 160.0, D - 100.0, W - 100.0)
    claim_site(clear, s, 20.0)
    log(f"  garage {name}: {decks} decks, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


# ------------------------------------------------------------------ open blocks
def campus_sign(b, clear, f, lx, ly, name):
    """A low stone wayfinding monolith with the place's name on its face, at the front entrance."""
    z = spot_ok(clear, f, lx, ly, 200.0, 60.0, 300.0, "campus sign")
    if z is None:
        return
    sf = Frame(b, *f.world(lx, ly), z, f.yaw)
    sf.box("sign_base", "plinth", 0.0, 0.0, -10.0, 30.0, 120.0, 340.0)
    sf.box("sign_stone", "stone_white", 0.0, 0.0, 30.0, 270.0, 80.0, 280.0)
    sf.box("sign_cap", "black_marble", 0.0, 0.0, 270.0, 282.0, 96.0, 300.0)
    sf.box("sign_light", "soffit_glow", 41.0, 0.0, 44.0, 50.0, 4.0, 240.0)
    sf.text("sign_text", name, 42.0, 0.0, 160.0, 12.0, (240, 232, 210))
    bump("campus signs")


def quad_plaza(b, clear, rng, f0, name, park=False):
    """The green quad (or a campus park): crossing paths, a round plaza with a fountain (a pond in the park), four
    kerbed lawns, an allee of trees, benches and lanterns."""
    n0 = b.count()
    f = Frame(b, f0.ox, f0.oy, 0.0, f0.yaw)
    walk_in = WALK_IN - 2.0
    # crossing paths, butted to the perimeter walk (the y path stops at the x path so they never overlap)
    pave_strip(b, clear, f, -walk_in, walk_in, -350.0, 350.0, mk="pavers_light", tile=280.0)
    pave_strip(b, clear, f, -350.0, 350.0, 350.0, walk_in, mk="pavers_light", tile=280.0)
    pave_strip(b, clear, f, -350.0, 350.0, -walk_in, -350.0, mk="pavers_light", tile=280.0)
    # central round plaza
    zc = clear.ground(*f.world(0.0, 0.0))
    zs = [clear.ground(*f.world(x, y)) for x, y in ((600, 0), (-600, 0), (0, 600), (0, -600))]
    if zc is not None and all(z is not None for z in zs) and max(zs + [zc]) - min(zs + [zc]) < 45.0:
        f.cyl("quad_trim", "brass", 0.0, 0.0, zc - 8.0, zc - 2.0, 638.0)
        f.cyl("quad_disc", "pavers_band", 0.0, 0.0, zc - 6.0, zc + 3.0, 620.0)
        if park:
            f.cyl("pond_basin", "plinth_cap", 0.0, 0.0, zc + 3.0, zc + 10.0, 470.0)
            f.cyl("pond_water", "water", 0.0, 0.0, zc + 11.0, zc + 12.5, 430.0)
        else:
            fountain(f, 0.0, 0.0, zc + 3.0, r=280.0)
            f.light("quad_light", 0.0, 0.0, 330.0, 380.0, 900.0, (230, 240, 255))
        for k in range(4):
            a = k * 90.0 + 45.0
            x, y = rel(0.0, 0.0, a, 800.0, 0.0)
            z = spot_ok(clear, f, x, y, 110.0, 110.0, 120.0, "quad bench")
            if z is not None:
                bench(Frame(b, *f.world(x, y), z, a), 0.0, 0.0, 0.0, 0.0)   # facing the centre
        for k in range(4):
            a = k * 90.0
            bx, by = rel(0.0, 0.0, a, 900.0, 0.0)
            x, y = rel(bx, by, a, 0.0, 400.0)                            # just off the path edge
            z = spot_ok(clear, f, x, y, 35.0, 35.0, 470.0, "quad lamp")
            if z is not None:
                lamp_post(Frame(b, *f.world(x, y), z, 0.0), 0.0, 0.0, 0.0)
    # four lawns in the quadrants
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            x0, x1 = sorted((qx * 380.0, qx * walk_in))
            y0, y1 = sorted((qy * 380.0, qy * walk_in))
            lawn_bed(b, clear, f, x0, x1, y0, y1)
    # allee along the paths
    for k in range(4):
        af = Frame(b, f.ox, f.oy, 0.0, f.yaw + k * 90.0)
        for d in range(1000, int(walk_in - 300), 900):
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, af, float(d), sgn * 480.0, 130.0, 130.0, 1250.0, "quad tree")
                if z is not None:
                    tree(Frame(b, *af.world(float(d), sgn * 480.0), z, af.yaw), rng, 0.0, 0.0, 0.0,
                         rng.uniform(900.0, 1200.0), leaf=rng.choice(("leaf", "leaf2")))
    # specimen trees and benches in the lawns
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            for i in range(2):
                lx = qx * rng.uniform(900.0, walk_in - 500.0)
                ly = qy * rng.uniform(900.0, walk_in - 500.0)
                z = spot_ok(clear, f, lx, ly, 150.0, 150.0, 1300.0, "quad specimen tree")
                if z is not None:
                    tree(Frame(b, *f.world(lx, ly), z, 0.0), rng, 0.0, 0.0, 0.0, rng.uniform(1000.0, 1350.0),
                         leaf=rng.choice(("leaf", "leaf2")), grate=False)
            z = spot_ok(clear, f, qx * 1500.0, qy * 1500.0, 110.0, 110.0, 120.0, "quad lawn bench")
            if z is not None:
                to_c = math.degrees(math.atan2(-qy, -qx))
                bench(Frame(b, *f.world(qx * 1500.0, qy * 1500.0), z, to_c - 180.0), 0.0, 0.0, 0.0, 0.0)
    n = b.count() - n0
    log(f"  {'park' if park else 'quad'} {name}: paths, plaza, four lawns, allee ({n} pieces)")
    return n > 0


def campus_park(b, clear, rng, f0, name):
    """A campus park: the quad's layout with a pond instead of the fountain and a denser grove."""
    return quad_plaza(b, clear, rng, f0, name, park=True)


# ------------------------------------------------------------------ the 15 m band
def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def perimeter_walk(b, clear, f0):
    """The pale stone walk round the block edge, each side covering the corner on its -x hand so the ring tiles
    exactly once."""
    for k in range(4):
        f = Frame(b, f0.ox, f0.oy, 0.0, f0.yaw + k * 90.0)
        pave_strip(b, clear, f, WALK_IN, PAVE, -PAVE, PAVE - WALK_W, mk="pavers_light", tile=280.0)


def block_band(b, clear, rng, block, front, entrance=True, lawn=True):
    """The band between the buildings and the block line: the perimeter walk, an entrance path, street trees,
    hedge runs, benches, bike racks and bins, and the lawn running in to the core."""
    cx, cy = block_inner(block)
    f0 = Frame(b, cx, cy, 0.0, front)
    perimeter_walk(b, clear, f0)
    if entrance:
        pave_strip(b, clear, f0, BAND_IN - 100.0, WALK_IN - 2.0, -350.0, 350.0, mk="pavers", tile=280.0)
    if lawn:
        for k in range(4):
            f = Frame(b, cx, cy, 0.0, front + k * 90.0)
            outer = WALK_IN - 22.0
            if k == 0:
                lawn_bed(b, clear, f, -outer, -450.0, BAND_IN + 40.0, outer)
                lawn_bed(b, clear, f, 450.0, BAND_IN + 40.0, BAND_IN + 40.0, outer)
            else:
                lawn_bed(b, clear, f, -outer, BAND_IN + 40.0, BAND_IN + 40.0, outer)
    for k in range(4):
        f = Frame(b, cx, cy, 0.0, front + k * 90.0)
        # street trees just inside the walk, with a gap at each side's centre line (where paths run)
        for d in range(-int(PAVE) + 700, int(PAVE) - 500, 900):
            if abs(d) < 900:
                continue
            z = spot_ok(clear, f, float(d), PAVE - 520.0, 120.0, 120.0, 1200.0, f"street tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(float(d), PAVE - 520.0), z, f.yaw), rng, 0.0, 0.0, 0.0,
                     rng.uniform(820.0, 1000.0), leaf=rng.choice(("leaf", "leaf2")))
        # hedge runs between the trees, on the walk's inner edge
        hedge_line(b, clear, f, -PAVE + 450.0, WALK_IN - 60.0, -900.0, WALK_IN - 60.0)
        hedge_line(b, clear, f, 900.0, WALK_IN - 60.0, PAVE - 450.0, WALK_IN - 60.0)
        # benches, a bin and bike racks on the walk
        z = spot_ok(clear, f, -1400.0, PAVE - 150.0, 100.0, 30.0, 120.0, f"bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(-1400.0, PAVE - 150.0), z, f.yaw + 90.0), 0.0, 0.0, 0.0, 0.0)
        z = spot_ok(clear, f, 1500.0, PAVE - 150.0, 30.0, 30.0, 110.0, f"bin {block}")
        if z is not None:
            litter_bin(Frame(b, *f.world(1500.0, PAVE - 150.0), z, 0.0), 0.0, 0.0, 0.0)
        if k in (1, 3):
            z = spot_ok(clear, f, 400.0, PAVE - 150.0, 260.0, 60.0, 90.0, f"bike rack {block}")
            if z is not None:
                bike_rack(Frame(b, *f.world(400.0, PAVE - 150.0), z, f.yaw), 0.0, 0.0, 0.0, 0.0, n=4)


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES. Each use with a share above zero gets a block when there are enough blocks;
    with more uses than blocks the smallest shares drop out (logged). The quad is forced onto the block nearest the
    district centre, so the green sits at the heart of the campus. A fixed seed keeps a re-run identical."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    order = list(mix)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: 0 for k in exact}
    for k in sorted(exact, key=lambda k: (-exact[k], order.index(k)))[:n]:
        counts[k] = 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    dropped = [k for k in order if k in exact and counts[k] == 0]
    if dropped:
        log(f"theme has more uses than blocks: no block for {', '.join(dropped)}")
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    quad = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                block_inner(bl)[1] - centre[1]))
    if "quad" in out.values() and out.get(quad) != "quad":
        other = next(bl for bl in out if out[bl] == "quad")
        out[quad], out[other] = "quad", out[quad]
    return out, counts


def build_block(b, clear, rng, block, use, pools):
    """One block by its use. Returns True when something was built."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    f0 = Frame(b, cx, cy, 0.0, fy)
    if use == "quad":
        nm = pools["quad"].pop()
        ok = quad_plaza(b, clear, rng, f0, nm)       # the green first, so the band's trees can stand on its lawn
        campus_sign(b, clear, f0, BAND_IN + 700.0, 700.0, nm)
        block_band(b, clear, rng, block, fy, entrance=False, lawn=False)
        return ok
    if use == "park":
        nm = pools["park"].pop()
        ok = campus_park(b, clear, rng, f0, nm)
        campus_sign(b, clear, f0, BAND_IN + 700.0, 700.0, nm)
        block_band(b, clear, rng, block, fy, entrance=False, lawn=False)
        return ok
    if use == "beer_garden":
        block_band(b, clear, rng, block, fy, entrance=True, lawn=True)
        return beer_garden(b, clear, rng, f0, pools["beer"].pop())
    ok = False
    if use == "lecture_hall":
        ok = lecture_hall(b, clear, rng, f0, pools["lecture"].pop()) is not None
    elif use == "library":
        ok = library(b, clear, rng, f0, pools["library"].pop()) is not None
    elif use == "student_theater":
        ok = student_theater(b, clear, rng, f0, pools["theater"].pop()) is not None
    elif use == "dorm_block":
        ok = dorm_block(b, clear, rng, f0, pools["dorm"].pop()) is not None
    elif use == "parking":
        ok = campus_garage(b, clear, rng, f0, pools["parking"].pop()) is not None
    block_band(b, clear, rng, block, fy, entrance=True, lawn=True)
    return ok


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
        pats = NAME_PATTERNS.get(self.kind, ["{s} Hall"])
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
    if not blocks:
        log("no campus blocks in the plan: nothing to build")
        return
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
