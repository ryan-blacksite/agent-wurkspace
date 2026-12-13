"""fix_rw_water_falls: job 348 (`cl_falls_mist`) hand-in - a copy of rw_water_falls.py (job 201)
with ONLY the mist changed. Bridget moves this over rw_water_falls.py on merge.

SWARM.md job 348, word for word: "River Walk falls: the side mist reads as blobs; make it a fine,
soft, even spray drifting off the falling sheet (hand in `rw_water_falls.py`, a copy of
rw_water_falls.py with only the mist changed)".

What was wrong: 26 big translucent spheres (up to ~3.6 m across, fresnel opacity densest through
the middle) read as solid blobs at the sides of the sheet.
What this changes, and nothing else:
- `mat_mist()`: the material is now a soft-edged card material - opacity fades to zero at every
  card edge and dissolves toward the top of each card, with a fine two-scale animated grain
  breaking up the surface so no card reads as a solid puff. Still unlit, two-sided, colour on
  emissive only (as fix #562 set it). A second, fainter grade (`M_Rwf_MistHaze`, ~55% opacity)
  is made beside it for the higher and farther drift.
- the mist pieces in `build_falls()`: the 26 big spheres become ~164 small thin vertical cards
  (70-170 cm wide, 6-8 cm thin, 90-220 cm tall) in crossed pairs near the impact line plus
  fainter wisps drifting south over the pool and rising to ~4 m. Same checked box, same
  `clear_rw` check (the other River Walk jobs stay out of it), so the walkways stay clear.
  Cards draw from a local `random.Random(348)` so the spray below draws the same numbers as before.
Everything else - prefix `rwf_`, folder, water, lip, sheet, granite, foam, spray, clearance
boxes, seeds, counts of every other piece - is byte-identical to rw_water_falls.py on main.

Original docstring follows.

rw_water_falls: the River Walk's water and its 20 ft falls (job 201 of the office swarm).

SWARM.md, River Walk, Ryan's words: like San Antonio's River Walk, "but it has to make San Antonio look boring".
Super upscale, Dubai-level. "... a waterfall drop of about 20 feet from the bay down into a lower river that loops in a
big circle, lounges, pubs, coffee shops and shops on both banks down below with patios on the water, and stairs down
from the street." Picture to match: blacksite-comms references/city/river-walk.png.

Job 201, word for word: "River Walk FIRST: the water and the 20 ft falls as a script (inlet sheet, lower river, plunge
pool, glassy lip, falling sheet, mist, foam, granite faces)".

The Dec 13 note that moved this out of job 54, word for word: "To make 54 smaller, its water and falls are now job 201
`rw_water_falls`, a script any worker can write: job 54 is only the landscape dig and the hide-and-re-lay of the ground
planes. 201 builds, from `district_plan` alone: the inlet water at `WATER_Z` from y -9000 to `FALLS_Y` (`INLET` width),
the lower river at `RW_WATER_Z` between the `outer_walk` and `inner_walk` rings and the plunge pool south of `FALLS_Y`,
all as thin water slabs with the bay water material; and the falls exactly as job 54's "The falls" bullet says (glassy
lip, translucent panning falling sheet, mist and foam, dark granite faces either side). It touches no landscape and
hides nothing."

Job 54's "The falls" bullet, word for word: "a 6.1 m drop the full width of the inlet at `FALLS_Y`: a smooth glassy lip,
a white falling sheet (a translucent animated or panning material, not a solid slab), mist and foam where it lands, a
stone or dark granite face either side. It's the centrepiece people see from the overlook bridge, so it has to look
real."

What this builds (label prefix rwf_, folder City/RiverWalk/Falls; new materials only in /Game/City/RiverWalk/Falls):
- The water, as three thin (4 cm) slabs:
  - the inlet: INLET width (16 m), from the bay's south shore (tucked 50 cm under the bay sheet and 1 cm lower, so the
    seam cannot show) south to the falls line at FALLS_Y;
  - the lower river: round the whole loop between the water edges (RING outer_edge / inner_edge, +-900 cm), i.e.
    between the 6 m walkways that the outer_walk / inner_walk rings bound;
  - the plunge pool: from the falls line south to the loop's outer edge, its south edge on the same ring samples as the
    lower river, so the two sheets butt vertex to vertex (no gap, no overlap).
  The material is M_Rwf_Water, the bay water's deep teal and gloss with moving ripple normals. M_Bay_Water itself is
  not reused: its shore-foam band is keyed to the bay's shore lines (min(d, y + 9000)), so everywhere south of y -9000,
  where all of the River Walk is, it reads as shoreline and turns the whole river flat white foam (found in review).
- The falls at FALLS_Y, full inlet width, 6.1 m from the bay level down to the lower river:
  - a glassy lip: a quarter-round bullnose of dark, near-mirror water, 26 cm radius, all across the crest;
  - the falling sheet: a white translucent panning curtain, two layers (a wide soft body and a brighter, faster core),
    bulging 8 cm at the centre, leaning 26 cm out over the drop, sunk 12 cm into the plunge pool;
  - dark granite faces either side: a rugged, faceted dark granite pier 1 m wide on each side of the sheet from the
    crest down into the pool, wet and glossy at the waterline, with boulders at the foot;
  - mist: a fine, soft, even spray drifting off the falling sheet - many small thin
  soft-edged cards (crossed pairs near the impact line, fainter wisps rising and drifting
  south over the pool), faded at their edges and toward the top, never blobs;
  - foam: a broken foam field on the pool and churned foam lumps at the impact line;
  - spray: fine droplets thrown up round the impact.
- Nothing else: no landscape edit, nothing hidden, nothing destroyed except its own rwf_ actors at the start of a re-run.

Clearance: city_clear.Clearance with allow_water=True (the River Walk lies inside its coarse bay-water rectangle). The
water sheets are checked against everything except the other River Walk jobs (own_prefix "rw": water runs under their
bridges and boats by plan); every falls piece is checked against the whole level with this job's own prefix. Nothing is
placed outside RW_SITE and the inlet corridor.

Run in the live editor (PC session only, after job 54 has dug the channel, before 55-59):
    py "Scripts/rw_water_falls.py"
Log: rw_water_falls.txt next to this script.

Units cm, z up, +y north, +x toward the bay.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "rwf_"
FOLDER = "City/RiverWalk/Falls"
ASSETS = "/Game/City/RiverWalk/Falls"
CUBE = "/Engine/BasicShapes/Cube"
SPHERE = "/Engine/BasicShapes/Sphere"
FLIP = True

# ------------------------------------------------------------------ the plan (district_plan; cm, z up)
G = DP.G
WATER_Z = DP.WATER_Z                 # bay / inlet water surface, -3750
RW_Z = DP.RW_WATER_Z                # lower river, -4360
HALF_CH = DP.CHANNEL_W / 2.0         # 900: water edge offset from the loop centreline
INLET_X0, INLET_X1 = DP.INLET[0], DP.INLET[1]   # 7500, 9100
FALLS_Y = DP.FALLS_Y                # -16000: the lip
CX = (INLET_X0 + INLET_X1) / 2.0     # 8300: the inlet centreline

TH = 4.0                            # water slab thickness
UP = (0.0, 0.0, 1.0)
DOWN = (0.0, 0.0, -1.0)

# the falls
LIP_R = 26.0                        # the glassy lip's radius
LIP_ZC = WATER_Z - LIP_R            # its centre (-3776): the top is at WATER_Z
CHEEK_W = 100.0                     # granite pier width
CHEEK_Y0 = FALLS_Y + 14.0           # its north face (10 cm into the inlet water)
CHEEK_Y1 = FALLS_Y - 86.0           # its south face
CHEEK_TOP = WATER_Z + 8.0           # 8 cm proud of the water at the crest
CHEEK_BOT = RW_Z - 12.0
SHEET_TOP = LIP_ZC                  # the falling sheet starts under the lip's front
SHEET_BOT = RW_Z - 12.0             # and ends 12 cm under the plunge pool surface
SHEET_HW0, SHEET_HW1 = 730.0, 745.0  # sheet half width, top to bottom: its edges tuck behind the granite piers
NC = 8                             # columns across the falling sheet

MATS = {}
L = []
CNT = {}
CLAIMS = []                         # boxes claimed once every piece has been checked


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def hash01(i, j, k=0.0):
    v = math.sin(i * 12.9898 + j * 78.233 + k * 37.719) * 43758.5453
    return v - math.floor(v)


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ the loop's rings
def ept(th, off=0.0):
    """(x, y) on the loop's ellipse at this offset from the centreline."""
    a, b = DP.ring(off)
    t = math.radians(th)
    return (DP.LOOP_C[0] + a * math.cos(t), DP.LOOP_C[1] + b * math.sin(t))


def inlet_angles():
    """(ta, tb): the ring angles (on the water edge) where the ellipse passes the inlet's west / east face;
    ta > 90 > tb."""
    a = DP.LOOP_A + HALF_CH
    ta = math.degrees(math.acos(max(-1.0, min(1.0, (INLET_X0 - DP.LOOP_C[0]) / a))))
    tb = math.degrees(math.acos(max(-1.0, min(1.0, (INLET_X1 - DP.LOOP_C[0]) / a))))
    return ta, tb


def ring_thetas():
    """Angles round the loop for the water sheets: a 2 degree grid plus the two pool corner angles, closed at 360."""
    ta, tb = inlet_angles()
    ths = {round(i * 2.0, 6) for i in range(180)}
    ths.add(round(ta, 6))
    ths.add(round(tb, 6))
    ths = sorted(ths)
    return ths + [ths[0] + 360.0]


# ------------------------------------------------------------------ material framework
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pn = "" if pin in ("Input", "VectorInput") else pin
        ok = mel.connect_material_expressions(v[0], v[1], e, pn) if isinstance(v, tuple) else \
            mel.connect_material_expressions(v, "", e, pn)
        if not ok:
            log(f"  node {cls.__name__}: input {pin} did not connect")
    return e


def const(m, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
    e.set_editor_property("r", float(v))
    _pos[0] += 1
    return e


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def mask(m, src, out="", alpha=False):
    props = {k: ((k == "a") if alpha else (k != "a")) for k in "rgba"}
    return node(m, unreal.MaterialExpressionComponentMask, props,
                Input=(src, out) if out else src)


def custom(m, code, out_n, **ins):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1,
                                          3: unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                          4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        ok = mel.connect_material_expressions(v[0], v[1], e, k) if isinstance(v, tuple) else \
            mel.connect_material_expressions(v, "", e, k)
        if not ok:
            log(f"  custom node: input {k} did not connect")
    return e


def new_material(name):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    return m


# ------------------------------------------------------------------ materials
def mat_lip():
    """Glassy lip: near-mirror dark teal, a breath of its own light."""
    m = new_material("M_Rwf_Lip")
    mel.connect_material_property(const3(m, 0.010, 0.038, 0.040), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.035), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.9), "", MP.MP_SPECULAR)
    mel.connect_material_property(const3(m, 0.0015, 0.006, 0.006), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


FALL_CODE = """
float x = WP.x, z = WP.z;
float aer = saturate(($TOPZ$ - z) / $DROP$);
float band = 0.55 + 0.45 * sin(x * 0.075 + z * 0.012 + T * 1.3);
float s1 = 0.5 + 0.5 * sin(x * 0.44 + z * 0.026 + T * $SPEED$ + band * 2.2);
float s2 = 0.5 + 0.5 * sin(x * 1.63 - z * 0.041 + T * $SPEED2$);
float n = frac(sin(dot(floor(float2(x / 17.0, (z + T * 260.0) / 37.0)), float2(12.9898, 78.233))) * 43758.5453);
float op = saturate($OP$ * (0.30 + 0.85 * s1 * s2) + 0.10 * n) * (0.55 + 0.75 * aer);
float3 col = lerp(float3(0.52, 0.63, 0.68), float3(0.93, 0.97, 1.0), saturate(s1 * 1.1 + n * 0.45)) * $BRIGHT$;
return float4(col, op);
"""


def try_prop(m, name, value):
    """Set one editor property; a missing one is logged, not hidden, and never stops the others."""
    try:
        m.set_editor_property(name, value)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {m.get_name()}: {name} not set ({e})")


def mat_fall(name, opacity, bright, speed):
    """The falling sheet: translucent, unlit, two-sided, streaks panning down; denser and whiter as it aerates."""
    m = new_material(name)
    try_prop(m, "blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    try_prop(m, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    try_prop(m, "two_sided", True)
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    t = node(m, unreal.MaterialExpressionTime)
    code = (FALL_CODE.replace("$TOPZ$", f"{SHEET_TOP:.1f}").replace("$DROP$", f"{SHEET_TOP - RW_Z:.1f}")
            .replace("$SPEED$", f"{speed:.2f}").replace("$SPEED2$", f"{speed * 1.4:.2f}")
            .replace("$OP$", f"{opacity:.2f}").replace("$BRIGHT$", f"{bright:.2f}"))
    c = custom(m, code, 4, WP=wp, T=t)
    mel.connect_material_property(mask(m, c), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(mask(m, c, alpha=True), "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


MIST_OP = 0.34      # peak opacity of the near-impact mist cards (soft haze, never solid)
MIST_HAZE_OP = 0.18  # peak opacity of the higher / farther drift wisps


def mat_mist():
    """Mist: fine soft spray on thin cards (denser nowhere near solid, faded at every card edge
    and dissolving toward the top, broken up by a fine animated grain), unlit and two-sided with
    the colour on emissive only. Also makes the fainter M_Rwf_MistHaze grade for far drift."""
    for name, op in (("M_Rwf_Mist", MIST_OP), ("M_Rwf_MistHaze", MIST_HAZE_OP)):
        m = new_material(name)
        try_prop(m, "blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
        try_prop(m, "shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
        try_prop(m, "two_sided", True)
        wp = node(m, unreal.MaterialExpressionWorldPosition)
        uv = node(m, unreal.MaterialExpressionTextureCoordinate)
        nv = node(m, unreal.MaterialExpressionVertexNormalWS)
        cam = node(m, unreal.MaterialExpressionCameraPositionWS)
        t = node(m, unreal.MaterialExpressionTime)
        c = custom(m, """
float2 cuv = UV;
// soft card edges on all four sides, dissolving faster toward the top of the card
float ex = smoothstep(0.0, 0.30, cuv.x) * (1.0 - smoothstep(0.70, 1.0, cuv.x));
float ey = smoothstep(0.0, 0.18, cuv.y) * (1.0 - smoothstep(0.55, 1.0, cuv.y));
float edge = ex * ey;
// fine two-scale grain drifting slowly up and sideways, so no card reads as one flat puff
float2 p = WP.xy * 0.11 + float2(T * 3.0, -T * 7.0);
float n1 = frac(sin(dot(floor(p), float2(12.9898, 78.233))) * 43758.5453);
float2 q = WP.xy * 0.031 + float2(-T * 1.5, -T * 3.0) + n1 * 7.0;
float n2 = frac(sin(dot(floor(q), float2(39.7, 11.3))) * 24634.63);
float body = 0.45 + 0.55 * n2;
// thin cards edge-on nearly vanish instead of drawing a hard line
float3 V = normalize(Cam - WP);
float f = abs(dot(normalize(N), V));
float view = 0.35 + 0.65 * f;
float op = edge * view * $OP$ * body;
float3 col = float3(0.82, 0.87, 0.90);
return float4(col, op);
""".replace("$OP$", f"{op:.2f}"), 4, WP=wp, UV=uv, N=nv, Cam=cam, T=t)
        mel.connect_material_property(mask(m, c), "", MP.MP_EMISSIVE_COLOR)
        mel.connect_material_property(mask(m, c, alpha=True), "", MP.MP_OPACITY)
        mel.recompile_material(m)
        if name == "M_Rwf_Mist":
            base = m
        else:
            haze = m
    return base, haze


def mat_foam():
    """Foam: white to pale grey-blue grain, matte."""
    m = new_material("M_Rwf_Foam")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    c = custom(m, """
float3 p = floor(WP * 0.5);
float g = frac(sin(dot(p, float3(12.9898, 78.233, 37.719))) * 43758.5453);
float g2 = frac(sin(dot(floor(WP * 1.7), float3(9.1, 23.7, 51.3))) * 24634.63);
float3 col = lerp(float3(0.68, 0.73, 0.76), float3(0.97, 0.98, 0.99), saturate(g * 0.7 + g2 * 0.5));
return col;
""", 3, WP=wp)
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, 0.45), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const3(m, 0.020, 0.022, 0.024), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def mat_granite():
    """Dark granite: speckled near-black, rougher above the water, wet and glossy at the waterline."""
    m = new_material("M_Rwf_Granite")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    code = """
float3 p = floor(WP * 0.45);
float g = frac(sin(dot(p, float3(12.9898, 78.233, 37.719))) * 43758.5453);
float g2 = frac(sin(dot(floor(WP * 2.3), float3(9.1, 23.7, 51.3))) * 24634.63);
float3 col = lerp(float3(0.018, 0.019, 0.021), float3(0.105, 0.107, 0.110), saturate(g * 0.85 + g2 * 0.35));
float wet = 1.0 - smoothstep($WZ$ - 30.0, $WZ$ + 50.0, WP.z);
wet = max(wet, 1.0 - smoothstep($BZ$ - 25.0, $BZ$ + 25.0, WP.z));
col *= lerp(1.0, 0.55, wet);
return float4(col, lerp(0.62, 0.16, wet));
""".replace("$WZ$", f"{RW_Z:.1f}").replace("$BZ$", f"{WATER_Z:.1f}")
    c = custom(m, code, 4, WP=wp)
    mel.connect_material_property(mask(m, c), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(mask(m, c, alpha=True), "", MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def mat_water():
    """River water: the bay's deep teal and gloss with moving ripple normals. M_Bay_Water itself is not reused: its
    shore-foam band is keyed to the bay's shore lines (distance min(d, y + 9000) ...), so south of y -9000 - where the
    whole River Walk is - it reads as shoreline and paints the water flat white foam."""
    m = new_material("M_Rwf_Water")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    t = node(m, unreal.MaterialExpressionTime)
    c = custom(m, """
float2 p = WP.xy;
float patch = 0.5 + 0.5 * sin(p.x / 9000.0) * sin(p.y / 7000.0);
float3 col = lerp(float3(0.004, 0.020, 0.030), float3(0.011, 0.058, 0.065), patch);
return col;
""", 3, WP=wp)
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    n = custom(m, """
float2 p = WP.xy;
float2 g = float2(0.0, 0.0);
g += float2(0.62, 0.78) * cos(dot(p, float2(0.62, 0.78)) * 0.021 + T * 0.55) * 0.021;
g += float2(-0.80, 0.60) * cos(dot(p, float2(-0.80, 0.60)) * 0.047 + T * 0.80) * 0.047;
g += float2(0.34, -0.94) * cos(dot(p, float2(0.34, -0.94)) * 0.093 - T * 1.10) * 0.093;
g += float2(-0.55, -0.83) * cos(dot(p, float2(-0.55, -0.83)) * 0.171 + T * 1.55) * 0.171;
return normalize(float3(-g.x * 0.6, -g.y * 0.6, 1.0));
""", 3, WP=wp, T=t)
    mel.connect_material_property(n, "", MP.MP_NORMAL)
    try_prop(m, "tangent_space_normal", False)
    mel.connect_material_property(const(m, 0.045), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.9), "", MP.MP_SPECULAR)
    mel.connect_material_property(const3(m, 0.0, 0.0035, 0.0045), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    MATS["water"] = mat_water()
    MATS["lip"] = mat_lip()
    MATS["fall"] = mat_fall("M_Rwf_Fall", 0.62, 1.0, 2.4)
    MATS["fallbright"] = mat_fall("M_Rwf_FallBright", 0.85, 1.05, 3.6)
    MATS["mist"], MATS["misthaze"] = mat_mist()
    MATS["foam"] = mat_foam()
    MATS["granite"] = mat_granite()
    log(f"materials: {len(MATS)} new in {ASSETS} (bay water not reused, see M_Rwf_Water)")


# ------------------------------------------------------------------ generated meshes
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class MeshB:
    """Triangle soup by material section. Every quad gets its own four vertices with the normals given, so curved
    runs shade smooth and every hard edge stays hard."""

    def __init__(self):
        self.secs = {}
        self.order = []

    def quad(self, sec, pts, nrms, want):
        cr = _cross(_sub(pts[2], pts[0]), _sub(pts[3], pts[1]))
        if abs(cr[0]) + abs(cr[1]) + abs(cr[2]) < 1e-4:
            return
        if nrms is None:          # flat: the face's own normal, turned toward `want`
            ln = math.sqrt(_dot(cr, cr))
            f = 1.0 if _dot(cr, want) >= 0.0 else -1.0
            nrms = [(f * cr[0] / ln, f * cr[1] / ln, f * cr[2] / ln)] * 4
        if sec not in self.secs:
            self.secs[sec] = ([], [], [], [])
            self.order.append(sec)
        V, N, U, T = self.secs[sec]
        b = len(V)
        for p, n in zip(pts, nrms):
            V.append(p)
            N.append(n)
            U.append(((p[0] + p[1]) / 100.0, p[2] / 100.0) if abs(n[2]) < 0.7 else (p[0] / 100.0, p[1] / 100.0))
        if _dot(cr, want) >= 0.0:
            T.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
        else:
            T.extend([(b, b + 2, b + 1), (b, b + 3, b + 2)])

    def empty(self):
        return not self.order


def build_mesh(name, mb):
    """A static mesh asset in ASSETS from a MeshB (world-space vertices; the actor stands at the origin)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError(f"could not create static mesh {path}")
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    nv = sum(len(mb.secs[s][0]) for s in mb.order)
    d.reserve_new_vertices(nv)
    d.reserve_new_vertex_instances(nv)
    d.reserve_new_triangles(sum(len(mb.secs[s][3]) for s in mb.order))
    for sec in mb.order:
        V, N, U, T = mb.secs[sec]
        vi = []
        for p, n, uv in zip(V, N, U):
            vid = d.create_vertex()
            d.set_vertex_position(vid, unreal.Vector(p[0], p[1], p[2]))
            ins = d.create_vertex_instance(vid)
            d.set_vertex_instance_uv(ins, unreal.Vector2D(uv[0], uv[1]), 0)
            try:
                d.set_vertex_instance_normal(ins, unreal.Vector(n[0], n[1], n[2]))
            except Exception:  # noqa: BLE001
                pass
            vi.append(ins)
        pg = d.create_polygon_group()
        d.set_polygon_group_material_slot_name(pg, sec)
        for a, b, c in T:
            d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    want = [MATS[s] for s in mb.order]
    for i in range(len(sm.static_materials), len(want)):
        sm.add_material(want[i])
    return sm


def mesh_actor(label, mb, shadow=True):
    """Builds the mesh asset and one static actor for it. Returns None when the builder is empty."""
    if mb.empty():
        return None
    sm = build_mesh("SM_Rwf_" + label, mb)
    a = ea.spawn_actor_from_object(sm, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        c.set_editor_property("cast_shadow", False)
    for i, s in enumerate(mb.order):
        c.set_material(i, MATS[s])
    return a


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material); each becomes one ISM actor carrying every instance."""

    def __init__(self, sub, shadow=True):
        self.q = {}
        self.sub = sub
        self.shadow = shadow

    def add(self, key, mesh, mat, t):
        self.q.setdefault((key, mesh, mat), []).append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        if sx < 0.05 or sy < 0.05 or sz < 0.05:
            log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            return
        self.add(key, CUBE, mat, xform(x, y, z, yaw=yaw, pitch=pitch, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0))

    def flush(self):
        for (key, mesh, mat), ts in self.q.items():
            ism_actor(f"{self.sub}_{key}", mesh, mat, ts, self.shadow)
            count("instances", len(ts))
            count("ism_actors")
        self.q = {}


# ------------------------------------------------------------------ the water
def build_water(clear):
    """The three water sheets. They are 4 cm surfaces (city_clear treats them as ground, not obstacles); each stretch
    is checked first and skipped (logged) when something else stands in it."""
    # the inlet: tucked 50 cm under the bay sheet, 1 cm lower, so the seam cannot show
    mb = MeshB()
    zt, zb = WATER_Z - 1.0, WATER_Z - 1.0 - TH
    n = 8
    y0, y1 = -9050.0, FALLS_Y
    made = 0
    for i in range(n):
        ya = y0 + (y1 - y0) * i / n
        yb = y0 + (y1 - y0) * (i + 1) / n
        if not clear.is_clear(INLET_X0, INLET_X1, ya, yb, zb, zt, margin=0.0, what=f"inlet water {i:02d}"):
            continue
        mb.quad("water", [(INLET_X0, ya, zt), (INLET_X1, ya, zt), (INLET_X1, yb, zt), (INLET_X0, yb, zt)], None, UP)
        mb.quad("water", [(INLET_X0, ya, zb), (INLET_X1, ya, zb), (INLET_X1, yb, zb), (INLET_X0, yb, zb)], None, DOWN)
        made += 1
    if mesh_actor("water_inlet", mb, shadow=False) is not None:
        count("water_inlet_segments", made)
    log(f"inlet water: {made} of {n} stretches built at z {zt:.0f}")

    # the lower river: the whole loop between the water edges
    mb = MeshB()
    ths = ring_thetas()
    made = 0
    for t0, t1 in zip(ths[:-1], ths[1:]):
        i0, i1 = ept(t0, -HALF_CH), ept(t1, -HALF_CH)
        o0, o1 = ept(t0, HALF_CH), ept(t1, HALF_CH)
        xs = (i0[0], i1[0], o0[0], o1[0])
        ys = (i0[1], i1[1], o0[1], o1[1])
        if not clear.is_clear(min(xs), max(xs), min(ys), max(ys), RW_Z - TH, RW_Z, margin=0.0,
                              what=f"lower river {t0:.0f}-{t1:.0f} deg"):
            continue
        mb.quad("water", [(i0[0], i0[1], RW_Z), (o0[0], o0[1], RW_Z), (o1[0], o1[1], RW_Z),
                          (i1[0], i1[1], RW_Z)], None, UP)
        mb.quad("water", [(i0[0], i0[1], RW_Z - TH), (o0[0], o0[1], RW_Z - TH), (o1[0], o1[1], RW_Z - TH),
                          (i1[0], i1[1], RW_Z - TH)], None, DOWN)
        made += 1
    if mesh_actor("water_loop", mb, shadow=False) is not None:
        count("water_loop_segments", made)
    log(f"lower river: {made} of {len(ths) - 1} stretches built at z {RW_Z:.0f}")

    # the plunge pool: falls line south to the loop's outer edge, on the same ring samples as the lower river
    ta, tb = inlet_angles()
    arc = [t for t in ths if tb - 1e-6 <= t <= ta + 1e-6]
    pts = [ept(t, HALF_CH) for t in arc]
    bx0 = min(p[0] for p in pts)
    bx1 = max(p[0] for p in pts)
    by0 = min(p[1] for p in pts)
    mb = MeshB()
    if len(arc) > 1 and clear.is_clear(bx0, bx1, by0, FALLS_Y, RW_Z - TH, RW_Z, margin=0.0, what="plunge pool"):
        for p0, p1 in zip(pts[:-1], pts[1:]):
            mb.quad("water", [(p0[0], FALLS_Y, RW_Z), (p1[0], FALLS_Y, RW_Z), (p1[0], p1[1], RW_Z),
                              (p0[0], p0[1], RW_Z)], None, UP)
            mb.quad("water", [(p0[0], FALLS_Y, RW_Z - TH), (p1[0], FALLS_Y, RW_Z - TH), (p1[0], p1[1], RW_Z - TH),
                              (p0[0], p0[1], RW_Z - TH)], None, DOWN)
        mesh_actor("water_pool", mb, shadow=False)
        count("water_pool")
        log(f"plunge pool: x {bx0:.0f}..{bx1:.0f}, y {by0:.0f}..{FALLS_Y:.0f} at z {RW_Z:.0f}")
    else:
        log("plunge pool: skipped (not clear)")


# ------------------------------------------------------------------ the falls
def granite_box(side):
    x0, x1 = (INLET_X0, INLET_X0 + CHEEK_W) if side < 0 else (INLET_X1 - CHEEK_W, INLET_X1)
    return (x0, x1, CHEEK_Y1, CHEEK_Y0, CHEEK_BOT, CHEEK_TOP + 20.0)


def granite_face(mb, side):
    """A rugged, faceted granite pier: a jittered inner face from the crest into the pool, with a top and both ends."""
    xb = INLET_X0 if side < 0 else INLET_X1                     # the rock runs back to the inlet wall line
    xf = INLET_X0 + CHEEK_W if side < 0 else INLET_X1 - CHEEK_W  # its face, toward the water
    ny, nz = 4, 11
    ys = [CHEEK_Y0 + (CHEEK_Y1 - CHEEK_Y0) * j / ny for j in range(ny + 1)]
    zs = [CHEEK_TOP + (CHEEK_BOT - CHEEK_TOP) * k / nz for k in range(nz + 1)]
    jit = {(j, k): 5.0 + 16.0 * hash01(j + 1, k + 1, side + 2.0) for j in range(ny + 1) for k in range(nz + 1)}
    ztop = [CHEEK_TOP + 20.0 * hash01(j + 1, 21.0, side + 3.0) for j in range(ny + 1)]

    def zz(j, k):
        return ztop[j] if k == 0 else zs[k]

    def face(j, k):
        return (xf + side * jit[(j, k)], ys[j], zz(j, k))

    want = (-side, 0.0, 0.0)
    for j in range(ny):
        for k in range(nz):
            mb.quad("granite", [face(j, k), face(j, k + 1), face(j + 1, k + 1), face(j + 1, k)], None, want)
    for j in range(ny):                                          # top
        mb.quad("granite", [face(j, 0), face(j + 1, 0), (xb, ys[j + 1], ztop[j + 1]), (xb, ys[j], ztop[j])], None, UP)
    for k in range(nz):                                          # north end, in the inlet
        mb.quad("granite", [face(0, k), face(0, k + 1), (xb, CHEEK_Y0, zz(0, k + 1)), (xb, CHEEK_Y0, zz(0, k))],
                None, (0.0, 1.0, 0.0))
        mb.quad("granite", [face(ny, k), face(ny, k + 1), (xb, CHEEK_Y1, zz(ny, k + 1)), (xb, CHEEK_Y1, zz(ny, k))],
                None, (0.0, -1.0, 0.0))


def falls_lip(mb):
    """The quarter-round bullnose: water surface over the crest (north) to vertical at the front (south). Its ends
    run 30 cm into the granite piers, so no open end shows."""
    x0, x1 = INLET_X0 + CHEEK_W - 30.0, INLET_X1 - CHEEK_W + 30.0
    prof = []
    for k in range(9):
        ph = math.radians(90.0 * k / 8.0)
        y = FALLS_Y - LIP_R * math.sin(ph)
        z = LIP_ZC + LIP_R * math.cos(ph)
        prof.append((y, z, (0.0, -math.sin(ph), math.cos(ph))))
    xs = [x0 + (x1 - x0) * i / 8 for i in range(9)]
    for i in range(8):
        for k in range(8):
            (y0, z0, n0), (y1, z1, n1) = prof[k], prof[k + 1]
            pts = [(xs[i], y0, z0), (xs[i + 1], y0, z0), (xs[i + 1], y1, z1), (xs[i], y1, z1)]
            mb.quad("lip", pts, [n0, n0, n1, n1],
                    ((n0[0] + n1[0]) / 2.0, (n0[1] + n1[1]) / 2.0, (n0[2] + n1[2]) / 2.0))


def sheet_layer(mb, sec, zs, hw0, hw1, y_off, bulge):
    """One layer of the falling sheet: rows down the drop, columns across, bulging at the centre."""
    n = len(zs)
    for k in range(n - 1):
        f0, f1 = k / (n - 1.0), (k + 1) / (n - 1.0)
        for i in range(NC):
            c0 = -1.0 + 2.0 * i / NC
            c1 = -1.0 + 2.0 * (i + 1) / NC

            def pt(c, f, z):
                hw = hw0 + (hw1 - hw0) * f
                y = FALLS_Y - LIP_R - 26.0 * f ** 0.85 + y_off - bulge * (1.0 - c * c)
                return (CX + c * hw, y, z)

            mb.quad(sec, [pt(c0, f0, zs[k]), pt(c1, f0, zs[k]), pt(c1, f1, zs[k + 1]), pt(c0, f1, zs[k + 1])],
                    None, (0.0, -1.0, 0.0))


def falls_sheet(mb):
    zs = [SHEET_TOP, -3830.0, -3900.0, -3990.0, -4090.0, -4200.0, -4300.0, SHEET_BOT]
    sheet_layer(mb, "fall", zs, SHEET_HW0, SHEET_HW1, 0.0, 8.0)
    zb = [SHEET_TOP - 24.0, -3860.0, -3940.0, -4050.0, -4170.0, -4290.0, RW_Z - 8.0]
    sheet_layer(mb, "fallbright", zb, 300.0, 250.0, -9.0, 5.0)


def foam_field(mb):
    """Broken foam on the plunge pool: dense at the impact line, thinning into a trail downstream."""
    z = RW_Z + 2.0
    xs = [7620.0 + 80.0 * i for i in range(18)]
    ys = [-16034.0 - 40.0 * j for j in range(11)]
    impact = -16052.0
    cells = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            yc = (ys[j] + ys[j + 1]) / 2.0
            d = abs(yc - impact)
            band = math.exp(-(d / 70.0) ** 2)
            trail = math.exp(-((yc - impact) / 380.0) ** 2) if yc < impact else 0.0
            n = hash01(i + 3, j + 5, 1.0)
            if band * (0.55 + 0.65 * n) + trail * 0.55 * n < 0.40:
                continue
            mb.quad("foam", [(xs[i], ys[j], z), (xs[i + 1], ys[j], z), (xs[i + 1], ys[j + 1], z),
                             (xs[i], ys[j + 1], z)], None, UP)
            cells += 1
    return cells


def falls_back_wall(mb):
    """The granite face the falling water runs in front of: closes the north end of the plunge pool under the lip."""
    x0, x1 = INLET_X0, INLET_X1          # its ends are buried in the granite piers
    y0, y1 = FALLS_Y - LIP_R, FALLS_Y - LIP_R - 12.0
    z0, z1 = RW_Z - 20.0, LIP_ZC
    nx, nz = 8, 10
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    zs = [z0 + (z1 - z0) * k / nz for k in range(nz + 1)]
    jit = {(i, k): 6.0 * hash01(i + 7, k + 11, 4.0) for i in range(nx + 1) for k in range(nz + 1)}

    def face(i, k):
        return (xs[i], y0 - jit[(i, k)], zs[k])

    for i in range(nx):
        for k in range(nz):
            mb.quad("granite", [face(i, k), face(i + 1, k), face(i + 1, k + 1), face(i, k + 1)], None,
                    (0.0, -1.0, 0.0))
    for i in range(nx):       # top edge, butted under the lip's front
        mb.quad("granite", [face(i, nz), face(i + 1, nz), (xs[i + 1], y1, z1), (xs[i], y1, z1)], None, UP)


def build_falls(clear, clear_rw, rng):
    # granite faces (the only tall pieces: claimed once everything has been checked)
    mb = MeshB()
    for side, name in ((-1.0, "west"), (1.0, "east")):
        bx = granite_box(side)
        if not clear.is_clear(*bx, margin=0.0, what=f"granite face {name}"):
            continue
        granite_face(mb, side)
        CLAIMS.append(bx)
        count("granite_faces")
    bw = (INLET_X0, INLET_X1, FALLS_Y - LIP_R - 12.0, FALLS_Y - LIP_R, RW_Z - 20.0, LIP_ZC)
    if clear.is_clear(*bw, margin=0.0, what="granite face under the falls"):
        falls_back_wall(mb)
        CLAIMS.append(bw)
        count("granite_back_wall")
    mesh_actor("falls_granite", mb)

    # boulders at the granite feet, out in the pool
    B = Batch("rock", shadow=True)
    bb = (INLET_X0, INLET_X1, -16160.0, -16030.0, RW_Z - 40.0, RW_Z + 100.0)
    if clear.is_clear(*bb, margin=0.0, what="granite boulders"):
        for side in (-1.0, 1.0):
            for k in range(5):
                s = rng.uniform(0.28, 0.70)
                x = (INLET_X0 + CHEEK_W + rng.uniform(10.0, 55.0)) if side < 0 else \
                    (INLET_X1 - CHEEK_W - rng.uniform(10.0, 55.0))
                B.add("boulder", SPHERE, MATS["granite"],
                      xform(x, rng.uniform(-16120.0, -16070.0), RW_Z + rng.uniform(0.0, 40.0),
                            yaw=rng.uniform(0.0, 360.0), sx=s, sy=s * rng.uniform(0.7, 1.1),
                            sz=s * rng.uniform(0.5, 0.9)))
    B.flush()

    # glassy lip
    mb = MeshB()
    lip_box = (INLET_X0 + CHEEK_W - 30.0, INLET_X1 - CHEEK_W + 30.0, FALLS_Y - LIP_R, FALLS_Y, LIP_ZC, WATER_Z)
    if clear.is_clear(*lip_box, margin=0.0, what="glassy lip"):
        falls_lip(mb)
        count("lip_segments", 8 * 8)
    mesh_actor("falls_lip", mb, shadow=False)

    # the falling sheet
    mb = MeshB()
    sh_box = (INLET_X0 + CHEEK_W, INLET_X1 - CHEEK_W, FALLS_Y - 80.0, FALLS_Y - LIP_R + 1.0, SHEET_BOT, SHEET_TOP)
    if clear.is_clear(*sh_box, margin=0.0, what="falling sheet"):
        falls_sheet(mb)
        CLAIMS.append(sh_box)
        count("sheet_layers", 2)
    mesh_actor("falls_sheet", mb, shadow=False)

    # bright crest line where the water breaks over the lip
    B = Batch("crest", shadow=False)
    cb = (INLET_X0 + CHEEK_W, INLET_X1 - CHEEK_W, FALLS_Y + 4.0, FALLS_Y + 12.0, WATER_Z - 1.0, WATER_Z + 2.0)
    if clear.is_clear(*cb, margin=0.0, what="crest line"):
        B.box("line", MATS["foam"], CX, FALLS_Y + 8.0, WATER_Z + 1.0, INLET_X1 - INLET_X0 - 2.0 * CHEEK_W, 5.0, 2.0)
    B.flush()

    # foam on the pool
    mb = MeshB()
    fb = (7620.0, 8980.0, -16194.0, -16034.0, RW_Z + 1.0, RW_Z + 3.0)
    if clear.is_clear(*fb, margin=0.0, what="foam on the plunge pool"):
        count("foam_cells", foam_field(mb))
    mesh_actor("foam_field", mb, shadow=False)

    # churned foam lumps at the impact line
    B = Batch("churn", shadow=False)
    lb = (7600.0, 9000.0, -16190.0, -16000.0, RW_Z - 5.0, RW_Z + 50.0)
    if clear.is_clear(*lb, margin=0.0, what="churned foam"):
        for _ in range(44):
            y = rng.uniform(-16140.0, -16045.0)
            s = rng.uniform(0.25, 0.9) * max(0.25, 1.0 - abs(y + 16060.0) / 110.0)
            B.add("lump", SPHERE, MATS["foam"],
                  xform(rng.uniform(7640.0, 8960.0), y, RW_Z + rng.uniform(2.0, 26.0),
                        yaw=rng.uniform(0.0, 360.0), sx=s, sy=s * rng.uniform(0.7, 1.2),
                        sz=s * rng.uniform(0.25, 0.45)))
    B.flush()

    # mist drifting off the sheet: many small thin soft-edged cards in crossed pairs near the
    # impact line, plus fainter wisps rising higher and drifting south over the pool - a fine even
    # spray, never blobs. Same checked box and the same clear_rw check as before (the string
    # lights cross this air by plan, and the River Walk jobs stay out of it), so the walkways
    # stay clear. Cards draw from a local seed so the spray below is untouched.
    B = Batch("mist", shadow=False)
    H = Batch("misthaze", shadow=False)
    mbox = (INLET_X0, INLET_X1, -16350.0, -15850.0, RW_Z - 150.0, WATER_Z + 100.0)
    if clear_rw.is_clear(*mbox, margin=0.0, what="mist"):
        mr = random.Random(348)
        for _ in range(64):
            x = CX + mr.uniform(-620.0, 620.0)
            y = mr.uniform(-16160.0, -16030.0)
            z = RW_Z + mr.uniform(15.0, 150.0)
            w = mr.uniform(70.0, 170.0)
            h = mr.uniform(90.0, 200.0)
            yaw = mr.uniform(0.0, 180.0)
            B.box("card", MATS["mist"], x, y, z, w, 7.0, h, yaw=yaw)
            B.box("cardx", MATS["mist"], x + mr.uniform(-25.0, 25.0), y + mr.uniform(-25.0, 25.0),
                  z + mr.uniform(0.0, 40.0), w * mr.uniform(0.6, 0.9), 7.0, h * mr.uniform(0.6, 0.9),
                  yaw=yaw + mr.uniform(55.0, 125.0))
        for _ in range(36):
            side = -1.0 if mr.uniform(0.0, 1.0) < 0.5 else 1.0
            H.box("wisp", MATS["misthaze"], CX + side * mr.uniform(150.0, 660.0),
                  mr.uniform(-16290.0, -16060.0), RW_Z + mr.uniform(150.0, 380.0),
                  mr.uniform(50.0, 110.0), 6.0, mr.uniform(80.0, 160.0),
                  yaw=mr.uniform(0.0, 180.0))
        count("mist_cards", 64 * 2)
        count("mist_wisps", 36)
    B.flush()
    H.flush()

    # spray: fine droplets thrown up round the impact
    B = Batch("spray", shadow=False)
    sb = (7630.0, 8970.0, -16120.0, -16030.0, RW_Z, RW_Z + 280.0)
    if clear.is_clear(*sb, margin=0.0, what="spray"):
        for _ in range(70):
            s = rng.uniform(0.06, 0.2)
            B.add("drop", SPHERE, MATS["foam"],
                  xform(rng.uniform(7630.0, 8970.0), rng.uniform(-16110.0, -16040.0),
                        RW_Z + rng.uniform(5.0, 260.0), sx=s, sy=s, sz=s))
    B.flush()


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    clear_rw = CC.Clearance(own_prefix="rw", log=log, allow_water=True)

    # what is under the water now (information only: run after job 54 so the channel is dug)
    for x, y, what in ((CX, FALLS_Y - 400.0, "plunge pool"), (CX, DP.LOOP_C[1] + DP.LOOP_B, "lower river north")):
        z = clear.ground(x, y, G + 200.0)
        log(f"ground at {what} ({x:.0f}, {y:.0f}): {'none' if z is None else f'{z:.1f}'} "
            f"(the carved bed is {DP.RW_FLOOR_Z:.0f})")

    build_materials()
    rng = random.Random(201)
    build_water(clear_rw)
    build_falls(clear, clear_rw, rng)
    for bx in CLAIMS:
        clear.claim(*bx)
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log(f"skipped {clear.skipped + clear_rw.skipped} spots that were not clear")


# Rebuilding a falls mesh while it is still in an async build crashed the editor on the PC re-run (#955),
# the same crash out_promenade.py hit (#802). Static mesh builds are synchronous for this run, and the
# editor's own setting is put back afterwards.
_ASYNC_CVAR = "Editor.AsyncStaticMeshCompilation"
_async_was = unreal.SystemLibrary.get_console_variable_int_value(_ASYNC_CVAR)
unreal.SystemLibrary.execute_console_command(None, f"{_ASYNC_CVAR} 0")
try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2400:]}")
finally:
    unreal.SystemLibrary.execute_console_command(None, f"{_ASYNC_CVAR} {_async_was}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
