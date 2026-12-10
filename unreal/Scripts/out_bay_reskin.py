"""Job out_bay_reskin: photoreal glass on the old waterfront skyline towers (bay_b<digits>_*).

Ryan: "there's still a lot of work to be done ... details are good in some places and absolute dog shit in other
places. All you gotta do is look around."  (Outdoor quality pass, Dec 9; whites, greys, black metal and glass.)

The old towers (tower_city_bay.py) use M_Bay_Facade instances: stretched repeating window textures, lit windows
that read as flat tan squares in daylight, smeared glass on round parts, and brick / salmon masonry boxes.
This script only changes MATERIALS on those actors. It spawns nothing, moves nothing, edits no old material asset.

What it does
- Finds every actor labelled bay_b<digits>_* in any Bay folder except Bay/City (city_grid removes that one).
- Glass / facade slots get job 12's world-aligned curtain wall instance /Game/Bay/SkylineDetail/MI_Sky_<Style>_<Flat|Round>.
  Style is picked per building number from a hash: Silver 35%, BlueGrey 25%, Dark 20%, Bronze 20%. All parts of one
  building (also its twin tower / sub parts, number mod 1000) share the style. Cylinders use _Round.
- (superseded by the fix round below) Masonry slots; stone / concrete / roof / cap / tank / copper slots ->
  MI_Reskx_PanelWhite / MI_Reskx_PanelGrey / MI_Reskx_RoofGrey (made here, folder /Game/Bay/ReskinDetail, parent
  M_Reskx_Panel). Cones and spheres are not supported by the curtain wall mapping, so they get a plain panel.
  Black trim, steel and the helipad paint are already neutral and are kept.
- Every original (actor label, component, slot, old material path) is saved in out_bay_reskin_restore.json (first run
  wins). To revert, run with the environment variable OUT_BAY_RESKIN_REVERT=1.
- Log: out_bay_reskin.txt next to this script. Saves nothing.

Fix round 1 (shots from the editor):
- Masonry slots (stone, concrete, brick, warm grids and the old spandrel use) now get a real facade from
  M_Reskx_Facade: punched windows with reveals and a dark frame on the same 380 cm floor logic, stone / precast panels with
  joints (150 cm x half floor) or running-bond brick (7.5 cm courses, mortar), base tones (see round 3), glass with a
  fake sky reflection, and per-window variation cut to a few percent. Instances MI_Reskx_<Stone|StoneWhite|Concrete|Brick|
  BrickGrey>_<Flat|Round>. Non-facade parts (caps, rings, bands, fins, plant, tanks, helipad, spires, feet) stay plain panels.
- Glass: MI_Reskx_<Style>_<Flat|Round> are child instances of job 12's MI_Sky_* with thicker, lighter mullions and transoms
  (readable at 300-800 m), a third of the panel tilt, far fewer blinds, and a lighter Dark glass. The per-panel TONE
  variation is hard-coded in M_Sky_CurtainWall (about 5 percent), so it can only be cut there.
- Steel and trim are no longer near-black metal: MI_Reskx_Steel / MI_Reskx_Trim (lighter, partly metallic). Panels lighter.
- Each building's `_base` piece gets MI_Reskx_Lobby: one tall floor of glazing, very dark mullions, lit interior (night).

Fix round 3 (masonry still read as a cartoon: paper-white flat walls, tiny black windows, stark lobby, grey podiums):
- M_Reskx_Facade walls are lit by the engine: the AmbFill emissive drops from 0.30 to 0.04 (lobby 0.03). Base colours are
  mid-tone and warm (stone 0.40 / 0.45, concrete 0.35, brick (0.22, 0.12, 0.08)), roughness 0.74-0.85, Specular 0.5.
- Large-scale tone: smooth noise over each face (about 10 percent), per-floor tone and a darker slab-edge line (FloorBand),
  per-panel tone (PanelVar 0.12 = +/-6 percent), weathering (Weather) streaking down from the sill ends and the roof edge, and
  grime at the foot. A lighter projecting stone sill under each window.
- Windows are 56-62 percent of the bay and 56-58 percent of the floor, with a 7 cm dark frame, a shaded reveal on the head
  and one jamb, a centre mullion on wide openings, dark blue-grey glass (never below about 0.02) with a soft sky
  reflection brighter toward the top, and blinds / curtains on about 30 percent of panes at a hashed height. Warm lit
  rooms only when NightGlow is above its daytime floor of 0.02.
- Lobby (`_base`): a dark storefront. Full-height glazing in 2.4 m bays, dark bronze mullions, a door-head transom, a low
  warm interior glow by day (LobbyGlow), and a stone sill and fascia in the building's own wall tone
  (MI_Reskx_Lobby_<stem>; MI_Reskx_Lobby for buildings without a masonry wall).
- Podiums: "pod" in NOT_WALL matched "podium", so every podium was a plain grey / white panel box. Podiums now get
  MI_Reskx_<stem>_Podium: the same wall with larger commercial windows on 4.5 m floors.
- Facade / lobby / podium instances clear their old overrides before the new values are set.

Needs job 12 (out_skyline_glass) run first so the MI_Sky_* instances exist.
Run:  py "Scripts/out_bay_reskin.py"
"""
import json
import os
import re
import traceback

import unreal

PREFIX = "reskx_"
FOLDER = "Bay/ReskinDetail"
OUT = "/Game/Bay/ReskinDetail"
SKY = "/Game/Bay/SkylineDetail"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "out_bay_reskin.txt")
RESTORE = os.path.join(HERE, "out_bay_reskin_restore.json")
RX = re.compile(r"^bay_b(\d+)_")
L = []

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

STYLES = [("Silver", 35), ("BlueGrey", 25), ("Dark", 20), ("Bronze", 20)]

# old material asset name (lower case, MI_Bay_ prefix removed) -> role
GLASS = {"glassblue", "glassgreen", "glassbronze", "glassgray", "darkglass", "glassnavy", "glassteal", "glasssilver",
         "glassrose", "glasssteel", "ribbonwhite", "ribbonblue", "ribbondark", "gridgray"}
# masonry slot -> facade instance name stem (punched windows / panel joints / brick)
MASONRY = {"brick": "Brick", "brickgray": "BrickGrey", "stone": "Stone", "stonewhite": "StoneWhite",
           "concretewhite": "StoneWhite", "concrete": "Concrete", "gridstone": "Stone", "gridwarm": "Stone",
           "gridcream": "StoneWhite", "gridred": "Concrete"}
GREY = {"roofplant", "copperroof", "housec"}
KEEP = {"helipad", "boatwhite"}
METAL = {"steel": "MI_Reskx_Steel", "trim": "MI_Reskx_Trim"}
# parts that are trim, not a wall: they get a plain panel, never a window grid
NOT_WALL = ("cap", "ring", "band", "fin", "plant", "screen", "tank", "heli", "mast", "spire", "lantern", "roof", "dome",
            "foot", "pod", "ball", "bridge")


def role_of(path):
    n = path.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()
    for pre in ("mi_bay_", "m_bay_"):
        if n.startswith(pre):
            n = n[len(pre):]
    if n in GLASS:
        return "glass"
    if n in MASONRY:
        return "masonry:" + MASONRY[n]
    if n in METAL:
        return "metal:" + METAL[n]
    if n in GREY:
        return "grey"
    if n in KEEP:
        return "keep"
    return None


def style_of(num):
    h = ((num % 1000) * 2654435761) & 0xFFFFFFFF
    h = (h ^ (h >> 15)) % 100
    acc = 0
    for name, pct in STYLES:
        acc += pct
        if h < acc:
            return name
    return STYLES[-1][0]


def vparam(m, name, rgb, x, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return e


def sparam(m, name, v, x, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property("parameter_name", name)
    e.set_editor_property("default_value", float(v))
    return e


def build_panel_materials():
    unreal.EditorAssetLibrary.make_directory(OUT)
    mp = f"{OUT}/M_Reskx_Panel"
    m = unreal.load_asset(mp) or tools.create_asset("M_Reskx_Panel", OUT, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    mel.connect_material_property(vparam(m, "Tint", (0.5, 0.5, 0.5), -500, 0), "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(sparam(m, "Rough", 0.5, -500, 150), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(sparam(m, "Metal", 0.0, -500, 250), "", unreal.MaterialProperty.MP_METALLIC)
    mel.recompile_material(m)
    out = {}
    # mid-tone stone / concrete (linear values), matte, so caps and cornices match the facade walls
    for name, rgb, rough, metal in (("MI_Reskx_PanelWhite", (0.46, 0.44, 0.41), 0.75, 0.0),
                                    ("MI_Reskx_PanelGrey", (0.32, 0.32, 0.31), 0.65, 0.0),
                                    ("MI_Reskx_RoofGrey", (0.30, 0.305, 0.31), 0.85, 0.0),
                                    ("MI_Reskx_Steel", (0.52, 0.53, 0.55), 0.38, 0.55),
                                    ("MI_Reskx_Trim", (0.24, 0.24, 0.25), 0.45, 0.25)):
        mi = unreal.load_asset(f"{OUT}/{name}") or tools.create_asset(name, OUT, unreal.MaterialInstanceConstant,
                                                                      unreal.MaterialInstanceConstantFactoryNew())
        mi.set_editor_property("parent", m)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "Rough", rough)
        mel.set_material_instance_scalar_parameter_value(mi, "Metal", metal)
        mel.update_material_instance(mi)
        out[name] = mi
    return out


def _night():
    import math
    try:
        for a in ea.get_all_level_actors():
            if a.get_class().get_name() == "DirectionalLight":
                f = unreal.MathLibrary.conv_rotator_to_vector(a.get_actor_rotation())
                elev = math.degrees(math.asin(max(-1.0, min(1.0, -f.z))))
                t = max(0.0, min(1.0, (6.0 - elev) / 10.0))
                return max(0.02, t * t * (3 - 2 * t))
    except Exception:  # noqa: BLE001
        pass
    return 0.02


def cvec(m, r, g, b, x, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, x, y)
    e.set_editor_property("constant", unreal.LinearColor(r, g, b, 1.0))
    return e


def custom(m, code, out_n, ins, y):
    e = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -200, y)
    e.set_editor_property("code", code)
    e.set_editor_property("output_type", {3: unreal.CustomMaterialOutputType.CMOT_FLOAT3,
                                          4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}[out_n])
    lst = []
    for k in ins:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", k)
        lst.append(ci)
    e.set_editor_property("inputs", lst)
    for k, v in ins.items():
        if not mel.connect_material_expressions(v, "", e, k):
            L.append(f"facade custom node: input {k} did not connect")
    return e


def mask(m, src, chans):
    e = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, 0, 0)
    for k in "rgba":
        e.set_editor_property(k, k in chans)
    mel.connect_material_expressions(src, "", e, "")
    return e


FAC_COMMON = """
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
float zb = OP.z - SZ * 0.5;
float zref = (zb < -3850.0) ? -3800.0 : zb;
float zz = WP.z - zref;
float2 bk = floor(OP.xy / 40.0);
float bh1 = frac(sin(dot(bk, float2(12.9898, 78.233))) * 43758.5453);
float lob = LobbyMode;
float faceX = step(abs(nl.y), abs(nl.x));
float sgn = lerp(nl.y, nl.x, faceX);
float W = lerp(SX, SY, faceX);
float tc = lerp(lx, ly, faceX) + W * 0.5;
float fid = faceX * 2.0 + step(0.0, sgn);
float Cc = 3.1415927 * SX;
float tcR = (atan2(ly, lx) / 6.2831853 + 0.5) * Cc;
tc = lerp(tc, tcR, RoundK);
W = lerp(W, Cc, RoundK);
fid = lerp(fid, 4.0, RoundK);
float BWd = BayW * lerp(lerp(0.92, 1.12, bh1), 1.0, lob);
float nb = max(1.0, floor(W / BWd + 0.5));
float bw = W / nb;
float bi = clamp(floor(tc / bw), 0.0, nb - 1.0);
float tf = tc - bi * bw;
float FH = FloorH;
float fl = floor(zz / FH);
float zf = zz - fl * FH;
float dist = length(WP.xyz - CP.xyz);
float fp = max(dist * 0.0016, 0.25);
float vary = 1.0 - saturate((dist - 3000.0) / 22000.0);
float roofk = saturate((abs(nl.z) - 0.6) * 8.0);
float hg = frac(sin(dot(float2(bi + fid * 5.0, fl), float2(12.9898, 78.233))) * 43758.5453);
float hl = frac(sin(dot(float2(bi * 2.1 + fid * 3.0 + 7.0, fl * 1.7 + 2.0), float2(12.9898, 78.233))) * 43758.5453);
// ---- punched window: centred in the bay, sill at SillFrac of the floor
float ww = bw * WinFrac;
float sill = FH * SillFrac;
float wh = FH * WinHFrac;
float ux = tf - (bw - ww) * 0.5;
float uz = zf - sill;
float dL = ux;
float dR = ww - ux;
float dB = uz;
float dT = wh - uz;
float edge = min(min(dL, dR), min(dB, dT));
float inW = saturate(edge / fp + 0.5);
float fadeW = saturate((fp - 0.25 * ww) / (0.6 * ww));
// reveal: the shaded wall return inside the opening, on the head and one jamb (reads as depth)
float revT = lerp(14.0, 6.0, lob);
float revS = 11.0 * (1.0 - lob);
float edge2 = min(min(dL - revS, dR), min(dB, dT - revT));
float inner = inW * saturate(edge2 / fp + 0.5);
float rev = inW - inner;
float gin = saturate((edge2 - FrameW) / fp + 0.5);
float frm = inner * (1.0 - gin);
float glass = inner * gin;
// glazing bars: a centre mullion on wide windows, a door-head transom in the lobby
float mb = saturate((FrameW * 0.45 - abs(ux - ww * 0.5)) / fp + 0.5) * step(160.0, ww) * (1.0 - lob);
float tb = saturate((FrameW * 0.6 - abs(uz - wh * 0.74)) / fp + 0.5) * lob;
float bar = glass * saturate(mb + tb);
frm += bar;
glass -= bar;
float cov = WinFrac * WinHFrac;
inW = lerp(inW, cov, fadeW);
rev = lerp(rev, cov * 0.05 * (1.0 - 0.5 * lob), fadeW);
frm = lerp(frm, cov * 0.12, fadeW);
glass = lerp(glass, cov * 0.83, fadeW);
// blinds / curtains: on some panes, a lighter band from the head down to a hashed height
float pv = saturate(uz / max(wh, 1.0));
float hB = frac(sin(dot(float2(bi * 1.3 + fid * 11.0 + 3.0, fl * 2.3 + 5.0), float2(12.9898, 78.233))) * 43758.5453);
float hD = frac(hB * 17.17 + 0.31);
float drop = lerp(0.12, 0.85, hD);
float bl = step(hB, BlindFrac) * (1.0 - lob) * saturate(((pv - (1.0 - drop)) * wh) / fp + 0.5);
bl = lerp(bl, BlindFrac * 0.45 * (1.0 - lob), fadeW);
float3 blindC = lerp(float3(0.17, 0.165, 0.15), float3(0.20, 0.15, 0.11), step(0.6, hD)) * (0.85 + 0.3 * hg);
// ---- stone / precast panels with joints: PanelWd wide, half a floor high
float PH = FH * 0.5;
float dj = abs(frac(tc / PanelWd + 0.5) - 0.5) * PanelWd;
float dh = abs(frac(zf / PH + 0.5) - 0.5) * PH;
float cj = saturate((0.8 - dj) / fp + 0.5);
float ch = saturate((0.8 - dh) / fp + 0.5);
float joint = cj + ch - cj * ch;
float fadeJ = saturate((fp - 12.0) / 40.0);
joint = lerp(joint, 1.6 / PanelWd + 1.6 / PH, fadeJ);
float hs = frac(sin(dot(float2(floor(tc / PanelWd) + fid * 3.1, floor(zz / PH)), float2(12.9898, 78.233))) * 43758.5453);
float3 stoneC = BaseCol.rgb * (1.0 + (hs - 0.5) * PanelVar * vary);
stoneC = lerp(stoneC, JointCol.rgb, joint * 0.7);
// ---- running-bond brick, 7.5 cm courses, 22 cm bricks
float vr = zz / 7.5;
float row = floor(vr);
float dm = min(frac(vr), 1.0 - frac(vr)) * 7.5;
float ub = tc / 22.0 + 0.5 * fmod(row, 2.0);
float dmu = min(frac(ub), 1.0 - frac(ub)) * 22.0;
float mh = saturate((0.5 - dm) / fp + 0.5);
float mv = saturate((0.5 - dmu) / fp + 0.5);
float mortar = mh + mv - mh * mv;
float fadeB = saturate((fp - 2.0) / 4.0);
mortar = lerp(mortar, 1.0 / 7.5 + 1.0 / 22.0, fadeB);
float hbr = frac(sin(dot(float2(floor(ub) + fid * 7.0, row), float2(12.9898, 78.233))) * 43758.5453);
float3 brickC = BaseCol.rgb * (1.0 + (hbr - 0.5) * 0.20 * vary * (1.0 - fadeB));
brickC = lerp(brickC, JointCol.rgb, mortar * 0.8);
float3 wall = lerp(stoneC, brickC, BrickMode);
// projecting stone sill under each window: a lighter strip
float sillB = saturate((5.0 - abs(zf - (sill - 4.0))) / fp + 0.5) * saturate((ww * 0.5 + 8.0 - abs(tf - bw * 0.5)) / fp + 0.5);
sillB *= (1.0 - fadeW) * (1.0 - lob);
wall = lerp(wall, BaseCol.rgb * 1.15, sillB * 0.6);
// ---- large-scale tone: smooth value noise over the face (cells about 4 m x 6 m), kept at every distance
float2 q = float2(tc / 420.0 + fid * 13.7 + bh1 * 31.0, zz / 640.0);
float2 qi = floor(q);
float2 qf = frac(q);
qf = qf * qf * (3.0 - 2.0 * qf);
float n00 = frac(sin(dot(qi, float2(12.9898, 78.233))) * 43758.5453);
float n10 = frac(sin(dot(qi + float2(1.0, 0.0), float2(12.9898, 78.233))) * 43758.5453);
float n01 = frac(sin(dot(qi + float2(0.0, 1.0), float2(12.9898, 78.233))) * 43758.5453);
float n11 = frac(sin(dot(qi + float2(1.0, 1.0), float2(12.9898, 78.233))) * 43758.5453);
float nM = lerp(lerp(n00, n10, qf.x), lerp(n01, n11, qf.x), qf.y);
// per-floor bands: each floor a slightly different tone, and a darker slab-edge line at each floor level
float hf = frac(sin(dot(float2(fl, bh1 * 57.0 + fid), float2(12.9898, 78.233))) * 43758.5453);
float slab = saturate((28.0 - zf) / fp + 0.5);
slab = lerp(slab, 28.0 / FH, saturate((fp - 10.0) / 30.0));
float tone = (1.0 + (nM - 0.5) * 0.10) * (1.0 + (hf - 0.5) * FloorBand * 0.6) * (1.0 - FloorBand * slab);
// ---- weathering: dirt washed down from each sill (strongest under the sill ends), from the roof edge, grime at the foot
float wx = abs(tf - bw * 0.5) - ww * 0.5;
float dsill = (zf < sill) ? (sill - zf) : ((zf > sill + wh) ? (sill + FH - zf) : 10000.0);
float hw = frac(sin(dot(float2(bi + fid * 5.0, fl), float2(39.346, 11.135))) * 43758.5453);
float corner = saturate(1.0 - abs(wx + 4.0) / 22.0);
float underW = saturate(-wx / fp + 0.5);
float sstreak = (corner * 0.8 + underW * 0.3) * exp(-dsill / lerp(60.0, 170.0, hw)) * (0.5 + hw);
sstreak = lerp(sstreak, 0.10, saturate((fp - 15.0) / 40.0)) * (1.0 - 0.7 * lob);
float topZ = OP.z + SZ * 0.5;
float dTop = max(topZ - WP.z, 0.0);
float sxx = tc / 55.0 + fid * 9.1 + bh1 * 17.0;
float si = floor(sxx);
float sff = frac(sxx);
sff = sff * sff * (3.0 - 2.0 * sff);
float rr0 = frac(sin(si * 12.9898 + 4.1) * 43758.5453);
float rr1 = frac(sin((si + 1.0) * 12.9898 + 4.1) * 43758.5453);
float rn = lerp(rr0, rr1, sff);
float rstreak = saturate(rn * 1.4 - 0.25) * exp(-dTop / lerp(150.0, 900.0, rn));
rstreak = lerp(rstreak, 0.25 * exp(-dTop / 500.0), saturate((fp - 20.0) / 50.0)) * (1.0 - 0.5 * lob);
float gstreak = exp(-max(zz, 0.0) / 500.0) * 0.5;
float dirt = saturate(sstreak * 0.6 + rstreak + gstreak * 0.6) * Weather * (1.0 - roofk);
wall = wall * (1.0 - 0.45 * dirt) * tone;
float gk = 1.0 - roofk;
"""

FAC_A = """
float3 glassC = GlassCol.rgb * (1.0 + (hg - 0.5) * 0.12 * vary);
glassC = lerp(glassC, blindC, bl);
float3 col = wall * (1.0 - inW) + wall * 0.55 * rev + FrameCol.rgb * frm + glassC * glass;
col = lerp(col, RoofC.rgb, roofk);
float wr = saturate(WallRough + joint * 0.06 + dirt * 0.05);
float rough = wr * (1.0 - inW + rev) + 0.40 * frm + 0.05 * glass;
rough = lerp(rough, 0.9, roofk);
return float4(col, rough);
"""

FAC_B = """
float3 I = -normalize(CV.xyz);
float3 Rv = I - 2.0 * dot(I, PN.xyz) * PN.xyz;
float up = saturate(Rv.z);
float3 skyc = lerp(float3(0.50, 0.62, 0.76), float3(0.10, 0.22, 0.50), pow(up, 0.55));
skyc = lerp(float3(0.06, 0.08, 0.10), skyc, saturate(Rv.z * 6.0 + 0.5));
float skyL = dot(skyc, float3(0.30, 0.59, 0.11));
skyc = lerp(float3(skyL, skyL, skyL), skyc, 0.6);
float ndv = saturate(dot(PN.xyz, normalize(CV.xyz)));
float fr = 0.22 + 0.78 * pow(1.0 - ndv, 3.5);
// glass: a soft sky reflection, brighter toward the top of each pane, capped; plus a tiny floor so it is never pure black
float g2 = glass * gk;
float3 gem = skyc * fr * GlassGain * g2 * lerp(0.30, 1.0, pv) * 0.22;
gem = min(gem, float3(0.08, 0.08, 0.08));
gem += GlassCol.rgb * 0.25 * g2;
// walls: only a small lift; the sun and skylight do the shading
float3 wfill = (wall * (1.0 - inW) + wall * 0.55 * rev + FrameCol.rgb * frm) * AmbFill * gk + RoofC.rgb * AmbFill * roofk;
// lit rooms: a few warm windows, only once NightGlow is above its daytime floor (0.02)
float nk = saturate((NightGlow - 0.02) / 0.4);
float3 warmC = float3(1.0, 0.70, 0.42);
float lit = step(1.0 - LitDens, hl) * (1.0 - lob);
float3 warm = warmC * (0.45 + 0.55 * pv) * (0.7 + 0.6 * hg) * LitWin * nk * lit * g2 * lerp(1.0, 1.4, bl);
// lobby: a warm, low interior glow even in daylight (lit ceiling toward the top), brighter at night
float3 lobbyI = warmC * (0.35 + 0.65 * pv * pv) * (0.85 + 0.3 * hg) * g2 * lob * (LobbyGlow + LitWin * nk * 0.6);
return float4(gem + wfill + warm + lobbyI, frm * 0.5 * gk);
"""


def build_facade_master():
    m = unreal.load_asset(f"{OUT}/M_Reskx_Facade") or tools.create_asset("M_Reskx_Facade", OUT, unreal.Material,
                                                                         unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    mc = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)  # noqa: E731
    wp = mc(unreal.MaterialExpressionWorldPosition, -1500, 0)
    nv = mc(unreal.MaterialExpressionVertexNormalWS, -1500, 100)
    pn = mc(unreal.MaterialExpressionPixelNormalWS, -1500, 200)
    cv = mc(unreal.MaterialExpressionCameraVectorWS, -1500, 300)
    cp = mc(unreal.MaterialExpressionCameraPositionWS, -1500, 400)
    op = mc(unreal.MaterialExpressionObjectPositionWS, -1500, 500)

    def axis(x, y, z, yy):
        e = mc(unreal.MaterialExpressionTransform, -1300, yy)
        e.set_editor_property("transform_source_type", unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL)
        e.set_editor_property("transform_type", unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
        mel.connect_material_expressions(cvec(m, x, y, z, -1450, yy), "", e, "")
        return e
    ins = dict(WP=wp, NV=nv, PN=pn, CV=cv, CP=cp, OP=op, TX=axis(1, 0, 0, 600), TY=axis(0, 1, 0, 700), TZ=axis(0, 0, 1, 800))
    y = 900
    for nm, dv in FAC_SCALARS + (("NightGlow", _night()),):
        y += 60
        key = {"LitWindows": "LitWin"}.get(nm, nm)
        ins[key] = sparam(m, nm, dv, -1100, y)
    for nm, rgb in FAC_VECTORS:
        y += 60
        key = {"BaseColor": "BaseCol", "JointColor": "JointCol", "GlassColor": "GlassCol", "FrameColor": "FrameCol",
               "RoofColor": "RoofC"}[nm]
        ins[key] = vparam(m, nm, rgb, -900, y)
    a = custom(m, FAC_COMMON + FAC_A, 4, ins, 0)
    b = custom(m, FAC_COMMON + FAC_B, 4, ins, 300)
    mel.connect_material_property(mask(m, a, "rgb"), "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(mask(m, a, "a"), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(mask(m, b, "rgb"), "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(mask(m, b, "a"), "", unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(sparam(m, "Specular", 0.5, -500, 600), "", unreal.MaterialProperty.MP_SPECULAR)
    mel.recompile_material(m)
    return m


# master defaults (the instances below override most of them)
FAC_SCALARS = (("RoundK", 0.0), ("SizeX", 0.0), ("SizeY", 0.0), ("SizeZ", 0.0), ("BayW", 450.0), ("FloorH", 380.0),
               ("WinFrac", 0.60), ("WinHFrac", 0.58), ("SillFrac", 0.20), ("FrameW", 7.0), ("PanelWd", 150.0),
               ("BrickMode", 0.0), ("WallRough", 0.78), ("GlassGain", 0.9), ("AmbFill", 0.04), ("LitWindows", 0.6),
               ("LitDens", 0.10), ("BlindFrac", 0.30), ("Weather", 0.45), ("FloorBand", 0.06), ("PanelVar", 0.12),
               ("LobbyMode", 0.0), ("LobbyGlow", 0.0))
FAC_VECTORS = (("BaseColor", (0.38, 0.36, 0.33)), ("JointColor", (0.24, 0.23, 0.22)), ("GlassColor", (0.028, 0.036, 0.046)),
               ("FrameColor", (0.10, 0.10, 0.105)), ("RoofColor", (0.30, 0.305, 0.31)))


def new_mic(name, parent, scalars, vectors, clear=False):
    mi = unreal.load_asset(f"{OUT}/{name}") or tools.create_asset(name, OUT, unreal.MaterialInstanceConstant,
                                                                  unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    if clear and hasattr(mel, "clear_all_material_instance_parameters"):
        mel.clear_all_material_instance_parameters(mi)    # drop overrides left by earlier rounds
    for k, v in scalars.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    for k, v in vectors.items():
        mel.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
    mel.update_material_instance(mi)
    return mi


FACADES = {   # name stem: (base colour linear, joint / mortar colour, brick mode, roughness, window fraction w, h)
    "Stone": ((0.40, 0.37, 0.33), (0.25, 0.24, 0.22), 0.0, 0.78, 0.58, 0.58),
    "StoneWhite": ((0.45, 0.43, 0.40), (0.29, 0.28, 0.26), 0.0, 0.74, 0.60, 0.58),
    "Concrete": ((0.35, 0.34, 0.32), (0.22, 0.22, 0.21), 0.0, 0.85, 0.62, 0.56),
    "Brick": ((0.22, 0.12, 0.08), (0.34, 0.32, 0.29), 1.0, 0.85, 0.56, 0.57),
    "BrickGrey": ((0.25, 0.23, 0.21), (0.36, 0.35, 0.33), 1.0, 0.85, 0.56, 0.57),
}
# lobby sill / fascia stone per building wall stem (brick buildings get a warm precast stone)
LOBBY_STONE = {
    "Stone": ((0.40, 0.37, 0.33), (0.25, 0.24, 0.22)),
    "StoneWhite": ((0.45, 0.43, 0.40), (0.29, 0.28, 0.26)),
    "Concrete": ((0.35, 0.34, 0.32), (0.22, 0.22, 0.21)),
    "Brick": ((0.31, 0.27, 0.23), (0.21, 0.19, 0.17)),
    "BrickGrey": ((0.33, 0.31, 0.29), (0.22, 0.21, 0.20)),
}
LOBBY = dict(BayW=240.0, FloorH=560.0, WinFrac=1.0, WinHFrac=0.68, SillFrac=0.09, FrameW=5.0, PanelWd=120.0, BrickMode=0.0,
             WallRough=0.72, GlassGain=0.9, AmbFill=0.03, LitDens=1.0, LitWindows=1.0, BlindFrac=0.0, Weather=0.30,
             LobbyMode=1.0, LobbyGlow=0.06, RoundK=0.0)
LOBBY_V = dict(GlassColor=(0.024, 0.029, 0.035), FrameColor=(0.055, 0.047, 0.038))   # dark bronze mullions
PODIUM = dict(BayW=420.0, FloorH=450.0, WinFrac=0.64, WinHFrac=0.60, SillFrac=0.16, BlindFrac=0.22, LitDens=0.15, RoundK=0.0)
GLASS_FIX = {   # style: mullion colour (lighter/contrasting) and extras for the child instance
    "BlueGrey": dict(mull=(0.30, 0.31, 0.33)),
    "Silver": dict(mull=(0.62, 0.63, 0.65)),
    "Bronze": dict(mull=(0.26, 0.21, 0.16)),
    "Dark": dict(mull=(0.20, 0.20, 0.21), glass=(0.035, 0.040, 0.048), gain=0.95, refl=0.16),
}


def build_instances(sky):
    fm = build_facade_master()
    out = {}
    night = _night()
    for stem, (base, joint, brick, rough, wf, hf) in FACADES.items():
        common = {"BrickMode": brick, "WallRough": rough, "AmbFill": 0.04, "NightGlow": night}
        for sh, rnd in (("Flat", 0.0), ("Round", 1.0)):
            out[(stem, sh)] = new_mic(f"MI_Reskx_{stem}_{sh}", fm,
                                      dict(common, RoundK=rnd, WinFrac=wf, WinHFrac=hf),
                                      {"BaseColor": base, "JointColor": joint}, clear=True)
        # podium: the same wall with larger, taller commercial windows on 4.5 m floors
        out[("Podium", stem)] = new_mic(f"MI_Reskx_{stem}_Podium", fm, dict(common, **PODIUM),
                                        {"BaseColor": base, "JointColor": joint}, clear=True)
        lb, lj = LOBBY_STONE[stem]
        out[("Lobby", stem)] = new_mic(f"MI_Reskx_Lobby_{stem}", fm, dict(LOBBY, NightGlow=night),
                                       dict(LOBBY_V, BaseColor=lb, JointColor=lj), clear=True)
    for st, fx in GLASS_FIX.items():
        for sh in ("Flat", "Round"):
            parent = sky[(st, sh)]
            sc = {"MullW": 9.0, "TransW": 10.0, "BlindFrac": 0.03, "PanelTilt": 0.33 if sh == "Flat" else 0.1, "NightGlow": night}
            vc = {"MullionColor": fx["mull"]}
            if "glass" in fx:
                vc["GlassTint"] = fx["glass"]
                sc["SkyGain"] = fx["gain"]
                sc["Refl"] = fx["refl"]
            out[(st, sh)] = new_mic(f"MI_Reskx_{st}_{sh}", parent, sc, vc)
    # lobby for buildings with no masonry wall (glass towers): dark storefront, bronze mullions every 2.4 m, stone fascia
    out["Lobby"] = new_mic("MI_Reskx_Lobby", fm, dict(LOBBY, NightGlow=night),
                           dict(LOBBY_V, BaseColor=(0.36, 0.345, 0.32), JointColor=(0.24, 0.235, 0.22)), clear=True)
    return out


def comps_of(a):
    try:
        return list(a.get_components_by_class(unreal.StaticMeshComponent))
    except Exception:  # noqa: BLE001
        c = getattr(a, "static_mesh_component", None)
        return [c] if c else []


def slot_count(c):
    n = 0
    try:
        n = c.get_num_materials()
    except Exception:  # noqa: BLE001
        pass
    if not n:
        try:
            n = len(c.static_mesh.static_materials)
        except Exception:  # noqa: BLE001
            n = 0
    return n


def revert():
    data = json.load(open(RESTORE))
    by = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    n = 0
    for e in data["entries"]:
        a = by.get(e["actor"])
        if not a:
            continue
        for c in comps_of(a):
            if c.get_name() == e["comp"]:
                old = unreal.load_asset(e["material"]) if e["material"] else None
                c.set_material(e["slot"], old)
                n += 1
    L.append(f"reverted {n} slots")


def main():
    if os.environ.get("OUT_BAY_RESKIN_REVERT") == "1":
        revert()
        return
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(PREFIX):
            ea.destroy_actor(a)
            gone += 1
    L.append(f"destroyed {gone} old {PREFIX} actors")

    sky = {}
    for st in ("BlueGrey", "Silver", "Bronze", "Dark"):
        for sh in ("Flat", "Round"):
            mi = unreal.load_asset(f"{SKY}/MI_Sky_{st}_{sh}")
            if not mi:
                raise RuntimeError(f"missing {SKY}/MI_Sky_{st}_{sh}: run out_skyline_glass.py first")
            sky[(st, sh)] = mi
    panels = build_panel_materials()
    inst = build_instances(sky)
    L.append(f"panel materials: {sorted(panels)}; facade/glass instances: {len(inst)}")

    targets = []
    folders = {}
    for a in ea.get_all_level_actors():
        m = RX.match(a.get_actor_label())
        if not m:
            continue
        fp = str(a.get_folder_path())
        if fp == "Bay/City" or fp.startswith("Bay/City/"):
            continue
        targets.append((a, int(m.group(1))))
        folders[fp] = folders.get(fp, 0) + 1
    L.append(f"matching actors: {len(targets)}; by folder: {folders}")

    rest = {"entries": []}
    if os.path.exists(RESTORE):
        rest = json.load(open(RESTORE))
    known = {(e["actor"], e["comp"], e["slot"]) for e in rest["entries"]}
    orig = {(e["actor"], e["comp"], e["slot"]): e["material"] for e in rest["entries"]}

    def src_path(label, c, i):
        """Original material path of a slot (from the restore file if an earlier run reskinned it), else None."""
        old = c.get_material(i)
        op = old.get_path_name() if old else ""
        if op.startswith(SKY) or op.startswith(OUT):
            return orig.get((label, c.get_name(), i))
        return op

    # each building's wall material (podium first, else body / penthouse) sets its lobby's sill and fascia stone
    wall_stem = {}
    for a, num in targets:
        label = a.get_actor_label()
        part = RX.sub("", label).lower()
        if part not in ("podium", "body", "pent"):
            continue
        for c in comps_of(a):
            for i in range(slot_count(c)):
                op = src_path(label, c, i)
                r = role_of(op) if op else None
                if r and r.startswith("masonry:") and (part == "podium" or num not in wall_stem):
                    wall_stem[num] = r.split(":", 1)[1]

    per_style, per_folder, per_role, unknown, round_log, in_use = {}, {}, {}, {}, [], {}
    changed = 0
    for a, num in targets:
        label = a.get_actor_label()
        fp = str(a.get_folder_path())
        style = style_of(num)
        for c in comps_of(a):
            mesh = c.static_mesh
            mname = mesh.get_name() if mesh else ""
            low = mname.lower()
            rnd = "cylinder" in low
            if not mesh:
                continue
            if "cone" in low or "sphere" in low:
                shape = "plain"
            elif rnd:
                shape = "Round"
            elif "cube" in low:
                shape = "Flat"
            else:
                try:
                    e = mesh.get_bounds().box_extent
                    shape = "Round" if abs(e.x - e.y) < 0.03 * max(e.x, e.y) and e.z > e.x * 1.2 else "Flat"
                except Exception:  # noqa: BLE001
                    shape = "Flat"
                round_log.append(f"{label}: mesh {mname} treated as {shape} by bounds")
            if rnd and len(round_log) < 40:
                round_log.append(f"{label}: {mname} -> Round (mesh name)")
            for i in range(slot_count(c)):
                key = (label, c.get_name(), i)
                op = src_path(label, c, i)      # reskinned on an earlier run: classify from the saved original
                if op is None:
                    continue
                in_use[op] = in_use.get(op, 0) + 1
                if key not in known:
                    rest["entries"].append({"actor": label, "comp": c.get_name(), "slot": i, "material": op})
                    known.add(key)
                role = role_of(op) if op else None
                if role is None:
                    unknown[op or "<empty>"] = unknown.get(op or "<empty>", 0) + 1
                    continue
                if role == "keep":
                    continue
                part = RX.sub("", label).lower()
                is_pod = part.startswith("podium")      # "pod" in NOT_WALL is the needle's pods, not podiums
                is_wall = is_pod or not any(w in part for w in NOT_WALL)
                if part == "base" and shape == "Flat":
                    ws = wall_stem.get(num)
                    new, tag = (inst[("Lobby", ws)], "Lobby_" + ws) if ws else (inst["Lobby"], "Lobby")
                elif role == "glass":
                    new = panels["MI_Reskx_PanelGrey"] if shape == "plain" else inst[(style, shape)]
                    tag = style
                elif role.startswith("masonry:"):
                    stem = role.split(":", 1)[1]
                    if shape == "plain" or not is_wall:
                        new = panels["MI_Reskx_PanelWhite" if stem in ("Stone", "StoneWhite") else "MI_Reskx_PanelGrey"]
                        tag = "Panel(" + stem + ")"
                    elif is_pod and shape == "Flat":
                        new, tag = inst[("Podium", stem)], stem + "_Podium"
                    else:
                        new, tag = inst[(stem, shape)], stem
                elif role.startswith("metal:"):
                    new = panels[role.split(":", 1)[1]]
                    tag = role.split(":", 1)[1]
                else:
                    new = panels["MI_Reskx_RoofGrey" if "roof" in op.lower() or "copper" in op.lower() else "MI_Reskx_PanelGrey"]
                    tag = "PanelGrey/RoofGrey"
                c.set_material(i, new)
                changed += 1
                per_style[tag] = per_style.get(tag, 0) + 1
                per_folder[fp] = per_folder.get(fp, 0) + 1
                per_role[role] = per_role.get(role, 0) + 1
    json.dump(rest, open(RESTORE, "w"), indent=1)
    L.append(f"slots changed: {changed}; restore entries: {len(rest['entries'])}")
    L.append(f"per style/material: {per_style}")
    L.append(f"per folder: {per_folder}")
    L.append(f"per role: {per_role}")
    L.append("old materials in use (slot count): " + json.dumps(in_use, indent=1))
    L.append(f"unclassified slots (left as they were): {unknown}")
    L.extend(round_log[:40])


try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR\n" + traceback.format_exc())
with open(LOG, "w") as f:
    f.write("\n".join(L) + "\n")
unreal.log("out_bay_reskin: " + (L[-1] if L else ""))
