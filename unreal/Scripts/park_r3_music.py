"""park_r3_music: Music Row with its standalone garage replaced by a hangout plaza (job 316).

SWARM.md job table, row 316, word for word:
"| 316 | `park_r3_music` | Parking fix on r3_music.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `musx_` | `City/Ring3/Music` |  | open |"

SWARM.md, "Parking, beaches and channel mansions (300-324)", word for word (the parts that bind this job):
"- **316 `park_r3_music`** (`r3_music.py`): **Replace it:** the `parking` block gets a hangout plaza (the
  script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage."
"- **Parking (300-317).** Ryan's parking rule is at the top of this file. The parking fix jobs 301-316 each change one
  script's standalone garage, same prefix and folder, base: main, nothing else changed"

This file is `r3_music.py` (jobs 196 + 208) from main with only its `parking` use changed: the garage builder
(`build_garage`) and its parked-car helper (`parked_car`) are gone, and the parking block now builds the script's
own park ("Encore Green": lawns, crossing paths, the bandshell, allee trees, benches, lamps, planters -
`build_park`) plus a hangout layer on five checked terraces in and round its lawns: one cafe/bar kiosk facing the
nearest park path (open serving front with stools, back-bar shelves with bottles, a lit name sign, hanging
lanterns and a menu board), one fire-pit lounge, one pergola-shaded bistro terrace with festoon lights, and two
cafe seating clusters (bistro tables and chairs with umbrellas, a bench) - each terrace a stone-rimmed paved pad
with planters, a lamp post or festoon light, a litter bin and warm light, every footprint checked with Clearance
and claimed before anything is built on it, and placed after the lawns and the bandshell claim but before the
park's trees, benches and lamps so those are checked around the terraces. If the park itself will not fit, the
terraces are still tried on their own spots in the block. No garage, deck, ramp or parked cars are built on the
parking block. Everything else in the district (concert hall, live rows, jazz club, record row, music lofts, the
park block) is unchanged from r3_music.py. On merge, move this file over `r3_music.py` (the fix-job precedent,
SWARM.md jobs 119-131, and the park_out_southwest job 308 precedent) so the district has one builder; until then
running it after `r3_music.py` gives the same result, as both destroy only musx_ actors first (see Rules below).

Fix notes kept below for the record.

SWARM.md job table, row 208, word for word:
"| 208 | `fix_r3_music` | Fix on r3_music.py (base: main): see Fix jobs | `musx_` | `City/Ring3/Music` |  | open |"

SWARM.md, "208 fix_r3_music", word for word:
"**208 fix_r3_music.** (a) The live rows, jazz club, record row and lofts build depth on local x and width on
local y, but `find_lot`, `plinth` and `claim_site` get them the other way round, so row ends hang off their
plinths unchecked; keep all of them in the building's own axes. (b) `upper_windows` puts a solid black-metal box
over every pane; build the frame from perimeter bars so lit windows show."

What this pass changes (nothing else):
(a) build_live_row, build_jazz_club, build_record_row and build_lofts build their depth along local x and their
    width along local y, but called find_lot(width, depth), so the sampled lot, the plinth and the site claim
    were turned 90 degrees from the building and the row ends hung off the plinth unchecked. Each now calls
    find_lot(depth, width), and plinth/claim_site read that same site, so all of them stay in the building's own
    axes.
(b) upper_windows drew one solid black-metal frame box over every pane. The frame is now four perimeter bars
    (bottom, top and two sides) that butt the pane edges, so the lit pane shows.

The original job's docstring follows unchanged:

r3_music: Music Row, ring 3 west far-south (job 196 of the office swarm).

SWARM.md job table, row 196, word for word:
"| 196 | `r3_music` | Music Row: a concert hall with a glass foyer, live music bar rows with marquees,
| jazz clubs, record store rows, music lofts | `musx_` | `City/Ring3/Music` | 190 (PC order) | open |"

SWARM.md, "Ring 3: new districts (190-198)", word for word (the parts that bind this job):
"A third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`,
`RING3_AVENUES`, `RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES`
and centres in `district_plan.DISTRICTS`. Nobody has checked that the landscape reaches ring 3:
where `clear.ground(x, y)` finds nothing, or only water, skip that spot and log it (a district with
nothing to stand on logs that and ends cleanly). Every other rule of 112-118 holds: follow the ground,
plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only,
no people, no real brands, invented names, no browns on facades."
"- **196 Music Row (`music`):** a concert hall with a glass foyer, live music bar rows with lit
marquees, jazz clubs, record store rows, music lofts."

What it builds (label prefix musx_, folder City/Ring3/Music; engine shapes and existing materials
only, no new assets). The district is district_plan.theme_blocks("music"): J/K x S5-S8, eight 90 m
blocks. Each block gets one use; the block nearest the district centre (-125830, -72000) gets the
concert hall, the rest are dealt from the theme shares with outskirts_plan.seed(block):
  concert_hall:    a 1600-seat hall: fly tower, auditorium with a lit terracotta-free pale stone
      and glass front, a full-height glass foyer with mullions and a warm interior, a deep canopy
      with a lit soffit, a projecting marquee with two rows of warm bulbs and changeable letters
      (invented act names), a plaza with planters, lamps and festoon lights.
  live_music_row:  a 3-storey bar row: four to five live rooms, each with its own projecting marquee,
      bulb rows, vertical blade sign with an invented name, awning, recessed door and a lit interior
      with a stage back wall; warm lit windows above, cornice and parapet, roof plant behind a screen.
  jazz_club:       a 2-storey corner club: dark glass and pale stone, a brass-trimmed entrance, a
      vertical blade and a marquee with bulbs, small tables on the forecourt, festoon lights, a
      listening room glowing through the glass.
  record_store_row: a 2-storey retail row: big display windows with lit interiors (sleeve walls),
      striped awnings, blade signs with invented shop names, upper windows lit warm.
  music_lofts:     an 8-storey loft slab: shops and a cafe at the ground floor, punched lit windows
      with dark frames above, shallow balconies with metal rails, a set-back top floor with a roof
      terrace, parapet and roof plant.
  park:            "Encore Green": lawns, crossing paths, a bandshell (curved shell, stage, lawn for
      the crowd), allee trees, benches, lamps, planters.
  parking:         (the use name is kept so the block deal is unchanged) a hangout plaza (job 316,
      replacing the old 4-deck garage): the park above plus the kiosk and seating terraces described at the
      top of this docstring. No garage.
Every block keeps buildings EDGE_KEEP (15 m) inside the block line; forecourt paving runs on to
PAVE_KEEP inside the line. Plinths run from below the lowest ground to above the highest, so nothing
floats or sinks; lots steeper than SLOPE_BUILD are skipped and logged.

Rules this script keeps:
- Additions only. It destroys only actors whose label starts with musx_, and nothing else. Its
  "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part).

Run in the live editor (PC session only, after job 190 ring3_roads):
    py "Scripts/park_r3_music.py"
Log: park_r3_music.txt next to this script.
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

P = "musx_"
FOLDER = "City/Ring3/Music"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PLZ = "/Game/City/Plazas/"
SGN = "/Game/City/Signage/"
ROOF = "/Game/City/Rooftops/"

# Existing materials only (every path checked against unreal/Content on this branch).
MATS = {
    "stone": SF + "M_SF_PaleStone",
    "render": RB + "M_RBT_Render",
    "limestone": RB + "M_RBT_Limestone",
    "white": PLZ + "M_PLZ_White",
    "stone_dark": PLZ + "M_PLZ_StoneDark",
    "concrete": PLZ + "M_PLZ_Concrete",
    "glass": SF + "M_SF_Glass",
    "glass_upper": SF + "M_SF_GlassUpper",
    "lobby_glass": RB + "M_RB_LobbyGlass",
    "int_cafe": SF + "M_SF_Panel_cafe",
    "int_rest": SF + "M_SF_Panel_restaurant",
    "int_shop": SF + "M_SF_Panel_boutique",
    "int_upper": SF + "M_SF_Panel_upper",
    "int_floor": SF + "M_SF_InteriorFloor",
    "int_wood": SF + "M_SF_IntWood",
    "black": SF + "M_SF_Black",
    "black_metal": SF + "M_SF_BlackMetal",
    "sign_black": SGN + "M_SGN_Black",
    "brass": SF + "M_SF_BrassGold",
    "bronze": SF + "M_SF_Bronze",
    "steel": LX + "M_Lifex_BrushedSteel",
    "light_metal": RB + "M_RB_LightMetal",
    "neon_pink": SF + "M_SF_NeonPink",
    "neon_cyan": SF + "M_SF_NeonCyan",
    "neon_amber": SF + "M_SF_NeonAmber",
    "glow_warm": SGN + "M_SGN_GlowWarm",
    "glow_white": SGN + "M_SGN_GlowWhite",
    "glow_cool": SGN + "M_SGN_GlowCool",
    "bulb_warm": LX + "M_Lifex_BulbWarm",
    "bulb_amber": LX + "M_Lifex_BulbAmber",
    "downlight": RB + "M_RB_DownlightDim",
    "lantern": RB + "M_RB_Lantern",
    "wire": LX + "M_Lifex_Wire",
    "awning_red": SF + "M_SF_AwningRed",
    "awning_green": SF + "M_SF_AwningGreen",
    "awning_terra": SF + "M_SF_AwningTerra",
    "umbrella": LX + "M_Lifex_UmbCream",
    "pavers": LX + "M_Lifex_PaverField",
    "path": RB + "M_RB_PathGranite",
    "lawn": RB + "M_RBT_Lawn",
    "leaf": LX + "M_Lifex_LeafA",
    "bark": LX + "MI_Lifex_BarkDark",
    "planter": LX + "M_Lifex_PlanterStone",
    "soil": LX + "M_Lifex_Soil",
    "bench_wood": LX + "M_Lifex_BenchWood",
    "table_top": LX + "M_Lifex_TableTop",
    "roof_dark": ROOF + "M_Roof_Black",
    "roof_grey": ROOF + "M_Roof_Grey",
    "roof_glass": ROOF + "M_Roof_Glass",
    "roof_metal": ROOF + "M_Roof_Metal",
    "roof_conc": ROOF + "M_Roof_Concrete",
    "roof_red": ROOF + "M_Roof_RedLight",
    "water": PLZ + "M_PLZ_Water",
    "jet": PLZ + "M_PLZ_Jet",
}

# Invented names only (never a real business or act). Signs take them in order, per run.
NAMES = {
    "hall": ["Meridian Hall"],
    "live": ["The Copper Note", "Static Bloom", "Velvet Static", "The Loud Parlour",
             "Feedback Loop", "The Gilded Amp", "Nightjar", "Paper Thunder",
             "The Howling Shelf", "Low Hum"],
    "jazz": ["Blue Vesper", "The Muted Horn", "Half Past Blue", "Corvin's",
             "The Velvet Downbeat"],
    "record": ["Grove & Wax", "Needle & Thread Records", "Static Bloom Records",
               "The Vinyl Parlor", "Second Pressing"],
    "loft": ["The Score lofts", "Tempo House", "Encore Residences"],
    "park": ["Encore Green"],
    "act": ["THE MIDNIGHT LEDGERS", "VESPER VESPER", "GLASS HARBOUR", "THE PAPER AMPS",
            "JUNO & THE LOW HUM", "STATIC BLOOM", "THE COPPER NOTES", "NIGHTJAR",
            "HALF PAST BLUE", "THE VELVET DOWNBEAT"],
    "cafe": ["Cafe Coda", "The Green Room Cafe", "Stage Door Coffee"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere",
              "Garrow", "Ivesby", "Jessamy", "Lorimer", "Merrow", "Quenby",
              "Talmadge", "Wendle", "Ashdown", "Carrick", "Dunmore", "Fairleigh",
              "Halvering", "Pellow", "Seveland", "Tamsin", "Vossberg", "Westerly"]
NAME_PATTERNS = {
    "live": ["The {s} Note", "{s} & The Amps", "The {s} Parlour", "{s} Live"],
    "jazz": ["{s} Blue", "The {s} Room", "{s} After Dark"],
    "record": ["{s} Records", "{s} & Wax", "The {s} Pressing"],
    "cafe": ["Cafe {s}", "The {s} Room"],
}


LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0
Z_STEP = 20.0
PLINTH_BELOW = 100.0
LINE_KEEP = 60.0
PAVE_KEEP = 3.0

_used_names = set()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def take_name(kind, rng):
    """An invented name of this kind, never repeating within the run."""
    pool = list(NAMES.get(kind, []))
    rng.shuffle(pool)
    for n in pool:
        if n not in _used_names:
            _used_names.add(n)
            return n
    for _ in range(60):
        s = rng.choice(NAME_STEMS)
        pat = rng.choice(NAME_PATTERNS.get(kind, ["{s}"]))
        n = pat.format(s=s) if "{t}" not in pat else pat.format(s=s, t=rng.choice(NAME_STEMS))
        if n not in _used_names:
            _used_names.add(n)
            return n
    n = "House %d" % (len(_used_names) + 1)
    _used_names.add(n)
    return n


def load_materials():
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError("missing material '%s' (%s)" % (key, path))
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("could not load material '%s' (%s)" % (key, path))
        M[key] = mat
    log("materials: %d existing assets loaded, none created" % len(M))


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "water", "jet", "neon", "downlight", "sign", "glass")


class Batch(object):
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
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
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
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
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame(object):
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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, yaw, size, rgb):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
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
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = "ground varies more than %.0f cm" % slope
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base,
                        "w": w, "d": d, "h": h, "yaw": yaw}
            why = "blocked by %s" % why
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join("%s (%d spots)" % (k, v) for k, v in sorted(reasons.items())) or "no spot"
    log("skip %s: %s" % (what, detail))
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin),
                                 s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="stone_dark", cap="path"):
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


# ------------------------------------------------------------------ small parts
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0)
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, z0 + h * rng.uniform(0.62, 0.9),
              s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "black_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black_metal", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_pole", "black_metal", lx, ly, z0 + 40.0, z0 + h - 40.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 42.0, z0 + h - 34.0, 8.0)
    f.box("lamp_head", "lantern", lx, ly, z0 + h - 34.0, z0 + h + 22.0, 30.0, 30.0)
    f.cone("lamp_cap", "black_metal", lx, ly, z0 + h + 20.0, z0 + h + 50.0, 26.0)
    bump("lamps")


def bench(f, lx, ly, z0, yaw):
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black_metal", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black_metal", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def planter_box(f, lx, ly, z0, length, width):
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "leaf", x, ly, z0 + 72.0, 38.0, width * 0.36, 34.0)
    bump("planter beds")


def cafe_set(f, rng, lx, ly, z0, chairs=2):
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black_metal", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black_metal", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        r = math.radians(a)
        dx, dy = f.world(lx + 62.0 * math.cos(r), ly + 62.0 * math.sin(r))
        cf = Frame(f.b, dx, dy, f.oz + z0, f.yaw + a + 180.0)
        cf.box("chair_seat", "black_metal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black_metal", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
    bump("cafe tables")


def festoon(f, rng, x0, y0, x1, y1, z0, poles=True):
    """Two poles with a sagging wire and warm bulbs between them (frame-local endpoints)."""
    if poles:
        for px, py in ((x0, y0), (x1, y1)):
            f.cyl("fest_pole", "black_metal", px, py, z0 - 2.0, z0 + 320.0, 4.0)
    span = math.hypot(x1 - x0, y1 - y0)
    n = max(3, int(span / 120.0))
    prev = None
    for i in range(n + 1):
        t = i / n
        sag = math.sin(t * math.pi) * -45.0
        wx, wy = f.world(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        pz = f.oz + z0 + 315.0 + sag
        if prev is not None:
            ln = math.hypot(wx - prev[0], wy - prev[1], pz - prev[2])
            ang = math.degrees(math.atan2(wy - prev[1], wx - prev[0]))
            f.b.box("fest_wire", "wire", (wx + prev[0]) / 2.0, (wy + prev[1]) / 2.0,
                    (pz + prev[2]) / 2.0, ln + 4.0, 2.0, 2.0, yaw=ang)
        f.ell("fest_bulb", "bulb_warm", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + 315.0 + sag - 8.0,
              5.0, 5.0, 7.0)
        prev = (wx, wy, pz)
    _ = rng
    bump("festoon spans")


def pave_tiles(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)),
                                   ("yp", (0, ty / 2)), ("ym", (0, -ty / 2))):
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
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            zj = ((i * 7 + j * 13) % 5) * 0.12
            b.box("pave_%s" % mk, mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0,
                  f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def marquee(f, rng, fx, width, z_base, name, act, blade_mk="neon_pink"):
    """A projecting marquee on the +x face plane fx: canopy reaching out, lit soffit, two bulb
    rows, a tall fascia with the house name and the night's act, and a blade sign on one side."""
    tag = name.replace(" ", "_")[:16]
    f.box("marq_canopy", "black_metal", fx + 120.0, 0.0, z_base, z_base + 30.0, 260.0, width)
    f.box("marq_soffit", "glow_warm", fx + 120.0, 0.0, z_base - 2.0, z_base, 250.0, width - 20.0)
    f.box("marq_fascia", "sign_black", fx + 250.0, 0.0, z_base + 30.0, z_base + 200.0, 10.0, width)
    f.text("marq_name_%s" % tag, name, fx + 257.0, 0.0, z_base + 140.0, 0.0, 55.0, (255, 214, 150))
    f.text("marq_act_%s" % tag, act, fx + 257.0, 0.0, z_base + 70.0, 0.0, 30.0, (255, 240, 220))
    nb = max(3, int(width / 60.0))
    for i in range(nb):
        u = -width / 2.0 + 30.0 + (width - 60.0) * i / max(1, nb - 1)
        for edge in (5.0, 235.0):
            f.ell("marq_bulb", "bulb_warm", fx + edge, u, z_base - 6.0, 5.0, 5.0, 7.0)
    by = width / 2.0 + 60.0
    # Blade: a dark panel with neon edge strips on both broad faces and glowing caps, no text
    # (a name at readable size cannot fit the blade's narrow face; names live on the fascia).
    f.box("marq_blade", "sign_black", fx + 120.0, by, z_base + 60.0, z_base + 340.0, 90.0, 14.0)
    for sy in (8.0, -8.0):
        f.box("marq_blade_neon", blade_mk, fx + 120.0, by + sy, z_base + 70.0, z_base + 330.0,
              6.0, 2.0)
    f.box("marq_blade_cap", "glow_white", fx + 120.0, by, z_base + 340.0, z_base + 352.0, 94.0, 18.0)
    f.box("marq_blade_cap", "glow_white", fx + 120.0, by, z_base + 48.0, z_base + 60.0, 94.0, 18.0)
    f.box("marq_blade_arm", "black_metal", fx + 120.0, by - 35.0, z_base + 320.0, z_base + 332.0,
          8.0, 80.0)
    # Tie rods from the fascia top back to the face so the canopy does not float.
    for sy in (-width / 2.0 + 60.0, width / 2.0 - 60.0):
        f.boxc("marq_rod", "steel", 125.0, sy, z_base + 260.0, 278.0, 4.0, 4.0, pitch=-30.0)
    _ = rng
    bump("marquees")


def shopfront(f, rng, ux, u0, u1, z0, z1, interior="int_cafe", glass="glass", sign=None, sign_rgb=(255, 214, 150)):
    """A lit shopfront on the +x face plane x=ux: stall riser, glass, warm room behind, sign band."""
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    sill = 40.0
    f.box("sf_riser", "black_metal", ux + 4.0, uc, z0, z0 + sill, 10.0, w)
    f.box("sf_glass", glass, ux, uc, z0 + sill, z1 - 8.0, 2.0, w - 8.0)
    f.box("sf_frame", "black_metal", ux + 3.0, uc, z1 - 10.0, z1, 8.0, w)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        f.box("sf_frame", "black_metal", ux + 3.0, u0 + w * i / n, z0 + sill, z1 - 10.0, 7.0, 6.0)
    room = 260.0
    f.box("sf_room", interior, ux - room, uc, z0, z1, 6.0, w)
    f.box("sf_floor", "int_floor", ux - room / 2.0, uc, z0 - 2.0, z0 + 1.0, room, w)
    f.box("sf_ceiling", "glow_warm", ux - room / 2.0, uc, z1 - 2.0, z1 + 4.0, room, w)
    f.box("sf_counter", "int_wood", ux - 120.0, uc, z0, z0 + 95.0, 60.0, min(w - 60.0, 420.0))
    if sign:
        f.box("sf_signband", "sign_black", ux + 3.0, uc, z1 + 12.0, z1 + 92.0, 14.0, w)
        f.text("sign_%s" % sign.replace(" ", "_")[:20], sign, ux + 17.0, uc, z1 + 52.0,
               0.0, 52.0, sign_rgb)
    _ = rng
    bump("shopfronts")


def upper_windows(f, rng, ux, u0, u1, z0, floors, fh, bay=230.0, lit_ratio=0.34):
    w = u1 - u0
    n = max(1, int(w / bay))
    for k in range(floors):
        z = z0 + k * fh
        for i in range(n):
            u = u0 + bay / 2.0 + (w - bay) * i / max(1, n - 1) if n > 1 else (u0 + u1) / 2.0
            r = rng.random()
            mk = "int_upper" if r < lit_ratio else ("glass_upper" if r < 0.6 else "roof_glass")
            ww = min(150.0, bay - 80.0)
            wh = fh - 130.0
            f.box("win_pane", mk, ux + 1.0, u, z + 65.0, z + 65.0 + wh, 2.0, ww)
            # Perimeter frame, not a solid panel over the pane: bottom and top bars butt the pane's
            # edges and the side bars sit just outside it, so the lit window shows through.
            f.box("win_frame", "black_metal", ux + 3.0, u, z + 60.0, z + 65.0, 6.0, ww + 10.0)
            f.box("win_frame", "black_metal", ux + 3.0, u, z + 65.0 + wh, z + 70.0 + wh, 6.0, ww + 10.0)
            for sx in (-1.0, 1.0):
                f.box("win_frame", "black_metal", ux + 3.0, u + sx * (ww / 2.0 + 2.5), z + 65.0,
                      z + 65.0 + wh, 6.0, 5.0)
            f.box("win_sill", "white", ux + 6.0, u, z + 48.0, z + 62.0, 12.0, ww + 24.0)
    bump("upper windows", floors * n)


# ------------------------------------------------------------------ district builders
def build_concert_hall(b, clear, rng, bx0, bx1, by0, by1, what):
    w, d, h = 5200.0, 4600.0, 2200.0
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    s = find_lot(clear, [(cx, cy)], w, d, h, 0.0, what)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = take_name("hall", rng)
    act = rng.choice(NAMES["act"])
    # Auditorium mass in pale stone with a glass slot; fly tower at the back.
    f.box("hall_body", "stone", -600.0, 0.0, 0.0, 1500.0, 2600.0, 3600.0)
    f.box("hall_cornice", "white", -600.0, 0.0, 1500.0, 1560.0, 2700.0, 3700.0)
    f.box("hall_slot", "glass_upper", 701.0, 0.0, 200.0, 1300.0, 4.0, 900.0)
    f.box("hall_tower", "render", -2150.0, 0.0, 0.0, 2100.0, 700.0, 1800.0)
    f.box("hall_tower_cap", "roof_dark", -2150.0, 0.0, 2100.0, 2160.0, 800.0, 1900.0)
    f.text("hall_name", name.upper(), 710.0, 0.0, 1300.0, 0.0, 90.0, (255, 224, 170))
    # Glass foyer across the front, full height, mullion grid, warm interior.
    f.box("foyer_glass", "lobby_glass", 1100.0, 0.0, 0.0, 1150.0, 3.0, 3400.0)
    for i in range(11):
        u = -1700.0 + 340.0 * i
        f.box("foyer_mull", "black_metal", 1102.0, u, 0.0, 1150.0, 8.0, 10.0)
    f.box("foyer_transom", "black_metal", 1102.0, 0.0, 1140.0, 1165.0, 8.0, 3420.0)
    f.box("foyer_floor", "int_floor", 900.0, 0.0, -2.0, 2.0, 400.0, 3400.0)
    f.box("foyer_glow", "glow_warm", 900.0, 0.0, 1120.0, 1150.0, 400.0, 3400.0)
    f.box("foyer_roof", "roof_dark", 900.0, 0.0, 1150.0, 1175.0, 500.0, 3500.0)
    f.box("foyer_desk", "int_wood", 950.0, -800.0, 0.0, 100.0, 80.0, 500.0)
    # Deep canopy on slim columns with a lit soffit.
    f.box("canopy", "black_metal", 1500.0, 0.0, 560.0, 590.0, 800.0, 3200.0)
    f.box("canopy_soffit", "glow_warm", 1500.0, 0.0, 556.0, 560.0, 740.0, 3140.0)
    f.box("canopy_fascia", "brass", 1898.0, 0.0, 552.0, 596.0, 6.0, 3200.0)
    for sx in (-1450.0, 1450.0):
        f.cyl("canopy_col", "steel", 1750.0, sx, 0.0, 560.0, 11.0)
    # Marquee over the doors with the night's act.
    mf = f.sub(1120.0, 0.0)
    marquee(mf, rng, 0.0, 2200.0, 620.0, name, act, blade_mk="neon_amber")
    # Doors: three glazed bays in the foyer glass line.
    for u in (-1000.0, 0.0, 1000.0):
        f.box("hall_door", "glass", 1100.0, u, 0.0, 320.0, 4.0, 220.0)
        f.box("hall_pull", "brass", 1106.0, u + 60.0, 110.0, 115.0, 3.0, 40.0)
    # Plaza: paving, lamps, planters, a lit sign wall.
    pf = f.sub(2250.0, 0.0)
    pave_tiles(b, clear, pf, -350.0, 350.0, -2100.0, 2100.0)
    for lx, ly in ((-250.0, -1800.0), (-250.0, 1800.0), (250.0, -1800.0), (250.0, 1800.0)):
        if spot_ok(clear, pf, lx, ly, 60.0, 60.0, 480.0, what + " plaza lamp") is not None:
            lamp_post(pf, lx, ly, 0.0)
    for lx, ly in ((-150.0, -1200.0), (-150.0, 1200.0)):
        if spot_ok(clear, pf, lx, ly, 210.0, 70.0, 90.0, what + " planter") is not None:
            planter_box(pf, lx, ly, 0.0, 400.0, 130.0)
    f.box("hall_sign_wall", "stone_dark", 2450.0, -1900.0, 0.0, 150.0, 120.0, 900.0)
    f.text("hall_sign", name.upper(), 2515.0, -1900.0, 90.0, 0.0, 60.0, (255, 224, 170))
    f.light("hall_foyer_%s" % what, 900.0, 0.0, 900.0, 9000.0, 2600.0)
    clear.claim(s["cx"] + 1900.0, s["cx"] + 2600.0, s["cy"] - 2100.0, s["cy"] + 2100.0,
                s["base"] - 30.0, s["base"] + 500.0)
    claim_site(clear, s, 20.0)
    log("  %s: concert hall '%s' (%dx%dcm)" % (what, name, int(w), int(d)))
    return True


def build_live_row(b, clear, rng, bx0, bx1, by0, by1, what):
    w, d, h = 5600.0, 2600.0, 1550.0
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    # Depth runs along local x, width along local y: find_lot samples world x/y, so pass (depth, width)
    # and the lot, plinth and site claim all stay in the building's own axes.
    s = find_lot(clear, [(cx, cy)], d, w, h, 0.0, what)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    n = 5
    bw = w / n
    neon = ["neon_pink", "neon_cyan", "neon_amber"]
    for i in range(n):
        u0, u1 = -w / 2.0 + i * bw, -w / 2.0 + (i + 1) * bw
        uc = (u0 + u1) / 2.0
        mk = "render" if i % 2 else "limestone"
        name = take_name("live", rng)
        act = rng.choice(NAMES["act"])
        fx = d / 2.0
        # 3-storey front: lit ground floor room, two lit upper floors, cornice + parapet.
        f.box("live_body", mk, 0.0, uc, 0.0, 430.0, d, bw - 12.0)
        shopfront(f, rng, fx, u0 + 30.0, u1 - 30.0, 0.0, 400.0, interior="int_rest",
                  sign=None)
        f.box("live_stage", "int_wood", fx - 220.0, uc, 0.0, 320.0, 10.0, bw - 160.0)
        f.box("live_bar", "int_wood", fx - 90.0, u0 + 120.0, 0.0, 105.0, 50.0, 200.0)
        upper_windows(f, rng, fx, u0 + 60.0, u1 - 60.0, 470.0, 2, 360.0)
        f.box("live_band", "white", fx + 2.0, uc, 430.0, 470.0, 10.0, bw - 12.0)
        f.box("live_band", "white", fx + 2.0, uc, 1150.0, 1190.0, 10.0, bw - 12.0)
        mf = f.sub(fx, uc)
        marquee(mf, rng, 0.0, min(900.0, bw - 160.0), 440.0, name, act,
                blade_mk=neon[i % len(neon)])
        # Recessed door beside the glass.
        f.box("live_door", "glass", fx, u1 - 130.0, 0.0, 300.0, 4.0, 110.0)
    f.box("live_cornice", "white", 0.0, 0.0, 1190.0, 1250.0, d + 30.0, w + 30.0)
    f.box("live_parapet", "roof_grey", 0.0, 0.0, 1250.0, 1330.0, d, w)
    f.box("live_coping", "white", 0.0, 0.0, 1330.0, 1346.0, d + 10.0, w + 10.0)
    # Roof plant set back behind a screen.
    f.box("live_screen", "roof_metal", 0.0, 0.0, 1330.0, 1420.0, 1600.0, w - 400.0)
    for i in range(3):
        f.box("live_hvac", "roof_grey", -400.0 + i * 400.0, 0.0, 1330.0, 1480.0, 220.0, 160.0)
    # White piers between the rooms so the street wall reads as one arcade, not slots.
    for i in range(n - 1):
        f.box("live_pier", "white", fx + 1.0, -w / 2.0 + (i + 1) * bw, 0.0, 1190.0, 8.0, 24.0)
    # Forecourt: paving, tables, festoon lines back to the kerb.
    ff = f.sub(d / 2.0 + 700.0, 0.0)
    pave_tiles(b, clear, ff, -700.0, 700.0, -w / 2.0, w / 2.0)
    for i in range(n):
        uc = -w / 2.0 + (i + 0.5) * bw
        if spot_ok(clear, ff, 0.0, uc, 90.0, 90.0, 260.0, what + " cafe set") is not None:
            cafe_set(ff, rng, 0.0, uc, 14.0)
    for u in (-w / 4.0, w / 4.0):
        festoon(ff, rng, -300.0, u - 500.0, 500.0, u + 500.0, 0.0)
    clear.claim(s["cx"] + d / 2.0, s["cx"] + d / 2.0 + 1400.0, s["cy"] - w / 2.0, s["cy"] + w / 2.0,
                s["base"] - 30.0, s["base"] + 500.0)
    claim_site(clear, s, 20.0)
    log("  %s: live music row, %d rooms" % (what, n))
    return True


def build_jazz_club(b, clear, rng, bx0, bx1, by0, by1, what):
    w, d, h = 3400.0, 2600.0, 950.0
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    # Depth along local x, width along local y: give find_lot (depth, width) so lot, plinth and claim match.
    s = find_lot(clear, [(cx, cy)], d, w, h, 0.0, what)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = take_name("jazz", rng)
    fx = d / 2.0
    f.box("jazz_body", "limestone", 0.0, 0.0, 0.0, 780.0, d, w)
    f.box("jazz_base", "stone_dark", 0.0, 0.0, 0.0, 120.0, d + 16.0, w + 16.0)
    shopfront(f, rng, fx, -w / 2.0 + 60.0, w / 2.0 - 60.0, 0.0, 380.0, interior="int_cafe",
              sign=name, sign_rgb=(170, 220, 255))
    # Listening room glow: booths and a low stage read through the glass.
    f.box("jazz_stage", "int_wood", fx - 190.0, -500.0, 0.0, 60.0, 120.0, 700.0)
    for i in range(3):
        u = -200.0 + i * 320.0
        f.box("jazz_table", "table_top", fx - 130.0, u, 70.0, 74.0, 70.0, 70.0)
        f.box("jazz_glow", "bulb_amber", fx - 130.0, u, 110.0, 130.0, 8.0, 8.0)
    upper_windows(f, rng, fx, -w / 2.0 + 200.0, w / 2.0 - 200.0, 430.0, 1, 350.0, lit_ratio=0.5)
    f.box("jazz_cornice", "white", 0.0, 0.0, 780.0, 830.0, d + 20.0, w + 20.0)
    f.box("jazz_parapet", "roof_grey", 0.0, 0.0, 830.0, 900.0, d, w)
    f.box("jazz_coping", "white", 0.0, 0.0, 900.0, 916.0, d + 10.0, w + 10.0)
    mf = f.sub(fx, 0.0)
    marquee(mf, rng, 0.0, 1500.0, 520.0, name, "LATE SET EVERY NIGHT", blade_mk="neon_cyan")
    f.box("jazz_door", "glass", fx, w / 2.0 - 260.0, 0.0, 300.0, 4.0, 120.0)
    f.box("jazz_pull", "brass", fx + 6.0, w / 2.0 - 230.0, 105.0, 110.0, 3.0, 36.0)
    # Forecourt: planters, tables under a festoon line, lantern by the door.
    ff = f.sub(d / 2.0 + 650.0, 0.0)
    pave_tiles(b, clear, ff, -650.0, 650.0, -w / 2.0, w / 2.0)
    for u in (-900.0, 900.0):
        if spot_ok(clear, ff, 0.0, u, 90.0, 90.0, 260.0, what + " cafe set") is not None:
            cafe_set(ff, rng, 0.0, u, 14.0)
    for u in (-w / 2.0 + 150.0, w / 2.0 - 150.0):
        if spot_ok(clear, ff, -400.0, u, 110.0, 70.0, 90.0, what + " planter") is not None:
            planter_box(ff, -400.0, u, 0.0, 220.0, 130.0)
    festoon(ff, rng, -500.0, -1100.0, 500.0, 1100.0, 0.0)
    f.light("jazz_door_%s" % what, fx + 200.0, w / 2.0 - 260.0, 420.0, 2500.0, 1200.0,
            (170, 210, 255))
    clear.claim(s["cx"] + d / 2.0, s["cx"] + d / 2.0 + 1300.0, s["cy"] - w / 2.0, s["cy"] + w / 2.0,
                s["base"] - 30.0, s["base"] + 500.0)
    claim_site(clear, s, 20.0)
    log("  %s: jazz club '%s'" % (what, name))
    return True


def build_record_row(b, clear, rng, bx0, bx1, by0, by1, what):
    w, d, h = 4800.0, 2400.0, 950.0
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    # Depth along local x, width along local y: give find_lot (depth, width) so lot, plinth and claim match.
    s = find_lot(clear, [(cx, cy)], d, w, h, 0.0, what)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    n = 4
    bw = w / n
    awns = ["awning_red", "awning_green", "awning_terra"]
    for i in range(n):
        u0, u1 = -w / 2.0 + i * bw, -w / 2.0 + (i + 1) * bw
        uc = (u0 + u1) / 2.0
        mk = "render" if i % 2 else "stone"
        name = take_name("record", rng)
        fx = d / 2.0
        f.box("rec_body", mk, 0.0, uc, 0.0, 760.0, d, bw - 12.0)
        shopfront(f, rng, fx, u0 + 30.0, u1 - 30.0, 0.0, 360.0, interior="int_shop",
                  sign=None)
        # Sleeve walls: three shelf levels read through the display glass, sleeves standing on them.
        for k in range(3):
            sz0 = 60.0 + k * 95.0
            f.box("rec_shelf", "int_wood", fx - 60.0, uc, sz0, sz0 + 3.0, 40.0, bw - 240.0)
            for m in range(6):
                u = u0 + 170.0 + m * ((bw - 340.0) / 5.0)
                f.box("rec_sleeve", "sign_black", fx - 60.0, u, sz0 + 3.0, sz0 + 38.0, 34.0, 30.0)
        # Striped awning over the glass on a face frame.
        af = f.sub(fx, uc)
        p = math.radians(20.0)
        proj, aw = 150.0, bw - 160.0
        ln = proj / math.cos(p)
        zf = 400.0 - math.tan(p) * proj
        af.boxc("rec_awning", awns[i % len(awns)], proj / 2.0, 0.0, 400.0 - math.tan(p) * proj / 2.0,
                ln, aw, 3.0, pitch=-20.0)
        af.box("rec_valance", awns[i % len(awns)], proj, 0.0, zf - 28.0, zf, 2.0, aw)
        af.text("rec_shop_%d" % i, name, proj + 2.0, 0.0, zf - 14.0, 0.0, 22.0, (255, 235, 200))
        for sgn in (-1.0, 1.0):
            af.boxc("rec_arm", "black_metal", proj / 2.0, sgn * (aw / 2.0 - 6.0),
                    400.0 - math.tan(p) * proj / 2.0 - 14.0, ln, 2.5, 2.5, pitch=-20.0)
        upper_windows(f, rng, fx, u0 + 80.0, u1 - 80.0, 430.0, 1, 330.0, lit_ratio=0.4)
        # Blade sign: dark panel with neon edge strips on both faces (names live on the signband).
        bu = u1 - 120.0
        f.box("rec_blade", "sign_black", fx + 60.0, bu, 480.0, 700.0, 60.0, 12.0)
        for sy in (7.0, -7.0):
            f.box("rec_blade_neon", "neon_amber", fx + 60.0, bu + sy, 490.0, 690.0, 6.0, 2.0)
        f.box("rec_blade_cap", "glow_white", fx + 60.0, bu, 700.0, 710.0, 64.0, 16.0)
    f.box("rec_cornice", "white", 0.0, 0.0, 760.0, 810.0, d + 20.0, w + 20.0)
    f.box("rec_parapet", "roof_grey", 0.0, 0.0, 810.0, 880.0, d, w)
    f.box("rec_coping", "white", 0.0, 0.0, 880.0, 896.0, d + 10.0, w + 10.0)
    ff = f.sub(d / 2.0 + 600.0, 0.0)
    pave_tiles(b, clear, ff, -600.0, 600.0, -w / 2.0, w / 2.0)
    for i in range(n):
        uc = -w / 2.0 + (i + 0.5) * bw
        if spot_ok(clear, ff, 100.0, uc, 110.0, 70.0, 90.0, what + " planter") is not None:
            planter_box(ff, 100.0, uc, 0.0, 220.0, 130.0)
    clear.claim(s["cx"] + d / 2.0, s["cx"] + d / 2.0 + 1200.0, s["cy"] - w / 2.0, s["cy"] + w / 2.0,
                s["base"] - 30.0, s["base"] + 500.0)
    claim_site(clear, s, 20.0)
    log("  %s: record store row, %d shops" % (what, n))
    return True


def build_lofts(b, clear, rng, bx0, bx1, by0, by1, what):
    w, d, h = 4200.0, 2800.0, 3050.0
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    # Depth along local x, width along local y: give find_lot (depth, width) so lot, plinth and claim match.
    s = find_lot(clear, [(cx, cy)], d, w, h, 0.0, what)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    name = take_name("loft", rng)
    cafe = take_name("cafe", rng)
    fx = d / 2.0
    floors, fh = 8, 330.0
    top = floors * fh
    f.box("loft_body", "render", 0.0, 0.0, 0.0, top, d, w)
    f.box("loft_base", "stone_dark", 0.0, 0.0, 0.0, 120.0, d + 16.0, w + 16.0)
    # Ground floor: shops and a cafe with lit fronts.
    shopfront(f, rng, fx, -w / 2.0 + 40.0, -200.0, 0.0, 380.0, interior="int_shop",
              sign=name, sign_rgb=(255, 235, 200))
    shopfront(f, rng, fx, 200.0, w / 2.0 - 40.0, 0.0, 380.0, interior="int_cafe",
              sign=cafe, sign_rgb=(255, 214, 150))
    f.box("loft_entry", "glass", fx, 0.0, 0.0, 320.0, 4.0, 320.0)
    f.box("loft_entry_head", "brass", fx + 4.0, 0.0, 320.0, 350.0, 8.0, 340.0)
    upper_windows(f, rng, fx, -w / 2.0 + 120.0, w / 2.0 - 120.0, 420.0, floors - 1, fh,
                  lit_ratio=0.4)
    # Shallow balconies with metal rails on every other bay.
    n = max(2, int((w - 240.0) / 600.0))
    for k in range(1, floors):
        z = 420.0 + (k - 1) * fh
        for i in range(n):
            if (i + k) % 2:
                continue
            u = -w / 2.0 + 300.0 + (w - 600.0) * i / max(1, n - 1)
            f.box("loft_balc", "concrete", fx + 55.0, u, z, z + 14.0, 130.0, 260.0)
            f.box("loft_rail_base", "black_metal", fx + 115.0, u, z + 14.0, z + 20.0, 5.0, 260.0)
            f.box("loft_rail_top", "black_metal", fx + 115.0, u, z + 94.0, z + 100.0, 5.0, 260.0)
            for m in range(5):
                f.box("loft_rail_bar", "black_metal", fx + 115.0, u - 120.0 + m * 60.0, z + 20.0,
                      z + 94.0, 3.0, 3.0)
            for s2 in (-1.0, 1.0):
                f.box("loft_rail_side", "black_metal", fx + 60.0, u + s2 * 128.0, z + 14.0, z + 100.0,
                      125.0, 4.0)
    # Set-back top floor with a roof terrace: grey roof deck, parapet ring with white coping,
    # limestone crown, terrace paving, and plant set on the deck.
    f.box("loft_roof", "roof_grey", 0.0, 0.0, top, top + 12.0, d - 20.0, w - 20.0)
    for sxx in (-1.0, 1.0):
        f.box("loft_parapet", "render", sxx * (d / 2.0 - 30.0), 0.0, top, top + 90.0, 60.0, w)
        f.box("loft_coping", "white", sxx * (d / 2.0 - 30.0), 0.0, top + 90.0, top + 108.0, 70.0, w)
    for syy in (-1.0, 1.0):
        f.box("loft_parapet", "render", 0.0, syy * (w / 2.0 - 30.0), top, top + 90.0, d - 120.0, 60.0)
        f.box("loft_coping", "white", 0.0, syy * (w / 2.0 - 30.0), top + 90.0, top + 108.0,
              d - 120.0, 70.0)
    f.box("loft_crown", "limestone", -700.0, 0.0, top, top + 300.0, 1400.0, 2000.0)
    f.box("loft_crown_glass", "roof_glass", 1.0, 0.0, top + 40.0, top + 260.0, 4.0, 1900.0)
    f.box("loft_terrace", "path", 800.0, 0.0, top + 12.0, top + 24.0, 1100.0, 2000.0)
    for vy in (-1500.0, 1500.0):
        f.box("loft_vent", "roof_metal", 1100.0, vy, top + 12.0, top + 162.0, 200.0, 200.0)
    f.text("loft_name", name.upper(), 8.0, 0.0, top + 140.0, 0.0, 70.0, (255, 235, 200))
    ff = f.sub(d / 2.0 + 600.0, 0.0)
    pave_tiles(b, clear, ff, -600.0, 600.0, -w / 2.0, w / 2.0)
    if spot_ok(clear, ff, 0.0, -w / 4.0, 90.0, 90.0, 260.0, what + " cafe set") is not None:
        cafe_set(ff, rng, 0.0, -w / 4.0, 14.0)
    if spot_ok(clear, ff, 0.0, w / 4.0, 90.0, 90.0, 260.0, what + " cafe set") is not None:
        cafe_set(ff, rng, 0.0, w / 4.0, 14.0)
    clear.claim(s["cx"] + d / 2.0, s["cx"] + d / 2.0 + 1200.0, s["cy"] - w / 2.0, s["cy"] + w / 2.0,
                s["base"] - 30.0, s["base"] + 500.0)
    claim_site(clear, s, 20.0)
    log("  %s: music lofts '%s' (%d floors)" % (what, name, floors))
    return True


def build_park(b, clear, rng, bx0, bx1, by0, by1, what, hangout=False):
    w, d = (bx1 - bx0) - 2 * OP.EDGE_KEEP, (by1 - by0) - 2 * OP.EDGE_KEEP
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    gs = sample_ground(clear, cx, cy, w, d)
    if gs is None:
        log("skip %s: no ground" % what)
        return False
    if gs[1] - gs[0] > OP.SLOPE_BUILD:
        log("skip %s: ground varies more than %.0f cm" % (what, OP.SLOPE_BUILD))
        return False
    mn, mx = gs
    base = mx + Z_STEP
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, 0.0)
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + 1500.0)
    if why is not None:
        log("skip %s: blocked by %s" % (what, why))
        return False
    f = Frame(b, cx, cy, base, 0.0)
    name = take_name("park", rng)
    # Lawn beds with stone kerbs (edges overlapping the paths so no bare strip shows),
    # crossing paths, then the bandshell.
    for qx, qy in ((-1.0, -1.0), (-1.0, 1.0), (1.0, -1.0), (1.0, 1.0)):
        lx, ly = qx * w / 4.0, qy * d / 4.0
        f.box("park_kerb", "stone_dark", lx, ly, -30.0, 6.0, w / 2.0 - 100.0, d / 2.0 - 100.0)
        f.box("park_lawn", "lawn", lx, ly, 6.5, 10.5, w / 2.0 - 140.0, d / 2.0 - 140.0)
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -200.0, 200.0, mk="path")
    pave_tiles(b, clear, f, -200.0, 200.0, -d / 2.0, d / 2.0, mk="path")
    # Bandshell: a curved shell of seven panels wrapping the back of a stage, lawn in front.
    shx, shy = 0.0, -d / 2.0 + 900.0
    shw = 1800.0
    f.box("band_stage", "int_floor", shx, shy, 0.0, 90.0, 900.0, shw)
    f.box("band_back", "render", shx - 480.0, shy, 90.0, 1250.0, 30.0, shw)
    f.box("band_back_glow", "glow_warm", shx - 460.0, shy, 120.0, 660.0, 4.0, shw - 120.0)
    for i in range(7):
        a_deg = 120.0 + i * 20.0
        r = math.radians(a_deg)
        f.box("band_shell", "white", shx + math.cos(r) * 900.0, shy + math.sin(r) * 900.0,
              90.0, 1250.0, 60.0, 520.0, yaw=a_deg)
    f.box("band_roof", "roof_dark", shx - 300.0, shy, 1260.0, 1320.0, 1800.0, 1700.0)
    for sx2, sy2 in ((500.0, 800.0), (500.0, -800.0)):
        f.box("band_post", "steel", shx + sx2, shy + sy2, 0.0, 1260.0, 24.0, 24.0)
    f.text("band_name", name.upper(), shx - 450.0, shy, 850.0, 0.0, 70.0, (255, 235, 200))
    f.light("band_light_%s" % what, shx, shy, 1100.0, 6000.0, 2200.0)
    if hangout:
        # Job 316: claim the bandshell's footprint before the terraces below are checked, so no
        # terrace lands through the stage, shell or roof (their pieces are queued above but are not
        # in the level yet, so the terrace checks cannot see them). The box covers the stage, the
        # shell arc, the roof and the posts (x -580..580, y -1600..400); the outer allee trees stand
        # clear of it and keep their spots.
        wx, wy = f.world(0.0, -600.0)
        hx0, hx1, hy0, hy1 = rect_bounds(wx, wy, 1160.0, 2000.0, 0.0)
        clear.claim(hx0, hx1, hy0, hy1, mn - PLINTH_BELOW, base + 1500.0)
        hangout_terraces(b, clear, rng, cx, cy, base, what)
    # Allee trees, benches, lamps, planters round the lawns.
    for i in range(6):
        u = -w / 2.0 + 800.0 + (w - 1600.0) * i / 5.0
        for ly in (d / 4.0, -d / 4.0):
            if spot_ok(clear, f, u, ly + (300.0 if ly > 0 else -300.0), 90.0, 90.0, 900.0,
                       what + " park tree") is not None:
                tree(f, rng, u, ly + (300.0 if ly > 0 else -300.0), 0.0,
                     rng.uniform(650.0, 900.0))
    for lx, ly, yaw in ((-w / 4.0, 500.0, 0.0), (w / 4.0, -500.0, 180.0),
                        (-w / 4.0, -500.0, 180.0), (w / 4.0, 500.0, 0.0)):
        if spot_ok(clear, f, lx, ly, 100.0, 60.0, 120.0, what + " bench") is not None:
            bench(f, lx, ly, 10.0, yaw)
    for lx, ly in ((-w / 2.0 + 500.0, -d / 2.0 + 500.0), (w / 2.0 - 500.0, -d / 2.0 + 500.0),
                   (-w / 2.0 + 500.0, d / 2.0 - 500.0), (w / 2.0 - 500.0, d / 2.0 - 500.0)):
        if spot_ok(clear, f, lx, ly, 60.0, 60.0, 480.0, what + " park lamp") is not None:
            lamp_post(f, lx, ly, 10.0)
    clear.claim(x0, x1, y0, y1, mn - PLINTH_BELOW, base + 1500.0)
    log("  %s: park '%s' with bandshell" % (what, name))
    return True


HANGOUT_H = 500.0


def hangout_terrace(b, clear, cx, cy, lx, ly, yaw, w, d, base, what):
    """One paved hangout terrace at park-local (lx, ly), turned yaw, w by d cm: the ground is sampled
    over the pad, the whole footprint is checked and claimed, then a stone-rimmed pad whose top sits
    12 cm over the park base (just above the lawn tops, so no lawn pokes through and no surface
    flickers). Returns its frame (z 0 the pad top), or None (logged)."""
    wx, wy = rel(cx, cy, 0.0, lx, ly)
    gs = sample_ground(clear, wx, wy, w, d, yaw)
    if gs is None:
        log("skip %s terrace: no ground" % what)
        return None
    if gs[1] - gs[0] > 100.0:
        log("skip %s terrace: ground varies more than 100 cm under it" % what)
        return None
    top = base + 12.0
    x0, x1, y0, y1 = rect_bounds(wx, wy, w + 80.0, d + 80.0, yaw)
    # Clamp the claim's bottom so the box never inverts where the ground runs high (is_clear
    # normalises its box but claim does not).
    zc0 = min(gs[0] - 100.0, top + HANGOUT_H - 30.0)
    if not clear.is_clear(x0, x1, y0, y1, zc0, top + HANGOUT_H, margin=10.0,
                           what="%s terrace" % what):
        return None
    clear.claim(x0, x1, y0, y1, zc0, top + HANGOUT_H)
    tf = Frame(b, wx, wy, top, yaw)
    # The rim and pad run from below the lowest sampled ground (or 30 cm under the pad top,
    # whichever is lower, so the boxes never invert where the ground runs high) to just under
    # and at the pad top.
    zbot = min(gs[0] - 100.0, top - 30.0) - top
    tf.box("hangout_rim", "stone_dark", 0.0, 0.0, zbot, -2.0, w + 16.0, d + 16.0)
    tf.box("hangout_pad", "pavers", 0.0, 0.0, zbot, 0.0, w, d)
    bump("hangout terraces")
    return tf


def cafe_kiosk(tf, rng, name):
    """A cafe/bar kiosk on its terrace (frame tf, z 0 the pad top), its serving front facing +x of
    tf: white walls round an open front, a dark counter with stools, back-bar shelves with bottles, a
    worktop and fridge inside, a lit name sign, a menu board and hanging lanterns over the counter."""
    kf = tf.sub(-80.0, 0.0)
    kf.box("kiosk_base", "white", 0.0, 0.0, -2.0, 12.0, 560.0, 840.0)
    kf.box("kiosk_wall", "white", -250.0, 0.0, 12.0, 315.0, 20.0, 800.0)
    for sy in (-390.0, 390.0):
        kf.box("kiosk_wall", "white", -30.0, sy, 12.0, 315.0, 420.0, 20.0)
    kf.box("kiosk_counter", "white", 190.0, 0.0, 12.0, 105.0, 70.0, 760.0)
    kf.box("kiosk_counter_top", "black_metal", 190.0, 0.0, 105.0, 118.0, 110.0, 760.0)
    for sy in (-250.0, 0.0, 250.0):
        kf.box("kiosk_counter_panel", "sign_black", 227.0, sy, 25.0, 95.0, 4.0, 180.0)
    for sy in (-360.0, 360.0):
        kf.box("kiosk_post", "black_metal", 235.0, sy, 12.0, 315.0, 18.0, 18.0)
    kf.box("kiosk_roof", "white", -20.0, 0.0, 315.0, 337.0, 540.0, 860.0)
    kf.box("kiosk_fascia", "sign_black", 254.0, 0.0, 315.0, 327.0, 8.0, 864.0)
    kf.box("kiosk_soffit", "glow_warm", 40.0, 0.0, 308.0, 315.0, 340.0, 720.0)
    for sy in (-260.0, 260.0):
        kf.box("kiosk_sign_post", "black_metal", 245.0, sy, 337.0, 368.0, 10.0, 10.0)
    kf.box("kiosk_sign", "sign_black", 249.0, 0.0, 330.0, 372.0, 6.0, 560.0)
    kf.text("kiosk_name", name.upper(), 255.0, 0.0, 351.0, 0.0, 26.0, (255, 214, 150))
    kf.box("kiosk_menu", "sign_black", -238.0, 0.0, 258.0, 305.0, 4.0, 420.0)
    kf.text("kiosk_menu_text", "COFFEE TEA WINE", -232.0, 0.0, 281.0, 0.0, 22.0, (255, 235, 200))
    kf.box("kiosk_worktop", "white", -120.0, 0.0, 86.0, 100.0, 120.0, 480.0)
    kf.box("kiosk_fridge", "steel", -165.0, 305.0, 12.0, 165.0, 130.0, 130.0)
    for z0 in (145.0, 215.0):
        kf.box("kiosk_shelf", "steel", -205.0, 0.0, z0, z0 + 7.0, 45.0, 480.0)
        for sy in (-180.0, 180.0):
            kf.box("kiosk_bracket", "black_metal", -228.0, sy, z0 - 20.0, z0, 26.0, 8.0)
        y = -210.0
        while y <= 210.0:
            if rng.random() > 0.25:
                kf.cyl("kiosk_bottle", rng.choice(("glass", "int_upper")), -205.0, y, z0 + 7.0,
                       z0 + 37.0, 6.0)
            y += 60.0
    for ly in (-220.0, 0.0, 220.0):
        kf.cyl("kiosk_lantern_stem", "black_metal", 190.0, ly, 300.0, 308.0, 2.0)
        kf.cyl("kiosk_lantern", "bulb_warm", 190.0, ly, 275.0, 300.0, 10.0)
    kf.light("kiosk_light", 190.0, 0.0, 270.0, 400.0, 700.0, (255, 214, 170))
    for sy in (-270.0, -90.0, 90.0, 270.0):
        kf.cyl("stool_foot", "black_metal", 335.0, sy, 0.0, 6.0, 20.0)
        kf.cyl("stool_stem", "steel", 335.0, sy, 6.0, 64.0, 3.5)
        kf.cyl("stool_seat", "black_metal", 335.0, sy, 64.0, 74.0, 24.0)
    bump("kiosks")
    bump("bar stools", 4)


def fire_lounge(tf, rng, lx, ly, z0):
    """A fire-pit lounge on the terrace: a stone pit with glowing coals, four low cushioned seats
    round it facing the fire, and a warm light over it."""
    tf.cyl("fire_pit", "stone_dark", lx, ly, z0, z0 + 40.0, 70.0)
    tf.cyl("fire_coals", "glow_warm", lx, ly, z0 + 40.0, z0 + 43.0, 50.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        dx, dy = rel(0.0, 0.0, a, 190.0, 0.0)
        sf = tf.sub(lx + dx, ly + dy, a + 180.0, z0)
        sf.box("fire_seat", "black_metal", 0.0, 0.0, 0.0, 42.0, 100.0, 100.0)
        sf.box("fire_cushion", "awning_red", 0.0, 0.0, 42.0, 52.0, 92.0, 92.0)
        sf.box("fire_back", "black_metal", -49.0, 0.0, 42.0, 100.0, 6.0, 100.0)
    tf.light("fire_light", lx, ly, z0 + 120.0, 500.0, 800.0, (255, 170, 110))
    _ = rng
    bump("fire lounges")


def pergola(tf, w, d):
    """A slim black pergola over a terrace: four posts at the corners, a beam on each long side and
    slats across for shade."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            tf.box("pergola_post", "black_metal", sx * (w / 2.0 - 70.0), sy * (d / 2.0 - 70.0),
                   0.0, 260.0, 9.0, 9.0)
    for sy in (-1.0, 1.0):
        tf.box("pergola_beam", "black_metal", 0.0, sy * (d / 2.0 - 70.0), 260.0, 274.0, w - 80.0,
               9.0)
    n = 7
    for k in range(n):
        tf.box("pergola_slat", "black_metal", -w / 2.0 + 70.0 + (w - 140.0) * k / (n - 1), 0.0,
               274.0, 284.0, 8.0, d - 80.0)
    bump("pergolas")


def umbrella(tf, lx, ly, z0):
    """A cream market umbrella over a table: a slim pole and a faceted canopy with a brass finial."""
    tf.cyl("umb_pole", "black_metal", lx, ly, z0, z0 + 230.0, 3.0)
    tf.cone("umb_canopy", "umbrella", lx, ly, z0 + 200.0, z0 + 300.0, 150.0)
    tf.cyl("umb_finial", "brass", lx, ly, z0 + 300.0, z0 + 312.0, 3.0)
    bump("umbrellas")


def litter_bin(tf, lx, ly, z0):
    tf.cyl("bin_body", "black_metal", lx, ly, z0, z0 + 75.0, 26.0)
    tf.cyl("bin_lid", "stone_dark", lx, ly, z0 + 75.0, z0 + 80.0, 28.0)
    bump("litter bins")


def hangout_terraces(b, clear, rng, cx, cy, base, what):
    """The job 316 hangout layer for the parking block: one cafe/bar kiosk facing the nearest park
    path, one fire-pit lounge, one pergola-shaded bistro terrace with festoon lights, and two cafe
    seating clusters with umbrellas, each on its own checked terrace from a list of candidate spots
    (first clear spot wins, the rest are skipped and logged). Returns how many were placed."""
    placed = []

    def try_kind(kind, candidates, target):
        n = 0
        for lx, ly, yaw, w, d in candidates:
            if n >= target:
                break
            tf = hangout_terrace(b, clear, cx, cy, lx, ly, yaw, w, d, base, "%s %s" % (what, kind))
            if tf is None:
                continue
            if kind == "kiosk":
                cafe_kiosk(tf, rng, take_name("cafe", rng))
                planter_box(tf, -w / 2.0 + 130.0, d / 2.0 - 130.0, 0.0, 220.0, 130.0)
                planter_box(tf, -w / 2.0 + 130.0, -d / 2.0 + 130.0, 0.0, 220.0, 130.0)
                lamp_post(tf, w / 2.0 - 90.0, -d / 2.0 + 90.0, 0.0)
            elif kind == "fire lounge":
                fire_lounge(tf, rng, 0.0, 0.0, 0.0)
                lamp_post(tf, w / 2.0 - 90.0, d / 2.0 - 90.0, 0.0)
                planter_box(tf, -w / 2.0 + 130.0, d / 2.0 - 130.0, 0.0, 220.0, 130.0)
                litter_bin(tf, w / 2.0 - 90.0, -d / 2.0 + 90.0, 0.0)
            elif kind == "pergola terrace":
                pergola(tf, w, d)
                cafe_set(tf, rng, -200.0, -180.0, 0.0)
                cafe_set(tf, rng, 220.0, 200.0, 0.0)
                # Festoon poles stand inside the pergola's corner posts, clear of the tables.
                festoon(tf, rng, -w / 2.0 + 220.0, -d / 2.0 + 220.0, w / 2.0 - 220.0,
                        d / 2.0 - 220.0, 0.0)
                litter_bin(tf, -w / 2.0 + 90.0, 0.0, 0.0)
            else:
                cafe_set(tf, rng, -200.0, -200.0, 0.0, chairs=3)
                umbrella(tf, -200.0, -200.0, 0.0)
                cafe_set(tf, rng, 240.0, 220.0, 0.0, chairs=2)
                bench(tf, -w / 2.0 + 120.0, 120.0, 0.0, 180.0)
                lamp_post(tf, w / 2.0 - 90.0, -d / 2.0 + 90.0, 0.0)
                planter_box(tf, -w / 2.0 + 130.0, -d / 2.0 + 130.0, 0.0, 220.0, 130.0)
                litter_bin(tf, w / 2.0 - 90.0, d / 2.0 - 90.0, 0.0)
            n += 1
            placed.append(kind)
            log("  hangout plaza %s: %s terrace at local (%.0f, %.0f)" % (what, kind, lx, ly))
        return n

    # Kiosk fronts (+x of its terrace frame) face the nearest park path: south toward the cross path
    # for the north spots (yaw -90) and north for the south spots (yaw 90). First choices form a
    # ring round the park content (kiosk east, fire west, pergola north, cafes south-east/west) so
    # all five fit without their claims colliding.
    try_kind("kiosk", [(2200.0, 900.0, -90.0, 1100.0, 1400.0),
                       (-2200.0, 900.0, -90.0, 1100.0, 1400.0),
                       (2200.0, -900.0, 90.0, 1100.0, 1400.0),
                       (-2200.0, -900.0, 90.0, 1100.0, 1400.0)], 1)
    try_kind("fire lounge", [(-2200.0, 1100.0, 0.0, 1100.0, 1100.0),
                             (2200.0, -2200.0, 0.0, 1100.0, 1100.0),
                             (-2200.0, -2200.0, 0.0, 1100.0, 1100.0),
                             (-2200.0, 2200.0, 0.0, 1100.0, 1100.0),
                             (2200.0, 2200.0, 0.0, 1100.0, 1100.0)], 1)
    try_kind("pergola terrace", [(0.0, 2200.0, 0.0, 1200.0, 1200.0),
                                 (2100.0, 2100.0, 0.0, 1200.0, 1200.0),
                                 (-2100.0, 2100.0, 0.0, 1200.0, 1200.0),
                                 (0.0, -2200.0, 0.0, 1200.0, 1200.0)], 1)
    try_kind("cafe seating", [(2200.0, -1300.0, 0.0, 1100.0, 1100.0),
                              (-2200.0, -1300.0, 0.0, 1100.0, 1100.0),
                              (-2200.0, 2200.0, 0.0, 1100.0, 1100.0),
                              (2200.0, 2200.0, 0.0, 1100.0, 1100.0),
                              (900.0, -2200.0, 0.0, 1100.0, 1100.0),
                              (-900.0, -2200.0, 0.0, 1100.0, 1100.0)], 2)
    log("  hangout plaza %s: %d of 5 places built (%s)" % (what, len(placed), ", ".join(placed)
                                                           or "none"))
    return len(placed)


def build_hangout_plaza(b, clear, rng, bx0, bx1, by0, by1, what):
    """Job 316: the `parking` block as a hangout plaza, no garage. The script's own park builder puts
    in the lawns, paths, bandshell, trees, benches, lamps and planters, with the kiosk and seating
    terraces (hangout_terraces) placed after the bandshell claim and before the trees so the trees
    are checked around them. If the park itself will not fit, the terraces are still tried on their
    own spots in the block."""
    if build_park(b, clear, rng, bx0, bx1, by0, by1, what, hangout=True):
        log("  %s: hangout plaza (park with kiosk and seating terraces, no garage)" % what)
        return True
    log("  %s: park would not fit, trying the terraces on their own" % what)
    cx, cy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    gs = sample_ground(clear, cx, cy, 2000.0, 2000.0)
    if gs is None:
        log("skip %s: no ground" % what)
        return False
    if hangout_terraces(b, clear, rng, cx, cy, gs[1] + Z_STEP, what):
        return True
    return False


BUILDERS = {
    "concert_hall": build_concert_hall,
    "live_music_row": build_live_row,
    "jazz_club": build_jazz_club,
    "record_store_row": build_record_row,
    "music_lofts": build_lofts,
    "park": build_park,
    "parking": build_hangout_plaza,
}


def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log("removed %d old %s actors" % (removed, P))

    blocks = DP.theme_blocks("music")
    log("district blocks: %s" % ", ".join(blocks))
    centre = DP.DISTRICTS["music"]["centre"]

    def dist(b):
        x0, x1, y0, y1 = OP.block(b)
        return math.hypot((x0 + x1) / 2.0 - centre[0], (y0 + y1) / 2.0 - centre[1])

    ordered = sorted(blocks, key=dist)
    uses = ["live_music_row", "live_music_row", "jazz_club", "record_store_row",
            "music_lofts", "park", "parking"]
    plan = [(ordered[0], "concert_hall")]
    rest = ordered[1:]
    s_rng = random.Random(sum(OP.seed(b) for b in blocks))
    s_rng.shuffle(uses)
    s_rng.shuffle(rest)
    for b, u in zip(rest, uses):
        plan.append((b, u))
    for b in rest[len(uses):]:
        log("skip block %s: no use left in the theme deal" % b)
        SKIPPED.append(b)

    total = Batch()
    built = {}
    for block, use in plan:
        rng = random.Random(OP.seed(block))
        x0, x1, y0, y1 = OP.block(block)
        bx0, bx1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
        by0, by1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
        what = "%s %s" % (block, use)
        b = Batch()
        try:
            ok = BUILDERS[use](b, clear, rng, bx0, bx1, by0, by1, what)
        except Exception:  # noqa: BLE001
            log("FAILED %s:\n%s" % (what, traceback.format_exc()))
            SKIPPED.append(what)
            continue
        if ok:
            total.merge(b)
            built[use] = built.get(use, 0) + 1
            bump("blocks built")
        else:
            SKIPPED.append(what)
    total.flush()
    for k in sorted(COUNT):
        log("count %s: %d" % (k, COUNT[k]))
    log("built uses: %s" % ", ".join("%s x%d" % (k, v) for k, v in sorted(built.items())))
    if SKIPPED:
        log("skipped (%d): %s" % (len(SKIPPED), "; ".join(SKIPPED)))
    else:
        log("skipped none")


try:
    main()
except Exception:  # noqa: BLE001
    log("FATAL:\n" + traceback.format_exc())

with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
