"""r3_estates: ring 3 district (job 193; fix job 264 applied, PR #474).

Fix notes kept below for the record.

SWARM.md job table, row 264, word for word:
"| 264 | `fix_r3_estates` | Fix on r3_estates.py (base: main): see Fix jobs | `estx_` | `City/Ring3/Estates` |  | open |"

SWARM.md, "**264 fix_r3_estates**", word for word:
"(a) The full granite pool deck (z -130 to +2) and the coping enclose the water and steps, so pools render as stone slabs. Build deck and coping as perimeter strips with an open centre, allowing for the ground below. (b) The parasol panels' frame uses absolute z `z0 + 222` instead of `f.oz`, so on raised ground they float far above the pole; build that frame from `f.sub` or add `f.oz`. (c) Both entry wall strips cross the gate opening at `cx + 850` (the first runs to `cx + 1300`, the second starts at `cx + 400`), so the first walls off the gate and its claim skips the second. End each strip at the gate post on its own side to leave the 900 cm opening."

What changed from r3_estates.py on main (same prefix estx_, same folder City/Ring3/Estates, nothing else built):
(a) `mansion_pool`: the deck and the coping are now four perimeter strips each round an open basin (the deck
hole is the length x width water rectangle, the coping is a 60 cm strip round the water edge). The deck
strips run down to 60 cm below the lowest sampled ground, so they never float on a slope, and the water,
basin floor and steps are lifted 18 cm: the surface now sits 12 cm above the highest sampled ground (14 cm
below the coping top), so the terrain under the pool cannot slice across it the way it cut the old sunken
surface at -6. (b) `lounger_set`: the parasol panels are built from `f.sub(px, py, yaw=a, z=z0 + 222.0)`, so
the panel frame sits on the pole at whatever height the frame stands. (c) `build_gatehouse`: the west entry
strip now ends at cx + 400 and the east strip starts at cx + 1300 (the sign on xa flips), leaving the
900 cm opening between the gate piers, so neither strip walls off the gates and neither claim skips the
other strip. The wall segments in both wall builders are also centred on their bays now (butted edge to
edge) instead of on the strip ends, which overshot half a segment (~480 cm) into the opening and past the
block corner into the street. Pass-1 fixes from the re-read: the country-club pergola posts stood at D/2 + 120, one pair
inside the clubhouse glass behind the front - they now stand under the pergola beam at D/2 + 420; the club
parking cars were spot-checked 560 x 260 the wrong way round for a frame turned SOUTH - now 260 x 560, the
car's real footprint (width x length in the frame axes); the park name wall was built at absolute z -10..110
from a z=0 frame, floating or buried with the terrain - it now stands on traced ground; the park fountain's
rim was one solid cylinder over its water, hiding it the same way the pool deck did - it is now a
24-segment stone ring round the open water.

Base script (r3_estates, job 193), the parts that bind this job, word for word:

SWARM.md job table, row 193, word for word:
"| 193 | `r3_estates` | The Estates: gated mansions on big lots with drives, pools and lawns, an estate park, a country club, gatehouses on the entry streets | `estx_` | `City/Ring3/Estates` | 190 (PC order) | open |"

SWARM.md, "Ring 3: new districts (190-198, Dec 13)", word for word (the parts that bind this job):
"A third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`,
`RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`. Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)`
finds nothing, or only water, skip that spot and log it (a district with nothing to stand on logs that and
ends cleanly). Every other rule of 112-118 holds: follow the ground, plinths from the lowest ground, `SLOPE_*`,
`EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real brands, invented names, no
browns on facades."
"191-198 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `r2_oldtown.py` builds Old Town (read it first; same quality bar).
Each must read as its own place:"
"- **193 The Estates (`estates`):** big modern mansions (white, glass, flat roofs, pools, lawns, long drives,
gates and walls), one per lot, an estate park, a country club with a clubhouse and greens, gatehouses on the
entry streets."

What it builds (label prefix estx_, folder City/Ring3/Estates; engine shapes and existing materials only,
no new assets). The blocks are district_plan.theme_blocks("estates"): H-K x N8-N9, eight 90 m blocks.
Each block gets one use from district_plan.THEMES["estates"] (whole blocks by share, every use at least
one, placed with outskirts_plan.seed; the club goes on the block nearest the district centre, the gatehouse
on the N8 block nearest the centre's x so it sits on the entry streets from ring 2). Every lot faces south,
toward its entry street:
  mansion:      one big modern mansion on a walled lot: white render and glass, flat roofs with overhangs,
      a set-back upper floor with a glass-railed terrace, an entrance canopy on a buried deck, a side
      garage wing, a long granite drive in through iron gates between stone piers, a stone-edged pool with
      steps, loungers and a parasol, lawns, trees, hedges, bollard lights and a lit name sign. One per lot.
  estate_park:  an estate park: cross paths, four lawns with hedged edges, specimen trees, a stone fountain,
      stone benches, lantern lamps, gate piers at the four entries and a lit park name sign.
  country_club: a country club: a long white-and-glass clubhouse with a terrace, pergola, outdoor tables and
      a lit sign, a putting green with a flag and a sand hollow, a 6-car parking row, lawns, trees and lamps.
  gatehouse:    the gated entry on the block's south (entry) edge: boundary walls with piers, double iron
      gates, two lodge cottages, an estate sign wall, planting, and one mansion set behind on the same block.
Every mansion, lodge, club and park gets an invented name (lit TextRender signs).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with estx_, and nothing else. It
  never moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and
  full height). Paving and lawn tiles are checked tile by tile with blocked_by (margin 0, never claimed, so
  tiles never block each other); every raised piece is checked and claimed. A spot with no ground (ring 3 is
  not checked), with water, or steeper than OP.SLOPE_BUILD is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the
  highest, so nothing floats or sinks; small parts stand on the ground traced under them.
- Buildings stay EDGE_KEEP inside the block line; walls, drives and planting stay LINE_KEEP inside it.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 190 ring3_roads):
    py "Scripts/r3_estates.py"
Log: r3_estates.txt next to this script.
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

P = "estx_"
FOLDER = "City/Ring3/Estates"
THEME = "estates"
SOUTH = 180.0          # every lot faces south, toward its entry street (local +ly is world -y)

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/City/RealBuildings/M_RB_Glass"],
    "glass_dark": ["/Game/City/Rooftops/M_Roof_Glass", "/Game/City/Shops/M_SHOP_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Storefronts/M_SF_BlackMetal"],
    "dark_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Rooftops/M_Roof_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "stone": ["/Game/City/Storefronts/M_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_pale": ["/Game/City/Storefronts/M_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "concrete": ["/Game/City/Rooftops/M_Roof_Concrete", "/Game/City/Plazas/M_PLZ_Concrete"],
    "lawn": ["/Game/City/RealBuildings/M_RBT_Lawn"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/Plazas/M_PLZ_LeafA"],
    "leaf2": ["/Game/City/StreetLife/M_Lifex_LeafB", "/Game/City/Plazas/M_PLZ_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower": ["/Game/City/StreetLife/M_Lifex_FlowerWhite"],
    "bench": ["/Game/City/RealBuildings/M_RBT_Limestone", "/Game/City/Plazas/M_PLZ_White"],
    "table_top": ["/Game/City/StreetLife/M_Lifex_TableTop"],
    "umbrella": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "pave_field": ["/Game/City/StreetLife/M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pave_band": ["/Game/City/StreetLife/M_Lifex_PaverBand"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "downlight": ["/Game/Materials/Exterior/M_Ext_WarmDownlight"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "paint_nero": ["/Game/City/Traffic/M_Traf_Paint_nero"],
    "paint_perla": ["/Game/City/Traffic/M_Traf_Paint_perla"],
    "car_glass": ["/Game/City/Traffic/M_Traf_Glass"],
    "tyre": ["/Game/City/Traffic/M_Traf_Tyre"],
    "rim": ["/Game/City/Traffic/M_Traf_Rim_lux"],
    "head_lamp": ["/Game/City/Traffic/M_Traf_Head"],
    "tail_lamp": ["/Game/City/Traffic/M_Traf_Tail"],
}

# Invented names only (never a real brand). Signs take them in order, per run.
NAMES = {
    "mansion": ["Villa Merrow", "Halloway House", "The Glasshouse", "Villa Ondine", "Meridian Villa",
                "The White Pavilion", "Casa Bellwether", "Villa Sable", "The Long Pavilion", "Harrow Villa",
                "Villa Lumen", "The Stone Glade"],
    "club": ["The Fairway Club", "Merrow Downs Club"],
    "park": ["Wrenwood Park", "The Long Lawn"],
    "lodge": ["North Lodge", "South Lodge"],
    "green": ["The Championship Lawn"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby",
              "Jessamy", "Lorimer", "Nettlefold", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg"]
NAME_PATTERNS = {
    "mansion": ["Villa {s}", "{s} House", "The {s} Pavilion", "Casa {t}"],
    "club": ["The {s} Club", "{s} Downs Club"],
    "park": ["{s} Park", "The {s} Lawn"],
    "lodge": ["{s} Lodge", "{s} Cottage"],
    "green": ["The {s} Lawn", "{s} Green"],
}

# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
_TXT_N = [0]
_LGT_N = [0]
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
LINE_KEEP = 60.0       # walls, drives and planting stay this far inside the block line
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0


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


NO_SHADOW = ("glow", "warm", "water", "bulb", "lantern", "downlight")  # material keys that never cast shadows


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
        _TXT_N[0] += 1
        self.texts.append((f"{label}_{_TXT_N[0]}", text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        _LGT_N[0] += 1
        self.lights.append((f"{label}_{_LGT_N[0]}", x, y, z, intensity, radius, rgb))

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
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that
    varies by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None
    (logged) if none."""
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
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def claim_box(clear, cx, cy, w, d, yaw, z0, z1):
    """Claim a w x d rectangle (turned yaw) between heights z0 and z1, so later pieces keep clear of it."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    clear.claim(x0, x1, y0, y1, z0, z1)


def plinth(f, s, mk="stone", cap="granite"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at frame-local (lx, ly) when a hx x hy footprint there stands clear up to h above it (then
    claimed), else None. Only for well-spaced pieces: adjacent claims would block each other."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        log(f"skip {what}: no ground")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, hx, hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark"):
    """A garden tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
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
        f.ell("topiary", "leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone estate bench, 2 m: a solid seat slab on two block legs. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-80.0, 80.0):
        bf.box("bench_leg", "bench", 0.0, sy, 0.0, 44.0, 40.0, 30.0)
    bf.box("bench_seat", "bench", 0.0, 0.0, 43.0, 56.0, 46.0, 200.0)
    bump("benches")


def bollard(f, lx, ly, z0, h=90.0):
    """A low dark drive bollard with a warm glowing head."""
    f.cyl("bollard_post", "black", lx, ly, z0 - 2.0, z0 + h - 14.0, 6.0)
    f.box("bollard_head", "bulb", lx, ly, z0 + h - 15.0, z0 + h, 16.0, 16.0)
    bump("bollards")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A dark garden lamp post: a stepped base, a slim pole, a lantern with warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 39.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 45.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def lounger_set(f, rng, lx, ly, z0, yaw, umbrella="umbrella"):
    """Two white pool loungers with a tilted four-panel parasol between them."""
    for sy in (-110.0, 110.0):
        lf = f.sub(lx, ly + sy, yaw, z0)
        lf.box("lounger_frame", "steel", 0.0, 0.0, 18.0, 26.0, 170.0, 60.0)
        lf.box("lounger_pad", "stone_pale", 0.0, 0.0, 25.0, 36.0, 165.0, 56.0)
        lf.box("lounger_back", "stone_pale", -78.0, 0.0, 34.0, 78.0, 40.0, 56.0, pitch=28.0)
        for dx, dy in ((-70.0, -24.0), (-70.0, 24.0), (70.0, -24.0), (70.0, 24.0)):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 19.0, 4.0, 4.0)
    if umbrella:
        f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 240.0, 3.0)
        for k in range(4):
            a = k * 90.0 + rng.uniform(-6.0, 6.0)
            px, py = rel(lx, ly, a, 85.0, 0.0)
            uf = f.sub(px, py, yaw=a, z=z0 + 222.0)   # frame-relative height: sits on the pole at any f.oz
            uf.box("umb_panel", umbrella, 0.0, 0.0, -1.0, 1.0, 150.0, 220.0, pitch=-14.0)
        f.cyl("umb_finial", "brass", lx, ly, z0 + 244.0, z0 + 258.0, 4.0)
    bump("loungers")


def cafe_set(f, rng, lx, ly, z0, chairs=2):
    """A round stone cafe table with chairs facing it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 40.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 73.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 26.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 68.0, 0.0), yaw=a + 180.0, z=z0)
        cf.box("chair_seat", "steel", 0.0, 0.0, 43.0, 48.0, 44.0, 44.0)
        cf.box("chair_back", "steel", -20.0, 0.0, 47.0, 90.0, 3.0, 42.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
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


def gate_pier_at(b, clear, wx, wy, yaw, h=230.0):
    """A stone gate pier with a cap and a warm globe, on ground traced at its world spot (no clearance check:
    the caller owns the strip)."""
    z = clear.ground(wx, wy)
    if z is None:
        log("skip gate pier: no ground")
        return None
    gf = Frame(b, wx, wy, z, yaw)
    gf.box("pier", "stone", 0.0, 0.0, -10.0, h, 100.0, 100.0)
    gf.box("pier_band", "granite", 0.0, 0.0, h - 40.0, h - 28.0, 112.0, 112.0)
    gf.box("pier_cap", "granite", 0.0, 0.0, h - 2.0, h + 14.0, 120.0, 120.0)
    gf.ell("pier_globe", "bulb", 0.0, 0.0, h + 32.0, 15.0, 15.0, 15.0)
    gf.cyl("pier_stem", "black", 0.0, 0.0, h + 14.0, h + 22.0, 3.0)
    bump("gate piers")
    return z


def hedge_run(b, clear, f, ax, ay, bx, by, h=95.0):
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
        x0, x1, y0, y1 = rect_bounds(wx, wy, step - 20.0, 90.0, f.yaw + yaw)
        if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what="hedge"):
            continue
        clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
        f.box("hedge", "leaf", lx, ly, z - f.oz - 10.0, z - f.oz + h, step - 20.0, 90.0, yaw=yaw)
    bump("hedges")


def fountain(f, lx, ly, z0, r=340.0):
    """A round stone fountain: a segmented rim ring round open water, a centre column and a top bowl."""
    n = 24
    for k in range(n):                                   # stone segments round the basin, never a solid over the water
        a = k * 360.0 / n
        x, y = rel(lx, ly, a, r - 20.0, 0.0)
        f.box("fount_rim", "stone", x, y, z0 - 4.0, z0 + 70.0, 40.0,
              2.0 * math.pi * (r - 20.0) / n + 3.0, yaw=a)
    f.cyl("fount_water", "water", lx, ly, z0 + 8.0, z0 + 52.0, r - 40.0)
    f.cyl("fount_column", "stone", lx, ly, z0 + 50.0, z0 + 260.0, 34.0)
    f.cyl("fount_bowl", "stone_pale", lx, ly, z0 + 250.0, z0 + 300.0, 120.0)
    f.cyl("fount_finial", "stone_pale", lx, ly, z0 + 296.0, z0 + 380.0, 16.0)
    f.ell("fount_spray", "water", lx, ly, z0 + 400.0, 60.0, 60.0, 60.0)
    bump("fountains")


def lawn_panel(b, clear, f, x0, x1, y0, y1, what, tile=400.0):
    """Lawn tiles over a rectangle in frame f, each tile on its own ground and checked with blocked_by (margin
    0, never claimed, so tiles never block each other). Tile tops sit 4 cm above the traced ground."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    nx = max(1, int(math.ceil((x1 - x0) / tile)))
    ny = max(1, int(math.ceil((y1 - y0) / tile)))
    placed = 0
    for i in range(nx):
        for j in range(ny):
            xa = x0 + (x1 - x0) * i / nx
            xb = x0 + (x1 - x0) * (i + 1) / nx
            ya = y0 + (y1 - y0) * j / ny
            yb = y0 + (y1 - y0) * (j + 1) / ny
            wx, wy = f.world((xa + xb) / 2.0, (ya + yb) / 2.0)
            z = clear.ground(wx, wy)
            if z is None:
                continue
            x0w, x1w, y0w, y1w = rect_bounds(wx, wy, (xb - xa) - 4.0, (yb - ya) - 4.0, f.yaw)
            if clear.blocked_by(x0w, x1w, y0w, y1w, z - 10.0, z + 6.0, margin=0.0):
                continue
            f.box("lawn", "lawn", (xa + xb) / 2.0, (ya + yb) / 2.0, z - f.oz - 2.0, z - f.oz + 4.0,
                  (xb - xa) - 4.0, (yb - ya) - 4.0)
            placed += 1
    if placed:
        bump("lawn tiles", placed)
    else:
        log(f"skip {what}: no tile fitted")


def pave_run(b, clear, f, x0, x1, y0, y1, what, mk="pave_field", tile=300.0, top=2.0, bottom=28.0):
    """Paving tiles over a rectangle in frame f, each tile on its own ground and checked with blocked_by
    (margin 0, never claimed, so tiles never block each other)."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    nx = max(1, int(math.ceil((x1 - x0) / tile)))
    ny = max(1, int(math.ceil((y1 - y0) / tile)))
    placed = 0
    for i in range(nx):
        for j in range(ny):
            xa = x0 + (x1 - x0) * i / nx
            xb = x0 + (x1 - x0) * (i + 1) / nx
            ya = y0 + (y1 - y0) * j / ny
            yb = y0 + (y1 - y0) * (j + 1) / ny
            wx, wy = f.world((xa + xb) / 2.0, (ya + yb) / 2.0)
            z = clear.ground(wx, wy)
            if z is None:
                continue
            x0w, x1w, y0w, y1w = rect_bounds(wx, wy, (xb - xa) - 4.0, (yb - ya) - 4.0, f.yaw)
            if clear.blocked_by(x0w, x1w, y0w, y1w, z - bottom, z + 12.0, margin=0.0):
                continue
            f.box("paving", mk, (xa + xb) / 2.0, (ya + yb) / 2.0, z - f.oz - bottom, z - f.oz + top,
                  (xb - xa) - 4.0, (yb - ya) - 4.0)
            placed += 1
    if placed:
        bump("paving tiles", placed)
    else:
        log(f"skip {what}: no tile fitted")


# ------------------------------------------------------------------ the mansion
GF_H = 420.0          # ground floor, floor to floor
UF_H = 340.0          # upper floor height
SHIFT = 350.0         # the house stands this far off the lot centre, leaving room for the garage wing


def mansion_shell(b, clear, rng, s, yaw, W, D, name, what):
    """The mansion on its lot s (frame yaw): white render and glass, flat roofs, a set-back upper floor with a
    glass-railed terrace, an entrance canopy on a buried deck, a side garage wing and lit interiors. Claims only
    the house and garage footprint, so the grounds can still be built round it. Returns the house frame."""
    hx, hy = rel(s["cx"], s["cy"], yaw, SHIFT, 0.0)
    f = Frame(b, hx, hy, s["base"], yaw)
    # one stone platform under the house, the garage wing and the entry deck and apron in front, so none of
    # them can float: it runs past their footprint on every side and starts under the lowest ground
    px, py = rel(hx, hy, yaw, -350.0, 350.0)
    plinth(Frame(b, px, py, s["base"], yaw), dict(s, cx=px, cy=py, w=W + 900.0, d=D + 700.0))
    # ground slab floor over the cap (lapped into it, so no coplanar faces)
    f.box("floor_in", "granite", 0.0, 0.0, 0.0, 8.0, W, D)
    # back and side walls (white), with dark glass windows standing proud of the face
    f.box("wall_back", "white", 0.0, -D / 2.0 + 15.0, 8.0, GF_H, W, 30.0)
    for sx in (-1.0, 1.0):
        f.box("wall_side", "white", sx * (W / 2.0 - 15.0), 0.0, 8.0, GF_H, 30.0, D)
        for ly in (-D / 4.0, D / 4.0):
            f.box("win_side", "glass_dark", sx * (W / 2.0 + 2.0), ly, 150.0, 330.0, 6.0, 220.0)
            f.box("win_sill", "limestone", sx * (W / 2.0 + 4.0), ly, 138.0, 150.0, 14.0, 250.0)
    for i in range(3):                                   # back windows
        lx = (i - 1) * W / 4.0
        f.box("win_back", "glass_dark", lx, -D / 2.0 - 2.0, 150.0, 330.0, 200.0, 6.0)
        f.box("win_sill", "limestone", lx, -D / 2.0 - 4.0, 138.0, 150.0, 230.0, 14.0)
    # front glazing: full-width glass with dark mullions standing just off the glass, and a warm
    # interior behind it
    f.box("front_glass", "glass", 0.0, D / 2.0 - 8.0, 8.0, GF_H - 20.0, W - 60.0, 8.0)
    f.box("int_glow", "warm", 0.0, D / 2.0 - 120.0, 30.0, GF_H - 60.0, W - 200.0, 6.0)
    f.box("int_floor", "granite", 0.0, D / 2.0 - 300.0, 6.0, 14.0, W - 200.0, 360.0)
    u = -W / 2.0 + 30.0
    while u < W / 2.0 - 30.0:                            # mullions stand 1 cm off the glass, never coplanar
        f.box("mullion", "dark_metal", u, D / 2.0 + 2.0, 8.0, GF_H - 20.0, 10.0, 10.0)
        u += 200.0 + rng.uniform(-20.0, 20.0)
    f.box("head_beam", "white", 0.0, D / 2.0 - 4.0, GF_H - 30.0, GF_H, W, 40.0)
    # entrance: a buried granite deck, a recessed dark door, a stone canopy slab on two steel posts
    f.box("entry_deck", "granite", 0.0, D / 2.0 + 250.0, -140.0, 2.0, 560.0, 700.0)
    f.box("door", "black", 0.0, D / 2.0 - 30.0, 2.0, 300.0, 180.0, 12.0)
    f.box("door_frame", "brass", 0.0, D / 2.0 - 24.0, 2.0, 300.0, 200.0, 4.0)
    f.box("canopy", "stone_pale", 0.0, D / 2.0 + 130.0, 310.0, 330.0, 420.0, 320.0)
    for sx in (-180.0, 180.0):
        f.cyl("canopy_post", "steel", sx, D / 2.0 + 250.0, 0.0, 312.0, 5.0)
    f.box("canopy_glow", "downlight", 0.0, D / 2.0 + 130.0, 298.0, 309.0, 300.0, 200.0)
    f.text("entry_sign", name.upper(), 0.0, D / 2.0 + 12.0, 352.0, 14.0, (255, 225, 180), yaw=90.0)
    f.light("entry_light", 0.0, D / 2.0 + 130.0, 290.0, 500.0, 1100.0, (255, 214, 170))
    # low roof slab over the whole ground floor (lapped 5 cm into the walls), then the set-back
    # upper floor on it
    f.box("roof_low", "white", 0.0, 0.0, GF_H - 5.0, GF_H + 22.0, W + 60.0, D + 60.0)
    f.box("fascia_low", "dark_metal", 0.0, D / 2.0 + 22.0, GF_H, GF_H + 22.0, W + 60.0, 16.0)
    uw, ud = W - 700.0, D - 700.0
    uy = -250.0
    f.box("wall_up", "white", 0.0, uy, GF_H + 22.0, GF_H + UF_H, uw, ud)
    f.box("glass_band", "glass", 0.0, uy + ud / 2.0 - 2.0, GF_H + 62.0, GF_H + UF_H - 30.0, uw - 60.0, 8.0)
    for i in range(4):
        lx = -uw / 2.0 + 60.0 + (uw - 120.0) * i / 3.0
        f.box("up_mullion", "dark_metal", lx, uy + ud / 2.0 + 3.0, GF_H + 62.0, GF_H + UF_H - 30.0, 10.0,
              10.0)
    f.box("glass_band_side", "glass_dark", uw / 2.0 + 2.0, uy, GF_H + 82.0, GF_H + UF_H - 40.0, 6.0,
          ud - 200.0)
    # top roof slab with an overhang and a dark fascia, plus set-back roof plant
    f.box("roof_slab", "white", 0.0, uy, GF_H + UF_H, GF_H + UF_H + 26.0, uw + 170.0, ud + 170.0)
    f.box("fascia", "dark_metal", 0.0, uy + (ud + 170.0) / 2.0 - 8.0, GF_H + UF_H, GF_H + UF_H + 26.0,
          uw + 170.0, 16.0)
    f.box("fascia", "dark_metal", 0.0, uy - (ud + 170.0) / 2.0 + 8.0, GF_H + UF_H, GF_H + UF_H + 26.0,
          uw + 170.0, 16.0)
    rz = GF_H + UF_H + 26.0
    f.box("roof_plant", "concrete", -uw / 4.0, uy - 100.0, rz - 5.0, rz + 120.0, 260.0, 180.0)
    f.cyl("roof_vent", "steel", uw / 4.0, uy - 100.0, rz - 5.0, rz + 150.0, 14.0)
    # terrace on the low roof in front of the upper floor: deck lapped into the slab, glass rails, cafe sets
    tz = GF_H + 22.0
    tdepth = (D / 2.0) - (uy + ud / 2.0)
    ty = uy + ud / 2.0 + tdepth / 2.0
    f.box("terrace_deck", "granite", 0.0, ty, tz - 4.0, tz + 6.0, uw - 100.0, tdepth - 60.0)
    for gx in (-(uw - 100.0) / 2.0, (uw - 100.0) / 2.0):
        f.box("rail_glass", "glass", gx, ty, tz + 5.0, tz + 106.0, 6.0, tdepth - 60.0)
    f.box("rail_glass", "glass", 0.0, D / 2.0 - 40.0, tz + 5.0, tz + 106.0, uw - 100.0, 6.0)
    f.box("rail_top", "steel", 0.0, D / 2.0 - 40.0, tz + 105.0, tz + 114.0, uw - 100.0, 10.0)
    cafe_set(f, rng, -uw / 4.0, ty, tz + 6.0, chairs=2)
    cafe_set(f, rng, uw / 4.0, ty, tz + 6.0, chairs=3)
    # garage wing on the -x side: white box with two recessed door leaves and a buried stone apron
    gx, gw, gd = -(W / 2.0 + 350.0), 700.0, 620.0
    f.box("garage", "white", gx, -100.0, 0.5, 300.0, gw, gd)
    f.box("garage_roof", "white", gx, -100.0, 298.0, 322.0, gw + 80.0, gd + 80.0)
    for i in range(2):
        gy = -100.0 - 155.0 + i * 310.0
        f.box("garage_door", "dark_metal", gx - gw / 2.0 - 2.0, gy, 10.0, 260.0, 6.0, 280.0)
        f.box("garage_trim", "steel", gx - gw / 2.0 - 5.0, gy, 260.0, 272.0, 8.0, 290.0)
    f.box("drive_apron", "granite", gx, 410.0, -140.0, 2.0, gw + 100.0, 800.0)
    # claim only the house and garage: the grounds are checked and claimed piece by piece round it
    hx0, hy0 = f.world(-(W / 2.0 + 700.0), -D / 2.0 - 50.0)
    hx1, hy1 = f.world(W / 2.0, D / 2.0 + 50.0)
    clear.claim(min(hx0, hx1), max(hx0, hx1), min(hy0, hy1), max(hy0, hy1), s["mn"] - PLINTH_BELOW,
                s["base"] + 1300.0)
    log(f"{what}: {W:.0f} x {D:.0f} cm mansion '{name}', two floors, terrace, garage")
    bump("mansions")
    return f


def mansion_pool(b, clear, rng, f, lx, ly, yaw, length=1200.0, width=500.0):
    """A stone-edged pool on ground sampled across its whole deck: perimeter deck and coping strips round an
    open basin, water below the coping, steps down, loungers and a parasol on the deck, a planter behind."""
    pf = f.sub(lx, ly, yaw)
    wx, wy = pf.ox, pf.oy
    gs = sample_ground(clear, wx, wy, length + 700.0, width + 900.0, pf.yaw)
    if gs is None:
        log("skip pool: no ground")
        return None
    if gs[1] - gs[0] > 300.0:
        log(f"skip pool: ground varies {gs[1] - gs[0]:.0f} cm across the deck")
        return None
    z = gs[1]
    deck_z0 = min(-130.0, gs[0] - z - 60.0)      # deck strips run below the lowest sampled ground: never float
    x0, x1, y0, y1 = rect_bounds(wx, wy, length + 700.0, width + 900.0, pf.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z + deck_z0, z + 120.0, margin=20.0, what="pool"):
        return None
    df = Frame(b, wx, wy, z, pf.yaw)
    # deck as four perimeter strips round the open basin (a full slab buried the water and steps): the long
    # strips take the corners, the end strips fill between them, so the length x width centre stays open
    for sy in (-1.0, 1.0):
        df.box("deck", "granite", 0.0, sy * (width / 2.0 + 225.0), deck_z0, 2.0, length + 700.0, 450.0)
        df.box("deck", "granite", sy * (length / 2.0 + 175.0), 0.0, deck_z0, 2.0, 350.0, width)
    # coping as four 60 cm strips round the water edge, lapped 2 cm into the deck strips below them
    for sy in (-1.0, 1.0):
        df.box("pool_coping", "stone_pale", 0.0, sy * (width / 2.0 + 30.0), 0.0, 26.0, length + 120.0, 60.0)
        df.box("pool_coping", "stone_pale", sy * (length / 2.0 + 30.0), 0.0, 0.0, 26.0, 60.0, width)
    # basin contents lifted 18 cm from the original sunken layout: the surface at +12 stands above the highest
    # sampled ground (z), so the terrain under the pool cannot slice across it above the old -6 surface
    df.box("pool_water", "water", 0.0, 0.0, -52.0, 12.0, length, width)
    df.box("pool_floor", "concrete", 0.0, 0.0, -82.0, -50.0, length, width)
    for k in range(3):                                       # submerged steps at the -x end, staggered tops
        df.box("pool_step", "stone_pale", -length / 2.0 + 60.0 + k * 55.0, 0.0, -77.0, 0.0 - k * 22.0,
               55.0, width - 120.0)
    for sx in (-1.0, 1.0):                                   # ladder rails at the +x end
        df.rod("pool_rail", "steel", length / 2.0 - 60.0, sx * 60.0, 60.0, 130.0, 3.0)
    lounger_set(df, rng, 0.0, width / 2.0 + 260.0, 2.0, 180.0)
    planter_bed(df, rng, 0.0, -width / 2.0 - 300.0, 2.0, length - 200.0, 130.0)
    clear.claim(x0, x1, y0, y1, z + deck_z0, z + 120.0)
    bump("pools")
    log(f"pool: {length:.0f} x {width:.0f} cm, steps, loungers, planter")
    return df


def estate_walls(b, clear, cx, cy, name, gate_x=0.0, gate_w=900.0):
    """Boundary walls along the block's south (entry) edge with stone piers, open iron gates at gate_x, and
    the estate name on the wall. Each side strip is checked and claimed whole, then pieces are placed on
    their own traced ground (no per-piece clearance: the strip is already ours)."""
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    wy = cy - edge + 65.0                     # wall line, just inside the south block edge
    for sx in (-1.0, 1.0):
        xa = cx - (gate_x + sx * gate_w / 2.0)
        xb = cx - sx * edge
        x0, x1 = sorted((xa, xb))
        gs = sample_ground(clear, (x0 + x1) / 2.0, wy, abs(x1 - x0), 160.0, 0.0, n=7)
        if gs is None:
            log(f"skip wall {name} {'east' if sx < 0 else 'west'}: no ground")
            continue
        if gs[1] - gs[0] > 400.0:
            log(f"skip wall {name}: ground varies {gs[1] - gs[0]:.0f} cm along the run")
            continue
        if clear.blocked_by(x0, x1, wy - 80.0, wy + 80.0, gs[0] - 40.0, gs[1] + 260.0, margin=0.0):
            log(f"skip wall {name}: blocked")
            continue
        clear.claim(x0, x1, wy - 80.0, wy + 80.0, gs[0] - 40.0, gs[1] + 260.0)
        n = max(1, int(round(abs(x1 - x0) / 900.0)))
        for i in range(n):                    # segments centred on their bays, butted edge to edge: the end
            wx = x0 + (x1 - x0) * (i + 0.5) / n   # segments finish flush at the pier and the corner instead of
            z = clear.ground(wx, wy)              # overshooting half a segment into the gate opening and street
            if z is None:
                continue
            wf = Frame(b, wx, wy, z, 0.0)
            wf.box("wall", "stone", 0.0, 0.0, -10.0, 190.0, abs(x1 - x0) / n, 60.0)
            wf.box("wall_coping", "granite", 0.0, 0.0, 188.0, 204.0, abs(x1 - x0) / n, 80.0)
        gate_pier_at(b, clear, cx - (gate_x + sx * (gate_w / 2.0 + 60.0)), wy, 0.0)
    # open iron gates: two dark leaves swung inward, just inside the wall line
    gz = clear.ground(cx - gate_x, wy + 200.0)
    if gz is not None:
        gf = Frame(b, cx - gate_x, wy + 200.0, gz, 0.0)
        for sx in (-1.0, 1.0):
            gf.box("gate_leaf", "dark_metal", sx * gate_w / 4.0, 0.0, 60.0, 200.0, gate_w / 2.0 - 130.0,
                   8.0, yaw=sx * 28.0)
            gf.box("gate_bar", "steel", sx * gate_w / 4.0, 0.0, 190.0, 200.0, gate_w / 2.0 - 130.0, 10.0,
                   yaw=sx * 28.0)
    # the name on the wall beside the gates
    nz = clear.ground(cx - (gate_x + gate_w / 2.0 + 700.0), wy)
    if nz is not None:
        nf = Frame(b, cx - (gate_x + gate_w / 2.0 + 700.0), wy, nz, 0.0)
        nf.box("name_wall", "stone", 0.0, 0.0, -10.0, 230.0, 700.0, 60.0)
        nf.box("name_cap", "granite", 0.0, 0.0, 228.0, 244.0, 720.0, 80.0)
        nf.text("wall_sign", name.upper(), 0.0, -36.0, 140.0, 16.0, (240, 230, 210), yaw=-90.0)
    bump("walled lots")


def estate_drive(b, clear, f, x0, x1, y0, y1, what):
    """A granite drive with bollard lights flanking both sides (tiles checked, never claimed)."""
    pave_run(b, clear, f, x0, x1, y0, y1, what, mk="granite", tile=350.0, top=1.0)
    cxd = (x0 + x1) / 2.0
    for t in (0.25, 0.5, 0.75):
        ly = y0 + (y1 - y0) * t
        for sx in (-1.0, 1.0):
            lx = cxd + sx * (abs(x1 - x0) / 2.0 + 120.0)
            z = spot_ok(clear, f, lx, ly, 40.0, 40.0, 120.0, f"drive bollard {what}")
            if z is not None:
                bollard(Frame(b, *f.world(lx, ly), z, f.yaw), 0.0, 0.0, 0.0)


# ------------------------------------------------------------------ block builders
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def drive_x_for(W):
    """Lot-frame x of the drive centre: the garage stands at house-local -x, the house at +SHIFT."""
    return SHIFT - W / 2.0


def build_mansion_block(b, clear, rng, block, name, grand=False):
    """One walled mansion lot filling the block: house, drive in through gates, pool, lawns, trees, planting.
    The lot frame faces south (SOUTH); local +ly is world -y."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, SOUTH)
    W = (2800.0 if grand else 2400.0) + rng.uniform(-100.0, 300.0)
    D = (1700.0 if grand else 1500.0) + rng.uniform(-100.0, 200.0)
    s = find_lot(clear, [(cx, cy)], W + 1700.0, D + 2600.0, 1300.0, SOUTH, f"mansion lot on {block}")
    if s is None:
        return False
    hf = mansion_shell(b, clear, rng, s, SOUTH, W, D, name, f"mansion on {block}")
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    dx = drive_x_for(W)
    # drive from the garage apron (lot-local y 810) to the gates (lot-local y edge - 200)
    estate_drive(b, clear, f, dx - 350.0, dx + 350.0, 820.0, edge - 200.0, f"drive {block}")
    estate_walls(b, clear, cx, cy, name, gate_x=dx)
    # pool on the +x (world-west) side of the house, clear of the house claim
    mansion_pool(b, clear, rng, hf, W / 2.0 + 1500.0, -200.0, 0.0)
    # lawns: east of the house clear of the drive, behind the house, and strips flanking the drive
    lawn_panel(b, clear, f, -edge + 200.0, -1700.0, -edge + 200.0, edge - 200.0, f"east lawn {block}")
    lawn_panel(b, clear, f, 350.0 - W / 2.0 - 200.0, 350.0 + W / 2.0 + 200.0, -3900.0, -2600.0,
               f"rear lawn {block}")
    lawn_panel(b, clear, f, dx - 1250.0, dx - 450.0, 900.0, edge - 500.0, f"court lawn {block} W")
    lawn_panel(b, clear, f, dx + 450.0, dx + 1250.0, 900.0, edge - 500.0, f"court lawn {block} E")
    # trees: two rows framing the drive, clusters on the rear lawn
    for t in (0.2, 0.4, 0.6, 0.8):
        for sx in (-1.0, 1.0):
            tx, ty = dx + sx * 800.0, 1000.0 + t * 2600.0
            z = spot_ok(clear, f, tx, ty, 150.0, 150.0, 1250.0, f"drive tree {block}")
            if z is not None:
                tree(Frame(b, *f.world(tx, ty), z, SOUTH), rng, 0.0, 0.0, 0.0,
                     rng.uniform(950.0, 1250.0), leaf=rng.choice(("leaf", "leaf2")))
    for k in range(6):
        lx = rng.uniform(350.0 - W / 2.0 - 100.0, 350.0 + W / 2.0 + 100.0)
        ly = rng.uniform(-3800.0, -2700.0)
        z = spot_ok(clear, f, lx, ly, 160.0, 160.0, 1300.0, f"garden tree {block}")
        if z is not None:
            tree(Frame(b, *f.world(lx, ly), z, SOUTH), rng, 0.0, 0.0, 0.0,
                 rng.uniform(1000.0, 1350.0), leaf=rng.choice(("leaf", "leaf2")))
    hedge_run(b, clear, f, 350.0 - W / 2.0 - 200.0, -2600.0, 350.0 + W / 2.0 + 200.0, -2600.0)
    # topiaries on the entry deck corners (grounded on the deck), planter bed on traced ground clear of the
    # drive and the pool deck
    topiary(hf, -220.0, D / 2.0 + 480.0, 2.0, kind=0, size=0.9)
    topiary(hf, 220.0, D / 2.0 + 480.0, 2.0, kind=0, size=0.9)
    pz = clear.ground(*hf.world(1000.0, D / 2.0 + 420.0))
    if pz is not None:
        planter_bed(Frame(b, *hf.world(1000.0, D / 2.0 + 420.0), pz, SOUTH), rng, 0.0, 0.0, 0.0, 1200.0,
                    130.0)
    else:
        log(f"skip mansion planter {block}: no ground")
    log(f"mansion block on {block}: '{name}', drive, walls, gates, pool, lawns, trees")
    return True


def build_park(b, clear, rng, block, name):
    """An estate park: cross paths, four lawns with hedged edges, specimen trees, a stone fountain, stone
    benches, lantern lamps, piered entries and a lit name sign."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    s = find_lot(clear, [(cx, cy)], 2600.0, 2600.0, 800.0, 0.0, f"park plaza on {block}", slope=300.0)
    if s is None:
        return False
    pf = site_frame(b, s)
    plinth(pf, s)
    R = 1300.0
    pf.box("plaza_pave", "pave_field", 0.0, 0.0, 0.0, 2.0, 2600.0, 2600.0)
    pf.box("plaza_band", "pave_band", 0.0, 0.0, 1.5, 4.5, 2300.0, 150.0)
    pf.box("plaza_band", "pave_band", 0.0, 0.0, 1.5, 4.5, 150.0, 2300.0)
    fountain(pf, 0.0, 0.0, 4.0, r=300.0)
    pf.light("park_light", 0.0, 0.0, 420.0, 450.0, 1000.0, (255, 220, 180))
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, R - 200.0, 0.0)
        stone_bench(pf.sub(x, y, a), 0.0, 0.0, 2.0, 0.0)
        x, y = rel(0.0, 0.0, a, R + 60.0, 0.0)
        lamp_post(pf.sub(x, y, 0.0), 0.0, 0.0, 2.0)
    claim_box(clear, s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"],
              s["mn"] - PLINTH_BELOW, s["base"] + 800.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        pave_run(b, clear, wf, R + RIM + 20.0, edge, -280.0, 280.0, f"park walk {block}", tile=300.0)
        for d in range(int(R + 700.0), int(edge - 600.0), 900):
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, float(d), sgn * 520.0, 150.0, 150.0, 1200.0, f"park allee {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(float(d), sgn * 520.0), z, a), rng, 0.0, 0.0, 0.0,
                         rng.uniform(950.0, 1200.0))
        gate_pier_at(b, clear, *wf.world(edge - 160.0, -440.0), a)
        gate_pier_at(b, clear, *wf.world(edge - 160.0, 440.0), a)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            lawn_panel(b, clear, f, qx * 1600.0, qx * (edge - 200.0), qy * 1600.0, qy * (edge - 200.0),
                       f"park lawn {block}")
            for i in range(2):
                lx = qx * rng.uniform(1900.0, edge - 600.0)
                ly = qy * rng.uniform(1900.0, edge - 600.0)
                z = spot_ok(clear, f, lx, ly, 160.0, 160.0, 1300.0, f"park tree {block}")
                if z is not None:
                    tree(Frame(b, cx + lx, cy + ly, z, 0.0), rng, 0.0, 0.0, 0.0,
                         rng.uniform(1000.0, 1350.0), leaf=rng.choice(("leaf", "leaf2")))
            hedge_run(b, clear, f, qx * 1560.0, qy * 1560.0, qx * (edge - 300.0), qy * 1560.0)
            hedge_run(b, clear, f, qx * 1560.0, qy * 1560.0, qx * 1560.0, qy * (edge - 300.0))
    # the name on a low stone wall by the park's north walk, facing into the park (on traced ground, not z=0)
    swx, swy = f.world(500.0, edge - 60.0)
    sgz = clear.ground(swx, swy)
    if sgz is None:
        log(f"skip park sign {block}: no ground")
    else:
        sf2 = Frame(b, swx, swy, sgz, 0.0)
        sf2.box("park_sign_wall", "stone", 0.0, 0.0, -10.0, 110.0, 600.0, 40.0)
        sf2.text("park_sign", name.upper(), 0.0, -25.0, 70.0, 12.0, (240, 235, 220), yaw=-90.0)
    log(f"estate park on {block}: '{name}', fountain plaza, walks, lawns, allee, benches, lamps")
    bump("parks")
    return True


def build_club(b, clear, rng, block, name, green_name):
    """A country club facing south: a long white-and-glass clubhouse with a terrace, pergola and lit sign, a
    putting green with a flag and a sand hollow, a 6-car parking row, lawns, trees and lamps."""
    cx, cy = block_inner(block)
    W, D = 4200.0, 1600.0
    s = find_lot(clear, [(cx, cy + 1500.0)], W, D, 900.0, SOUTH, f"clubhouse on {block}")
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    f.box("floor_in", "granite", 0.0, 0.0, 0.5, 8.0, W, D)
    # clubhouse: limestone base, glass front, white upper band, deep flat roof
    f.box("club_base", "limestone", 0.0, -D / 2.0 + 40.0, 8.0, 200.0, W, 80.0)
    f.box("club_glass", "glass", 0.0, D / 2.0 - 8.0, 8.0, 380.0, W - 80.0, 8.0)
    f.box("club_warm", "warm", 0.0, D / 2.0 - 140.0, 40.0, 340.0, W - 260.0, 6.0)
    u = -W / 2.0 + 40.0
    while u < W / 2.0 - 40.0:
        f.box("club_mullion", "dark_metal", u, D / 2.0 + 1.0, 8.0, 380.0, 12.0, 12.0)
        u += 260.0
    f.box("club_upper", "white", 0.0, -120.0, 380.0, 640.0, W, D - 320.0)
    f.box("club_band", "glass_dark", 0.0, (D - 320.0) / 2.0 - 122.0, 430.0, 590.0, W - 120.0, 8.0)
    f.box("club_roof", "white", 0.0, -120.0, 640.0, 672.0, W + 200.0, D - 120.0)
    f.box("club_fascia", "dark_metal", 0.0, D / 2.0 - 286.0, 640.0, 672.0, W + 200.0, 16.0)
    f.text("club_sign", name.upper(), 0.0, D / 2.0 + 4.0, 520.0, 22.0, (255, 225, 180), yaw=90.0)
    f.light("club_light", 0.0, D / 2.0 + 420.0, 320.0, 600.0, 1400.0, (255, 214, 170))
    # terrace with a pergola and tables in front (south of the house)
    f.box("club_terrace", "granite", 0.0, D / 2.0 + 420.0, -130.0, 2.0, W - 200.0, 800.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("perg_post", "dark_metal", sx * (W / 2.0 - 700.0), D / 2.0 + 420.0 + sy * 300.0, 0.0,
                  342.0, 8.0)
    f.box("perg_beam", "dark_metal", 0.0, D / 2.0 + 420.0, 340.0, 360.0, W - 1300.0, 14.0)
    for k in range(9):
        f.box("perg_slat", "dark_metal", -W / 2.0 + 700.0 + k * (W - 1400.0) / 8.0, D / 2.0 + 420.0,
              358.0, 368.0, 12.0, 640.0)
    cafe_set(f, rng, -W / 4.0, D / 2.0 + 420.0, 2.0, chairs=3)
    cafe_set(f, rng, 0.0, D / 2.0 + 420.0, 2.0, chairs=2)
    cafe_set(f, rng, W / 4.0, D / 2.0 + 420.0, 2.0, chairs=3)
    claim_box(clear, s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"],
              s["mn"] - PLINTH_BELOW, s["base"] + 900.0)
    bf = Frame(b, cx, cy, 0.0, SOUTH)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    # parking row south of the terrace: six cars nose-in facing the clubhouse (heads north)
    for k in range(6):
        lx = -1500.0 + k * 600.0
        z = spot_ok(clear, bf, lx, 700.0, 260.0, 560.0, 220.0, f"club car {block}")   # width x length in frame axes
        if z is not None:
            car(Frame(b, *bf.world(lx, 700.0), z, SOUTH), 0.0, 0.0, 0.0, -90.0,
                "paint_nero" if k % 2 else "paint_perla")
    # putting green further south: lawn tiles following the ground, a flag, a sand hollow, lamps
    # and a name sign on a low wall
    gx, gy = cx, cy - 2200.0
    gs = sample_ground(clear, gx, gy, 3400.0, 2200.0, SOUTH)
    if gs is None:
        log(f"skip green {block}: no ground")
    elif gs[1] - gs[0] > 250.0:
        log(f"skip green {block}: ground varies {gs[1] - gs[0]:.0f} cm across the green")
    else:
        gz = gs[1]
        x0, x1, y0, y1 = rect_bounds(gx, gy, 3400.0, 2200.0, SOUTH)
        if not clear.is_clear(x0, x1, y0, y1, gz - 20.0, gz + 750.0, margin=20.0, what=f"green {block}"):
            pass
        else:
            gf = Frame(b, gx, gy, gz, SOUTH)
            lawn_panel(b, clear, gf, -1600.0, 1600.0, -1000.0, 1000.0, f"green lawn {block}", tile=400.0)
            gf.ell("green_hollow", "stone_pale", 700.0, -400.0, 8.0, 320.0, 220.0, 5.0)
            gf.cyl("flag_pole", "steel", -300.0, 100.0, -100.0, 730.0, 3.0)
            gf.box("flag", "flower", -255.0, 100.0, 640.0, 700.0, 90.0, 4.0)
            for k in range(4):
                z = spot_ok(clear, gf, -1350.0 + k * 900.0, 1250.0, 60.0, 60.0, 480.0, f"green lamp {block}")
                if z is not None:
                    lamp_post(Frame(b, *gf.world(-1350.0 + k * 900.0, 1250.0), z, SOUTH), 0.0, 0.0, 0.0)
            swx, swy = gf.world(0.0, -1250.0)
            sgz = clear.ground(swx, swy)
            if sgz is not None:
                sf2 = Frame(b, swx, swy, sgz, 0.0)
                sf2.box("green_sign_wall", "stone", 0.0, 0.0, -10.0, 100.0, 500.0, 40.0)
                sf2.text("green_sign", green_name.upper(), 0.0, 25.0, 60.0, 10.0, (240, 235, 220),
                         yaw=90.0)
            clear.claim(x0, x1, y0, y1, gz - 20.0, gz + 750.0)
            bump("greens")
    lawn_panel(b, clear, bf, -edge + 200.0, edge - 200.0, -4300.0, -2600.0, f"club lawn {block}")
    for k in range(4):
        z = spot_ok(clear, bf, -edge + 600.0 + k * 1200.0, -2900.0, 160.0, 160.0, 1250.0,
                    f"club tree {block}")
        if z is not None:
            tree(Frame(b, *bf.world(-edge + 600.0 + k * 1200.0, -2900.0), z, SOUTH), rng, 0.0,
                 0.0, 0.0, rng.uniform(1000.0, 1300.0), leaf=rng.choice(("leaf", "leaf2")))
    log(f"country club on {block}: '{name}', clubhouse, terrace, green '{green_name}', parking")
    bump("clubs")
    return True


def build_gatehouse(b, clear, rng, block, lodge_names, mansion_name):
    """The gated entry on the block's south (entry) edge: boundary walls with piers, double iron gates, two
    lodge cottages facing the street, an estate sign wall, planting, and one mansion set behind."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, SOUTH)
    x0, x1, y0, y1 = OP.block(block)
    south = cy - y0                            # always 4500 for a 90 m block
    wall_ly = south - 400.0                    # wall line, just inside the south block edge
    # walls, piers and gates along the south edge (world coordinates, like estate_walls)
    edge = HALF + OP.EDGE_KEEP - LINE_KEEP
    wy = y0 + 400.0 + 65.0
    for sx in (-1.0, 1.0):
        xa = cx + 850.0 + sx * 450.0       # end at this side's gate pier (cx + 400 west, cx + 1300 east): 900 cm opening
        xb = cx + sx * (edge - 65.0)
        xa, xb = sorted((xa, xb))
        gs = sample_ground(clear, (xa + xb) / 2.0, wy, abs(xb - xa), 160.0, 0.0, n=7)
        if gs is None:
            log(f"skip entry wall {block}: no ground")
            continue
        if gs[1] - gs[0] > 400.0:
            log(f"skip entry wall {block}: ground varies {gs[1] - gs[0]:.0f} cm along the run")
            continue
        if clear.blocked_by(xa, xb, wy - 80.0, wy + 80.0, gs[0] - 40.0, gs[1] + 260.0, margin=0.0):
            log(f"skip entry wall {block}: blocked")
            continue
        clear.claim(xa, xb, wy - 80.0, wy + 80.0, gs[0] - 40.0, gs[1] + 260.0)
        n = max(1, int(round(abs(xb - xa) / 900.0)))
        for i in range(n):                    # bay-centred butt segments (see estate_walls): flush at the pier,
            wx = xa + (xb - xa) * (i + 0.5) / n   # so the 900 cm gate opening stays open between the piers
            z = clear.ground(wx, wy)
            if z is None:
                continue
            wf = Frame(b, wx, wy, z, 0.0)
            wf.box("wall", "stone", 0.0, 0.0, -10.0, 190.0, abs(xb - xa) / n, 60.0)
            wf.box("wall_coping", "granite", 0.0, 0.0, 188.0, 204.0, abs(xb - xa) / n, 80.0)
        gate_pier_at(b, clear, cx + 850.0 - sx * 510.0, wy, 0.0)
    gz = clear.ground(cx + 850.0, wy + 200.0)
    if gz is not None:
        gf = Frame(b, cx + 850.0, wy + 200.0, gz, 0.0)
        for sx in (-1.0, 1.0):
            gf.box("gate_leaf", "dark_metal", sx * 225.0, 0.0, 60.0, 200.0, 320.0, 8.0, yaw=sx * 28.0)
    # two lodge cottages flanking the gates, facing the street
    ok = False
    for k, sx in enumerate((-1.0, 1.0)):
        s = find_lot(clear, [(cx - sx * 1500.0, y0 + 1500.0)], 900.0, 800.0, 600.0, SOUTH,
                     f"lodge {block}")
        if s is None:
            continue
        lf = Frame(b, s["cx"], s["cy"], s["base"], SOUTH)
        plinth(Frame(b, s["cx"], s["cy"], s["base"], s["yaw"]), s)
        lf.box("lodge_floor", "granite", 0.0, 0.0, 0.0, 8.0, 900.0, 800.0)
        lf.box("lodge_wall", "white", 0.0, 0.0, 7.0, 340.0, 900.0, 800.0)
        lf.box("lodge_glass", "warm", 0.0, 398.0, 60.0, 300.0, 600.0, 8.0)
        lf.box("lodge_door", "black", -200.0, 404.0, 2.0, 260.0, 110.0, 12.0)
        lf.box("lodge_roof", "white", 0.0, 0.0, 339.0, 366.0, 980.0, 880.0)
        lf.box("lodge_fascia", "dark_metal", 0.0, 440.0 - 8.0, 339.0, 366.0, 980.0, 16.0)
        lf.text("lodge_sign", lodge_names[k].upper(), 0.0, 412.0, 300.0, 8.0, (255, 225, 180), yaw=90.0)
        lf.light("lodge_light", 0.0, 300.0, 250.0, 350.0, 800.0, (255, 214, 170))
        for tx in (-350.0, 350.0):
            wx, wy2 = lf.world(tx, 480.0)
            tz = clear.ground(wx, wy2)
            if tz is not None:
                topiary(Frame(b, wx, wy2, tz, SOUTH), 0.0, 0.0, 0.0, kind=1, size=0.9)
        claim_box(clear, s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"],
                  s["mn"] - PLINTH_BELOW, s["base"] + 600.0)
        bump("lodges")
        ok = True
    # estate sign wall beside the gates
    nz = clear.ground(cx - 1400.0, wy)
    if nz is not None:
        sf = Frame(b, cx - 1400.0, wy, nz, 0.0)
        sf.box("sign_wall", "stone", 0.0, 0.0, -10.0, 230.0, 700.0, 60.0)
        sf.box("sign_cap", "granite", 0.0, 0.0, 228.0, 244.0, 720.0, 80.0)
        sf.text("estate_sign", "THE ESTATES", 0.0, -36.0, 140.0, 16.0, (240, 230, 210), yaw=-90.0)
    # one mansion set behind the entry court (its drive meets the gates at lot-frame x -850)
    s = find_lot(clear, [(cx, cy + 800.0)], 3400.0, 4100.0, 1300.0, SOUTH, f"gate mansion lot on {block}")
    if s is None:
        return ok
    hf = mansion_shell(b, clear, rng, s, SOUTH, 2400.0, 1500.0, mansion_name, f"gate mansion on {block}")
    mansion_pool(b, clear, rng, hf, 2400.0 / 2.0 + 1500.0, -200.0, 0.0)
    estate_drive(b, clear, f, -1200.0, -500.0, -500.0, wall_ly - 150.0, f"gate drive {block}")
    lawn_panel(b, clear, f, -edge + 200.0, -1500.0, 1500.0, wall_ly - 500.0, f"gate lawn {block}")
    for k in range(4):
        z = spot_ok(clear, f, -edge + 600.0 + k * 900.0, 2000.0, 150.0, 150.0, 1200.0, f"gate tree {block}")
        if z is not None:
            tree(Frame(b, *f.world(-edge + 600.0 + k * 900.0, 2000.0), z, SOUTH), rng, 0.0, 0.0, 0.0,
                 rng.uniform(950.0, 1200.0))
    log(f"gatehouse entry on {block}: walls, gates, lodges, estate sign, mansion '{mansion_name}'")
    bump("gatehouses")
    return True


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district. The club is forced onto the block
    nearest the district centre, the gatehouse onto the N8 block nearest the centre's x (the entry streets)."""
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
    club = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                 block_inner(bl)[1] - centre[1]))
    if out.get(club) != "country_club":
        other = next(bl for bl in out if out[bl] == "country_club")
        out[club], out[other] = "country_club", out[club]
    n8 = [bl for bl in blocks if bl.endswith("-N8")]
    gate = min(n8, key=lambda bl: abs(block_inner(bl)[0] - centre[0]))
    if out.get(gate) != "gatehouse" and gate != club:
        other = next(bl for bl in out if out[bl] == "gatehouse")
        out[gate], out[other] = "gatehouse", out[gate]
    return out, counts


def build_block(b, clear, rng, block, use, pools):
    """One block by its use. Returns True when something was built."""
    if use == "estate_park":
        return build_park(b, clear, rng, block, pools["park"].pop())
    if use == "country_club":
        return build_club(b, clear, rng, block, pools["club"].pop(), pools["green"].pop())
    if use == "gatehouse":
        return build_gatehouse(b, clear, rng, block, (pools["lodge"].pop(), pools["lodge"].pop()),
                               pools["mansion"].pop())
    return build_mansion_block(b, clear, rng, block, pools["mansion"].pop(),
                               grand=(rng.random() < 0.35))


class NamePool(list):
    """A kind's shuffled names that never run dry: once the hand-written list is used up, pop() makes a new name
    from NAME_STEMS and the kind's NAME_PATTERNS (seeded, so a re-run names the same). `used` is shared by every
    pool, so no name repeats anywhere in the district. Always truthy, so `names.pop()` always gets a name."""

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
