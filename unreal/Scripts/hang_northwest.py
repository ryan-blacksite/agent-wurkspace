"""hang_northwest: Northwest neighbourhood pubs, rooftop lounges on the apartments, a beer garden
(job 274 of the office swarm, hangout layer).

SWARM.md job table, row 274, word for word:
"Hangout layer (add-only): Northwest: neighbourhood pubs, rooftop lounges on the apartments, a beer garden"
(label prefix hnwx_, folder City/Hangout/Northwest; needs 38, 246 - run order only).

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", the rules that bind this job, word for word:
"**Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find space
with `city_clear.Clearance(own_prefix="<prefix>")`: empty lots, plaza edges, wide sidewalks (keep at least 3 m of
clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line and the
River Walk walkways. A district with no room logs that and ends cleanly."
"**Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit name
sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine cubes, no
people, no real brands, no browns on facades."
"**Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free roof
at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and hatches, and
put a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area)."
"Mix the looks by district theme" (Northwest is the bridge district: mid-rise apartments over shops, so this job uses
the upscale-Chicago end of the list - dark glass, brass trim, cream/teal fabrics, warm light - kept quiet and
neighbourhood-scale, not Vegas neon).
"Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
view. Log each place and where it went."

Ryan (Dec 13, top of SWARM.md), word for word: "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!) ... all loaded with places to hang out and enjoy the
ambiance of that place while talking to others. This is a virtual world!" and "That doesn't mean change a lot ...
just add that stuff in everywhere."

What it builds (label prefix hnwx_, folder City/Hangout/Northwest; every mesh built at run time in memory like
city_rooftops.py, flat PBR materials made in the job's own folder, plus the existing storefront glass and the level's
shrub mesh where present; nothing else loads):
- Ground neighbourhood pubs (one per block at most, inside the block line so sidewalks, lanes, crossings and the
  tram roads keep their full width): a raised pale-paver deck on a stone plinth with a front step, a bar counter with
  a brass foot rail in front of a back-bar with three lit bottle shelves, bar stools, two dining tables with chairs,
  a lounge cluster (sofa, two armchairs, fire pit) under a pergola, two high tables with parasols, stone planters
  with shrubs, lantern lamp posts, festoon string lights round the deck and across it, and a lit name sign at the
  front. Every piece stands on the traced ground: the deck top is level at the highest ground under the footprint
  and the plinth runs 1.6 m down past it; a spot whose ground varies more than 90 cm, sits on a street, sidewalk or
  building, or fails the clearance check is skipped and logged.
- One beer garden on a park block: a larger deck, a long serving counter with a back-bar under a pergola canopy,
  four long communal tables with bench seats, festoon lights round the edge and in an X across the deck, planters,
  lanterns, high tables with parasols and a lit name sign.
- Rooftop lounges (at most three, at least 120 m apart): found with a downward trace like city_rooftops.py, on the
  flat roof slabs of job 38/83's apartment buildings (onwx_/nwix_ `roof_roof` slabs) at least 15 m above the block's
  street-level ground, the whole 13 x 11 m deck sampled on the same slab at one height, 4 m kept clear of any
  rtopx_ rooftop plant, never on Ryan's tower. A paver deck with a glass rail (posts, glass panes, steel top rail)
  round every edge, the same bar/back-bar/stools, a pergola lounge with fire pit, a dining table, a parasol high
  table, planters, festoon lights and a lit name sign facing the district centre.

Rules this script keeps:
- Additions only. It destroys only actors whose label starts with hnwx_ (after its materials and meshes are ready,
  so a missing asset stops the run with the old build intact), and touches nothing else. It hides nothing.
- Every footprint is checked with one city_clear.Clearance(own_prefix="hnwx_") before anything is placed and
  claimed after: ground spots sample the ground on a 3 x 3 grid over the footprint and require the surface under
  them to be block interior ground (never a street, sidewalk, roof or building), roofs sample nine points on the
  slab. A district with no room logs that and ends cleanly.
- Lights cast no shadows (small warm point lights only). Repeated parts are instanced (one
  InstancedStaticMeshComponent actor per part, mesh and material). No people, no real brands, no browns: whites,
  pale stone, black metal, brushed steel, small brass trim, cream/teal/sage/navy fabric.

Photoreal pass (pass_hang_northwest, Dec 13, a different model family from the author): same places, same
counts, same prefix and folder; no place moved - the only moved pieces are the front step riser, the pub's
front planters (the high-table stool rings cut into them) and the pub's west lamp post (it stood inside the
lounge pergola, its lantern above the rafters).
Fixes: the parasol canopy was a single open cone, invisible from underneath where people sit - it is now a
closed fabric shell (outer skin, underside, rim) at 16 facets; the two parasols over the pub's high tables
intersected (3.1 m across, 2.3 m apart) - they are 2.2 m across now; the pub pergola's rafters passed 1 mm
under the festoon bulbs - it is 2.5 m tall now; the bar and back-bar bodies floated over the deck - they stand
on recessed toe kicks; the stool foot ring floated round the pedestal - three spokes tie it in; the roof
deck's plinth hovered 4 mm over the roof slab - it is 12.8 cm deep and sits into it; the front step was a
buried two-riser block - it is one 18 cm riser; ground traces now look through hidden actors like the roof
traces (a hidden building's roof could be taken for the ground); the festoon bulbs, flame tips, stool seats and
high-table tops are capped (they were open shells). Look: pavers alternate two pale stone tones instead of one
flat sheet, the glass rails carry a warm LED strip under the handrail, the lamp lanterns are lathed glass
instead of glowing boxes, and the round pieces you sit at (fire bowl, high tables, stool seats) have smoother
lathes.

Run in the live editor (PC session only):
    py "Scripts/hang_northwest.py"
Log: hang_northwest.txt next to this script.
"""
import math
import os
import random
import re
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
eal = unreal.EditorAssetLibrary

P = "hnwx_"
FOLDER = "City/Hangout/Northwest"
ASSETS = "/Game/City/Hangout/Northwest"
THEME = "northwest"

GLASS_PATH = "/Game/City/Storefronts/MI/MI_SF_Glass"     # existing rail glass (checked before anything is destroyed)
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"              # the level's strap-leaf shrub, pivot at the soil (optional)

# Invented pub / roof / beer-garden names only (never a real business), short enough for the sign panel.
PUB_NAMES = [
    ("THE WREN & RULE", "fabric_teal", "fabric_cream"),
    ("HALDEN ARMS", "fabric_cream", "fabric_teal"),
    ("THE LANTERN COACH", "fabric_navy", "fabric_cream"),
    ("FERNWAY TAVERN", "fabric_sage", "fabric_cream"),
    ("ASTER & IVY", "fabric_teal", "fabric_sage"),
    ("PRENTON ARMS", "fabric_cream", "fabric_navy"),
    ("THE COPPERLINE", "fabric_charcoal", "fabric_cream"),
    ("SABLE & STONE", "fabric_sage", "fabric_teal"),
]
ROOF_NAMES = [
    ("HIGHFIELD ROOF", "fabric_teal", "fabric_cream"),
    ("THE LANTERN ROOF", "fabric_cream", "fabric_teal"),
    ("NORDA SKY DECK", "fabric_navy", "fabric_cream"),
    ("ASTER ROOF BAR", "fabric_sage", "fabric_cream"),
]
BEER_NAMES = [
    ("THE HOP YARD", "fabric_teal", "fabric_cream"),
    ("FERNWAY BEER GARDEN", "fabric_sage", "fabric_cream"),
]
BOTTLE_COLOURS = ("bottle_green", "bottle_amber", "bottle_blue", "bottle_clear")

MAX_PUBS = 6            # neighbourhood pubs on the ground (one per block at most)
MAX_ROOFS = 3           # rooftop lounges
ROOF_MIN_UP = 1500.0    # a roof lounge sits at least this far above the block's street-level ground (15 m rule)
ROOF_APART = 12000.0    # rooftop lounges stand at least this far apart (120 m)
GROUND_VARY = 90.0      # max ground variation (cm) under a ground deck footprint
PLINTH_DEPTH = 160.0    # a ground deck's plinth runs this far below its top (buried past the lowest ground, see STEPS)
RTOPX_KEEP = 400.0      # keep this far from rtopx_ rooftop plant on a roof (4 m rule)

L = []
COUNT = {}
MAT = {}
MS = {}                 # piece -> [(part key, mesh asset, material key or None)]
SHRUB_OK = [False]
_IGN = []               # hidden actors the traces look through (filled in run())
_slug_n = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def slug(text):
    _slug_n[0] += 1
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return "%s_%d" % (s, _slug_n[0])


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh); each queue becomes one ISM actor at flush."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self.q.setdefault((key, sm), (mat, []))[1].append(xform(x, y, z, yaw, s))

    def merge(self, other):
        for k, (mat, ts) in other.q.items():
            self.q.setdefault(k, (mat, []))[1].extend(ts)

    def flush(self):
        n = 0
        for (key, sm), (mat, ts) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(key, sm, [mat], ts)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def local_bounds(cx, cy, yaw, lx0, lx1, ly0, ly1):
    """Axis-aligned world bounds of a local rectangle in a frame at (cx, cy) turned yaw (corners are exact
    at any yaw, and the bounds are conservative between them)."""
    pts = [rel(cx, cy, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the outward normal)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw % 360.0))
    c = a.text_render
    for prop, val in (("text", text), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            if prop == "text":
                c.set_text(text)
            else:
                log("text %s: %s not set" % (label, prop))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb=(255, 196, 138)):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    for prop, val in (("intensity", float(intensity)), ("attenuation_radius", float(radius)),
                      ("cast_shadows", False),
                      ("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))):
        c.set_editor_property(prop, val)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


class Kit:
    """One place being built: a local frame at (cx, cy, z0) turned yaw (lx along the place, ly toward its front,
    lz up from z0). Instances, signs and lights are queued in world space and merged into the run's kit only
    when the place succeeds, so a failed place leaves nothing half-built."""

    def __init__(self, cx, cy, z0, yaw):
        self.cx, self.cy, self.z0, self.yaw = cx, cy, z0, yaw
        self.batch = Batch()
        self.texts = []
        self.lights = []

    def put(self, piece, lx, ly, lz=0.0, yaw_off=0.0, repl=None, s=1.0):
        repl = repl or {}
        wx, wy = rel(self.cx, self.cy, self.yaw, lx, ly)
        for part, sm, mk in MS[piece]:
            mk2 = repl.get(part, mk)
            mat = MAT[mk2] if mk2 is not None else None
            self.batch.mesh("%s_%s_%s" % (piece, part, mk2 or "own"), sm, mat, wx, wy, self.z0 + lz,
                            self.yaw + yaw_off, s)

    def text(self, label, words, lx, ly, lz, size, rgb=(255, 226, 180)):
        wx, wy = rel(self.cx, self.cy, self.yaw, lx, ly)
        self.texts.append((label, words, wx, wy, self.z0 + lz, self.yaw + 90.0, size, rgb))

    def light(self, label, lx, ly, lz, intensity, radius):
        wx, wy = rel(self.cx, self.cy, self.yaw, lx, ly)
        self.lights.append((label, wx, wy, self.z0 + lz, intensity, radius))

    def merge_into(self, other):
        other.batch.merge(self.batch)
        other.texts += self.texts
        other.lights += self.lights


# ------------------------------------------------------------------ materials (flat PBR, made in the job's folder)
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: used_with_instanced_static_meshes not set (%s)" % (name, e))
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
    mel.recompile_material(m)
    return m


def build_materials():
    """Flat PBR materials: pale stone, dark stone, black metal, brushed steel, small brass trim, quiet fabrics,
    bottle glass and warm glows. No browns. Plus the existing storefront glass for the roof rails (loaded, and
    checked first thing in run() before anything is destroyed)."""
    mats = {
        "stone_pale": make_mat("M_Hnwx_StonePale", (0.70, 0.69, 0.66), 0.85, 0.0),
        "stone_pale2": make_mat("M_Hnwx_StonePale2", (0.65, 0.64, 0.61), 0.88, 0.0),
        "stone_dark": make_mat("M_Hnwx_StoneDark", (0.14, 0.14, 0.15), 0.70, 0.0),
        "black_metal": make_mat("M_Hnwx_BlackMetal", (0.030, 0.032, 0.036), 0.45, 0.7),
        "steel": make_mat("M_Hnwx_Steel", (0.52, 0.54, 0.56), 0.35, 0.9),
        "brass": make_mat("M_Hnwx_Brass", (0.62, 0.42, 0.16), 0.35, 0.9),
        "fabric_cream": make_mat("M_Hnwx_FabricCream", (0.80, 0.75, 0.66), 0.95, 0.0),
        "fabric_teal": make_mat("M_Hnwx_FabricTeal", (0.07, 0.30, 0.32), 0.95, 0.0),
        "fabric_sage": make_mat("M_Hnwx_FabricSage", (0.42, 0.50, 0.40), 0.95, 0.0),
        "fabric_navy": make_mat("M_Hnwx_FabricNavy", (0.08, 0.12, 0.24), 0.95, 0.0),
        "fabric_charcoal": make_mat("M_Hnwx_FabricCharcoal", (0.13, 0.13, 0.14), 0.95, 0.0),
        "soil": make_mat("M_Hnwx_Soil", (0.040, 0.038, 0.036), 0.95, 0.0),
        "leaf": make_mat("M_Hnwx_Leaf", (0.10, 0.26, 0.09), 0.90, 0.0),
        "glow_warm": make_mat("M_Hnwx_GlowWarm", (1.0, 0.62, 0.28), 0.5, 0.0, emit=6.0),
        "glow_soft": make_mat("M_Hnwx_GlowSoft", (1.0, 0.70, 0.40), 0.5, 0.0, emit=2.5),
        "flame": make_mat("M_Hnwx_Flame", (1.0, 0.42, 0.10), 0.6, 0.0, emit=5.0),
        "bottle_green": make_mat("M_Hnwx_BottleGreen", (0.05, 0.22, 0.08), 0.15, 0.0, emit=0.7),
        "bottle_amber": make_mat("M_Hnwx_BottleAmber", (0.45, 0.20, 0.03), 0.15, 0.0, emit=0.7),
        "bottle_blue": make_mat("M_Hnwx_BottleBlue", (0.08, 0.18, 0.35), 0.15, 0.0, emit=0.7),
        "bottle_clear": make_mat("M_Hnwx_BottleClear", (0.55, 0.62, 0.65), 0.12, 0.0, emit=0.5),
        "glass": unreal.load_asset(GLASS_PATH),
    }
    if mats["glass"] is None:
        raise RuntimeError("existing glass material missing: %s" % GLASS_PATH)
    log("materials: %d made in %s + existing glass %s" % (len(mats) - 1, ASSETS, GLASS_PATH))
    return mats


# ------------------------------------------------------------------ generated meshes (the city_rooftops.py MD kit, copied)
# Every piece is a real mesh built once from raw triangles (in memory, never saved here): chamfered boxes that catch
# a line of light on every edge, lathes for bottles, stools, lamp posts and parasols, bars for rails and festoon
# cables. Each mesh carries one material; a piece is a few meshes placed with one transform. Local frame per piece:
# base at z 0 on the deck, width along x, depth along y, the sitter/bartender/front facing +y.
FLIP = True      # triangle winding of the generated meshes (as street_life.py / city_rooftops.py)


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

        def P(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([P(s * a, -B, -C), P(s * a, B, -C), P(s * a, B, C), P(s * a, -B, C)], face)
            self.quad([P(-A, s * b, -C), P(A, s * b, -C), P(A, s * b, C), P(-A, s * b, C)], face)
            self.quad([P(-A, -B, s * c), P(A, -B, s * c), P(A, B, s * c), P(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([P(s1 * a, s2 * B, -C), P(s1 * A, s2 * b, -C),
                           P(s1 * A, s2 * b, C), P(s1 * a, s2 * B, C)], face)
                self.quad([P(s1 * a, -B, s2 * C), P(s1 * A, -B, s2 * c),
                           P(s1 * A, B, s2 * c), P(s1 * a, B, s2 * C)], face)
                self.quad([P(-A, s1 * b, s2 * C), P(-A, s1 * B, s2 * c),
                           P(A, s1 * B, s2 * c), P(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(P(s1 * a, s2 * B, s3 * C)), self._vert(P(s1 * A, s2 * b, s3 * C)),
                         self._vert(P(s1 * A, s2 * B, s3 * c))]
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
        """A four-sided prism along p0 -> p1 whose section has half-axes sv and tv."""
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

    def annulus(self, cx, cy, z, ro, ri, n=48, up=1.0):
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z), (cx + ro * c0, cy + ro * s0, z),
                       (cx + ro * c1, cy + ro * s1, z), (cx + ri * c1, cy + ri * s1, z)], ("dir", (0.0, 0.0, up)))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=24):
        """A hollow round wall (a fire-pit ring, a stool foot ring): outside, inside, top and bottom rims."""
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        self.annulus(cx, cy, z1, ro, ri, n, 1.0)
        self.annulus(cx, cy, z0, ro, ri, n, -1.0)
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


def mesh_asset(name, md):
    """A static mesh asset ASSETS/name from an MD (recipe of street_life.build_mesh, with MD's facing rule)."""
    path = "%s/%s" % (ASSETS, name)
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s" % path)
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


# ------------------------------------------------------------------ cables (festoon spans shared by mesh and bulbs)
def span_points(p0, p1, segs=14):
    """Points along a festoon span with a parabolic sag (the cable mesh and the bulbs share this curve)."""
    ln = math.dist(p0, p1)
    sag = min(45.0, ln * 0.05)
    pts = []
    for i in range(segs + 1):
        t = i / float(segs)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t)))
    return pts


def _rect_spans(hw, hd, h, diagonals):
    """Festoon spans round a rectangle of half sizes hw x hd at height h, plus its two diagonals if asked."""
    c = [(-hw, -hd, h), (hw, -hd, h), (hw, hd, h), (-hw, hd, h)]
    spans = [(c[i], c[(i + 1) % 4]) for i in range(4)]
    if diagonals:
        spans += [(c[0], c[2]), (c[1], c[3])]
    return spans


PUB_SPANS = _rect_spans(690.0, 415.0, 318.0, True)
BEER_SPANS = _rect_spans(880.0, 580.0, 318.0, True)
ROOF_SPANS = _rect_spans(590.0, 490.0, 298.0, False)


# ------------------------------------------------------------------ the pieces' meshes
def m_deck(w, d, base_depth):
    """A deck w x d with its top at z 0: individual pale pavers in two alternating stone tones (3 cm open joints)
    on a stone base slab/plinth running base_depth below the top (160 cm on the ground, buried past the lowest
    traced ground; 12.8 cm on a roof, so the plinth sits into the slab instead of hovering 4 mm over it)."""
    plinth = MD().box(-w / 2, w / 2, -d / 2, d / 2, -base_depth, -6.0, 3.0)
    pavers_a, pavers_b = MD(), MD()
    nx = max(2, int(round(w / 112.0)))
    ny = max(2, int(round(d / 112.0)))
    tw, td = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0 = -w / 2 + i * tw
            y0 = -d / 2 + j * td
            (pavers_a if (i + j) % 2 == 0 else pavers_b).box(
                x0 + 1.6, x0 + tw - 1.6, y0 + 1.6, y0 + td - 1.6, -6.0, 0.0, 0.8)
    return [("plinth", plinth, "stone_dark"), ("pavers_a", pavers_a, "stone_pale"),
            ("pavers_b", pavers_b, "stone_pale2")]


def m_sofa():
    """A three-seat lounge sofa 208 x 88: dark legs and base frame, a fabric seat base, two seat cushions with a
    gap, a tilted back with two back cushions, arms, and two throw pillows."""
    frame = MD()
    for dx in (-92.0, 92.0):
        for dy in (-32.0, 32.0):
            frame.cyl(dx, dy, 0.0, 14.0, 3.2, 10)
    frame.box(-100.0, 100.0, -40.0, 40.0, 12.0, 30.0, 1.5)
    fabric = MD()
    fabric.box(-104.0, 104.0, -44.0, 44.0, 30.0, 56.0, 4.0)
    back = MD().box(-104.0, 104.0, -9.0, 9.0, -32.0, 32.0, 4.0)
    fabric.add(back, (0.0, -37.0, 66.0), roll=12.0)
    fabric.box(-104.0, -84.0, -44.0, 44.0, 56.0, 80.0, 4.0)
    fabric.box(84.0, 104.0, -44.0, 44.0, 56.0, 80.0, 4.0)
    for sx in (-47.0, 47.0):
        fabric.box(sx - 42.0, sx + 42.0, -30.0, 38.0, 56.0, 72.0, 5.0)
        bc = MD().box(-42.0, 42.0, -11.0, 11.0, -26.0, 26.0, 5.0)
        fabric.add(bc, (sx, -18.0, 86.0), roll=14.0)
    pillow = MD()
    p = MD().box(-17.0, 17.0, -9.0, 9.0, -17.0, 17.0, 4.0)
    pillow.add(p, (-70.0, -12.0, 74.0), yaw=18.0, roll=10.0)
    pillow.add(p, (70.0, -12.0, 74.0), yaw=-18.0, roll=10.0)
    return [("frame", frame, "black_metal"), ("fabric", fabric, "fabric_cream"), ("pillow", pillow, "fabric_teal")]


def m_armchair():
    """A lounge armchair 96 x 84, the sofa's smaller sibling."""
    frame = MD()
    for dx in (-36.0, 36.0):
        for dy in (-30.0, 30.0):
            frame.cyl(dx, dy, 0.0, 14.0, 3.2, 10)
    frame.box(-46.0, 46.0, -38.0, 38.0, 12.0, 30.0, 1.5)
    fabric = MD()
    fabric.box(-48.0, 48.0, -42.0, 42.0, 30.0, 56.0, 4.0)
    back = MD().box(-48.0, 48.0, -9.0, 9.0, -32.0, 32.0, 4.0)
    fabric.add(back, (0.0, -35.0, 66.0), roll=12.0)
    fabric.box(-48.0, -36.0, -42.0, 42.0, 56.0, 78.0, 4.0)
    fabric.box(36.0, 48.0, -42.0, 42.0, 56.0, 78.0, 4.0)
    fabric.box(-34.0, 34.0, -30.0, 36.0, 56.0, 71.0, 5.0)
    bc = MD().box(-32.0, 32.0, -11.0, 11.0, -24.0, 24.0, 5.0)
    fabric.add(bc, (0.0, -17.0, 84.0), roll=14.0)
    pillow = MD()
    p = MD().box(-15.0, 15.0, -8.0, 8.0, -15.0, 15.0, 3.5)
    pillow.add(p, (0.0, -14.0, 70.0), yaw=8.0, roll=10.0)
    return [("frame", frame, "black_metal"), ("fabric", fabric, "fabric_cream"), ("pillow", pillow, "fabric_teal")]


def m_fire_pit():
    """A stone fire bowl: a hollow ring on a base disc, dark coals and crossed logs inside, three emissive flames."""
    stone = MD()
    stone.cyl(0.0, 0.0, 0.0, 6.0, 58.0, 28)
    stone.tube(0.0, 0.0, 4.0, 38.0, 56.0, 42.0, 28)
    dark = MD()
    dark.cyl(0.0, 0.0, 28.0, 34.0, 42.0, 28)
    dark.bar((-28.0, -8.0, 36.0), (28.0, 8.0, 40.0), 7.0)
    dark.bar((-24.0, 12.0, 38.0), (24.0, -12.0, 42.0), 6.0)
    flame = MD()
    for ox, oy, s in ((0.0, 0.0, 1.0), (-14.0, 6.0, 0.7), (13.0, -5.0, 0.75)):
        flame.lathe(ox, oy, [(36.0, 12.0 * s), (50.0, 16.0 * s), (66.0, 9.0 * s), (80.0, 2.5 * s)], 16,
                    top=True, bottom=True)
    return [("stone", stone, "stone_dark"), ("coals", dark, "black_metal"), ("flame", flame, "flame")]


def m_dining_table():
    """A dining table 174 x 96: a pale stone top on black legs with an apron."""
    top = MD().box(-87.0, 87.0, -48.0, 48.0, 73.0, 78.0, 2.0)
    frame = MD()
    for dx in (-76.0, 76.0):
        for dy in (-38.0, 38.0):
            frame.box(dx - 3.0, dx + 3.0, dy - 3.0, dy + 3.0, 0.0, 73.0, 0.8)
    frame.box(-76.0, 76.0, -38.0, 38.0, 62.0, 70.0, 1.0)
    return [("top", top, "stone_pale"), ("frame", frame, "black_metal")]


def m_dining_chair():
    """A dining chair: a fabric seat pad and back pad on a thin black shell with four legs. Faces +y."""
    frame = MD()
    for dx in (-18.0, 18.0):
        for dy in (-16.0, 16.0):
            frame.cyl(dx, dy, 0.0, 45.0, 2.0, 8)
    frame.box(-22.0, 22.0, -20.0, 20.0, 45.0, 49.0, 1.5)
    shell = MD().box(-21.0, 21.0, -3.0, 3.0, -24.0, 24.0, 1.5)
    frame.add(shell, (0.0, -21.0, 72.0), roll=12.0)
    fabric = MD()
    fabric.box(-19.0, 19.0, -17.0, 17.0, 49.0, 54.0, 3.0)
    pad = MD().box(-18.0, 18.0, -2.5, 2.5, -20.0, 20.0, 2.0)
    fabric.add(pad, (0.0, -18.0, 74.0), roll=12.0)
    return [("frame", frame, "black_metal"), ("fabric", fabric, "fabric_cream")]


def m_high_table():
    """A round high table: a stone top disc on a black pedestal with a disc base."""
    top = MD().cyl(0.0, 0.0, 104.0, 109.0, 43.0, 28, bottom=True)
    frame = MD()
    frame.cyl(0.0, 0.0, 4.0, 104.0, 5.0, 12)
    frame.cyl(0.0, 0.0, 0.0, 4.0, 27.0, 16)
    return [("top", top, "stone_pale"), ("frame", frame, "black_metal")]


def m_stool():
    """A bar stool: a round fabric seat on a black pedestal with a foot ring on three spokes."""
    seat = MD().cyl(0.0, 0.0, 77.0, 84.0, 19.5, 24, bottom=True)
    frame = MD()
    frame.cyl(0.0, 0.0, 3.0, 77.0, 3.5, 10)
    frame.cyl(0.0, 0.0, 0.0, 3.0, 20.0, 14)
    frame.tube(0.0, 0.0, 24.0, 28.0, 25.0, 22.0, 18)
    for k in range(3):
        a = math.radians(120.0 * k)
        frame.bar((0.0, 0.0, 26.0), (22.0 * math.cos(a), 22.0 * math.sin(a), 26.0), 2.4)
    return [("seat", seat, "fabric_cream"), ("frame", frame, "black_metal")]


def m_bar_counter(length):
    """A bar counter `length` long, front facing +y: a dark stone body on a recessed toe kick with brushed-steel
    front slats, a pale stone top with an overhang, and a brass foot rail on brackets."""
    body = MD().box(-length / 2, length / 2, -29.0, 29.0, 10.0, 106.0, 2.0)
    body.box(-length / 2 + 8.0, length / 2 - 8.0, -23.0, 23.0, 0.0, 10.0, 1.0)   # toe kick: the counter stands on the deck
    slats = MD()
    n = max(3, int(length / 36.0))
    for i in range(n):
        x = -length / 2 + (i + 0.5) * length / n
        slats.box(x - 3.0, x + 3.0, 29.0, 32.0, 22.0, 94.0, 0.8)
    top = MD().box(-length / 2 - 12.0, length / 2 + 12.0, -40.0, 40.0, 106.0, 112.0, 2.0)
    rail = MD()
    rail.bar((-length / 2, 46.0, 28.0), (length / 2, 46.0, 28.0), 5.0)
    for fx in (-length / 4, 0.0, length / 4):
        rail.bar((fx, 29.0, 28.0), (fx, 46.0, 28.0), 4.0)
    return [("body", body, "stone_dark"), ("top", top, "stone_pale"), ("slats", slats, "steel"),
            ("rail", rail, "brass")]


def m_back_bar(length):
    """A back-bar `length` long, front facing +y: a cabinet, uprights, a dark back panel, three steel shelves
    (bottles stand on them, placed by the place builder), a pale top and a warm glow strip under the top shelf."""
    body = MD()
    body.box(-length / 2, length / 2, -22.0, 22.0, 4.0, 88.0, 2.0)
    body.box(-length / 2 + 6.0, length / 2 - 6.0, -20.0, 20.0, 0.0, 4.0, 1.0)   # toe kick: the cabinet stands on the deck
    body.box(-length / 2, length / 2, -22.0, -17.0, 88.0, 250.0, 1.0)
    for ux in (-length / 2 + 6.0, -4.0, length / 2 - 14.0):
        body.box(ux, ux + 8.0, -18.0, 18.0, 0.0, 250.0, 1.0)
    shelves = MD()
    for sz in (120.0, 170.0, 220.0):
        shelves.box(-length / 2 + 14.0, length / 2 - 14.0, -16.0, 14.0, sz, sz + 3.0, 0.8)
    top = MD().box(-length / 2 - 8.0, length / 2 + 8.0, -24.0, 24.0, 250.0, 256.0, 1.5)
    glow = MD().box(-length / 2 + 20.0, length / 2 - 20.0, 12.0, 15.0, 214.0, 217.0, 0.5)
    return [("body", body, "stone_dark"), ("shelves", shelves, "steel"), ("top", top, "stone_pale"),
            ("glow", glow, "glow_warm")]


SHELF_Z = (123.0, 173.0, 223.0)     # bottle shelf tops on m_back_bar (shelf boxes at 120/170/220, 3 cm thick)


def m_bottle():
    """A bottle 26 cm tall: a lathed body, shoulder, neck and lip."""
    md = MD().lathe(0.0, 0.0, [(0.0, 4.6), (15.0, 4.6), (19.0, 2.4), (23.0, 1.8), (25.0, 2.1)], 10,
                    top=True, bottom=True)
    return [("bottle", md, "bottle_green")]


def m_planter():
    """A stone planter 92 cm square: a plinth foot, a tapered body, a four-piece lip and a soil bed. The shrub
    (the level's own mesh, or the fallback blob) is placed on the soil by the place builder."""
    body = MD()
    body.box(-46.0, 46.0, -46.0, 46.0, 0.0, 10.0, 1.5)
    body.box(-42.0, 42.0, -42.0, 42.0, 10.0, 56.0, 2.0)
    body.box(-46.0, 46.0, -46.0, -36.0, 56.0, 66.0, 1.0)
    body.box(-46.0, 46.0, 36.0, 46.0, 56.0, 66.0, 1.0)
    body.box(-46.0, -36.0, -36.0, 36.0, 56.0, 66.0, 1.0)
    body.box(36.0, 46.0, -36.0, 36.0, 56.0, 66.0, 1.0)
    soil = MD().box(-38.0, 38.0, -38.0, 38.0, 58.0, 63.0, 1.0)
    return [("body", body, "stone_dark"), ("soil", soil, "soil")]


def m_shrub_blob():
    """Fallback shrub (only built when the level's SM_ext_shrub is missing): a clipped leafy blob on a short stem."""
    md = MD()
    md.cyl(0.0, 0.0, 0.0, 14.0, 3.0, 8, top=False)
    md.lathe(0.0, 0.0, [(10.0, 24.0), (26.0, 34.0), (44.0, 30.0), (60.0, 16.0), (68.0, 3.0)], 14, top=True, bottom=True)
    return [("blob", md, "leaf")]


def m_bench(length):
    """A backless communal bench `length` long: three brushed-steel seat slats on dark end frames."""
    slats = MD()
    for y0, y1 in ((-22.0, -8.0), (-5.0, 5.0), (8.0, 22.0)):
        slats.box(-length / 2, length / 2, y0, y1, 45.0, 49.0, 1.0)
    frame = MD()
    for fx in (-length / 2 + 24.0, length / 2 - 32.0):
        frame.box(fx, fx + 8.0, -22.0, 22.0, 0.0, 45.0, 1.0)
        frame.box(fx - 6.0, fx + 14.0, -26.0, 26.0, 0.0, 5.0, 1.0)
    return [("slats", slats, "steel"), ("frame", frame, "black_metal")]


def m_communal_table():
    """A beer-garden communal table 324 x 84: a pale stone top on dark trestle ends."""
    top = MD().box(-162.0, 162.0, -42.0, 42.0, 74.0, 79.0, 2.0)
    frame = MD()
    for fx in (-125.0, 125.0):
        frame.box(fx - 4.0, fx + 4.0, -32.0, 32.0, 0.0, 74.0, 1.0)
        frame.box(fx - 14.0, fx + 14.0, -36.0, 36.0, 0.0, 6.0, 1.0)
    frame.box(-125.0, 125.0, -4.0, 4.0, 18.0, 24.0, 1.0)
    return [("top", top, "stone_pale"), ("frame", frame, "black_metal")]


def m_parasol():
    """A market parasol: a closed fabric canopy (16 facets: outer skin, underside and rim, so it is not
    see-through from below) on a dark pole with a round base. 2.2 m across, so two can stand on one pub deck
    without their canopies intersecting."""
    canopy = MD().lathe(0.0, 0.0, [(196.0, 110.0), (214.0, 78.0), (228.0, 45.0), (238.0, 22.0)], 16, top=True)
    under = MD().lathe(0.0, 0.0, [(196.0, 107.0), (214.0, 75.0), (228.0, 42.0), (238.0, 20.0)], 16,
                       top=False, inner=True)
    canopy.add(under)
    canopy.annulus(0.0, 0.0, 196.0, 110.0, 107.0, 16, -1.0)
    canopy.disc(0.0, 0.0, 237.5, 20.0, 16, -1.0)   # closes the underside's top: the outer cap faces up only
    pole = MD()
    pole.cyl(0.0, 0.0, 0.0, 254.0, 2.6, 10)
    pole.cyl(0.0, 0.0, 0.0, 5.0, 26.0, 14)
    return [("canopy", canopy, "fabric_cream"), ("pole", pole, "black_metal")]


def m_pergola(w, d, h):
    """A pergola w x d, h tall at the beams: four posts, edge beams on all sides and rafters across the top."""
    md = MD()
    for px in (-(w / 2 - 28.0), w / 2 - 28.0):
        for py in (-(d / 2 - 28.0), d / 2 - 28.0):
            md.box(px - 4.5, px + 4.5, py - 4.5, py + 4.5, 0.0, h, 1.0)
    md.box(-w / 2 + 10.0, w / 2 - 10.0, -(d / 2 - 28.0) - 5.0, -(d / 2 - 28.0) + 5.0, h - 14.0, h, 1.0)
    md.box(-w / 2 + 10.0, w / 2 - 10.0, (d / 2 - 28.0) - 5.0, (d / 2 - 28.0) + 5.0, h - 14.0, h, 1.0)
    md.box(-(w / 2 - 28.0) - 5.0, -(w / 2 - 28.0) + 5.0, -d / 2 + 10.0, d / 2 - 10.0, h - 14.0, h, 1.0)
    md.box((w / 2 - 28.0) - 5.0, (w / 2 - 28.0) + 5.0, -d / 2 + 10.0, d / 2 - 10.0, h - 14.0, h, 1.0)
    n = max(3, int(round(w / 62.0)) + 1)
    for i in range(n):
        x = -w / 2 + 30.0 + (w - 60.0) * i / (n - 1.0)
        md.box(x - 3.0, x + 3.0, -d / 2 + 6.0, d / 2 - 6.0, h, h + 7.0, 0.8)
    return [("frame", md, "black_metal")]


def m_lamp_post():
    """A lantern lamp post 366 cm tall: a stepped lathed base, a slim pole with a collar, a warm glass lantern
    and an octagonal cap."""
    frame = MD()
    frame.lathe(0.0, 0.0, [(0.0, 17.0), (5.0, 17.0), (12.0, 10.0), (40.0, 9.0), (54.0, 6.0)], 14, top=True)
    frame.cyl(0.0, 0.0, 50.0, 300.0, 3.4, 10)
    frame.cyl(0.0, 0.0, 286.0, 294.0, 5.0, 10)
    frame.lathe(0.0, 0.0, [(330.0, 20.0), (350.0, 13.0), (358.0, 2.0)], 8, top=False, bottom=True)
    frame.cyl(0.0, 0.0, 356.0, 366.0, 2.5, 8)
    glow = MD().lathe(0.0, 0.0, [(300.0, 7.0), (306.0, 11.0), (324.0, 11.0), (332.0, 7.0)], 8, top=True, bottom=True)
    return [("frame", frame, "black_metal"), ("glow", glow, "glow_warm")]


def m_festoon_pole(h):
    """A slim festoon pole h tall with a disc foot and a ball finial (the string lights tie off at its top)."""
    md = MD()
    md.cyl(0.0, 0.0, 0.0, h, 3.2, 10)
    md.cyl(0.0, 0.0, 0.0, 4.0, 15.0, 12)
    md.lathe(0.0, 0.0, [(h, 1.0), (h + 4.0, 5.0), (h + 9.0, 5.5), (h + 14.0, 1.0)], 10, top=True)
    return [("frame", md, "black_metal")]


def m_bulb():
    """One festoon bulb: a small lathed globe hanging below its cable point (origin at the cable), closed top
    and bottom so no hole shows when seen from below."""
    md = MD().lathe(0.0, 0.0, [(-9.5, 0.7), (-6.5, 2.8), (-3.0, 2.9), (-1.2, 1.3)], 10, top=True, bottom=True)
    return [("glow", md, "glow_warm")]


def m_cable(spans):
    """The festoon cables for one place, built in the place's own local frame from its spans."""
    md = MD()
    for p0, p1 in spans:
        pts = span_points(p0, p1)
        for a, b in zip(pts, pts[1:]):
            md.bar(a, b, 1.1)
    return [("cable", md, "black_metal")]


def m_sign():
    """A free-standing name sign 380 wide: two posts, a dark panel with brass edge strips on its front face.
    The lit lettering is a TextRender placed just in front of the panel by the place builder."""
    frame = MD()
    for px in (-150.0, 150.0):
        frame.box(px - 3.5, px + 3.5, -3.5, 3.5, 0.0, 178.0, 1.0)
    frame.box(-190.0, 190.0, -3.0, 3.0, 178.0, 258.0, 1.5)
    trim = MD()
    trim.box(-190.0, 190.0, 3.0, 5.0, 182.0, 186.0, 0.5)
    trim.box(-190.0, 190.0, 3.0, 5.0, 248.0, 252.0, 0.5)
    return [("frame", frame, "black_metal"), ("trim", trim, "brass")]


def m_glass_rail(length):
    """A glass balustrade `length` long: dark posts and a bottom shoe, a glass pane, a brushed-steel top rail
    and a warm LED strip tucked under the rail."""
    frame = MD()
    frame.box(-length / 2, length / 2, -4.5, 4.5, 0.0, 13.0, 1.0)
    n = max(2, int(round(length / 190.0)) + 1)
    for i in range(n):
        x = -length / 2 + 6.0 + (length - 12.0) * i / (n - 1.0)
        frame.box(x - 3.0, x + 3.0, -3.5, 3.5, 13.0, 104.0, 0.6)
    glass = MD().box(-length / 2 + 9.0, length / 2 - 9.0, -0.8, 0.8, 16.0, 102.0, 0.3)
    top = MD().box(-length / 2, length / 2, -4.0, 4.0, 104.0, 110.0, 1.2)
    led = MD().box(-length / 2 + 9.0, length / 2 - 9.0, -1.5, 1.5, 102.2, 104.0, 0.4)
    return [("frame", frame, "black_metal"), ("glass", glass, "glass"), ("toprail", top, "steel"),
            ("led", led, "glow_soft")]


def m_step():
    """A single front step for a ground deck: a stone block 420 wide whose top is its local z 0."""
    return [("stone", MD().box(-210.0, 210.0, -32.0, 32.0, -150.0, 0.0, 2.0), "stone_dark")]


def build_meshes():
    """Every piece's meshes, as {piece: [(part key, mesh, material key or None)]}. Built once per run."""
    specs = [
        ("deck_pub", m_deck(1500.0, 950.0, PLINTH_DEPTH)),
        ("deck_beer", m_deck(1900.0, 1300.0, PLINTH_DEPTH)),
        ("deck_roof", m_deck(1300.0, 1100.0, 12.8)),
        ("sofa", m_sofa()),
        ("armchair", m_armchair()),
        ("fire_pit", m_fire_pit()),
        ("dining_table", m_dining_table()),
        ("dining_chair", m_dining_chair()),
        ("high_table", m_high_table()),
        ("stool", m_stool()),
        ("bar360", m_bar_counter(360.0)),
        ("bar520", m_bar_counter(520.0)),
        ("backbar360", m_back_bar(360.0)),
        ("backbar520", m_back_bar(520.0)),
        ("bottle", m_bottle()),
        ("planter", m_planter()),
        ("bench320", m_bench(320.0)),
        ("communal_table", m_communal_table()),
        ("parasol", m_parasol()),
        ("pergola_pub", m_pergola(560.0, 300.0, 250.0)),
        ("pergola_roof", m_pergola(640.0, 420.0, 260.0)),
        ("canopy_beer", m_pergola(600.0, 280.0, 285.0)),
        ("lamp_post", m_lamp_post()),
        ("festoon_pole318", m_festoon_pole(318.0)),
        ("festoon_pole298", m_festoon_pole(298.0)),
        ("bulb", m_bulb()),
        ("cable_pub", m_cable(PUB_SPANS)),
        ("cable_beer", m_cable(BEER_SPANS)),
        ("cable_roof", m_cable(ROOF_SPANS)),
        ("sign", m_sign()),
        ("rail1244", m_glass_rail(1244.0)),
        ("rail1036", m_glass_rail(1036.0)),
        ("step", m_step()),
    ]
    out = {}
    for piece, parts in specs:
        out[piece] = []
        for key, md, mk in parts:
            name = "SM_Hnwx_" + "".join(w.capitalize() for w in ("%s_%s" % (piece, key)).split("_"))
            if name not in MESH_TRIS:
                MS_MESHES[name] = mesh_asset(name, md)
            out[piece].append((key, MS_MESHES[name], mk))
    # the planter shrub: the level's own mesh where it exists, else a built blob
    if SHRUB_OK[0]:
        out["shrub"] = [("shrub", unreal.load_asset(SHRUB), None)]
        log("shrub: existing %s" % SHRUB)
    else:
        for key, md, mk in m_shrub_blob():
            name = "SM_Hnwx_ShrubBlob"
            if name not in MESH_TRIS:
                MS_MESHES[name] = mesh_asset(name, md)
            out["shrub"] = [(key, MS_MESHES[name], mk)]
        log("shrub: %s not found, using a built blob" % SHRUB)
    log("meshes: " + ", ".join("%s %d" % (k, v) for k, v in sorted(MESH_TRIS.items())))
    return out


MS_MESHES = {}


# ------------------------------------------------------------------ ground, surfaces and roofs
def hidden_actors():
    """Actors the traces look through: every actor whose meshes are all hidden (other jobs hide old buildings and
    keep their collision on). Our own are all destroyed before the scan."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): the same downward complex trace as Clearance.ground(), past
    World Partition's HLOD stand-ins and hidden actors (city_rooftops.py's roof trace)."""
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


def surface_at(world, x, y, ztop):
    """Label of the actor whose top face is at (x, y, ztop): a short trace starting just above that surface
    (never from the sky), past HLOD stand-ins and hidden actors. None when nothing is hit."""
    ignore = list(_IGN)
    for _ in range(6):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, ztop + 25.0),
                                                   unreal.Vector(x, y, ztop - 80.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return None
        if "HLOD" in actor.get_actor_label():
            ignore.append(actor)
            continue
        # the landscape itself is a fine surface to stand on (a park lawn the paving did not cover): accept it
        return actor.get_actor_label()
    return None


def is_roof_label(label):
    """A job 38/83 apartment roof slab (their Batch names the slab actor `<prefix>roof_roof_Cube`)."""
    return (label.startswith("onwx_") or label.startswith("nwix_")) and "roof_roof" in label


SURFACE_REJECT = ("oroadx_asph", "oroadx_walk", "tramx_")


def surface_rejected(label):
    """Ground a ground-level place may not stand on: a street, a sidewalk, or part of a building (its roof,
    upper floors, core, parapet or plant). Block plinths, paving, lawns and park paths pass."""
    if label is None:
        return True
    if label.startswith(SURFACE_REJECT):
        return True
    low = label.lower()
    return any(w in low for w in ("roof_roof", "roof_deck", "roof_plant", "_upper_", "_core", "parapet",
                                  "pergola_beam", "balcony", "gar_slab", "gar_screen", "gar_column"))


def sample_ground(clear, cx, cy, w, d, yaw):
    """Ground z on a 3 x 3 grid over a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for fx in (-0.5, 0.0, 0.5):
        for fy in (-0.5, 0.0, 0.5):
            x, y = rel(cx, cy, yaw, fx * w, fy * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return zs


def block_base(clear, block):
    """Street-level reference for a block: the lowest ground at its corners and edge midpoints (inset 200 cm,
    outside every building, which keeps 15 m inside the line). Used for the 15 m roof rule."""
    x0, x1, y0, y1 = OP.block(block)
    pts = [(x0 + 200.0, y0 + 200.0), (x1 - 200.0, y0 + 200.0), (x0 + 200.0, y1 - 200.0), (x1 - 200.0, y1 - 200.0),
           ((x0 + x1) / 2.0, y0 + 200.0), ((x0 + x1) / 2.0, y1 - 200.0), (x0 + 200.0, (y0 + y1) / 2.0),
           (x1 - 200.0, (y0 + y1) / 2.0)]
    zs = [clear.ground(x, y) for x, y in pts]
    zs = [z for z in zs if z is not None]
    return min(zs) if zs else None


# ------------------------------------------------------------------ the district (same draw as jobs 38/90)
def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder, parks first on a tie), placed by a fixed seed so a re-run gives the same district. Copied from
    northwest_life.py so this job agrees with jobs 38 and 90 about which blocks are parks."""
    mix = DP.THEMES[THEME]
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
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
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


def block_points(block):
    """Candidate centres inside a block, inset 1250 cm from its lines (clear of job 34's sidewalks and lamps)
    on a 750 cm lattice, shuffled by the block's seed so a re-run tries the same spots in the same order."""
    x0, x1, y0, y1 = OP.block(block)
    inset = 1250.0
    step = 750.0
    xs = []
    v = x0 + inset
    while v <= x1 - inset + 1.0:
        xs.append(v)
        v += step
    ys = []
    v = y0 + inset
    while v <= y1 - inset + 1.0:
        ys.append(v)
        v += step
    pts = [(x, y) for x in xs for y in ys]
    random.Random(OP.seed(block + "-hang")).shuffle(pts)
    return pts


# ------------------------------------------------------------------ shared place dressing
def bottles(kit, cx, cy, length, rng):
    """Lit bottles on a back-bar's three shelves (local to the back-bar at cx, cy in the place frame)."""
    k = 0
    for sz in SHELF_Z:
        n = max(4, int((length - 40.0) / 17.0))
        for i in range(n):
            if rng.random() < 0.22:
                continue
            lx = cx - length / 2 + 24.0 + (length - 48.0) * i / max(1, n - 1) + rng.uniform(-2.0, 2.0)
            kit.put("bottle", lx, cy - 4.0, sz + 0.4, 0.0, repl={"bottle": BOTTLE_COLOURS[k % 4]})
            k += 1
            bump("bottles")


def counter_bottles(kit, cx, cy, length, z, rng):
    """A few bottles standing on the bar top."""
    for i in range(6):
        lx = cx - length / 2 + 40.0 + (length - 80.0) * i / 5.0 + rng.uniform(-3.0, 3.0)
        kit.put("bottle", lx, cy + rng.uniform(-14.0, 14.0), z + 0.4, 0.0,
                repl={"bottle": BOTTLE_COLOURS[(i + 1) % 4]})
        bump("bottles")


def planter_at(kit, lx, ly, s=0.7):
    kit.put("planter", lx, ly, 0.0)
    kit.put("shrub", lx, ly, 62.0, 0.0, s=s)
    bump("planters")


def festoon(kit, spans, pole_piece, hw, hd):
    """Festoon poles at a rectangle's corners, its cables, and a bulb every ~55 cm along every span."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            kit.put(pole_piece, sx * hw, sy * hd, 0.0)
    for p0, p1 in spans:
        ln = math.dist(p0, p1)
        nb = max(2, int(ln / 55.0))
        sag = min(45.0, ln * 0.05)
        for i in range(1, nb):
            t = i / float(nb)
            kit.put("bulb", p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - 4.0 * sag * t * (1.0 - t), 0.0)
            bump("bulbs")


def sign_at(kit, lx, ly, name):
    kit.put("sign", lx, ly, 0.0)
    kit.text("sign_" + slug(name), name, lx, ly + 8.0, 218.0, 27.0)
    bump("sign boards")


def dining_set(kit, cx, cy, fab):
    """A dining table with four chairs facing it (the chair pairs sit on the table's long sides) and two
    bottles standing on the top."""
    kit.put("dining_table", cx, cy, 0.0)
    for dx in (-45.0, 45.0):
        kit.put("dining_chair", cx + dx, cy - 78.0, 0.0, 0.0, repl={"fabric": fab})
        kit.put("dining_chair", cx + dx, cy + 78.0, 0.0, 180.0, repl={"fabric": fab})
    for dx, col in ((-35.0, "bottle_green"), (30.0, "bottle_clear")):
        kit.put("bottle", cx + dx, cy + 10.0, 78.4, 0.0, repl={"bottle": col})
        bump("bottles")
    bump("dining sets")


def lounge_cluster(kit, cx, cy, fab, accent, pergola_piece):
    """Sofa, fire pit and two angled armchairs under a pergola, on the place's front half."""
    kit.put(pergola_piece, cx, cy + 10.0, 0.0)
    kit.put("sofa", cx, cy - 105.0, 0.0, 0.0, repl={"fabric": fab, "pillow": accent})
    kit.put("fire_pit", cx, cy + 20.0, 0.0)
    kit.put("armchair", cx - 175.0, cy + 20.0, 0.0, -55.0, repl={"fabric": fab, "pillow": accent})
    kit.put("armchair", cx + 175.0, cy + 20.0, 0.0, 55.0, repl={"fabric": fab, "pillow": accent})
    bump("lounge clusters")


def bar_run(kit, cx, cy, bar_piece, back_piece, length, fab, rng):
    """Counter, back-bar with bottles, and three stools in front of the counter."""
    kit.put(back_piece, cx, cy - 110.0, 0.0)
    bottles(kit, cx, cy - 110.0, length, rng)
    kit.put(bar_piece, cx, cy, 0.0)
    counter_bottles(kit, cx, cy, length, 112.0, rng)
    for dx in (-120.0, 0.0, 120.0):
        kit.put("stool", cx + dx, cy + 80.0, 0.0, 0.0, repl={"seat": fab})
    bump("bars")


# ------------------------------------------------------------------ ground places
def ground_site(clear, cx, cy, w, d, claim_rect, yaw, what):
    """(deck_top, mn, mx) when a w x d deck at (cx, cy) stands on flat enough block-interior ground and the
    claim rectangle (local lx0, lx1, ly0, ly1, step included) is clear to pergola height; else None (logged
    by the caller through clear.is_clear / here)."""
    zs = sample_ground(clear, cx, cy, w, d, yaw)
    if zs is None:
        log("skip %s at %.0f,%.0f: no ground under part of it" % (what, cx, cy))
        return None
    mn, mx = min(zs), max(zs)
    if mx - mn > GROUND_VARY:
        log("skip %s at %.0f,%.0f: ground falls %.0f cm under it (more than %.0f)" % (what, cx, cy, mx - mn, GROUND_VARY))
        return None
    world = clear.world
    for fx, fy in ((-0.44, -0.44), (0.44, -0.44), (-0.44, 0.44), (0.44, 0.44), (0.0, 0.0)):
        x, y = rel(cx, cy, yaw, fx * w, fy * d)
        gz = clear.ground(x, y)
        if gz is None:
            log("skip %s at %.0f,%.0f: no ground at %.0f,%.0f" % (what, cx, cy, x, y))
            return None
        lab = surface_at(world, x, y, gz)
        if surface_rejected(lab):
            log("skip %s at %.0f,%.0f: %s is %s, not block-interior ground" % (what, cx, cy, (round(x), round(y)), lab))
            return None
    deck_top = mx + 12.0
    x0, x1, y0, y1 = local_bounds(cx, cy, yaw, *claim_rect)
    if not clear.is_clear(x0, x1, y0, y1, mn - PLINTH_DEPTH, deck_top + 380.0, margin=50.0, what=what):
        return None
    return deck_top, mn, mx, (x0, x1, y0, y1)


def claim_ground(clear, bounds, mn, deck_top):
    clear.claim(bounds[0], bounds[1], bounds[2], bounds[3], mn - PLINTH_DEPTH, deck_top + 380.0)


def try_pub(global_kit, clear, cx, cy, yaw, name, fab, accent, block):
    """One neighbourhood pub: a 15 x 9.5 m deck inside a block. True when it was built and claimed."""
    site = ground_site(clear, cx, cy, 1500.0, 950.0, (-760.0, 760.0, -485.0, 545.0), yaw, "pub %s" % name)
    if site is None:
        return False
    deck_top, mn, _mx, bounds = site
    rng = random.Random(OP.seed("pub-%s-%d-%d" % (name, int(cx), int(cy))))
    kit = Kit(cx, cy, deck_top + 0.4, yaw)
    kit.put("deck_pub", 0.0, 0.0, -0.4)
    kit.put("step", 0.0, 475.0 + 28.0, -18.4)   # one 18 cm riser below the pavers, not a buried two-riser block
    bar_run(kit, -180.0, -285.0, "bar360", "backbar360", 360.0, fab, rng)
    kit.put("bar360", 300.0, -285.0, 0.0)      # a second counter run along the back, no stools (standing room)
    counter_bottles(kit, 300.0, -285.0, 360.0, 112.0, rng)
    dining_set(kit, -430.0, -40.0, fab)
    dining_set(kit, 430.0, -40.0, fab)
    lounge_cluster(kit, -330.0, 315.0, fab, accent, "pergola_pub")
    for hx, hy in ((330.0, 300.0), (560.0, 300.0)):
        kit.put("high_table", hx, hy, 0.0)
        kit.put("parasol", hx, hy, 0.0, 0.0, repl={"canopy": fab})
        for dx, dy in ((-58.0, 0.0), (58.0, 0.0)):
            kit.put("stool", hx + dx, hy + dy, 0.0, 0.0, repl={"seat": accent})
        bump("parasols")
    for px, py in ((-630.0, -350.0), (630.0, -350.0)):
        planter_at(kit, px, py)
    for px in (-630.0, 630.0):        # front pair 35 cm further in: the high-table stool rings reached into them
        planter_at(kit, px, 385.0)
    kit.put("lamp_post", -560.0, 120.0, 0.0)   # clear of the lounge pergola (its lantern was above the rafters)
    kit.put("lamp_post", 560.0, 415.0, 0.0)
    sign_at(kit, 120.0, 432.0, name)
    kit.put("cable_pub", 0.0, 0.0, 0.0)
    festoon(kit, PUB_SPANS, "festoon_pole318", 690.0, 415.0)
    kit.light("pub_%s_main" % slug(name), 0.0, 60.0, 270.0, 250.0, 1400.0)
    kit.light("pub_%s_bar" % slug(name), -180.0, -240.0, 210.0, 150.0, 900.0)
    claim_ground(clear, bounds, mn, deck_top)
    kit.merge_into(global_kit)
    bump("pubs")
    log("built pub %s on %s at %.0f,%.0f yaw %.0f deck z %.0f" % (name, block, cx, cy, yaw, deck_top))
    return True


def try_beer_garden(global_kit, clear, cx, cy, yaw, name, fab, accent, block):
    """The beer garden: a 19 x 13 m deck with a long serving counter under a canopy, communal tables and
    benches, festoon lights in a rectangle and an X, planters, lanterns and a lit sign."""
    site = ground_site(clear, cx, cy, 1900.0, 1300.0, (-960.0, 960.0, -660.0, 720.0), yaw, "beer garden %s" % name)
    if site is None:
        return False
    deck_top, mn, _mx, bounds = site
    rng = random.Random(OP.seed("beer-%d-%d" % (int(cx), int(cy))))
    kit = Kit(cx, cy, deck_top + 0.4, yaw)
    kit.put("deck_beer", 0.0, 0.0, -0.4)
    kit.put("step", 0.0, 650.0 + 28.0, -18.4)   # one 18 cm riser below the pavers, not a buried two-riser block
    kit.put("canopy_beer", 0.0, -500.0, 0.0)
    bar_run(kit, 0.0, -440.0, "bar520", "backbar520", 520.0, fab, rng)
    for ty in (-80.0, 220.0):
        for tx in (-330.0, 330.0):
            kit.put("communal_table", tx, ty, 0.0)
            kit.put("bench320", tx, ty - 85.0, 0.0)
            kit.put("bench320", tx, ty + 85.0, 0.0)
            bump("communal tables")
    for hx, hy in ((-700.0, 420.0), (700.0, 420.0)):
        kit.put("high_table", hx, hy, 0.0)
        kit.put("parasol", hx, hy, 0.0, 0.0, repl={"canopy": fab})
        for dx, dy in ((-58.0, 0.0), (58.0, 0.0)):
            kit.put("stool", hx + dx, hy + dy, 0.0, 0.0, repl={"seat": accent})
        bump("parasols")
    for px in (-600.0, -200.0, 200.0, 600.0):
        planter_at(kit, px, 560.0)
    planter_at(kit, -760.0, -560.0)
    planter_at(kit, 760.0, -560.0)
    kit.put("lamp_post", -820.0, 560.0, 0.0)
    kit.put("lamp_post", 820.0, 560.0, 0.0)
    sign_at(kit, 0.0, 590.0, name)
    kit.put("cable_beer", 0.0, 0.0, 0.0)
    festoon(kit, BEER_SPANS, "festoon_pole318", 880.0, 580.0)
    kit.light("beer_%s_main" % slug(name), 0.0, 0.0, 300.0, 300.0, 1700.0)
    kit.light("beer_%s_bar" % slug(name), 0.0, -430.0, 250.0, 180.0, 1000.0)
    claim_ground(clear, bounds, mn, deck_top)
    kit.merge_into(global_kit)
    bump("beer gardens")
    log("built beer garden %s on %s at %.0f,%.0f yaw %.0f deck z %.0f" % (name, block, cx, cy, yaw, deck_top))
    return True


# ------------------------------------------------------------------ rooftop lounges
ROOF_DECK_W, ROOF_DECK_D = 1300.0, 1100.0


def try_roof(global_kit, clear, cx, cy, roof_z, yaw, name, fab, accent):
    """One rooftop lounge on a flat NW apartment roof slab. True when it was built and claimed."""
    what = "roof lounge %s" % name
    # the whole deck (plus its rail line) must sit on the one slab at one height: nine sampled points
    for fx, fy in ((-0.46, -0.45), (0.46, -0.45), (-0.46, 0.45), (0.46, 0.45), (0.0, -0.45), (0.0, 0.45),
                   (-0.46, 0.0), (0.46, 0.0), (0.0, 0.0)):
        x, y = rel(cx, cy, yaw, fx * ROOF_DECK_W, fy * ROOF_DECK_D)
        z, lab = roof_at(clear, x, y)
        if z is None or abs(z - roof_z) > 15.0 or not is_roof_label(lab):
            log("skip %s at %.0f,%.0f: deck point %.0f,%.0f is not the same flat roof (%s)" % (what, cx, cy, x, y, lab))
            return False
    x0, x1, y0, y1 = local_bounds(cx, cy, yaw, -ROOF_DECK_W / 2, ROOF_DECK_W / 2, -ROOF_DECK_D / 2, ROOF_DECK_D / 2)
    if not clear.is_clear(x0, x1, y0, y1, roof_z + 2.0, roof_z + 380.0, margin=50.0, what=what):
        return False
    # 4 m clear of rooftop plant (rtopx_): the general check above uses a 50 cm margin, so scan the grown box
    q = (x0, x1, y0, y1, roof_z + 2.0, roof_z + 380.0)
    for i in clear._hits(q, RTOPX_KEEP):
        who = clear.boxes[i][1]
        if who.startswith("rtopx_"):
            log("skip %s at %.0f,%.0f: within 4 m of rooftop plant (%s)" % (what, cx, cy, who))
            return False
    deck_top = roof_z + 12.4
    rng = random.Random(OP.seed("roof-%s-%d-%d" % (name, int(cx), int(cy))))
    kit = Kit(cx, cy, deck_top + 0.4, yaw)
    kit.put("deck_roof", 0.0, 0.0, -0.4)
    # glass rail round every edge (long rails span the full width; short rails butt between them)
    kit.put("rail1244", 0.0, 525.0, 0.0)
    kit.put("rail1244", 0.0, -525.0, 0.0)
    kit.put("rail1036", 625.0, 0.0, 0.0, 90.0)
    kit.put("rail1036", -625.0, 0.0, 0.0, 90.0)
    bump("glass rail runs", 4)
    bar_run(kit, 0.0, -355.0, "bar360", "backbar360", 360.0, fab, rng)
    lounge_cluster(kit, -260.0, 180.0, fab, accent, "pergola_roof")
    dining_set(kit, 360.0, -40.0, fab)
    kit.put("high_table", 430.0, 320.0, 0.0)
    kit.put("parasol", 430.0, 320.0, 0.0, 0.0, repl={"canopy": fab})
    for dx, dy in ((-58.0, 0.0), (58.0, 0.0)):
        kit.put("stool", 430.0 + dx, 320.0 + dy, 0.0, 0.0, repl={"seat": accent})
    bump("parasols")
    for px, py in ((-540.0, -420.0), (540.0, -420.0), (-540.0, 420.0), (540.0, 420.0)):
        planter_at(kit, px, py)
    sign_at(kit, 0.0, 460.0, name)     # inside the front festoon cable (y 490), whose sag would clip a taller sign
    kit.put("cable_roof", 0.0, 0.0, 0.0)
    festoon(kit, ROOF_SPANS, "festoon_pole298", 590.0, 490.0)
    kit.light("roof_%s_main" % slug(name), 0.0, 80.0, 280.0, 250.0, 1400.0)
    kit.light("roof_%s_bar" % slug(name), 0.0, -320.0, 210.0, 150.0, 900.0)
    clear.claim(x0, x1, y0, y1, roof_z + 2.0, roof_z + 380.0)
    kit.merge_into(global_kit)
    bump("roof lounges")
    log("built roof lounge %s at %.0f,%.0f roof z %.0f yaw %.0f" % (name, cx, cy, roof_z, yaw))
    return True


def roof_candidates(clear, blocks, bases):
    """Flat NW apartment roof slab points: a 500 cm lattice over the district, keeping points whose hit is a
    job 38/83 roof slab, at least 15 m above that block's street-level ground, with six of eight neighbours
    at the same height (city_rooftops.py's flat test). Sorted highest first, then by position."""
    bx0 = min(OP.block(b)[0] for b in blocks)
    bx1 = max(OP.block(b)[1] for b in blocks)
    by0 = min(OP.block(b)[2] for b in blocks)
    by1 = max(OP.block(b)[3] for b in blocks)
    cand = []
    step = 500.0
    x = bx0 + step / 2.0
    while x < bx1:
        y = by0 + step / 2.0
        while y < by1:
            z, lab = roof_at(clear, x, y)
            if z is not None and is_roof_label(lab):
                blk = next((b for b in blocks
                            if OP.block(b)[0] <= x <= OP.block(b)[1] and OP.block(b)[2] <= y <= OP.block(b)[3]), None)
                base = bases.get(blk) if blk else None
                if base is not None and z - base >= ROOF_MIN_UP:
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, ln_ = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a))
                        if zn is not None and abs(zn - z) <= 60.0 and is_roof_label(ln_):
                            good += 1
                    if good >= 6:
                        cand.append((z, x, y))
            y += step
        x += step
    cand.sort(key=lambda c: (-c[0], c[1], c[2]))
    log("roof candidates: %d flat slab points on NW apartment roofs" % len(cand))
    return cand


def facing_yaw(cx, cy):
    """The multiple-of-90 yaw whose local +y (the place's front) faces the district centre from (cx, cy)."""
    mx, my = DP.DISTRICTS["northwest"]["centre"]
    ang = math.degrees(math.atan2(my - cy, mx - cx))
    return 90.0 * round((ang - 90.0) / 90.0)


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    log("hang_northwest: Northwest pubs, rooftop lounges and a beer garden (job 274)")
    if not eal.does_asset_exist(GLASS_PATH):
        raise RuntimeError("existing glass material missing (should be on main): %s" % GLASS_PATH)
    SHRUB_OK[0] = eal.does_asset_exist(SHRUB)
    if not SHRUB_OK[0]:
        log("%s not found: planters get a built shrub blob instead" % SHRUB)
    MAT.update(build_materials())          # before anything is destroyed: a missing asset stops the run intact
    MS.update(build_meshes())

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    # ground traces look through the same hidden actors the roof/surface traces do: a hidden old building
    # keeps its collision, so without this a deck could stand on its buried roof instead of the block ground
    clear._ignore = list(_IGN)
    log("traces look through %d hidden actors (and HLOD stand-ins)" % len(_IGN))

    blocks = DP.theme_blocks(THEME)
    uses = assign_uses(blocks)
    bases = {b: block_base(clear, b) for b in blocks}
    log("blocks: " + ", ".join("%s=%s(base %s)" % (b, uses[b], ("%.0f" % bases[b]) if bases[b] is not None else "none")
                               for b in blocks))
    global_kit = Kit(0.0, 0.0, 0.0, 0.0)

    # ---- ground: the beer garden on a park block first, then one pub on up to six blocks
    beer_done = False
    pubs_done = 0
    for block in sorted(blocks, key=OP.seed):
        fy = front_yaw(block)
        yaws = []
        for cand_yaw in (fy - 90.0, fy + 90.0, fy, fy + 180.0):
            if cand_yaw % 360.0 not in [y % 360.0 for y in yaws]:
                yaws.append(cand_yaw)
        if uses[block] == "park" and not beer_done:
            name, fab, accent = BEER_NAMES[0]
            tries = 0
            for cx, cy in block_points(block):
                if tries >= 40:      # bound the run: 40 shuffled spots per block is plenty to find a court or lawn
                    log("beer garden: giving up on park block %s after 40 spots" % block)
                    break
                tries += 1
                done = False
                for yaw in yaws:
                    try:
                        done = try_beer_garden(global_kit, clear, cx, cy, yaw, name, fab, accent, block)
                    except Exception as e:  # noqa: BLE001
                        log("FAILED beer garden at %.0f,%.0f: %s\n%s" % (cx, cy, e, traceback.format_exc()[-1200:]))
                        done = False
                    if done:
                        break
                if done:
                    beer_done = True
                    break
            if not beer_done:
                log("beer garden: no clear flat spot used on park block %s" % block)
        if beer_done and uses[block] == "park":
            continue
        if pubs_done >= MAX_PUBS:
            continue
        name, fab, accent = PUB_NAMES[pubs_done % len(PUB_NAMES)]
        tries = 0
        for cx, cy in block_points(block):
            if tries >= 40:          # bound the run, as for the beer garden above
                log("pub %s: giving up on block %s after 40 spots" % (name, block))
                break
            tries += 1
            done = False
            for yaw in yaws:
                try:
                    done = try_pub(global_kit, clear, cx, cy, yaw, name, fab, accent, block)
                except Exception as e:  # noqa: BLE001
                    log("FAILED pub %s at %.0f,%.0f: %s\n%s" % (name, cx, cy, e, traceback.format_exc()[-1200:]))
                    done = False
                if done:
                    break
            if done:
                pubs_done += 1
                break
        else:
            log("pub %s: no clear flat spot on block %s" % (name, block))

    # ---- roofs: up to three lounges on the highest flat apartment roofs, 120 m apart
    roofs_done = 0
    placed_roofs = []
    roof_tries = 0
    if roofs_done < MAX_ROOFS:
        for (z, x, y) in roof_candidates(clear, blocks, bases):
            if roofs_done >= MAX_ROOFS:
                break
            if roof_tries >= 60:     # bound the run: 60 tried roof spots is plenty
                log("roof lounges: giving up after 60 tried spots (%d built)" % roofs_done)
                break
            if any(math.hypot(x - px, y - py) < ROOF_APART for px, py in placed_roofs):
                continue
            roof_tries += 1
            name, fab, accent = ROOF_NAMES[roofs_done % len(ROOF_NAMES)]
            fy = facing_yaw(x, y)
            done = False
            for yaw in (fy, fy + 90.0, fy + 180.0, fy + 270.0):
                try:
                    done = try_roof(global_kit, clear, x, y, z, yaw, name, fab, accent)
                except Exception as e:  # noqa: BLE001
                    log("FAILED roof lounge %s at %.0f,%.0f: %s\n%s" % (name, x, y, e, traceback.format_exc()[-1200:]))
                    done = False
                if done:
                    break
            if done:
                roofs_done += 1
                placed_roofs.append((x, y))

    total_places = COUNT.get("pubs", 0) + COUNT.get("beer gardens", 0) + COUNT.get("roof lounges", 0)
    if total_places == 0:
        log("no clear spot for any hangout place in Northwest: nothing built, run ends cleanly")
    global_kit.batch.flush()
    for t in global_kit.texts:
        text_now(*t)
    for li in global_kit.lights:
        light_now(li[0], li[1], li[2], li[3], li[4], li[5])
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("places: %d pubs, %d beer garden(s), %d roof lounges (aim 6-12, at least two on roofs)" %
        (COUNT.get("pubs", 0), COUNT.get("beer gardens", 0), COUNT.get("roof lounges", 0)))
    log("skipped %d spots that were not clear" % clear.skipped)
    log("photoreal pass: parasol underside closed and sized to clear, pergola under the festoon, bar toe kicks, "
        "stool foot-ring spokes, rail LED, two-tone pavers, roof deck seated on its slab, one-riser steps, "
        "smoother round pieces, capped shells; moved the pub front planters and west lamp post clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
