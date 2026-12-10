"""Job 12, out_skyline_glass: curtain-wall glass on the skyline towers.

Ryan: "there's still a lot of work to be done ... details are good in some places and absolute dog shit in other
places. All you gotta do is look around."  (Outdoor quality pass, Dec 9; the bar is photoreal.)

Why the old glass looked wrong (M_Bay_Facade in tower_city_bay.py):
- One 512 x 1024 PNG holds 4 x 4 panes, mapped at TileW x TileH = 600 x 1600 cm, so a pane is 150 x 400 cm (floor height 400,
  not 380) and the whole picture repeats every 6 m x 16 m. Mullions are 3 px wide in the texture with no real mip
  fade-out, so they shimmer and alias at range, and the same four panes recur on every face of every tower.
- The mapping is world-aligned on the NORMAL: u = wx*|ny| + wy*|nx|. That is right on a flat box face but on a round
  tower (cylinders b*_r0 / b*_r1, glasscone a / b) the normal turns smoothly, u becomes a mix of wx and wy, and on the
  diagonals the gradient of u along the circumference is zero: the whole pane texture is dragged out along that
  direction. Those are the smeared, streaky bands.

What this script builds (all new assets in /Game/Bay/SkylineDetail, no textures to import: the grid is procedural, so
it is crisp at any distance and has analytic anti-aliasing):
- M_Sky_CurtainWall: unitised curtain wall. Vertical mullions at panel width (about 150 cm, snapped so a whole number of
  panels fits each face), a slab edge and transom every floor (380 cm, counted up from the bottom of each tower piece),
  a spandrel (shadow box) panel at each floor, vision glass above it. Glass is low roughness, coated (slightly metallic
  so it picks up Lumen / sky-light reflections), plus a fake sky reflection in the emissive (sky gradient by reflection
  vector, Fresnel weighted) for the far field. Per panel: brightness, reflection tilt, some with interior blinds, and
  lit windows at night in random per-floor groups (parameter LitWindows, 0 = off).
- Mapping is by object-local axes (read from the object's transform, so it works for scaled and yawed boxes, and
  for a twisted tower made of stacked rotated boxes): flat faces use the face's own two axes with the grid starting at
  the face edge; round towers use cylindrical mapping (angle * radius) with a whole number of panels round the
  circumference, so there is no smearing and no seam. Per-actor variation comes from a hash of the object position
  (panel width, floor height, mullion width, tint, lit density, blinds), so no two towers share a grid.
- Instances MI_Sky_<Style>_Flat and MI_Sky_<Style>_Round for Style in BlueGrey, Silver, Bronze, Dark, Spandrel.
- A review row of skyx_ swatch towers (folder Bay/SkylineDetail): x -60000 (boxes), -63000 (cylinders), -66000 (twisted
  stacks of rotated boxes), y 30000..38000, one per style, all 16 m wide (about 11 panels per face), 30 floors (ground there may be hill; it only
  has to be looked at). Nothing else in the level is touched, and no old bay_b* tower is changed.

HOW THE TOWERS JOB (16) APPLIES EACH MATERIAL
- BlueGrey: default office glass; Silver: reflective silver-grey coated glass (landmark / core); Bronze: warm glass
  with bronze mullions; Dark: near-black glass for accent towers; Spandrel: stone/metal clad tower with a narrow glass
  band per floor (podiums, residential).
- Box / slab / stepped tier, built from the engine Cube (scaled): material MI_Sky_<Style>_Flat. Every piece should
  start on a floor line (its bottom is where the 380 cm count starts) so transoms line up with its slab edges.
- Round tower, built from the engine Cylinder (scaled uniformly in x and y): MI_Sky_<Style>_Round. Domes / cones
  (Sphere, Cone) are not supported by this mapping; use a plain metal or roof material on those.
- Twisted tower: stack boxes of one or two floors each, rotate every box a little (yaw), all with the _Flat
  instance. The mapping follows each box's own axes, so there is no smearing.
- Meshes with their own generated geometry (scale 1, not the engine shapes): the object size is read from the actor
  scale, so make an instance of the material and set SizeX / SizeY / SizeZ (cm, full width / depth / height of the
  piece); 0 means "read the scale". Set Round = 1 for a circular plan (SizeX = diameter).
- To change one tower's look make a child instance of the style and edit GlassTint, MullionColor, PanelW, LitWindows,
  SkyGain (reflection strength, 0.45 Dark .. 1.35 Silver), SkySat (colour of the reflected sky: 0 neutral, 1 blue),
  PanelTilt (per-panel reflection tilt: 1 flat, 0.25 round), BlindFrac. Variation between towers is automatic
  (position hash); per-panel variation (tone, blinds, tilt) fades out between 30 m and 250 m.
- Roofs: any face pointing up or down gets RoofColor, a light grey membrane (no emissive, rough). The swatches have
  no other roof geometry, so tower tops come from this material.
- Run this job before 16; both jobs are safe to re-run. It saves nothing: whoever reviews saves the assets.
"""
import math
import os
import traceback

import unreal

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
L = []
OUT = "/Game/Bay/SkylineDetail"
BAY = "/Game/Bay"
PREFIX = "skyx_"

try:
    _LOG = os.path.splitext(__file__)[0] + ".txt"
except NameError:
    _LOG = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts", "out_skyline_glass.txt")

def _night():
    """0 in daylight .. 1 at night, from the level's sun elevation (the DirectionalLight rotation, as tower_city_bay._sun_dir)."""
    try:
        for a in ea.get_all_level_actors():
            if a.get_class().get_name() == "DirectionalLight":
                f = unreal.MathLibrary.conv_rotator_to_vector(a.get_actor_rotation())
                elev = math.degrees(math.asin(max(-1.0, min(1.0, -f.z))))
                t = max(0.0, min(1.0, (6.0 - elev) / 10.0))        # full below -4 degrees, off above 6
                glow = max(0.02, t * t * (3 - 2 * t))
                L.append(f"sun elevation {elev:.1f} deg -> NightGlow {glow:.2f}")
                return glow
    except Exception as e:  # noqa: BLE001
        L.append(f"sun read failed: {e}")
    return 0.02


NIGHT = _night()
# Mullion caps are dark grey (never black) so the grid stays a quiet line, not a drawn net.
GREY_MULL = (0.15, 0.155, 0.16)
ALU_MULL = (0.50, 0.52, 0.55)
ROOF = (0.30, 0.31, 0.33)          # light, slightly cool grey roofing membrane (stays grey under a low warm sun)
# glass: base tint; metal: coated-glass metallic; refl: Fresnel floor; tn: how much the reflected sky takes the glass
# tint; sat: saturation of the reflected sky (low = neutral, so only BlueGrey reads blue); gain: reflection strength.
STYLES = {
    "BlueGrey": dict(glass=(0.045, 0.070, 0.100), mull=GREY_MULL, pw=150.0, metal=0.45, refl=0.20, tn=0.30, sat=0.80, gain=1.10),
    # bright neutral reflective: pale grey coated glass, strong Fresnel floor, sky reflected almost colourless
    "Silver":   dict(glass=(0.300, 0.305, 0.310), mull=(0.50, 0.51, 0.52), pw=150.0, metal=0.80, refl=0.45, tn=0.0, sat=0.15, gain=1.35),
    # dark warm bronze tint (low saturation, so it is bronze glass, not brick); reflections take the tint
    "Bronze":   dict(glass=(0.065, 0.048, 0.032), mull=(0.11, 0.09, 0.07), pw=150.0, metal=0.50, refl=0.18, tn=0.90, sat=0.25, gain=0.90),
    # near-black smoked glass: very dark base, weak neutral reflection
    "Dark":     dict(glass=(0.010, 0.011, 0.013), mull=(0.10, 0.10, 0.105), pw=150.0, metal=0.30, refl=0.08, tn=0.50, sat=0.30, gain=0.45),
    # stone / metal clad with a narrow glass band: tall spandrel, pale stone
    "Spandrel": dict(glass=(0.035, 0.060, 0.085), mull=ALU_MULL, pw=140.0, spand=(0.52, 0.49, 0.44), spandh=235.0,
                     spand_rough=0.55, spand_metal=0.0, sat=0.60, gain=1.0),
}


# ------------------------------------------------------------------ material graph helpers
_pos = [0]


def node(m, cls, props=None, **ins):
    _pos[0] += 1
    e = mel.create_material_expression(m, cls, -1400 + (_pos[0] % 12) * 130, (_pos[0] // 12) * 130)
    for k, v in (props or {}).items():
        e.set_editor_property(k, v)
    for pin, v in ins.items():
        pin_name = "" if pin in ("Input", "VectorInput") else pin
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            mel.connect_material_expressions(c, "", e, pin_name)
        elif isinstance(v, tuple):
            mel.connect_material_expressions(v[0], v[1], e, pin_name)
        else:
            mel.connect_material_expressions(v, "", e, pin_name)
    return e


def mask(m, src, chans, out=""):
    props = {k: (k in chans) for k in "rgba"}
    return node(m, unreal.MaterialExpressionComponentMask, props, Input=(src, out) if out else src)


def const3(m, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -1500, _pos[0] * 20)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def vparam(m, name, r, g, b):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(r, g, b, 1.0))
    _pos[0] += 1
    return e


def sparam(m, name, v):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -1500, _pos[0] * 20)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    _pos[0] += 1
    return e


def custom(m, code, out_n, **ins):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -700, _pos[0] * 20)
    _pos[0] += 1
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1, 2: unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                                          3: unreal.CustomMaterialOutputType.CMOT_FLOAT3, 4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        if isinstance(v, (int, float)):
            c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
            c.set_editor_property("r", float(v))
            v = c
        ok = mel.connect_material_expressions(v[0], v[1], e, k) if isinstance(v, tuple) else mel.connect_material_expressions(v, "", e, k)
        if not ok:
            L.append(f"custom node: input {k} did not connect")
    return e


def new_material(name):
    unreal.EditorAssetLibrary.make_directory(OUT)
    m = unreal.load_asset(f"{OUT}/{name}") or tools.create_asset(name, OUT, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def new_mic(name, parent, scalars, vectors):
    mi = unreal.load_asset(f"{OUT}/{name}") or tools.create_asset(name, OUT, unreal.MaterialInstanceConstant,
                                                                   unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    mel.update_material_instance(mi)
    return mi


# ------------------------------------------------------------------ the shader
def _h(a, b):
    return "frac(sin(dot(float2(%s, %s), float2(12.9898, 78.233))) * 43758.5453)" % (a, b)


# Shared prefix of both Custom nodes (each node returns a different tail). No functions: Custom nodes are one body.
COMMON = """
// ---- object frame: local axes in world space, and the object's size in cm (engine Cube / Cylinder are 100 cm at scale 1)
float3 ax = normalize(TX.xyz);
float3 ay = normalize(TY.xyz);
float3 az = normalize(TZ.xyz);
float SX = lerp(length(TX.xyz) * 100.0, SizeX, step(0.5, SizeX));
float SY = lerp(length(TY.xyz) * 100.0, SizeY, step(0.5, SizeY));
float SZ = lerp(length(TZ.xyz) * 100.0, SizeZ, step(0.5, SizeZ));
float3 rel = WP.xyz - OP.xyz;
float lx = dot(rel, ax);
float ly = dot(rel, ay);
float3 nl = float3(dot(NV.xyz, ax), dot(NV.xyz, ay), dot(NV.xyz, az));
// floors count up from the bottom of this piece (buried bases count from the plaza, z -3800)
float zb = OP.z - SZ * 0.5;
float zref = (zb < -3850.0) ? -3800.0 : zb;
float zz = WP.z - zref;

// ---- per building hashes (from the object position, so every tower is different)
float2 bk = floor(OP.xy / 40.0);
float bh1 = __BH1__;
float bh2 = __BH2__;
float bh3 = __BH3__;
float bh4 = __BH4__;

// ---- which face, and the coordinate along it
float faceX = step(abs(nl.y), abs(nl.x));
float sgn = lerp(nl.y, nl.x, faceX);
float W = lerp(SX, SY, faceX);
float tc = lerp(lx, ly, faceX) + W * 0.5;
float fid = faceX * 2.0 + step(0.0, sgn);
float Rr = SX * 0.5;
float Cc = 6.2831853 * Rr;
float ang = atan2(ly, lx);
float tcR = (ang / 6.2831853 + 0.5) * Cc;
tc = lerp(tc, tcR, RoundK);
W = lerp(W, Cc, RoundK);
fid = lerp(fid, 4.0, RoundK);

// ---- panel grid: a whole number of panels on the face
float PWd = PanelW * lerp(0.92, 1.20, bh1);
float npan = max(1.0, floor(W / PWd + 0.5));
float pw = W / npan;
float pidx = clamp(floor(tc / pw), 0.0, npan - 1.0);
float tf = tc - pidx * pw;
float FH = FloorH * lerp(0.97, 1.03, bh2);
float fl = floor(zz / FH);
float zf = zz - fl * FH;

// ---- anti-aliasing: footprint of a pixel in cm at this distance; thin lines fade to their average coverage
float dist = length(WP.xyz - CP.xyz);
float fp = max(dist * 0.0016, 0.25);
// per-panel variation fades out between 30 m and 250 m: far towers read as one glossy surface, not a checkerboard
float vary = 1.0 - saturate((dist - 3000.0) / 22000.0);
float MW = MullW * lerp(0.9, 1.15, bh3);
float TW = TransW * lerp(0.9, 1.15, bh2);
float SH = SpandH * lerp(0.88, 1.15, bh3);
float dV = min(tf, pw - tf);
float covV = saturate((MW * 0.5 - dV) / fp + 0.5);
float d1 = abs(zf - SH);
float covH = saturate((TW * 0.6 * 0.5 - d1) / fp + 0.5);
float sp = saturate((SH - zf) / fp + 0.5);
float fadeH = saturate((fp - 0.25 * pw) / (0.6 * pw));
float fadeV = saturate((fp - 0.25 * FH) / (0.6 * FH));
covV = lerp(covV, MW / pw, fadeH);
covH = lerp(covH, (TW * 0.6) / FH, fadeV);
sp = lerp(sp, SH / FH, fadeV);
float mc = saturate(covV + covH - covV * covH) * lerp(0.55, 1.0, vary);

// ---- per panel randoms
float sd = bh1 * 53.0 + fid * 7.0;
float hp1 = __HP1__;
float hp2 = __HP2__;
float hp3 = __HP3__;
float hf = __HF__;
float blind = step(hp2, BlindFrac * lerp(0.5, 1.7, bh3)) * (1.0 - sp);
float litP = LitDens * lerp(0.6, 1.4, bh4);
float lit = step(1.0 - litP, hf) * (1.0 - blind) * (1.0 - sp);
float blindV = blind * vary;                                  // blinds only show up close
float roofk = saturate((abs(nl.z) - 0.6) * 8.0);

// ---- colours
// daylight rule: a panel only varies by subtle glass tone (+-5 percent up close, none far away)
float3 gt = GlassTint.rgb * float3(lerp(0.97, 1.03, bh2), lerp(0.97, 1.03, bh3), lerp(0.97, 1.03, bh4)) * (1.0 + (hp1 - 0.5) * 0.10 * vary) * 0.6;
float3 blindC = lerp(gt, float3(0.10, 0.11, 0.12), 0.30);   // pale grey blind seen through the glass, low contrast
float3 spC = SpandCol.rgb * (1.0 + (hp3 - 0.5) * 0.16 * vary);
float3 mullC = MullCol.rgb * lerp(0.92, 1.1, bh1);
"""

TAIL_A = """
float3 baseC = lerp(lerp(gt, blindC, blindV), spC, sp);
baseC = lerp(baseC, mullC, mc);
baseC = lerp(baseC, RoofC.rgb, roofk);
float gr = lerp(GlassRough * (1.0 + (hp3 - 0.5) * 0.5 * vary), 0.10, blindV);
float rough = lerp(gr, SpandRough, sp);
rough = lerp(rough, 0.38, mc);
rough = lerp(rough, 0.9, roofk);
return float4(baseC, rough);
"""

TAIL_B = """
// fake sky reflection (the far field does not trace one): sky gradient by reflection vector, Fresnel weighted
float3 I = -normalize(CV.xyz);
float3 Rv = I - 2.0 * dot(I, PN.xyz) * PN.xyz;
Rv.z += (hp3 - 0.5) * 0.04 * PanelTilt * vary;
Rv.x += (hp1 - 0.5) * 0.04 * PanelTilt * vary;
Rv = normalize(Rv);
float up = saturate(Rv.z);
float3 skyc = lerp(float3(0.50, 0.62, 0.76), float3(0.10, 0.22, 0.50), pow(up, 0.55));
skyc = lerp(float3(0.06, 0.08, 0.10), skyc, saturate(Rv.z * 6.0 + 0.5));
float ndv = saturate(dot(PN.xyz, normalize(CV.xyz)));
float fr = Refl + (1.0 - Refl) * pow(1.0 - ndv, 3.5);
float3 tn = gt / max(max(gt.r, gt.g), max(gt.b, 0.001));
// the reflected sky is desaturated per style (SkySat), so only BlueGrey reads blue; SkyTint pulls it to the glass tint
float skyL = dot(skyc, float3(0.30, 0.59, 0.11));
skyc = lerp(float3(skyL, skyL, skyL), skyc, SkySat);
float3 skyE = skyc * fr * SkyGain * lerp(float3(1.0, 1.0, 1.0), tn, SkyTint);
skyE *= (1.0 - 0.6 * mc) * lerp(1.0, 0.7, sp) * (1.0 - blindV * 0.2) * (1.0 + (hp2 - 0.5) * 0.25 * vary) * (0.8 + 0.6 * up);
float3 warm = float3(1.0, 0.62, 0.30) * lerp(0.25, 1.3, hp3 * hp3) * LitWin * saturate((NightGlow - 0.3) / 0.2) * lit * (1.0 - mc);
float3 emis = (skyE + warm) * (1.0 - roofk);
float metal = lerp(GlassMetal, SpandMetal, sp);
metal = lerp(metal, 0.6, mc);
metal = metal * (1.0 - roofk);
return float4(emis, metal);
"""


TAIL_N = """
// per-pane tilt and pillowing: neighbouring panes catch the sky differently (world-space normal)
float3 tg = normalize(cross(float3(0.0, 0.0, 1.0), NV.xyz) + float3(0.0001, 0.0, 0.0));
// about +-1.1 degrees per panel and a little pillowing; PanelTilt scales it (0.25 on round towers, so curves stay
// one smooth reflection), and it fades out with distance like the other per-panel variation
float dx = (hp1 - 0.5) * 0.04 + (tf / pw - 0.5) * 0.02;
float dy = (hp3 - 0.5) * 0.04 + (zf / FH - 0.5) * 0.016;
float k = (1.0 - mc) * (1.0 - roofk) * (1.0 - sp) * PanelTilt * vary;
return normalize(NV.xyz + (tg * dx + float3(0.0, 0.0, 1.0) * dy) * k);
"""


def _fill(code):
    rep = {
        "__BH1__": _h("bk.x", "bk.y"),
        "__BH2__": _h("bk.x + 17.3", "bk.y + 5.1"),
        "__BH3__": _h("bk.y * 1.7 + 31.7", "bk.x + 9.9"),
        "__BH4__": _h("bk.x * 0.7 + 3.3", "bk.y * 1.3 + 77.1"),
        "__HP1__": _h("pidx + sd", "fl * 1.7 + sd * 0.3"),
        "__HP2__": _h("pidx * 1.3 + sd + 11.1", "fl + 3.7"),
        "__HP3__": _h("pidx * 0.9 + sd * 0.5 + 5.3", "fl * 2.9 + 1.1"),
        "__HF__": _h("pidx * 2.1 + sd * 0.7 + 3.3", "fl * 2.3 + 5.0"),
    }
    for k, v in rep.items():
        code = code.replace(k, v)
    return code


def build_master():
    m = new_material("M_Sky_CurtainWall")
    wp = node(m, unreal.MaterialExpressionWorldPosition)
    nv = node(m, unreal.MaterialExpressionVertexNormalWS)
    pn = node(m, unreal.MaterialExpressionPixelNormalWS)
    cv = node(m, unreal.MaterialExpressionCameraVectorWS)
    cp = node(m, unreal.MaterialExpressionCameraPositionWS)
    op = node(m, unreal.MaterialExpressionObjectPositionWS)

    def axis(x, y, z):
        # local axis -> world, NOT normalised: its length is the object's scale on that axis
        return node(m, unreal.MaterialExpressionTransform, {
            "transform_source_type": unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL,
            "transform_type": unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD}, Input=const3(m, x, y, z))
    tx, ty, tz = axis(1, 0, 0), axis(0, 1, 0), axis(0, 0, 1)

    # tops (any face pointing up / down): light grey roofing membrane, no texture
    ins = dict(WP=wp, NV=nv, PN=pn, CV=cv, CP=cp, OP=op, TX=tx, TY=ty, TZ=tz,
               RoofC=vparam(m, "RoofColor", *ROOF), PanelTilt=sparam(m, "PanelTilt", 1.0), SkySat=sparam(m, "SkySat", 0.8),
               RoundK=sparam(m, "Round", 0.0), SizeX=sparam(m, "SizeX", 0.0), SizeY=sparam(m, "SizeY", 0.0), SizeZ=sparam(m, "SizeZ", 0.0), PanelW=sparam(m, "PanelW", 150.0), FloorH=sparam(m, "FloorH", 380.0),
               MullW=sparam(m, "MullW", 5.0), TransW=sparam(m, "TransW", 6.0), SpandH=sparam(m, "SpandH", 70.0), LitDens=sparam(m, "LitDens", 0.11), NightGlow=sparam(m, "NightGlow", NIGHT),
               GlassRough=sparam(m, "GlassRough", 0.04), GlassMetal=sparam(m, "GlassMetal", 0.45),
               SpandRough=sparam(m, "SpandRough", 0.22), SpandMetal=sparam(m, "SpandMetal", 0.35),
               Refl=sparam(m, "Refl", 0.20), SkyGain=sparam(m, "SkyGain", 1.2), LitWin=sparam(m, "LitWindows", 0.6),
               BlindFrac=sparam(m, "BlindFrac", 0.10), SkyTint=sparam(m, "SkyTint", 0.3),
               GlassTint=vparam(m, "GlassTint", 0.04, 0.07, 0.10), SpandCol=vparam(m, "SpandColor", 0.05, 0.055, 0.06),
               MullCol=vparam(m, "MullionColor", *GREY_MULL))
    ins_n = {k: v for k, v in ins.items() if k not in ("PN", "CV")}     # the normal node must not read the pixel normal
    nrm = custom(m, _fill(COMMON + TAIL_N), 3, **ins_n)
    try:
        m.set_editor_property("tangent_space_normal", False)
        mel.connect_material_property(nrm, "", MP.MP_NORMAL)
    except Exception as e:  # noqa: BLE001
        L.append(f"world-space normal not connected: {e}")
    a = custom(m, _fill(COMMON + TAIL_A), 4, **ins)
    b = custom(m, _fill(COMMON + TAIL_B), 4, **ins)
    mel.connect_material_property(mask(m, a, "rgb"), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(mask(m, a, "a"), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(mask(m, b, "rgb"), "", MP.MP_EMISSIVE_COLOR)
    mel.connect_material_property(mask(m, b, "a"), "", MP.MP_METALLIC)
    mel.connect_material_property(const_scalar(m, 0.7), "", MP.MP_SPECULAR)
    mel.recompile_material(m)
    return m


def const_scalar(m, v):
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -1500, _pos[0] * 20)
    c.set_editor_property("r", float(v))
    _pos[0] += 1
    return c


def build_instances(master):
    made = {}
    for style, s in STYLES.items():
        glass = s["glass"]
        # spandrel (shadow box) close to the glass tone, so floors read as a quiet band, not dark stripes
        spand = s.get("spand", tuple(c * 0.75 + 0.004 for c in glass))
        for rnd, suffix in ((0.0, "Flat"), (1.0, "Round")):
            name = f"MI_Sky_{style}_{suffix}"
            made[(style, suffix)] = new_mic(
                name, master,
                {"Round": rnd, "PanelTilt": 0.25 if rnd else 1.0, "PanelW": s["pw"], "FloorH": 380.0, "MullW": 5.0, "TransW": 6.0,
                 "SizeX": 0.0, "SizeY": 0.0, "SizeZ": 0.0, "SpandH": s.get("spandh", 70.0), "LitDens": 0.11, "NightGlow": NIGHT, "GlassRough": 0.04, "GlassMetal": s.get("metal", 0.45),
                 "SpandRough": s.get("spand_rough", 0.3), "SpandMetal": s.get("spand_metal", 0.2),
                 "Refl": s.get("refl", 0.20), "SkyGain": s.get("gain", 1.1), "SkySat": s.get("sat", 0.8),
                 "LitWindows": 0.6, "BlindFrac": 0.10, "SkyTint": s.get("tn", 0.3)},
                {"GlassTint": glass, "SpandColor": spand, "MullionColor": s["mull"], "RoofColor": ROOF})
    return made


# ------------------------------------------------------------------ swatch towers (the only actors this job makes)
CUBE, CYL = "/Engine/BasicShapes/Cube", "/Engine/BasicShapes/Cylinder"
G = -3800.0
FLOOR = 380.0


def piece(path, label, x, y, z0, z1, sx, sy, mat, yaw=0.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(path), unreal.Vector(x, y, (z0 + z1) / 2),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, (z1 - z0) / 100.0))
    a.set_actor_label(PREFIX + label)
    a.set_folder_path("Bay/SkylineDetail")
    a.static_mesh_component.set_material(0, mat)
    return a


def swatches(insts):
    n = 0
    storeys = 30
    for i, style in enumerate(STYLES):
        # one box, one cylinder and one twisted stack per style, in rows at y 30000 .. 38000
        y_box, y_cyl = 30000.0 + i * 2000.0, 30000.0 + i * 2000.0
        z1 = G + storeys * FLOOR
        piece(CUBE, f"{style}_box", -60000.0, y_box, G - 600, z1, 1600.0, 1600.0, insts[(style, "Flat")])
        piece(CYL, f"{style}_round", -63000.0, y_cyl, G - 600, z1, 1600.0, 1600.0, insts[(style, "Round")])
        # twisted stack: 30 floors = 10 pieces of 3 floors, each turned 6 degrees more and 2.5 percent narrower
        y_tw = 30000.0 + i * 2000.0
        zb = G - 600
        for k in range(10):
            top = G + (k + 1) * 3 * FLOOR
            s = 1600.0 * (1.0 - 0.025 * k)
            piece(CUBE, f"{style}_twist{k}", -66000.0, y_tw, zb, top, s, s, insts[(style, "Flat")], yaw=6.0 * k)
            zb = G + (k + 1) * 3 * FLOOR
        n += 3
    L.append(f"swatches: {n} towers (box, cylinder, twisted stack per style), {len(ea.get_all_level_actors())} actors in level")


def run():
    gone = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(PREFIX):
            ea.destroy_actor(a)
            gone += 1
    L.append(f"destroyed {gone} old skyx_ actors")
    master = build_master()
    insts = build_instances(master)
    L.append(f"materials: M_Sky_CurtainWall + {len(insts)} instances in {OUT}")
    swatches(insts)


try:
    run()
except Exception as e:  # noqa: BLE001
    L.append(f"FAILED: {e} {traceback.format_exc()[-1500:]}")
unreal.log("SKYGLASS " + " | ".join(L))
try:
    with open(_LOG, "w", encoding="utf-8") as _f:
        _f.write(chr(10).join(L))
except Exception:  # noqa: BLE001
    pass
