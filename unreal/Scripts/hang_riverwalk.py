"""hang_riverwalk: hangout layer on the River Walk (job 267 of the office swarm). Label prefix hrwx_,
folder City/Hangout/RiverWalk, new materials only in /Game/City/Hangout/RiverWalk.

Ryan (Dec 13): the city is a utopia, a virtual world to hang out in -- Dubai + Vegas + Miami + bougie
Chicago + Rodeo Drive + Hawaii -- loaded with places to sit and talk. Every hangout job ADDS places where
people gather on top of what is built. This one, word for word: "River Walk: waterside bars and lounges on
the walkways, a floating deck bar, an island plaza lounge, bank-top terraces."

Where (all from district_plan, nothing here invents its own river):
- The loop (LOOP_C, LOOP_A, LOOP_B) and its rings: water to +-900 cm off the centreline, 6 m walkways to
  +-1500 (the wall line: job 55's walls and jobs 56/57's shopfronts), RW_WATER_Z (-4360), RW_WALK_Z (-4260),
  street level G (-3800). The inlet (INLET, 7500..9100, y -16000..-9000) at bay water (-3750) with the
  20 ft falls at FALLS_Y (-16000), the overlook bridge at FALLS_OVERLOOK_Y and road_bay_drive over it.
- What it builds (up to nine small places; each is skipped with a log line where the river jobs left no room):
  1. "MIRAGE" -- a floating deck bar moored in the inlet north of the falls, seats facing the falls.
  2. "EMBER & FALLS" and 3. "MISTLINE" -- waterside bars on the outer walkway flanking the falls keepout.
  4. "COVE NOIR" and 5. "STILLWATER" -- cove lounges on the outer walkway's quieter stretches.
  6. "ISLE & IVY" -- a lounge on the island walkway.
  7. "HALO GARDEN" -- an open-air lounge on the island plaza paving, clear of the fountain and paths.
  8. "THE OVERLOOK" -- a bank-top terrace at street level by the west plaza, looking down the loop.
  9. "HIGHWATER" -- a bank-top terrace at street level east of the inlet, looking down it to the falls.
- Every place has somewhere to sit and talk (bar stools at a counter plus lounge sofas or bistro sets), a bar
  with a back-bar and lit bottles, warm light (string bulbs, lantern posts, uplights, a fire pit where there
  is room), shade (umbrellas or a pergola), planting (stone planters with leafy shrubs, a palm where it fits),
  a glass rail on any edge with a drop over 1 m, and a lit invented-name sign. No people, no real brands.

Rules kept:
- Additions only: at the start it destroys only its own hrwx_ actors; nothing else is moved, hidden, removed
  or re-materialled. No actor is hidden.
- Clearance: city_clear.Clearance(own_prefix "hrwx_", allow_water True -- the loop lies inside city_clear's
  coarse bay-water rectangle, so this script keeps its own in_site guard to RW_SITE plus the inlet). Every
  piece is checked (spot_ok: small boxes by obstacle box, long River Walk pieces by line traces through the
  footprint, own pieces by rotated-box overlap) and skipped with a log line when blocked; big footprints are
  claimed so this run never lands on itself. Nothing is placed outside RW_SITE / the inlet strip.
- Walkways keep their walking lane: pieces stay within 3.8 m of the wall line on the 6 m walkway (2.4 m stays
  clear to the water, the same standard as job 58, and every place is checked against the furniture it put
  there); nothing on stairs, bridges, crossings or in doorways (a wall/front trace must show a real
  rwl_/rwi_/rwb_ face behind a walkway bar, and a probe must find no furniture in its footprint).
- Street terraces stand on traced street-level ground only; the island lounge on traced plaza paving only; the
  floating deck over inlet water only (traces must read water under every corner).
- Instanced: one ISM actor per part and material. New materials only in ASSETS. Lights cast no shadows and are
  capped (36 spots, 18 points). Deck and furniture tops sit 0.5 cm+ clear of the surface under them.
-
- Photoreal pass (pass_hang_riverwalk, Dec 13): same nine places, same hrwx_ prefix and folder, same claimed
  footprints. Bug fixes: walkway lounge spots reused the previous bar iteration's pts/box (a NameError if the
  order ever changed); the MIRAGE clearance claim had its x/y extents swapped (frame yaw -90); the MIRAGE
  planter hung 50 cm past the deck edge (lx 500 -> 440) and its mast bases sat 20 cm into the deck; the bar
  foot rail ran buried inside the bar body (moved to the serving face with brackets, +x for MIRAGE and HALO
  GARDEN which serve from +x, -x elsewhere); back-bar bottles sank 3 cm into their shelves; pergola slats
  floated 1 cm over the beams; lantern glass floated 2 cm under its cap; the walkway bar shade overhung the
  cleared box (lx 220 -> 208); umbrella bulbs sat buried inside the canopy solid (now hang on cords below
  it); walkway sign panels faced the water with their width running past the cleared box into the wall line
  (now face along the walkway). Look: rail glass is translucent in a steel shoe, butted post to handrail;
  bottles are translucent shells over glowing cores; umbrella and pergola bulbs hang on wires; the fire bowl
  is recessed with ember coals; table tops get a protruding edge band (no near-coplanar faces); signs get a
  top cap; soil fallback is neutral near-black. No actor hidden, nothing destroyed but hrwx_*.

Run in the live editor (PC session only, after jobs 54-59 are in the level):
    py "Scripts/hang_riverwalk.py"
Log: hang_riverwalk.txt next to this script.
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

P = "hrwx_"
FOLDER = "City/Hangout/RiverWalk"
ASSETS = "/Game/City/Hangout/RiverWalk"
RW_OTHERS = ("rwr_", "rwb_", "rwl_", "rwi_", "rws_")
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

G = DP.G
INLET_Z = DP.WATER_Z
WALK_Z = DP.RW_WALK_Z
W_OFF = DP.CHANNEL_W / 2.0 + DP.WALK_W
STAIR_KEEP = 950.0
BRIDGE_KEEP = 650.0
FALLS_KEEP = 1500.0
SMALL = 250.0
MAX_SPOTS = 36
MAX_POINTS = 18

L = []
placed = {}
LIGHTS = {"spot": 0, "point": 0}
TEXT_Q = []
OWN = []
SKIPS = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def skip(why):
    SKIPS[why] = SKIPS.get(why, 0) + 1


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def rp(th, off):
    x, y, _ = DP.at(th, off)
    return x, y


def nyaw(th, off=0.0):
    return DP.at(th, off)[2]


def cm_per_deg(th, off):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def keepouts(side):
    ks = [(b, BRIDGE_KEEP) for b in DP.BRIDGES]
    stairs = DP.STAIRS_OUTER if side > 0 else DP.STAIRS_ISLAND
    ks += [(s, STAIR_KEEP) for s in stairs]
    if side > 0:
        ks.append((90.0, FALLS_KEEP))
    return ks


def near_keepout(th, side, off, extra=0.0):
    for k, keep in keepouts(side):
        if abs(angdiff(th, k)) * cm_per_deg(th, off) < keep + extra:
            return True
    return False


def in_site(x, y):
    s = DP.RW_SITE
    if s[0] <= x <= s[1] and s[2] <= y <= s[3]:
        return True
    return DP.INLET[0] - 300.0 <= x <= DP.INLET[1] + 300.0 and DP.INLET[2] <= y <= DP.INLET[3]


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "flame", "bottle")
# Emissive strips, sign glow, lantern/rail glass and candle flames never cast: none of these keys starts with
# the prefixes above (bar_led, sign_glow, lant_glass, rail_glass, bist_candle), so match the suffix too.
NO_SHADOW_SUFFIX = ("_led", "_glow", "_glass", "_candle")
NO_SHADOW_KEYS = {"rail_glass", "bottle_shell", "bottle_core"}


class Batch:
    """Queues instances by (part, mesh, material); flush() turns each queue into one ISM actor."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
        self._add(key, mesh, mat, xform(x, y, z, yaw, pitch, s, sy, sz, roll))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts,
                      shadow=not (key.startswith(NO_SHADOW) or key.endswith(NO_SHADOW_SUFFIX)
                                  or key in NO_SHADOW_KEYS))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


class Frame:
    """Local frame: +x forward, +y left, z up from oz; yaw is the heading in the world."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, x, y, self.oz + lz, self.yaw + yaw, s, sy, sz, pitch)

    def text(self, label, text, lx, ly, lz, yaw, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, text, x, y, self.oz + lz, self.yaw + yaw, size, color))

    def obb(self, x0, x1, y0, y1):
        cx, cy = self.w((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        return cx, cy, self.yaw, abs(x1 - x0) / 2.0, abs(y1 - y0) / 2.0

    def aabb(self, x0, x1, y0, y1):
        pts = [self.w(a, b) for a in (x0, x1) for b in (y0, y1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


_TEXT = [None]


def spawn_texts():
    if _TEXT[0] is None:
        _TEXT[0] = unreal.load_asset(TEXT_MAT) if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT) else False
        if _TEXT[0] is False:
            log(f"  {TEXT_MAT} missing: signs use the default text material")
            _TEXT[0] = None
    n = 0
    for label, text, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", text)
            except Exception:  # noqa: BLE001
                c.set_text(text)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            if _TEXT[0] is not None:
                c.set_editor_property("text_material", _TEXT[0])
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("signs", n)


def _light_common(a, c, label, intensity, radius, temp):
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("use_temperature", True)
    c.set_editor_property("temperature", float(temp))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")


def spot(label, p, target, cd, cone, radius=1100.0, temp=2700.0):
    if LIGHTS["spot"] >= MAX_SPOTS:
        skip("spotlight budget used up")
        return False
    try:
        rot = unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p), unreal.Vector(*target))
        a = ea.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(*p), rot)
        c = a.spot_light_component
        c.set_editor_property("outer_cone_angle", float(cone))
        c.set_editor_property("inner_cone_angle", float(cone) * 0.55)
        _light_common(a, c, label, cd, radius, temp)
        LIGHTS["spot"] += 1
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS["point"] >= MAX_POINTS:
        skip("point light budget used up")
        return False
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        _light_common(a, a.point_light_component, label, cd, radius, temp)
        LIGHTS["point"] += 1
        return True
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")
        return False


WARM = unreal.Color(r=255, g=214, b=165, a=255)

# ------------------------------------------------------------------ materials
LX = "/Game/City/StreetLife/"
SFM = "/Game/City/Storefronts/"
SFI = "/Game/City/Storefronts/MI/"
BD = "/Game/Bay/BoatsDetail/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "stone": (SFI + "MI_SF_StoneLight", "M_Hrwx_Stone", (0.70, 0.69, 0.66), 0.60, 0.0, 0.0),
    "planter": (LX + "M_Lifex_PlanterStone", "M_Hrwx_Planter", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "granite": (SFI + "MI_SF_BlackStone", "M_Hrwx_Granite", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "bmetal": (SFI + "MI_SF_BlackMetal", "M_Hrwx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_Hrwx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "brass": (SFM + "M_SF_BrassGold", "M_Hrwx_Brass", (0.55, 0.38, 0.16), 0.30, 1.0, 0.0),
    "glass": (SFI + "MI_SF_Glass", "M_Hrwx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "deck": (SFM + "M_SF_Deck", "M_Hrwx_Deck", (0.38, 0.38, 0.37), 0.70, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Hrwx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "led": (SFI + "MI_SF_WarmStrip", "M_Hrwx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "lens": (SFI + "MI_SF_WarmDisc", "M_Hrwx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (SFI + "MI_SF_Amber", "M_Hrwx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 2.5),
    "bottle": (SFM + "M_SF_Bottle", "M_Hrwx_Bottle", (0.10, 0.35, 0.12), 0.1, 0.0, 1.2),
    "soil": (LX + "M_Lifex_Soil", "M_Hrwx_Soil", (0.02, 0.02, 0.02), 0.95, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_s1", "M_Hrwx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_shrub_a", "M_Hrwx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Hrwx_CanvasCream", (0.6, 0.57, 0.5), 0.85, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Hrwx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_sage": (LX + "M_Lifex_UmbSage", "M_Hrwx_CanvasSage", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "hull_white": (BD + "M_Boatd_GelWhite", "M_Hrwx_GelWhite", (0.86, 0.87, 0.88), 0.20, 0.0, 0.0),
    "hull_navy": (BD + "M_Boatd_GelNavy", "M_Hrwx_GelNavy", (0.02, 0.035, 0.08), 0.18, 0.0, 0.0),
    "boat_steel": (BD + "M_Boatd_Stainless", "M_Hrwx_Stainless", (0.70, 0.71, 0.72), 0.18, 1.0, 0.0),
    # new: nothing on main fits
    "marble": (None, "M_Hrwx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "cushion_cream": (None, "M_Hrwx_CushionCream", (0.74, 0.72, 0.66), 0.90, 0.0, 0.0),
    "cushion_teal": (None, "M_Hrwx_CushionTeal", (0.05, 0.23, 0.26), 0.90, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit, opacity=None):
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
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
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


def build_materials():
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    # Translucent pieces the flat spec cannot express: rail glass (a clear sheet in a steel shoe, not a solid
    # block) and bottle shells over their glowing liquid cores (an opaque body hides the glow completely).
    M["rail_glass"] = make_mat("M_Hrwx_RailGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.18)
    M["bottle_amber"] = make_mat("M_Hrwx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    M["bottle_green"] = make_mat("M_Hrwx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
    M["liquid_amber"] = make_mat("M_Hrwx_LiquidAmber", (0.85, 0.45, 0.10), 0.3, 0.0, 3.0)
    M["liquid_green"] = make_mat("M_Hrwx_LiquidGreen", (0.10, 0.38, 0.16), 0.3, 0.0, 3.0)
    made += 5
    log(f"materials: {reused} reused, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ traces and checks
class World:
    """Line traces that skip this job's own pieces and HLOD stand-ins."""

    def __init__(self, clear):
        self.clear = clear
        self.world = clear.world

    def hit(self, p, q):
        ignore = []
        for _ in range(10):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(*p), unreal.Vector(*q),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            pt = t[5]
            a = t[9] if len(t) > 9 else None
            label = a.get_actor_label() if a is not None else ""
            if a is not None and (a.get_class().get_name().startswith("WorldPartitionHLOD") or "HLOD" in label
                                  or label.startswith(P)):
                ignore.append(a)
                continue
            return pt.x, pt.y, pt.z, label
        return None

    def down(self, x, y, z_top, z_bot):
        h = self.hit((x, y, z_top), (x, y, z_bot))
        return None if h is None else (h[2], h[3])


def blockers(clear, box, margin):
    out = []
    for i in clear._hits(box, margin):
        b, lb = clear.boxes[i]
        if lb.startswith(RW_OTHERS) and max(b[1] - b[0], b[3] - b[2]) > SMALL:
            continue
        out.append(lb)
    return out


def _obb_overlap(a, b):
    if a[5] >= b[6] or b[5] >= a[6]:
        return False

    def axes(o):
        r = math.radians(o[2])
        return ((math.cos(r), math.sin(r)), (-math.sin(r), math.cos(r)))

    def corners(o):
        (ux, uy), (vx, vy) = axes(o)
        return [(o[0] + sx * o[3] * ux + sy * o[4] * vx, o[1] + sx * o[3] * uy + sy * o[4] * vy)
                for sx in (-1, 1) for sy in (-1, 1)]

    ca, cb = corners(a), corners(b)
    for ax, ay in axes(a) + axes(b):
        pa = [ax * x + ay * y for x, y in ca]
        pb = [ax * x + ay * y for x, y in cb]
        if max(pa) <= min(pb) or max(pb) <= min(pa):
            return False
    return True


def own_clash(o):
    return any(_obb_overlap(o, q) for q in OWN)


def probe(W, f, x0, x1, y0, y1, z0, z1):
    """Line traces through a local box: anything solid inside (a chair, a post, a step) is a label."""
    x0, x1, y0, y1 = x0 + 3.0, x1 - 3.0, y0 + 3.0, y1 - 3.0
    if x1 <= x0 or y1 <= y0:
        return None
    xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    lines = (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)), ((x0, ym), (x1, ym)), ((xm, y0), (xm, y1)),
             ((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)))
    for z in (z0 + min(25.0, (z1 - z0) / 3.0), z0 + 0.8 * (z1 - z0)):
        for (ax, ay), (bx, by) in lines:
            pa, pb = f.w(ax, ay), f.w(bx, by)
            h = W.hit((pa[0], pa[1], f.oz + z), (pb[0], pb[1], f.oz + z))
            if h is not None:
                return h[3] or "something solid"
    for lx, ly in ((xm, ym), (x0 + 4, y0 + 4), (x0 + 4, y1 - 4), (x1 - 4, y0 + 4), (x1 - 4, y1 - 4)):
        px, py = f.w(lx, ly)
        h = W.hit((px, py, f.oz + z1), (px, py, f.oz + z0 + 4.0))
        if h is not None:
            return h[3] or "something overhead"
    return None


def spot_ok(clear, W, f, x0, x1, y0, y1, z0, z1, margin=8.0):
    """None when the local box of frame f (z0..z1 relative to f.oz) is free, else why not."""
    ax0, ax1, ay0, ay1 = f.aabb(x0, x1, y0, y1)
    if not (in_site(ax0, ay0) and in_site(ax1, ay1)):
        return "outside the River Walk"
    o = f.obb(x0, x1, y0, y1) + (f.oz + z0, f.oz + z1)
    if own_clash(o):
        return "one of this run's own pieces"
    b = blockers(clear, (ax0, ax1, ay0, ay1, f.oz + z0, f.oz + z1), margin)
    if b:
        return b[0]
    return probe(W, f, x0, x1, y0, y1, z0, z1)


def take(f, x0, x1, y0, y1, z0, z1):
    OWN.append(f.obb(x0, x1, y0, y1) + (f.oz + z0, f.oz + z1))


JOBS = (("rwr_", "job 54"), ("rwb_", "job 55"), ("rwl_", "job 56"), ("rwi_", "job 57"), ("rws_", "job 59"))


def reason(why):
    if " " in why:
        return why
    for p, job in JOBS:
        if why.startswith(p):
            return f"{job}'s {why[len(p):].split('_')[0] or 'piece'} in the way"
    return f"{why} in the way"


def flat_ground(W, f, pts, lo, hi, tol):
    """Trace each local point down; all must land between lo and hi (world z) within tol. Highest, or None."""
    zs = []
    for lx, ly in pts:
        x, y = f.w(lx, ly)
        h = W.down(x, y, hi + 120.0, lo - 150.0)
        if h is None or not (lo <= h[0] <= hi):
            return None
        zs.append(h[0])
    if max(zs) - min(zs) > tol:
        return None
    return max(zs)


def face_hit(W, f, ly, lz, reach):
    pa, pb = f.w(0.0, ly), f.w(reach, ly)
    h = W.hit((pa[0], pa[1], f.oz + lz), (pb[0], pb[1], f.oz + lz))
    if h is None:
        return None
    return math.hypot(h[0] - pa[0], h[1] - pa[1]), h[3]


def wall_frame(B, th, side, d, z):
    """Frame d cm off the wall line on the walkway, +x toward the wall (out of the river), +y along it."""
    o = side * (W_OFF - d)
    x, y = rp(th, o)
    yaw = nyaw(th, o) if side > 0 else nyaw(th, o) + 180.0
    return Frame(B, x, y, z, yaw)


# ------------------------------------------------------------------ furniture
def bar_stool(f, M, lx, ly, face=0.0):
    g = f.sub(lx, ly, face)
    g.cyl("stool_base", M["bmetal"], 0.0, 0.0, 0.0, 4.0, 20.0)
    g.cyl("stool_post", M["steel"], 0.0, 0.0, 4.0, 72.0, 2.5)
    g.cyl("stool_seat", M["cushion_teal"], 0.0, 0.0, 72.0, 80.0, 21.0)
    g.box("stool_foot", M["steel"], 0.0, 0.0, 25.0, 30.0, 3.0, 3.0)


def bottle_row(g, M, lx, y0, y1, z_base, step=22.0):
    """Lit bottles on a shelf: a translucent shell over a glowing liquid core, standing on the shelf top."""
    n = max(2, int(abs(y1 - y0) / step) + 1)
    for i in range(n):
        by = y0 + (y1 - y0) * i / max(n - 1, 1)
        shell = M["bottle_amber"] if i % 2 == 0 else M["bottle_green"]
        core = M["liquid_amber"] if i % 2 == 0 else M["liquid_green"]
        g.box("bottle_shell", shell, lx, by, z_base + 13.0, 8.0, 8.0, 26.0)
        g.box("bottle_core", core, lx, by, z_base + 11.0, 4.5, 4.5, 18.0)


def bar_run(f, M, lx, ly, length, face=0.0, backbar=True, rail=-1.0):
    """A bar counter along local y with an overhanging top, a foot rail on the serving side (rail = -x or
    +x, matching where the stools stand) and (optionally) a back-bar with lit bottles."""
    g = f.sub(lx, ly, face)
    hl = length / 2.0
    g.slab("bar_body", M["granite"], -38.0, 38.0, -hl, hl, 0.0, 104.0)
    g.slab("bar_top", M["marble"], -46.0, 46.0, -hl - 8.0, hl + 8.0, 104.0, 110.0)
    g.rod("bar_foot", M["brass"], (rail * 46.0, -hl + 10.0, 22.0), (rail * 46.0, hl - 10.0, 22.0), 3.0)
    for by in (-hl + 20.0, 0.0, hl - 20.0):
        g.box("bar_bracket", M["brass"], rail * 42.0, by, 22.0, 8.0, 3.0, 3.0)
    g.slab("bar_led", M["led"], 38.5, 41.0, -hl + 6.0, hl - 6.0, 88.0, 92.0)
    if backbar:
        g.slab("bar_back", M["granite"], 130.0, 165.0, -hl, hl, 0.0, 240.0)
        g.slab("bar_mirror", M["steel"], 127.0, 129.5, -hl + 4.0, hl - 4.0, 120.0, 230.0)
        for sz in (150.0, 190.0):
            g.slab("bar_shelf", M["glass"], 100.0, 132.0, -hl + 4.0, hl - 4.0, sz, sz + 3.0)
            bottle_row(g, M, 112.0, -hl + 12.0, hl - 12.0, sz + 3.0)


def lounge_sofa(f, M, lx, ly, face=0.0, cushion="cushion_cream"):
    g = f.sub(lx, ly, face)
    g.slab("sofa_base", M["granite"], -100.0, 100.0, -42.0, 42.0, 18.0, 46.0)
    g.slab("sofa_back", M["granite"], -100.0, 100.0, -42.0, -24.0, 46.0, 95.0)
    for sx in (-100.0, 82.0):
        g.slab("sofa_arm", M["granite"], sx, sx + 18.0, -42.0, 42.0, 46.0, 68.0)
    g.slab("sofa_cush", M[cushion], -80.0, -2.0, -22.0, 22.0, 46.0, 60.0)
    g.slab("sofa_cush", M[cushion], 2.0, 80.0, -22.0, 22.0, 46.0, 60.0)
    g.box("sofa_pillow", M["cushion_teal"], -50.0, -15.0, 73.0, 36.0, 14.0, 26.0)
    g.box("sofa_pillow", M["cushion_teal"], 50.0, 15.0, 73.0, 36.0, 14.0, 26.0, yaw=15.0)
    for sx, sy in ((-90.0, -32.0), (90.0, -32.0), (-90.0, 32.0), (90.0, 32.0)):
        g.box("sofa_leg", M["bmetal"], sx, sy, 9.0, 5.0, 5.0, 18.0)


def lounge_chair(f, M, lx, ly, face=0.0):
    g = f.sub(lx, ly, face)
    g.slab("lchair_seat", M["granite"], -32.0, 32.0, -30.0, 30.0, 20.0, 44.0)
    g.slab("lchair_back", M["granite"], -32.0, 32.0, -30.0, -14.0, 44.0, 92.0)
    g.slab("lchair_cush", M["cushion_cream"], -27.0, 27.0, -12.0, 26.0, 44.0, 56.0)
    for sx, sy in ((-26.0, -24.0), (26.0, -24.0), (-26.0, 24.0), (26.0, 24.0)):
        g.box("lchair_leg", M["bmetal"], sx, sy, 10.0, 4.0, 4.0, 20.0)


def coffee_table(f, M, lx, ly, l=110.0, w=60.0, face=0.0):
    g = f.sub(lx, ly, face)
    g.slab("table_top", M["marble"], -l / 2.0, l / 2.0, -w / 2.0, w / 2.0, 36.0, 40.0)
    g.slab("table_edge", M["marble"], -l / 2.0 - 0.6, l / 2.0 + 0.6, -w / 2.0 - 0.6, w / 2.0 + 0.6,
           34.8, 39.4)
    for sx, sy in ((-l / 2.0 + 8.0, -w / 2.0 + 8.0), (l / 2.0 - 8.0, -w / 2.0 + 8.0),
                   (-l / 2.0 + 8.0, w / 2.0 - 8.0), (l / 2.0 - 8.0, w / 2.0 - 8.0)):
        g.box("table_leg", M["bmetal"], sx, sy, 18.0, 4.0, 4.0, 36.0)


def bistro_set(f, M, lx, ly, face=0.0):
    g = f.sub(lx, ly, face)
    g.cyl("bist_base", M["bmetal"], 0.0, 0.0, 0.0, 4.0, 26.0)
    g.cyl("bist_post", M["bmetal"], 0.0, 0.0, 4.0, 70.0, 3.0)
    g.cyl("bist_top", M["marble"], 0.0, 0.0, 70.0, 74.0, 45.0)
    g.cyl("bist_candle", M["lens"], 0.0, 0.0, 74.0, 82.0, 4.0)
    for s in (-1.0, 1.0):
        c = g.sub(s * 75.0, 0.0, 90.0 if s < 0 else -90.0)
        c.slab("bist_seat", M["bmetal"], -20.0, 20.0, -20.0, 20.0, 44.0, 48.0)
        c.slab("bist_back", M["bmetal"], -20.0, 20.0, -20.0, -16.0, 48.0, 92.0)
        for sx, sy in ((-17.0, -17.0), (17.0, -17.0), (-17.0, 17.0), (17.0, 17.0)):
            c.box("bist_leg", M["bmetal"], sx, sy, 22.0, 2.5, 2.5, 44.0)


def umbrella(f, M, lx, ly, mat="canvas_cream", face=0.0):
    g = f.sub(lx, ly, face)
    g.cyl("umb_pole", M["bmetal"], 0.0, 0.0, 0.0, 260.0, 4.0)
    g.cyl("umb_base", M["granite"], 0.0, 0.0, 0.0, 12.0, 32.0)
    g.ell("umb_canopy", M[mat], 0.0, 0.0, 262.0, 170.0, 170.0, 42.0)
    g.cyl("umb_cap", M[mat], 0.0, 0.0, 300.0, 318.0, 12.0)
    # Bulbs hang on short cords just under the canopy skin (its underside sits at ~232 cm at this
    # radius); inside the solid they would be buried and invisible.
    for k in range(8):
        a = math.radians(k * 45.0)
        bx, by = 120.0 * math.cos(a), 120.0 * math.sin(a)
        g.cyl("wire_cord", M["bmetal"], bx, by, 229.0, 234.0, 1.0)
        g.ell("bulb", M["bulb"], bx, by, 224.0, 5.0, 5.0, 5.0)


def pergola(f, M, lx0, lx1, ly0, ly1, h=300.0):
    """An open pergola over the rectangle, posts at the corners, slatted top, bulbs under."""
    cx0, cx1 = min(lx0, lx1), max(lx0, lx1)
    cy0, cy1 = min(ly0, ly1), max(ly0, ly1)
    nx = max(2, int((cx1 - cx0) / 350.0) + 1)
    for ix in range(nx):
        px = cx0 + (cx1 - cx0) * ix / max(nx - 1, 1)
        for py in (cy0, cy1):
            f.box("perg_post", M["bmetal"], px, py, h / 2.0, 14.0, 14.0, h)
    for py in (cy0, cy1):
        f.box("perg_beam", M["bmetal"], (cx0 + cx1) / 2.0, py, h + 7.0, (cx1 - cx0) + 30.0, 12.0, 14.0)
    x = cx0 + 15.0
    while x < cx1 - 10.0:
        f.box("perg_slat", M["deck"], x, (cy0 + cy1) / 2.0, h + 17.0, 10.0, (cy1 - cy0) + 20.0, 6.0)
        x += 42.0
    # One wire down the middle carries the bulbs so they read as a hung string, not floating dots.
    f.rod("wire", M["bmetal"], (cx0, (cy0 + cy1) / 2.0, h - 7.0),
          (cx1, (cy0 + cy1) / 2.0, h - 7.0), 1.6)
    n = max(3, int((cx1 - cx0) / 90.0))
    for i in range(n):
        bx = cx0 + 20.0 + i * (cx1 - cx0 - 40.0) / max(n - 1, 1)
        f.ell("bulb", M["bulb"], bx, (cy0 + cy1) / 2.0, h - 12.0, 5.0, 5.0, 5.0)


def string_line(B, M, p, q, sag=70.0, step=95.0):
    """Wire with a sag between world points p and q, warm bulbs along it. Returns bulb count."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    ln = math.sqrt(dx * dx + dy * dy)
    if ln < 50.0:
        return 0
    n = max(2, int(ln / step))
    prev = None
    bulbs = 0
    fb = Frame(B, 0.0, 0.0, 0.0)
    for i in range(n + 1):
        t = i / n
        x, y = p[0] + dx * t, p[1] + dy * t
        z = p[2] + dz * t - sag * 4.0 * t * (1.0 - t)
        cur = (x, y, z)
        if prev is not None:
            fb.rod("wire", M["bmetal"], prev, cur, 1.6)
        if 0 < i < n:
            B.ell("bulb", M["bulb"], x, y, z - 9.0, 5.0, 5.0, 6.0)
            bulbs += 1
        prev = cur
    return bulbs


def lantern_post(f, M, lx, ly, h=260.0):
    f.box("lant_post", M["bmetal"], lx, ly, h / 2.0, 9.0, 9.0, h)
    f.box("lant_cap", M["bmetal"], lx, ly, h + 4.0, 26.0, 26.0, 8.0)
    f.box("lant_glass", M["lens"], lx, ly, h - 20.0, 16.0, 16.0, 40.0)


def planter_box(f, M, lx, ly, l=150.0, face=0.0, palm=False):
    g = f.sub(lx, ly, face)
    g.slab("plant_wall", M["planter"], -l / 2.0, l / 2.0, -28.0, 28.0, 0.0, 55.0)
    g.slab("plant_rim", M["stone"], -l / 2.0 - 3.0, l / 2.0 + 3.0, -31.0, 31.0, 55.0, 60.0)
    g.slab("plant_soil", M["soil"], -l / 2.0 + 5.0, l / 2.0 - 5.0, -23.0, 23.0, 48.0, 53.0)
    if palm:
        g.mesh("palm", PALM, None, 0.0, 0.0, 50.0)
        return
    rng = random.Random(int(abs(lx * 3 + ly * 5) + l) % (2 ** 31))
    n = max(3, int(l / 45.0))
    for i in range(n):
        bx = -l / 2.0 + 15.0 + i * (l - 30.0) / max(n - 1, 1)
        r = 22.0 + rng.random() * 12.0
        g.ell("leaf", M["leaf"] if i % 2 == 0 else M["leaf2"], bx, (rng.random() - 0.5) * 20.0,
              78.0 + rng.random() * 14.0, r, r * 0.85, r * 0.75)


def fire_pit(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("fire_ring", M["stone"], 0.0, 0.0, 0.0, 48.0, 68.0)
    g.cyl("fire_inner", M["granite"], 0.0, 0.0, 40.0, 44.0, 52.0)
    g.cyl("flame", M["flame"], 0.0, 0.0, 42.0, 66.0, 36.0)
    for k in range(10):
        a = math.radians(k * 36.0)
        r = 42.0 + (2.0 if k % 2 == 0 else -2.0)
        g.ell("flame_coal", M["flame"], r * math.cos(a), r * math.sin(a), 48.0,
              8.0, 7.0, 6.0)
    for k in range(4):
        a = math.radians(k * 90.0 + 45.0)
        lounge_chair(g, M, 150.0 * math.cos(a), 150.0 * math.sin(a), face=math.degrees(a) + 180.0)


def glass_rail(f, M, x0, x1, y0, y1, z_base, h=105.0):
    """Glass balustrade in a steel shoe: glass butted post to shoe to handrail, no floating gaps. Along x
    at y0 when x0 != x1, along y at x0 when x0 == x1. Base sits on the deck top."""
    glass = M.get("rail_glass", M["glass"])
    if x0 == x1:
        n = max(2, int(abs(y1 - y0) / 150.0) + 1)
        for i in range(n):
            py = y0 + (y1 - y0) * i / (n - 1)
            f.box("rail_post", M["bmetal"], x0, py, z_base + h / 2.0, 6.0, 6.0, h)
        f.box("rail_shoe", M["bmetal"], x0, (y0 + y1) / 2.0, z_base + 4.0, 8.0, abs(y1 - y0), 8.0)
        f.box("rail_top", M["bmetal"], x0, (y0 + y1) / 2.0, z_base + h + 2.5, 8.0, abs(y1 - y0), 5.0)
        f.box("rail_glass", glass, x0, (y0 + y1) / 2.0, z_base + 8.0 + (h - 8.0) / 2.0, 1.4,
              abs(y1 - y0) - 6.0, h - 8.0)
        return
    n = max(2, int(abs(x1 - x0) / 150.0) + 1)
    for i in range(n):
        px = x0 + (x1 - x0) * i / (n - 1)
        f.box("rail_post", M["bmetal"], px, y0, z_base + h / 2.0, 6.0, 6.0, h)
    f.box("rail_shoe", M["bmetal"], (x0 + x1) / 2.0, y0, z_base + 4.0, abs(x1 - x0), 8.0, 8.0)
    f.box("rail_top", M["bmetal"], (x0 + x1) / 2.0, y0, z_base + h + 2.5, abs(x1 - x0), 8.0, 5.0)
    f.box("rail_glass", glass, (x0 + x1) / 2.0, y0, z_base + 8.0 + (h - 8.0) / 2.0, abs(x1 - x0) - 6.0,
          1.4, h - 8.0)


def sign_panel(f, M, label, name, lx, ly, face=0.0, h=250.0, w=260.0):
    g = f.sub(lx, ly, face)
    for s in (-1.0, 1.0):
        g.box("sign_post", M["bmetal"], s * (w / 2.0 - 8.0), 0.0, h / 2.0, 8.0, 8.0, h)
    g.box("sign_cap", M["bmetal"], 0.0, 0.0, h + 2.5, w + 8.0, 14.0, 5.0)
    g.slab("sign_back", M["granite"], -w / 2.0, w / 2.0, -5.0, 5.0, h - 70.0, h)
    g.slab("sign_glow", M["led"], -w / 2.0 + 6.0, w / 2.0 - 6.0, 5.5, 8.5, h - 64.0, h - 6.0)
    g.text(label, name, 0.0, 9.0, h - 38.0, 90.0, 30.0, WARM)


# ------------------------------------------------------------------ main
def main():
    for a in [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]:
        ea.destroy_actor(a)
    log(f"removed own {P}* actors (idempotent re-run)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    W = World(clear)
    B = Batch()
    M = build_materials()
    built = []

    # ---- 1. MIRAGE: floating deck bar on the inlet, seats facing the falls ----
    try:
        cx, cy = 8300.0, -13500.0
        oz = INLET_Z + 60.0  # deck top, 60 cm over the inlet water
        f = Frame(B, cx, cy, oz, -90.0)  # +x faces south, down the inlet to the falls
        ok = True
        for lx, ly in ((-550, -300), (550, -300), (-550, 300), (550, 300), (0, 0)):
            x, y = f.w(lx, ly)
            if not in_site(x, y):
                ok = False
            h = W.down(x, y, INLET_Z + 200.0, INLET_Z - 600.0)
            if h is None or not (INLET_Z - 60.0 <= h[0] <= INLET_Z + 30.0):
                ok = False
        why = spot_ok(clear, W, f, -580.0, 580.0, -330.0, 330.0, -120.0, 420.0)
        if not ok:
            log("skip MIRAGE floating bar: no inlet water under the deck corners")
            skip("MIRAGE: no water")
        elif why:
            log(f"skip MIRAGE floating bar: {reason(why)}")
            skip(f"MIRAGE: {why}")
        else:
            for sx in (-420.0, 420.0):
                f.slab("float", M["granite"], sx - 90.0, sx + 90.0, -280.0, 280.0, -110.0, -70.0)
            f.slab("float_deckbeam", M["bmetal"], -500.0, 500.0, -260.0, 260.0, -20.0, -8.0)
            f.slab("float_deck", M["deck"], -550.0, 550.0, -300.0, 300.0, -8.0, 0.0)
            f.slab("float_trim", M["brass"], -550.0, 550.0, -300.0, -292.0, 0.0, 6.0)
            f.slab("float_trim", M["brass"], -550.0, 550.0, 292.0, 300.0, 0.0, 6.0)
            for sx, sy in ((-500.0, -250.0), (500.0, -250.0), (-500.0, 250.0), (500.0, 250.0)):
                f.cyl("float_pile", M["bmetal"], sx, sy, -700.0, 0.0, 9.0)
                f.box("float_cleat", M["steel"], sx, sy, 4.0, 22.0, 8.0, 8.0)
            bar_run(f, M, -260.0, 0.0, 420.0, rail=1.0)
            for i in range(4):
                bar_stool(f, M, -195.0, -150.0 + i * 100.0, face=180.0)
            lounge_sofa(f, M, 220.0, -120.0, face=-90.0)
            lounge_chair(f, M, 220.0, 130.0, face=-90.0)
            coffee_table(f, M, 220.0, 30.0)
            umbrella(f, M, 380.0, -160.0, "canvas_navy")
            umbrella(f, M, 380.0, 160.0, "canvas_navy")
            planter_box(f, M, 440.0, 0.0, l=200.0)
            lantern_post(f, M, -520.0, -270.0)
            lantern_post(f, M, -520.0, 270.0)
            glass_rail(f, M, -550.0, 550.0, -300.0, -300.0, 0.0)
            glass_rail(f, M, -550.0, 550.0, 300.0, 300.0, 0.0)
            glass_rail(f, M, 550.0, 550.0, -300.0, 300.0, 0.0)
            for s in (-1.0, 1.0):
                f.box("float_mast", M["bmetal"], 480.0, s * 280.0, 170.0, 10.0, 10.0, 340.0)
            p0 = f.w(480.0, -280.0)
            p1 = f.w(480.0, 280.0)
            string_line(B, M, (p0[0], p0[1], oz + 300.0), (p1[0], p1[1], oz + 300.0), sag=90.0)
            sign_panel(f, M, "sign_mirage", "MIRAGE", -420.0, 0.0, face=180.0)
            bp = f.w(-260.0, 0.0)
            spot("mirage_bar", (bp[0], bp[1], oz + 360.0), (bp[0], bp[1], oz + 60.0), 60.0, 55.0)
            lp = f.w(100.0, 0.0)
            point_light("mirage_glow", lp[0], lp[1], oz + 260.0, 40.0, 1400.0)
            take(f, -580.0, 580.0, -330.0, 330.0, -120.0, 420.0)
            ax0, ax1, ay0, ay1 = f.aabb(-580.0, 580.0, -330.0, 330.0)
            clear.claim(ax0, ax1, ay0, ay1, INLET_Z - 120.0, INLET_Z + 480.0)
            built.append("MIRAGE floating deck bar on the inlet")
            count("places")
    except Exception:  # noqa: BLE001
        log(f"MIRAGE failed:\n{traceback.format_exc()}")
        skip("MIRAGE failed")

    # ---- 2-6. walkway bars and lounges ----
    # (name, start theta, side, kind, sweep direction); the frame sits 220 cm off the wall line, +x to the wall
    WALKWAY_SPOTS = [
        ("EMBER & FALLS", 80.0, 1, "bar", 1.0),
        ("MISTLINE", 100.0, 1, "bar", -1.0),
        ("COVE NOIR", 150.0, 1, "lounge", 1.0),
        ("STILLWATER", 222.0, 1, "lounge", 1.0),
        ("ISLE & IVY", 318.0, -1, "lounge", -1.0),
    ]
    for name, th0, side, kind, step in WALKWAY_SPOTS:
        slug = "sign_" + name.lower().replace(" ", "_").replace("&", "and")
        try:
            done = False
            th = th0
            for _ in range(14):
                if not near_keepout(th, side, W_OFF, extra=480.0):
                    f = wall_frame(B, th, side, 220.0, WALK_Z + 2.0)
                    if kind == "bar":
                        pts = ((-130, -150), (200, -150), (-130, 150), (200, 150))
                        box = (-140.0, 210.0, -150.0, 150.0)
                    else:
                        # Same footprint by measurement (sideboard to 184, planters to 190, sign panel
                        # to 205 once it faces along the walkway); stated, not inherited from the bar.
                        pts = ((-130, -150), (200, -150), (-130, 150), (200, 150))
                        box = (-140.0, 210.0, -150.0, 150.0)
                    gz = flat_ground(W, f, pts, WALK_Z - 30.0, WALK_Z + 34.0, 24.0)
                    fh = face_hit(W, f, 0.0, 150.0, 700.0)
                    wall_ok = fh is not None and fh[1].startswith(("rwl_", "rwi_", "rwb_"))
                    why = spot_ok(clear, W, f, box[0], box[1], box[2], box[3], 0.0, 330.0)
                    if gz is not None and wall_ok and not why:
                        if kind == "bar":
                            bar_run(f, M, 0.0, 0.0, 200.0)
                            for i in range(3):
                                bar_stool(f, M, -75.0, -70.0 + i * 70.0, face=0.0)
                            for s in (-120.0, 120.0):
                                f.box("shade_post", M["bmetal"], 185.0, s, 120.0, 8.0, 8.0, 240.0)
                            f.slab("shade_top", M["canvas_cream"], 148.0, 208.0, -140.0, 140.0, 246.0, 252.0)
                            f.rod("wire", M["bmetal"], (185.0, -120.0, 244.0), (185.0, 120.0, 244.0), 1.6)
                            for i in range(5):
                                f.ell("bulb", M["bulb"], 185.0, -100.0 + i * 50.0, 238.0, 5.0, 5.0, 5.0)
                            planter_box(f, M, 100.0, -120.0, l=50.0)
                            planter_box(f, M, 100.0, 120.0, l=50.0)
                            lantern_post(f, M, -120.0, -130.0)
                            lantern_post(f, M, 150.0, 130.0)
                            # Faces along the walkway: facing the water ran the 140 cm panel past the
                            # cleared box into the wall line.
                            sign_panel(f, M, slug, name, 200.0, 0.0, face=90.0, h=230.0, w=140.0)
                            q0, q1 = f.w(-120.0, -130.0), f.w(150.0, 130.0)
                            string_line(B, M, (q0[0], q0[1], WALK_Z + 262.0),
                                        (q1[0], q1[1], WALK_Z + 262.0), sag=45.0)
                        else:
                            lounge_sofa(f, M, 40.0, 0.0, face=90.0)
                            lounge_chair(f, M, -60.0, -80.0, face=90.0)
                            lounge_chair(f, M, -60.0, 80.0, face=90.0)
                            coffee_table(f, M, -100.0, 0.0, l=60.0)
                            umbrella(f, M, -100.0, 90.0, "canvas_cream")
                            f.slab("bar_side", M["granite"], 140.0, 180.0, -60.0, 60.0, 0.0, 90.0)
                            f.slab("bar_sidetop", M["marble"], 136.0, 184.0, -64.0, 64.0, 90.0, 94.0)
                            f.slab("bar_sideled", M["led"], 181.0, 183.0, -54.0, 54.0, 70.0, 74.0)
                            bottle_row(f, M, 150.0, -50.0, 50.0, 94.0)
                            bottle_row(f, M, 165.0, -50.0, 50.0, 94.0)
                            for s in (-30.0, 30.0):
                                bar_stool(f, M, 110.0, s, face=0.0)
                            planter_box(f, M, 160.0, -115.0, l=60.0)
                            planter_box(f, M, 160.0, 115.0, l=60.0)
                            lantern_post(f, M, -120.0, -130.0)
                            lantern_post(f, M, 195.0, 130.0)
                            sign_panel(f, M, slug, name, 200.0, 0.0, face=90.0, h=230.0, w=160.0)
                            q0, q1 = f.w(-120.0, -130.0), f.w(195.0, 130.0)
                            string_line(B, M, (q0[0], q0[1], WALK_Z + 262.0),
                                        (q1[0], q1[1], WALK_Z + 262.0), sag=45.0)
                        wx, wy = f.w(0.0, 0.0)
                        spot(slug + "_spot", (wx, wy, WALK_Z + 302.0), (wx, wy, WALK_Z + 42.0), 45.0, 50.0)
                        take(f, box[0], box[1], box[2], box[3], 0.0, 330.0)
                        ax0, ax1, ay0, ay1 = f.aabb(box[0], box[1], box[2], box[3])
                        clear.claim(ax0, ax1, ay0, ay1, WALK_Z, WALK_Z + 332.0)
                        built.append(f"{name} waterside {kind} at theta {th:.0f}")
                        count("places")
                        done = True
                        break
                th += 2.0 * step
                if th < 0.0:
                    th += 360.0
                if th >= 360.0:
                    th -= 360.0
            if not done:
                log(f"skip {name}: no clear walkway stretch near theta {th0:.0f}")
                skip(f"{name}: walkway full")
        except Exception:  # noqa: BLE001
            log(f"{name} failed:\n{traceback.format_exc()}")
            skip(f"{name} failed")

    # ---- 7. HALO GARDEN: island plaza lounge ----
    try:
        done = False
        ia, ib = DP.ring(DP.RING["island_ring"])
        cx0, cy0 = DP.ISLAND_LANDMARK
        for r in (3400.0, 4200.0, 5000.0):
            for deg in range(0, 360, 12):
                a = math.radians(deg)
                x, y = cx0 + r * math.cos(a) * 0.9, cy0 + r * math.sin(a) * 0.9
                ex = (x - cx0) / (ia - 400.0)
                ey = (y - cy0) / (ib - 400.0)
                if ex * ex + ey * ey > 1.0:
                    continue
                f = Frame(B, x, y, G, yaw=float(deg) + 90.0)
                gz = flat_ground(W, f, ((-420, -320), (420, -320), (-420, 320), (420, 320)),
                                 G - 40.0, G + 40.0, 30.0)
                if gz is None:
                    continue
                f.oz = gz
                why = spot_ok(clear, W, f, -450.0, 450.0, -350.0, 350.0, 0.0, 340.0)
                if why:
                    continue
                f.slab("plaza_deck", M["stone"], -420.0, 420.0, -320.0, 320.0, 0.0, 10.0)
                f.slab("plaza_band", M["granite"], -420.0, 420.0, -320.0, -300.0, 10.0, 12.0)
                f.slab("plaza_band", M["granite"], -420.0, 420.0, 300.0, 320.0, 10.0, 12.0)
                g = f.sub(0.0, 0.0, dz=12.0)
                pergola(g, M, -330.0, 330.0, -240.0, -40.0, h=300.0)
                bar_run(g, M, -140.0, -140.0, 380.0, face=0.0, rail=1.0)
                for i in range(4):
                    bar_stool(g, M, -75.0, -280.0 + i * 95.0, face=0.0)
                lounge_sofa(g, M, 180.0, 120.0, face=180.0, cushion="cushion_teal")
                lounge_chair(g, M, 180.0, -160.0, face=0.0)
                coffee_table(g, M, 180.0, -20.0)
                fire_pit(g, M, -250.0, 160.0)
                planter_box(g, M, -370.0, -220.0, l=120.0, palm=True)
                planter_box(g, M, 370.0, 280.0, l=120.0)
                planter_box(g, M, 370.0, -280.0, l=120.0)
                sign_panel(g, M, "sign_halo", "HALO GARDEN", 0.0, 310.0, face=0.0)
                px, py = g.w(-330.0, -240.0), g.w(330.0, -240.0)
                string_line(B, M, (px[0], px[1], gz + 296.0), (py[0], py[1], gz + 296.0), sag=55.0)
                bp = g.w(-140.0, -140.0)
                spot("halo_bar", (bp[0], bp[1], gz + 342.0), (bp[0], bp[1], gz + 72.0), 60.0, 55.0)
                fp = g.w(-250.0, 160.0)
                point_light("halo_fire", fp[0], fp[1], gz + 172.0, 30.0, 1000.0)
                take(g, -450.0, 450.0, -350.0, 350.0, 0.0, 340.0)
                ax0, ax1, ay0, ay1 = g.aabb(-450.0, 450.0, -350.0, 350.0)
                clear.claim(ax0, ax1, ay0, ay1, gz, gz + 352.0)
                built.append("HALO GARDEN island plaza lounge")
                count("places")
                done = True
                break
            if done:
                break
        if not done:
            log("skip HALO GARDEN: no clear plaza paving found")
            skip("HALO GARDEN: plaza full")
    except Exception:  # noqa: BLE001
        log(f"HALO GARDEN failed:\n{traceback.format_exc()}")
        skip("HALO GARDEN failed")

    # ---- 8. THE OVERLOOK: bank-top terrace by the west plaza ----
    try:
        done = False
        for th in [178.0 + i * 1.5 for i in range(12)]:
            for off in (2600.0, 3200.0, 3800.0, 4400.0, 5000.0):
                x, y = rp(th, off)
                f = Frame(B, x, y, G, yaw=nyaw(th, off))  # +x inland; the river lies toward -x
                gz = flat_ground(W, f, ((-400, -300), (400, -300), (-400, 300), (400, 300)),
                                 G - 50.0, G + 50.0, 40.0)
                if gz is None:
                    continue
                f.oz = gz
                why = spot_ok(clear, W, f, -430.0, 430.0, -330.0, 330.0, 0.0, 360.0)
                if why:
                    continue
                f.slab("terr_deck", M["stone"], -400.0, 400.0, -300.0, 300.0, 0.0, 12.0)
                f.slab("terr_band", M["brass"], -400.0, -388.0, -300.0, 300.0, 12.0, 14.0)
                g = f.sub(0.0, 0.0, dz=12.0)
                pergola(g, M, -320.0, 320.0, 60.0, 260.0, h=310.0)
                bar_run(g, M, 0.0, 160.0, 200.0)
                for i in range(3):
                    bar_stool(g, M, -65.0, 90.0 + i * 70.0, face=0.0)
                lounge_sofa(g, M, 200.0, -150.0, face=90.0)
                coffee_table(g, M, 110.0, -150.0)
                lounge_chair(g, M, 200.0, 120.0, face=90.0)
                lounge_chair(g, M, 200.0, 210.0, face=90.0)
                umbrella(g, M, 110.0, -240.0, "canvas_cream")
                planter_box(g, M, -340.0, -200.0, l=100.0)
                planter_box(g, M, -340.0, 0.0, l=100.0)
                planter_box(g, M, -340.0, 200.0, l=100.0, palm=True)
                planter_box(g, M, 330.0, 200.0, l=120.0)
                glass_rail(g, M, -400.0, -400.0, -300.0, 300.0, 0.0)
                lantern_post(g, M, -350.0, 260.0)
                lantern_post(g, M, 350.0, 260.0)
                q0, q1 = g.w(-350.0, 260.0), g.w(350.0, 260.0)
                string_line(B, M, (q0[0], q0[1], gz + 272.0), (q1[0], q1[1], gz + 272.0), sag=55.0)
                sign_panel(g, M, "sign_overlook", "THE OVERLOOK", 330.0, 180.0, face=-90.0, w=240.0)
                bp = g.w(0.0, 160.0)
                spot("overlook_bar", (bp[0], bp[1], gz + 352.0), (bp[0], bp[1], gz + 72.0), 60.0, 55.0)
                take(g, -430.0, 430.0, -330.0, 330.0, 0.0, 360.0)
                ax0, ax1, ay0, ay1 = g.aabb(-430.0, 430.0, -330.0, 330.0)
                clear.claim(ax0, ax1, ay0, ay1, gz, gz + 372.0)
                built.append(f"THE OVERLOOK bank-top terrace at theta {th:.0f}")
                count("places")
                done = True
                break
            if done:
                break
        if not done:
            log("skip THE OVERLOOK: no clear street ground by the west plaza")
            skip("THE OVERLOOK: no ground")
    except Exception:  # noqa: BLE001
        log(f"THE OVERLOOK failed:\n{traceback.format_exc()}")
        skip("THE OVERLOOK failed")

    # ---- 9. HIGHWATER: bank-top terrace east of the inlet ----
    try:
        done = False
        for gy in range(-15200, -12200, 400):
            for gx in (9600.0, 10100.0, 10600.0, 11100.0):
                if not in_site(gx, gy):
                    continue
                f = Frame(B, gx, gy, G, yaw=180.0)  # +x faces west, down to the inlet water
                gz = flat_ground(W, f, ((-400, -300), (400, -300), (-400, 300), (400, 300)),
                                 G - 50.0, G + 50.0, 40.0)
                if gz is None:
                    continue
                f.oz = gz
                why = spot_ok(clear, W, f, -430.0, 430.0, -330.0, 330.0, 0.0, 360.0)
                if why:
                    continue
                f.slab("terr_deck", M["stone"], -400.0, 400.0, -300.0, 300.0, 0.0, 12.0)
                f.slab("terr_band", M["brass"], 388.0, 400.0, -300.0, 300.0, 12.0, 14.0)
                g = f.sub(0.0, 0.0, dz=12.0)
                bar_run(g, M, 160.0, 0.0, 400.0)
                for i in range(4):
                    bar_stool(g, M, 95.0, -140.0 + i * 95.0, face=0.0)
                lounge_sofa(g, M, -180.0, -120.0, face=-90.0, cushion="cushion_teal")
                lounge_chair(g, M, -180.0, 150.0, face=-90.0)
                coffee_table(g, M, -180.0, 20.0)
                umbrella(g, M, -260.0, -120.0, "canvas_navy")
                bistro_set(g, M, -295.0, 80.0, face=0.0)
                planter_box(g, M, 350.0, 200.0, l=140.0, palm=True)
                planter_box(g, M, 350.0, -200.0, l=140.0)
                planter_box(g, M, -100.0, 280.0, l=140.0)
                glass_rail(g, M, 400.0, 400.0, -300.0, 300.0, 0.0)
                g.box("terr_mast", M["bmetal"], 320.0, -260.0, 155.0, 10.0, 10.0, 310.0)
                g.box("terr_mast", M["bmetal"], 320.0, 260.0, 155.0, 10.0, 10.0, 310.0)
                q0, q1 = g.w(320.0, -260.0), g.w(320.0, 260.0)
                string_line(B, M, (q0[0], q0[1], gz + 322.0), (q1[0], q1[1], gz + 322.0), sag=55.0)
                sign_panel(g, M, "sign_highwater", "HIGHWATER", 330.0, -180.0, face=90.0, w=240.0)
                bp = g.w(160.0, 0.0)
                spot("highwater_bar", (bp[0], bp[1], gz + 352.0), (bp[0], bp[1], gz + 72.0), 60.0, 55.0)
                take(g, -430.0, 430.0, -330.0, 330.0, 0.0, 360.0)
                ax0, ax1, ay0, ay1 = g.aabb(-430.0, 430.0, -330.0, 330.0)
                clear.claim(ax0, ax1, ay0, ay1, gz, gz + 372.0)
                built.append(f"HIGHWATER bank-top terrace at ({gx:.0f},{gy:.0f})")
                count("places")
                done = True
                break
            if done:
                break
        if not done:
            log("skip HIGHWATER: no clear street ground over the inlet path")
            skip("HIGHWATER: no ground")
    except Exception:  # noqa: BLE001
        log(f"HIGHWATER failed:\n{traceback.format_exc()}")
        skip("HIGHWATER failed")

    B.flush()
    spawn_texts()
    log(f"places built: {len(built)}")
    for b in built:
        log(f"  + {b}")
    log(f"lights: {LIGHTS['spot']} spots, {LIGHTS['point']} points")
    log(f"counts: {placed}")
    log(f"skips: {SKIPS}")


try:
    main()
except Exception:
    log(traceback.format_exc())
finally:
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
        fh.write("\n".join(L) + "\n")
