"""cl_sports_boxes: job 252 of the office swarm. Cleanup: Sports Quarter F-S8/G-S8.

Ryan's note, word for word (CLEANUP_NOTES.md, Dec 13 look-only camera walk of the city):
  "Sports Quarter: Seven plain box buildings"
  Where: F-S8 and G-S8, x -88330..-67330, y -94500..-85500.
  What's wrong: "The buildings are small cubes with a few windows, and nothing looks like a sports
  venue. The paving round them is broken by the ground."
  Done looks like: "The lots hold real sports buildings, such as a stadium or courts, on whole paving."

What this script does (label prefix cl252x_, folder City/Cleanup/Sports):
- Whole paving: fills every clear part of both lots with ground-following paving tiles (a pale
  stone field, a darker border course at the block edge and a lighter band every few bays), so the
  lots read as one finished plaza instead of patchy dirt. It splits round whatever stands there.
- Real sports buildings: fits a sports pavilion, tennis court, basketball court, two padel courts,
  a 3x3 half court, a sand volleyball court, a four-lane sprint straight with a long-jump pit, an
  outdoor gym and a plaza fountain into the clear lots, largest first. Each gets a flat pad on a
  stone plinth (from the lowest ground under it), painted lines, nets, hoops, fencing, floodlights,
  benches and a lit name.
- The plain boxes: finds the small box buildings still standing in the two blocks (plain engine
  shapes or placeholder materials only, never a detailed building) and wraps each group of them, or
  each one, in a real sports pavilion shell fitted round it: stone plinth, white panel walls, floor
  bands of layered glass with lit rooms behind, dark metal mullions and corner blades, a steel
  coping and parapet, roof plant, an entrance canopy and a lit name. The old box is never touched:
  it stays inside its new shell, so it comes back if this script's actors are removed.
- Street dressing along the paving edge: palms, park trees in grates, benches, bins, bollards,
  planter beds and banner poles, each checked before it is placed.

Rules kept (RULES.md, the City build-out rules and the city cleanup rules):
- Additions only. It destroys only its own cl252x_* actors at the start. It never destroys, moves,
  hides, rescales or re-materials another actor, and it deletes no asset.
- Every piece is inside F-S8/G-S8 (the note's rect) and checked with city_clear.Clearance first;
  anything blocked is skipped and logged.
- Ground comes from Clearance.ground() traces, never a guess. Plinths start under the lowest
  ground, so nothing floats or sinks.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part and material.
- Existing project materials only (each path checked under unreal/Content on main); no new assets.

Run in the live editor (the PC session only, as RULES.md says):
    py "Scripts/cl_sports_boxes.py"
Log: cl_sports_boxes.txt next to this script.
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

P = "cl252x_"
FOLDER = "City/Cleanup/Sports"
THEME = "sports"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

SF = "/Game/City/Storefronts/MI/"
PL = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PK = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
RF = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first (every path checked under unreal/Content on this branch).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "granite": [RB + "M_RB_PathGranite", PL + "M_PLZ_StoneDark"],
    "concrete": [PL + "M_PLZ_Concrete", RF + "M_Roof_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PK + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "play_pad": [LX + "M_Lifex_PaverBorder", PL + "M_PLZ_Concrete"],
    "line_white": [PL + "M_PLZ_White"],
    "line_blue": [TR + "M_Traf_Paint_blue"],
    "line_red": [TR + "M_Traf_Paint_rosso", TR + "M_Traf_Paint_red"],
    "line_orange": [TR + "M_Traf_Paint_arancio"],
    "window_gym": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "glass": [SF + "MI_SF_Glass", RB + "M_RB_Glass"],
    "glass_dark": [RF + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", RF + "M_Roof_Grey"],
    "roof_metal": [RF + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "grille": ["/Game/Materials/Tower/M_Roof_Grille", RF + "M_Roof_Metal"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite", SG + "M_SGN_GlowCool"],
    "glow_cool": [SG + "M_SGN_GlowCool", "/Game/City/Shops/M_SHOP_Glow"],
    "screen": [SG + "M_SGN_GlowCool", "/Game/City/Shops/M_SHOP_Glow"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "awning": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "leaf": [PK + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PK + "MI_ParkX_Leaf_shrub_a", PK + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PK + "MI_ParkX_Leaf_shrub_a", PK + "M_ParkX_HedgeCore"],
    "bark": [PK + "MI_ParkX_BarkDark", LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "bench_wood": [LX + "M_Lifex_BenchWood", RB + "M_RB_LightMetal"],
    "seat": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_navy"],
    "sand": ["/Game/Bay/M_Bay_Sand", TR + "M_Traf_Paint_sand"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "rubber": [TR + "M_Traf_Paint_notte", TR + "M_Traf_Paint_nero"],
    "track": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_notte"],
}

# Invented names only (never a real club, team or brand). One is chosen per piece by a fixed seed.
NAMES = {
    "pavilion": ["Vantage Performance Centre", "Kestrel Field House", "The Meridian Club",
                 "Southbank Training Hall", "Harbour Point Pavilion"],
    "tennis": ["Harbour Line Tennis", "The Baseline Club", "Rosmund Racquet Park"],
    "basket": ["Grandstand Courts", "Dockside Hoops", "The Bullpen Courts"],
    "padel": ["Copper Padel", "The Glass Box", "Merrow Padel Club"],
    "half_court": ["The Corner Court", "Eighth Street 3x3", "The Pocket Court"],
    "volley": ["The Sandlot", "Tidewater Volley", "Saltmarsh Courts"],
    "sprint": ["Kestrel Track", "The Sprint Straight", "Meridian Athletics"],
    "gym": ["The Iron Garden", "Southbank Outdoor Gym"],
    "fountain": ["Founders Fountain", "The Quarter Fountain"],
    "shell": ["The Fieldhouse", "Grandstand Pavilion", "The Sports Pavilion", "Southbank Clubhouse",
              "Harbour Point Pavilion", "The Varsity House", "Kestrel Pavilion"],
    "district": ["SPORTS QUARTER"],
}

BLOCKS = ("F-S8", "G-S8")
THEME_CENTRE = DP.DISTRICTS[THEME]["centre"]

# Geometry constants (cm)
RIM = 150.0            # a plinth runs this far past its footprint
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground
PAVE_KEEP = 300.0      # paving stops this far inside the block line, meeting job 34's sidewalk
PAVE_TILE = 300.0      # paving tile size
PAVE_MAX_SPAN = 80.0   # a paving run splits when the ground under it varies more than this

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
_sds = [None]
_flagged = set()


def log(msg):
    LOG.append(str(msg))
    print("CL252", msg)


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def seed(s):
    return OP.seed(s)


def pick_name(kind, key):
    lst = NAMES[kind]
    return lst[int(abs(seed(kind + "-" + key))) % len(lst)]


# ================================================================== materials
def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not unreal.EditorAssetLibrary.does_asset_exist(path):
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


# ================================================================== transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "screen", "lantern")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights. flush() makes one ISM
    actor per queue. A facility builds into its own Batch, merged only when it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


# ================================================================== frames
def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, z, yaw, size, rgb):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + z, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, z, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + z, intensity, radius, rgb)


# ================================================================== ground and lots
def site_ground(clear, x, y):
    """Ground z at x, y, or None for no ground (and for a hit that is sky, not land)."""
    z = clear.ground(x, y)
    if z is None or z > 30000.0 or z < -12000.0:
        return None
    return z


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = site_ground(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def ring_ground(clear, x, y, rad, n=12):
    zs = []
    for i in range(n):
        th = 2.0 * math.pi * i / n + 0.37
        z = site_ground(clear, x + rad * math.cos(th), y + rad * math.sin(th))
        if z is not None:
            zs.append(z)
    return zs


def in_block(block, x0, x1, y0, y1, keep=0.0):
    bx0, bx1, by0, by1 = OP.block(block)
    return x0 >= bx0 + keep and x1 <= bx1 - keep and y0 >= by0 + keep and y1 <= by1 - keep


def find_lot(clear, block, spots, w, d, h, yaw, what, slope=None, margin=50.0, keep=0.0, apron=0.0):
    """The first of spots (x, y) where a w x d footprint (turned yaw), its plinth rim (plus any apron, for parts
    that reach past it) and its height are clear and stand on ground that varies by no more than slope. None
    (logged) if none fits."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * (RIM + apron), d + 2 * (RIM + apron), yaw)
        if not in_block(block, x0, x1, y0, y1, keep):
            reasons["outside the block"] = reasons.get("outside the block", 0) + 1
            continue
        gs = sample_ground(clear, cx, cy, w + 2 * (RIM + apron), d + 2 * (RIM + apron), yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h, margin=margin)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h, "yaw": yaw,
                        "apron": apron}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + s["apron"] + margin),
                                 s["d"] + 2 * (RIM + s["apron"] + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to a cap ring, so the facility's own pad fills the middle
    (nothing is buried under a solid cap slab)."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -20.0, w, d)
    f.box("plinth_cap", cap, 0.0, d / 2.0 - 10.0, -6.0, 0.5, w + 8.0, 20.0)
    f.box("plinth_cap", cap, 0.0, -d / 2.0 + 10.0, -6.0, 0.5, w + 8.0, 20.0)
    f.box("plinth_cap", cap, w / 2.0 - 10.0, 0.0, -6.0, 0.5, 20.0, d - 40.0)
    f.box("plinth_cap", cap, -w / 2.0 + 10.0, 0.0, -6.0, 0.5, 20.0, d - 40.0)
    for sx in (-1.0, 1.0):
        f.box("plinth_shadow", "black", sx * (w / 2.0 + 1.0), 0.0, -8.0, -6.0, 2.0, d + 8.0)
        f.box("plinth_shadow", "black", 0.0, sx * (d / 2.0 + 1.0), -8.0, -6.0, w + 4.0, 2.0)


def block_spots(block, w, d, keep, step=700.0):
    """Candidate centres for a w x d footprint that stays inside the block with `keep` to its line, seeded order."""
    x0, x1, y0, y1 = OP.block(block)
    ax0, ax1 = x0 + keep + w / 2.0, x1 - keep - w / 2.0
    ay0, ay1 = y0 + keep + d / 2.0, y1 - keep - d / 2.0
    if ax0 > ax1 or ay0 > ay1:
        return []
    nx = max(1, int((ax1 - ax0) // step) + 1)
    ny = max(1, int((ay1 - ay0) // step) + 1)
    spots = [(ax0 + (ax1 - ax0) * i / max(1, nx - 1), ay0 + (ay1 - ay0) * j / max(1, ny - 1))
             for i in range(nx) for j in range(ny)]
    random.Random(seed(f"{block}-spots-{w:.0f}x{d:.0f}")).shuffle(spots)
    return spots


def front_yaw(block, cx, cy):
    """The outward yaw (0 east, 90 north, 180 west, -90 south) of the block side nearest to (cx, cy)."""
    x0, x1, y0, y1 = OP.block(block)
    ds = {"+x": x1 - cx, "-x": cx - x0, "+y": y1 - cy, "-y": cy - y0}
    side = min(ds, key=ds.get)
    return {"+x": 0.0, "-x": 180.0, "+y": 90.0, "-y": -90.0}[side]


def district_yaw(block):
    """The yaw from a block's centre toward the district centre: the way a district's pieces face."""
    x0, x1, y0, y1 = OP.block(block)
    dx, dy = THEME_CENTRE[0] - (x0 + x1) / 2.0, THEME_CENTRE[1] - (y0 + y1) / 2.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


# ================================================================== paving
def pave_block(b, clear, block):
    """Ground-following paving over every clear part of the block: a quadtree that splits round buildings."""
    x0, x1, y0, y1 = OP.block(block)
    rx0, rx1, ry0, ry1 = x0 + PAVE_KEEP, x1 - PAVE_KEEP, y0 + PAVE_KEEP, y1 - PAVE_KEEP
    stack, n, skipped = [(rx0, rx1, ry0, ry1, 0)], 0, 0
    while stack:
        ax0, ax1, ay0, ay1, depth = stack.pop()
        w, h = ax1 - ax0, ay1 - ay0
        gs = sample_ground(clear, (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0, w, h, n=3)
        split = depth < 7 and min(w, h) > 2.0 * PAVE_TILE
        if gs is None:
            if split:
                stack.extend(_quarters(ax0, ax1, ay0, ay1, depth))
            else:
                skipped += 1
            continue
        mn, mx = gs
        if mx - mn > PAVE_MAX_SPAN and split:
            stack.extend(_quarters(ax0, ax1, ay0, ay1, depth))
            continue
        why = clear.blocked_by(ax0, ax1, ay0, ay1, mn - 40.0, mx + 25.0, margin=0.0)
        if why is not None and split:
            stack.extend(_quarters(ax0, ax1, ay0, ay1, depth))
            continue
        # a small leaf that is partly blocked still gets its clear tiles: _lay_tiles checks each one
        n += _lay_tiles(b, clear, ax0, ax1, ay0, ay1, rx0, rx1, ry0, ry1)
    bump("paving tiles", n)
    log(f"{block}: {n} paving tiles laid, {skipped} cells with no ground left unpaved")


def _quarters(ax0, ax1, ay0, ay1, depth):
    mx, my = (ax0 + ax1) / 2.0, (ay0 + ay1) / 2.0
    return [(ax0, mx, ay0, my, depth + 1), (mx, ax1, ay0, my, depth + 1),
            (ax0, mx, my, ay1, depth + 1), (mx, ax1, my, ay1, depth + 1)]


def _lay_tiles(b, clear, ax0, ax1, ay0, ay1, rx0, rx1, ry0, ry1):
    """Paving tiles over one clear rectangle, each tilted to the ground under it and sunk to stay closed."""
    nx = max(1, int(round((ax1 - ax0) / PAVE_TILE)))
    ny = max(1, int(round((ay1 - ay0) / PAVE_TILE)))
    tx, ty = (ax1 - ax0) / nx, (ay1 - ay0) / ny
    n = 0
    for i in range(nx):
        for j in range(ny):
            cx, cy = ax0 + tx * (i + 0.5), ay0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)),
                                 ("yp", (0, ty / 2)), ("ym", (0, -ty / 2))):
                pts[key] = site_ground(clear, cx + ox, cy + oy)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 150.0:
                continue
            if clear.blocked_by(cx - tx / 2.0, cx + tx / 2.0, cy - ty / 2.0, cy + ty / 2.0,
                                min(pts.values()) - 20.0, max(pts.values()) + 6.0, margin=0.0):
                continue
            edge = min(cx - rx0, rx1 - cx, cy - ry0, ry1 - cy)
            if edge < 320.0:
                mk = "plinth_cap"
            elif int((cx - rx0) / tx) % 6 == 0 or int((cy - ry0) / ty) % 6 == 0:
                mk = "pavers_light"
            else:
                mk = "pavers"
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            dz = 0.6 if (i + j) % 2 else 0.0
            b.box(f"pave_{mk}", mk, cx, cy, pts["c"] - 11.0 + dz, tx + 4.0, ty + 4.0, 24.0, 0.0, pitch, roll)
            n += 1
    return n


# ================================================================== small parts
def tree(f, rng, lx, ly, z0, h, grate=True):
    """A park tree: a flared trunk, a branching structure and a layered two-tone crown, in a metal grate."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_flare", "bark", lx, ly, z0 - 20.0, z0 + h * 0.06, r0 * 1.5)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.05, z0 + h * 0.36, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.34, z0 + h * 0.58, r0 * 0.7)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.56, z0 + h * 0.70, r0 * 0.44)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-16.0, 16.0)
        ln = h * rng.uniform(0.22, 0.32)
        pitch = -45.0 + rng.uniform(-10.0, 8.0)
        f.rod("tree_limb", "bark", lx, ly, z0 + h * rng.uniform(0.50, 0.60), ln, r0 * 0.3, yaw=a, pitch=pitch)
    crown = h * 0.32
    for _ in range(11):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.10, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.90)
        sc = crown * rng.uniform(0.38, 0.58)
        f.ell("tree_crown", "leaf2" if rr < crown * 0.35 else "leaf", lx + dx, ly + dy, zc,
              sc, sc * rng.uniform(0.85, 1.1), sc * 0.72, yaw=a)
    f.ell("tree_crown", "leaf", lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        fs = 160.0
        for s in (-1.0, 1.0):
            f.box("tree_grate", "dark_metal", lx, ly + s * (fs / 2.0 - 6.0), z0 - 1.0, z0 + 1.5, fs - 24.0, 12.0)
            f.box("tree_grate", "dark_metal", lx + s * (fs / 2.0 - 6.0), ly, z0 - 1.0, z0 + 1.5, 12.0, fs)
        f.box("tree_pit", "soil", lx, ly, z0 - 2.0, z0 + 0.5, fs - 24.0, fs - 24.0)
    bump("trees")


def palm(f, rng, lx, ly, z0, h):
    """A tall palm: a ringed trunk with a slight lean, a full two-part crown of fronds and an uplight at its foot."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 6
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 20.0 - k * 1.4
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "bark", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.cyl("palm_crownshaft", "box_leaf", x, y, top - 30.0, top + 35.0, 23.0)
    f.ell("palm_head", "box_leaf", x, y, top + 20.0, 33.0, 33.0, 52.0)
    for k in range(6):
        a = k * 60.0 + rng.uniform(-15.0, 15.0)
        fx, fy = rel(x, y, a, 58.0, 0.0)
        f.boxc("palm_skirt", "bark", fx, fy, top - 14.0, 170.0, 42.0, 3.0, yaw=a, pitch=-rng.uniform(55.0, 75.0))
    n = 14
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(300.0, 380.0)
        p = rng.uniform(-6.0, 28.0) if k % 3 == 0 else -rng.uniform(6.0, 28.0)
        p2 = p - rng.uniform(24.0, 38.0)
        l1 = l2 = ln * 0.52
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf2", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0,
               l1, 60.0, 4.0, yaw=a, pitch=p)
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "leaf2", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0,
               l2, 38.0, 4.0, yaw=a, pitch=p2)
    f.cyl("palm_uplight", "glow_warm", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
    bump("palms")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: seat and back slats on cast end frames with feet and arms. Faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    bf.box("bench_backrail", "black", 25.0, 0.0, 84.0, 90.0, 4.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
        bf.box("bench_foot", "black", 0.0, sy, 0.0, 3.0, 56.0, 10.0)
        bf.box("bench_arm", "black", 8.0, sy, 64.0, 68.0, 40.0, 5.0)
        bf.box("bench_arm_post", "black", 26.0, sy, 46.0, 64.0, 4.0, 5.0)
    bump("benches")


def bin_(f, lx, ly, z0):
    f.cyl("bin_body", "dark_metal", lx, ly, z0, z0 + 85.0, 22.0)
    f.cyl("bin_lid", "steel", lx, ly, z0 + 85.0, z0 + 92.0, 24.0)
    f.cyl("bin_opening", "black", lx, ly, z0 + 92.0, z0 + 94.0, 16.0)


def bollard(f, lx, ly, z0):
    f.cyl("bollard", "black", lx, ly, z0, z0 + 80.0, 7.0)
    f.cyl("bollard_cap", "brass", lx, ly, z0 + 80.0, z0 + 88.0, 7.5)
    f.cyl("bollard_band", "steel", lx, ly, z0 + 52.0, z0 + 55.0, 8.0)


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter with a capped rim, clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 42.0, length, width)
    for s in (-1.0, 1.0):
        f.box("bed_cap", "plinth_cap", lx, ly + s * (width / 2.0 - 4.0), z0 + 42.0, z0 + 46.0, length - 24.0, 16.0)
        f.box("bed_cap", "plinth_cap", lx + s * (length / 2.0 - 4.0), ly, z0 + 42.0, z0 + 46.0, 16.0, width + 8.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 38.0, z0 + 44.0, length - 20.0, width - 20.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 76.0, 38.0, width * 0.36, 32.0)
        if i % 2 == 0:
            f.ell("bed_flower", "glow_white", x + 18.0, ly - width * 0.32, z0 + 52.0, 11.0, 10.0, 7.0)
    bump("planter beds")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: stepped base, fluted pole, warm lantern and cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 40.0, z0 + h + 12.0, 26.0, 26.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_mullion", "black", lx + sx * 14.0, ly + sy * 14.0, z0 + h - 44.0, z0 + h + 16.0, 3.0, 3.0)
    f.box("lamp_band", "black", lx, ly, z0 + h - 46.0, z0 + h - 42.0, 34.0, 34.0)
    f.box("lamp_band", "black", lx, ly, z0 + h + 14.0, z0 + h + 18.0, 34.0, 34.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 16.0, z0 + h + 44.0, 26.0)
    f.cyl("lamp_finial", "brass", lx, ly, z0 + h + 42.0, z0 + h + 54.0, 3.0)
    bump("lamps")


def banner_pole(f, lx, ly, z0, h, mk="awning"):
    f.cyl("banner_pole", "steel", lx, ly, z0 - 2.0, z0 + h, 5.0)
    f.cyl("banner_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 22.0, 14.0)
    f.cyl("banner_finial", "brass", lx, ly, z0 + h, z0 + h + 20.0, 4.0)
    for k, off in enumerate((60.0, 280.0)):
        f.box("banner", mk, lx + 40.0, ly, z0 + off, z0 + off + 200.0, 70.0, 3.0)
    bump("banner poles")


# ================================================================== enrolment shell (the plain boxes)
PLAIN_MAT = re.compile(r"defaultmaterial|worldgridmaterial|greybox|graybox|whitebox|placeholder", re.I)
EXCLUDE_LABEL = re.compile(r"car|vehicle|tree|palm|shrub|hedge|lamp|bench|\bbin\b|bollard|planter|fence|paint|kerb|"
                           r"asphalt|crossing|signal|banner|\bflag\b|screen|hoop|\bnet\b|pitch|water|\bjet\b|tile|"
                           r"pave|sidewalk|\broad\b|\bline\b", re.I)
WRAP_OFF = 90.0        # shell walls stand this far outside the wrapped box
WRAP_T = 30.0         # wall thickness
WRAP_MAX = 5500.0     # a wrapped group is at most this wide/deep (a fieldhouse, not a district)
WRAP_GAP = 250.0      # boxes this close belong to one group
MAX_SHELLS = 12       # bound on shells in one run


def actor_hidden(a):
    """True when the actor is hidden in game or in the editor. Unreadable flags count as visible."""
    try:
        if a.is_hidden_ed():
            return True
    except Exception:  # noqa: BLE001
        pass
    for name in ("hidden", "is_temporarily_hidden_in_editor", "actor_hidden_in_game"):
        try:
            if bool(a.get_editor_property(name)):
                return True
        except Exception:  # noqa: BLE001 - property name differs by engine version
            pass
    return False


def plain_box_candidates():
    """Small box buildings in the two blocks that are made of plain engine shapes or placeholder materials only.
    A detailed building (real meshes, real materials) is never a candidate."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P) or actor_hidden(a):
            continue
        cls = a.get_class().get_name()
        if cls.startswith("Landscape") or "HLOD" in label or "Foliage" in cls:
            continue
        if EXCLUDE_LABEL.search(label):
            continue
        comps = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.is_visible()]
        if not comps:
            continue
        boxes, mats, plain = [], [], True
        for c in comps:
            sm = c.static_mesh
            if sm is None:
                plain = False
                break
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            boxes.append((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z))
            for m in c.get_materials():
                mats.append(m.get_name() if m is not None else "")
            if not sm.get_path_name().startswith("/Engine/BasicShapes/"):
                plain = False
        if not plain:
            # a non-engine box still counts when every material on it is a placeholder
            if not mats or not all(m == "" or PLAIN_MAT.search(m) for m in mats):
                continue
        bx = (min(b[0] for b in boxes), max(b[1] for b in boxes), min(b[2] for b in boxes),
              max(b[3] for b in boxes), min(b[4] for b in boxes), max(b[5] for b in boxes))
        w, d, h = bx[1] - bx[0], bx[3] - bx[2], bx[5] - bx[4]
        if not (500.0 <= w <= 4500.0 and 500.0 <= d <= 4500.0 and 250.0 <= h <= 2200.0):
            continue
        if not any(in_block(bl, bx[0], bx[1], bx[2], bx[3], -50.0) for bl in BLOCKS):
            continue
        out.append({"label": label, "bounds": bx, "mats": sorted(set(m for m in mats if m))})
    out.sort(key=lambda c: (c["bounds"][0], c["bounds"][2], c["label"]))
    return out


def group_candidates(cands):
    """Boxes that stand together (gaps under WRAP_GAP) become one shell, as long as it stays under WRAP_MAX."""
    groups = []
    for c in cands:
        placed = False
        for g in groups:
            nb = (min(g["b"][0], c["bounds"][0]), max(g["b"][1], c["bounds"][1]),
                  min(g["b"][2], c["bounds"][2]), max(g["b"][3], c["bounds"][3]),
                  min(g["b"][4], c["bounds"][4]), max(g["b"][5], c["bounds"][5]))
            if nb[1] - nb[0] > WRAP_MAX or nb[3] - nb[2] > WRAP_MAX:
                continue
            if (g["b"][0] - WRAP_GAP < c["bounds"][1] and c["bounds"][0] - WRAP_GAP < g["b"][1]
                    and g["b"][2] - WRAP_GAP < c["bounds"][3] and c["bounds"][2] - WRAP_GAP < g["b"][3]):
                g["items"].append(c)
                g["b"] = nb
                placed = True
                break
        if not placed:
            groups.append({"items": [c], "b": c["bounds"]})
    return groups


def inside(b, s, tol=3.0):
    """True when the obstacle box b lies inside the wrapped group's bounds s (an ISM's instances are inside
    the component's union bounds, so they are skipped by containment, not by an exact match)."""
    return (b[0] >= s[0] - tol and b[1] <= s[1] + tol and b[2] >= s[2] - tol and b[3] <= s[3] + tol
            and b[4] >= s[4] - tol and b[5] <= s[5] + tol)


def blocked_except(clear, q, skips, margin=5.0):
    """None when the box q is clear, else what is in the way. Like Clearance.blocked_by, but the boxes this shell
    wraps do not count (they stand inside it by design). Uses Clearance's own scan, never a new one."""
    for name, r in CC.PROTECTED.items():
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return f"protected: {name}"
    for r in CC.WATER:
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return "protected: bay water"
    for i in clear._hits(q, margin):  # noqa: SLF001 - Clearance's own spatial query
        b, who = clear.boxes[i]
        if b is None:
            continue
        if any(inside(b, s) for s in skips):
            continue
        return who
    return None


def build_shell(b, clear, group, index):
    """A real sports pavilion fitted round one plain box or a group of them. The boxes are never touched."""
    b0 = group["b"]
    cx, cy = (b0[0] + b0[1]) / 2.0, (b0[2] + b0[3]) / 2.0
    block = next((bl for bl in BLOCKS if in_block(bl, cx, cy, cx, cy, 0.0)), None)
    if block is None:
        log(f"skip shell {index}: centre {cx:.0f},{cy:.0f} is not in a job block")
        return None
    yaw = front_yaw(block, cx, cy)
    if abs(yaw) == 90.0:
        hx, hy = (b0[3] - b0[2]) / 2.0 + WRAP_OFF, (b0[1] - b0[0]) / 2.0 + WRAP_OFF
    else:
        hx, hy = (b0[1] - b0[0]) / 2.0 + WRAP_OFF, (b0[3] - b0[2]) / 2.0 + WRAP_OFF
    skips = [it["bounds"] for it in group["items"]]
    label = ", ".join(it["label"] for it in group["items"])
    ew = min(hy * 1.2, 900.0)
    apron = max(ew, 460.0)                             # the canopy and the longest entrance stair
    xs, ys = [], []
    for lx in (-hx - WRAP_T, hx + WRAP_T):             # the shell plus its front apron, in world AABB
        for ly in (-hy - WRAP_T, hy + WRAP_T + apron):
            wx, wy = rel(cx, cy, yaw, lx, ly)
            xs.append(wx)
            ys.append(wy)
    bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)
    if not in_block(block, bx0, bx1, by0, by1, 50.0):
        log(f"skip shell over {label}: its footprint x {bx0:.0f}..{bx1:.0f}, y {by0:.0f}..{by1:.0f} leaves {block}")
        return None
    zs = ring_ground(clear, cx, cy, math.hypot(hx, hy) + 200.0, n=16)
    if len(zs) < 10:
        log(f"skip shell over {label}: no ground round it ({len(zs)} samples)")
        return None
    zmed = sorted(zs)[len(zs) // 2]                    # a neighbour's roof can be a sample: keep the band round it
    near = [z for z in zs if abs(z - zmed) <= 350.0]
    if len(near) < 6:
        log(f"skip shell over {label}: ground samples disagree ({min(zs):.0f}..{max(zs):.0f})")
        return None
    zmin, zmax = min(near), max(near)
    if zmax - zmin > 700.0:
        log(f"skip shell over {label}: ground varies {zmax - zmin:.0f} cm round it")
        return None
    base = zmax + 10.0
    top = max(b0[5] + 110.0, base + 360.0)
    par = 110.0
    walls = [(-hx - WRAP_T, hx + WRAP_T, -hy - WRAP_T, -hy, "back"),
             (-hx - WRAP_T, hx + WRAP_T, hy, hy + WRAP_T, "front"),
             (-hx - WRAP_T, -hx, -hy, hy, "left"),
             (hx, hx + WRAP_T, -hy, hy, "right")]
    for wx0, wx1, wy0, wy1, side in walls:
        x0, y0 = rel(cx, cy, yaw, wx0, wy0)
        x1, y1 = rel(cx, cy, yaw, wx1, wy1)
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), zmin - PLINTH_BELOW, top + par + 60.0)
        why = blocked_except(clear, q, skips)
        if why is not None:
            log(f"skip shell over {label}: its {side} wall is blocked by {why}")
            return None
    cw2 = min(2 * hx * 0.6, 1000.0)                    # the front apron: canopy posts and entrance steps
    x0, y0 = rel(cx, cy, yaw, -cw2 / 2.0, hy)
    x1, y1 = rel(cx, cy, yaw, cw2 / 2.0, hy + WRAP_T + apron)
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), zmin - PLINTH_BELOW, top + 340.0)
    why = blocked_except(clear, q, skips)
    if why is not None:
        log(f"skip shell over {label}: its entrance apron is blocked by {why}")
        return None
    # the roof deck and roof plant span the whole interior: nothing tall may stand between the wrapped boxes
    q = (bx0, bx1, by0, by1, top - 45.0, top + 110.0)
    why = blocked_except(clear, q, skips)
    if why is not None:
        log(f"skip shell over {label}: its roof is blocked by {why}")
        return None
    local = Batch()
    f = Frame(local, cx, cy, base, yaw)
    name = pick_name("shell", f"{index}-{group['items'][0]['label']}")
    build_pavilion_shell(f, clear, name, hx, hy, top - base, zmin - base, block)
    b.merge(local)

    # the wrapped boxes are claimed as this shell's inside, so later pieces never land on them
    clear.claim(bx0, bx1, by0, by1, zmin - PLINTH_BELOW, top + par)
    bump("wrapped box groups")
    log(f"wrapped {len(group['items'])} plain box(es) [{label}] in '{name}' "
        f"({2 * hx:.0f} x {2 * hy:.0f} cm, front {yaw:.0f})")
    return name


def build_pavilion_shell(f, clear, name, hx, hy, height, ground_drop, block):
    """The sports pavilion shell: plinth, panel walls, layered glass bands with lit rooms, blades, parapet,
    roof plant, entrance canopy and a lit name. Ground_drop is negative (lowest ground below the base)."""
    T = WRAP_T
    # plinth ring down to the lowest ground
    for sx in (-1.0, 1.0):
        f.box("shell_plinth", "plinth", sx * (hx + T / 2.0), 0.0, ground_drop - PLINTH_BELOW, -6.0, T + 10.0, 2 * hy + 2 * T)
        f.box("shell_plinth", "plinth", 0.0, sx * (hy + T / 2.0), ground_drop - PLINTH_BELOW, -6.0, 2 * hx + T, T + 10.0)
        f.box("shell_cap", "plinth_cap", sx * (hx + T / 2.0), 0.0, -6.0, 0.5, T + 16.0, 2 * hy + 2 * T + 8.0)
        f.box("shell_cap", "plinth_cap", 0.0, sx * (hy + T / 2.0), -6.0, 0.5, 2 * hx + T, T + 16.0)
    # walls between the glass bands (never behind them), one band of glass per storey
    band_z0 = 55.0
    bands = []
    k = 0
    while True:
        z0 = band_z0 + k * 380.0
        z1 = min(z0 + 250.0, height - 90.0)
        if z1 - z0 < 90.0:
            break
        bands.append((z0, z1))
        k += 1
    wall_spans, z = [], 0.5
    for bz0, bz1 in bands:
        wall_spans.append((z, bz0 - 8.0))
        z = bz1 + 8.0
    wall_spans.append((z, height - 30.0))
    for za, zb in wall_spans:
        if zb - za < 1.0:
            continue
        for sx in (-1.0, 1.0):
            f.box("shell_wall", "stone_white", sx * (hx + T / 2.0), 0.0, za, zb, T, 2 * hy + 2 * T)
            f.box("shell_wall", "stone_white", 0.0, sx * (hy + T / 2.0), za, zb, 2 * hx + T, T)
    for z0, z1 in bands:
        for sx in (-1.0, 1.0):
            f.box("shell_glass", "glass_dark", sx * (hx + T / 2.0), 0.0, z0, z1, 6.0, 2 * hy)
            f.box("shell_glass", "glass_dark", 0.0, sx * (hy + T / 2.0), z0, z1, 2 * hx, 6.0)
            f.box("shell_room", "window_gym", sx * (hx + 5.0), 0.0, z0 + 8.0, z1 - 8.0, 2.0, 2 * hy - 60.0)
            f.box("shell_room", "window_gym", 0.0, sx * (hy + 5.0), z0 + 8.0, z1 - 8.0, 2 * hx - 60.0, 2.0)
        for zz0, zz1 in ((z0 - 8.0, z0), (z1, z1 + 8.0)):
            for sx in (-1.0, 1.0):
                f.box("shell_band", "steel", sx * (hx + T / 2.0), 0.0, zz0, zz1, T + 12.0, 2 * hy + 2 * T + 12.0)
                f.box("shell_band", "steel", 0.0, sx * (hy + T / 2.0), zz0, zz1, 2 * hx + T, T + 12.0)
        _mullions(f, hx, hy, z0, z1, T)
    # corner blades
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("shell_blade", "dark_metal", sx * (hx + T), sy * (hy + T), 0.0, height + 10.0, 70.0, 70.0)
    # parapet, coping and roof deck
    for sx in (-1.0, 1.0):
        f.box("shell_parapet", "stone_white", sx * (hx + T / 2.0), 0.0, height - 30.0, height + 90.0, T, 2 * hy + 2 * T)
        f.box("shell_parapet", "stone_white", 0.0, sx * (hy + T / 2.0), height - 30.0, height + 90.0, 2 * hx + T, T)
        f.box("shell_coping", "steel", sx * (hx + T / 2.0), 0.0, height + 90.0, height + 100.0, T + 10.0, 2 * hy + 2 * T + 10.0)
        f.box("shell_coping", "steel", 0.0, sx * (hy + T / 2.0), height + 90.0, height + 100.0, 2 * hx + T, T + 10.0)
    f.box("shell_roof", "roof", 0.0, 0.0, height - 41.0, height - 31.0, 2 * hx + 2 * T - 20.0, 2 * hy + 2 * T - 20.0)
    # roof plant
    if hx > 500.0 and hy > 500.0:
        for k, (lx, ly) in enumerate(((-hx * 0.35, hy * 0.3), (hx * 0.25, -hy * 0.35))):
            f.box("shell_plant", "roof_metal", lx, ly, height - 30.0, height + 110.0, 280.0, 220.0)
            f.box("shell_plant_grille", "grille", lx + 141.0, ly, height - 20.0, height + 100.0, 2.0, 200.0)
    # entrance on the front (+y local): canopy, doors, sign, lanterns
    ew = min(hy * 1.2, 900.0)
    f.box("shell_entrance_recess", "black", 0.0, hy + T + 0.5, 0.0, 300.0, 500.0, 1.0)
    for s in (-1.0, 1.0):
        f.box("shell_door", "glass", s * 120.0, hy + T + 3.0, 0.0, 280.0, 230.0, 4.0)
        f.box("shell_door_frame", "dark_metal", s * 240.0, hy + T + 6.0, 0.0, 290.0, 8.0, 8.0)
        f.box("shell_door_frame", "dark_metal", s * 2.0, hy + T + 6.0, 0.0, 290.0, 4.0, 8.0)
    f.box("shell_door_head", "dark_metal", 0.0, hy + T + 6.0, 285.0, 292.0, 490.0, 8.0)
    f.box("shell_canopy", "stone_white", 0.0, hy + T + ew / 2.0, 300.0, 324.0, min(2 * hx * 0.6, 1000.0), ew)
    f.box("shell_soffit", "soffit_glow", 0.0, hy + T + ew / 2.0, 296.0, 300.0, min(2 * hx * 0.6, 1000.0) - 80.0, ew - 60.0)
    for s in (-1.0, 1.0):
        px = s * (min(2 * hx * 0.6, 1000.0) / 2.0 - 60.0)
        py = hy + T + ew - 60.0
        pg = site_ground(clear, *f.world(px, py))
        f.cyl("shell_canopy_post", "steel", px, py, min(0.0, (pg - f.oz) if pg is not None else 0.0), 296.0, 6.0)
        f.cyl("shell_lantern", "lantern", s * 230.0, hy + T + 14.0, 190.0, 240.0, 12.0)
    f.box("shell_signband", "black", 0.0, hy + T + 2.0, 340.0, 400.0, min(2 * hx * 0.8, 1500.0), 6.0)
    f.text("shell_name", name.upper(), 0.0, hy + T + 12.0, 370.0, 90.0, 30.0, (255, 244, 224))
    # a big screen on one side, framed
    if hx > 600.0:
        f.box("shell_screen_back", "black", hx + T + 7.0, 0.0, 180.0, 400.0, 10.0, 380.0)
        f.box("shell_screen_face", "screen", hx + T + 13.0, 0.0, 192.0, 388.0, 2.0, 356.0)
        f.box("shell_screen_edge", "glow_cool", hx + T + 13.0, 0.0, 388.0, 392.0, 2.0, 356.0)
    # steps down to the front ground when the base stands above it
    gz = site_ground(clear, *f.world(0.0, hy + T + ew + 60.0))
    if gz is not None and f.oz - gz > 30.0:
        drop = f.oz - gz
        n = int(math.ceil(drop / 17.0))
        if n > 14:
            log(f"  {name}: ground falls {drop:.0f} cm at the entrance; steps skipped (too tall)")
        else:
            for k in range(n):
                f.box("shell_step", "plinth_cap", 0.0, hy + T + 30.0 * k + 15.0, gz - f.oz - 30.0,
                      -drop * (k + 1) / n, min(2 * hx * 0.5, 480.0), 30.0)


def _mullions(f, hx, hy, z0, z1, T):
    """Vertical mullions every 1.5 m along the glass band on all four faces."""
    for sx in (-1.0, 1.0):
        n = max(1, int(2 * hy / 150.0))
        for i in range(n + 1):
            ly = -hy + 2 * hy * i / n
            f.box("shell_mullion", "mullion", sx * (hx + T / 2.0), ly, z0, z1, 10.0, 8.0)
    for sy in (-1.0, 1.0):
        n = max(1, int(2 * hx / 150.0))
        for i in range(n + 1):
            lx = -hx + 2 * hx * i / n
            f.box("shell_mullion", "mullion", lx, sy * (hy + T / 2.0), z0, z1, 8.0, 10.0)


# ================================================================== facilities
def court_pad(f, w, d, mk="play_pad", kerb="plinth_cap"):
    for sx in (-1.0, 1.0):
        f.box("court_kerb", kerb, sx * (w / 2.0 - 10.0), 0.0, 0.0, 8.0, 20.0, d)
        f.box("court_kerb", kerb, 0.0, sx * (d / 2.0 - 10.0), 0.0, 8.0, w - 40.0, 20.0)


def fence_run(f, x0, x1, ly, h=300.0, gate=None):
    """A dark metal and glass sports fence along one side (local x0..x1 at local y = ly), with an optional gate gap."""
    length = x1 - x0
    n = max(1, int(length / 300.0))
    for i in range(n + 1):
        lx = x0 + length * i / n
        f.cyl("fence_post", "dark_metal", lx, ly, 0.0, h, 5.0)
    spans = [(x0, x1)]
    if gate is not None:
        g0, g1 = gate
        spans = [(x0, g0), (g1, x1)]
        f.box("fence_gate", "dark_metal", (g0 + g1) / 2.0, ly, 0.0, h, g1 - g0, 6.0)
    for s0, s1 in spans:
        if s1 - s0 < 10.0:
            continue
        f.box("fence_glass", "glass", (s0 + s1) / 2.0, ly, 20.0, h - 20.0, s1 - s0, 3.0)
        f.box("fence_rail", "steel", (s0 + s1) / 2.0, ly, h - 20.0, h - 10.0, s1 - s0, 8.0)
        f.box("fence_rail", "steel", (s0 + s1) / 2.0, ly, 10.0, 20.0, s1 - s0, 8.0)


def floodlight(f, lx, ly, z0, h=800.0, yaw=0.0):
    f.cyl("flood_pole", "steel", lx, ly, z0, z0 + h, 8.0)
    f.cyl("flood_base", "dark_metal", lx, ly, z0, z0 + 40.0, 16.0)
    head = f.sub(lx, ly, yaw, h)
    head.box("flood_arm", "steel", 20.0, 0.0, -4.0, 4.0, 40.0, 8.0)
    head.box("flood_head", "dark_metal", 55.0, 0.0, -30.0, 30.0, 30.0, 110.0)
    head.box("flood_lens", "glow_white", 71.0, 0.0, -26.0, 26.0, 2.0, 100.0)


def district_sign(f):
    """A district gateway pylon: stone base, dark face with the district's name in lit letters, a warm underglow."""
    f.box("district_base", "plinth", 0.0, 0.0, -4.0, 20.0, 320.0, 120.0)
    f.box("district_cap", "plinth_cap", 0.0, 0.0, 20.0, 26.0, 300.0, 110.0)
    f.box("district_pylon", "stone_white", 0.0, 0.0, 26.0, 400.0, 240.0, 60.0)
    f.box("district_face", "black", 0.0, 31.0, 70.0, 356.0, 200.0, 6.0)
    f.text("district_name", NAMES["district"][0], 0.0, 36.0, 260.0, 90.0, 24.0, (255, 244, 224))
    f.text("district_sub", "SPORTS & RECREATION", 0.0, 36.0, 170.0, 90.0, 12.0, (190, 215, 235))
    f.box("district_glow", "glow_warm", 0.0, 34.0, 54.0, 60.0, 200.0, 4.0)
    bump("district signs")


def pylon_sign(f, lx, ly, z0, line1, line2=None):
    """A low stone pylon with a dark sign face and two lit lines of text, facing local +y."""
    f.box("pylon_base", "plinth", lx, ly, z0 - 4.0, z0 + 20.0, 150.0, 90.0)
    f.box("pylon_body", "stone_white", lx, ly, z0 + 20.0, z0 + 300.0, 90.0, 34.0)
    f.box("pylon_face", "black", lx, ly + 16.0, z0 + 60.0, z0 + 280.0, 74.0, 4.0)
    f.text("pylon_text", line1, lx, ly + 20.0, z0 + 190.0, 90.0, 17.0, (255, 244, 224))
    if line2:
        f.text("pylon_text2", line2, lx, ly + 20.0, z0 + 130.0, 90.0, 11.0, (200, 220, 235))
    f.box("pylon_glow", "glow_warm", lx, ly + 18.0, z0 + 46.0, z0 + 52.0, 74.0, 4.0)


def bleacher(f, lx, ly, z0, rows=4, length=900.0, yaw=0.0):
    """A small open bleacher: stepped seat rows on a steel frame, with a rail at the back."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(rows):
        z = 40.0 + k * 45.0
        bf.box("bleach_step", "concrete", 0.0, -k * 55.0, z - 45.0, z, length, 55.0)
        bf.box("bleach_seat", "seat", 0.0, -k * 55.0 - 10.0, z, z + 8.0, length - 60.0, 34.0)
    for s in (-1.0, 1.0):
        bf.box("bleach_side", "steel", s * (length / 2.0 - 8.0), -rows * 27.0 + 27.0, 0.0, 40.0 + rows * 45.0, 16.0, rows * 55.0 + 60.0)
    bf.box("bleach_backrail", "dark_metal", 0.0, -(rows - 1) * 55.0 - 30.0, 40.0 + (rows - 1) * 45.0, 40.0 + (rows - 1) * 45.0 + 8.0, length, 6.0)
    bump("bleachers")


def build_tennis(f, clear, rng, name):
    """One tennis court in a fenced surround: blue acrylic court, white lines, net, floodlights, a bench stand."""
    W, D = 3660.0, 1830.0
    court_pad(f, W, D)
    cw, cd = 2377.0, 1097.0
    f.box("tennis_surface", "line_blue", 0.0, 0.0, 0.0, 1.4, cw, cd)
    for s in (-1.0, 1.0):
        f.box("tennis_surround", "line_red", 0.0, s * (cd / 2.0 + 120.0), 0.0, 1.0, cw + 480.0, 240.0)
    lw = 5.0
    for s in (-1.0, 1.0):                                  # baselines and doubles sidelines
        f.box("tennis_line", "line_white", s * cw / 2.0, 0.0, 1.4, 1.8, lw, cd)
        f.box("tennis_line", "line_white", 0.0, s * cd / 2.0, 1.4, 1.8, cw, lw)
    for s in (-1.0, 1.0):                                  # singles sidelines
        f.box("tennis_line", "line_white", 0.0, s * 411.5, 1.4, 1.8, cw - 20.0, lw)
    f.box("tennis_line", "line_white", 0.0, 0.0, 1.4, 1.8, cw, lw)                 # net line
    for s in (-1.0, 1.0):                                  # service lines and centre service line
        f.box("tennis_line", "line_white", s * 640.0, 0.0, 1.4, 1.8, lw, 2 * 411.5)
        f.box("tennis_line", "line_white", s * 320.0, 0.0, 1.4, 1.8, 640.0, lw)
        f.box("tennis_line", "line_white", s * (cw / 2.0 - 8.0), 0.0, 1.4, 1.8, 16.0, lw)   # centre marks
    for s in (-1.0, 1.0):                                  # net posts and the net
        f.cyl("net_post", "black", 0.0, s * 640.0, 0.0, 107.0, 5.0)
        f.box("net_band", "line_white", 0.0, s * 320.0, 100.0, 106.0, 4.0, 640.0)
    for i in range(60):                                    # the net cords, sagging to 91.4 in the middle
        ly = -640.0 + 1280.0 * (i + 0.5) / 60.0
        zt = 106.0 - 14.0 * (1.0 - abs(ly) / 640.0) - 4.0
        f.box("net_cord", "line_white", 0.0, ly, 0.0, zt, 1.0, 2.0)
    f.box("net_centre_strap", "line_white", 0.0, 0.0, 0.0, 94.0, 2.0, 5.0)
    for sx in (-1.0, 1.0):
        fence_run(f, -W / 2.0 + 40.0, W / 2.0 - 40.0, sx * (D / 2.0 - 40.0),
                  gate=(280.0, 480.0) if sx > 0 else None)
        fence_run(f.sub(sx * (W / 2.0 - 40.0), 0.0, 90.0), -D / 2.0 + 40.0, D / 2.0 - 40.0, 0.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            floodlight(f, sx * (W / 2.0 - 200.0), sy * (D / 2.0 - 200.0), 0.0, yaw=math.degrees(math.atan2(-sy, -sx)))
    bleacher(f, 0.0, -(D / 2.0 - 330.0), 0.0, rows=3, length=600.0, yaw=0.0)
    bench(f, 0.0, D / 2.0 - 140.0, 0.0, 180.0)
    pylon_sign(f, -(W / 2.0 - 120.0), D / 2.0 - 100.0, 0.0, name.upper(), "COURT 01")
    bump("tennis courts")


def build_basket(f, clear, rng, name):
    """A full outdoor basketball court: acrylic surface, painted key/arcs, two hoops, bleachers, fence, lights."""
    W, D = 3400.0, 2200.0
    court_pad(f, W, D)
    cw, cd = 2800.0, 1500.0
    f.box("bball_surface", "line_blue", 0.0, 0.0, 0.0, 1.4, cw, cd)
    lw = 5.0
    for s in (-1.0, 1.0):
        f.box("bball_line", "line_white", s * cw / 2.0, 0.0, 1.4, 1.8, lw, cd)
        f.box("bball_line", "line_white", 0.0, s * cd / 2.0, 1.4, 1.8, cw, lw)
    f.box("bball_line", "line_white", 0.0, 0.0, 1.4, 1.8, lw, cd)
    for i in range(24):                                  # centre circle from segments
        a = 2.0 * math.pi * (i + 0.5) / 24
        f.box("bball_centre", "line_white", 180.0 * math.cos(a), 180.0 * math.sin(a), 1.4, 1.8,
              2.0 * math.pi * 180.0 / 24 + 2.0, lw, yaw=math.degrees(a) + 90.0)
    for sx in (-1.0, 1.0):
        ft = cw / 2.0 - 580.0                             # free-throw line, 5.8 m from the baseline
        for sy in (-1.0, 1.0):                            # the lane's two sides
            f.box("bball_key", "line_white", sx * (cw / 2.0 - 290.0), sy * 245.0, 1.4, 1.8, 580.0, lw)
        f.box("bball_key", "line_white", sx * ft, 0.0, 1.4, 1.8, lw, 490.0)
        for i in range(16):                              # the free-throw circle
            a = 2.0 * math.pi * (i + 0.5) / 16
            f.box("bball_ft", "line_white", sx * ft + 180.0 * math.cos(a), 180.0 * math.sin(a), 1.4, 1.8,
                  2.0 * math.pi * 180.0 / 16 + 2.0, lw, yaw=math.degrees(a) + 90.0)
        hoop_x = sx * (cw / 2.0 - 213.0)
        pts = []
        for i in range(15):                              # the three-point arc round the hoop
            a = math.radians(-76.0 + 152.0 * i / 14)
            pts.append((hoop_x - sx * 680.0 * math.cos(a), 680.0 * math.sin(a)))
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            seg = math.hypot(x1 - x0, y1 - y0)
            f.box("bball_arc", "line_white", (x0 + x1) / 2.0, (y0 + y1) / 2.0, 1.4, 1.8, seg + 2.0, lw,
                  yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
        for sy in (-1.0, 1.0):                            # the straight corner lines by the sideline
            f.box("bball_arc", "line_white", sx * (cw / 2.0 - 80.0), sy * 660.0, 1.4, 1.8, 160.0, lw)
        # hoop: post, arm, backboard, target, rim and net
        f.cyl("hoop_post", "dark_metal", sx * (cw / 2.0 - 90.0), 0.0, 0.0, 340.0, 8.0)
        f.box("hoop_arm", "dark_metal", sx * (cw / 2.0 - 140.0), 0.0, 330.0, 336.0, 100.0, 6.0)
        f.box("hoop_board", "glass", sx * (cw / 2.0 - 190.0), 0.0, 275.0, 350.0, 4.0, 180.0)
        f.box("hoop_target", "line_orange", sx * (cw / 2.0 - 192.5), 0.0, 300.0, 335.0, 1.0, 60.0)
        f.box("hoop_target", "line_orange", sx * (cw / 2.0 - 192.5), 0.0, 300.0, 303.0, 1.0, 60.0)
        for i in range(12):
            a = 2.0 * math.pi * (i + 0.5) / 12
            f.box("hoop_rim", "line_orange", sx * (cw / 2.0 - 213.0) + 23.0 * math.cos(a),
                  23.0 * math.sin(a), 305.0, 307.0, 2.0 * math.pi * 23.0 / 12 + 1.5, 3.0, yaw=math.degrees(a) + 90.0)
        for i in range(8):
            a = 2.0 * math.pi * (i + 0.5) / 8
            f.box("hoop_net", "line_white", sx * (cw / 2.0 - 213.0) + 17.0 * math.cos(a),
                  17.0 * math.sin(a), 245.0, 305.0, 2.0, 2.0)
    for sx in (-1.0, 1.0):
        fence_run(f, -W / 2.0 + 40.0, W / 2.0 - 40.0, sx * (D / 2.0 - 40.0))
    bleacher(f, 0.0, -(D / 2.0 - 330.0), 0.0, rows=4, length=1000.0, yaw=0.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            floodlight(f, sx * (W / 2.0 - 200.0), sy * (D / 2.0 - 200.0), 0.0, yaw=math.degrees(math.atan2(-sy, -sx)))
    bin_(f, W / 2.0 - 150.0, D / 2.0 - 100.0, 0.0)
    pylon_sign(f, -(W / 2.0 - 120.0), D / 2.0 - 100.0, 0.0, name.upper(), "FULL COURT")
    bump("basketball courts")


def build_half_court(f, clear, rng, name):
    """A 3x3 half court: one hoop, painted arc and key, a bench and a small fence behind the hoop."""
    W, D = 1600.0, 1400.0
    f.box("half_surface", "line_blue", 0.0, 0.0, 0.0, 1.4, W - 60.0, D - 60.0)
    lw = 5.0
    f.box("half_line", "line_white", 0.0, -(D / 2.0 - 30.0), 1.4, 1.8, W - 60.0, lw)
    f.box("half_line", "line_white", 0.0, 0.0, 1.4, 1.8, lw, D - 60.0)
    hy = -(D / 2.0 - 143.0)                              # the hoop
    pts = []
    for i in range(21):                                  # the 3x3 arc round the hoop
        a = math.pi * i / 20
        pts.append((620.0 * math.cos(a), hy + 620.0 * math.sin(a)))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        f.box("half_arc", "line_white", (x0 + x1) / 2.0, (y0 + y1) / 2.0, 1.4, 1.8, seg + 2.0, lw,
              yaw=math.degrees(math.atan2(y1 - y0, x1 - x0)))
    f.box("half_key", "line_white", 0.0, -(D / 2.0 - 250.0), 1.4, 1.8, 320.0, lw)
    for sx in (-1.0, 1.0):
        f.box("half_key", "line_white", sx * 160.0, -(D / 2.0 - 140.0), 1.4, 1.8, lw, 220.0)
    f.cyl("half_post", "dark_metal", 0.0, -(D / 2.0 - 20.0), 0.0, 340.0, 8.0)
    f.box("half_arm", "dark_metal", 0.0, -(D / 2.0 - 70.0), 330.0, 336.0, 6.0, 100.0)
    f.box("half_board", "glass", 0.0, -(D / 2.0 - 120.0), 275.0, 350.0, 180.0, 4.0)
    f.box("half_target", "line_orange", 0.0, -(D / 2.0 - 117.5), 300.0, 335.0, 60.0, 1.0)
    for i in range(12):
        a = 2.0 * math.pi * (i + 0.5) / 12
        f.box("half_rim", "line_orange", 23.0 * math.cos(a), -(D / 2.0 - 143.0) + 23.0 * math.sin(a),
              305.0, 307.0, 2.0 * math.pi * 23.0 / 12 + 1.5, 3.0, yaw=math.degrees(a) + 90.0)
    for i in range(8):
        a = 2.0 * math.pi * (i + 0.5) / 8
        f.box("half_net", "line_white", 17.0 * math.cos(a), -(D / 2.0 - 143.0) + 17.0 * math.sin(a),
              245.0, 305.0, 2.0, 2.0)
    fence_run(f, -W / 2.0 + 30.0, W / 2.0 - 30.0, -(D / 2.0 - 30.0))
    bench(f, W / 2.0 - 150.0, 0.0, 0.0, -90.0)
    pylon_sign(f, -(W / 2.0 - 100.0), D / 2.0 - 80.0, 0.0, name.upper(), "3X3")
    bump("half courts")


def build_padel(f, clear, rng, name):
    """Two glass-walled padel courts side by side: turf, lines, nets, glass walls with mesh above, lights."""
    W, D = 2000.0, 2300.0
    court_pad(f, W, D)
    for k, oy in enumerate((-575.0, 575.0)):
        f.box("padel_surface", "line_blue", 0.0, oy, 0.0, 1.2, 2000.0, 1000.0)
        lw = 5.0
        for s in (-1.0, 1.0):
            f.box("padel_line", "line_white", s * 1000.0, oy, 1.2, 1.6, lw, 1000.0)
            f.box("padel_line", "line_white", 0.0, oy + s * 500.0, 1.2, 1.6, 2000.0, lw)
            f.box("padel_line", "line_white", s * 320.0, oy, 1.2, 1.6, lw, 1000.0)
        f.box("padel_line", "line_white", 0.0, oy, 1.2, 1.6, 2000.0, lw)
        f.box("padel_net", "line_white", 0.0, oy, 0.0, 88.0, 4.0, 1000.0)
        f.box("padel_net_band", "line_white", 0.0, oy, 84.0, 90.0, 6.0, 1000.0)
        for s in (-1.0, 1.0):
            f.cyl("padel_post", "black", s * 1000.0, oy, 0.0, 92.0, 5.0)
            for sy in (-1.0, 1.0):                       # glass walls: low solid glass, mesh above
                f.box("padel_glass", "glass", s * 1000.0, oy + sy * 250.0, 0.0, 300.0, 8.0, 500.0)
            f.box("padel_mesh", "dark_metal", s * 1000.0, oy, 300.0, 400.0, 4.0, 1000.0)
            f.box("padel_frame", "steel", s * 1000.0, oy, 396.0, 404.0, 12.0, 1000.0)
        for sy in (-1.0, 1.0):
            f.box("padel_glass", "glass", 0.0, oy + sy * 500.0, 0.0, 300.0, 2000.0, 8.0)
            f.box("padel_mesh", "dark_metal", 0.0, oy + sy * 500.0, 300.0, 400.0, 2000.0, 4.0)
        for lx in (-600.0, 600.0):
            f.box("padel_light_bar", "glow_white", lx, oy, 401.0, 406.0, 120.0, 8.0)
    for sy in (-1150.0, 1150.0):
        f.box("padel_cage", "dark_metal", 0.0, sy, 0.0, 6.0, 2100.0, 8.0)
    pylon_sign(f, -(W / 2.0 - 100.0), D / 2.0 - 80.0, 0.0, name.upper(), "PADEL")
    bump("padel courts", 2)


def build_volley(f, clear, rng, name):
    """A sand volleyball court: stone kerb, sand bed, net with band and antennae, benches."""
    W, D = 2400.0, 1500.0
    f.box("volley_sand", "sand", 0.0, 0.0, 0.0, 30.0, 1800.0, 900.0)
    for s in (-1.0, 1.0):
        f.box("volley_kerb", "plinth_cap", 0.0, s * 470.0, 0.0, 40.0, 1840.0, 40.0)
        f.box("volley_kerb", "plinth_cap", s * 920.0, 0.0, 0.0, 40.0, 40.0, 900.0)
        f.cyl("volley_post", "steel", 0.0, s * 550.0, 0.0, 255.0, 6.0)
        f.cyl("volley_post_base", "dark_metal", 0.0, s * 550.0, 0.0, 20.0, 14.0)
    f.box("volley_net", "line_white", 0.0, 0.0, 200.0, 224.0, 3.0, 1100.0)
    for i in range(40):
        ly = -550.0 + 1100.0 * (i + 0.5) / 40.0
        f.box("volley_mesh", "line_white", 0.0, ly, 0.0, 200.0, 1.0, 2.0)
    for s in (-1.0, 1.0):
        f.box("volley_band", "line_white", 0.0, s * 550.0, 224.0, 230.0, 3.0, 6.0)
        f.cyl("volley_antenna", "line_orange", 0.0, s * 550.0, 200.0, 290.0, 1.0)
    for s in (-1.0, 1.0):                                  # court lines under the sand edge
        f.box("volley_line", "line_blue", s * 800.0, 0.0, 30.0, 30.6, 4.0, 800.0)
        f.box("volley_line", "line_blue", 0.0, s * 400.0, 30.0, 30.6, 1600.0, 4.0)
    bench(f, -W / 2.0 + 150.0, 0.0, 0.0, 90.0)
    bench(f, W / 2.0 - 150.0, 0.0, 0.0, -90.0)
    pylon_sign(f, -(W / 2.0 - 100.0), D / 2.0 - 80.0, 0.0, name.upper(), "BEACH VOLLEY")
    bump("volleyball courts")


def build_sprint(f, clear, rng, name):
    """A four-lane sprint straight with a long-jump pit and a rubber runway."""
    W, D = 6100.0, 1100.0
    f.box("track_surface", "track", 0.0, 0.0, 0.0, 1.2, W, 560.0)
    for k in range(5):
        f.box("track_lane", "line_white", 0.0, -280.0 + k * 140.0, 1.2, 1.6, W, 5.0)
    for s in (-1.0, 1.0):
        f.box("track_line", "line_white", s * (W / 2.0 - 60.0), 0.0, 1.2, 1.6, 5.0, 560.0)
        f.box("track_mark", "line_white", s * (W / 2.0 - 400.0), 0.0, 1.2, 1.6, 5.0, 560.0)
    for k in range(4):
        f.box("track_hash", "line_white", -W / 2.0 + 200.0, -280.0 + 70.0 + k * 140.0, 1.2, 1.6, 10.0, 60.0)
    # long jump: runway along the pad's north side, board, then the sand pit at the east end
    f.box("jump_runway", "track", W / 2.0 - 1600.0, 400.0, 0.0, 1.0, 1440.0, 122.0)
    f.box("jump_board", "line_white", W / 2.0 - 880.0, 400.0, 1.0, 3.0, 20.0, 122.0)
    f.box("jump_pit", "sand", W / 2.0 - 500.0, 400.0, 0.0, 6.0, 700.0, 290.0)
    for s in (-1.0, 1.0):
        f.box("jump_kerb", "plinth_cap", W / 2.0 - 500.0, 400.0 + s * 155.0, 0.0, 10.0, 740.0, 20.0)
        f.box("jump_kerb", "plinth_cap", W / 2.0 - 500.0 + s * 370.0, 400.0, 0.0, 10.0, 20.0, 290.0)
    # start blocks and a timing mast
    for k in range(4):
        f.box("start_block", "dark_metal", -W / 2.0 + 320.0, -280.0 + 70.0 + k * 140.0, 0.0, 18.0, 30.0, 60.0,
              pitch=18.0)
    f.cyl("timing_mast", "steel", W / 2.0 - 80.0, -360.0, 0.0, 500.0, 6.0)
    f.box("timing_head", "dark_metal", W / 2.0 - 80.0, -360.0, 500.0, 540.0, 24.0, 80.0)
    f.box("timing_face", "screen", W / 2.0 - 93.0, -360.0, 505.0, 535.0, 2.0, 60.0)
    pylon_sign(f, -W / 2.0 + 100.0, -D / 2.0 + 100.0, 0.0, name.upper(), "400 M STRAIGHT")
    bump("sprint straights")


def build_gym(f, clear, rng, name):
    """An outdoor fitness garden: rubber pad, pull-up rig, dip bars, benches, a stretch rail."""
    W, D = 1400.0, 800.0
    f.box("gym_pad", "rubber", 0.0, 0.0, 0.0, 1.5, W, D)
    for s in (-1.0, 1.0):
        f.box("gym_kerb", "plinth_cap", s * (W / 2.0 - 8.0), 0.0, 0.0, 6.0, 16.0, D)
        f.box("gym_kerb", "plinth_cap", 0.0, s * (D / 2.0 - 8.0), 0.0, 6.0, W, 16.0)
    for lx in (-420.0, 0.0, 420.0):
        for sy in (-1.0, 1.0):
            f.cyl("gym_rig_post", "steel", lx, sy * 200.0, 0.0, 240.0, 6.0)
        f.rod("gym_rig_bar", "steel", lx, 0.0, 240.0, 400.0, 4.0, roll=90.0)
        f.rod("gym_pullup", "steel", lx, 0.0, 226.0, 400.0, 3.5, roll=90.0)
    for lx in (-600.0, 600.0):
        f.cyl("gym_dip_post", "dark_metal", lx, -260.0, 0.0, 110.0, 5.0)
        f.cyl("gym_dip_post", "dark_metal", lx, -100.0, 0.0, 110.0, 5.0)
        f.rod("gym_dip_bar", "steel", lx, -180.0, 110.0, 160.0, 3.0, roll=90.0)
    bench(f, 0.0, D / 2.0 - 120.0, 0.0, 180.0)
    f.cyl("gym_water", "steel", W / 2.0 - 120.0, D / 2.0 - 120.0, 0.0, 100.0, 10.0)
    f.cyl("gym_water_top", "water", W / 2.0 - 120.0, D / 2.0 - 120.0, 100.0, 102.0, 8.0)
    pylon_sign(f, -(W / 2.0 - 100.0), D / 2.0 - 80.0, 0.0, name.upper(), "OUTDOOR FITNESS")
    bump("outdoor gyms")


def ring_wall(f, label, mk, radius, thick, z0, z1, n=24):
    """A round wall as short tangential boxes, joints overlapping so the ring stays closed."""
    for i in range(n):
        a0, a1 = 2.0 * math.pi * i / n, 2.0 * math.pi * (i + 1) / n
        x0, y0 = radius * math.cos(a0), radius * math.sin(a0)
        x1, y1 = radius * math.cos(a1), radius * math.sin(a1)
        ln = math.hypot(x1 - x0, y1 - y0) + 2.0
        f.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z0, z1, ln, thick,
              yaw=math.degrees((a0 + a1) / 2.0) + 90.0)


def build_fountain(f, clear, rng, name):
    """A round plaza fountain: stone rim, blue water, a central bowl and jets, a bench ring."""
    R = 650.0
    f.cyl("fount_plinth", "plinth", 0.0, 0.0, 0.0, 8.0, R + 40.0)
    ring_wall(f, "fount_rim", "plinth_cap", R - 20.0, 40.0, 8.0, 40.0)
    f.cyl("fount_basin", "granite", 0.0, 0.0, 8.0, 28.0, R - 40.0)
    f.cyl("fount_water", "water", 0.0, 0.0, 28.0, 31.0, R - 60.0)
    f.cyl("fount_stem", "stone_white", 0.0, 0.0, 28.0, 160.0, 60.0)
    f.cyl("fount_bowl", "stone_white", 0.0, 0.0, 150.0, 170.0, 180.0, ry=180.0)
    ring_wall(f, "fount_bowl_lip", "stone_white", 175.0, 20.0, 170.0, 190.0, n=16)
    f.cyl("fount_bowl_water", "water", 0.0, 0.0, 170.0, 172.0, 160.0)
    f.cyl("fount_finial", "brass", 0.0, 0.0, 180.0, 230.0, 12.0)
    for k in range(8):
        a = k * 45.0
        jx, jy = rel(0.0, 0.0, a, 100.0, 0.0)
        f.cyl("fount_jet", "jet", jx, jy, 30.0, 130.0, 3.0)
    for k in range(4):
        a = 45.0 + k * 90.0
        bx, by = rel(0.0, 0.0, a, R + 100.0, 0.0)
        bench(f, bx, by, 0.0, a + 180.0)
    f.text("fount_name", name.upper(), 0.0, -(R + 21.0), 30.0, -90.0, 12.0, (240, 245, 255))
    bump("fountains")


# ================================================================== facilities table and fitting
# (key, w, d, clearance height, block keep, max slope, apron past the plinth, builder)
FACILITIES = (
    ("pavilion", 2200.0, 1500.0, 980.0, 1500.0, 300.0, 220.0, None),
    ("tennis", 3660.0, 1830.0, 1050.0, 500.0, 150.0, 0.0, build_tennis),
    ("basket", 3400.0, 2200.0, 1050.0, 500.0, 150.0, 0.0, build_basket),
    ("padel", 2000.0, 2300.0, 700.0, 500.0, 150.0, 0.0, build_padel),
    ("half_court", 1600.0, 1400.0, 500.0, 500.0, 150.0, 0.0, build_half_court),
    ("volley", 2400.0, 1500.0, 400.0, 500.0, 150.0, 0.0, build_volley),
    ("sprint", 6100.0, 1100.0, 600.0, 500.0, 150.0, 0.0, build_sprint),
    ("gym", 1400.0, 800.0, 300.0, 500.0, 150.0, 0.0, build_gym),
    ("fountain", 1400.0, 1400.0, 260.0, 500.0, 150.0, 0.0, build_fountain),
)
MAX_PER_BLOCK = 5


def build_facilities(b, clear, block, rng):
    built = 0
    for key, w, d, h, keep, slope, apron, builder in FACILITIES:
        if built >= MAX_PER_BLOCK:
            break
        spots = block_spots(block, w, d, keep)[:40]
        if not spots:
            log(f"skip {key} on {block}: the block has no room for a {w / 100:.0f} x {d / 100:.0f} m lot")
            continue
        yaw = district_yaw(block)
        s = find_lot(clear, block, spots, w, d, h, yaw, f"{key} on {block}", slope=slope, keep=keep, apron=apron)
        if s is None:
            continue
        local = Batch()
        f = Frame(local, s["cx"], s["cy"], s["base"], s["yaw"])
        try:
            plinth(f, s)
            name = pick_name(key, block + key)
            if key == "pavilion":
                build_pavilion(f, clear, rng, name)
            else:
                # the lot's plaza slab out to the plinth cap ring, so no trough is left round the facility
                f.box("site_apron", "play_pad", 0.0, 0.0, -18.0, 0.0, w + 2 * RIM - 40.0, d + 2 * RIM - 40.0)
                builder(f, clear, rng, name)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {key} on {block}, nothing kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"{key} {block} (error)")
            continue
        claim_site(clear, s, margin=20.0)
        b.merge(local)
        built += 1
        bump("facilities")
        log(f"{block}: {key} '{name}' at {s['cx']:.0f},{s['cy']:.0f} (base {s['base']:.0f}, ground {s['mn']:.0f}..{s['mx']:.0f})")
    return built


def build_pavilion(f, clear, rng, name):
    """The sports pavilion: a glass-fronted hall with white stone piers, a deep canopy, a lit gym behind the
    glass, a roof terrace rail and roof plant."""
    W, D, H = 2200.0, 1500.0, 760.0
    T = 30.0
    for sx in (-1.0, 1.0):
        f.box("pav_wall", "stone_white", sx * (W / 2.0 - T / 2.0), 0.0, 0.0, H, T, D)
    f.box("pav_wall", "stone_white", 0.0, -(D / 2.0 - T / 2.0), 0.0, H, W, T)
    f.box("pav_wall", "stone_white", 0.0, D / 2.0 - T / 2.0, 640.0, H, W, T)
    f.box("pav_core", "stone_white", -200.0, 0.0, 4.0, H - 60.0, W - 700.0, D - 500.0)
    f.box("pav_floor", "concrete", 0.0, 0.0, -18.0, 4.0, W + 2 * RIM - 40.0, D + 2 * RIM - 40.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("pav_pier", "stone_white", sx * (W / 2.0 - 50.0), sy * (D / 2.0 - 50.0), 0.0, H + 40.0, 110.0, 110.0)
    # glass front (+y) with lit gym behind
    f.box("pav_glass", "glass", 0.0, D / 2.0 - 10.0, 30.0, 640.0, W - 220.0, 8.0)
    f.box("pav_gym", "window_gym", 0.0, D / 2.0 - 200.0, 40.0, 630.0, W - 500.0, 6.0)
    f.box("pav_gym_band", "dark_metal", 0.0, D / 2.0 - 196.0, 320.0, 330.0, W - 520.0, 4.0)
    n = int((W - 220.0) / 160.0)
    for i in range(n + 1):
        lx = -(W - 220.0) / 2.0 + (W - 220.0) * i / n
        f.box("pav_mullion", "mullion", lx, D / 2.0 - 10.0, 30.0, 640.0, 10.0, 12.0)
    for z0, z1, mk in ((0.5, 30.0, "plinth_cap"), (645.0, 660.0, "steel"), (H - 32.0, H - 2.0, "steel")):
        f.box("pav_band", mk, 0.0, D / 2.0 + 10.0, z0, z1, W + 20.0, 20.0)
        f.box("pav_band", mk, 0.0, -(D / 2.0 + 10.0), z0, z1, W + 20.0, 20.0)
        f.box("pav_band", mk, W / 2.0 + 10.0, 0.0, z0, z1, 20.0, D + 20.0)
        f.box("pav_band", mk, -(W / 2.0 + 10.0), 0.0, z0, z1, 20.0, D + 20.0)
    # doors and canopy
    for s in (-1.0, 1.0):
        f.box("pav_door", "glass", s * 160.0, D / 2.0 - 3.5, 0.0, 280.0, 300.0, 4.0)
        f.box("pav_door_frame", "dark_metal", s * 320.0, D / 2.0 - 1.0, 0.0, 290.0, 8.0, 10.0)
    f.box("pav_door_head", "dark_metal", 0.0, D / 2.0 - 1.0, 286.0, 294.0, 650.0, 10.0)
    f.box("pav_canopy", "stone_white", 0.0, D / 2.0 + 180.0, 320.0, 344.0, 1300.0, 360.0)
    f.box("pav_soffit", "soffit_glow", 0.0, D / 2.0 + 180.0, 316.0, 320.0, 1200.0, 280.0)
    for s in (-1.0, 1.0):
        px, py = s * 560.0, D / 2.0 + 320.0
        pg = site_ground(clear, *f.world(px, py))
        f.cyl("pav_canopy_post", "steel", px, py, min(0.0, (pg - f.oz) if pg is not None else 0.0), 316.0, 6.0)
    f.box("pav_signband", "black", 0.0, D / 2.0 + 4.0, 360.0, 420.0, 1400.0, 6.0)
    f.text("pav_name", name.upper(), 0.0, D / 2.0 + 12.0, 390.0, 90.0, 26.0, (255, 244, 224))
    f.light("pav_light", 0.0, D / 2.0 + 120.0, 250.0, 1400.0, 1300.0, (255, 232, 200))
    # roof terrace: deck, glass rail, planters and a screen
    f.box("pav_roof", "roof", 0.0, 0.0, H + 0.5, H + 16.0, W - 10.0, D - 10.0)
    for sx in (-1.0, 1.0):
        f.box("pav_parapet", "stone_white", sx * (W / 2.0 - 20.0), 0.0, H, H + 70.0, 20.0, D)
        f.box("pav_parapet", "stone_white", 0.0, sx * (D / 2.0 - 20.0), H, H + 70.0, W, 20.0)
        f.box("pav_rail_glass", "glass", sx * (W / 2.0 - 30.0), 0.0, H + 70.0, H + 150.0, 4.0, D - 200.0)
        f.box("pav_rail_glass", "glass", 0.0, sx * (D / 2.0 - 30.0), H + 70.0, H + 150.0, W - 200.0, 4.0)
    for k, (lx, ly) in enumerate(((-500.0, -300.0), (450.0, 250.0))):
        f.box("pav_plant", "roof_metal", lx, ly, H + 16.0, H + 150.0, 260.0, 200.0)
        f.box("pav_plant_grille", "grille", lx + 131.0, ly, H + 26.0, H + 140.0, 2.0, 180.0)
    f.box("pav_screen_back", "black", -W / 2.0, 0.0, 430.0, 620.0, 8.0, 480.0)
    f.box("pav_screen", "screen", -W / 2.0 - 5.0, 0.0, 440.0, 610.0, 2.0, 460.0)
    f.box("pav_screen_edge", "glow_cool", -W / 2.0 - 5.0, 0.0, 610.0, 614.0, 2.0, 460.0)
    bump("pavilions")


# ================================================================== street dressing
def dress_block(b, clear, block, rng):
    """Palms, trees, benches, bins, bollards, planters and banner poles along the paving edge, each checked."""
    x0, x1, y0, y1 = OP.block(block)
    inset = PAVE_KEEP + 350.0
    # (outward normal yaw, walking yaw, u0, u1, fixed coordinate)
    edges = (
        (90.0, 0.0, x0 + inset, x1 - inset, y1 - inset),      # north edge
        (-90.0, 180.0, x0 + inset, x1 - inset, y0 + inset),   # south edge
        (0.0, 90.0, y0 + inset, y1 - inset, x1 - inset),      # east edge
        (180.0, -90.0, y0 + inset, y1 - inset, x0 + inset),   # west edge
    )
    for normal, walk, u0, u1, fixed in edges:
        u = u0 + 500.0
        k = 0
        while u < u1 - 500.0:
            wx, wy = (u, fixed) if walk in (0.0, 180.0) else (fixed, u)
            f = Frame(b, wx, wy, 0.0, walk)
            kind = k % 6
            if kind == 0:
                _dress_one(clear, f, "palm", 450.0, 450.0, 820.0,
                           lambda ff: palm(ff, rng, 0.0, 0.0, 0.0, rng.uniform(520.0, 700.0)))
            elif kind == 1:
                _dress_one(clear, f, "tree", 420.0, 420.0, 1150.0,
                           lambda ff: tree(ff, rng, 0.0, 0.0, 0.0, rng.uniform(850.0, 1050.0)))
            elif kind == 2:
                _dress_one(clear, f, "bench", 100.0, 170.0, 120.0,
                           lambda ff: bench(ff, 0.0, 0.0, 0.0, normal + 180.0 - walk))
            elif kind == 3:
                _dress_one(clear, f, "lamp", 40.0, 40.0, 500.0, lambda ff: lamp_post(ff, 0.0, 0.0, 0.0))
            elif kind == 4:
                _dress_one(clear, f, "bin", 40.0, 40.0, 120.0, lambda ff: bin_(ff, 0.0, 0.0, 0.0))
            else:
                _dress_one(clear, f, "planter", 320.0, 70.0, 120.0,
                           lambda ff: planter_bed(ff, rng, 0.0, 0.0, 0.0, 620.0, 70.0))
            u += 1600.0
            k += 1
        # bollards and banner poles along the whole edge
        u = u0 + 300.0
        while u < u1 - 300.0:
            wx, wy = (u, fixed) if walk in (0.0, 180.0) else (fixed, u)
            f = Frame(b, wx, wy, 0.0, walk)
            if int((u - u0) / 300.0) % 7 == 0:
                _dress_one(clear, f, "banner", 90.0, 90.0, 700.0,
                           lambda ff: banner_pole(ff, 0.0, 0.0, 0.0, 620.0))
            else:
                _dress_one(clear, f, "bollard", 16.0, 16.0, 92.0, lambda ff: bollard(ff, 0.0, 0.0, 0.0))
            u += 620.0
    # a district gateway pylon on the edge facing the district centre
    dyaw = district_yaw(block)
    for off in (0.0, -2600.0, 2600.0, -4100.0, 4100.0):
        gx, gy = rel((x0 + x1) / 2.0, (y0 + y1) / 2.0, dyaw, 4500.0 - 650.0, off)
        f = Frame(b, gx, gy, 0.0, dyaw - 90.0)
        if _dress_one(clear, f, "district sign", 170.0, 70.0, 440.0, lambda ff: district_sign(ff)):
            break


def _dress_one(clear, f, what, hx, hy, h, build):
    wx, wy = f.world(0.0, 0.0)
    z = site_ground(clear, wx, wy)
    if z is None:
        return False
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=f"{what} at {wx:.0f},{wy:.0f}"):
        return False
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    build(Frame(f.b, wx, wy, z, f.yaw))
    return True


# ================================================================== run
def destroy_own():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")


def run():
    load_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(seed("cl_sports_boxes"))
    b = Batch()

    # 1. the plain boxes become real sports pavilions
    cands = plain_box_candidates()
    log(f"plain box candidates in {', '.join(BLOCKS)}: {len(cands)}"
        + ("".join(f"\n  {c['label']} {c['bounds'][0]:.0f}..{c['bounds'][1]:.0f}, "
                   f"{c['bounds'][2]:.0f}..{c['bounds'][3]:.0f}, z {c['bounds'][4]:.0f}..{c['bounds'][5]:.0f} "
                   f"[{', '.join(c['mats']) or 'no material'}]" for c in cands)))
    groups = group_candidates(cands)
    if len(groups) > MAX_SHELLS:
        log(f"{len(groups)} box groups found; wrapping the first {MAX_SHELLS}")
        groups = groups[:MAX_SHELLS]
    for i, g in enumerate(groups):
        try:
            build_shell(b, clear, g, i)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED shell {i} ({len(g['items'])} box(es)), nothing kept: {e}\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(f"shell {i} (error)")

    # 2. whole paving, then real sports buildings on what is left clear
    for block in BLOCKS:
        pave_block(b, clear, block)
        build_facilities(b, clear, block, rng)
        dress_block(b, clear, block, rng)

    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + ("; ".join(SKIPPED) if SKIPPED else "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
