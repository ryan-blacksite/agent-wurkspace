"""hang_techpark: Tech Park hangout layer on the glass campus (job 279 of the office swarm).

SWARM.md job 279, word for word:
"Hangout layer (add-only): Tech Park: rooftop bars on the glass campus, food hall terraces, outdoor
work-and-talk lounges"
Label prefix htpx_, folder City/Hangout/TechPark, needs 116 (r2_techpark) and 255 (cl_techpark_lots) in the
PC run order.

Ryan (Dec 13), the utopia rule at the top of SWARM.md: "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami +
bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance
of that place while talking to others. This is a virtual world!" Then: "That doesn't mean change a lot ...
just add that stuff in everywhere."

Hangout-layer rules (SWARM.md, "Hangout layer (265-289, Dec 13): add-only"), as they apply here:
- Additions only. Destroy only htpx_ first. Never destroy, move, hide or re-material another job's actors.
  Removes: nothing. Hide list: nothing.
- Each place is somewhere you'd want to sit and talk: seating clusters, a bar with a back-bar and lit bottles,
  warm light (string lights, fire pit, point lights), shade (pergolas, umbrellas), planting (planters with the
  pack shrub, palms in planter boxes where a layout uses them), glass rails on any roof edge, and a lit name
  sign with an invented name. All furniture meshes are built at run time here the way hang_rooftops.py and
  city_rooftops.py build theirs (chamfered boxes, lathes, bars from raw triangles; no engine cubes, spheres or
  cylinders as furniture), instanced one ISM actor per part. No people, no real brands, no browns on facades
  or furniture (pale stone, whites, slate fabric, black metal, steel, small brass accents).
- Roofs: found with a downward trace the way city_rooftops.py / hang_rooftops.py do it (past HLOD stand-ins
  and hidden actors). Only a flat free roof at least 12 m x 12 m and at least 15 m up, kept 4 m clear of roof
  plant, stair cores, exhausts and parapets, with a glass rail round the edge. Never on Ryan's tower (the
  clearance check's protected area; this scan is only the Tech Park blocks, far west of it).
- Aim for 6 to 12 places, at least two on a roof or with a view. Log each place and where it went. No final
  pass (Ryan's hold).

Where things go (nothing guessed; every spot is validated before a piece is queued):
- Roofs: only r2_techpark's own roof slabs are accepted - the glass-wing slab ("wing_roof" parts, actor labels
  tchx_wing_roof_roof_*) and the lab-block slab ("lab_roof", tchx_lab_roof_roof_*), identified by a downward
  trace hit on that exact actor plus six of eight flat neighbours at the same height. By r2_techpark's
  construction those slabs sit at base+1562 cm (glass wing: lobby 560 + 3 floors x 330 + 12 slab) and
  base+2072 cm (lab: 620 + 4 x 360 + 12), i.e. over 15 m above the host building's plinth base. The food hall
  roof is deliberately not accepted (its eave slab, clerestory and solar panels cover it), and the existing
  rooftop_bar block's roof deck is not accepted either (it is already a finished bar terrace: deck, rails,
  bar, pergola). One venue per connected flat roof plane; a venue is only built when a dense trace grid over
  the whole venue (plus a ring 2 m outside it) lands on that one slab at one height AND the 4 m clearance
  check passes, so parapets, AHUs, ducts, stair cores and exhaust stacks all reject a spot.
- Ground: one venue at most per Tech Park block (district_plan.theme_blocks("techpark"): H/I x N5..N1),
  searched centre-out-from-shuffled lattice candidates inside the block line (4.44 m inside the block edge,
  so streets, kerbs, job 112 sidewalks and lamps stay clear), never on the block centre lines (the park walks
  out to the four streets and the entrance bands run there; candidates with |dx| or |dy| under 6 m are
  excluded, and the pad footprint plus rim must clear both centre walk bands). A candidate stands only when
  five ground samples across the pad (traced with Clearance.ground) vary by at most 95 cm and the whole
  footprint plus a 1.2 m rim is clear up to pergola height through
  Clearance.is_clear; the venue then sits on a stone pad that buries that variation (base 50 cm under the
  lowest sample, top 6 cm over the highest), so nothing floats or is buried. The food-hall block (found by
  traces hitting tchx_hall_* parts during the roof scan) gets the cafe terrace first and the central-park
  block (traces hitting tchx_terrace_pave_*) gets a fire-pit talk lounge, when those blocks can be traced;
  otherwise the kinds rotate by block. A block with no clear level spot logs every reason and builds nothing.

Photoreal pass (pass_hang_techpark, job 482, Dec 13): same 10 places, same htpx_ prefix, folder and
footprints. Moves (each logged at its line): bar stools pulled in to a 30 cm seat gap (roof cocktail
+105 -> +97, cafe terrace -120 -> -97, roof terrace 340 -> 312 from the deck edge); work-lounge talk
cluster tightened (coffee table -120 -> -195 and turned 90 deg to lie along the sofa, chairs and their
side table x 90 -> -90); coffee tables in the roof-terrace and fire-lounge clusters turned 90 deg and
centred between sofa and fire (roof terrace fx-140 -> fx-150, fire lounge fx+150 -> fx+145); work-table
chairs in from 130 cm to 105 cm off the table centre; festoon sign posts out from +-170 to +-190 cm so
sign panels overhang them by 20 cm, not 40 (wire endpoints follow); pergola signs lowered 22 cm and the
roof-cocktail sign set flush to its beam (1 cm float), so no panel is stabbed by the pergola slats.
Bug fixes: the fire-pit coal bed was a 54 cm cylinder poking through the bowl wall (now a frustum tucked
into the bowl); dining-table pedestals stopped 2 cm short of the tops; rail glass, shoe and top rail
ended 1 cm short of every post, leaving light slits (now embedded in the posts); the back-bar light
strip floated 7 cm below the top (now a pelmet fixed to it) and got under-shelf LED strips; the screen
lettering floated 6 cm off the glowing face (now 2.5 cm); the umbrella canopy was 12-sided and
single-sided, invisible from below (now 24-sided on two-sided canvas). Look: rails are translucent lit
glass in this job's own material, and back-bar bottles are translucent shells over glowing liquid cores
instead of solid emissive slugs; the work table's lit strip moved from mid-top to its north edge; a
coffee table joins the roof-cocktail fire cluster. No actor hidden, nothing destroyed but htpx_*.

What it builds (target 10 places, all meshes generated here, instanced):
- rooftop cocktail bar / rooftop view lounge (on validated lab/glass-wing roofs): paver deck with a dark
  border, glass rail, a bar with a finned front, stone top, footrail and lit back-bar shelves with bottles
  under a slatted pergola with its lit name sign, a fire-pit lounge cluster, dining tables with chairs,
  planter rows with shrubs, festoon string lights and warm point lights.
- food-hall-style cafe terrace (ground): stone pad and paver deck, a drinks kiosk (bar + back-bar + bottles +
  stools) under a pergola with a lit sign facing the tables, two dining tables with chairs and umbrellas,
  a planter row, festoon lights.
- outdoor work-and-talk lounge (ground): pad and deck, a pergola-shaded sofa/coffee-table talk cluster, a
  long communal work table with chairs both sides and a lit power strip, power bollards, a glowing screen
  panel, a bench, planters, festoon lights and an overhead lit sign.
- fire-pit talk lounge (ground): pad and deck, a central fire pit ringed by a sofa, two lounge chairs and
  side tables facing it, a bench, planter boxes with palms, festoon lights and a lit sign on posts.

Run in the live editor (PC session only):
    py "Scripts/hang_techpark.py"
Log: hang_techpark.txt next to this script.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "htpx_"
FOLDER = "City/Hangout/TechPark"
ASSETS = "/Game/City/Hangout/TechPark"

STEP = 600.0             # roof scan lattice (6 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of roof plant, stair cores, exhausts and parapets
PAD_SLOPE = 95.0         # max ground variation under a ground pad (cm): the pad top is then at most
                         # ~101 cm over the lowest sampled edge point (glass-rail threshold is 1 m)
PAD_RIM = 120.0          # ground samples and the clearance box run this far past the deck (cm)
LINE_B = 4420.0          # venue decks stay inside this from the block centre (block line is 4500 from centre)
MAX_VENUES = 10          # hangout rule: 6 to 12 places per district
MAX_ROOFS = 3
MAX_LIGHTS = 34          # shadowless point lights, budget for the whole job
SEED = 27931

PALM = "/Game/Exterior/Props/SM_ext_palm"      # on main: unreal/Content/Exterior/Props/SM_ext_palm.uasset
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"    # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset
# Rail glass is this job's own translucent lit glass (pass_hang_techpark, job 482), made in build_materials
# as M_Htpx_RailGlass; the storefront glass on main is kept for the shopfronts it was made for.

# r2_techpark roof slabs, by their ISM actor labels (Batch names actors tchx_<part>_<material>_<mesh>).
ROOF_LABELS = ("tchx_wing_roof_roof_", "tchx_lab_roof_roof_")

L = []
LIGHTS = [0]

ROOF_NAMES = ["STACK & SKY BAR", "HELIX ROOFTOP", "CIRCUIT ROOFTOP BAR", "ALTITUDE LOUNGE"]
CAFE_NAMES = ["PROVISION TERRACE", "HALL & HEARTH CAFE", "SALT LANE TERRACE"]
WORK_NAMES = ["FOCUS COURT", "THE QUIET STACK", "WORK & TALK LOUNGE"]
FIRE_NAMES = ["EMBER COURT", "AFTERHOURS LOUNGE", "THE FIRE COURT"]
NAME_POOLS = {"roof": ROOF_NAMES, "cafe": CAFE_NAMES, "work": WORK_NAMES, "fire": FIRE_NAMES}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


_sds = [None]
NO_SHADOW_MATS = ("glass", "water", "glow", "flame", "coal", "bulb", "bottle", "screen_glow")


def ism_actor(label, sm, mat, transforms, no_shadow=False):
    """One actor with a single InstancedStaticMeshComponent carrying every queued transform of one part."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    if mat is not None:
        comp.set_material(0, mat)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:           # (also for the pack palm/shrub meshes, which keep their own materials)
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: {label}: ISM usage not flagged on {_m.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


def _sm_key(sm):
    if isinstance(sm, str):
        return sm
    try:
        return sm.get_path_name()
    except Exception:  # noqa: BLE001
        return str(sm)


class Batch:
    """Queues ISM instances by (part, mesh, material label), plus text signs and point lights to execute on
    flush. A venue builds into its own Batch, merged into the master only when the whole venue succeeds, so a
    failed venue leaves no half-built pieces (its queued meshes, texts and lights are simply dropped)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.counts = {}

    def count(self, key, n=1):
        self.counts[key] = self.counts.get(key, 0) + n

    def mesh(self, key, sm, mat, mat_label, x, y, z, yaw=0.0, s=1.0, no_shadow=False):
        ent = self.q.setdefault((key, _sm_key(sm), mat_label, no_shadow), (sm, mat, []))
        ent[2].append(xform(x, y, z, yaw, s))

    def mesh_xyz(self, key, sm, mat, mat_label, x, y, z, yaw, sx, sy, sz, no_shadow=False):
        ent = self.q.setdefault((key, _sm_key(sm), mat_label, no_shadow), (sm, mat, []))
        ent[2].append(xform(x, y, z, yaw, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size):
        self.texts.append((label, text, x, y, z, yaw, size))
        self.count("sign_text")

    def light(self, label, x, y, z, cd, radius, temp=2700.0):
        self.lights.append((label, x, y, z, cd, radius, temp))
        self.count("light")

    def merge(self, other):
        for k, (sm, mat, ts) in other.q.items():
            ent = self.q.setdefault(k, (sm, mat, []))
            ent[2].extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        for k, v in other.counts.items():
            self.counts[k] = self.counts.get(k, 0) + v

    def flush(self):
        n = 0
        for (key, _smk, mat_label, no_shadow), (sm, mat, ts) in sorted(self.q.items()):
            ism_actor(f"{key}_{mat_label}", sm, mat, ts, no_shadow)
            n += len(ts)
        skipped_lights = 0
        for t in self.texts:
            if not text_now(*t):
                self.counts["sign_text"] = self.counts.get("sign_text", 1) - 1
        for li in self.lights:
            if not light_now(*li):
                skipped_lights += 1
                self.counts["light"] = self.counts.get("light", 1) - 1
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs queued; "
            f"{len(self.lights) - skipped_lights} lights made ({skipped_lights} over budget or failed)")
        self.q, self.texts, self.lights = {}, [], []
        return n


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, opacity=None, two_sided=False):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    if two_sided:
        try:
            m.set_editor_property("two_sided", True)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: two_sided not set ({e})")
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


MAT = {}
MAT_OK = {}


def build_materials():
    specs = {
        "stone": ("M_Htpx_StonePale", (0.62, 0.61, 0.58), 0.65, 0.0, None),
        "stone_mid": ("M_Htpx_StoneMid", (0.47, 0.47, 0.46), 0.70, 0.0, None),
        "dark_stone": ("M_Htpx_DarkStone", (0.07, 0.07, 0.075), 0.35, 0.0, None),
        "white": ("M_Htpx_White", (0.80, 0.80, 0.79), 0.45, 0.0, None),
        "black_metal": ("M_Htpx_BlackMetal", (0.030, 0.030, 0.035), 0.40, 0.85, None),
        "steel": ("M_Htpx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, None),
        "brass": ("M_Htpx_Brass", (0.50, 0.36, 0.14), 0.35, 1.0, None),
        "fabric": ("M_Htpx_FabricLight", (0.62, 0.62, 0.60), 0.92, 0.0, None),
        "slate": ("M_Htpx_FabricSlate", (0.24, 0.27, 0.31), 0.90, 0.0, None),
        "fabric_white": ("M_Htpx_FabricWhite", (0.82, 0.82, 0.80), 0.85, 0.0, None),
        "soil": ("M_Htpx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, None),
        "glow": ("M_Htpx_GlowWarm", (1.00, 0.62, 0.28), 0.40, 0.0, 3.0),
        "screen_glow": ("M_Htpx_ScreenGlow", (0.35, 0.55, 0.65), 0.20, 0.0, 1.2),
        "flame": ("M_Htpx_Flame", (1.00, 0.40, 0.06), 0.40, 0.0, 4.0),
        "coal": ("M_Htpx_Coal", (0.50, 0.12, 0.02), 0.80, 0.0, 1.2),
        "bottle_amber": ("M_Htpx_BottleAmber", (0.55, 0.28, 0.06), 0.15, 0.0, 0.8),     # liquid cores
        "bottle_green": ("M_Htpx_BottleGreen", (0.08, 0.30, 0.12), 0.15, 0.0, 0.6),
        "bottle_clear": ("M_Htpx_BottleClear", (0.50, 0.55, 0.55), 0.10, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        # the umbrella canvas is two-sided: a one-sided lathe vanishes from below
        MAT[key] = make_mat(name, rgb, rough, metal, emit, two_sided=(key == "fabric_white"))
        MAT_OK[key] = True
    # translucent shells over the glowing liquid cores above (solid emissive bottles read as slugs)
    for key, (name, rgb, emit, opacity) in {
        "bottle_amber_shell": ("M_Htpx_BottleAmberShell", (0.80, 0.42, 0.10), 0.25, 0.38),
        "bottle_green_shell": ("M_Htpx_BottleGreenShell", (0.10, 0.35, 0.16), 0.20, 0.38),
        "bottle_clear_shell": ("M_Htpx_BottleClearShell", (0.75, 0.85, 0.88), 0.15, 0.25),
    }.items():
        MAT[key] = make_mat(name, rgb, 0.15, 0.0, emit, opacity=opacity)
        MAT_OK[key] = True
    # rails: own translucent lit glass (the passes' rail-glass recipe), never an opaque band
    MAT["glass"] = make_mat("M_Htpx_RailGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.18)
    log("rail glass: own translucent M_Htpx_RailGlass")
    MAT_OK["glass"] = True
    MAT_OK["palm"] = unreal.EditorAssetLibrary.does_asset_exist(PALM)
    MAT_OK["shrub"] = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not MAT_OK["palm"]:
        log(f"{PALM} not found: no palms")
    if not MAT_OK["shrub"]:
        log(f"{SHRUB} not found: planters get soil only")


# ------------------------------------------------------------------ generated meshes (no engine primitives)
# The raw-mesh machinery of hang_rooftops.py / city_rooftops.py, copied here (nothing is imported across jobs):
# every furniture piece is a real mesh built once from raw triangles, chamfered boxes, lathes and bars, each
# carrying one material; a piece is a few meshes placed with one transform. Local frame: base at z 0, centred
# on x 0, y 0; seating local forward is +x (the sitter faces +x, the backrest is on the -x side).
FLIP = True      # triangle winding of the generated meshes (as hang_rooftops.py / city_rooftops.py)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    """3x3 rotation (roll about x, then pitch about y, then yaw about z), degrees."""
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    """Raw mesh data. Each triangle keeps how it should face: ("away", point) for convex parts, ("out" / "in", axis
    point) for the walls of round parts round a vertical axis, ("dir", vector) for flat faces. build() turns every
    triangle to match, so the builders below need not care about winding."""

    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        """Copy another MD in, rotated (degrees) and moved."""
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            if mode in ("out", "in") and (abs(pitch) > 1e-6 or abs(roll) > 1e-6):
                mode = "away" if mode == "out" else mode    # only yaw keeps an axis vertical; tipped round parts are
            self.t.append((a + base, b + base, c + base, (mode, ref2)))    # closed and convex enough for "away"
        return self

    # -- convex parts
    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        """A box with every edge chamfered by e (hard edges: each face, strip and corner has its own vertices)."""
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * B, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        """A straight bar of w x h section from p0 to p1 (a strut, a rail, a rung, a cable)."""
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv (tilted blades use this)."""
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    # -- round parts round a vertical axis at (cx, cy)
    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        """A smooth round wall through prof [(z, r)] bottom to top; top/bottom caps on request. inner: the wall faces
        the axis (the inside of a stack or a shroud)."""
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=24, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=24, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a stool footring, a fire-pit rim): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
            self.quad([(cx + ri * c0, cy + ri * s0, z0), (cx + ro * c0, cy + ro * s0, z0),
                       (cx + ro * c1, cy + ro * s1, z0), (cx + ri * c1, cy + ri * s1, z0)], ("dir", (0.0, 0.0, -1.0)))
        return self


def oriented(md):
    """Every triangle of md as (a, b, c) with cross(b - a, c - a) pointing the way its facing rule says."""
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


MESH_TRIS = {}
MESHES = {}


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (city_rooftops.mesh_asset, with MD's facing rule)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESH_TRIS[name] = len(md.t)
    return sm


def mesh_of(key, md):
    """The cached SM_Htpx_<Key> asset for a part key."""
    name = "SM_Htpx_" + "".join(w.capitalize() for w in key.split("_"))
    if name not in MESHES:
        MESHES[name] = mesh_asset(name, md)
    return MESHES[name]


# ---- furniture meshes (local frame: base z 0, centred x/y, seating faces +x)
def tilted_box(sx, sy, sz):
    """A box centred on the origin, size sx x sy x sz (pitched by the caller via MD.add, for back cushions)."""
    return MD().box(-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, min(2.0, sx / 4.0))


def m_sofa():
    frame = MD()
    frame.box(-42, 40, -105, 105, 14, 36, 2.0)                       # base
    frame.box(-42, -28, -105, 105, 36, 80, 2.0)                       # back frame
    for sy in (-1.0, 1.0):
        frame.box(-42, 42, (95 if sy > 0 else -105), (105 if sy > 0 else -95), 36, 64, 1.5)   # arms
    steel = MD()
    for sx in (-34.0, 32.0):
        for sy in (-92.0, 92.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 14, 0.6)
    fabric = MD()
    for sy in (-51.5, 51.5):                                          # two seat cushions
        fabric.box(-28, 38, sy - 48, sy + 48, 36, 51, 3.0)
        fabric.add(tilted_box(14, 92, 42), (-23, sy, 60), pitch=-12.0)   # back cushions, leaning back
    return [("sofa_frame", frame, "black_metal"), ("sofa_steel", steel, "steel"), ("sofa_fabric", fabric, "fabric")]


def m_lounge_chair():
    frame = MD()
    frame.box(-45, 45, -42, 42, 16, 34, 2.0)                          # seat frame
    for sy in (-42, 42):
        frame.box(-32, 30, sy - 3, sy + 3, 34, 58, 1.2)               # arms
    frame.add(MD().box(-4, 4, -42, 42, -33, 33, 1.5), (-36, 0, 62), pitch=-38.0)  # back shell, tilted
    steel = MD()
    for sx in (-36.0, 36.0):
        for sy in (-34.0, 34.0):
            steel.box(sx - 3, sx + 3, sy - 3, sy + 3, 0, 16, 0.6)
    fabric = MD()
    fabric.box(-18, 44, -38, 38, 34, 48, 3.0)                         # seat cushion
    fabric.add(tilted_box(11, 76, 56), (-27, 0, 63), pitch=-38.0)   # back cushion
    return [("chair_frame", frame, "black_metal"), ("chair_steel", steel, "steel"), ("chair_fabric", fabric, "slate")]


def m_coffee_table():
    top = MD().box(-62, 62, -31, 31, 40, 46, 1.5)
    legs = MD()
    legs.box(-54, 54, -24, 24, 12, 16, 0.6)                           # lower shelf
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            legs.box(sx - 2.5, sx + 2.5, sy - 2.5, sy + 2.5, 0, 40, 0.4)
    return [("ctable_top", top, "stone"), ("ctable_frame", legs, "black_metal")]


def m_side_table():
    top = MD().cyl(0.0, 0.0, 52, 57, 30, 24)
    stem = MD().cyl(0.0, 0.0, 6, 52, 4, 16).cyl(0.0, 0.0, 0, 6, 19, 24)
    return [("stable_top", top, "stone"), ("stable_stem", stem, "black_metal")]


def m_dining_table():
    top = MD().cyl(0.0, 0.0, 72, 78, 58, 32)
    ped = MD().lathe(0.0, 0.0, [(0.0, 27.0), (5.0, 27.0), (8.0, 12.0), (62.0, 9.0), (72.0, 14.0)], 24, top=True)  # flange meets the top underside at 72 (was 70: a 2 cm float)
    return [("dtable_top", top, "white"), ("dtable_ped", ped, "black_metal")]


def m_dining_chair():
    fabric = MD()
    fabric.box(-22, 22, -22, 22, 44, 50, 2.5)                         # seat
    fabric.add(tilted_box(8, 42, 50), (-25, 0, 72), pitch=-10.0)  # backrest
    steel = MD()
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            steel.box(sx - 2, sx + 2, sy - 2, sy + 2, 0, 44, 0.4)
    return [("dchair_fabric", fabric, "slate"), ("dchair_steel", steel, "steel")]


def m_stool():
    metal = MD()
    metal.cyl(0.0, 0.0, 7, 76, 4.5, 16)                              # stem, base to seat underside
    metal.cyl(0.0, 0.0, 0, 7, 24, 24)                                 # base disc
    metal.tube(0.0, 0.0, 27, 31, 18, 15.5, 24)                        # footring
    for a in (0.0, 90.0, 180.0, 270.0):                               # spokes tying the ring to the stem
        r = math.radians(a)
        metal.bar((0.0, 0.0, 29.0), (16 * math.cos(r), 16 * math.sin(r), 29.0), 3.0)
    seat = MD().cyl(0.0, 0.0, 76, 84, 21, 24)
    back = MD()
    back.add(tilted_box(6, 40, 24), (-20, 0, 95), pitch=-8.0)         # low backrest on the -x side
    back.bar((-19.0, -14.0, 84.0), (-21.0, -12.0, 92.0), 3.0)         # its two supports from the seat edge
    back.bar((-19.0, 14.0, 84.0), (-21.0, 12.0, 92.0), 3.0)
    return [("stool_metal", metal, "black_metal"), ("stool_seat", seat, "fabric"), ("stool_back", back, "black_metal")]


def m_bar_counter(ln):
    body = MD()
    body.box(-35, 35, -ln / 2, ln / 2, 8, 104, 2.0)                   # dark-metal body
    body.box(-30, 30, -ln / 2 + 6, ln / 2 - 6, 0, 8, 0.8)             # kick recess
    fins = MD()
    y = -ln / 2 + 24
    while y <= ln / 2 - 24:                                           # vertical fins proud of the front (+x)
        fins.box(35, 40, y - 3, y + 3, 10, 100, 0.6)
        y += 18.0
    fins.box(38, 44, -ln / 2 + 10, ln / 2 - 10, 22, 27, 0.8)           # footrail
    top = MD().box(-46, 46, -ln / 2 - 6, ln / 2 + 6, 104, 111, 1.5)   # stone top, overhang both faces
    return [(f"bar_body{int(ln)}", body, "black_metal"), (f"bar_fins{int(ln)}", fins, "steel"),
            (f"bar_top{int(ln)}", top, "stone")]


def m_back_bar(ln):
    frame = MD()
    for sy in (-1.0, 1.0):                                            # end panels
        frame.box(-20, 20, sy * (ln / 2 - 5) - 5, sy * (ln / 2 - 5) + 5, 0, 212, 1.5)
    frame.box(-20, -16, -ln / 2, ln / 2, 0, 212, 0.8)                 # back panel
    frame.box(-20, 20, -ln / 2, ln / 2, 206, 214, 1.2)                # top
    shelves = MD()
    for z in (58, 108, 158):                                          # three bottle shelves (tops 62/112/162)
        shelves.box(-16, 17, -ln / 2 + 6, ln / 2 - 6, z, z + 4, 0.6)
    leds = MD()
    for z in (55, 105, 155):                                          # LED strip under each shelf front edge (top butts the shelf underside)
        leds.box(14, 17, -ln / 2 + 10, ln / 2 - 10, z, z + 3, 0.5)
    strip = MD().box(14, 17, -ln / 2 + 10, ln / 2 - 10, 199, 206, 0.5)   # light pelmet fixed to the top underside (206), 2 cm clear of the top-shelf bottles
    return [(f"back_frame{int(ln)}", frame, "black_metal"), (f"back_shelf{int(ln)}", shelves, "dark_stone"),
            (f"back_led{int(ln)}", leds, "glow"), (f"back_strip{int(ln)}", strip, "glow")]


def m_bottle():
    """A translucent glass shell over a smaller glowing liquid core (materials set per batch below)."""
    prof = [(0.0, 4.2), (20.0, 4.2), (24.0, 3.4), (29.0, 1.5), (32.0, 1.3)]
    shell = MD().lathe(0.0, 0.0, prof, 16, top=True)
    liquid = MD().lathe(0.0, 0.0, [(0.0, 3.1), (18.0, 3.1), (20.0, 2.4)], 12, top=True)
    return [("bottle_shell", shell, None), ("bottle_liquid", liquid, None)]


def m_pergola(span_y, span_x):
    posts = MD()
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            posts.box(sx * span_x / 2 - 7, sx * span_x / 2 + 7, sy * span_y / 2 - 7, sy * span_y / 2 + 7, 0, 282, 1.2)
    beams = MD()
    for sy in (-1.0, 1.0):                                            # front/back beams along x (full width)
        beams.box(-span_x / 2 - 10, span_x / 2 + 10, sy * span_y / 2 - 8, sy * span_y / 2 + 8, 272, 290, 1.2)
    for sx in (-1.0, 1.0):                                            # side beams along y, butted between the front/back
        beams.box(sx * span_x / 2 - 8, sx * span_x / 2 + 8, -span_y / 2 + 8, span_y / 2 - 8, 272, 290, 1.2)
    slats = MD()
    x = -span_x / 2 - 6
    while x <= span_x / 2 + 6:                                        # slats across x, gaps between
        slats.box(x, x + 9, -span_y / 2 - 14, span_y / 2 + 14, 290, 298, 0.8)
        x += 34.0
    return [(f"perg_post{int(span_x)}x{int(span_y)}", posts, "black_metal"),
            (f"perg_beam{int(span_x)}x{int(span_y)}", beams, "black_metal"),
            (f"perg_slat{int(span_x)}x{int(span_y)}", slats, "dark_stone")]


def m_umbrella():
    base = MD().cyl(0.0, 0.0, 0, 10, 27, 24)
    pole = MD().cyl(0.0, 0.0, 8, 240, 3.2, 12)
    canopy = MD().lathe(0.0, 0.0, [(230.0, 176.0), (242.0, 122.0), (252.0, 62.0), (260.0, 10.0)], 24, top=True)
    canopy.cyl(0.0, 0.0, 258, 270, 2.2, 8)
    return [("umb_base", base, "dark_stone"), ("umb_pole", pole, "steel"), ("umb_canopy", canopy, "fabric_white")]


def m_planter_long(ln=240):
    stone = MD().box(-ln / 2, ln / 2, -27, 27, 0, 52, 2.0)
    cope = MD()
    cope.box(-ln / 2 - 3, ln / 2 + 3, -33, -27, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, ln / 2 + 3, 27, 33, 52, 58, 0.8)
    cope.box(-ln / 2 - 3, -ln / 2 + 3, -27, 27, 52, 58, 0.8)
    cope.box(ln / 2 - 3, ln / 2 + 3, -27, 27, 52, 58, 0.8)
    soil = MD().box(-ln / 2 + 4, ln / 2 - 4, -23, 23, 48, 54, 0.5)
    return [("planter_stone", stone, "stone_mid"), ("planter_cope", cope, "stone"),
            ("planter_soil", soil, "soil")]


def m_planter_box(s=95):
    stone = MD().box(-s / 2, s / 2, -s / 2, s / 2, 0, 52, 2.0)
    cope = MD()
    cope.box(-s / 2 - 3, s / 2 + 3, -s / 2 - 3, -s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, s / 2 + 3, s / 2 - 3, s / 2 + 3, 52, 58, 0.8)
    cope.box(-s / 2 - 3, -s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    cope.box(s / 2 - 3, s / 2 + 3, -s / 2 + 3, s / 2 - 3, 52, 58, 0.8)
    soil = MD().box(-s / 2 + 5, s / 2 - 5, -s / 2 + 5, s / 2 - 5, 48, 54, 0.5)
    return [("pbox_stone", stone, "stone_mid"), ("pbox_cope", cope, "stone"), ("pbox_soil", soil, "soil")]


def m_fire_pit():
    bowl = MD().lathe(0.0, 0.0, [(0.0, 32.0), (8.0, 36.0), (30.0, 52.0), (40.0, 58.0)], 28, top=False, bottom=True)
    rim = MD().tube(0.0, 0.0, 38, 44, 62, 55, 28)                     # brass rim
    coals = MD().lathe(0.0, 0.0, [(14.0, 36.0), (24.0, 47.0), (34.0, 56.0)], 24, top=True)  # frustum tucked into the bowl wall (a 54 cm cylinder poked through it)
    logs = MD()
    for a in (15.0, 75.0, 135.0):
        r = math.radians(a)
        logs.bar((-34 * math.cos(r), -34 * math.sin(r), 36.0), (34 * math.cos(r), 34 * math.sin(r), 38.0), 9.0)
    flame = MD().lathe(0.0, 0.0, [(34.0, 24.0), (46.0, 15.0), (62.0, 7.0), (78.0, 1.5)], 16, top=True)
    return [("fire_bowl", bowl, "black_metal"), ("fire_rim", rim, "brass"), ("fire_coal", coals, "coal"),
            ("fire_logs", logs, "dark_stone"), ("fire_flame", flame, "flame")]


def m_bench(ln=200):
    top = MD().box(-20, 20, -ln / 2, ln / 2, 42, 49, 1.5)
    legs = MD()
    for sy in (-1.0, 1.0):
        legs.box(-16, 16, sy * (ln / 2 - 22) - 7, sy * (ln / 2 - 22) + 7, 0, 42, 1.0)
    return [("bench_top", top, "stone"), ("bench_leg", legs, "black_metal")]


def m_sign_panel(ln):
    return [(f"sign{int(ln)}", MD().box(-3, 3, -ln / 2, ln / 2, -32, 64, 0.8), "dark_stone")]


def m_festoon_pole():
    return [("fpole", MD().cyl(0.0, 0.0, 0, 6, 16, 16).cyl(0.0, 0.0, 6, 312, 3.6, 12).cyl(0.0, 0.0, 306, 318, 6, 12), "black_metal")]


def m_bulb():
    bulb = MD().lathe(0.0, 0.0, [(0.0, 1.2), (3.0, 4.4), (7.0, 4.8), (11.0, 2.6), (13.0, 1.2)], 10, top=False)
    return [("bulb", bulb, "glow")]


def m_work_table():
    """A 340 x 110 cm communal work table: pale stone top at 72..78, panel legs, a steel cable tray under the
    top and a lit power strip along the north edge of the top (78..81, no gap), clear of where laptops sit."""
    top = MD().box(-170, 170, -55, 55, 72, 78, 2.0)
    legs = MD()
    for sx in (-145.0, 145.0):
        legs.box(sx - 5, sx + 5, -45, 45, 0, 72, 0.8)
    tray = MD().box(-120, 120, -8, 8, 68, 72, 0.5)   # top abuts the top's underside at 72 (was 64..68, floating 4 cm)
    strip = MD().box(-60, 60, 42, 50, 78, 81, 0.5)
    return [("wtable_top", top, "stone"), ("wtable_leg", legs, "black_metal"),
            ("wtable_tray", tray, "steel"), ("wtable_strip", strip, "glow")]


def m_screen():
    """A free-standing outdoor screen, front facing +x: two posts with feet, a dark panel (y +-135, z 55..215)
    and a glowing screen face 3 cm proud of its front (x 5..8)."""
    posts = MD()
    for sy in (-130.0, 130.0):
        posts.box(-6, 6, sy - 5, sy + 5, 0, 215, 1.0)
    feet = MD()
    for sy in (-130.0, 130.0):
        feet.box(-28, 28, sy - 12, sy + 12, 0, 8, 0.8)
    panel = MD().box(-5, 5, -135, 135, 55, 215, 1.0)
    face = MD().box(5, 8, -118, 118, 72, 198, 0.5)
    return [("screen_post", posts, "black_metal"), ("screen_foot", feet, "steel"),
            ("screen_panel", panel, "dark_stone"), ("screen_face", face, "screen_glow")]


def m_power_bollard():
    base = MD().cyl(0.0, 0.0, 0, 6, 14, 20).cyl(0.0, 0.0, 6, 78, 5, 12)
    cap = MD().cyl(0.0, 0.0, 78, 86, 8, 16)
    dot = MD().cyl(0.0, 0.0, 86, 89, 4, 12)
    return [("pboll_base", base, "black_metal"), ("pboll_cap", cap, "steel"), ("pboll_dot", dot, "glow")]


def m_pad(w, d):
    """A stone pad slab, w+50 x d+50 (25 cm rim past the deck) and 100 cm tall at scale 1; ground venues scale
    it in z to bury their pad's ground variation exactly."""
    return [(f"pad{int(w)}x{int(d)}", MD().box(-w / 2 - 25, w / 2 + 25, -d / 2 - 25, d / 2 + 25, 0, 100, 2.0), "stone_mid")]


def m_deck(w, d):
    """Pavers (110 cm module, 2 cm joints, 5 cm thick) and a dark border strip, for a w x d venue."""
    pave = MD()
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0, y0 = -w / 2 + i * pw, -d / 2 + j * pd
            pave.box(x0 + 1, x0 + pw - 1, y0 + 1, y0 + pd - 1, 0, 5, 0.4)
    border = MD()
    bw = 22.0
    border.box(-w / 2, w / 2, -d / 2, -d / 2 + bw, 0, 6, 0.5)
    border.box(-w / 2, w / 2, d / 2 - bw, d / 2, 0, 6, 0.5)
    border.box(-w / 2, -w / 2 + bw, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    border.box(w / 2 - bw, w / 2, -d / 2 + bw, d / 2 - bw, 0, 6, 0.5)
    return [(f"deck_pave{int(w)}x{int(d)}", pave, "stone"), (f"deck_bord{int(w)}x{int(d)}", border, "dark_stone")]


def m_rail(w, d):
    """Glass rail round a w x d deck, inset 12 cm from the deck edge: posts, glass panes, shoe and top rail.
    Built from z 0 (placed on the paver tops). Corner posts are placed once."""
    inset = 12.0
    hw, hd = w / 2 - inset, d / 2 - inset
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    sides = []
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(round(ln / 145.0)) + 1)
        pts = [(p0[0] + (p1[0] - p0[0]) * i / (n - 1), p0[1] + (p1[1] - p0[1]) * i / (n - 1)) for i in range(n - 1)]
        sides.append((p0, p1, pts))
    posts, shoe, top_rail = MD(), MD(), MD()
    glass = MD()
    placed_posts = set()
    for p0, p1, pts in sides:
        allpts = pts + [p1]
        for (x, y) in allpts:
            key = (round(x), round(y))
            if key not in placed_posts:
                posts.box(x - 3, x + 3, y - 3, y + 3, 0, 112, 0.6)
                placed_posts.add(key)
        for a, b in zip(allpts[:-1], allpts[1:]):
            horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
            # segment ends run 1 cm past each post centre, embedded in the 6 cm posts (was +4: a 1 cm light slit at every post)
            if horiz:
                x0, x1 = min(a[0], b[0]) + 1, max(a[0], b[0]) - 1
                shoe.box(x0, x1, a[1] - 4, a[1] + 4, 0, 13, 0.5)
                top_rail.box(x0, x1, a[1] - 4.5, a[1] + 4.5, 106, 113, 0.8)
                glass.box(x0, x1, a[1] - 0.7, a[1] + 0.7, 13, 106, 0.3)
            else:
                y0, y1 = min(a[1], b[1]) + 1, max(a[1], b[1]) - 1
                shoe.box(a[0] - 4, a[0] + 4, y0, y1, 0, 13, 0.5)
                top_rail.box(a[0] - 4.5, a[0] + 4.5, y0, y1, 106, 113, 0.8)
                glass.box(a[0] - 0.7, a[0] + 0.7, y0, y1, 13, 106, 0.3)
    for (qx, qy) in corners:                                          # corner caps butt the rail segments edge to edge
        top_rail.box(qx - 4, qx + 4, qy - 4, qy + 4, 106, 113, 0.8)
    return [(f"rail_post{int(w)}x{int(d)}", posts, "black_metal"), (f"rail_glass{int(w)}x{int(d)}", glass, "glass"),
            (f"rail_shoe{int(w)}x{int(d)}", shoe, "black_metal"), (f"rail_top{int(w)}x{int(d)}", top_rail, "steel")]


PARTS = {}


def build_pieces():
    """Every piece's meshes, as {piece: [(part key, mesh, material key)]}; bottle parts carry no material here
    (they are queued per colour at the back bars)."""
    specs = {
        "sofa": m_sofa(), "lounge_chair": m_lounge_chair(), "coffee_table": m_coffee_table(),
        "side_table": m_side_table(), "dining_table": m_dining_table(), "dining_chair": m_dining_chair(),
        "stool": m_stool(), "umbrella": m_umbrella(), "planter_long": m_planter_long(),
        "planter_box": m_planter_box(), "fire_pit": m_fire_pit(), "festoon_pole": m_festoon_pole(),
        "bulb": m_bulb(), "work_table": m_work_table(), "screen": m_screen(), "power_bollard": m_power_bollard(),
    }
    for ln in (400.0, 600.0, 800.0):
        specs[f"bar{int(ln)}"] = m_bar_counter(ln)
        specs[f"backbar{int(ln)}"] = m_back_bar(ln)
    for (sx, sy) in ((900.0, 360.0), (700.0, 520.0)):
        specs[f"pergola{int(sx)}x{int(sy)}"] = m_pergola(sy, sx)
    for ln in (420.0, 600.0):
        specs[f"sign{int(ln)}"] = m_sign_panel(ln)
    for ln in (200.0, 300.0):
        specs[f"bench{int(ln)}"] = m_bench(ln)
    specs["bottle"] = m_bottle()
    for piece, parts in specs.items():
        PARTS[piece] = []
        for key, md, mk in parts:
            sm = mesh_of(key, md)
            PARTS[piece].append((key, sm, mk))
    log("meshes: " + ", ".join(f"{k} {v}" for k, v in sorted(MESH_TRIS.items())))
    return PARTS


def deck_meshes(w, d):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_deck(w, d)]


def rail_meshes(w, d):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_rail(w, d)]


def pad_meshes(w, d):
    return [(key, mesh_of(key, md), mk) for key, md, mk in m_pad(w, d)]


def place(b, piece, x, y, z, yaw=0.0, s=1.0):
    """Queue every part of a piece at (x, y, z) with the piece's yaw. Bottle colour is handled separately."""
    for key, sm, mk in PARTS[piece]:
        mat = MAT[mk] if mk else None
        b.mesh(key, sm, mat, mk or "own", x, y, z, yaw, s, no_shadow=(mk in NO_SHADOW_MATS if mk else False))
    b.count(piece)


def place_shrub(b, x, y, z, s):
    if MAT_OK.get("shrub"):
        b.mesh("shrub", SHRUB, None, "own", x, y, z,
               random.Random(int(x * 3 + y * 7 + z) & 0x7FFFFFFF).uniform(0, 360), s)
        b.count("shrub")


def place_palm(b, x, y, z, s):
    if MAT_OK.get("palm"):
        b.mesh("palm", PALM, None, "own", x, y, z,
               random.Random(int(x * 5 + y * 11) & 0x7FFFFFFF).uniform(0, 360), s)
        b.count("palm")


BOTTLE_MATS = ("bottle_amber", "bottle_green", "bottle_clear")
SHELF_TOPS = (62.0, 112.0, 162.0)     # m_back_bar shelf boxes are z..z+4 from 58/108/158


def bottles_on_shelf(b, cx, cy, z, yaw, ln, shelf_top, rng):
    """A row of lit bottles standing on one back-bar shelf top. The shelf runs along local y; front faces +x.
    Bottle bases sit exactly on the shelf top (the shelf_top values above are the shelf boxes' top faces)."""
    n = max(4, int(ln // 55))
    for i in range(n):
        ly = -ln / 2 + 40 + (ln - 80) * (i + 0.5) / n + rng.uniform(-6, 6)
        wx, wy = local(cx, cy, yaw, 2, ly)
        mk = BOTTLE_MATS[rng.randrange(3)]
        sc = rng.uniform(0.9, 1.1)
        for key, sm, _mk0 in PARTS["bottle"]:      # glass shell over the glowing liquid core, same transform
            matkey = mk + "_shell" if key == "bottle_shell" else mk
            b.mesh(key, sm, MAT[matkey], matkey, wx, wy, z + shelf_top, yaw, sc, no_shadow=True)
    b.count("bottle_row", n)


# ------------------------------------------------------------------ lights and text (executed on Batch.flush)
def light_now(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return False
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


def text_now(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        return True
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")
        return False


def flush_wire(b, wires, cx, cy, cz, vyaw, idx):
    if not wires.t:
        return
    key = f"wire{idx}"
    sm = mesh_asset(f"SM_Htpx_Wire{idx}", wires)
    MESHES[f"SM_Htpx_Wire{idx}"] = sm
    b.mesh(key, sm, MAT["black_metal"], "black_metal", cx, cy, cz, vyaw, 1.0, no_shadow=True)
    b.count("wire_run")


# ------------------------------------------------------------------ venue frame helpers
# Venue-local frame: rect centred on (0, 0), w along local x, d along local y, turned vyaw (0 or 90) in the
# world. z arguments are absolute world heights (deck top unless stated). Every piece goes through vput /
# vtext / vlight, which rotate the local offset and add vyaw to the piece yaw.
def vput(b, piece, cx, cy, vyaw, z, lx, ly, yaw=0.0, s=1.0):
    x, y = local(cx, cy, vyaw, lx, ly)
    place(b, piece, x, y, z, yaw + vyaw, s)


def vtext(b, label, text, cx, cy, vyaw, lx, ly, z, yaw_local, size):
    x, y = local(cx, cy, vyaw, lx, ly)
    b.text(label, text, x, y, z, yaw_local + vyaw, size)


def vlight(b, label, cx, cy, vyaw, lx, ly, z, cd, radius, temp=2700.0):
    x, y = local(cx, cy, vyaw, lx, ly)
    b.light(label, x, y, z, cd, radius, temp)


def sign_size(name, panel_len):
    """Text height that keeps a name inside its panel (about 0.62 of the height per character, capped)."""
    return max(26.0, min(48.0, (panel_len - 50.0) / (0.62 * max(1, len(name)))))


def planter_row(b, cx, cy, vyaw, z, lx0, ly0, lx1, ly1, n, rng):
    """Long planters from (lx0, ly0) to (lx1, ly1) in venue-local coords (axis-aligned runs), shrubs on soil."""
    dx, dy = lx1 - lx0, ly1 - ly0
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lx0 + dx * t, ly0 + dy * t
        yaw = 0.0 if abs(dy) < 1 else 90.0
        vput(b, "planter_long", cx, cy, vyaw, z, x, y, yaw)
        offs = []
        ln = math.hypot(dx, dy) / n
        for k in range(3):
            offs.append(-ln / 2 + 40 + (ln - 80) * (k + 0.5) / 3)
        for off in offs:
            sx, sy = local(x, y, yaw, off, 0)
            wx, wy = local(cx, cy, vyaw, sx, sy)
            place_shrub(b, wx, wy, z + 54, rng.uniform(0.48, 0.60))


def wire_run(b, cx, cy, cz, vyaw, wires, p0, p1):
    """One sagging festoon run in venue-local coords (z relative to the deck bottom cz): bars into `wires`
    (the mesh is placed at the venue origin later) and bulb instances at the world points along the run."""
    steps = max(4, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 60.0))
    prev = p0
    for i in range(1, steps + 1):
        t = i / float(steps)
        p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
             p0[2] + (p1[2] - p0[2]) * t - 55 * 4 * t * (1 - t))
        wires.bar(prev, p, 1.1)
        if i < steps:
            wx, wy = local(cx, cy, vyaw, p[0], p[1])
            b.mesh("bulb", PARTS["bulb"][0][1], MAT["glow"], "glow", wx, wy, cz + p[2] - 13, vyaw, 1.0, no_shadow=True)
            b.count("bulb")
        prev = p


def draw_deck(b, cx, cy, vyaw, zbase, w, d, rail=False):
    """Paver deck at zbase (top zbase+5), optional glass rail on the paver tops. Returns the deck top z."""
    for key, sm, mk in deck_meshes(w, d):
        b.mesh(key, sm, MAT[mk], mk, cx, cy, zbase, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
    b.count("deck")
    if rail:
        for key, sm, mk in rail_meshes(w, d):
            b.mesh(key, sm, MAT[mk], mk, cx, cy, zbase + 5, vyaw, 1.0, no_shadow=(mk in NO_SHADOW_MATS))
        b.count("rail")
    return zbase + 5.0


def draw_pad_deck(b, cx, cy, vyaw, base, top, w, d):
    """Ground venue floor: a stone pad slab from base to top (its 100 cm mesh scaled in z), paver deck on top.
    Returns the deck top z the furniture stands on."""
    for key, sm, mk in pad_meshes(w, d):
        b.mesh_xyz(key, sm, MAT[mk], mk, cx, cy, base, vyaw, 1.0, 1.0, (top - base) / 100.0)
    b.count("pad")
    return draw_deck(b, cx, cy, vyaw, top, w, d, rail=False)


def dining_set(b, cx, cy, vyaw, z, tx, ty, umbrella_side=0):
    """A round dining table with four chairs facing it, and optionally an umbrella offset toward the centre."""
    vput(b, "dining_table", cx, cy, vyaw, z, tx, ty, 0.0)
    for a in (40.0, 140.0, 220.0, 320.0):
        vput(b, "dining_chair", cx, cy, vyaw, z,
             tx + 108 * math.cos(math.radians(a)), ty + 108 * math.sin(math.radians(a)), a + 180.0)
    if umbrella_side:
        vput(b, "umbrella", cx, cy, vyaw, z, tx + umbrella_side * 150, ty + 150, 0.0)
    b.count("dining_set")


# ------------------------------------------------------------------ rooftop venues (hang_rooftops layouts, venue-frame)
def build_roof_cocktail(b, cx, cy, zroof, w, d, vyaw, idx, name):
    z = draw_deck(b, cx, cy, vyaw, zroof, w, d, rail=True)
    rng = random.Random(SEED + idx * 131)
    # bar along the south edge: back-bar against the rail, counter in front, stools facing it (-y)
    bar_y = -d / 2 + 235
    vput(b, "backbar800", cx, cy, vyaw, z, -60, -d / 2 + 88, 90.0)
    vput(b, "bar800", cx, cy, vyaw, z, -60, bar_y, 90.0)
    for i in range(6):
        vput(b, "stool", cx, cy, vyaw, z, -60 - 330 + i * 132, bar_y + 97, -90.0)   # seat edge 30 cm off the bar top
    bx, by = local(cx, cy, vyaw, -60, -d / 2 + 88)
    for top in SHELF_TOPS:
        bottles_on_shelf(b, bx, by, z, 90.0 + vyaw, 800.0, top, rng)
    # pergola over the bar, sign on its front beam facing into the venue (+y)
    vput(b, "pergola900x360", cx, cy, vyaw, z, -60, -d / 2 + 205, 0.0)
    sign_y = -d / 2 + 396   # back face flush on the front beam's +y face (393); panel top 290 meets the slat undersides, never stabbed by them
    vput(b, "sign420", cx, cy, vyaw, z + 226, -60, sign_y, 90.0)
    vtext(b, f"sign{idx}", name, cx, cy, vyaw, -60, sign_y + 6, z + 242, 90.0, sign_size(name, 420.0))
    vlight(b, f"bar{idx}", cx, cy, vyaw, -60, bar_y + 40, z + 245, 90.0, 850.0, 2700.0)
    # fire-pit lounge at the centre-north, chairs facing the fire
    fx, fy = -80, d * 0.10
    vput(b, "fire_pit", cx, cy, vyaw, z, fx, fy, 0.0)
    vput(b, "sofa", cx, cy, vyaw, z, fx + 240, fy, 180.0)
    vput(b, "coffee_table", cx, cy, vyaw, z, fx + 145, fy, 90.0)   # between sofa (front 200) and fire rim (62), long axis along the sofa
    vput(b, "lounge_chair", cx, cy, vyaw, z, fx - 235, fy - 110, 45.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, fx - 235, fy + 110, -45.0)
    vput(b, "side_table", cx, cy, vyaw, z, fx + 240, fy + 170, 0.0)
    vput(b, "side_table", cx, cy, vyaw, z, fx - 120, fy + 205, 0.0)
    vlight(b, f"fire{idx}", cx, cy, vyaw, fx, fy, z + 110, 65.0, 700.0, 2200.0)
    # dining tables on the east side, chairs facing the tables
    for tx_, ty_ in ((w / 2 - 330, -d * 0.16), (w / 2 - 330, d * 0.30)):
        dining_set(b, cx, cy, vyaw, z, tx_, ty_, umbrella_side=-1)
    planter_row(b, cx, cy, vyaw, z, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, vyaw, z, -w / 2 + 105, -d * 0.05, -w / 2 + 105, d / 2 - 330, 2, rng)
    # string lights: pergola front corners to festoon poles at the north corners, then pole to pole
    for (px_, py_) in ((-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210)):
        vput(b, "festoon_pole", cx, cy, vyaw, z, px_, py_, 0.0)
    wires = MD()
    p_a = (-60 - 450, -d / 2 + 385, 5 + 292)
    p_b = (-60 + 450, -d / 2 + 385, 5 + 292)
    p_nw = (-w / 2 + 210, d / 2 - 210, 5 + 312)
    p_ne = (w / 2 - 210, d / 2 - 210, 5 + 312)
    for p0, p1 in ((p_a, p_nw), (p_b, p_ne), (p_nw, p_ne)):
        wire_run(b, cx, cy, zroof, vyaw, wires, p0, p1)
    flush_wire(b, wires, cx, cy, zroof, vyaw, idx)
    vlight(b, f"lounge{idx}", cx, cy, vyaw, fx, fy + 260, z + 200, 40.0, 800.0, 2700.0)


def build_roof_terrace(b, cx, cy, zroof, w, d, vyaw, idx, name):
    z = draw_deck(b, cx, cy, vyaw, zroof, w, d, rail=True)
    rng = random.Random(SEED + idx * 149)
    # bench along the east rail, facing the view (+x): sitters face +x, bench length along y
    vput(b, "bench200", cx, cy, vyaw, z, w / 2 - 175, 0, 0.0)
    # fire-pit cluster centre-west, sofa facing east across the fire toward the view
    fx, fy = -w * 0.05, -d * 0.05
    vput(b, "fire_pit", cx, cy, vyaw, z, fx, fy, 0.0)
    vput(b, "sofa", cx, cy, vyaw, z, fx - 250, fy, 0.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, fx + 150, fy - 190, 135.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, fx + 150, fy + 190, -135.0)
    vput(b, "coffee_table", cx, cy, vyaw, z, fx - 150, fy, 90.0)   # long axis along the sofa, centred between sofa front (-210) and the fire
    vlight(b, f"fire{idx}", cx, cy, vyaw, fx, fy, z + 110, 65.0, 700.0, 2200.0)
    # pergola shade over the north-west corner lounge
    vput(b, "pergola700x520", cx, cy, vyaw, z, -w / 2 + 470, d / 2 - 380, 0.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, -w / 2 + 380, d / 2 - 460, 90.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, -w / 2 + 560, d / 2 - 460, 90.0)
    vput(b, "side_table", cx, cy, vyaw, z, -w / 2 + 470, d / 2 - 300, 0.0)
    # short drinks counter at the south-west, stools facing it, sign above on two festoon posts facing +x
    vput(b, "backbar400", cx, cy, vyaw, z, -w / 2 + 70, -d * 0.20, 0.0)
    vput(b, "bar400", cx, cy, vyaw, z, -w / 2 + 215, -d * 0.20, 0.0)
    for i in range(3):
        vput(b, "stool", cx, cy, vyaw, z, -w / 2 + 312, -d * 0.20 - 130 + i * 130, 180.0)   # seat edge 30 cm off the bar top
    bx, by = local(cx, cy, vyaw, -w / 2 + 70, -d * 0.20)
    for top in SHELF_TOPS:
        bottles_on_shelf(b, bx, by, z, vyaw, 400.0, top, rng)
    for oy in (-190, 190):   # sign posts at the panel ends (210), 20 cm of panel overhang each side
        vput(b, "festoon_pole", cx, cy, vyaw, z, -w / 2 + 140, -d * 0.20 + oy, 0.0)
    vput(b, "sign420", cx, cy, vyaw, z + 252, -w / 2 + 140, -d * 0.20, 0.0)
    vtext(b, f"sign{idx}", name, cx, cy, vyaw, -w / 2 + 146, -d * 0.20, z + 268, 0.0, sign_size(name, 420.0))
    vlight(b, f"bar{idx}", cx, cy, vyaw, -w / 2 + 300, -d * 0.20, z + 210, 70.0, 750.0, 2700.0)
    # palms in planter boxes at the north-east and south-east corners, clear of the bench
    for py_ in (d / 2 - 260, -d / 2 + 260):
        vput(b, "planter_box", cx, cy, vyaw, z, w / 2 - 330, py_, 0.0)
        px_, py2_ = local(cx, cy, vyaw, w / 2 - 330, py_)
        place_palm(b, px_, py2_, z + 52, 0.55)
    planter_row(b, cx, cy, vyaw, z, -w / 2 + 330, d / 2 - 105, w / 2 - 330, d / 2 - 105, 2, rng)
    planter_row(b, cx, cy, vyaw, z, -w / 2 + 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 2, rng)
    # string lights: festoon poles at the corners (the two bar posts double as south-west anchors)
    pole_pts = []
    for (px_, py_) in ((-w / 2 + 210, d / 2 - 210), (w / 2 - 210, d / 2 - 210),
                       (-w / 2 + 140, -d * 0.20 - 190), (-w / 2 + 210, -d / 2 + 210)):
        pole_pts.append((px_, py_, 5 + 312))
    for (px_, py_, _pz) in (pole_pts[0], pole_pts[1], pole_pts[3]):
        vput(b, "festoon_pole", cx, cy, vyaw, z, px_, py_, 0.0)
    wires = MD()
    for p0, p1 in ((pole_pts[0], pole_pts[1]), (pole_pts[1], pole_pts[3]), (pole_pts[3], pole_pts[2])):
        wire_run(b, cx, cy, zroof, vyaw, wires, p0, p1)
    flush_wire(b, wires, cx, cy, zroof, vyaw, idx)
    vlight(b, f"lounge{idx}", cx, cy, vyaw, fx, fy, z + 190, 40.0, 800.0, 2700.0)


# ------------------------------------------------------------------ ground venues (pad + deck, no rail: pad edge <= ~1 m)
def build_cafe_terrace(b, cx, cy, base, top, w, d, vyaw, idx, name):
    """Food-hall terrace: drinks kiosk under a pergola along the north edge, dining sets south, planter row,
    festoon wires across the front. Assumes w >= 1100, d >= 800."""
    z = draw_pad_deck(b, cx, cy, vyaw, base, top, w, d)
    rng = random.Random(SEED + idx * 167)
    kx, ky = -80.0, d / 2 - 255           # kiosk counter centre; back-bar 160 cm behind it, stools 120 in front
    vput(b, "backbar600", cx, cy, vyaw, z, kx, d / 2 - 95, -90.0)
    vput(b, "bar600", cx, cy, vyaw, z, kx, ky, -90.0)
    for i in range(4):
        vput(b, "stool", cx, cy, vyaw, z, kx - 195 + i * 130, ky - 97, 90.0)   # seat edge 30 cm off the bar top
    bx, by = local(cx, cy, vyaw, kx, d / 2 - 95)
    for shelf_top in SHELF_TOPS:
        bottles_on_shelf(b, bx, by, z, -90.0 + vyaw, 600.0, shelf_top, rng)
    vput(b, "pergola900x360", cx, cy, vyaw, z, kx, d / 2 - 205, 0.0)
    # sign on the pergola's south beam, facing south (-y) over the tables: panel just south of the beam face
    vput(b, "sign600", cx, cy, vyaw, z + 226, kx, d / 2 - 396, 90.0)   # panel top 290 meets the slat undersides (was 312: slats stabbed through it)
    vtext(b, f"sign{idx}", name, cx, cy, vyaw, kx, d / 2 - 402, z + 242, -90.0, sign_size(name, 600.0))
    vlight(b, f"kiosk{idx}", cx, cy, vyaw, kx, ky - 30, z + 240, 85.0, 850.0, 2700.0)
    dining_set(b, cx, cy, vyaw, z, -w / 2 + 330, -d * 0.18, umbrella_side=1)
    dining_set(b, cx, cy, vyaw, z, w / 2 - 330, -d * 0.18, umbrella_side=-1)
    planter_row(b, cx, cy, vyaw, z, -w / 2 + 330, -d / 2 + 105, w / 2 - 330, -d / 2 + 105, 2, rng)
    for (px_, py_) in ((-w / 2 + 200, -d / 2 + 200), (w / 2 - 200, -d / 2 + 200)):
        vput(b, "festoon_pole", cx, cy, vyaw, z, px_, py_, 0.0)
    wires = MD()
    p_sw = (-w / 2 + 200, -d / 2 + 200, 5 + 312)
    p_se = (w / 2 - 200, -d / 2 + 200, 5 + 312)
    p_pw = (kx - 450, d / 2 - 385, 5 + 292)
    p_pe = (kx + 450, d / 2 - 385, 5 + 292)
    for p0, p1 in ((p_pw, p_sw), (p_pe, p_se), (p_sw, p_se)):
        wire_run(b, cx, cy, top, vyaw, wires, p0, p1)
    flush_wire(b, wires, cx, cy, top, vyaw, idx)
    vlight(b, f"lounge{idx}", cx, cy, vyaw, 0, -d * 0.15, z + 200, 40.0, 800.0, 2700.0)


def build_work_lounge(b, cx, cy, base, top, w, d, vyaw, idx, name):
    """Outdoor work-and-talk lounge: pergola talk cluster west, communal work table east with chairs both
    sides, a screen on the north edge, a bench south, planters, power bollards and festoon wires.
    Assumes w >= 1100, d >= 800."""
    z = draw_pad_deck(b, cx, cy, vyaw, base, top, w, d)
    rng = random.Random(SEED + idx * 181)
    # talk cluster under the pergola at the west: sofa facing east, two chairs facing west, coffee table between
    # (pergola posts at x -510..190, y -200..320: inside an 1100-wide deck with 40 cm to spare at the west edge)
    vput(b, "pergola700x520", cx, cy, vyaw, z, -160, 60, 0.0)
    vput(b, "sofa", cx, cy, vyaw, z, -310, 60, 0.0)
    vput(b, "coffee_table", cx, cy, vyaw, z, -195, 60, 90.0)   # long axis along the sofa (was across it, floating mid-cluster)
    vput(b, "lounge_chair", cx, cy, vyaw, z, -90, -90, 180.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, -90, 210, 180.0)
    vput(b, "side_table", cx, cy, vyaw, z, -90, 60, 0.0)   # between the two chairs, as before, pulled in with them
    # communal work table east, chairs facing it from both long sides
    vput(b, "work_table", cx, cy, vyaw, z, 330, 60, 0.0)
    for tx_ in (230.0, 330.0, 430.0):
        vput(b, "dining_chair", cx, cy, vyaw, z, tx_, 165, -90.0)   # seat edge 28 cm off the table edge, both sides
        vput(b, "dining_chair", cx, cy, vyaw, z, tx_, -45, 90.0)
    vput(b, "power_bollard", cx, cy, vyaw, z, 150, -20, 0.0)
    vput(b, "power_bollard", cx, cy, vyaw, z, 150, 140, 0.0)
    # screen on the north edge facing south into the work area: its glowing face is 8 cm south of its centre,
    # so the lettering sits 10.5 cm south of the centre (2.5 cm proud of the face), facing south
    vput(b, "screen", cx, cy, vyaw, z, 330, d / 2 - 140, -90.0)
    vtext(b, f"screen{idx}", "WORK LOUNGE", cx, cy, vyaw, 330, d / 2 - 150.5, z + 150, -90.0, 30.0)
    # bench along the south edge facing north into the venue
    vput(b, "bench300", cx, cy, vyaw, z, -350, -d / 2 + 170, 90.0)
    planter_row(b, cx, cy, vyaw, z, -w / 2 + 220, d / 2 - 105, 50, d / 2 - 105, 1, rng)
    # overhead sign between two festoon posts over the east end, facing west (-x) into the venue
    for oy in (-190, 190):   # posts at the panel ends (210) less 20 cm overhang; clear of the screen panel behind the north post
        vput(b, "festoon_pole", cx, cy, vyaw, z, w / 2 - 180, 60 + oy, 0.0)
    vput(b, "sign420", cx, cy, vyaw, z + 252, w / 2 - 180, 60, 0.0)
    vtext(b, f"sign{idx}", name, cx, cy, vyaw, w / 2 - 186, 60, z + 268, 180.0, sign_size(name, 420.0))
    vlight(b, f"talk{idx}", cx, cy, vyaw, -160, 60, z + 240, 60.0, 800.0, 2700.0)
    vlight(b, f"work{idx}", cx, cy, vyaw, 330, 60, z + 210, 55.0, 800.0, 2700.0)
    # west festoon poles stand clear of the pergola (its posts are at x -510..190, y -200..320)
    vput(b, "festoon_pole", cx, cy, vyaw, z, -w / 2 + 100, d / 2 - 100, 0.0)
    vput(b, "festoon_pole", cx, cy, vyaw, z, -w / 2 + 100, -d / 2 + 100, 0.0)
    wires = MD()
    p_nw = (-w / 2 + 100, d / 2 - 100, 5 + 312)
    p_sw = (-w / 2 + 100, -d / 2 + 100, 5 + 312)
    p_se = (w / 2 - 180, 60 - 190, 5 + 312)
    for p0, p1 in ((p_nw, p_sw), (p_sw, p_se)):
        wire_run(b, cx, cy, top, vyaw, wires, p0, p1)
    flush_wire(b, wires, cx, cy, top, vyaw, idx)


def build_fire_lounge(b, cx, cy, base, top, w, d, vyaw, idx, name):
    """Fire-pit talk lounge: fire pit centre-north ringed by a sofa and two lounge chairs facing it, a bench
    on the west edge, palm planter boxes, a planter row south and festoon wires. Assumes w, d >= 1000."""
    z = draw_pad_deck(b, cx, cy, vyaw, base, top, w, d)
    rng = random.Random(SEED + idx * 197)
    fx, fy = 0.0, 80.0
    vput(b, "fire_pit", cx, cy, vyaw, z, fx, fy, 0.0)
    vput(b, "sofa", cx, cy, vyaw, z, fx + 260, fy, 180.0)
    vput(b, "coffee_table", cx, cy, vyaw, z, fx + 145, fy, 90.0)   # long axis along the sofa, centred between sofa front (220) and the fire
    vput(b, "lounge_chair", cx, cy, vyaw, z, fx - 250, fy - 170, 35.0)
    vput(b, "lounge_chair", cx, cy, vyaw, z, fx - 250, fy + 170, -35.0)
    vput(b, "side_table", cx, cy, vyaw, z, fx - 250, fy, 0.0)
    vlight(b, f"fire{idx}", cx, cy, vyaw, fx, fy, z + 110, 65.0, 700.0, 2200.0)
    vput(b, "bench200", cx, cy, vyaw, z, w / 2 - 180, -140, 180.0)   # east edge, facing west into the fire circle
    for px_ in (-(w / 2 - 180), w / 2 - 180):
        vput(b, "planter_box", cx, cy, vyaw, z, px_, d / 2 - 180, 0.0)
        wx_, wy_ = local(cx, cy, vyaw, px_, d / 2 - 180)
        place_palm(b, wx_, wy_, z + 52, 0.55)
    planter_row(b, cx, cy, vyaw, z, -200, -d / 2 + 105, 200, -d / 2 + 105, 1, rng)
    # sign on two festoon posts along the south edge, facing north (+y) into the venue
    for ox in (-190, 190):   # posts at the panel ends (210) less 20 cm overhang
        vput(b, "festoon_pole", cx, cy, vyaw, z, ox, -d / 2 + 170, 0.0)
    vput(b, "sign420", cx, cy, vyaw, z + 252, 0, -d / 2 + 170, 90.0)
    vtext(b, f"sign{idx}", name, cx, cy, vyaw, 0, -d / 2 + 176, z + 268, 90.0, sign_size(name, 420.0))
    vput(b, "festoon_pole", cx, cy, vyaw, z, -w / 2 + 210, d / 2 - 210, 0.0)
    vput(b, "festoon_pole", cx, cy, vyaw, z, w / 2 - 210, d / 2 - 210, 0.0)
    wires = MD()
    p_nw = (-w / 2 + 210, d / 2 - 210, 5 + 312)
    p_ne = (w / 2 - 210, d / 2 - 210, 5 + 312)
    p_sw = (-190, -d / 2 + 170, 5 + 312)
    p_se = (190, -d / 2 + 170, 5 + 312)
    for p0, p1 in ((p_nw, p_ne), (p_nw, p_sw), (p_ne, p_se)):
        wire_run(b, cx, cy, top, vyaw, wires, p0, p1)
    flush_wire(b, wires, cx, cy, top, vyaw, idx)
    vlight(b, f"lounge{idx}", cx, cy, vyaw, 0, 300, z + 190, 40.0, 800.0, 2700.0)


ROOF_BUILDERS = {"cocktail": build_roof_cocktail, "terrace": build_roof_terrace}
ROOF_SIZES = {
    "cocktail": [(1900.0, 1500.0), (1700.0, 1400.0), (1500.0, 1300.0)],
    "terrace": [(1800.0, 1500.0), (1600.0, 1400.0), (1400.0, 1200.0)],
}
GROUND_BUILDERS = {"cafe": build_cafe_terrace, "work": build_work_lounge, "fire": build_fire_lounge}
GROUND_SIZES = {
    "cafe": [(1200.0, 900.0), (1100.0, 800.0)],
    "work": [(1200.0, 900.0), (1100.0, 800.0)],
    "fire": [(1100.0, 1100.0), (1000.0, 1000.0)],
}


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method, Tech Park scope)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden (jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition HLOD stand-ins and hidden actors; this job's own pieces are all destroyed at the start."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def block_at(x, y):
    """The outskirts block containing (x, y), or None (streets and outside the plan)."""
    for c in sorted(OP.ALL_COLS):
        x0, x1 = OP.ALL_COLS[c]
        if min(x0, x1) <= x < max(x0, x1):
            for r in sorted(OP.ALL_ROWS):
                y0, y1 = OP.ALL_ROWS[r]
                if min(y0, y1) <= y < max(y0, y1):
                    return f"{c}-{r}"
    return None


def scan(clear, blocks):
    """Flat tchx roof-slab points on a 6 m lattice over the Tech Park blocks, grouped into connected roof
    planes; also records which block holds the food hall (tchx_hall_* hits) and the central park terrace
    (tchx_terrace_pave_* hits) so the ground venues can favour those blocks. Returns (clusters, hall_block,
    park_block)."""
    x_lo = min(OP.block(b)[0] for b in blocks)
    x_hi = max(OP.block(b)[1] for b in blocks)
    y_lo = min(OP.block(b)[2] for b in blocks)
    y_hi = max(OP.block(b)[3] for b in blocks)
    hall_block = None
    park_block = None
    pts = {}          # (i, j) -> (x, y, z, label)
    ni = int((x_hi - x_lo) / STEP)
    nj = int((y_hi - y_lo) / STEP)
    for i in range(ni):
        x = x_lo + (i + 0.5) * STEP
        for j in range(nj):
            y = y_lo + (j + 0.5) * STEP
            z, who = roof_at(clear, x, y)
            if who.startswith("tchx_hall_") and hall_block is None:
                hall_block = block_at(x, y)
            elif who.startswith("tchx_terrace_pave_") and park_block is None:
                park_block = block_at(x, y)
            if z is None or not who.startswith(ROOF_LABELS):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and wn == who:
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who)
    # connected components on the lattice (4-neighbours, same slab actor, same height)
    seen = set()
    out = []
    for key in sorted(pts):
        if key in seen:
            continue
        stack = [key]
        seen.add(key)
        comp = []
        while stack:
            cur = stack.pop()
            comp.append(cur)
            ci, cj = cur
            x, y, z, who = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                nx_, ny_, nz, nwho = pts[nb]
                if nwho == who and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        out.append({"label": pts[comp[0]][3], "z": zmed,
                    "bbox": (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2),
                    "npts": len(comp)})
    out.sort(key=lambda c: (-c["z"], c["label"], c["bbox"][0], c["bbox"][2]))
    log(f"roof planes: {len(out)} flat tchx roof slabs (wing/lab, flat on a 6 m lattice)")
    for c in out[:40]:
        bb = c["bbox"]
        log(f"  roof {c['label']} z {c['z']:.0f}, {(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, "
            f"{c['npts']} flat points, block {block_at((bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2)}")
    log(f"traced food-hall block: {hall_block or 'none found'}; central-park terrace block: {park_block or 'none found'}")
    return out, hall_block, park_block


def clearance_ok(clear, cx, cy, z, w, d, vyaw):
    """The 4 m clearance check over the venue box at roof height (parapets, plant, cores all block)."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, vyaw)
    why = clear.blocked_by(x0, x1, y0, y1, z + 1, z + 400, margin=MARGIN)
    return why, (x0, x1, y0, y1)


def support_ok(clear, label, cx, cy, z, w, d, vyaw):
    """Dense trace grid over the venue (plus perimeter and a ring 2 m outside): every sample must land on the
    one slab at the one height, so parapet tops, plant bases and slab edges just outside the rail also reject."""
    pts = []
    xs = []
    lx = -w / 2 + 75
    while lx <= w / 2 - 74:
        xs.append(lx)
        lx += 150.0
    ys = []
    ly = -d / 2 + 75
    while ly <= d / 2 - 74:
        ys.append(ly)
        ly += 150.0
    for gx in xs:
        for gy in ys:
            pts.append((gx, gy))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20))
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((-w / 2 + 20, -d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
    ap = 200.0
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    for (gx, gy) in pts:
        wx, wy = local(cx, cy, vyaw, gx, gy)
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - z) > FLAT_TOL or who != label:
            return False, (wx, wy, zn, who)
    return True, None


def try_roof_venue(clear, cluster, w, d, vyaw, tries=60):
    """Search centre-out inside the traced slab for one validated spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    fw = d if vyaw == 90 else w
    fd = w if vyaw == 90 else d
    cx0, cx1 = bb[0] + fw / 2, bb[1] - fw / 2
    cy0, cy1 = bb[2] + fd / 2, bb[3] - fd / 2
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2, (bb[2] + bb[3]) / 2
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    for _dist, gx, gy in cands[:tries]:
        why, _bounds = clearance_ok(clear, gx, gy, cluster["z"], w, d, vyaw)
        if why is not None:
            continue
        ok, _bad = support_ok(clear, cluster["label"], gx, gy, cluster["z"], w, d, vyaw)
        if ok:
            return gx, gy
    return None


# ------------------------------------------------------------------ ground pads and candidates
def ground_pad(clear, cx, cy, w, d, vyaw, what):
    """(base, top) for a level pad at (cx, cy): 5x5 ground samples over the footprint plus rim (extreme
    samples first, so a steep spot aborts after a few traces), variation at most PAD_SLOPE, and the whole
    box clear to pergola height (then claimed). None (logged) otherwise."""
    offs = []
    for i in range(5):
        for j in range(5):
            offs.append(((i / 4.0 - 0.5) * (w + 2 * PAD_RIM), (j / 4.0 - 0.5) * (d + 2 * PAD_RIM)))
    offs.sort(key=lambda o: -max(abs(o[0]), abs(o[1])))
    mn = mx = None
    for (lx, ly) in offs:
        wx, wy = local(cx, cy, vyaw, lx, ly)
        z = clear.ground(wx, wy)
        if z is None:
            log(f"skip {what}: no ground in the pad samples")
            return None
        mn = z if mn is None else min(mn, z)
        mx = z if mx is None else max(mx, z)
        if mx - mn > PAD_SLOPE:
            log(f"skip {what}: ground varies {mx - mn:.0f} cm over the pad (over {PAD_SLOPE:.0f})")
            return None
    base, top = mn - 50.0, mx + 6.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * PAD_RIM, d + 2 * PAD_RIM, vyaw)
    if not clear.is_clear(x0, x1, y0, y1, base, top + 360, margin=50.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, base, top + 360)
    return base, top


def ground_candidates(block, rng):
    """Shuffled lattice centres round a block (world-axis offsets from its centre), centre walk/entrance bands
    excluded. Orientation alternates per try in try_ground."""
    cx, cy = block_centre(block)
    out = []
    for dx in range(-3600, 3601, 600):
        for dy in range(-3600, 3601, 600):
            if abs(dx) < 600 or abs(dy) < 600:
                continue
            out.append((cx + dx, cy + dy, dx, dy))
    rng.shuffle(out)
    return out


def try_ground(clear, block, kind, idx, name, master):
    """One ground venue of `kind` on `block`: the first shuffled candidate (either orientation, largest size
    first) whose pad is level and clear. Builds into a local Batch and merges on success. Returns True/False."""
    builder = GROUND_BUILDERS[kind]
    rng = random.Random(OP.seed(f"htpx-{block}-{kind}"))
    cands = ground_candidates(block, rng)
    for (w, d) in GROUND_SIZES[kind]:
        tried = 0
        for (wx, wy, dx, dy) in cands:
            if tried >= 26:
                break
            vyaw = 0.0 if tried % 2 == 0 else 90.0
            tried += 1
            fw = d if vyaw == 90 else w
            fd = w if vyaw == 90 else d
            if abs(dx) + fw / 2 > LINE_B or abs(dy) + fd / 2 > LINE_B:
                continue
            # the pad (footprint plus its rim) must also clear the block centre walk bands (the park's walks
            # out to the four streets are 640 cm wide on both centre axes; entrances run on the centre lines)
            if abs(dx) < fw / 2 + PAD_RIM + 320 or abs(dy) < fd / 2 + PAD_RIM + 320:
                continue
            what = f"{kind} lounge on {block} at ({wx:.0f},{wy:.0f})"
            got = ground_pad(clear, wx, wy, w, d, vyaw, what)
            if got is None:
                continue
            base, top = got
            local_b = Batch()
            try:
                builder(local_b, wx, wy, base, top, w, d, vyaw, idx, name)
            except Exception as e:  # noqa: BLE001
                # the pad claim stays (that spot is spent), but keep searching the block's other candidates
                log(f"{what}: build failed, nothing kept: {e}\n{traceback.format_exc()[-1200:]}")
                continue
            master.merge(local_b)
            log(f"venue {idx}: '{name}' ({kind}, {w / 100:.0f} x {d / 100:.0f} m, yaw {vyaw:.0f}) on {block} "
                f"pad at ({wx:.0f},{wy:.0f}), pad top {top:.0f} (ground {base + 50:.0f}..{top - 6:.0f} under it)")
            return True
    log(f"no level clear pad for a {kind} lounge on {block}: skipped")
    return False


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    build_materials()       # before anything is destroyed: a material failure stops the run with the old build intact
    build_pieces()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks("techpark")
    log(f"Tech Park blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    clusters, hall_block, park_block = scan(clear, blocks)
    master = Batch()
    venues = 0
    kind_counts = {"roof": 0, "cafe": 0, "work": 0, "fire": 0}

    def next_name(pool):
        n = kind_counts[pool]
        kind_counts[pool] += 1
        names = NAME_POOLS[pool]
        return names[n % len(names)]

    # --- roofs first (at least two roof/view places are the hangout rule's floor)
    for cluster in clusters:
        if venues >= MAX_VENUES or kind_counts["roof"] >= MAX_ROOFS:
            break
        kind = "cocktail" if kind_counts["roof"] % 2 == 0 else "terrace"
        order = [kind, "terrace" if kind == "cocktail" else "cocktail"]
        found = None
        for knd in order:
            for (w, d) in ROOF_SIZES[knd]:
                for vyaw in (0.0, 90.0):
                    spot = try_roof_venue(clear, cluster, w, d, vyaw)
                    if spot:
                        found = (knd, spot[0], spot[1], w, d, vyaw)
                        break
                if found:
                    break
            if found:
                break
        if not found:
            log(f"no validated 12 m+ spot on roof {cluster['label']} at z {cluster['z']:.0f}: skipped")
            continue
        knd, cx, cy, w_used, d_used, vyaw_used = found
        venues += 1
        name = next_name("roof")
        x0, x1, y0, y1 = rect_bounds(cx, cy, w_used, d_used, vyaw_used)
        clear.claim(x0, x1, y0, y1, cluster["z"] + 1, cluster["z"] + 400)
        local_b = Batch()
        try:
            ROOF_BUILDERS[knd](local_b, cx, cy, cluster["z"], w_used, d_used, vyaw_used, venues, name)
        except Exception as e:  # noqa: BLE001
            log(f"roof venue on {cluster['label']}: build failed, nothing kept: {e}\n{traceback.format_exc()[-1200:]}")
            venues -= 1
            kind_counts["roof"] -= 1
            continue
        master.merge(local_b)
        log(f"venue {venues}: '{name}' (rooftop {knd}, {w_used / 100:.0f} x {d_used / 100:.0f} m, yaw {vyaw_used:.0f}) "
            f"on {cluster['label']} roof at ({cx:.0f},{cy:.0f},{cluster['z']:.0f}), block {block_at(cx, cy)}")

    # --- ground: food-hall terrace and park fire lounge first (when traced), then rotate over the other blocks
    plan = []
    if hall_block in blocks:
        plan.append((hall_block, "cafe"))
    if park_block in blocks and park_block != hall_block:
        plan.append((park_block, "fire"))
    planned_blocks = {b for b, _k in plan}
    rotation = ["work", "fire", "cafe", "work", "cafe", "fire", "work", "cafe"]
    ri = 0
    for b in blocks:
        if b not in planned_blocks:
            plan.append((b, rotation[ri % len(rotation)]))
            ri += 1
    for block, kind in plan:
        if venues >= MAX_VENUES:
            break
        venues += 1
        name = next_name(kind)
        if not try_ground(clear, block, kind, venues, name, master):
            venues -= 1
            kind_counts[kind] -= 1
            log(f"ground venue '{name}' ({kind}) on {block}: not built")

    master.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(master.counts.items())) or "nothing"))
    log(f"venues built: {venues} ({kind_counts['roof']} on roofs; target 6 to 12, at least 2 on a roof or with a view)")
    log(f"clearance spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
