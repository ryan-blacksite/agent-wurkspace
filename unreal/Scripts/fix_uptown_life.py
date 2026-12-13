"""fix_uptown_life: fix job 123 for uptown_life.py (job 87, base: main).

SWARM.md "Fix jobs", row 123, word for word:
"**123 `fix_uptown_life`** (`uptown_life.py`): (a) the car obstacle check rejects job 34's pitched road segments
(`oroadx_`), so sloped streets get no cars: leave the road surface out of the car check. (b) the body pitch sign is the
opposite of the wheels on a grade: tilt the body and glass the same way as the wheels."

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111", the layer that binds this job, word for word:
"2. **Streets and blocks (87-93):** street life, parks and buses on top of the buildings. Stand everything on
`clear.ground(x, y)`, stay off the asphalt except parked and moving cars, and keep kerbs and crossings clear."
"Needs here is the PC's run order, not a reason to wait: write the script now. Every job keeps the usual rules:
additions only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands."

SWARM.md, "Themes for 35, 37, 38 and 39", the Uptown theme this job dresses, word for word:
"- **35 Uptown:** luxury residential towers (slim, tall, glass and white stone, big terraces, a lit crown) over a base of
  lounges, a cigar lounge, a jazz club and fine pubs with dark glass fronts and warm light. Quieter streets, wide planted
  sidewalks, valet drop-offs."

What it builds (label prefix upl_, folder City/Outskirts/North/Life, new assets only in
/Game/City/Outskirts/North/Life): exactly what uptown_life.py builds, which this script supersedes — run this
instead of uptown_life.py (same prefix, so it destroys the old upl_* actors first and rebuilds them fixed; on merge
this file replaces uptown_life.py). On job 34's streets through Uptown (the north district, outskirts_plan "north":
cols A-D, rows N3-N5), read at run time by tracing what job 34 laid:
- Lux cars: parked along both kerbs and moving in both lanes of every Uptown street between the junctions, driving on
  the right as street_traffic.py does (+y is right of +x). About 7 in 10 are luxury models (coupes, grand tourers,
  big SUVs) in dark and pearl paints for the bougie crowd; the rest are standard models. Built from
  street_traffic.py's car meshes and paints on main (SM_Traf_*, M_Traf_Paint_*).
- Valet drop-offs: one on the front-side sidewalk of every lux_tower / lounge_row / fine_pub block (the side facing
  the district centre, where job 35's passage mouth is): a lit entrance canopy on black posts with a brass fascia, a
  glowing soffit and a VALET sign, a red carpet runner from the block line to the kerb with brass stanchions and
  ropes, a valet podium, and a luxury car waiting at the kerb. Where job 35 already built its entrance there, its
  stand and car block the spot and the drop-off is skipped and logged.
- Terraces: sidewalk cafe terraces on the lounge and shop blocks' street sides (marble tables, chairs, a cream
  umbrella, stone planters with clipped topiary, warm string lights overhead on slim posts), on the back strip of
  the sidewalk so a 2 m walking lane stays clear at the kerb.
- Median palms: royal palms in stone-edged beds down the centre line of Uptown's cross streets (not the boulevard,
  whose median is job 68's, and not the tram north edge road, whose median takes the tram columns), with an in-grade
  uplight every second palm.

Rules kept:
- Additions only: destroys only its own upl_* actors at the start and touches nothing else. Hides nothing.
- Every piece is checked with one city_clear.Clearance (own prefix upl_) before it is placed and claimed after; a
  spot that is not clear, has no job-34 surface under it, or is too uneven is skipped and logged.
- Everything stands on a traced job-34 surface (oroadx_walk_* sidewalks for furniture, oroadx_asph_* carriageways
  for cars and median beds); nothing is placed on the boulevard's sidewalks (job 68's terraces) or within 9 m of a
  junction (crossings and stop bars stay clear).
- Repeated parts are instanced (one ISM actor per part key and material or mesh). Lights never cast shadows.

Fixes vs uptown_life.py on main (the two review points, nothing else changes):
- (a) place_car() no longer lets job 34's pitched street-surface pieces fail the obstacle check: on a grade their
  axis-aligned bounds stand taller than city_clear.SURFACE_H and poke up into the car box, even though the car sits
  on that surface by design (S.road already confirmed carriageway under the car's nose, middle and tail). The new
  car_is_clear() leaves those road-surface labels out of the car check and still rejects anything else.
- (b) put() tilts every car part nose-up with a nose-up grade (pitch + grade) instead of nose-down (pitch - grade),
  so the body and glass sit the same way as the wheel positions on a hill.

Run in the live editor (PC session only), after jobs 34, 35 and 80:
    py "Scripts/fix_uptown_life.py"
Log: fix_uptown_life.txt next to this script.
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

EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
MEL = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
TOOLS = unreal.AssetToolsHelpers.get_asset_tools()

P = "upl_"
FOLDER = "City/Outskirts/North/Life"
ASSETS = "/Game/City/Outskirts/North/Life"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
SEED = 87

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"      # ~9.5 m royal palm, pivot at the base

TR = "/Game/City/Traffic/"
SL = "/Game/City/StreetLife/"
EXISTING = {
    "bronze": SL + "M_Lifex_Bronze", "black": SL + "M_Lifex_Black",
    "steel": SL + "M_Lifex_BrushedSteel", "bulb": SL + "M_Lifex_BulbWarm",
    "lampglow": SL + "M_Lifex_LampGlow", "tabletop": SL + "M_Lifex_TableTop",
    "candle": SL + "M_Lifex_Candle", "lens": SL + "M_Lifex_UplightLens",
    "canvas": SL + "M_Lifex_UmbCream", "carpet": "/Game/City/RealBuildings/M_RBT_Awning2",
    "marble": "/Game/City/Plazas/M_PLZ_White", "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "granite": "/Game/City/Grid/MI_Grid_Granite", "soil": "/Game/City/Grid/MI_Grid_Soil",
    "shrub": "/Game/City/Grid/MI_Grid_Shrub",
    "glass": "/Game/City/Furniture/M_Furn_Glass", "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "white": "/Game/Materials/CEO/M_Break_White",
    "car_glass": TR + "M_Traf_Glass", "car_trim": TR + "M_Traf_Trim", "car_plate": TR + "M_Traf_Plate",
    "car_chrome": TR + "M_Traf_Chrome", "car_head": TR + "M_Traf_Head", "car_tail": TR + "M_Traf_Tail",
    "car_tyre": TR + "M_Traf_Tyre", "car_rim_std": TR + "M_Traf_Rim_std", "car_rim_lux": TR + "M_Traf_Rim_lux",
    "pole": TR + "M_Traf_Pole", "grate": TR + "M_Traf_Grate",
}

# Uptown's bounds (outskirts_plan "north": cols A-D, rows N3-N5).
UX0, UX1 = -52330.0, -7330.0
UY0, UY1 = 25500.0, 58500.0
# The boulevard (job 68's dressings): no upl_ furniture on its sidewalks or median.
BLVD_Y0, BLVD_Y1 = 34500.0, 37500.0
# The north edge road carries the tram loop (district_plan.TRAM_LOOP): cars may use it, nothing planted in it.
TRAM_Y0 = 58500.0

# Job 34's cross-section, from out_roads.py. The block line sits on the street rect's edge, 1500 cm out
# from the street centre line; the offsets below are measured OUT from the block line toward the street.
KERB_FACE = 525.0        # kerb face (asphalt edge): 500 cm of sidewalk + 25 cm of kerb
WALK_PROBE = 275.0       # sidewalk probe line (middle of the walk, clear of job 34's lamp line at 460)
TER0, TER1 = 8.0, 120.0  # terraces and valet furniture: the back strip of the sidewalk (2 m+ walking lane at kerb)
CARPET_W = 180.0
PARK_FROM_LINE = 640.0   # parked car centre line out from the block line (115 cm off the kerb face)
JUNCTION_PAD = 900.0   # furniture keeps this far off every junction carriageway
PARK_PAD = 1000.0      # parked cars keep this far off every junction carriageway
MOVE_PAD = 800.0       # moving cars keep this far off every junction carriageway
PARK_IN = 115.0        # parked car centre line in from the kerb face
LANE_AVE = 150.0       # moving car centre line off the street centre line, on avenues (no median)
LANE_CROSS = 280.0     # moving car centre line off the street centre line, on cross streets (clear of median beds)
HC = 1000.0            # carriageway half width, from the street centre line (cars() works in street geometry)
SLOT = 650.0
FILL = 0.5
MED_BED_HALF = 110.0   # median bed half width on the centre line
MED_CHUNK = 1200.0     # median beds about every 12 m
MED_FROM_J = 1300.0    # median beds stop this far short of every junction
PALM_S = (1.25, 1.45)  # royal palm scale: about 12-14 m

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
STD_KINDS = [("sedan", 40.0), ("hatch", 20.0), ("suv", 40.0)]
LUX_KINDS = [("coupe", 35.0), ("gt", 35.0), ("bigsuv", 30.0)]
PAINT_STD = [("white", 3.0), ("black", 3.0), ("silver", 3.0), ("graphite", 2.5), ("grey", 2.0)]
PAINT_LUX = [("perla", 3.0), ("nero", 3.0), ("grigio", 2.5), ("argento", 2.0), ("notte", 2.0),
             ("rosso", 1.0), ("champagne", 1.0)]
BADGES = {"std": ["disc", "bar", "square"], "coupe": ["disc", "oval"], "gt": ["diamond", "twin"],
          "bigsuv": ["bar", "square"]}
WORDMARK = {"coupe": 6, "gt": 7, "bigsuv": 9}   # letters in the invented word mark (a chrome bar this long)
LUX_SHARE = 0.7

TERRACE_NAMES = ["CAFE LUMIERE", "SALON IVOIRE", "BAR NOCTURNE", "TERRASSE BLANCHE", "LE PETIT SALON",
                 "MAISON NOIRE", "CLUB BLANC", "LOUNGE ETOILE", "BAR CELESTE", "CAFE MINUIT",
                 "SALON PERLE", "TERRASSE NUIT", "LE COMPTOIR BLANC", "BAR HELIOTROPE", "CAFE VELOURS",
                 "SALON OPALE", "TERRASSE CERISE", "BAR ARGENT"]

L = []
STATS = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print("UPL " + str(msg))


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
    """Instances queued by (part key, mesh, material); each becomes one ISM actor labelled upl_<key>."""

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
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2, 0.0, r / 50.0, r / 50.0, (z1 - z0) / 100.0), shadow)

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

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, shadow=True):
        """A box of sx (forward) by sy (wide) by sz (tall), its base at lz above the frame ground."""
        wx, wy = self.pt(lx, ly)
        self.B.add(key, CUBE, mat, xform(wx, wy, self.z + lz + sz / 2.0, self.yaw, sx / 100.0, sy / 100.0,
                                         sz / 100.0), shadow)

    def cyl(self, key, mat, lx, ly, dz0, dz1, r, shadow=True):
        wx, wy = self.pt(lx, ly)
        self.B.cyl(key, mat, wx, wy, self.z + dz0, self.z + dz1, r, shadow)

    def bounds(self, lx0, lx1, ly0, ly1):
        """Axis-aligned world bounds of a local rectangle (frames here only ever face 0/90/180/-90)."""
        xs, ys = [], []
        for lx in (lx0, lx1):
            for ly in (ly0, ly1):
                wx, wy = self.pt(lx, ly)
                xs.append(wx)
                ys.append(wy)
        return (min(xs), max(xs), min(ys), max(ys))


def spot_up(label, x, y, z, cd, radius, cone=16.0, color=(255, 196, 130)):
    """A shadowless uplight."""
    lamp = EAS.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
    c = lamp.spot_light_component
    for k, v in (("intensity", cd), ("attenuation_radius", radius), ("outer_cone_angle", cone),
                 ("inner_cone_angle", cone * 0.5), ("cast_shadows", False),
                 ("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))):
        c.set_editor_property(k, v)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    LIGHTS[0] += 1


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
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        M[key] = a
    meshes = {"palm": PALM}
    for kind in KINDS:
        for part in ("Body", "Glass", "Trim"):
            meshes["car_%s_%s" % (part.lower(), kind)] = "%sSM_Traf_%s_%s" % (TR, part, kind)
    for w in ("std", "lux"):
        meshes["car_tyre_" + w] = TR + "SM_Traf_Tyre_" + w
        meshes["car_rim_" + w] = TR + "SM_Traf_Rim_" + w
    for name, _w in PAINT_STD + PAINT_LUX:
        M["paint_" + name] = unreal.load_asset(TR + "M_Traf_Paint_" + name)
        if M["paint_" + name] is None:
            missing.append(TR + "M_Traf_Paint_" + name)
    G = {}
    for key, path in meshes.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        G[key] = a
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    M["glow"] = make_flat("M_Upl_GlowWarm", (1.0, 0.72, 0.42), 0.5, glow=9.0)
    M["soffit"] = make_flat("M_Upl_SoffitGlow", (1.0, 0.82, 0.58), 0.6, glow=4.0)
    M["rope"] = make_flat("M_Upl_Rope", (0.55, 0.48, 0.38), 0.85)
    log("materials: %d existing loaded, 3 made in %s; %d meshes found" % (len(EXISTING), ASSETS, len(G)))
    return M, G


# ------------------------------------------------------------------ block uses (same draw as job 35, so terraces match its lounges)
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed. Copied from out_north.py so this job agrees with it."""
    mix = DP.THEMES["uptown"]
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
    random.Random(OP.seed("uptown-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses))


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS["uptown"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


# ------------------------------------------------------------------ the street model
def uptown_streets():
    """Job 34's streets through Uptown: the carried avenues and the new cross streets, clipped to the district."""
    aves = []
    for a0, a1, ay0, ay1 in OP.NEW_AVENUES:
        if a1 < UX0 - 3000.0 or a0 > UX1 + 3000.0:
            continue
        if ay1 < UY0 or ay0 > UY1:
            continue
        aves.append((a0, a1, max(ay0, UY0), min(ay1, UY1)))
    crosses = []
    for c0, c1, c2, c3 in OP.NEW_CROSS_STREETS:
        if c3 < UY0 - 1500.0 or c2 > 61500.0:
            continue
        x0, x1 = max(c0, UX0 - 1500.0), min(c1, UX1 + 1500.0)
        if x1 - x0 > 3000.0:
            crosses.append((x0, x1, c2, c3))
    log("streets: %d avenues, %d cross streets" % (len(aves), len(crosses)))
    return aves, crosses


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


def on_boulevard(x, y):
    return BLVD_Y0 - 1500.0 <= y <= BLVD_Y1 + 1500.0 and UX0 - 1500.0 <= x <= UX1 + 1500.0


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
    # Fix (b): a nose-up grade needs a nose-up pitch (Unreal positive pitch raises the +x nose), the same way
    # the wheel positions already climb with lx * sin(gr). The old `- grade` dipped the nose into the hill.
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


# Fix (a): job 34 lays its streets as pitched solid boxes (out_roads.pbox), so on a grade an asphalt /
# kerb / sidewalk segment's axis-aligned bounds stand taller than city_clear.SURFACE_H and poke up into the car
# box — the check reads the road itself as an obstacle and sloped streets get no cars. These labels are street
# surface the car sits on or beside by design (S.road already confirmed carriageway under its nose, middle and
# tail), so the car check leaves them out. Everything else — lamps, trees, walls, other cars — still blocks.
ROAD_SURFACE = ("oroadx_asph", "oroadx_kerb", "oroadx_walk", "oroadx_corner_pad", "oroadx_fillet_pad")


def car_is_clear(clear, x0, x1, y0, y1, z0, z1, what):
    """Like clear.is_clear, but job 34's road surface never blocks (fix a)."""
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
    """Parked cars along both kerbs and moving cars in both lanes, on every Uptown street between the junctions;
    driving on the right: northbound on the west half, southbound on the east half, eastbound on the north half,
    westbound on the south half."""
    n_park = n_move = 0
    lanes = []     # (axis, centre, kerb, side, yaw, cuts, along range, lane offset)
    for x0, x1, y0, y1 in aves:
        cx = (x0 + x1) / 2.0
        lanes.append(("y", cx, cx - HC, -1.0, 90.0, [(j[2], j[3]) for j in J], (y0, y1), LANE_AVE))
        lanes.append(("y", cx, cx + HC, 1.0, 270.0, [(j[2], j[3]) for j in J], (y0, y1), LANE_AVE))
    for x0, x1, y0, y1 in crosses:
        if y0 >= TRAM_Y0 - 1.0:
            log("cars: cross street y %.0f..%.0f is the tram north edge road, skipped" % (y0, y1))
            continue
        cy = (y0 + y1) / 2.0
        lanes.append(("x", cy, cy + HC, 1.0, 0.0, [(j[0], j[1]) for j in J], (x0, x1), LANE_CROSS))
        lanes.append(("x", cy, cy - HC, -1.0, 180.0, [(j[0], j[1]) for j in J], (x0, x1), LANE_CROSS))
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


# ------------------------------------------------------------------ median palms
def median_bed(B, clear, S, M, G, cx, cy, ztop, zmin, idx):
    """A stone-edged bed on the carriageway centre line with a royal palm and an in-grade uplight."""
    hx = MED_CHUNK / 2.0
    if not clear.is_clear(cx - hx, cx + hx, cy - MED_BED_HALF, cy + MED_BED_HALF, ztop + 2.0, ztop + 500.0,
                           margin=10.0, what="median bed %.0f,%.0f" % (cx, cy)):
        return False
    skirt0 = zmin - 5.0
    B.box("med_edge", M["granite"], cx - hx, cx + hx, cy - MED_BED_HALF, cy - MED_BED_HALF + 15.0, skirt0, ztop + 15.0)
    B.box("med_edge", M["granite"], cx - hx, cx + hx, cy + MED_BED_HALF - 15.0, cy + MED_BED_HALF, skirt0, ztop + 15.0)
    B.box("med_end", M["granite"], cx - hx, cx - hx + 15.0, cy - MED_BED_HALF, cy + MED_BED_HALF, skirt0, ztop + 15.0)
    B.box("med_end", M["granite"], cx + hx - 15.0, cx + hx, cy - MED_BED_HALF, cy + MED_BED_HALF, skirt0, ztop + 15.0)
    B.box("med_soil", M["soil"], cx - hx + 15.0, cx + hx - 15.0, cy - MED_BED_HALF + 15.0, cy + MED_BED_HALF - 15.0,
          ztop, ztop + 13.5, shadow=False)
    B.mesh("med_palm", G["palm"], cx, cy, ztop + 13.0, (cx * 0.61 + idx * 47.0) % 360.0,
           PALM_S[0] + (PALM_S[1] - PALM_S[0]) * ((idx * 0.37) % 1.0))
    B.cyl("med_lens_ring", M["darkmetal"], cx, cy, ztop + 13.5, ztop + 14.5, 9.0)
    B.cyl("med_lens", M["lens"], cx, cy, ztop + 14.5, ztop + 15.0, 6.5, shadow=False)
    if idx % 2 == 0:
        spot_up("medpalm_%d" % idx, cx, cy, ztop + 20.0, 220.0, 1400.0)
    clear.claim(cx - 60.0, cx + 60.0, cy - 60.0, cy + 60.0, ztop, ztop + 500.0)
    stat("median_palms")
    return True


def medians(B, clear, S, M, G, crosses, J, rng):
    """Royal palms in stone beds down the centre line of Uptown's cross streets (not the boulevard, whose median
    is job 68's, and not the tram north edge road, whose median takes the tram columns)."""
    idx = [0]
    for x0, x1, y0, y1 in crosses:
        cy = (y0 + y1) / 2.0
        if BLVD_Y0 - 1.0 <= y0 and y1 <= BLVD_Y1 + 1.0:
            log("medians: cross street y %.0f..%.0f is the boulevard (job 68's median), skipped" % (y0, y1))
            continue
        if y0 >= TRAM_Y0 - 1.0:
            log("medians: cross street y %.0f..%.0f is the tram north edge road, skipped" % (y0, y1))
            continue
        cuts = [(j[0], j[1]) for j in J if j[2] >= y0 - 1 and j[3] <= y1 + 1]
        made = 0
        for f0, f1 in stretches(x0, x1, cuts, MED_FROM_J):
            s = f0 + MED_CHUNK / 2.0
            while s < f1:
                zs = []
                for dx in (-MED_CHUNK / 2.0 + 50.0, 0.0, MED_CHUNK / 2.0 - 50.0):
                    g = S.road(s + dx, cy)
                    if g is None:
                        break
                    zs.append(g)
                if len(zs) < 3:
                    s += MED_CHUNK
                    continue
                if max(zs) - min(zs) > 60.0:
                    log("skip median bed %.0f: carriageway falls %.0f cm over 12 m" % (s, max(zs) - min(zs)))
                    s += MED_CHUNK
                    continue
                if median_bed(B, clear, S, M, G, s, cy, max(zs), min(zs), idx[0]):
                    made += 1
                idx[0] += 1
                s += MED_CHUNK
        log("medians on cross street y %.0f..%.0f: %d beds" % (y0, y1, made))


# ------------------------------------------------------------------ valet drop-offs
def valet(B, clear, S, M, block, rng):
    """A valet drop-off on the block's front-side sidewalk at its passage mouth: a lit canopy with a VALET sign, a
    red carpet with brass stanchions and ropes, a valet podium, and a luxury car at the kerb. Returns the kerb car
    to place, or None when the spot is taken."""
    x0, x1, y0, y1 = OP.block(block)
    yaw = front_yaw(block)
    if yaw == 0.0:            # east side: the avenue past x1
        wx, wy = x1 + WALK_PROBE, (y0 + y1) / 2.0
        car_xy = (x1 + PARK_FROM_LINE, wy)
        car_yaw = 90.0
    elif yaw == 180.0:        # west side: the avenue before x0
        wx, wy = x0 - WALK_PROBE, (y0 + y1) / 2.0
        car_xy = (x0 - PARK_FROM_LINE, wy)
        car_yaw = 270.0
    elif yaw == 90.0:         # north side: the cross street past y1
        wx, wy = (x0 + x1) / 2.0, y1 + WALK_PROBE
        car_xy = (wx, y1 + PARK_FROM_LINE)
        car_yaw = 180.0
    else:                     # south side: the cross street before y0
        wx, wy = (x0 + x1) / 2.0, y0 - WALK_PROBE
        car_xy = (wx, y0 - PARK_FROM_LINE)
        car_yaw = 0.0
    if on_boulevard(wx, wy):
        log("skip valet on %s: the boulevard's sidewalks are job 68's" % block)
        return None
    wt = S.walk(wx, wy)
    if wt is None:
        log("skip valet on %s: no job-34 sidewalk at its passage mouth" % block)
        return None
    f = Frame(B, wx, wy, wt, yaw)   # lx+ runs out to the street, ly along the sidewalk
    # The sidewalk falls along the street: trace every canopy post base and sit the level roof on the highest.
    post_xy, post_wt = [], []
    for px in (-80.0, 180.0):
        for py in (-200.0, 200.0):
            qx, qy = f.pt(px, py)
            gw = S.walk(qx, qy)
            if gw is None:
                log("skip valet on %s: no sidewalk under a canopy post" % block)
                return None
            post_xy.append((qx, qy))
            post_wt.append(gw)
    if max(post_wt) - min(post_wt) > 25.0:
        log("skip valet on %s: the sidewalk falls %.0f cm under the canopy"
            % (block, max(post_wt) - min(post_wt)))
        return None
    RB = max(post_wt) + 420.0    # roof base: the slab sits level 4.2 m over the highest post base
    # Check every box before claiming any of them (a claim blocks the later checks).
    canopy_ok = clear.is_clear(*f.bounds(-120.0, 220.0, -230.0, 230.0), min(post_wt) + 2.0, RB + 25.0,
                               margin=10.0, what="valet canopy on %s" % block)
    if not canopy_ok:
        return None
    cw = [S.walk(*f.pt(lx, 0.0)) for lx in (-180.0, 50.0, 260.0)]
    carpet_ok = (None not in cw and max(cw) - min(cw) <= 20.0 and
                 clear.is_clear(*f.bounds(-220.0, 220.0, -CARPET_W / 2.0, CARPET_W / 2.0),
                                max(cw) + 0.5, max(cw) + 110.0, margin=10.0,
                                what="valet carpet on %s" % block))
    px, py = f.pt(90.0, CARPET_W / 2.0 + 80.0)
    pw = S.walk(px, py)
    podium_ok = (pw is not None and
                 clear.is_clear(px - 35.0, px + 35.0, py - 30.0, py + 30.0, pw, pw + 150.0, margin=10.0,
                                what="valet podium on %s" % block))
    # Lit canopy: black posts, a cream slab, a glowing soffit, a brass fascia with a VALET sign.
    for (qx, qy), gw in zip(post_xy, post_wt):
        B.box("valet_post", M["black"], qx - 4.5, qx + 4.5, qy - 4.5, qy + 4.5, gw, RB + 25.0)
        B.box("valet_collar", M["bronze"], qx - 6.5, qx + 6.5, qy - 6.5, qy + 6.5, RB - 120.0, RB - 112.0,
              shadow=False)
    # The roof assembly, placed in a zero-based frame so the fascia always lands on the street edge.
    rf = Frame(B, wx, wy, 0.0, yaw)
    rf.box("valet_roof", M["marble"], 50.0, 0.0, RB, 340.0, 460.0, 25.0)
    rf.box("valet_soffit", M["soffit"], 50.0, 0.0, RB - 4.0, 280.0, 400.0, 3.0, shadow=False)
    rf.box("valet_fascia", M["bronze"], 220.0, 0.0, RB - 22.0, 6.0, 464.0, 45.0)
    sx, sy = f.pt(226.0, 0.0)
    text("valet_%s" % block.lower().replace("-", "_"), "VALET", sx, sy, RB + 1.0, yaw, 15.0,
         color=(255, 236, 200))
    point_light("valet_%s" % block.lower().replace("-", "_"), wx, wy, RB - 30.0, 260.0, 950.0)
    cbx = f.bounds(-120.0, 220.0, -230.0, 230.0)
    clear.claim(cbx[0], cbx[1], cbx[2], cbx[3], min(post_wt), RB + 25.0)
    stat("valet_canopies")
    # Red carpet from the block line to the kerb, brass stanchions and sagging ropes down both sides.
    if carpet_ok:
        cx0, cx1, cy0, cy1 = f.bounds(-220.0, 220.0, -CARPET_W / 2.0, CARPET_W / 2.0)
        cb = max(cw)
        B.box("valet_carpet", M["carpet"], cx0, cx1, cy0, cy1, cb + 0.6, cb + 1.4, shadow=False)
        for k in (-1.0, 1.0):
            prev = None
            for lx in (-180.0, 20.0, 220.0):
                qx, qy = f.pt(lx, k * (CARPET_W / 2.0 + 45.0))
                sw = S.walk(qx, qy)
                if sw is None:
                    prev = None
                    continue
                B.cyl("valet_stanchion", M["bronze"], qx, qy, sw, sw + 92.0, 2.6)
                B.sphere("valet_knob", M["bronze"], qx, qy, sw + 95.0, 5.0)
                if prev is not None:
                    B.seg3("valet_rope", M["rope"], (prev[0], prev[1], prev[2] + 74.0),
                           ((prev[0] + qx) / 2.0, (prev[1] + qy) / 2.0, (prev[2] + sw) / 2.0 + 66.0),
                           3.0, shadow=False)
                    B.seg3("valet_rope", M["rope"], ((prev[0] + qx) / 2.0, (prev[1] + qy) / 2.0,
                                                    (prev[2] + sw) / 2.0 + 66.0),
                           (qx, qy, sw + 74.0), 3.0, shadow=False)
                prev = (qx, qy, sw)
        clear.claim(cx0, cx1, cy0, cy1, cb, cb + 110.0)
        stat("valet_carpets")
    else:
        log("valet on %s: canopy stands, but the carpet run is blocked or uneven" % block)
    # Valet podium by the kerb end of the carpet, its lit sign facing the street.
    if podium_ok:
        if yaw in (0.0, 180.0):
            B.box("valet_stand", M["black"], px - 30.0, px + 30.0, py - 25.0, py + 25.0, pw, pw + 108.0)
            B.box("valet_stand_top", M["bronze"], px - 34.0, px + 34.0, py - 29.0, py + 29.0, pw + 108.0,
                  pw + 114.0)
            B.box("valet_sign", M["glow"], px - 26.0, px + 26.0, py - 1.0, py + 1.0, pw + 118.0, pw + 140.0,
                  shadow=False)
        else:
            B.box("valet_stand", M["black"], px - 25.0, px + 25.0, py - 30.0, py + 30.0, pw, pw + 108.0)
            B.box("valet_stand_top", M["bronze"], px - 29.0, px + 29.0, py - 34.0, py + 34.0, pw + 108.0,
                  pw + 114.0)
            B.box("valet_sign", M["glow"], px - 1.0, px + 1.0, py - 26.0, py + 26.0, pw + 118.0, pw + 140.0,
                  shadow=False)
        clear.claim(px - 35.0, px + 35.0, py - 30.0, py + 30.0, pw, pw + 150.0)
        stat("valet_podia")
    else:
        log("valet on %s: no room for the podium" % block)
    return pick_car(rng, car_xy[0], car_xy[1], car_yaw, False, lux_only=True)


def valets(B, clear, S, M, G, blocks, uses, rng):
    """One valet drop-off per lux_tower / lounge_row / fine_pub block, at its passage mouth."""
    n = 0
    for block in blocks:
        if uses.get(block) not in ("lux_tower", "lounge_row", "fine_pub"):
            continue
        car = valet(B, clear, S, M, block, rng)
        if car is None:
            continue
        if place_car(B, clear, S, M, G, car, "valet car on %s" % block):
            stat("valet_cars")
            n += 1
        else:
            log("valet car on %s: kerb spot blocked" % block)
    log("valet drop-offs with a waiting car: %d blocks" % n)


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


def terrace(B, clear, S, M, x0, x1, y0, y1, wt, name, rng):
    """A sidewalk cafe terrace: two marble tables with chairs, a cream umbrella, planters with topiary, string
    lights on four slim posts. Every piece stands on the sidewalk traced under it, so the terrace steps with a
    falling street."""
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
        B.box("terrace_planter", M["stone"], px - 32.0, px + 32.0, py - 32.0, py + 32.0, pz, pz + 55.0)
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
        B.add("terrace_umb", CUBE, M["canvas"],
              xform(vx, vy, uz + 218.0, 90.0 * k + 45.0, 1.3, 1.3, 0.025, pitch=-18.0))
    B.sphere("terrace_finial", M["black"], ux, uy, uz + 252.0, 4.0)
    stat("terrace_umbrellas")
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
    clear.claim(x0, x1, y0, y1, wt - 60.0, wt + 350.0 if lights else wt + 260.0)
    stat("terraces")
    log("terrace %s at %.0f,%.0f" % (name, cx, cy))
    return True


def terraces(B, clear, S, M, J, blocks, uses, rng, names):
    """Sidewalk cafe terraces on the lounge and shop blocks' street sides (never the boulevard, never near
    junctions): up to two 5.2 m terraces per side, on the back strip of job 34's sidewalk."""
    made = 0
    for block in sorted(blocks):
        if uses.get(block) not in ("lounge_row", "fine_pub", "lux_tower"):
            continue
        x0, x1, y0, y1 = OP.block(block)
        # (probe line across the street, band along the street, span along the street, avenue side?)
        sides = []
        sides.append((x1 + WALK_PROBE, x1 + TER0, x1 + TER1, y0 + 300.0, y1 - 300.0, True))
        sides.append((x0 - WALK_PROBE, x0 - TER1, x0 - TER0, y0 + 300.0, y1 - 300.0, True))
        sides.append((y1 + WALK_PROBE, y1 + TER0, y1 + TER1, x0 + 300.0, x1 - 300.0, False))
        sides.append((y0 - WALK_PROBE, y0 - TER1, y0 - TER0, x0 + 300.0, x1 - 300.0, False))
        for probe, band0, band1, span0, span1, is_avenue in sides:
            done = 0
            for tc in ((span0 + span1) / 2.0, (3 * span0 + span1) / 4.0, (span0 + 3 * span1) / 4.0):
                if done >= 2 or not names:
                    break
                px, py = (probe, tc) if is_avenue else (tc, probe)
                if on_boulevard(px, py):
                    continue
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
                    ok = terrace(B, clear, S, M, band0, band1, tc - 260.0, tc + 260.0, max(wts), names[0], rng)
                else:
                    ok = terrace(B, clear, S, M, tc - 260.0, tc + 260.0, band0, band1, max(wts), names[0], rng)
                if ok:
                    names.pop(0)
                    made += 1
                    done += 1
    log("terraces: %d built" % made)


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
    blocks = DP.theme_blocks("uptown")
    uses = assign_uses(blocks)
    log("uses: " + ", ".join("%s=%s" % (bl, uses[bl]) for bl in blocks))
    aves, crosses = uptown_streets()
    if not aves or not crosses:
        raise RuntimeError("no Uptown streets found in outskirts_plan (should be on main)")
    J = junctions(aves, crosses)
    log("junctions: %d" % len(J))
    medians(B, clear, S, M, G, crosses, J, rng)
    valets(B, clear, S, M, G, blocks, uses, rng)
    names = list(TERRACE_NAMES)
    rng.shuffle(names)
    terraces(B, clear, S, M, J, blocks, uses, rng, names)
    cars(B, clear, S, M, G, aves, crosses, J, rng)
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
