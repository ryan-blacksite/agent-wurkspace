"""northwest_life: Northwest street life (job 90 of the office swarm, re-issued Dec 13 as northwest_life_r).

SWARM.md job table, row 90, word for word:
"Northwest street life: street parking, bus stops, cafe terraces, a playground" (label prefix nwl_,
folder City/Outskirts/Northwest/Life; needs 38, 83).

SWARM.md, "Wave 2 (Dec 12 night): jobs 80-111", the layer that binds this job, word for word:
"2. **Streets and blocks (87-93):** street life, parks and buses on top of the buildings. Stand everything on
`clear.ground(x, y)`, stay off the asphalt except parked and moving cars, and keep kerbs and crossings clear."
"Needs here is the PC's run order, not a reason to wait: write the script now. Every job keeps the usual rules:
additions only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands."

SWARM.md, "Themes for 35, 37, 38 and 39", the Northwest theme this job dresses, word for word:
"- **38 Northwest (Dec 12, Eli):** the bridge between downtown and the outskirts. Build on
  `district_plan.theme_blocks("northwest")` with `THEMES["northwest"]`: 6-12 storey apartment buildings (glass, white and
  grey panel, balconies, lit lobbies) over ground-floor shops and cafes with lit glass fronts and awnings, wide sidewalks
  with street trees, and one small park (lawn, trees, paths, benches, a fountain). **Picture to match:** the street
  photos in blacksite-comms `references/street/`; falling short of them gets the hand-in sent back."

SWARM.md, "Dec 13: fix jobs first, then ring 2", on the re-issued jobs, word for word:
"**Re-issued jobs (90-93, 100-102, 104-108).** Their Dec 12 claim branches sat for hours with no hand-in, and claim
branches can't be deleted from here, so these jobs now have new ids ending in `_r`. Claim `swarm/<id>_r` (for example
`swarm/northwest_life_r`), but write or edit the script under its old name (`unreal/Scripts/northwest_life.py`, or the
script a pass job names)."
There was no Dec 12 draft of this job on main, so this script starts fresh (no earlier review notes to fix).

What it builds (label prefix nwl_, folder City/Outskirts/Northwest/Life; engine shapes and existing materials only,
nothing created except two flat glow materials in the job's own folder). On job 34's streets through Northwest (the
northwest district, outskirts_plan cols E-G, rows N3-N5) and on the sidewalks and park job 38/83 left behind, read at
run time by tracing what jobs 34 and 38 laid:
- Street parking: parked cars along both kerbs of every Northwest street between the junctions, and moving cars in both
  lanes, driving on the right as street_traffic.py does (+x traffic on the +y half). Mostly family paint (white, silver,
  grey, graphite, black, blue, sand) with about one in four a luxury model in dark and pearl paints. Built from
  street_traffic.py's car meshes and paints on main (SM_Traf_*, M_Traf_Paint_*). On the two tram roads (the outer edge
  avenue and the north edge road, which have a 2 m centre median) the moving lanes start outside the median.
- Bus stops: one glass shelter per block on its front-side sidewalk (the side facing the district centre): dark posts,
  a flat roof with a glowing strip under the front edge, glass back and sides, a steel-slat bench, a BUS flag, the stop
  name in lit letters on the fascia, and a timetable case. A 2 m walking lane stays clear at the kerb.
- Cafe terraces: sidewalk cafe terraces on the shop and apartment-block street sides (marble tables, chairs, a cream
  umbrella, stone planters with clipped topiary, warm string lights on slim posts, an A-frame menu board), on the back
  strip of the sidewalk so a 2 m walking lane stays clear at the kerb. Never on crossings or within 9 m of a junction.
- A playground: exactly one, on the park block's lawn where it is clear and at least 20 m from job 38's play equipment
  (midrise court lawns as fallback): a soft pad with a low railing and a gate gap, a swing frame with two seats, a slide
  tower with a roof and a chute, monkey bars, two benches and a warm light.

Rules kept:
- Additions only: destroys only its own nwl_* actors at the start and touches nothing else. Hides nothing.
- Every piece is checked with one city_clear.Clearance (own prefix nwl_) before it is placed and claimed after; a spot
  that is not clear, has no job-34 surface under it, or is too uneven is skipped and logged.
- Everything stands on a traced job-34 surface (oroadx_walk_* sidewalks for furniture, oroadx_asph_* carriageways for
  cars, park lawn for the playground); nothing on crossings, and parked cars keep 10 m and moving cars 8 m off every
  junction box.
- Repeated parts are instanced (one ISM actor per part key and material or mesh). Lights never cast shadows.

Run in the live editor (PC session only), after jobs 34, 38 and 83:
    py "Scripts/northwest_life.py"
Log: northwest_life.txt next to this script.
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

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()
EAL = unreal.EditorAssetLibrary

P = "nwl_"
FOLDER = "City/Outskirts/Northwest/Life"
ASSETS = "/Game/City/Outskirts/Northwest/Life"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
SEED = 90

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

TR = "/Game/City/Traffic/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (checked in unreal/Content on the branch; a key with no loadable path
# stops the run before anything is destroyed).
MATS = {
    "black": [LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "tabletop": [LX + "M_Lifex_TableTop"],
    "canvas": [LX + "M_Lifex_UmbCream"],
    "canvas2": [LX + "M_Lifex_UmbSage", LX + "M_Lifex_UmbNavy"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub", "/Game/City/Grid/MI_Grid_Shrub"],
    "candle": [LX + "M_Lifex_Candle"],
    "glass": ["/Game/City/Furniture/M_Furn_Glass"],
    "busglow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "timetable": ["/Game/City/Signage/M_SGN_PanelWhite"],
    "pad": [LX + "M_Lifex_PaverBorder", "/Game/City/Plazas/M_PLZ_Concrete"],
    "car_glass": [TR + "M_Traf_Glass"],
    "car_trim": [TR + "M_Traf_Trim"],
    "car_plate": [TR + "M_Traf_Plate"],
    "car_chrome": [TR + "M_Traf_Chrome"],
    "car_head": [TR + "M_Traf_Head"],
    "car_tail": [TR + "M_Traf_Tail"],
    "car_tyre": [TR + "M_Traf_Tyre"],
    "car_rim_std": [TR + "M_Traf_Rim_std"],
    "car_rim_lux": [TR + "M_Traf_Rim_lux"],
    "paint_white": [TR + "M_Traf_Paint_white"],
    "paint_black": [TR + "M_Traf_Paint_black"],
    "paint_silver": [TR + "M_Traf_Paint_silver"],
    "paint_graphite": [TR + "M_Traf_Paint_graphite"],
    "paint_grey": [TR + "M_Traf_Paint_grey"],
    "paint_blue": [TR + "M_Traf_Paint_blue"],
    "paint_sand": [TR + "M_Traf_Paint_sand"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_grigio": [TR + "M_Traf_Paint_grigio"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "paint_champagne": [TR + "M_Traf_Paint_champagne"],
    "paint_rosso": [TR + "M_Traf_Paint_rosso"],
}

# Northwest's bounds (outskirts_plan "northwest": cols E-G, rows N3-N5).
NX0, NX1 = -91330.0, -55330.0
NY0, NY1 = 25500.0, 58500.0
# Job 34's cross-section: the block line sits on the street rect's edge, 1500 cm out from the street centre line;
# the offsets below are measured OUT from the block line toward the street.
KERB_FACE = 525.0        # kerb face (asphalt edge): 500 cm of sidewalk + 25 cm of kerb
WALK_PROBE = 275.0       # sidewalk probe line (middle of the walk, clear of job 34's lamp line at 460)
TER0, TER1 = 8.0, 120.0  # terraces: the back strip of the sidewalk (2 m+ walking lane clear at the kerb)
PARK_FROM_LINE = 640.0   # parked car centre line out from the block line (115 cm off the kerb face)
JUNCTION_PAD = 900.0     # furniture keeps this far off every junction carriageway
PARK_PAD = 1000.0        # parked cars keep this far off every junction carriageway
MOVE_PAD = 800.0         # moving cars keep this far off every junction carriageway
PARK_IN = 115.0          # parked car centre line in from the kerb face
HC = 1000.0              # carriageway half width, from the street centre line
SLOT = 650.0
FILL = 0.5
LANE = 150.0             # moving car centre line off the street centre line
LANE_MED = 280.0         # ... on the two tram roads, whose 2 m median the lanes start outside
MEDIAN_AVE_X = -89830.0  # the outer edge avenue carries the tram loop down the district's west side
MEDIAN_CROSS_Y = 60000.0  # the north edge road carries it along the district's north side

# Cars: street_traffic.py's types (car-local cm, x forward), only the fields the assembly needs.
KINDS = {
    "sedan": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 33.0,
              "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "hy": 42.0, "lw": 30.0,
              "plate": (45.0, 48.0), "badge": (55.0, 62.0), "wm": None},
    "hatch": {"len": 392.0, "bw": 88.0, "ax": 122.0, "tw": 22.0, "wheel": "std", "wr": 31.0,
              "head": (194.0, 62.0, 8.0), "tail": (-195.0, 64.0, 10.0), "hy": 40.0, "lw": 28.0,
              "plate": (44.0, 46.0), "badge": (54.0, 62.0), "wm": None},
    "suv": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 36.0,
            "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "hy": 42.0, "lw": 30.0,
            "plate": (50.0, 54.0), "badge": (62.0, 90.0), "wm": None},
    "coupe": {"len": 452.0, "bw": 99.0, "ax": 138.0, "tw": 28.0, "wheel": "lux", "wr": 34.0,
              "head": (224.0, 40.0, 6.0), "tail": (-224.5, 52.0, 8.0), "hy": 60.0, "lw": 46.0,
              "plate": (None, 46.0), "badge": (39.0, 59.0), "wm": 35.0},
    "gt": {"len": 480.0, "bw": 96.0, "ax": 148.0, "tw": 27.0, "wheel": "lux", "wr": 35.0,
           "head": (238.0, 52.0, 8.0), "tail": (-238.5, 62.0, 8.0), "hy": 60.0, "lw": 46.0,
           "plate": (None, 46.0), "badge": (50.0, 68.0), "wm": 38.0},
    "bigsuv": {"len": 514.0, "bw": 102.0, "ax": 164.0, "tw": 30.0, "wheel": "lux", "wr": 43.0,
               "head": (255.0, 62.0, 12.0), "tail": (-256.0, 90.0, 14.0), "hy": 64.0, "lw": 48.0,
               "plate": (None, 62.0), "badge": (62.0, 80.0), "wm": 50.0},
}
STD_KINDS = [("sedan", 34.0), ("hatch", 22.0), ("suv", 44.0)]
LUX_KINDS = [("coupe", 35.0), ("gt", 35.0), ("bigsuv", 30.0)]
PAINT_STD = [("white", 3.0), ("silver", 3.0), ("grey", 2.5), ("graphite", 2.0), ("black", 2.0),
             ("blue", 1.0), ("sand", 1.0)]
PAINT_LUX = [("perla", 3.0), ("nero", 3.0), ("grigio", 2.5), ("argento", 2.0), ("notte", 2.0),
             ("champagne", 1.0), ("rosso", 0.5)]
BADGES = {"std": ["disc", "bar", "square"], "coupe": ["disc", "oval"], "gt": ["diamond", "twin"],
          "bigsuv": ["bar", "square"]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}   # letters in the invented word mark (a chrome bar this long)
LUX_SHARE = 0.25   # a quiet residential district: mostly family paint, one in four a luxury model

TERRACE_NAMES = ["CAFE AUBE", "PETIT MATIN", "TERRASSE BRUME", "CAFE FLANELLE", "LE REVERBERE",
                 "BAR CERISE", "CAFE SILEX", "TERRASSE LIN", "LE COMPTOIR NORD", "CAFE MARELLE",
                 "SALON BOCAGE", "TERRASSE HOUX", "BAR ALISE", "CAFE PRUINE", "LE KIOSQUE NORD",
                 "TERRASSE GLANE", "CAFE ORME", "BAR FONTAINE", "LE PETIT BANC", "CAFE NOISETTE",
                 "TERRASSE SAUGE", "BAR MIMOSA", "CAFE CERFEUIL", "LE MATIN CALME"]

L = []
STATS = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print("NWL " + str(msg))


def stat(k, n=1):
    STATS[k] = STATS.get(k, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    if sy is None:
        sy = sx
    if sz is None:
        sz = sy
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def to_world(x, y, yaw, lx, ly):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x + c * lx - s * ly, y + s * lx + c * ly


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh + material."""
    a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(unreal.load_asset(sm) if isinstance(sm, str) else sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            MEL.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh, material); each becomes one ISM actor labelled nwl_<key>."""

    def __init__(self):
        self.q = {}

    def add(self, key, mesh, mat, t, shadow=True):
        self.q.setdefault((key, mesh), (mat, [], shadow))[1].append(t)

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        if x1 - x0 < 0.05 or y1 - y0 < 0.05 or z1 - z0 < 0.05:
            return
        self.add(key, CUBE, mat, xform((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, 0.0,
                                       (x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0), shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        z0, z1 = sorted((z0, z1))
        if z1 - z0 < 0.05 or r < 0.05:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0,
                                      (z1 - z0) / 100.0), shadow)

    def sphere(self, key, mat, x, y, z, r, shadow=True):
        if r < 0.05:
            return
        self.add(key, SPHERE, mat, xform(x, y, z, 0.0, r / 50.0))

    def seg3(self, key, mat, p0, p1, thick, shadow=True):
        """A square bar from p0 to p1 (x, y, z), `thick` across."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        h = math.hypot(dx, dy)
        ln = math.sqrt(h * h + dz * dz)
        if ln < 0.05:
            return
        self.add(key, CUBE, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       math.degrees(math.atan2(dy, dx)), ln / 100.0, thick / 100.0,
                                       thick / 100.0, pitch=math.degrees(math.atan2(dz, h))), shadow)

    def mesh(self, key, mesh, x, y, z, yaw, s, shadow=True):
        self.add(key, mesh, None, xform(x, y, z, yaw, s))

    def flush(self):
        n = 0
        for (key, mesh), (mat, ts, shadow) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(key, mesh, mat, ts, shadow)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


class Frame:
    """A local frame on the ground at (x, y, z) turned by yaw: lx forward, ly to the left, lz up."""

    def __init__(self, B, x, y, z, yaw):
        self.B, self.x, self.y, self.z, self.yaw = B, x, y, z, yaw

    def pt(self, lx, ly):
        return to_world(self.x, self.y, self.yaw, lx, ly)

    def box(self, key, mat, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box of sx (forward) by sy (wide), its bottom at z0 and top at z1 above the frame ground."""
        wx, wy = self.pt(lx, ly)
        self.B.add(key, CUBE, mat, xform(wx, wy, self.z + (z0 + z1) / 2.0, self.yaw + yaw, sx / 100.0,
                                         sy / 100.0, (z1 - z0) / 100.0, pitch=pitch, roll=roll), shadow)

    def boxc(self, key, mat, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A box centred at (lx, ly, zc)."""
        wx, wy = self.pt(lx, ly)
        self.B.add(key, CUBE, mat, xform(wx, wy, self.z + zc, self.yaw + yaw, sx / 100.0, sy / 100.0,
                                         sz / 100.0, pitch=pitch, roll=roll), shadow)

    def cyl(self, key, mat, lx, ly, dz0, dz1, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        wx, wy = self.pt(lx, ly)
        dz0, dz1 = sorted((dz0, dz1))
        self.B.add(key, CYL, mat, xform(wx, wy, self.z + (dz0 + dz1) / 2.0, self.yaw + yaw, r / 50.0,
                                        r / 50.0, (dz1 - dz0) / 100.0, pitch=pitch, roll=roll), shadow)

    def rod(self, key, mat, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        """A cylinder of `length` centred at (lx, ly, zc), turned by yaw/pitch/roll."""
        wx, wy = self.pt(lx, ly)
        self.B.add(key, CYL, mat, xform(wx, wy, self.z + zc, self.yaw + yaw, r / 50.0, r / 50.0,
                                        length / 100.0, pitch=pitch, roll=roll), shadow)

    def sphere(self, key, mat, lx, ly, lz, r, shadow=True):
        wx, wy = self.pt(lx, ly)
        self.B.sphere(key, mat, wx, wy, self.z + lz, r, shadow)

    def bounds(self, lx0, lx1, ly0, ly1):
        """Axis-aligned world bounds of a local rectangle (frames here only ever face 0/90/180/-90)."""
        xs, ys = [], []
        for lx in (lx0, lx1):
            for ly in (ly0, ly1):
                wx, wy = self.pt(lx, ly)
                xs.append(wx)
                ys.append(wy)
        return (min(xs), max(xs), min(ys), max(ys))


def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    lamp = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("cast_shadows", False),
                  ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1


def text(label, words, x, y, z, yaw, size, color=(240, 244, 248)):
    a = EAS.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw % 360.0))
    c = a.text_render
    for prop, val in (("text", words), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            if prop == "text":
                c.set_text(words)
            else:
                log("text %s: %s not set" % (label, prop))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Names")
    stat("names")
    return a


# ------------------------------------------------------------------ materials
def make_flat(name, rgb, rough, metal=0.0, glow=0.0):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path)
    if m is None:
        m = TOOLS.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create %s" % path)
    MEL.delete_all_material_expressions(m)
    c = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    MEL.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        e = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 200)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * glow, rgb[1] * glow, rgb[2] * glow, 1.0))
        MEL.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 400), (metal, MP.MP_METALLIC, 500)):
        k = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
        k.set_editor_property("r", float(val))
        MEL.connect_material_property(k, "", prop)
    MEL.recompile_material(m)
    return m


def load_materials():
    M, missing = {}, []
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not EAL.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is None:
                continue
            M[key] = mat
            if i:
                log("material %s: first choice missing, using %s" % (key, path))
            break
        else:
            missing.append(key + " (%s)" % " / ".join(paths))
    meshes = {}
    for kind in KINDS:
        for part in ("Body", "Glass", "Trim"):
            meshes["car_%s_%s" % (part.lower(), kind)] = "%sSM_Traf_%s_%s" % (TR, part, kind)
    for w in ("std", "lux"):
        meshes["car_tyre_" + w] = TR + "SM_Traf_Tyre_" + w
        meshes["car_rim_" + w] = TR + "SM_Traf_Rim_" + w
    G = {}
    for key, path in meshes.items():
        if not EAL.does_asset_exist(path):
            missing.append(path)
            continue
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
            continue
        G[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    M["glow"] = make_flat("M_Nwl_GlowWarm", (1.0, 0.72, 0.42), 0.5, glow=9.0)
    M["soffit"] = make_flat("M_Nwl_SoffitGlow", (1.0, 0.82, 0.58), 0.6, glow=4.0)
    log("materials: %d existing loaded, 2 made in %s; %d meshes found" % (len(MATS), ASSETS, len(G)))
    return M, G


# ------------------------------------------------------------------ block uses (same draw as job 38, so terraces match its shops and cafes)
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder, parks first on a tie), placed by a fixed seed so a re-run gives the same district. Copied from
    out_northwest.py so this job agrees with it."""
    mix = DP.THEMES["northwest"]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: (round(exact[k] - counts[k], 6), k in ("park",)))
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed("northwest-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses))


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district's middle (the middle block faces east, toward downtown)."""
    cx, cy = block_centre(block)
    mx, my = DP.DISTRICTS["northwest"]["centre"]
    dx, dy = mx - cx, my - cy
    if abs(dx) < 1000.0 and abs(dy) < 1000.0:
        return 0.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


# ------------------------------------------------------------------ the street model
def northwest_streets():
    """Job 34's streets through Northwest: the avenues between E/F/G (and the downtown avenues carried north),
    and the cross streets between N3/N4/N5, clipped to the district."""
    aves = []
    for a0, a1, ay0, ay1 in OP.NEW_AVENUES:
        if a1 < NX0 - 3000.0 or a0 > NX1 + 3000.0:
            continue
        if ay1 < NY0 or ay0 > NY1:
            continue
        aves.append((a0, a1, max(ay0, NY0), min(ay1, NY1)))
    for a in CP.AVENUES:
        if a[1] < NX0 - 3000.0 or a[0] > NX1 + 3000.0:
            continue
        aves.append((a[0], a[1], NY0, NY1))
    crosses = []
    for c0, c1, c2, c3 in OP.NEW_CROSS_STREETS:
        if c2 < NY0 - 1.0 or c2 > NY1:
            continue
        x0, x1 = max(c0, NX0 - 1500.0), min(c1, NX1 + 1500.0)
        if x1 - x0 > 3000.0:
            crosses.append((x0, x1, c2, c3))
    for c in CP.CROSS_STREETS:
        if c[2] < NY0 - 1.0 or c[2] > NY1:
            continue
        x0, x1 = max(NX0 - 1500.0, -91330.0), min(NX1 + 1500.0, -55330.0)
        if x1 - x0 > 3000.0:
            crosses.append((x0, x1, c[2], c[3]))
    log("streets: %d avenues, %d cross streets" % (len(aves), len(crosses)))
    return aves, crosses


def is_median_avenue(x0, x1):
    return x0 <= MEDIAN_AVE_X <= x1


def is_median_cross(y0, y1):
    return y0 <= MEDIAN_CROSS_Y <= y1


def junctions(aves, crosses):
    """Carriageway rectangles of every avenue / cross street junction."""
    return [(a0, a1, c2, c3) for a0, a1, _y0, _y1 in aves for _x0, _x1, c2, c3 in crosses
            if a0 < _x1 and _x0 < a1]


def stretches(lo, hi, cuts, pad):
    """The parts of lo..hi between the cut intervals, each shrunk by pad at a cut (not at lo/hi)."""
    out = []
    a = lo
    for c0, c1 in sorted(cuts):
        if c1 <= lo or c0 >= hi:
            continue
        if c0 > a:
            out.append((a, c0))
        a = max(a, c1)
    if a < hi:
        out.append((a, hi))
    res = []
    for s0, s1 in out:
        t0 = s0 + pad if any(abs(s0 - c[1]) < 1.0 for c in cuts) else s0
        t1 = s1 - pad if any(abs(s1 - c[0]) < 1.0 for c in cuts) else s1
        if t1 - t0 >= 700.0:
            res.append((t0, t1))
    return res


class Site:
    """Job 34's street, read at run time by tracing what it laid."""

    def __init__(self, clear):
        self.C = clear
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        self._ign = None
        self._g = {}

    def ground(self, x, y):
        k = (int(round(x / 5.0)), int(round(y / 5.0)))
        if k not in self._g:
            self._g[k] = self.C.ground(k[0] * 5.0, k[1] * 5.0)
        return self._g[k]

    def under(self, x, y, top):
        """The label of the actor whose top face is the surface at x, y (top z), or None."""
        if self._ign is None:
            self._ign = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
        ignore = list(self._ign)
        for _ in range(6):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, top + 20.0),
                                                       unreal.Vector(x, y, top - 20.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            a = t[9] if len(t) > 9 else None
            if a is None:
                return None
            lab = a.get_actor_label()
            if "HLOD" in lab or a.get_class().get_name().startswith("Landscape"):
                ignore.append(a)
                continue
            return lab
        return None

    def walk(self, x, y):
        """Top of job 34's sidewalk at x, y, or None where it is not there."""
        g = self.ground(x, y)
        if g is None:
            return None
        lab = self.under(x, y, g)
        if not (lab or "").startswith("oroadx_walk"):
            return None
        return g

    def road(self, x, y):
        """Top of job 34's carriageway at x, y, or None where it is not there."""
        g = self.ground(x, y)
        if g is None:
            return None
        lab = self.under(x, y, g)
        if not (lab or "").startswith("oroadx_asph"):
            return None
        return g


# ------------------------------------------------------------------ cars (street_traffic.py's meshes and paints)
def wchoice(rng, table):
    tot = sum(w for _n, w in table)
    t = rng.uniform(0.0, tot)
    for n, w in table:
        t -= w
        if t <= 0.0:
            return n
    return table[-1][0]


def put(B, key, mesh, mat, car, lx, ly, lz, sx=100.0, sy=100.0, sz=100.0, pitch=0.0, roll=0.0, shadow=True):
    gr = math.radians(car.get("grade", 0.0))   # nose-up grade of the road under the car, degrees
    x, y = to_world(car["x"], car["y"], car["yaw"], lx, ly)
    z = car["z"] + lz * math.cos(gr) + lx * math.sin(gr)
    # A nose-up grade needs a nose-up pitch (Unreal positive pitch raises the +x nose), the same way
    # the wheel positions already climb with lx * sin(gr).
    B.add(key, mesh, mat, xform(x, y, z, car["yaw"], sx / 100.0, sy / 100.0, sz / 100.0,
                                pitch=pitch + car.get("grade", 0.0), roll=roll), shadow)


def build_car(B, M, G, car):
    kind = car["kind"]
    k = KINDS[kind]
    half, bw, ax, tw, wr = k["len"] / 2.0, k["bw"], k["ax"], k["tw"], k["wr"]
    put(B, "car_body_%s_%s" % (kind, car["paint"]), G["car_body_" + kind], M["paint_" + car["paint"]],
        car, 0, 0, 0)
    put(B, "car_glass_" + kind, G["car_glass_" + kind], M["car_glass"], car, 0, 0, 0)
    put(B, "car_trim_" + kind, G["car_trim_" + kind], M["car_trim"], car, 0, 0, 0)
    w = k["wheel"]
    for s in (-1.0, 1.0):
        ly = s * (bw + 1.0 - tw / 2.0)
        for lx in (-ax, ax):
            put(B, "car_tyre_" + w, G["car_tyre_" + w], M["car_tyre"], car, lx, ly, wr, 2 * wr, tw, 2 * wr)
            put(B, "car_rim_" + w, G["car_rim_" + w], M["car_rim_" + w], car, lx, ly, wr, 2 * wr, tw, 2 * wr,
                shadow=False)
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    for ly in (-k["hy"], k["hy"]):
        put(B, "car_head", CUBE, M["car_head"], car, hx, ly, hz, 6.0, k["lw"], hh, shadow=False)
        put(B, "car_tail", CUBE, M["car_tail"], car, tx, ly, tz, 4.0, k["lw"], th, shadow=False)
    zf, zr = k["plate"]
    if zf is not None:
        put(B, "car_plate", CUBE, M["car_plate"], car, half + 0.6, 0.0, zf, 1.2, 52.0, 11.0, shadow=False)
    put(B, "car_plate", CUBE, M["car_plate"], car, -half - 0.6, 0.0, zr, 1.2, 52.0, 11.0, shadow=False)
    bf, br = k["badge"]
    for lx, lz in ((half + 0.8, bf), (-half - 0.8, br)):
        shape = car["badge"]
        if shape in ("disc", "oval"):
            put(B, "car_badge_disc", CYL, M["car_chrome"], car, lx, 0.0, lz,
                8.0 if shape == "disc" else 12.0, 8.0 if shape == "disc" else 7.0, 1.2, pitch=90.0, shadow=False)
        elif shape == "diamond":
            put(B, "car_badge", CUBE, M["car_chrome"], car, lx, 0.0, lz, 1.2, 9.0, 9.0, roll=45.0, shadow=False)
        elif shape == "twin":
            for ly in (-3.5, 3.5):
                put(B, "car_badge", CUBE, M["car_chrome"], car, lx, ly, lz, 1.2, 2.4, 9.0, shadow=False)
        elif shape == "bar":
            put(B, "car_badge", CUBE, M["car_chrome"], car, lx, 0.0, lz, 1.2, 20.0, 3.0, shadow=False)
        else:
            put(B, "car_badge", CUBE, M["car_chrome"], car, lx, 0.0, lz, 1.2, 8.0, 8.0, shadow=False)
    if k["wm"] is not None:
        put(B, "car_badge", CUBE, M["car_chrome"], car, -half - 0.7, 0.0, k["wm"], 1.0, 4.2 * WORDMARK[kind],
            2.2, shadow=False)


def pick_car(rng, x, y, yaw, moving, lux_only=False):
    lux = lux_only or rng.random() < LUX_SHARE
    kinds = LUX_KINDS if lux else STD_KINDS
    if moving:
        kinds = [kw for kw in kinds if kw[0] != "bigsuv"]   # the widest stays parked: lanes are tight
    kind = wchoice(rng, kinds)
    paint = wchoice(rng, PAINT_LUX if lux else PAINT_STD)
    badge = rng.choice(BADGES[kind] if kind in BADGES else BADGES["std"])
    return {"x": x, "y": y, "yaw": yaw, "kind": kind, "paint": paint, "badge": badge, "lux": lux}


# Job 34 lays its streets as pitched solid boxes (out_roads.pbox), so on a grade an asphalt / kerb / sidewalk
# segment's axis-aligned bounds stand taller than city_clear.SURFACE_H and poke up into the car box — the check reads
# the road itself as an obstacle and sloped streets get no cars. These labels are street surface the car sits on or
# beside by design (S.road already confirmed carriageway under its nose, middle and tail), so the car check leaves
# them out. Everything else — lamps, trees, medians, other cars — still blocks.
ROAD_SURFACE = ("oroadx_asph", "oroadx_kerb", "oroadx_walk", "oroadx_corner_pad", "oroadx_fillet_pad")


def car_is_clear(clear, x0, x1, y0, y1, z0, z1, what):
    """Like clear.is_clear, but job 34's road surface never blocks."""
    why = clear.blocked_by(x0, x1, y0, y1, z0, z1, margin=10.0)
    if why is None:
        return True
    if not why.startswith(ROAD_SURFACE):
        clear.skipped += 1
        log("skip %s: blocked by %s" % (what, why))
        return False
    # The first blocker is the road surface the car stands on; fail only if something else is in the way too.
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    for i in clear._hits(q, 10.0):
        who = clear.boxes[i][1]
        if who.startswith(ROAD_SURFACE):
            continue
        clear.skipped += 1
        log("skip %s: blocked by %s (road surface left out of the check)" % (what, who))
        return False
    log("car check %s: only job 34's road surface in the way (%s), left out" % (what, why))
    return True


def place_car(B, clear, S, M, G, car, what):
    k = KINDS[car["kind"]]
    gz = []
    for dx, dy in ((k["len"] / 2.0, 0.0), (0.0, 0.0), (-k["len"] / 2.0, 0.0)):
        px, py = to_world(car["x"], car["y"], car["yaw"], dx, dy)
        gp = S.road(px, py)
        if gp is None:
            log("skip %s: no carriageway under its %s" % (what, ("nose", "middle", "tail")[len(gz)]))
            return False
        gz.append(gp)
    if max(gz) - min(gz) > 60.0:
        log("skip %s: carriageway falls %.0f cm under it" % (what, max(gz) - min(gz)))
        return False
    # Nose-up grade matching the road, so all four wheels touch on a hill.
    car["grade"] = math.degrees(math.atan2(gz[0] - gz[2], k["len"]))
    car["z"] = (gz[0] + gz[2]) / 2.0
    g = car["z"]
    c, s = abs(math.cos(math.radians(car["yaw"]))), abs(math.sin(math.radians(car["yaw"])))
    hl, hw = k["len"] / 2.0 + 5.0, k["bw"] + 3.0
    hx, hy = c * hl + s * hw, s * hl + c * hw
    if not car_is_clear(clear, car["x"] - hx, car["x"] + hx, car["y"] - hy, car["y"] + hy, g + 4.0,
                        g + 200.0, what):
        return False
    build_car(B, M, G, car)
    clear.claim(car["x"] - hx, car["x"] + hx, car["y"] - hy, car["y"] + hy, g, g + 200.0)
    return True


def cars(B, clear, S, M, G, aves, crosses, J, rng):
    """Parked cars along both kerbs and moving cars in both lanes, on every Northwest street between the junctions;
    driving on the right: northbound on the west half, southbound on the east half, eastbound on the north half,
    westbound on the south half. On the two tram roads the moving lanes start outside the centre median."""
    n_park = n_move = 0
    lanes = []     # (axis, centre, kerb, side, yaw, cuts, along range, lane offset)
    for x0, x1, y0, y1 in aves:
        cx = (x0 + x1) / 2.0
        off = LANE_MED if is_median_avenue(x0, x1) else LANE
        lanes.append(("y", cx, cx - HC, -1.0, 90.0, [(j[2], j[3]) for j in J], (y0, y1), off))
        lanes.append(("y", cx, cx + HC, 1.0, 270.0, [(j[2], j[3]) for j in J], (y0, y1), off))
    for x0, x1, y0, y1 in crosses:
        cy = (y0 + y1) / 2.0
        off = LANE_MED if is_median_cross(y0, y1) else LANE
        lanes.append(("x", cy, cy + HC, 1.0, 0.0, [(j[0], j[1]) for j in J], (x0, x1), off))
        lanes.append(("x", cy, cy - HC, -1.0, 180.0, [(j[0], j[1]) for j in J], (x0, x1), off))
    for axis, centre, kerb, side, yaw, cuts, (lo, hi), lane_off in lanes:
        def at(s, off):
            return (off, s) if axis == "y" else (s, off)
        for f0, f1 in stretches(lo, hi, cuts, PARK_PAD):
            n = int((f1 - f0) / SLOT)
            first = f0 + (f1 - f0 - n * SLOT) / 2.0 + SLOT / 2.0
            for i in range(n):
                s = first + i * SLOT
                if rng.random() > FILL:
                    continue
                x, y = at(s, kerb - side * PARK_IN)
                car = pick_car(rng, x, y, yaw, False)
                if place_car(B, clear, S, M, G, car, "parked car %.0f,%.0f" % (x, y)):
                    n_park += 1
        for f0, f1 in stretches(lo, hi, cuts, MOVE_PAD):
            s = f0 + rng.uniform(300.0, 1400.0)
            while s < f1 - 300.0:
                if rng.random() < 0.72:
                    x, y = at(s, centre + side * (lane_off + rng.uniform(-12.0, 12.0)))
                    car = pick_car(rng, x, y, yaw + rng.uniform(-0.8, 0.8), True)
                    if place_car(B, clear, S, M, G, car, "moving car %.0f,%.0f" % (x, y)):
                        n_move += 1
                s += rng.uniform(1500.0, 3200.0)
    stat("cars_parked", n_park)
    stat("cars_moving", n_move)
    log("cars: %d parked, %d moving" % (n_park, n_move))


# ------------------------------------------------------------------ bus stops
def bus_stop(B, clear, S, M, x, y, yaw, name):
    """A glass bus shelter on the sidewalk: dark posts, a flat roof with a glowing strip, glass back and sides, a
    wood-slat bench, a BUS flag and the stop name in lit letters on the fascia, a timetable case. lx runs along the
    street, ly out toward the kerb; the shelter sits on the middle of the walk with a 2 m lane clear at the kerb."""
    f = Frame(B, x, y, 0.0, yaw)
    # Every post base traced: the roof sits level on the highest.
    posts = [(-210.0, -60.0), (210.0, -60.0), (-210.0, 60.0), (210.0, 60.0)]
    gw = []
    for lx, ly in posts:
        qx, qy = f.pt(lx, ly)
        g = S.walk(qx, qy)
        if g is None:
            log("skip bus stop %s: no sidewalk under a shelter post" % name)
            return False
        gw.append(g)
    if max(gw) - min(gw) > 25.0:
        log("skip bus stop %s: the sidewalk falls %.0f cm under the shelter" % (name, max(gw) - min(gw)))
        return False
    wt = max(gw)
    if not clear.is_clear(*f.bounds(-260.0, 260.0, -95.0, 95.0), wt + 2.0, wt + 320.0, margin=10.0,
                           what="bus stop %s" % name):
        return False
    fr = Frame(B, x, y, wt, yaw)
    for lx, ly in posts:
        fr.box("stop_post", M["black"], lx, ly, 0.0, 250.0, 8.0, 8.0)
        fr.boxc("stop_plate", M["black"], lx, ly, 1.0, 20.0, 20.0, 2.0, shadow=False)
    fr.box("stop_roof", M["black"], 0.0, 0.0, 250.0, 258.0, 460.0, 190.0)
    fr.box("stop_fascia", M["black"], 0.0, 92.0, 238.0, 258.0, 460.0, 4.0)
    fr.box("stop_glow", M["soffit"], 0.0, 88.0, 246.0, 249.0, 420.0, 2.0, shadow=False)
    # Glass back and sides with slim mullions (the front stays open to the kerb).
    fr.box("stop_glass", M["glass"], 0.0, -72.0, 30.0, 210.0, 400.0, 1.2, shadow=False)
    for lx in (-200.0, -100.0, 0.0, 100.0, 200.0):
        fr.box("stop_mullion", M["black"], lx, -72.0, 30.0, 210.0, 4.0, 4.0)
    for sx in (-1.0, 1.0):
        fr.box("stop_glass", M["glass"], sx * 205.0, 0.0, 30.0, 210.0, 1.2, 140.0, shadow=False)
        fr.box("stop_mullion", M["black"], sx * 205.0, 68.0, 30.0, 210.0, 4.0, 4.0)
    # Wood-slat bench becomes brushed-steel slats: the district palette bans brown wood.
    for dy in (-18.0, 0.0, 18.0):
        fr.box("stop_slat", M["steel"], 0.0, -30.0 + dy, 45.0, 49.0, 360.0, 12.0)
    for sx in (-160.0, 160.0):
        fr.box("stop_frame", M["black"], sx, -30.0, 2.0, 45.0, 8.0, 70.0)
    fr.box("stop_back", M["steel"], 0.0, -62.0, 70.0, 74.0, 360.0, 3.0)
    fr.box("stop_back", M["steel"], 0.0, -62.0, 88.0, 92.0, 360.0, 3.0)
    # BUS flag on a pole past the shelter end, facing along the street both ways.
    fr.cyl("stop_pole", M["black"], 245.0, 60.0, 0.0, 300.0, 3.5)
    fr.box("stop_flag", M["busglow"], 245.0, 60.0, 268.0, 298.0, 2.0, 60.0, shadow=False)
    # Timetable case on the back glass.
    fr.box("stop_case", M["black"], -150.0, -70.0, 120.0, 190.0, 44.0, 4.0)
    fr.box("stop_sheet", M["timetable"], -150.0, -67.0, 124.0, 186.0, 36.0, 1.0, shadow=False)
    sx, sy = f.pt(0.0, 96.0)
    slug = name.lower().replace(" ", "_").replace("·", "").replace("-", "_")
    text("stop_name_%s" % slug, name, sx, sy, wt + 248.0, yaw + 90.0, 18.0, color=(255, 244, 225))
    point_light("stop_light_%s" % slug, x, y, wt + 235.0, 200.0, 850.0)
    cbx = f.bounds(-260.0, 260.0, -95.0, 95.0)
    clear.claim(cbx[0], cbx[1], cbx[2], cbx[3], wt, wt + 320.0)
    stat("bus_stops")
    log("bus stop %s at %.0f,%.0f" % (name, x, y))
    return True


def bus_stops(B, clear, S, M, blocks, J, rng):
    """One shelter per block on its front-side sidewalk (the side facing the district centre), at a deterministic
    offset along the face; the back face as fallback. Never within 9 m of a junction box."""
    made = 0
    for block in sorted(blocks):
        x0, x1, y0, y1 = OP.block(block)
        yaw = front_yaw(block)
        # The shelter frame has lx along the street and +ly toward the kerb, so it is turned 90 off the face yaw.
        faces = []
        if yaw == 0.0:
            faces = [(x1 + 205.0, (y0 + y1) / 2.0, -90.0, y0, y1, True)]
            faces.append((x0 - 205.0, (y0 + y1) / 2.0, 90.0, y0, y1, True))
        elif yaw == 180.0:
            faces = [(x0 - 205.0, (y0 + y1) / 2.0, 90.0, y0, y1, True)]
            faces.append((x1 + 205.0, (y0 + y1) / 2.0, -90.0, y0, y1, True))
        elif yaw == 90.0:
            faces = [((x0 + x1) / 2.0, y1 + 205.0, 0.0, x0, x1, False)]
            faces.append(((x0 + x1) / 2.0, y0 - 205.0, 180.0, x0, x1, False))
        else:
            faces = [((x0 + x1) / 2.0, y0 - 205.0, 180.0, x0, x1, False)]
            faces.append(((x0 + x1) / 2.0, y1 + 205.0, 0.0, x0, x1, False))
        for px, py, fyaw, span0, span1, is_avenue in faces:
            off = (rng.random() - 0.5) * 2400.0
            qx, qy = (px, py + off) if is_avenue else (px + off, py)
            if any(qx < j[1] + JUNCTION_PAD and j[0] - JUNCTION_PAD < qx and
                   qy < j[3] + JUNCTION_PAD and j[2] - JUNCTION_PAD < qy for j in J):
                log("skip bus stop on %s: too close to a junction" % block)
                continue
            # Sample ALONG the sidewalk, parallel to the kerb (the shelter's long axis too): on an avenue face the
            # walk runs along y, on a cross-street face along x. Sampling across it puts one probe 5 cm from the
            # block line, off the walk, and every stop is skipped.
            steps = ((0.0, 200.0), (0.0, -200.0)) if is_avenue else ((200.0, 0.0), (-200.0, 0.0))
            wts = [S.walk(qx + dx, qy + dy) for dx, dy in ((0.0, 0.0),) + steps]
            if None in wts or max(wts) - min(wts) > 40.0:
                log("skip bus stop on %s: no level sidewalk at %.0f,%.0f" % (block, qx, qy))
                continue
            name = "NORD %s" % block
            if bus_stop(B, clear, S, M, qx, qy, fyaw, name):
                made += 1
            break
    log("bus stops: %d built" % made)


# ------------------------------------------------------------------ terraces
def festoon(B, M, p0, p1, sag):
    """One run of string lights: a thin black cable in short straight pieces, a warm bulb every ~40 cm."""
    n = 12
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)))
    for a, b in zip(pts, pts[1:]):
        B.seg3("terrace_cable", M["black"], a, b, 0.9)
    ln = math.dist(p0[:2], p1[:2])
    nb = max(2, int(ln / 40.0))
    for i in range(1, nb):
        t = i / float(nb)
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)
        B.cyl("terrace_holder", M["black"], x, y, z - 4.0, z, 1.1, shadow=False)
        B.sphere("terrace_bulb", M["glow"], x, y, z - 7.0, 2.6, shadow=False)
        stat("terrace_bulbs")


def terrace(B, clear, S, M, x0, x1, y0, y1, wt, name, rng, kx, ky):
    """A sidewalk cafe terrace: two marble tables with chairs, a cream umbrella, planters with clipped topiary, an
    A-frame menu board, string lights on four slim posts. Every piece stands on the sidewalk traced under it, so the
    terrace steps with a falling street. (kx, ky) points toward the kerb, for the menu board."""
    if not clear.is_clear(x0, x1, y0, y1, wt - 60.0, wt + 260.0, margin=10.0, what="terrace %s" % name):
        return False
    lights = clear.is_clear(x0, x1, y0, y1, wt + 260.0, wt + 350.0, margin=10.0,
                             what="terrace lights %s" % name)
    if not lights:
        log("terrace %s: no room overhead for string lights, built without them" % name)

    def gz(x, y):
        v = S.walk(x, y)
        return v if v is not None else wt

    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    along_x = (x1 - x0) > (y1 - y0)
    for k in (-1.0, 1.0):
        if along_x:
            px, py = cx + k * ((x1 - x0) / 2.0 - 45.0), cy
        else:
            px, py = cx, cy + k * ((y1 - y0) / 2.0 - 45.0)
        pz = gz(px, py)
        B.box("terrace_planter", M["planter"], px - 32.0, px + 32.0, py - 32.0, py + 32.0, pz, pz + 55.0)
        B.box("terrace_soil", M["soil"], px - 28.0, px + 28.0, py - 28.0, py + 28.0, pz + 55.0, pz + 57.0,
              shadow=False)
        B.cyl("terrace_stem", M["shrub"], px, py, pz + 57.0, pz + 75.0, 2.5)
        B.sphere("terrace_ball", M["shrub"], px, py, pz + 105.0, 30.0)
        stat("terrace_planters")
    tx = [cx - 110.0, cx + 110.0] if along_x else [cx, cx]
    ty = [cy, cy] if along_x else [cy - 110.0, cy + 110.0]
    for px, py in zip(tx, ty):
        tz = gz(px, py)
        B.cyl("terrace_base", M["black"], px, py, tz, tz + 3.0, 22.0, shadow=False)
        B.cyl("terrace_post", M["black"], px, py, tz + 3.0, tz + 72.0, 3.0, shadow=False)
        B.cyl("terrace_top", M["tabletop"], px, py, tz + 72.0, tz + 75.0, 35.0)
        B.cyl("terrace_candle", M["candle"], px + 12.0, py - 8.0, tz + 75.0, tz + 85.0, 3.0, shadow=False)
        for f in (1.0, -1.0):
            if along_x:
                qx, qy, face = px + f * 62.0, py + rng.uniform(-4.0, 4.0), -f
            else:
                qx, qy, face = px + rng.uniform(-4.0, 4.0), py + f * 62.0, -f
            cz = gz(qx, qy)
            for dx, dy in ((-17.0, -17.0), (17.0, -17.0), (-17.0, 17.0), (17.0, 17.0)):
                B.cyl("terrace_leg", M["black"], qx + dx, qy + dy, cz, cz + 45.0, 1.4, shadow=False)
            B.box("terrace_seat", M["canvas"], qx - 20.0, qx + 20.0, qy - 20.0, qy + 20.0, cz + 44.0, cz + 48.0)
            if along_x:
                B.box("terrace_back", M["canvas"], qx + face * 19.0 - 1.5, qx + face * 19.0 + 1.5, qy - 19.0,
                      qy + 19.0, cz + 48.0, cz + 85.0)
            else:
                B.box("terrace_back", M["canvas"], qx - 19.0, qx + 19.0, qy + face * 19.0 - 1.5,
                      qy + face * 19.0 + 1.5, cz + 48.0, cz + 85.0)
        stat("terrace_tables")
    ux, uy = cx, cy
    uz = gz(ux, uy)
    B.cyl("terrace_umb_base", M["black"], ux, uy, uz, uz + 8.0, 20.0)
    B.cyl("terrace_umb_pole", M["black"], ux, uy, uz + 8.0, uz + 250.0, 2.4, shadow=False)
    for k in range(4):
        a = math.radians(90.0 * k + 45.0)
        vx, vy = ux + math.cos(a) * 80.0, uy + math.sin(a) * 80.0
        B.add("terrace_umb", CUBE, M["canvas"] if k % 2 == 0 else M["canvas2"],
              xform(vx, vy, uz + 218.0, 90.0 * k + 45.0, 1.3, 1.3, 0.025, pitch=-18.0))
    B.sphere("terrace_finial", M["black"], ux, uy, uz + 252.0, 4.0)
    stat("terrace_umbrellas")
    # An A-frame menu board toward the kerb end of the terrace, standing on its own traced ground. The board
    # faces the walkers passing along the street (thin across the walking line).
    mx, my = cx + kx * 200.0, cy + ky * 200.0
    mz = gz(mx, my)
    if along_x:
        B.add("terrace_board", CUBE, M["black"], xform(mx - 5.0, my, mz + 50.0, 0.0, 0.03, 0.7, 1.0,
                                                       pitch=-12.0))
        B.add("terrace_board", CUBE, M["black"], xform(mx + 5.0, my, mz + 50.0, 0.0, 0.03, 0.7, 1.0,
                                                       pitch=12.0))
    else:
        B.add("terrace_board", CUBE, M["black"], xform(mx, my - 5.0, mz + 50.0, 0.0, 0.7, 0.03, 1.0,
                                                       roll=12.0))
        B.add("terrace_board", CUBE, M["black"], xform(mx, my + 5.0, mz + 50.0, 0.0, 0.7, 0.03, 1.0,
                                                       roll=-12.0))
    stat("terrace_boards")
    if lights:
        corners = [(x0 + 15.0, y0 + 15.0), (x1 - 15.0, y0 + 15.0), (x0 + 15.0, y1 - 15.0), (x1 - 15.0, y1 - 15.0)]
        tops = []
        for qx, qy in corners:
            qz = gz(qx, qy)
            B.box("terrace_light_post", M["black"], qx - 3.0, qx + 3.0, qy - 3.0, qy + 3.0, qz, qz + 320.0)
            B.sphere("terrace_light_cap", M["black"], qx, qy, qz + 323.0, 5.0)
            tops.append((qx, qy, qz + 315.0))
        for a, b in ((tops[0], tops[1]), (tops[2], tops[3]), (tops[0], tops[3]), (tops[1], tops[2])):
            festoon(B, M, a, b, 30.0)
    point_light("terrace_%s" % name.lower().replace(" ", "_"), ux, uy, uz + 240.0, 120.0, 700.0)
    clear.claim(x0, x1, y0, y1, wt - 60.0, wt + 350.0 if lights else wt + 260.0)
    stat("terraces")
    log("terrace %s at %.0f,%.0f" % (name, cx, cy))
    return True


def terraces(B, clear, S, M, J, blocks, uses, rng, names):
    """Sidewalk cafe terraces on the shop and apartment blocks' street sides (never near junctions): up to two
    5.2 m terraces per side, on the back strip of job 34's sidewalk."""
    made = 0
    for block in sorted(blocks):
        if uses.get(block) not in ("midrise_apartments", "shops"):
            continue
        x0, x1, y0, y1 = OP.block(block)
        # (probe line across the street, band along the street, span along the street, avenue side?,
        #  kerb direction for the menu board)
        sides = []
        sides.append((x1 + WALK_PROBE, x1 + TER0, x1 + TER1, y0 + 300.0, y1 - 300.0, True, (1.0, 0.0)))
        sides.append((x0 - WALK_PROBE, x0 - TER1, x0 - TER0, y0 + 300.0, y1 - 300.0, True, (-1.0, 0.0)))
        sides.append((y1 + WALK_PROBE, y1 + TER0, y1 + TER1, x0 + 300.0, x1 - 300.0, False, (0.0, 1.0)))
        sides.append((y0 - WALK_PROBE, y0 - TER1, y0 - TER0, x0 + 300.0, x1 - 300.0, False, (0.0, -1.0)))
        for probe, band0, band1, span0, span1, is_avenue, (kx, ky) in sides:
            done = 0
            for tc in ((span0 + span1) / 2.0, (3 * span0 + span1) / 4.0, (span0 + 3 * span1) / 4.0):
                if done >= 2 or not names:
                    break
                px, py = (probe, tc) if is_avenue else (tc, probe)
                if any(px < j[1] + JUNCTION_PAD and j[0] - JUNCTION_PAD < px and
                       py < j[3] + JUNCTION_PAD and j[2] - JUNCTION_PAD < py for j in J):
                    continue
                if is_avenue:
                    wts = [S.walk(probe, t) for t in (tc - 260.0, tc, tc + 260.0)]
                else:
                    wts = [S.walk(t, probe) for t in (tc - 260.0, tc, tc + 260.0)]
                if None in wts or max(wts) - min(wts) > 60.0:
                    continue
                if is_avenue:
                    ok = terrace(B, clear, S, M, band0, band1, tc - 260.0, tc + 260.0, max(wts), names[0], rng,
                                 kx, ky)
                else:
                    ok = terrace(B, clear, S, M, tc - 260.0, tc + 260.0, band0, band1, max(wts), names[0], rng,
                                 kx, ky)
                if ok:
                    names.pop(0)
                    made += 1
                    done += 1
    log("terraces: %d built" % made)


# ------------------------------------------------------------------ the playground
def old_play_positions():
    """World (x, y) of job 38's play equipment (its ISM actors sit at the origin, so read the instances)."""
    pts = []
    for a in EAS.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(("onwx_play", "onwx_swing", "onwx_slide", "onwx_climb")):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                p = t.translation
                pts.append((p.x, p.y))
    return pts


def sample_ground(clear, cx, cy, w, d, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample misses."""
    zs = []
    for i in range(n):
        for j in range(n):
            z = clear.ground(cx + (i / (n - 1.0) - 0.5) * w, cy + (j / (n - 1.0) - 0.5) * d)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def bench(B, clear, M, cx, cy, z, yaw, what):
    """A 1.8 m park bench facing local +x of its turn: wood slats on steel frames, with back posts. Stands on
    its own traced ground with its own clearance check and claim."""
    f = Frame(B, cx, cy, 0.0, yaw)
    g = clear.ground(cx, cy)
    if g is None:
        log("skip bench %s: no ground" % what)
        return False
    if abs(g - z) > 40.0:
        log("skip bench %s: ground %.0f cm off the pad" % (what, g - z))
        return False
    if not clear.is_clear(*f.bounds(-95.0, 95.0, -40.0, 40.0), g, g + 100.0, margin=10.0, what=what):
        return False
    bf = Frame(B, cx, cy, g, yaw)
    for dy in (-18.0, 0.0, 18.0):
        bf.box("play_bench_seat", M["steel"], 0.0, dy, 45.0, 49.0, 180.0, 12.0)
    for sx in (-80.0, 80.0):
        bf.box("play_bench_leg", M["black"], sx, 0.0, -5.0, 45.0, 8.0, 60.0)
        bf.box("play_bench_post", M["black"], sx, -20.0, 45.0, 92.0, 4.0, 4.0)
    bf.box("play_bench_back", M["steel"], -14.0, 0.0, 70.0, 74.0, 180.0, 3.0)
    bf.box("play_bench_back", M["steel"], -16.0, 0.0, 88.0, 92.0, 180.0, 3.0)
    clear.claim(*f.bounds(-95.0, 95.0, -40.0, 40.0), g, g + 110.0)
    stat("play_benches")
    return True


def playground(B, clear, S, M, cx, cy, z, yaw, what):
    """A small fenced playground on a soft pad: a swing frame with two seats, a slide tower, monkey bars, two
    benches and a warm light. The pad top sits 6 cm over the highest ground so lawn tiles never poke through."""
    f = Frame(B, cx, cy, z, yaw)
    if not clear.is_clear(*f.bounds(-520.0, 520.0, -420.0, 420.0), z - 20.0, z + 400.0, margin=10.0, what=what):
        return False
    clear.claim(*f.bounds(-520.0, 520.0, -420.0, 420.0), z - 20.0, z + 400.0)
    f.box("play_pad", M["pad"], 0.0, 0.0, -12.0, 6.0, 1040.0, 840.0)
    f.box("play_rail", M["black"], 520.0, 0.0, 6.0, 95.0, 5.0, 840.0)
    f.box("play_rail", M["black"], -520.0, 0.0, 6.0, 95.0, 5.0, 840.0)
    f.box("play_rail", M["black"], 0.0, 420.0, 6.0, 95.0, 1040.0, 5.0)
    f.box("play_rail", M["black"], -160.0, -420.0, 6.0, 95.0, 720.0, 5.0)   # gate gap on the south rail
    f.box("play_rail", M["black"], 450.0, -420.0, 6.0, 95.0, 140.0, 5.0)
    for sy in (-1.0, 1.0):                       # swing A-frames and top bar
        for lean in (-1.0, 1.0):
            # Tops lean inward to meet under the bar (Unreal positive pitch moves +z toward -x, so the east leg
            # takes +20 and the west leg -20).
            f.rod("play_swing_leg", M["black"], -250.0 + lean * 45.0, sy * 200.0, 129.0, 260.0, 4.5,
                  pitch=lean * 20.0)
    f.rod("play_swing_bar", M["black"], -250.0, 0.0, 256.0, 420.0, 5.0, roll=90.0)
    for sy in (-90.0, 90.0):
        for cy in (-22.0, 22.0):
            f.box("play_swing_chain", M["steel"], -250.0, sy + cy, 56.0, 254.0, 1.5, 1.5, shadow=False)
        f.box("play_swing_seat", M["black"], -250.0, sy, 52.0, 58.0, 24.0, 50.0)
    f.box("play_slide_deck", M["steel"], 200.0, -150.0, 156.0, 164.0, 140.0, 140.0)
    for dx in (-65.0, 65.0):
        for dy in (-65.0, 65.0):
            f.box("play_slide_post", M["black"], 200.0 + dx, -150.0 + dy, 6.0, 256.0, 9.0, 9.0)
    f.box("play_slide_roof", M["canvas"], 200.0, -150.0, 256.0, 262.0, 160.0, 160.0)
    for k in range(5):                           # ladder rungs
        f.box("play_slide_rung", M["steel"], 125.0, -150.0, 31.0 + k * 28.0, 35.0 + k * 28.0, 4.0, 60.0)
    for dy in (-33.0, 33.0):                     # the ladder's side rails, deck down to the pad
        f.box("play_slide_rail", M["black"], 125.0, -150.0 + dy, 6.0, 158.0, 4.0, 4.0)
    sl = math.hypot(260.0, 150.0)
    f.boxc("play_slide_chute", M["steel"], 200.0, 50.0, 86.0, 60.0, sl, 4.0,
           roll=math.degrees(math.atan2(150.0, 260.0)))
    for dx in (-110.0, 110.0):                   # monkey bars: two ladders and the rungs between
        for dy in (-35.0, 35.0):
            f.box("play_climb_post", M["black"], 250.0 + dx, 230.0 + dy, 6.0, 216.0, 6.0, 6.0)
        for k in range(6):
            f.box("play_climb_rung", M["steel"], 250.0 + dx, 230.0, 36.0 + k * 32.0, 39.0 + k * 32.0, 3.0,
                  70.0)
    for dy in (-35.0, 35.0):
        f.box("play_climb_rail", M["black"], 250.0, 230.0 + dy, 212.0, 218.0, 226.0, 6.0)
    for k in range(7):
        f.box("play_climb_rung", M["steel"], 250.0 - 90.0 + k * 30.0, 230.0, 212.0, 215.0, 3.0, 70.0)
    wx, wy = f.pt(0.0, 640.0)
    bench(B, clear, M, wx, wy, z, yaw - 90.0, "bench north of %s" % what)
    wx, wy = f.pt(-700.0, 0.0)
    bench(B, clear, M, wx, wy, z, yaw, "bench west of %s" % what)
    point_light("play_%s" % what.replace(" ", "_").replace(",", ""), cx, cy, z + 320.0, 400.0, 1500.0)
    stat("playgrounds")
    log("playground %s" % what)
    return True


def build_playground(B, clear, S, M, blocks, uses, rng):
    """Exactly one playground: the park block's lawn quadrants first (clear of job 38's equipment by 20 m),
    midrise court lawns as fallback."""
    old = old_play_positions()
    log("job 38 play equipment instances found: %d" % len(old))

    def far_enough(x, y):
        return all(math.hypot(x - ox, y - oy) >= 2000.0 for ox, oy in old)

    cands = []   # (x, y, yaw, what)
    for block in sorted(blocks):
        if uses.get(block) != "park":
            continue
        cx, cy = block_centre(block)
        fy = front_yaw(block)
        for lx, ly in ((2600.0, 2600.0), (-2600.0, 2600.0), (2600.0, -2600.0), (-2600.0, -2600.0),
                       (3200.0, 1800.0), (-3200.0, 1800.0), (3200.0, -1800.0), (-3200.0, -1800.0),
                       (1800.0, 3200.0), (-1800.0, 3200.0), (1800.0, -3200.0), (-1800.0, -3200.0)):
            c, s = math.cos(math.radians(fy)), math.sin(math.radians(fy))
            cands.append((cx + c * lx - s * ly, cy + s * lx + c * ly, fy, "park %s" % block))
    for block in sorted(blocks, key=lambda b: rng.random()):
        if uses.get(block) != "midrise_apartments":
            continue
        cx, cy = block_centre(block)
        for lx, ly in ((0.0, 0.0), (2000.0, 2000.0), (-2000.0, 2000.0), (2000.0, -2000.0), (-2000.0, -2000.0)):
            cands.append((cx + lx, cy + ly, 0.0, "court %s" % block))
    for x, y, yaw, what in cands:
        if not far_enough(x, y):
            continue
        gs = sample_ground(clear, x, y, 1040.0, 840.0)
        if gs is None:
            continue
        if gs[1] - gs[0] > 80.0:
            log("skip playground %s at %.0f,%.0f: ground falls %.0f cm under it" % (what, x, y, gs[1] - gs[0]))
            continue
        if playground(B, clear, S, M, x, y, gs[1], yaw, "%s at %.0f,%.0f" % (what, x, y)):
            return
    log("no clear playground spot: every candidate was blocked, too steep, or too close to job 38's equipment")


# ------------------------------------------------------------------ run
def run():
    clear = CC.Clearance(own_prefix=P, log=log)
    M, G = load_materials()
    gone = [a for a in EAS.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        EAS.destroy_actor(a)
    log("destroyed %d old %s* actors (only my own)" % (len(gone), P))
    S = Site(clear)
    rng = random.Random(SEED)
    B = Batch()
    blocks = DP.theme_blocks("northwest")
    uses = assign_uses(blocks)
    log("uses: " + ", ".join("%s=%s" % (bl, uses[bl]) for bl in blocks))
    aves, crosses = northwest_streets()
    if not aves or not crosses:
        raise RuntimeError("no Northwest streets found in outskirts_plan (should be on main)")
    J = junctions(aves, crosses)
    log("junctions: %d" % len(J))
    cars(B, clear, S, M, G, aves, crosses, J, rng)
    names = list(TERRACE_NAMES)
    rng.shuffle(names)
    terraces(B, clear, S, M, J, blocks, uses, rng, names)
    bus_stops(B, clear, S, M, blocks, J, rng)
    build_playground(B, clear, S, M, blocks, uses, rng)
    B.flush()
    log("built: %s; %d lights (no shadows)" % (", ".join("%s %d" % kv for kv in sorted(STATS.items())) or "nothing",
                                                LIGHTS[0]))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
