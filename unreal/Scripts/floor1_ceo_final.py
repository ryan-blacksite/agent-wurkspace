"""Floor 10 (level Floor1): the final "must look perfect" pass on Ryan's CEO office (2026-12-09). Job: ceo_office_final.

The office is built (floor1_ceo_office.py, _walls, _decor, _wetbar, _floor, _refine, _fire, _lounge_move). This pass
only removes what still reads as CG. The brief, most important first:
1. Floor: the veins read as wavy, glossy squiggles, like water caustics. Real polished grey marble has soft, cloudy
   tonal drifts with a few thin, sharp, mostly straight veins that branch. Keep the per-tile variation and grout.
2. Black marble (desk wall slab, bar tops, island): the gold veins are thick, wiggly squiggles. Real Nero Marquina
   or Portoro has crisp, thin veins in long fractured runs, some branching, with fine hairlines.
3. Sofa and lounge chairs read as smooth grey plastic: give the upholstery a fabric or leather material.
4. Wood wall panels near the door and on the north / east walls: the grain is stretched and blurry.
5. Small touches: a slim rug under the lounge, a couple of books on the desk, nothing floating or clipping.

What it does:
- M_CEO_MarbleFloor, rebuilt in place. Same cool grey, 120 cm tiles and 3 mm grout. The stone is now soft cloud
  (a large drift and a finer mottle) with a few veins. A vein is a thin sheet through the stone: a plane, bent
  gently, so it crosses a tile as a nearly straight line, tapers to nothing at both ends, and meets the shorter
  veins of a second set at a shallow angle (the branches). Each tile is cut from a different patch, turned or
  mirrored, so veins stop at the joints. Roughness 0.12.
- M_CEO_MarbleBlack, rebuilt in place, same black and gold: long thin gold runs, shorter pale-gold branches off
  them, fine hairlines. Because the veins are planes in the stone they carry round the island's edges.
  Taylor's office plinth uses this material too and takes the same change.
- M_CEO_SofaFabric and M_CEO_SofaPillowGold (new): matte woven upholstery with a fine weave, soft sheen and slight
  tone variation. Set as overrides on ceoo_sofa only, on the slots that carry M_CEO_Velvet / M_CEO_VelvetGold
  (Taylor's office and the break room use the same sofa mesh and velvets; they are not changed). The plinth stays.
- M_CEO_LeatherFine (new): black leather, roughness about 0.45 with slight variation and a faint grain. Set as an
  override wherever M_CEO_Leather sits on the CEO chairs (ceoo_chair, ceoo_guest_0/1, ceoo_balc_chair0/1) and the
  desk pad (ceoo_desk). Chrome and other slots are left alone. M_CEO_Leather itself is not changed.
- M_CEO_Cognac, rebuilt in place (only the three CEO bar stools use it): the same tan, as leather with grain.
- M_CEO_WalnutPanel (new): the M_CEO_Walnut textures laid by world position at PANEL_TILE cm a repeat, the size
  they have on the built-in, so the cladding slabs (ceoo_clad_*, engine cubes whose own UVs stretched one repeat
  over a whole wall) show planks at their real width. Set as an override on those slabs only.
- New actors, prefix ceof_, folder Floor1/Rooms/CEO: ceof_rug (a low wool rug under the coffee table and the front
  of the sofa, M_CEO_Rug), ceof_desk_book_0/1 (two scanned books stacked flat on the visitor side of the desk).
  The coffee table and the two things on it are lifted by the rug's thickness so the table stands on the rug.

Nothing is saved: review, then save. Safe to run again (ceof_ actors are destroyed first, materials are rebuilt in
place, overrides and the table height are set to fixed targets).
Run:  py "Scripts/floor1_ceo_final.py"     Log: Scripts/floor1_ceo_final.txt
"""
import math
import os

import unreal

MATS = "/Game/Materials/CEO"
CUBE = "/Engine/BasicShapes/Cube"
FOLDER = "Floor1/Rooms/CEO"
P = "ceof_"

# floor tiles: the same grid as floor1_ceo_floor.py
T = 120.0
ORIGIN = (1050.0 - T / 2, 907.5 - T / 2)
GROUT = 0.15                  # half width, cm
FLOOR = "office_ryan"
FLOOR_ROUGH = 0.12

PANEL_TILE = 100.0            # cm per repeat of the walnut texture: its size on the built-in (UVs in metres)
PANEL_GRAIN_UP = False        # True turns the planks to run floor to ceiling
PANELS = ("ceoo_clad_north", "ceoo_clad_w16", "ceoo_clad_taylor", "ceoo_clad_diag_a", "ceoo_clad_diag_b",
          "ceoo_clad_diag_head")
SOFA = "ceoo_sofa"
LEATHER_ACTORS = ("ceoo_chair", "ceoo_guest_0", "ceoo_guest_1", "ceoo_balc_chair0", "ceoo_balc_chair1", "ceoo_desk")
NOT_UPHOLSTERY = ("leg", "frame", "metal", "wood", "foot", "feet", "chrome", "steel")   # slot names left alone
TABLE, TABLE_RIDERS = "ceoo_coffee_table", ("ceoo_table_vase", "ceoo_table_sphere")
DESK = "ceoo_desk"
RUG_TH = 0.8                  # cm of rug above the floor
BOOK_AT = (20.0, 50.0)        # from the desk centre, as built (desk yaw -90): east toward the guests, south
_MS = "/Game/Fab/Megascans/3D/"
BOOKS = ((_MS + "Blue_Book_vecsfd2qx/Medium/vecsfd2qx_tier_2/StaticMeshes/vecsfd2qx_tier_2", 1.0, 96.0),
         (_MS + "White_Book_vf0pbfyoa/Medium/vf0pbfyoa_tier_2/StaticMeshes/vf0pbfyoa_tier_2", 0.9, 84.0))

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
OUT = unreal.CustomMaterialOutputType
L = []                        # the log
ASSETS = []                   # every asset made or changed
ACTORS = []                   # every actor made or changed


# ------------------------------------------------------------------ material helpers
def material(name):
    """A material under MATS, emptied: rebuilt in place if it exists, made if not. Never saved here."""
    path = f"{MATS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    made = m is None
    if made:
        m = tools.create_asset(name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create {path}")
    m.modify()
    mel.delete_all_material_expressions(m)
    ASSETS.append(f"{path} ({'new' if made else 'rebuilt in place'})")
    return m


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def link(src, dst, pin, out=""):
    if not mel.connect_material_expressions(src, out, dst, pin):
        raise RuntimeError(f"pin '{pin}' on {dst.get_class().get_name()} did not connect")


def to_prop(m, src, prop, out=""):
    if not mel.connect_material_property(src, out, prop):
        raise RuntimeError(f"{m.get_name()}: {prop} did not connect")


def const(m, v, x, y):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=v)


def noise(m, x, y, scale, levels, lo, hi, turb, pos=None):
    n = node(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, output_min=lo, output_max=hi,
             turbulence=turb, quality=2, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
    if pos is not None:
        link(pos, n, "World Position")       # the pin's name; "Position" connects nothing
    return n


def custom(m, code, out, inputs, x, y):
    """A Custom (HLSL) node. inputs: (name, expression) pairs, in order."""
    cu = node(m, unreal.MaterialExpressionCustom, x, y)
    cu.set_editor_property("output_type", out)
    cu.set_editor_property("code", code)
    pins = []
    for name, _ in inputs:
        ci = unreal.CustomInput()
        ci.set_editor_property("input_name", name)
        pins.append(ci)
    cu.set_editor_property("inputs", pins)
    for name, src in inputs:
        link(src, cu, name)
    return cu


def fl(v):
    return f"{float(v):.6f}"


def v3(v):
    return f"float3({fl(v[0])}, {fl(v[1])}, {fl(v[2])})"


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def fill(code, **kw):
    for k, v in kw.items():
        code = code.replace(f"@{k}@", v if isinstance(v, str) else fl(v))
    if "@" in code:
        raise RuntimeError("unfilled shader token: " + code[code.index("@"):][:30])
    return code


# ------------------------------------------------------------------ marble
TILE_HASH = fill("float2 tl = floor((WP.xy - float2(@OX@, @OY@)) / @T@);"
                 "float h1 = frac(sin(dot(tl, float2(12.9898, 78.233))) * 43758.5453);"
                 "float h2 = frac(sin(dot(tl, float2(39.346, 11.135))) * 24634.6345);"
                 "float h3 = frac(sin(dot(tl, float2(73.156, 52.235))) * 13758.2453);", OX=ORIGIN[0], OY=ORIGIN[1], T=T)
# every tile reads its own patch of stone, turned a quarter or mirrored, the way cut tiles are laid
TILE_POS = TILE_HASH + fill("float2 tc = (tl + 0.5) * @T@ + float2(@OX@, @OY@);"
                            "float2 tr = WP.xy - tc;"
                            "if (h3 > 0.5) { tr = float2(-tr.y, tr.x); }"
                            "if (frac(h3 * 2.0) > 0.5) { tr.x = -tr.x; }"
                            "return float3(tc + tr + float2(h1, h2) * 4000.0, WP.z);", OX=ORIGIN[0], OY=ORIGIN[1], T=T)
GROUT_MASK = fill("float2 gf = frac((WP.xy - float2(@OX@, @OY@)) / @T@) * @T@;"
                  "float gd = min(min(gf.x, @T@ - gf.x), min(gf.y, @T@ - gf.y));"
                  "float grout = saturate(1.0 - (gd - @G@) / @G@);", OX=ORIGIN[0], OY=ORIGIN[1], T=T, G=GROUT)

# One set of veins. Each vein is a plane through the stone (normal DIR, one every S cm), bent by two noises (A cm
# of slow bend, B cm of small breaks), so on any face it is a nearly straight line. Only some planes carry a vein (PRES), and along a plane the
# vein comes in runs LEN cm long (SEG of them present) that taper to a point at both ends. Half width W0..W1 cm,
# drawn with an edge one pixel soft; a vein thinner than a pixel fades instead of sparkling.
VEIN = ("{"
        "float lt = (dot(Pos, @DIR@) + @A@ * Warp + @B@ * Kink) / @S@ + @K@ * 0.37;"
        "float lid = floor(lt);"
        "float ha = frac(sin(lid * 12.9898 + @K@ * 78.233) * 43758.5453);"
        "float hb = frac(sin(lid * 39.346 + @K@ * 11.135) * 24634.6345);"
        "float ls = dot(Pos, @ALONG@) / @LEN@ + hb * 7.0 + 0.5 * Warp;"
        "float lf = frac(ls);"
        "float hc = frac(sin(floor(ls) * 27.17 + lid * 61.7 + @K@ * 3.1) * 15731.743);"
        "float live = step(1.0 - @PRES@, ha) * step(1.0 - @SEG@, hc);"
        "float taper = smoothstep(0.0, 0.3, lf) * (1.0 - smoothstep(0.7, 1.0, lf));"
        "float hw = lerp(@W0@, @W1@, hb) * taper * lerp(0.6, 1.0, mk);"
        "float dist = abs(frac(lt) - (0.3 + 0.4 * hb)) * @S@;"
        "float aa = fwidth(lt) * @S@;"
        "float core = saturate((hw - dist) / max(max(aa, hw * 0.35), 0.0001) + 0.5) * saturate(2.0 * hw / max(aa, 0.0001));"
        "float halo = @HALO@ * taper * exp(-dist / max(hw * 8.0, 0.02));"
        "o.@C@ = max(o.@C@, saturate(live * (core + halo) * @STR@ * lerp(0.45, 1.0, mk)));"
        "}")
# plane normals and run directions, picked so that on the floor, on the desk-wall slab (faces +x) and on the bar
# and island faces the main veins run on a steep diagonal and the branches leave them at 15 to 40 degrees
V_MAIN = dict(DIR=(0.80, 0.52, 0.30), ALONG=(-0.5, 0.3, 0.81), K=1.0)
V_BRANCH = dict(DIR=(0.30, 0.86, 0.25), ALONG=(-0.7, 0.1, 0.7), K=2.0)
V_HAIR = dict(DIR=(0.62, -0.60, 0.50), ALONG=(0.2, 0.75, 0.63), K=3.0)
V_HAIR2 = dict(DIR=(-0.45, 0.35, 0.82), ALONG=(0.8, 0.5, -0.3), K=4.0)      # a second direction, so hairlines cross


def vein_code(sets):
    code = "float3 o = float3(0.0, 0.0, 0.0); float mk = saturate((Mask - 0.25) * 2.0);"
    for c, s in sets:
        code += fill(VEIN, C="xyz"[c], DIR=v3(unit(s["DIR"])), ALONG=v3(unit(s["ALONG"])), K=s["K"], S=s["S"], LEN=s["LEN"],
                     A=s["A"], B=s["B"], PRES=s["PRES"], SEG=s["SEG"], W0=s["W0"], W1=s["W1"], HALO=s["HALO"],
                     STR=s["STR"])
    return code + "return o;"


def marble(name, lo, hi, milk, sets, colours, rough, metal=None, tiles=False):
    """Polished marble from world position. lo..hi: the cloud; milk: (colour, amount) of the soft pale drifts;
    sets: (colour index 0..2, vein set for VEIN) pairs; colours: the three vein colours; metal: per-colour
    metallic or None;
    tiles: cut into the floor's tiles, with grout."""
    m = material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -2600, 0)
    pos = custom(m, TILE_POS, OUT.CMOT_FLOAT3, [("WP", wp)], -2300, 0) if tiles else wp
    warp = noise(m, -1900, -300, 0.006, 3, -1.0, 1.0, False, pos)      # slow bend, about 1.5 m
    kink = noise(m, -1900, -100, 0.035, 2, -1.0, 1.0, False, pos)      # small breaks in the line
    mask = noise(m, -1900, 100, 0.003, 2, 0.0, 1.0, False, pos)        # large drift, about 3 m; veins strengthen with it
    blot = noise(m, -1900, 300, 0.02, 4, 0.0, 1.0, True, pos)          # finer mottle, about 50 cm
    veins = custom(m, vein_code(sets), OUT.CMOT_FLOAT3,
                   [("Pos", pos), ("Warp", warp), ("Kink", kink), ("Mask", mask)], -1400, -200)
    col = ("float c = smoothstep(0.25, 0.75, saturate(Mask * 0.65 + Blot * 0.35));"
           "float3 col = lerp(@LO@, @HI@, c);"
           "col = lerp(col, @MILK@, smoothstep(0.5, 0.8, Mask) * (0.4 + 0.6 * Blot) * @MILKA@);"
           "col = lerp(col, @C0@, Veins.x); col = lerp(col, @C1@, Veins.y); col = lerp(col, @C2@, Veins.z);")
    col = fill(col, LO=v3(lo), HI=v3(hi), MILK=v3(milk[0]), MILKA=milk[1], C0=v3(colours[0]), C1=v3(colours[1]),
               C2=v3(colours[2]))
    rgh = fill("float r = @R@ + 0.03 * (Blot - 0.5);", R=rough)
    if metal:
        mt = fill("float mt = saturate(max(max(Veins.x * @M0@, Veins.y * @M1@), Veins.z * @M2@));",
                  M0=metal[0], M1=metal[1], M2=metal[2])
        rgh += mt + "r = lerp(r, 0.28, mt);"
        to_prop(m, custom(m, mt + "return mt;", OUT.CMOT_FLOAT1, [("Veins", veins)], -900, 300), MP.MP_METALLIC)
    if tiles:
        col += TILE_HASH + GROUT_MASK + "col *= 0.93 + 0.12 * h1; col = lerp(col, float3(0.08, 0.08, 0.08), grout);"
        rgh += GROUT_MASK + "r = lerp(r, 0.6, grout);"
    ins = [("Veins", veins), ("Mask", mask), ("Blot", blot)] + ([("WP", wp)] if tiles else [])
    to_prop(m, custom(m, col + "return col;", OUT.CMOT_FLOAT3, ins, -900, -200), MP.MP_BASE_COLOR)
    rins = [("Veins", veins), ("Blot", blot)] + ([("WP", wp)] if tiles else [])
    to_prop(m, custom(m, rgh + "return r;", OUT.CMOT_FLOAT1, rins, -900, 600), MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


def marble_floor():
    # the same cool grey as floor1_ceo_floor.py; far fewer veins, all thin: on average a tile shows about one
    return marble("M_CEO_MarbleFloor", (0.205, 0.218, 0.240), (0.262, 0.276, 0.300), ((0.34, 0.35, 0.37), 0.30),
                  [(0, dict(V_MAIN, S=70.0, LEN=170.0, A=30.0, B=2.5, PRES=0.50, SEG=0.70, W0=0.14, W1=0.34, HALO=0.10, STR=0.50)),
                   (1, dict(V_BRANCH, S=95.0, LEN=110.0, A=30.0, B=3.0, PRES=0.45, SEG=0.65, W0=0.10, W1=0.26, HALO=0.08, STR=0.40)),
                   (2, dict(V_HAIR, S=30.0, LEN=70.0, A=22.0, B=4.0, PRES=0.30, SEG=0.60, W0=0.05, W1=0.11, HALO=0.0, STR=0.22)),
                   (2, dict(V_HAIR2, S=34.0, LEN=50.0, A=22.0, B=4.0, PRES=0.25, SEG=0.55, W0=0.04, W1=0.09, HALO=0.0, STR=0.18))],
                  [(0.60, 0.61, 0.62),          # thin white veins
                   (0.105, 0.11, 0.12),         # thin darker grey veins, the branches
                   (0.46, 0.47, 0.48)],         # faint pale hairlines
                  FLOOR_ROUGH, tiles=True)


def marble_black():
    # same black and gold as before (floor1_ceo_refine.py); crisp long runs, branches and hairlines
    return marble("M_CEO_MarbleBlack", (0.010, 0.010, 0.011), (0.028, 0.026, 0.024), ((0.05, 0.045, 0.038), 0.35),
                  [(0, dict(V_MAIN, S=42.0, LEN=140.0, A=18.0, B=4.0, PRES=0.55, SEG=0.75, W0=0.12, W1=0.36, HALO=0.07, STR=1.0)),
                   (1, dict(V_BRANCH, S=40.0, LEN=75.0, A=16.0, B=4.5, PRES=0.50, SEG=0.65, W0=0.07, W1=0.20, HALO=0.04, STR=0.85)),
                   (2, dict(V_HAIR, S=17.0, LEN=45.0, A=20.0, B=5.0, PRES=0.32, SEG=0.55, W0=0.03, W1=0.07, HALO=0.0, STR=0.42)),
                   (2, dict(V_HAIR2, S=21.0, LEN=32.0, A=20.0, B=5.0, PRES=0.30, SEG=0.50, W0=0.025, W1=0.06, HALO=0.0, STR=0.36))],
                  [(0.62, 0.43, 0.17),          # gold runs
                   (0.66, 0.54, 0.32),          # paler gold branches
                   (0.46, 0.40, 0.30)],         # fine hairlines
                  0.07, metal=(0.85, 0.6, 0.0))


# ------------------------------------------------------------------ upholstery
# A small tangent-space normal from world position (the face's main axis picks the plane): a fine regular or
# pebbled grain PERIOD cm across plus a coarser, uneven one SLUB cm across. Each fades out before it gets smaller
# than two pixels, so it never shimmers from across the room.
GRAIN = ("float3 an = abs(normalize(Nrm));"
         "float2 p = WP.xy;"
         "if (an.x > an.y && an.x > an.z) { p = WP.yz; } else if (an.y > an.z) { p = WP.xz; }"
         "float px = max(length(ddx(p)), length(ddy(p)));"
         "float f1 = saturate((@PERIOD@ / max(px, 0.0001) - 2.0) * 0.5);"
         "float f2 = saturate((@SLUB@ / max(px, 0.0001) - 2.0) * 0.5);"
         "float2 q = p * (6.2832 / @PERIOD@);"
         "q += @WARP@ * float2(sin(q.y * 0.31 + 1.3), sin(q.x * 0.37 + 2.1));"
         "float2 g = float2(cos(q.x) * sin(q.y), sin(q.x) * cos(q.y));"
         "float2 s = p * (6.2832 / @SLUB@);"
         "float2 g2 = float2(cos(s.x + 1.7 * sin(s.y * 0.37)), cos(s.y * 1.13 + 1.3 * sin(s.x * 0.41)));"
         "return normalize(float3(-(g * (@STR@ * f1) + g2 * (@SSTR@ * f2)), 1.0));")


def upholstery(name, rgb, sheen, sheen_amt, rough, rough_var, spec, period, strength, slub, slub_strength, warp):
    m = material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -1400, 300)
    vn = node(m, unreal.MaterialExpressionVertexNormalWS, -1400, 450)
    nrm = custom(m, fill(GRAIN, PERIOD=period, STR=strength, SLUB=slub, SSTR=slub_strength, WARP=warp), OUT.CMOT_FLOAT3,
                 [("WP", wp), ("Nrm", vn)], -1000, 350)
    to_prop(m, nrm, MP.MP_NORMAL)
    tone = noise(m, -1400, -200, 0.07, 2, 0.0, 1.0, False)             # slight tone variation, about 15 cm
    wear = noise(m, -1400, 0, 0.2, 2, 0.0, 1.0, False)                 # smaller variation in the finish
    fr = node(m, unreal.MaterialExpressionFresnel, -1400, 150, exponent=4.0, base_reflect_fraction=0.0)
    col = fill("float3 c = @RGB@ * (0.88 + 0.24 * Tone); return lerp(c, @SHEEN@, saturate(Fr) * @AMT@);",
               RGB=v3(rgb), SHEEN=v3(sheen), AMT=sheen_amt)
    to_prop(m, custom(m, col, OUT.CMOT_FLOAT3, [("Tone", tone), ("Fr", fr)], -1000, -100), MP.MP_BASE_COLOR)
    to_prop(m, custom(m, fill("return saturate(@R@ + @V@ * (Wear - 0.5) * 2.0);", R=rough, V=rough_var), OUT.CMOT_FLOAT1,
                      [("Wear", wear)], -1000, 100), MP.MP_ROUGHNESS)
    to_prop(m, const(m, spec, -1000, 220), MP.MP_SPECULAR)
    mel.recompile_material(m)
    return m


def fabric(name, rgb, sheen, period=0.5):
    """Matte woven cloth: roughness 0.85, low specular, a fine weave and a soft sheen at grazing angles."""
    return upholstery(name, rgb, sheen, 0.55, 0.85, 0.04, 0.30, period, 0.35, period * 5.0, 0.10, 0.0)


def leather(name, rgb, rough=0.45):
    """Leather: roughness about 0.45 with slight variation, a faint pebbled grain and soft creasing."""
    lift = tuple(min(1.0, c * 1.8 + 0.01) for c in rgb)
    return upholstery(name, rgb, lift, 0.25, rough, 0.06, 0.5, 0.35, 0.16, 5.0, 0.05, 1.3)


# ------------------------------------------------------------------ wall panels
def walnut_textures():
    """Colour and normal textures of the CEO walnut (it is the kitchen walnut's, darkened)."""
    for path in (f"{MATS}/M_CEO_Walnut", "/Game/Materials/Kitchen/M_Kitchen_Walnut"):
        src = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        texs = list(mel.get_used_textures(src)) if src else []
        normal = [t for t in texs if t.get_editor_property("compression_settings") == unreal.TextureCompressionSettings.TC_NORMALMAP]
        color = [t for t in texs if t not in normal and t.get_editor_property("srgb")]
        if color:
            L.append(f"walnut textures from {path}: colour {color[0].get_path_name()}, "
                     f"normal {normal[0].get_path_name() if normal else 'none'}")
            return color[0], (normal[0] if normal else None)
    raise RuntimeError("no colour texture found in M_CEO_Walnut or M_Kitchen_Walnut")


def walnut_panel():
    """M_CEO_Walnut's look (same textures, tint and roughness), mapped by world position: along the wall and up
    it, PANEL_TILE cm a repeat. The cladding slabs are engine cubes, whose own UVs put one repeat on a whole wall."""
    color, normal = walnut_textures()
    m = material("M_CEO_WalnutPanel")
    wp = node(m, unreal.MaterialExpressionWorldPosition, -1500, 0)
    vn = node(m, unreal.MaterialExpressionVertexNormalWS, -1500, 150)
    uv = ("float3 n = normalize(Nrm); float2 uv = WP.xy;"
          "if (abs(n.z) < 0.7) { uv = float2(dot(WP.xy, normalize(float2(-n.y, n.x))), -WP.z); }"
          + ("uv = float2(uv.y, uv.x);" if PANEL_GRAIN_UP else "") + "return uv / @TILE@;")
    uvs = custom(m, fill(uv, TILE=PANEL_TILE), OUT.CMOT_FLOAT2, [("WP", wp), ("Nrm", vn)], -1150, 50)
    s = node(m, unreal.MaterialExpressionTextureSample, -800, -100, texture=color)
    link(uvs, s, "UVs")
    drift = noise(m, -800, 200, 0.006, 2, 0.0, 1.0, False)             # slow tone drift, so the repeats don't line up as a grid
    col = ("float3 c = lerp(Tex, dot(Tex, float3(0.3, 0.59, 0.11)).xxx, 0.45) * float3(0.40, 0.34, 0.30);"
           "return c * (0.90 + 0.20 * Drift);")
    to_prop(m, custom(m, col, OUT.CMOT_FLOAT3, [("Tex", s), ("Drift", drift)], -450, 0), MP.MP_BASE_COLOR)
    if normal:
        n = node(m, unreal.MaterialExpressionTextureSample, -800, 450, texture=normal,
                 sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        link(uvs, n, "UVs")
        to_prop(m, n, MP.MP_NORMAL, "RGB")
    to_prop(m, const(m, 0.42, -450, 250), MP.MP_ROUGHNESS)
    mel.recompile_material(m)
    return m


# ------------------------------------------------------------------ actors
def find(acts, label):
    got = acts.get(label, [])
    if len(got) != 1:
        L.append(f"WARNING {label}: expected one actor, found {len(got)}; skipped")
        return None
    return got[0]


def override(a, swaps, keep=()):
    """On actor a, put swaps[old material name] on every slot that carries it (or already carries the new one).
    Slots whose name contains one of the words in keep stay as they are."""
    done = []
    for comp in a.get_components_by_class(unreal.StaticMeshComponent):
        mesh = comp.get_editor_property("static_mesh")
        names = [str(sm.get_editor_property("material_slot_name")) for sm in mesh.get_editor_property("static_materials")] if mesh else []
        for i, cur in enumerate(comp.get_materials()):
            cn = cur.get_name() if cur else "None"
            new = swaps.get(cn) or next((v for v in swaps.values() if v.get_name() == cn), None)
            if new is None:
                continue
            slot = names[i] if i < len(names) else "?"
            if any(k in slot.lower() for k in keep):
                L.append(f"{a.get_actor_label()} slot {i} '{slot}' kept as {cn} (frame or legs)")
                continue
            if cn != new.get_name():
                a.modify()
                comp.modify()
                comp.set_material(i, new)
            done.append(f"slot {i} '{slot}' {cn} -> {new.get_name()}")
    lab = a.get_actor_label()
    if done:
        ACTORS.append(f"{lab} (override): " + "; ".join(done))
    else:
        L.append(f"WARNING {lab}: no slot carries {sorted(swaps)}; left alone")
    return len(done)


def bounds(a):
    c, e = a.get_actor_bounds(False)
    return c.x - e.x, c.x + e.x, c.y - e.y, c.y + e.y, c.z - e.z, c.z + e.z


def spawn(mesh, label, x, y, z, yaw=0.0, scale=(1.0, 1.0, 1.0)):
    a = ea.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    a.set_actor_scale3d(unreal.Vector(*scale))
    return a


def rug(acts, mat):
    floor, sofa, table = find(acts, FLOOR), find(acts, SOFA), find(acts, TABLE)
    if not (floor and sofa and table):
        L.append("rug skipped: floor, sofa or coffee table missing")
        return
    top = bounds(floor)[5]
    sx0, sx1, sy0, sy1, sz0, _ = bounds(sofa)
    tx0, tx1, ty0, ty1, tz0, _ = bounds(table)
    L.append(f"floor top z {top:.2f}; sofa bottom {sz0:.2f}; coffee table bottom {tz0:.2f}")
    if tx1 < sx0:                 # the lounge as built: table west of the sofa, both facing the fire
        x0, x1 = tx0 - 45.0, sx0 + 55.0          # from in front of the table to under the front of the sofa
    else:
        x0, x1 = min(sx0, tx0) - 20.0, max(sx1, tx1) + 20.0
    y0, y1 = sy0 - 14.0, sy1 + 14.0
    a = spawn(unreal.load_asset(CUBE), P + "rug", (x0 + x1) / 2, (y0 + y1) / 2, top + (RUG_TH - 0.5) / 2,
              scale=((x1 - x0) / 100, (y1 - y0) / 100, (RUG_TH + 0.5) / 100))     # its underside is inside the slab
    a.static_mesh_component.set_material(0, mat)
    ACTORS.append(f"{P}rug (new): x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f}, top z {top + RUG_TH:.2f}, {mat.get_name()}")
    # the table stands on the rug: lift it, and what stands on it, to a fixed height
    dz = top + RUG_TH - tz0
    if abs(dz) < 0.01:
        L.append("coffee table already on the rug")
    elif abs(dz) > 2.0:
        L.append(f"WARNING coffee table bottom is {-dz:.2f} cm from the rug top (expected {-RUG_TH}); not moved, check the rug height")
    else:
        for b in [table] + [r for r in (find(acts, k) for k in TABLE_RIDERS) if r]:
            b.modify()
            p = b.get_actor_location()
            b.set_actor_location(unreal.Vector(p.x, p.y, p.z + dz), False, False)
            ACTORS.append(f"{b.get_actor_label()} (moved): z {dz:+.2f} onto the rug")


def desk_top(desk, x, y):
    """Height of the desk's wood top at (x, y): a trace against the mesh, or the bounds top less the 0.6 cm pad."""
    top = bounds(desk)[5]
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, top + 30.0), unreal.Vector(x, y, top - 10.0),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                     unreal.DrawDebugTrace.NONE, True)
        t = hit.to_tuple() if hit else None
        if t and t[9] == desk and top - 3.0 <= t[5].z <= top + 0.1:
            return t[5].z, "trace"
        L.append(f"desk trace at ({x:.0f}, {y:.0f}) hit {t[9].get_actor_label() if t and t[9] else 'nothing'}; using the bounds")
    except Exception as e:
        L.append(f"desk trace failed ({e}); using the bounds")
    return top - 0.6, "bounds"


def desk_books(acts):
    desk = find(acts, DESK)
    if not desk:
        L.append("desk books skipped: no desk")
        return
    p, yaw = desk.get_actor_location(), desk.get_actor_rotation().yaw
    r = math.radians(yaw + 90.0)                 # BOOK_AT is given for the desk as built, yaw -90
    x = p.x + math.cos(r) * BOOK_AT[0] - math.sin(r) * BOOK_AT[1]
    y = p.y + math.sin(r) * BOOK_AT[0] + math.cos(r) * BOOK_AT[1]
    z, how = desk_top(desk, x, y)
    for i, (path, s, turn) in enumerate(BOOKS):
        mesh = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if mesh is None:
            L.append(f"WARNING book mesh missing, skipped: {path}")
            continue
        half = mesh.get_bounding_box().max.z * s      # the scans are centred and lie flat: z is the thickness
        spawn(mesh, f"{P}desk_book_{i}", x + 0.6 * i, y - 0.8 * i, z + half + 0.02, yaw + 90.0 + turn, (s, s, s))
        ACTORS.append(f"{P}desk_book_{i} (new): ({x:.0f}, {y:.0f}), resting at z {z:.2f} ({how}), {mesh.get_name()}")
        z += 2.0 * half + 0.02


def step(name, fn, *args):
    """Run one part; a failure is logged and the other parts still run."""
    try:
        return fn(*args)
    except Exception:
        import traceback
        L.append(f"ERROR in {name}:\n{traceback.format_exc()}")
        return None


def run():
    acts = {}
    gone = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            gone += 1
        else:
            acts.setdefault(a.get_actor_label(), []).append(a)
    L.append(f"removed {gone} old {P} actors")

    # 1, 2: the marbles, in place
    if step("marble floor", marble_floor):
        f = find(acts, FLOOR)
        cur = f.static_mesh_component.get_material(0) if f else None
        L.append(f"{FLOOR} slot 0 carries {cur.get_name() if cur else 'None'}"
                 + ("" if cur and cur.get_name() == "M_CEO_MarbleFloor" else "  WARNING: not M_CEO_MarbleFloor; not changed here"))
    step("black marble", marble_black)

    # 3: upholstery
    cloth = step("sofa fabric", fabric, "M_CEO_SofaFabric", (0.030, 0.031, 0.036), (0.075, 0.076, 0.085))
    gold = step("sofa pillow", fabric, "M_CEO_SofaPillowGold", (0.26, 0.17, 0.06), (0.40, 0.29, 0.12))
    sofa = find(acts, SOFA)
    if sofa and (cloth or gold):
        swaps = {k: v for k, v in (("M_CEO_Velvet", cloth), ("M_CEO_VelvetGold", gold)) if v}
        step("sofa override", override, sofa, swaps)
    fine = step("leather", leather, "M_CEO_LeatherFine", (0.018, 0.017, 0.017))
    if fine:
        for lab in LEATHER_ACTORS:
            a = find(acts, lab)
            if a:
                step(lab, override, a, {"M_CEO_Leather": fine}, NOT_UPHOLSTERY)
    step("cognac leather", leather, "M_CEO_Cognac", (0.17, 0.065, 0.024))

    # 4: wall panels
    panel = step("walnut panel", walnut_panel)
    if panel:
        for lab in PANELS:
            a = find(acts, lab)
            if a:
                step(lab, override, a, {"M_CEO_Walnut": panel, "M_Kitchen_Walnut": panel})

    # 5: rug and desk books
    rug_m = step("rug material", fabric, "M_CEO_Rug", (0.34, 0.315, 0.28), (0.46, 0.43, 0.39), 0.8)
    if rug_m:
        step("rug", rug, acts, rug_m)
    step("desk books", desk_books, acts)


try:
    run()
except Exception:
    import traceback
    L.append("ERROR:\n" + traceback.format_exc())
errors = sum(1 for s in L if s.startswith("ERROR"))
warnings = sum(1 for s in L if s.startswith("WARNING"))
text = "\n".join(["floor1_ceo_final: nothing saved", f"errors {errors}, warnings {warnings}", "", "LOG"] + L
                 + ["", "ASSETS made or changed"] + ASSETS + ["", "ACTORS made or changed"] + ACTORS + ["", "DONE", ""])
try:
    _log = os.path.splitext(__file__)[0] + ".txt"
except NameError:
    _log = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "Scripts", "floor1_ceo_final.txt")
open(_log, "w", encoding="utf-8").write(text)
unreal.log("MCPCEOFINAL " + " | ".join(L + ASSETS + ACTORS))
