"""Job 66, city_ads: rentable billboards and ad frames across the city (label prefix adsx_, folder City/Ads,
new materials in /Game/City/Ads).

Ryan's request (SWARM.md job 66), word for word:
"Ryan loves this: billboards and ad space all over the city, rentable later. Build empty, well-made ad frames
(lit LED screens and backlit poster frames, in sizes: tower-top screens, building-wrap screens, street-level
poster frames, bus shelter panels) on the Strip first (most of them, big and glowing), then a few in the Neon
District, downtown and at the tram stations. Show generic invented ads for now (the city's own districts, events
at the arena and the conference center, the River Walk), never a real brand. Each frame gets a label ending in
its size so they can be rented by size."

What it builds and where (four sizes):
- TOWERTOP  a steel pylon with a 16 x 9 m lit LED screen (wide and lower, or with a smaller banner screen, on
            some), along the Strip boulevard (most of them, alternating sides, facing the road) and in the Neon
            District.
- WRAP      a lit screen band fixed on the facade of the Paseo-facing podiums downtown, with a second leg round
            the corner where that face is flat too.
- STREET    a backlit poster frame on two posts, street level: the Strip and the Paseo promenade.
- BUS       a double-sided backlit panel, bus-shelter size: at four tram stations and on the Strip.
Ads are generic invented names (the city's own districts, the arena, the conference center, the River Walk) on
TextRender actors over emissive screens; no real brand anywhere.

Every actor of a frame is labelled adsx_<place>_<nn>_<part>_<SIZE> (one InstancedStaticMeshComponent per part
group per actor, as every city job does), so a frame is found by its adsx_<place>_<nn>_ prefix, and every actor
of it ends in its size: a frame can be rented, moved or re-skinned as a unit, or by size.

Additions only, except trees and shrubs in its own spot. Destroys only its own adsx_ actors at the start. Every spot
is checked with city_clear (Clearance / is_clear / claim, clear_vegetation=True) and stood on clear.ground: trees and
shrubs in the spot are removed and logged; anything else in the way means the spot is skipped and logged.
Never saves anything.

Run in the live editor (PC session only):   py "Scripts/city_ads.py"
Log: city_ads.txt next to this script.
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import city_clear as CC  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "adsx_"
FOLDER = "City/Ads"
ASSETS = "/Game/City/Ads"
CUBE = "/Engine/BasicShapes/Cube"
G = CP.G
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SIZES = ("TOWERTOP", "WRAP", "STREET", "BUS")
Z_MIN, Z_MAX = G - 2000.0, G + 6000.0     # a believable footing for an ad: street level, not an HLOD stand-in
MAX_SLOPE = 400.0                          # ground spread under a footprint (cm); more is too steep to stand on

L = []
TQ = []                     # queued TextRender actors: (label, text, x, y, z, yaw, size, color)
TEXTS = []
N = {}                      # placed frames per (place, size), for the labels
ADN = [0]                   # rotates through ADS
SKIPPED = [0]               # spots skipped for ground reasons


def log(msg):
    L.append(str(msg))
    print("city_ads: " + str(msg))


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    """Makes (or rebuilds) /Game/City/Ads/<name>; emit is an emissive strength multiplier."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"note: {name}: used_with_instanced_static_meshes not set ({e})")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    if metal:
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
    return {
        "frame": make_mat("M_ADS_Frame", (0.62, 0.63, 0.64), 0.28, metal=1.0),        # brushed aluminium
        "steel": make_mat("M_ADS_Steel", (0.33, 0.34, 0.35), 0.38, metal=0.9),
        "dark": make_mat("M_ADS_DarkMetal", (0.030, 0.032, 0.035), 0.42, metal=0.85),  # dark metal
        "concrete": make_mat("M_ADS_Concrete", (0.52, 0.52, 0.50), 0.80),
        "glow": make_mat("M_ADS_GlowStrip", (1.0, 0.96, 0.90), 0.40, emit=8.0),
        "scr_white": make_mat("M_ADS_ScreenWhite", (0.93, 0.94, 0.93), 0.35, emit=2.6),
        "scr_cool": make_mat("M_ADS_ScreenCool", (0.55, 0.72, 0.95), 0.35, emit=2.4),
        "scr_warm": make_mat("M_ADS_ScreenWarm", (0.95, 0.86, 0.72), 0.35, emit=2.4),
    }


# ------------------------------------------------------------------ the ads (invented names only)
# (headline, subline, screen material key, text colour key)
ADS = [
    ("RIVER WALK", "DOWN BY THE WATER", "scr_cool", "light"),
    ("THE STRIP", "EVERY NIGHT A DIFFERENT ONE", "scr_white", "dark"),
    ("NEON DISTRICT", "WHERE THE NIGHT ENDS", "scr_cool", "light"),
    ("THE ARENA", "GAME NIGHTS AND LIVE SHOWS", "scr_white", "dark"),
    ("SUMMIT HALL", "CONFERENCE CENTER", "scr_warm", "dark"),
    ("THE MARINA", "YACHTS ON THE WATER", "scr_white", "dark"),
    ("UPTOWN", "JAZZ, CIGAR, LATE", "scr_warm", "dark"),
    ("ARTS DISTRICT", "GALLERIES AND SHOWROOMS", "scr_white", "dark"),
    ("THE NEIGHBORHOODS", "LIVE BEAUTIFULLY", "scr_warm", "dark"),
    ("PORT OF ENTRY", "ARRIVE BY WATER", "scr_cool", "light"),
    ("RIVER WALK", "LOUNGES ON THE RIVER", "scr_warm", "dark"),
    ("THE STRIP", "FOUNTAINS AND SHOWS", "scr_cool", "light"),
    ("NEON DISTRICT", "ROOFTOP POOLS", "scr_white", "dark"),
    ("TRAM LINE", "RIDE THE LOOP", "scr_white", "dark"),
    ("THE ARENA", "TONIGHT SOLD OUT", "scr_warm", "dark"),
    ("SUMMIT HALL", "SIX HALLS ONE ROOF", "scr_cool", "light"),
]
COL = {"dark": None, "light": None}      # filled in run() (needs unreal, so not at module level)


def ad_colors():
    COL["dark"] = unreal.Color(r=14, g=14, b=16, a=255)
    COL["light"] = unreal.Color(r=250, g=250, b=248, a=255)


def next_ad():
    ad = ADS[ADN[0] % len(ADS)]
    ADN[0] += 1
    return ad


def fit(s, max_w, max_h):
    """A TextRender world size that keeps this line inside max_w x max_h (rough 0.62 em per character)."""
    return max(4.0, min(max_h, max_w / (0.62 * max(1, len(s)))))


# ------------------------------------------------------------------ a frame: instances grouped by part
class Frame:
    """One rentable frame. Parts are keys (merged by material) with one mesh, one material and the instance
    transforms; spawn_frame turns each key into one InstancedStaticMeshComponent actor, as every city job does."""

    def __init__(self, place, size, x, y, yaw):
        if size not in SIZES:
            raise ValueError(f"unknown ad size {size}")
        self.place, self.size = place, size
        self.n = N.get((place, size), 0) + 1
        N[(place, size)] = self.n
        self.stem = f"{place}_{self.n:02d}"     # every actor of this frame starts with adsx_<stem>_
        self.x, self.y, self.yaw = x, y, yaw
        self.q = {}      # key -> [mesh, material, [transforms], cast_shadow]

    def add(self, key, mesh, mat, t, shadow=True):
        e = self.q.setdefault(key, [mesh, mat, [], shadow])
        e[2].append(t)

    def local(self, lx, ly):
        """World point of a local offset: lx forward (the facing direction), ly left."""
        a = math.radians(self.yaw)
        return self.x + math.cos(a) * lx - math.sin(a) * ly, self.y + math.sin(a) * lx + math.cos(a) * ly

    def box(self, key, mat, lx, ly, lz, depth, width, height, shadow=True):
        wx, wy = self.local(lx, ly)
        self.add(key, CUBE, mat, xform(wx, wy, lz, self.yaw, depth / 100.0, width / 100.0, height / 100.0),
                 shadow)

    def text(self, key, s, lx, ly, lz, size, color):
        wx, wy = self.local(lx, ly)
        TQ.append((f"{self.stem}_ad_{key}_{self.size}", s, wx, wy, lz, self.yaw, size, color))


def ism_actor(label, sm, mat, transforms, shadow=True):
    """One actor carrying one InstancedStaticMeshComponent (the city jobs' pattern, e.g. city_signage)."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)             # labelled first: a failure below still leaves an adsx_ actor
    a.set_folder_path(FOLDER)
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():          # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


def spawn_frame(fr):
    for key in sorted(fr.q):
        mesh, mat, ts, shadow = fr.q[key]
        ism_actor(f"{fr.stem}_{key}_{fr.size}", mesh, mat, ts, shadow)
    log(f"  {fr.stem} {fr.size}: {sum(len(e[2]) for e in fr.q.values())} pieces in {len(fr.q)} actors")


def spawn_texts():
    for label, s, x, y, z, yaw, size, color in TQ:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        for prop, val in (("text", s), ("world_size", float(size)), ("text_render_color", color),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
            try:
                c.set_editor_property(prop, val)
            except Exception:  # noqa: BLE001
                try:
                    c.set_text(s)
                except Exception:  # noqa: BLE001
                    pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER)
        TEXTS.append(a)
    log(f"spawned {len(TEXTS)} ad text actors")


# ------------------------------------------------------------------ ground and clearance
def ground_at(clear, x, y):
    """Ground z from city_clear, with a fallback for open terrain: Clearance.ground treats Landscape as a
    stand-in (it is right downtown, where an HLOD proxy sits over the streets) and can come back empty on the
    ungraded hills. The fallback traces once more, skipping HLOD only, so the real landscape surface counts."""
    z = clear.ground(x, y)
    if z is not None:
        return z
    ignore = [a for a in ea.get_all_level_actors()
              if a.get_actor_label().startswith(P) or "HLOD" in a.get_actor_label()]
    r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                              unreal.Vector(x, y, -20000.0),
                                              unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                              unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def base_at(clear, x, y, w, d):
    """(highest ground, lowest ground) under a footprint, or (None, None, why)."""
    hs = []
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1), (0, 0)):
        z = ground_at(clear, x + dx * w / 2.0, y + dy * d / 2.0)
        if z is None:
            return None, None, f"no ground at {x + dx * w / 2.0:.0f}, {y + dy * d / 2.0:.0f}"
        hs.append(z)
    lo, hi = min(hs), max(hs)
    if hi < Z_MIN or lo > Z_MAX:
        return None, None, f"ground z {lo:.0f}..{hi:.0f} is not street level"
    if hi - lo > MAX_SLOPE:
        return None, None, f"ground varies {hi - lo:.0f} cm under the footprint (too steep)"
    return hi, lo, None


def aabb(cx, cy, yaw, depth, width):
    """Axis-aligned bounds of a rectangle at yaw (exact for the 90-degree yaws used here)."""
    a = math.radians(yaw)
    c, s = abs(math.cos(a)), abs(math.sin(a))
    ex = c * depth / 2.0 + s * width / 2.0
    ey = s * depth / 2.0 + c * width / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


def clear_box(clear, what, x, y, yaw, depth, width, z0, z1, margin=50.0):
    x0, x1, y0, y1 = aabb(x, y, yaw, depth, width)
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what):
        return False
    return clear.claim(x0, x1, y0, y1, z0, z1)


def skip(what, x, y, why):
    SKIPPED[0] += 1
    log(f"skip {what} at {x:.0f}, {y:.0f}: {why}")
    return False


# ------------------------------------------------------------------ the pieces
def build_pylon(fr, M, ad, base, lo, banner=None, wide=False):
    """A steel pylon with a lit LED screen on top (16 x 9 m, or wide and lower), on a concrete footing down
    to the lowest ground."""
    z0 = base
    fb, ft = lo - 80.0, z0 + 30.0                                  # footing bottom and top
    fr.box("foot", M["concrete"], 0, 0, (fb + ft) / 2.0, 560, 560, ft - fb)
    fr.box("mast", M["dark"], 0, 0, z0 + 85, 320, 320, 110)
    z = z0 + 140.0
    top = z0 + 1650.0
    n = 5
    for i in range(n):
        seg = (top - z) / (n - i)
        w = 210.0 - i * 16.0
        fr.box("mast", M["dark"], 0, 0, z + seg / 2.0 - 4.0, w, w, seg - 8.0)
        fr.box("trim", M["frame"], 0, 0, z + seg - 4.0, w + 24.0, w + 24.0, 8.0)
        fr.box("glow", M["glow"], w / 2.0 + 2.0, 0, z + seg - 12.0, 4, w * 0.7, 4, shadow=False)
        z += seg
    fr.box("mast", M["dark"], 108.0, 0, z0 + 240.0, 6, 90, 200)     # service door
    if banner is not None:
        zb = z0 + 895.0                       # inside one mast segment, so its face is one flat depth (89)
        fr.box("mast", M["dark"], 101.0, 0, zb, 24, 900, 250)
        fr.box("bscreen", M[banner[2]], 116.0, 0, zb, 6, 850, 210, shadow=False)
        fr.text("t3", banner[0], 122.0, 0, zb + 6, fit(banner[0], 780, 80), COL[banner[3]])
    # the screen cabinet
    zs = z0 + 1650.0
    sw, sh = (2000.0, 700.0) if wide else (1700.0, 940.0)
    zh = zs + sh / 2.0
    fw, fh = sw - 90.0, sh - 90.0
    fr.box("mast", M["dark"], -8.0, 0, zh, 16, fw, fh)             # screen back
    fr.box("trim", M["frame"], 2.0, 0, zs + sh - 22.5, 52, sw, 45)
    fr.box("trim", M["frame"], 2.0, 0, zs + 22.5, 52, sw, 45)
    fr.box("trim", M["frame"], 2.0, -(sw / 2.0 - 22.5), zh, 52, 45, fh)
    fr.box("trim", M["frame"], 2.0, sw / 2.0 - 22.5, zh, 52, 45, fh)
    fr.box("screen", M[ad[2]], 3.0, 0, zh, 6, fw, fh, shadow=False)
    fr.box("trim", M["frame"], 0, 0, zs + sh + 12.0, 62, sw + 20, 24)          # cap
    fr.box("mast", M["dark"], 108.0, 0, zs - 8.0, 70, sw + 20, 8, shadow=False)  # catwalk
    for j in range(-4, 5):
        fr.box("steel", M["steel"], 135.0, j * (sw / 8.0), zs + 38.0, 6, 6, 84)
    fr.box("steel", M["steel"], 135.0, 0, zs + 83.0, 6, sw + 20, 6)
    fr.box("glow", M["glow"], 0, 0, zs + sh + 33.0, 18, 18, 18, shadow=False)   # beacon
    fr.text("t1", ad[0], 10.0, 0, zh + sh * 0.13, fit(ad[0], fw - 100, sh * 0.22), COL[ad[3]])
    fr.text("t2", ad[1], 10.0, 0, zh - sh * 0.18, fit(ad[1], fw - 100, sh * 0.10), COL[ad[3]])


def build_poster(fr, M, ad, base, lo):
    """A backlit poster frame on two posts, about 3 m tall."""
    bb, bt = lo - 60.0, base + 22.0
    fr.box("base", M["concrete"], 0, 0, (bb + bt) / 2.0, 120, 260, bt - bb)
    for s in (-1, 1):
        fr.box("frame", M["dark"], -16.0, s * 60.0, base + 157.0, 12, 12, 270)
    fr.box("frame", M["dark"], 0, 0, base + 160, 20, 190, 270)
    fr.box("screen", M[ad[2]], 13.0, 0, base + 160, 6, 160, 240, shadow=False)
    fr.box("cap", M["frame"], 0, 0, base + 300, 28, 210, 10)
    fr.text("t1", ad[0], 19.0, 0, base + 225, fit(ad[0], 140, 26), COL[ad[3]])
    fr.text("t2", ad[1], 19.0, 0, base + 185, fit(ad[1], 140, 12), COL[ad[3]])


def build_bus(fr, M, ad, base, lo):
    """A double-sided backlit panel, bus-shelter size, in a slim dark frame."""
    bb, bt = lo - 60.0, base + 22.0
    fr.box("base", M["concrete"], 0, 0, (bb + bt) / 2.0, 100, 220, bt - bb)
    fr.box("frame", M["dark"], 0, 0, base + 132, 20, 170, 220)
    fr.box("screen", M[ad[2]], 13.0, 0, base + 132, 6, 140, 190, shadow=False)
    fr.box("screen", M[ad[2]], -13.0, 0, base + 132, 6, 140, 190, shadow=False)
    fr.box("cap", M["frame"], 0, 0, base + 247, 32, 190, 10)
    fr.text("t1", ad[0], 18.0, 0, base + 172, fit(ad[0], 120, 18), COL[ad[3]])
    fr.text("t2", ad[1], 18.0, 0, base + 142, fit(ad[1], 120, 10), COL[ad[3]])


def build_wrap(fr, M, ad, h=450.0, w=800.0):
    """A lit screen band 5 cm in front of a traced wall (fr sits on the wall, facing out)."""
    zc = G + 700.0 + h / 2.0
    fr.box("frame", M["dark"], 13.0, 0, zc, 16, w, h)
    fr.box("screen", M[ad[2]], 24.0, 0, zc, 6, w - 36, h - 36, shadow=False)
    fr.box("trim", M["frame"], 28.0, 0, G + 700.0 + h - 7, 14, w, 14)
    fr.box("trim", M["frame"], 28.0, 0, G + 700.0 + 7, 14, w, 14)
    fr.box("trim", M["frame"], 28.0, -(w / 2.0 - 7), zc, 14, 14, h)
    fr.box("trim", M["frame"], 28.0, w / 2.0 - 7, zc, 14, 14, h)
    fr.text("t1", ad[0], 30.0, 0, zc + 55, fit(ad[0], w - 100, 105), COL[ad[3]])
    fr.text("t2", ad[1], 30.0, 0, zc - 75, fit(ad[1], w - 100, 48), COL[ad[3]])


# ------------------------------------------------------------------ placing the frames
def place_pylon(clear, M, place, x, y, yaw, banner=False, wide=False):
    x0, x1, y0, y1 = aabb(x, y, yaw, 560.0, 560.0)
    hi, lo, why = base_at(clear, x, y, x1 - x0, y1 - y0)
    if hi is None:
        return skip(f"{place} tower-top", x, y, why)
    base = hi + 10.0
    mast = aabb(x, y, yaw, 620.0, 620.0) + (lo - 100.0, base + 1450.0)
    screen = aabb(x, y, yaw, 320.0, 2100.0) + (base + 1600.0, base + 2700.0)
    # check both before claiming either, so a refused screen leaves the mast spot (and its trees) alone
    if not clear.is_clear(*mast, margin=50.0, what=f"{place} tower-top mast"):
        return False
    if not clear.is_clear(*screen, margin=50.0, what=f"{place} tower-top screen"):
        clear.rollback()
        return False
    if not (clear.claim(*mast) and clear.claim(*screen)):
        return False
    fr = Frame(place, "TOWERTOP", x, y, yaw)
    build_pylon(fr, M, next_ad(), base, lo, next_ad() if banner else None, wide)
    spawn_frame(fr)
    return True


def place_poster(clear, M, place, x, y, yaw):
    x0, x1, y0, y1 = aabb(x, y, yaw, 140.0, 260.0)
    hi, lo, why = base_at(clear, x, y, x1 - x0, y1 - y0)
    if hi is None:
        return skip(f"{place} street poster", x, y, why)
    base = hi + 5.0
    if not clear_box(clear, f"{place} street poster", x, y, yaw, 140.0, 260.0, lo - 100.0, base + 310.0):
        return False
    fr = Frame(place, "STREET", x, y, yaw)
    build_poster(fr, M, next_ad(), base, lo)
    spawn_frame(fr)
    return True


def place_bus(clear, M, place, x, y, yaw):
    x0, x1, y0, y1 = aabb(x, y, yaw, 130.0, 220.0)
    hi, lo, why = base_at(clear, x, y, x1 - x0, y1 - y0)
    if hi is None:
        return skip(f"{place} bus panel", x, y, why)
    base = hi + 5.0
    if not clear_box(clear, f"{place} bus panel", x, y, yaw, 130.0, 220.0, lo - 100.0, base + 270.0):
        return False
    fr = Frame(place, "BUS", x, y, yaw)
    build_bus(fr, M, next_ad(), base, lo)
    spawn_frame(fr)
    return True


def place_first(clear, M, fn, place, spots):
    """Try each (x, y, yaw) until one is clear (downtown is full of other jobs' work)."""
    for x, y, yaw in spots:
        if fn(clear, M, place, x, y, yaw):
            return True
    log(f"skip {place}: no clear spot among {len(spots)} candidates")
    return False


# ------------------------------------------------------------------ the Strip
STRIP_Y = -48000.0                        # the Strip boulevard axis (cross street between rows S4 and S5)
STRIP_KERB = 1500.0                        # street half width (30 m street)
THEATER_X = (-28330.0, -19330.0)           # B-S5, kept for job 65: keep its boulevard frontage clear


def strip_side(x, i):
    """Which side of the boulevard a piece goes on: alternate, but keep off the theater frontage."""
    side = 1.0 if i % 2 == 0 else -1.0        # +1 north side, -1 south side
    if side < 0 and (THEATER_X[0] - 1500.0 < x < THEATER_X[1] + 1500.0):
        side = 1.0
    return side


def strip_spots():
    """The big pylons: alternating sides, just inside the block line (the footing is 5.6 m across)."""
    out = []
    for i in range(12):
        x = -40000.0 + i * 3000.0
        side = strip_side(x, i)
        out.append((x, STRIP_Y + side * (STRIP_KERB + 420.0), 270.0 if side > 0 else 90.0))
    return out


def strip_row(n, step, start, offset):
    """Smaller pieces on the sidewalk itself, offset cm out from the kerb."""
    out = []
    for i in range(n):
        x = start - i * step
        side = strip_side(x, i + 1)
        out.append((x, STRIP_Y + side * (STRIP_KERB - 500.0 + offset), 270.0 if side > 0 else 90.0))
    return out


# ------------------------------------------------------------------ the Neon District
def neon_spots():
    """Old Neon District spots (northwest district, before Dec 12). Not used: the district moved to the east pad."""
    east, west = -64330.0 + 420.0, -67330.0 - 420.0    # block sides of the avenue, facing the street
    return [(east, 39000.0, 180.0), (west, 42000.0, 0.0), (east, 45000.0, 180.0),
            (-72000.0, 37500.0 + 420.0, 270.0)]


# ------------------------------------------------------------------ downtown: facade wraps
def face_xy(block, side, a):
    """Point on a block's face line a cm along it, the outward normal, and the facing yaw."""
    x0, x1, y0, y1 = CP.block(block)
    if side == "E":
        return x1, y0 + a, 1.0, 0.0, 0.0
    if side == "W":
        return x0, y0 + a, -1.0, 0.0, 180.0
    if side == "N":
        return x0 + a, y1, 0.0, 1.0, 90.0
    return x0 + a, y0, 0.0, -1.0, 270.0


def trace_wall(clear, px, py, nx, ny, z, max_depth=4500.0):
    """Depth of a flat vertical wall the outward normal (nx, ny) hits from this point, or None."""
    start = unreal.Vector(px + nx * 150.0, py + ny * 150.0, z)
    end = unreal.Vector(px - nx * max_depth, py - ny * max_depth, z)
    r = unreal.SystemLibrary.line_trace_single(clear.world, start, end, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                              True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    loc, n = t[5], t[7]
    dot = n.x * nx + n.y * ny
    if dot < 0.0:
        n = unreal.Vector(-n.x, -n.y, -n.z)
        dot = -dot
    if dot < 0.97 or abs(n.z) > 0.20:
        return None
    depth = (px - loc.x) * nx + (py - loc.y) * ny          # positive inward, behind the block line
    if depth < -50.0 or depth > max_depth:
        return None
    return depth


def wall_at(clear, block, side, a, heights=(750.0, 980.0, 1150.0)):
    """Shallowest depth of a flat wall at this station, checked at three heights, or None."""
    px, py, nx, ny, _yaw = face_xy(block, side, a)
    ds = []
    for h in heights:
        d = trace_wall(clear, px, py, nx, ny, G + h)
        if d is None:
            return None
        ds.append(d)
    if max(ds) - min(ds) > 50.0:
        return None
    return min(ds)


def place_wrap_leg(clear, M, block, side, a_c):
    """One WRAP frame on a flat wall of this face, 800 wide, 7.0..11.5 m up."""
    px, py, nx, ny, yaw = face_xy(block, side, a_c)
    what = f"wrap on {block} {side} at {a_c:.0f}"
    d = wall_at(clear, block, side, a_c)
    if d is None:
        return skip(what, px, py, "no flat wall at three heights")
    for a in (a_c - 400.0, a_c + 400.0):
        d2 = wall_at(clear, block, side, a)
        if d2 is None or abs(d2 - d) > 60.0:
            return skip(what, px, py, "wall steps within the panel width")
    wx, wy = px - nx * d, py - ny * d
    # the query starts 5 cm off the wall with no margin, so the mounting wall itself never blocks it
    if not clear_box(clear, what, wx + nx * 25.0, wy + ny * 25.0, yaw, 40.0, 800.0, G + 700.0, G + 1150.0,
                     margin=0.0):
        return False
    fr = Frame("downtown", "WRAP", wx, wy, yaw)
    build_wrap(fr, M, next_ad())
    spawn_frame(fr)
    log(f"  {what}: wall {d:.0f} cm behind the block line")
    return True


def place_wrap_pair(clear, M, block, side_a, corner_a, side_b, corner_b):
    a_c = corner_a - 550.0 if corner_a > 0 else 550.0
    if not place_wrap_leg(clear, M, block, side_a, a_c):
        return
    b_c = corner_b - 550.0 if corner_b > 0 else 550.0
    place_wrap_leg(clear, M, block, side_b, b_c)      # optional second leg round the corner


WRAP_SPOTS = [
    # block, first face and its corner coordinate, second face and its corner coordinate
    ("A-N1", "E", 0.0, "S", 9000.0),
    ("A-S1", "E", 9000.0, "N", 9000.0),
    ("A-S2", "E", 9000.0, "N", 9000.0),
]


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    ad_colors()
    clear = CC.Clearance(own_prefix=P, log=log, clear_vegetation=True)
    M = build_materials()

    # 1. the Strip first: most of them, big and glowing
    for i, (x, y, yaw) in enumerate(strip_spots()):
        place_pylon(clear, M, "strip", x, y, yaw, banner=(i % 3 == 0), wide=(i % 4 == 2))
    for x, y, yaw in strip_row(6, 5600.0, -38000.0, 100.0):
        place_poster(clear, M, "strip", x, y, yaw)
    for x, y, yaw in strip_row(3, 10000.0, -34000.0, 100.0):
        place_bus(clear, M, "strip", x, y, yaw)

    # 2. the Neon District: moved across the bay to the east pad on Dec 12 (district_plan.NEON_PAD), after this
    # script was written. Its streets (job 42) and towers (job 43) aren't built yet, and the old spots are the
    # Northwest neighborhood now, so the Neon frames wait for a re-run once job 43 is in.
    log("neon: skipped, the Neon District is the east pad across the bay now; re-run the Neon frames after job 43")

    # 3. downtown: wrap screens on the Paseo podiums
    for block, sa, ca, sb, cb in WRAP_SPOTS:
        place_wrap_pair(clear, M, block, sa, ca, sb, cb)

    # 4. downtown street posters on the Paseo promenade, facing along it
    for i, y in enumerate((8000.0, -8000.0, -20000.0, -32000.0)):
        yaw = 270.0 if i % 2 == 0 else 90.0
        place_first(clear, M, place_poster, "paseo",
                    [(x, y, yaw) for x in (-5530.0, -6930.0, -6330.0)])

    # 5. bus panels at the tram stations
    for name, dx, dy, yaw in (("Marina", -1200.0, 0.0, 0.0), ("Tower Plaza", -1200.0, 0.0, 0.0),
                             ("River Walk", -1200.0, 0.0, 0.0), ("Uptown", 0.0, -1900.0, 90.0)):
        tx, ty = DP.TRAM_STATIONS[name]
        place_first(clear, M, place_bus, "tram_" + name.lower().replace(" ", "_"),
                    [(x, ty + dy, yaw) for x in (tx + dx, tx + dx - 1400.0, tx + dx + 1400.0)])

    spawn_texts()
    made = ", ".join(f"{v} {k[1]}" for k, v in sorted(N.items()))
    log(f"frames by place and size: {made or 'none'}")
    log(f"skipped {SKIPPED[0]} spots for ground, {clear.skipped} spots that were not clear, "
        f"{clear.cleared} tree/shrub pieces cleared")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(L) + "\n")
except Exception:  # noqa: BLE001
    pass
