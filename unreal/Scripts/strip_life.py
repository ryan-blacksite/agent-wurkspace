"""Job 124 `fix_strip_life`: review fixes on job 88 `strip_life.py` (base: main, same prefix `stl_`).

SWARM.md fix list, word for word:
"(a) taxis, the limo loop and travel lanes face the wrong way. We drive on the right as `street_traffic.py`
does: +x traffic on the +y (north) half of the street. (b) palm checks and claims cover only 200 x 200 cm;
cover the frond reach (fronds 300-380 cm plus lean)."

What changes, and nothing else:
- (a) eastbound (+x, yaw 0) cars, taxis and limos now run on the north half (LANE_E/PARK_N), westbound
  (yaw 180) on the south half (LANE_W/PARK_S); the limo row test now treats S5 as the south side
  (ROWS_OUT S5 is south of the boulevard, S4 north of it), and each row's marquee stands on its own
  side's sidewalk (S4 north, S5 south; the old test had them swapped).
- (b) palm clearance/claim boxes grow from 200 cm to PALM_BOX 900 cm squares, covering the 300-380 cm
  fronds plus lean (~430 cm worst case); the grade check stays on the 200 cm trunk base.

SWARM.md job table, row 88, word for word:
"The Strip street life: lit fountains running, invented marquee signs, taxis and limos, median palms"

SWARM.md, "## 36. The Strip (theme for job 36, plus 64 and 65)", word for word (the ground this stands on):
"**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent back.
The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge avenue.
Hotels on the S4 and S5 blocks face it, set back behind **fountain lakes** (a long pool between the hotel and the sidewalk,
with fountain heads in rows; they don't need to dance yet), lit porte-cocheres, marquee signs, a few low lit malls and
clubs between."

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", word for word (the layer that binds this job):
"2. **Streets and blocks (87-93):** street life, parks and buses on top of the buildings. Stand everything on
`clear.ground(x, y)`, stay off the asphalt except parked and moving cars, and keep kerbs and crossings clear."

What it builds (label prefix `stl_`, folder `City/Outskirts/South/Life`; engine shapes and existing materials only,
no new assets). Everything stays on the boulevard street land (sidewalks and parking lanes), x -88000..-7500,
y -49500..-46500:
  lit fountains: compact round bubbler basins on the sidewalks (a seat-height stone ring, black floor, lit water,
      bubbler jets with foam, a taller centre jet, mist, underwater glow and one cool point light each).
  marquee signs: 6-7 m sidewalk blade pylons running along the street, faces to the road and the walk (stone base,
      twin steel columns, a glowing cabinet with a neon border and chase bulbs, an invented name on both faces,
      a screen kiosk below, uplights).
  taxis and limos: white/silver taxis with lit roof signs parked at both kerbs (right-hand sides for their
      direction) plus TAXI stand totems, long black stretch limos waiting by the boulevard block frontages, and a
      few more cars out in the travel lanes reading as traffic. All static instances; motion comes from a later pass.
  median palms: the boulevard is a plain cross street with no tram median (only tram roads get one), so the palms go
      as uplit royal-palm rows in the sidewalks, in grates between job 34's lamps and trees, plus clusters flanking
      the marquees. Logged as an interpretation.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with `stl_`, and nothing else. It never
  moves, hides or edits any existing actor, and deletes no assets.
- Every piece is checked with `city_clear.Clearance` before it is placed (footprint and full height) and claimed
  after; a spot with no ground, too steep, or in the way is skipped and logged.
- Everything stands on `clear.ground(x, y)`; nothing sits on asphalt except the cars. Kerbs, crossings and
  intersections (1500 cm each side of every avenue) stay clear, with a 2 m walking lane kept on the building side.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part). Point lights are few and never
  cast shadows. No people, no real brands; all names invented.

Run in the live editor (PC session only, after jobs 34 `out_roads` and 36 `out_south`):
    py "Scripts/strip_life.py"
Log: strip_life.txt next to this script.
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

P = "stl_"
FOLDER = "City/Outskirts/South/Life"

LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
SG = "/Game/City/Signage/"
SF = "/Game/City/Storefronts/"
PL = "/Game/City/Plazas/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "trim": [PL + "M_PLZ_White"],
    "stone": [PL + "M_PLZ_Stone"],
    "dark": [PL + "M_PLZ_Black"],
    "steel": [PL + "M_PLZ_Steel"],
    "cabinet": [SG + "M_SGN_PanelWhite"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "screen": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "glass": [SF + "M_SF_Glass"],
    "black": [LX + "M_Lifex_Black"],
    "pole": [TR + "M_Traf_Pole", LX + "M_Lifex_Black"],
    "brass": [SF + "M_SF_BrassGold"],
    "water": [PL + "M_PLZ_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "bark": [LX + "M_Lifex_Bark", LX + "MI_Lifex_BarkDark"],
    "bark_dark": [LX + "MI_Lifex_BarkDark", LX + "M_Lifex_Bark"],
    "leaf": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "leaf_b": [LX + "M_Lifex_LeafB", LX + "M_Lifex_LeafA"],
    "grate": [TR + "M_Traf_Grate", LX + "M_Lifex_Black"],
    "uplight": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "taxi_white": [TR + "M_Traf_Paint_white"],
    "taxi_silver": [TR + "M_Traf_Paint_argento", TR + "M_Traf_Paint_silver"],
    "taxi_perla": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_white"],
    "limo_black": [TR + "M_Traf_Paint_nero", TR + "M_Traf_Paint_notte"],
    "limo_grey": [TR + "M_Traf_Paint_graphite", TR + "M_Traf_Paint_nero"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux"],
    "head": [TR + "M_Traf_Head"],
    "tail": [TR + "M_Traf_Tail"],
    "plate": [TR + "M_Traf_Plate"],
}

# Invented names only (never a real business). Fresh names, not job 36's, so a sign never claims a hotel it does
# not stand in front of: these read as the Strip's shows, lounges and late rooms.
NAMES = ["LUMIERE", "Veloura", "The Gilded Palm", "NOCTURNE", "Casa Estrella", "The Velvet Reel",
         "AURELIA", "Club Mirage", "Solstice", "The Opal Room", "Velvet Noir", "Luna Serena",
         "The Brass Orchid", "Palazzo Luce", "Moonlit Terrace", "Stella Cadente"]

LOG = []
COUNT = {}
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# ------------------------------------------------------------------ the boulevard
BLVD_Y0, BLVD_Y1 = OP.ROWS_OUT["S5"][1], OP.ROWS_OUT["S4"][0]   # -49500..-46500, the cross street between S5 and S4
BLVD_X0, BLVD_X1 = -88000.0, -7500.0                            # inside the west edge avenue, short of downtown
KERB_S, KERB_N = BLVD_Y0 + 500.0, BLVD_Y1 - 500.0               # kerb faces: -49000, -47000
WALK_S, WALK_N = (BLVD_Y0 + KERB_S) / 2.0, (KERB_N + BLVD_Y1) / 2.0   # sidewalk centre lines
PARK_S, PARK_N = KERB_S + 145.0, KERB_N - 145.0                 # parked-car centres (145 cm off the kerb face)
# Fix 124(a): drive on the right as street_traffic.py does (DRIVE_RIGHT: +y is to the right of +x),
# so +x (eastbound) traffic keeps to the +y (north) half. LANE_E is the eastbound lane on the north
# half, LANE_W the westbound lane on the south half; parked rows use the same yaw as their side.
LANE_E, LANE_W = -47700.0, -48300.0                             # travel-lane centres (heading +x / -x)
PALM_BOX = 900.0          # fix 124(b): clearance/claim square for a palm (fronds reach 300-380 cm plus lean,
                          # ~430 cm worst case, so a 900 cm box covers the crown; the grade check stays on the
                          # 200 cm trunk base, which is the part that must stand flat)
JX_KEEP = 1500.0        # nothing within this of an avenue's edge (intersections stay clear)
XING_KEEP = 1000.0      # no sidewalk piece within this of an avenue's edge (crossings stay clear)
GRADE_CAR = 60.0        # most ground rise under a car footprint, or it is skipped
GRADE_WALK = 50.0       # most ground rise under a sidewalk piece, or it is skipped


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_text_n = [0]
_light_n = [0]


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(mesh, str):
        mesh = unreal.load_asset(mesh)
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
    comp.set_static_mesh(mesh)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    try:  # Map Check: flag ISM use on the base material
        unreal.MaterialEditingLibrary.set_base_material_usage(mat.get_base_material(),
                                                              unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception:  # noqa: BLE001
        pass
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch, roll))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch, roll))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def rod(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A thin cylinder turned to lie along local x (roll 90) or y (pitch 90)."""
        self.cyl(label, mk, x, y, z, length, r, yaw=yaw, pitch=pitch, roll=roll)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        no_shadow = ("glow", "bulb", "neon", "screen", "uplight", "jet", "water")
        for (label, mesh, mk), ts in sorted(self.q.items()):
            ism_actor(f"{label}_{mk}", mesh, M[mk], ts, shadow=not any(w in mk for w in no_shadow))
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor, unique label). yaw is the way the sign faces."""
    _text_n[0] += 1
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    for prop, val in (("text", text), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            try:
                c.set_text(text)
            except Exception:  # noqa: BLE001
                pass
    a.set_actor_label(P + label + f"_{_text_n[0]}")
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need). Unique label."""
    _light_n[0] += 1
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label + f"_{_light_n[0]}")
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    """Axis bounds of a w (local x) by d (local y) rectangle at (cx, cy) turned yaw degrees."""
    corners = [rel(cx, cy, yaw, sx * w / 2.0, sy * d / 2.0) for sx in (-1.0, 1.0) for sy in (-1.0, 1.0)]
    xs = [c[0] for c in corners]
    ys = [c[1] for c in corners]
    return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ ground and placement
_clear = None


def site_heights(clear, cx, cy, w, d, yaw, grade, what):
    """Centre ground and spread under a footprint, or None when missing or too steep (logged)."""
    pts = [(cx, cy)] + [rel(cx, cy, yaw, sx * w / 2.0, sy * d / 2.0)
                        for sx in (-1.0, 1.0) for sy in (-1.0, 1.0)]
    zs = [clear.ground(px, py) for px, py in pts]
    if any(z is None for z in zs):
        log(f"skip {what}: no ground under part of it")
        return None
    if max(zs) - min(zs) > grade:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm across it")
        return None
    return zs[0]


def claim_box(clear, cx, cy, w, d, yaw, z0, z1, margin, what):
    """Check the box is clear, then claim it. False (logged by the check) when something is in the way."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what):
        return False
    clear.claim(x0, x1, y0, y1, z0, z1)
    return True


# ------------------------------------------------------------------ pieces
def palm(b, rng, x, y, z0, h, with_light=False):
    """A royal palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, a grate and an
    uplight at its foot (a real point light every few). Trunk starts sunk so slopes never daylight it."""
    lean = rng.uniform(-3.0, 3.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    px, py = x, y
    for k in range(segs):
        r = 20.0 - k * 1.2
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        b.cyl("palm_trunk", "bark", px + dx / 2.0, py + dy / 2.0, z0 - 30.0 + k * sh + sh / 2.0, sh + 32.0, r)
        b.cyl("palm_ring", "bark_dark", px + dx, py + dy, z0 + (k + 1) * sh - 28.0, 6.0, r + 2.5)
        px, py = px + dx, py + dy
    top = z0 + h - 60.0
    b.ell("palm_head", "bark_dark", px, py, top + 20.0, 32.0, 32.0, 52.0)
    n = 13
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(300.0, 380.0)
        p = rng.uniform(-5.0, 28.0) if k % 3 == 0 else -rng.uniform(5.0, 28.0)
        p2 = p - rng.uniform(25.0, 38.0)
        l1, l2 = ln * 0.52, ln * 0.52
        cx, cy = rel(px, py, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        b.box("palm_frond", "leaf", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0,
              l1, 60.0, 4.0, yaw=a, pitch=p)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(px, py, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        b.box("palm_frond", "leaf_b" if k % 2 else "leaf", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0,
              l2, 38.0, 4.0, yaw=a, pitch=p2)
    b.box("palm_grate", "grate", x, y, z0 - 0.5, 160.0, 160.0, 3.0)
    b.cyl("palm_uplight", "uplight", x + 95.0, y, z0 + 1.0, 5.0, 14.0)
    if with_light:
        b.light("palm_light", x, y, z0 + 150.0, 700.0, 800.0, (255, 214, 170))
    bump("palms")


def marquee(b, name, neon, x, y, z0):
    """A sidewalk blade pylon running along the street: a sunk stone base, twin steel columns, a glowing
    cabinet with a neon border and chase bulbs, the invented name on both faces, a screen kiosk below."""
    h = 640.0
    if not claim_box(_clear, x, y, 760.0, 190.0, 0.0, z0 - 40.0, z0 + h + 60.0, 30.0, f"marquee {name}"):
        return False
    b.box("mq_base", "stone", x, y, z0 + 30.0, 700.0, 130.0, 120.0)
    b.box("mq_base_cap", "trim", x, y, z0 + 91.0, 710.0, 140.0, 5.0)
    for sx in (-1.0, 1.0):
        b.box("mq_column", "trim", x + sx * 260.0, y, z0 + 364.0, 90.0, 110.0, 552.0)
    b.box("mq_kiosk", "cabinet", x, y, z0 + 158.0, 420.0, 60.0, 140.0)
    for sy in (-1.0, 1.0):
        b.box("mq_screen", "screen", x, y + sy * 32.0, z0 + 158.0, 400.0, 3.0, 120.0)
    b.box("mq_cabinet", "cabinet", x, y, z0 + 470.0, 680.0, 100.0, 340.0)
    for sy in (-1.0, 1.0):
        b.box("mq_face", "glow_white", x, y + sy * 51.0, z0 + 470.0, 660.0, 3.0, 280.0)
        b.box("mq_border_top", neon, x, y + sy * 51.0, z0 + 622.0, 690.0, 4.0, 10.0)
        b.box("mq_border_bottom", neon, x, y + sy * 51.0, z0 + 318.0, 690.0, 4.0, 10.0)
        for ex in (-333.0, 333.0):
            b.box("mq_border_end", neon, x + ex, y + sy * 52.0, z0 + 470.0, 10.0, 4.0, 314.0)
        for k in range(28):  # chase bulbs round the cabinet face
            t = k / 28.0
            if t < 0.5:
                bx, bz = -330.0 + 1320.0 * t, z0 + 646.0
            else:
                bx, bz = 330.0 - 1320.0 * (t - 0.5), z0 + 294.0
            b.ell("mq_bulb_a" if k % 2 == 0 else "mq_bulb_b", "bulb", x + bx, y + sy * 55.0, bz, 6.0, 6.0, 6.0)
        yaw = 90.0 if sy > 0 else 270.0
        b.text(f"mq_name_{name.replace(' ', '_')}", name, x, y + sy * 56.0, z0 + 470.0, yaw, 64.0, (48, 32, 20))
    b.box("mq_cap", "black", x, y, z0 + 646.5, 700.0, 130.0, 14.0)
    for sx in (-1.0, 1.0):
        b.cyl("mq_uplight", "uplight", x + sx * 300.0, y, z0 + 99.0, 5.0, 14.0)
    b.light("mq_light", x, y, z0 + 470.0, 900.0, 1400.0, (255, 205, 150))
    bump("marquees")
    return True


def bubbler(b, rng, x, y, z0):
    """A round bubbler basin: an octagon stone ring (seat height), black floor, lit water, bubbler jets with
    foam, a taller centre jet, mist, underwater glow and one cool light. The ring starts sunk."""
    r = 108.0
    if not claim_box(_clear, x, y, 280.0, 280.0, 0.0, z0 - 40.0, z0 + 260.0, 30.0, "bubbler fountain"):
        return False
    for k in range(8):  # the rim as eight straight stones, joints closed
        a = k * 45.0 + rng.uniform(-2.0, 2.0)
        bx, by = rel(x, y, a, r, 0.0)
        b.box("fb_rim", "stone", bx, by, z0, 95.0, 26.0, 60.0, yaw=a + 90.0)
        b.box("fb_rim_cap", "trim", bx, by, z0 + 31.5, 100.0, 32.0, 5.0, yaw=a + 90.0)
    b.cyl("fb_floor", "dark", x, y, z0 + 4.0, 4.0, r - 10.0)
    b.cyl("fb_water", "water", x, y, z0 + 8.0, 2.5, r - 10.0)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-8.0, 8.0)
        jx, jy = rel(x, y, a, 62.0, 0.0)
        h = rng.uniform(70.0, 130.0)
        b.cyl("fb_nozzle", "black", jx, jy, z0 + 10.0, 6.0, 5.0)
        b.cyl("fb_jet", "jet", jx, jy, z0 + 13.0 + h / 2.0, h, 3.0)
        b.ell("fb_foam", "jet", jx, jy, z0 + 8.0, 16.0, 16.0, 5.0)
    b.cyl("fb_nozzle", "black", x, y, z0 + 10.0, 6.0, 6.0)
    b.cyl("fb_jet", "jet", x, y, z0 + 13.0 + 100.0, 200.0, 4.5)
    b.cyl("fb_jet", "jet", x, y, z0 + 113.0 + 45.0, 90.0, 8.0)
    b.ell("fb_foam", "jet", x, y, z0 + 8.0, 26.0, 26.0, 6.0)
    b.ell("fb_mist", "jet", x, y, z0 + 200.0, 60.0, 60.0, 26.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        ux, uy = rel(x, y, a, r - 38.0, 0.0)
        b.cyl("fb_uplight", "uplight", ux, uy, z0 + 10.0, 4.0, 10.0)
    b.light("fb_light", x, y, z0 + 180.0, 800.0, 1200.0, (200, 225, 255))
    bump("fountains")
    return True


def car(b, x, y, z0, yaw, paint, taxi=False, limo=False):
    """A parked (or lane-standing) car: sill, shaped body, glasshouse, roof, wheels with rims, lit lamps front
    and back. Taxis get a lit roof sign; limos are stretched 7.6 m in black."""
    ln = 760.0 if limo else 500.0
    w = 196.0 if limo else 190.0
    if not claim_box(_clear, x, y, ln + 60.0, w + 60.0, yaw, z0 - 10.0, z0 + 200.0, 20.0,
                     "limo" if limo else ("taxi" if taxi else "car")):
        return False
    lx = ln / 2.0
    b.box("car_sill", "black", x, y, z0 + 29.0, ln - 70.0, w, 26.0, yaw=yaw)
    b.box("car_body", paint, x, y, z0 + 62.0, ln, w - 4.0, 66.0, yaw=yaw)
    fx, fy = rel(x, y, yaw, lx - 62.0, 0.0)
    b.box("car_bonnet", paint, fx, fy, z0 + 82.0, 86.0, w - 10.0, 24.0, yaw=yaw)
    kx, ky = rel(x, y, yaw, -lx + 62.0, 0.0)
    b.box("car_boot", paint, kx, ky, z0 + 82.0, 86.0, w - 10.0, 26.0, yaw=yaw)
    gl = 420.0 if limo else 230.0
    gx, gy = rel(x, y, yaw, -20.0 if limo else -25.0, 0.0)
    b.box("car_glass", "car_glass", gx, gy, z0 + 114.0, gl, w - 28.0, 52.0, yaw=yaw)
    rx, ry = rel(x, y, yaw, -30.0 if limo else -35.0, 0.0)
    b.box("car_roof", paint, rx, ry, z0 + 143.0, gl - 60.0, w - 36.0, 10.0, yaw=yaw)
    wheels = [-lx + 110.0, lx - 110.0] if not limo else [-lx + 110.0, -40.0, lx - 110.0]
    for dx in wheels:
        for dy in (-(w / 2.0 - 12.0), w / 2.0 - 12.0):
            wx, wy = rel(x, y, yaw, dx, dy)
            b.rod("car_tyre", "tyre", wx, wy, z0 + 36.0, 26.0, 36.0, yaw=yaw, roll=90.0)
            ox, oy = rel(wx, wy, yaw, 0.0, 13.5 if dy > 0 else -13.5)
            b.rod("car_rim", "rim", ox, oy, z0 + 36.0, 1.5, 24.0, yaw=yaw, roll=90.0)
    for dy in (-70.0, 70.0):
        hx, hy = rel(x, y, yaw, lx + 0.5, dy)
        b.box("car_head", "head", hx, hy, z0 + 66.0, 2.0, 40.0, 12.0, yaw=yaw)
        tx, ty = rel(x, y, yaw, -lx - 0.5, dy)
        b.box("car_tail", "tail", tx, ty, z0 + 70.0, 2.0, 46.0, 12.0, yaw=yaw)
    px, py = rel(x, y, yaw, lx + 0.5, 0.0)
    b.box("car_plate", "plate", px, py, z0 + 34.0, 2.0, 44.0, 11.0, yaw=yaw)
    if taxi:
        sx, sy = rel(x, y, yaw, -20.0, 0.0)
        b.box("taxi_sign_base", "black", sx, sy, z0 + 150.0, 66.0, 32.0, 6.0, yaw=yaw)
        b.box("taxi_sign", "glow_warm", sx, sy, z0 + 163.0, 62.0, 30.0, 24.0, yaw=yaw)
    bump("taxis" if taxi else ("limos" if limo else "cars"))
    return True


def taxi_totem(b, x, y, z0):
    """A slim lit TAXI stand totem at the kerb where taxis wait, faces read up and down the street."""
    if not claim_box(_clear, x, y, 90.0, 90.0, 0.0, z0 - 10.0, z0 + 320.0, 20.0, "taxi totem"):
        return False
    b.box("tt_base", "stone", x, y, z0 + 10.0, 60.0, 60.0, 40.0)
    b.box("tt_post", "black", x, y, z0 + 139.0, 14.0, 14.0, 220.0)
    b.box("tt_plate", "cabinet", x, y, z0 + 250.0, 16.0, 90.0, 110.0)
    for s in (-1.0, 1.0):
        yaw = 0.0 if s > 0 else 180.0
        b.box("tt_face", "glow_warm", x + s * 8.5, y, z0 + 250.0, 2.0, 80.0, 100.0)
        b.text("tt_taxi", "TAXI", x + s * 11.0, y, z0 + 250.0, yaw, 34.0, (48, 32, 20))
    b.cyl("tt_uplight", "uplight", x, y, z0 + 33.0, 5.0, 12.0)
    bump("taxi totems")
    return True


# ------------------------------------------------------------------ rows
def avenue_edges():
    """X bands of every avenue crossing the boulevard, with intersection and crossing keep-clear applied."""
    rects = list(CP.AVENUES) + [a for a in OP.NEW_AVENUES if a[3] > BLVD_Y0 and a[2] < BLVD_Y1]
    return [(a[0] - JX_KEEP, a[1] + JX_KEEP, a[0] - XING_KEEP, a[1] + XING_KEEP) for a in rects]


def near_avenue(x, edges, wide=True):
    for x0, x1, s0, s1 in edges:
        if (x0 < x < x1) if wide else (s0 < x < s1):
            return True
    return False


def run():
    global _clear
    load_materials()  # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    log(f"boulevard y {BLVD_Y0:.0f}..{BLVD_Y1:.0f}, x {BLVD_X0:.0f}..{BLVD_X1:.0f} "
        f"(kerbs {KERB_S:.0f}/{KERB_N:.0f}; arena {DP.STRIP_ARENA_BLOCKS} and theater {DP.STRIP_THEATER_BLOCK} "
        f"frontages dressed only on street land)")
    log("median palms: the boulevard is a plain cross street with no tram median, so the palm rows go in the "
        "sidewalks, in grates between job 34's lamps and trees, with uplights (brief interpretation, logged)")
    rng = random.Random(8804088)
    _clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    edges = avenue_edges()
    log(f"avenues crossing the boulevard: {len(edges)} (intersections and crossings kept clear)")

    # ---- sidewalk palm rows, both sides, staggered
    palm_spots = []
    x = BLVD_X0 + 1500.0
    side = 1
    while x < BLVD_X1 - 1000.0:
        if not near_avenue(x, edges, wide=False):
            palm_spots.append((x, WALK_S if side > 0 else WALK_N))
            side *= -1
        x += 3000.0
    placed_pal = 0
    for (x, y) in palm_spots:
        z0 = site_heights(_clear, x, y, 200.0, 200.0, 0.0, GRADE_WALK, f"palm at {x:.0f}")
        if z0 is None:
            continue
        x0, x1, y0, y1 = rect_bounds(x, y, PALM_BOX, PALM_BOX, 0.0)
        if not _clear.is_clear(x0, x1, y0, y1, z0 - 40.0, z0 + 1100.0, margin=30.0, what=f"palm at {x:.0f}"):
            continue
        _clear.claim(x0, x1, y0, y1, z0 - 40.0, z0 + 1100.0)
        palm(batch, rng, x, y, z0, rng.uniform(700.0, 900.0), with_light=(placed_pal % 4 == 0))
        placed_pal += 1
    log(f"palms placed: {placed_pal} of {len(palm_spots)} spots")

    # ---- marquee blade signs, one per boulevard block face where clear, alternating neon
    blocks = DP.theme_blocks("strip")
    neons = ["neon_amber", "neon_cyan", "neon_pink", "glow_cool"]
    placed_mq = 0
    for i, block in enumerate(blocks):
        row = block.split("-")[1]
        if row not in ("S4", "S5"):
            continue
        try:
            bx0, bx1, _by0, _by1 = OP.block(block)
        except Exception:  # noqa: BLE001
            log(f"skip marquee on {block}: block rect unknown")
            continue
        mx = min(max((bx0 + bx1) / 2.0, BLVD_X0 + 500.0), BLVD_X1 - 500.0)
        if near_avenue(mx, edges, wide=False):
            log(f"skip marquee on {block}: block centre in a crossing")
            continue
        # Fix 124(a): S4 blocks are north of the boulevard (ROWS_OUT S4 -46500..-37500) and S5 south
        # of it (S5 -58500..-49500), so each row's marquee stands on its own side's sidewalk.
        y = KERB_N + 100.0 if row == "S4" else KERB_S - 100.0
        z0 = site_heights(_clear, mx, y, 760.0, 190.0, 0.0, GRADE_WALK, f"marquee on {block}")
        if z0 is None:
            continue
        if marquee(batch, NAMES[i % len(NAMES)], neons[i % len(neons)], mx, y, z0):
            placed_mq += 1
            for sx in (-900.0, 900.0):  # palm clusters flanking the marquee
                zc = site_heights(_clear, mx + sx, y, 200.0, 200.0, 0.0, GRADE_WALK, f"marquee palm on {block}")
                if zc is None:
                    continue
                gx0, gx1, gy0, gy1 = rect_bounds(mx + sx, y, PALM_BOX, PALM_BOX, 0.0)
                if not _clear.is_clear(gx0, gx1, gy0, gy1, zc - 40.0, zc + 1100.0, margin=30.0,
                                       what=f"marquee palm on {block}"):
                    continue
                _clear.claim(gx0, gx1, gy0, gy1, zc - 40.0, zc + 1100.0)
                palm(batch, rng, mx + sx, y, zc, rng.uniform(650.0, 800.0))
    log(f"marquees placed: {placed_mq}")

    # ---- bubbler fountains along both sidewalks where clear
    placed_fb = 0
    fb_spots = 0
    for kside in (-1.0, 1.0):
        side_y = KERB_S - 150.0 if kside < 0 else KERB_N + 150.0
        x = BLVD_X0 + 3000.0
        while x < BLVD_X1 - 1000.0:
            if not near_avenue(x, edges, wide=False):
                fb_spots += 1
                z0 = site_heights(_clear, x, side_y, 280.0, 280.0, 0.0, GRADE_WALK, f"fountain at {x:.0f}")
                if z0 is not None and bubbler(batch, rng, x, side_y, z0):
                    placed_fb += 1
            x += 7500.0
    log(f"fountains placed: {placed_fb} of {fb_spots} spots")

    # ---- taxis parked at both kerbs, limos by the boulevard block frontages, a few more in the lanes
    paints_taxi = ["taxi_white", "taxi_silver", "taxi_perla"]
    paints_limo = ["limo_black", "limo_grey"]
    placed_car = 0
    car_spots = 0
    x = BLVD_X0 + 1200.0
    k = 0
    while x < BLVD_X1 - 600.0:
        if not near_avenue(x, edges, wide=True):
            south = (k % 2 == 0)
            y = PARK_S if south else PARK_N
            yaw = 180.0 if south else 0.0  # fix 124(a): drive on the right: +x on the north half
            car_spots += 1
            z0 = site_heights(_clear, x, y, 600.0, 300.0, yaw, GRADE_CAR, f"taxi at {x:.0f}")
            if z0 is not None and car(batch, x, y, z0, yaw, paints_taxi[k % len(paints_taxi)], taxi=True):
                placed_car += 1
                if placed_car % 6 == 1:  # a TAXI totem every few stands, back on the sidewalk
                    ty = KERB_S - 160.0 if south else KERB_N + 160.0
                    tz = site_heights(_clear, x, ty, 90.0, 90.0, 0.0, GRADE_WALK, f"taxi totem at {x:.0f}")
                    if tz is not None:
                        taxi_totem(batch, x, ty, tz)
        x += 2600.0
        k += 1
    log(f"taxis placed: {placed_car} of {car_spots} spots")
    placed_limo = 0
    for i, block in enumerate(blocks):
        row = block.split("-")[1]
        if row not in ("S4", "S5"):
            continue
        try:
            bx0, bx1, _by0, _by1 = OP.block(block)
        except Exception:  # noqa: BLE001
            continue
        lx = min(max((bx0 + bx1) / 2.0 + 1200.0, BLVD_X0 + 500.0), BLVD_X1 - 500.0)
        if near_avenue(lx, edges, wide=True):
            continue
        south = (row == "S5")  # fix 124(a): S5 blocks are south of the boulevard, S4 north of it
        y = PARK_S if south else PARK_N
        yaw = 180.0 if south else 0.0  # drive on the right: +x on the north half, -x on the south half
        z0 = site_heights(_clear, lx, y, 860.0, 300.0, yaw, GRADE_CAR, f"limo on {block}")
        if z0 is None:
            continue
        if car(batch, lx, y, z0, yaw, paints_limo[i % len(paints_limo)], limo=True):
            placed_limo += 1
    log(f"limos placed: {placed_limo}")
    placed_lane = 0
    for i in range(10):  # a few more out in the travel lanes, reading as traffic
        lx = BLVD_X0 + 6000.0 + i * 7800.0
        if near_avenue(lx, edges, wide=True):
            continue
        east = (i % 2 == 0)
        y = LANE_E if east else LANE_W  # fix 124(a): eastbound (+x) runs on the north half (LANE_E)
        yaw = 0.0 if east else 180.0
        z0 = site_heights(_clear, lx, y, 600.0, 300.0, yaw, GRADE_CAR, f"lane car {i}")
        if z0 is None:
            continue
        if car(batch, lx, y, z0, yaw, paints_taxi[(i + 1) % len(paints_taxi)], taxi=(i % 3 != 0)):
            placed_lane += 1
    log(f"lane cars placed: {placed_lane} (static instances; motion comes from a later traffic pass)")

    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"clearance blocks hit: {_clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
