"""1062. par_beach_cinema (prefix pbcix_, folder City/Paradise/BeachCinema).

Ryan's request, word for word (SWARM.md row 1062): "Beach cinema: a big screen on the
sand with daybeds and a popcorn bar".

Governing rules (unreal/Jobs/RULES.md): additions only, never delete or rename a file,
never touch anything that is not pbcix_*, own materials in this job's folder only, keep
out of the tower and the office. City build-out rules: check every spot with
city_clear.Clearance before placing, stand on traced ground, skip and log a spot that
is not clear. Invented names only, no people, no real brands. Sand is the beach surface
itself (the job 271/318 pattern). No final pass.

What it builds (one cinema, first clear candidate wins; up to five beach candidates are
tried in order and anything blocked is skipped and logged, never built over):
- a level sand bed on a stone plinth that follows the traced ground (sand top 12 cm
  over the highest trace, plinth buried 80 cm under the lowest), pale coping round the
  bed and stone steps down at the rear entry where the bed stands proud;
- a big 13 m screen at the water end of the bed: glowing picture with a warm horizon
  band, a low sun disc and black letterbox bars, black frame with cool LED edge
  strips, steel columns and feet, back cladding with ribs, tie beams, a top beam with
  a lit DUNE REEL sign, speaker stacks, floodlight heads on posts, and round planters
  flanking its foot;
- twelve daybeds in three rows of four facing the screen (white slatted base, navy /
  cream / teal cushions with side bolsters, headboard with back cushion and pillow,
  folded towel and throw), side tables between the beds with a lantern, a popcorn tub
  and a cup;
- a projector stand behind the seats aimed at the screen (body, glowing lens, glass
  wind shield, operator desk, cable coil);
- a popcorn bar at the rear-left of the bed: stone counter with a marble top, steel
  reveal and foot rail, back bar with a shelf of cups and lit bottles, a popcorn
  machine with a glowing corn heap, a soda tower with taps, a hanging menu board,
  bar stools, a striped awning over the serving side, a lit KERNEL COVE fascia sign,
  cooler and crates beside it;
- four festoon poles at the audience corners with six sagging string-light wires
  (the two diagonals land on the screen top beam), two path lamps at the rear corners.
Two real shadowless warm point lights (screen wash, popcorn bar); every other glow is
emissive material. Repeated parts are instanced, one ISM actor per part and material.

Where (found at run time, nothing guessed in advance): beach sand only. A candidate is
taken only when every trace on a 300 cm grid over its bed and surrounds finds dry
ground above the bay water surface, the spread stays under 250 cm, no sample is inside
the River Walk keep-out, water is probed within 150 m toward the shore, and the whole
field box passes Clearance.is_clear. Clearance is run with allow_water=True (the
par_moonlit_cinemas habit) because city_clear's coarse WATER rectangle covers known
dry north-pad sand; the ground scan above is what actually proves the bed is dry.
Look and structure follow par_moonlit_cinemas.py (sand bed on a plinth from traced
ground, screen proud of its frame, festoon poles) and par_floating_cinema.py (popcorn
bar dressing, own flat materials). Engine shapes only; every new material is made in
/Game/City/Paradise/BeachCinema. Bay water surface z -3750.

Safety: the only actors ever destroyed are pbcix_* from a previous run. Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_beach_cinema.py"
Log: par_beach_cinema.txt next to this script. Safe to re-run (destroys only pbcix_*
first). Units are centimetres, z is up.
Model: Muse Ember 1.1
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pbcix_"
FOLDER = "City/Paradise/BeachCinema"
ASSETS = "/Game/City/Paradise/BeachCinema"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_Z = -3750.0          # bay water surface (district_plan.WATER_Z / tower_city_bay.WZ)
DRY_ABOVE = 8.0            # footprint traces must sit this far above the water to count as sand
GRID = 300.0               # ground-scan grid pitch under a site (cm)
FLAT_TOL = 250.0           # max ground spread under one sand bed (cm)
SAND_OVER = 12.0           # sand top sits this far over the highest traced point (cm)
PLINTH_BELOW = 80.0        # the plinth starts this far under the lowest ground (cm)
MAX_LIGHTS = 4             # two real lights for the one cinema

# Candidate cinemas: (name, cx, cy, yaw deg, water probe directions).
# +lx runs from the popcorn bar / seats toward the screen; yaw turns +lx toward the
# water when it can. Offsets from the par_moonlit_cinemas candidates, so the two
# cinemas do not fight for the same sand (Clearance would skip a taken spot anyway).
CANDIDATES = (
    ("DUNE REEL NORTH", 1500.0, 47200.0, 90.0, ((0.0, 1.0),)),
    ("DUNE REEL SHORES", 6200.0, 49200.0, 75.0, ((0.0, 1.0), (1.0, 0.5))),
    ("DUNE REEL LAGOON", -94500.0, -112500.0, 45.0,
     ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))),
    ("DUNE REEL HARBOR", 8500.0, -6800.0, 0.0, ((1.0, 0.0), (1.0, 0.5))),
    ("DUNE REEL WEST", -1500.0, 49500.0, 90.0, ((0.0, 1.0),)),
)

# Whole-field box in the site frame (covers bed, screen, bar, projector store,
# festoon poles, path lamps and the entry steps).
FIELD = (-3100.0, 2800.0, -2150.0, 2150.0)
# Sand bed footprint (the plinth, coping and steps are checked on the same grid).
BED = (-2400.0, 2100.0, -1700.0, 1700.0)

LOG = []
COUNT = {}
M = {}
SEQ = {"text": 0, "light": 0}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty


def log(msg):
    LOG.append(str(msg))
    print("[pbcix] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own folder only)
# key: (material name, rgb linear, roughness, metallic, emissive strength)
MAT_SPEC = {
    "sand": ("M_Pbcx_Sand", (0.55, 0.50, 0.38), 0.95, 0.0, 0.0),
    "stone": ("M_Pbcx_Stone", (0.30, 0.30, 0.31), 0.70, 0.0, 0.0),
    "pale": ("M_Pbcx_PaleStone", (0.72, 0.71, 0.68), 0.60, 0.0, 0.0),
    "concrete": ("M_Pbcx_Concrete", (0.44, 0.44, 0.45), 0.85, 0.0, 0.0),
    "white": ("M_Pbcx_WhitePaint", (0.82, 0.81, 0.78), 0.55, 0.0, 0.0),
    "black": ("M_Pbcx_BlackMetal", (0.015, 0.015, 0.017), 0.40, 0.20, 0.0),
    "dark": ("M_Pbcx_DarkPanel", (0.030, 0.032, 0.035), 0.50, 0.30, 0.0),
    "steel": ("M_Pbcx_Steel", (0.56, 0.57, 0.59), 0.30, 1.0, 0.0),
    "marble": ("M_Pbcx_Marble", (0.84, 0.83, 0.80), 0.18, 0.0, 0.0),
    "paver": ("M_Pbcx_Paver", (0.48, 0.48, 0.47), 0.80, 0.0, 0.0),
    "navy": ("M_Pbcx_NavyCanvas", (0.020, 0.035, 0.090), 0.85, 0.0, 0.0),
    "cream": ("M_Pbcx_CreamCanvas", (0.80, 0.77, 0.70), 0.90, 0.0, 0.0),
    "teal": ("M_Pbcx_TealCanvas", (0.020, 0.200, 0.220), 0.85, 0.0, 0.0),
    "coral": ("M_Pbcx_Coral", (0.620, 0.200, 0.130), 0.80, 0.0, 0.0),
    "towel": ("M_Pbcx_Towel", (0.86, 0.85, 0.82), 0.95, 0.0, 0.0),
    "soil": ("M_Pbcx_Soil", (0.030, 0.028, 0.025), 0.98, 0.0, 0.0),
    "leaf": ("M_Pbcx_Leaf", (0.045, 0.090, 0.030), 0.70, 0.0, 0.0),
    "leaf2": ("M_Pbcx_LeafLime", (0.070, 0.130, 0.045), 0.70, 0.0, 0.0),
    "sign_back": ("M_Pbcx_SignBack", (0.020, 0.022, 0.026), 0.45, 0.20, 0.0),
    "screen": ("M_Pbcx_Screen", (0.75, 0.82, 0.90), 0.50, 0.0, 1.4),
    "glow_warm": ("M_Pbcx_GlowWarm", (1.00, 0.72, 0.42), 0.40, 0.0, 3.0),
    "glow_cool": ("M_Pbcx_GlowCool", (0.45, 0.70, 1.00), 0.40, 0.0, 5.0),
    "bulb_warm": ("M_Pbcx_BulbWarm", (1.00, 0.78, 0.50), 0.40, 0.0, 10.0),
    "popcorn": ("M_Pbcx_Popcorn", (0.92, 0.85, 0.65), 0.90, 0.0, 0.7),
    "glass_lit": ("M_Pbcx_GlassLit", (0.85, 0.92, 0.95), 0.15, 0.0, 1.2),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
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
    for key, (name, rgb, rough, metal, emit) in MAT_SPEC.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} own flat materials made in {ASSETS}")


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh {mesh} did not load for {label}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "glow", "glass", "wire", "screen", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and
    lights. flush() makes one ISM actor per queue. NOTE: box/cyl/ell take centre +
    full sizes (unlike Frame, which takes z0..z1 heights)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MAT_SPEC:
            raise KeyError(f"material key {mk!r} is not in MAT_SPEC")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            log(f"WARNING: degenerate box {label} {sx:.1f}x{sy:.1f}x{sz:.1f} skipped")
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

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
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} light(s) queued")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light cap reached ({MAX_LIGHTS}): {label} is emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights
    above the frame) unless *c (a centre height). World pieces follow the frame yaw."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, words, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.world(a, c) for a in (lx0, lx1) for c in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "glow_warm", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def string_pole(f, lx, ly, z0, h=430.0):
    """A black string-light pole with a steel collar and finial; wire top at z0+h."""
    f.cyl("fest_post", "black", lx, ly, z0, z0 + h, 3.5)
    f.cyl("fest_base", "black", lx, ly, z0, z0 + 5.0, 16.0)
    f.cyl("fest_collar", "steel", lx, ly, z0 + h, z0 + h + 8.0, 5.0)
    f.ell("fest_finial", "steel", lx, ly, z0 + h + 14.0, 4.0, 4.0, 6.0)
    bump("festoon posts")


def shrub(f, rng, lx, ly, z0, s=1.0):
    """A low leafy shrub: overlapping clumps in two greens, never one ball."""
    f.ell("sh_shrub", "leaf", lx, ly, z0 + 26.0 * s, 30.0 * s, 26.0 * s, 22.0 * s,
          yaw=rng.uniform(0.0, 180.0))
    f.ell("sh_shrub", "leaf2", lx + 22.0 * s, ly + 8.0 * s, z0 + 20.0 * s, 20.0 * s, 18.0 * s, 16.0 * s,
          yaw=rng.uniform(0.0, 180.0))
    f.ell("sh_shrub", "leaf", lx - 20.0 * s, ly - 10.0 * s, z0 + 18.0 * s, 18.0 * s, 16.0 * s, 14.0 * s,
          yaw=rng.uniform(0.0, 180.0))
    bump("shrubs")


def planter(f, rng, lx, ly, z0):
    """A round stone planter: plinth, tapered pot, soil, a shrub and a flower ring."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "pale", lx, ly, z0 + 8.0, z0 + 58.0, 36.0, ry=40.0)
    f.cyl("pl_lip", "stone", lx, ly, z0 + 58.0, z0 + 66.0, 40.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 60.0, z0 + 64.0, 33.0)
    shrub(f, rng, lx, ly, z0 + 62.0, s=0.9)
    for k in range(6):
        # rel on the frame-local centre gives the flower's frame-local offset
        x, y = rel(lx, ly, k * 60.0, 30.0, 0.0)
        f.ell("pl_flower", rng.choice(("leaf2", "cream", "bulb_warm")), x, y, z0 + 66.0, 5.5, 5.5, 4.5)
    bump("planters")


def lantern(f, lx, ly, z0):
    """A small table lantern: dark base, warm lit glass, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 2.0, 7.0)
    f.cyl("lant_glass", "bulb_warm", lx, ly, z0 + 2.0, z0 + 16.0, 5.5)
    f.cyl("lant_cap", "black", lx, ly, z0 + 16.0, z0 + 18.0, 6.0)
    bump("lanterns")


def path_lamp(f, lx, ly, z0, h=150.0):
    """A low path lamp: black post, warm glowing head, cap."""
    f.cyl("plamp_post", "black", lx, ly, z0, z0 + h, 3.0)
    f.cyl("plamp_head", "bulb_warm", lx, ly, z0 + h, z0 + h + 14.0, 7.0)
    f.cyl("plamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 17.0, 8.5)
    bump("path lamps")


def daybed(f, lx, ly, cushion, pillow):
    """A double daybed facing the screen (+lx): legs, white slatted base, cushion with
    side bolsters, headboard at the rear (-lx) with back cushion and pillow, a folded
    towel at the foot and a throw across the seat. 200 long (lx) x 100 wide (ly)."""
    df = f.sub(lx, ly)
    for sx in (-85.0, 85.0):
        for sy in (-45.0, 45.0):
            df.box("db_leg", "black", sx, sy, 0.0, 28.0, 6.0, 6.0)
    df.box("db_base", "white", 0.0, 0.0, 28.0, 38.0, 200.0, 100.0)
    for sx in (-80.0, -40.0, 0.0, 40.0, 80.0):
        df.box("db_slat", "white", sx, 0.0, 38.0, 44.0, 10.0, 96.0)
    df.box("db_cushion", cushion, 0.0, 0.0, 44.0, 60.0, 190.0, 92.0)
    for sy in (-48.0, 48.0):
        df.ell("db_bolster", cushion, 0.0, sy, 60.0, 85.0, 12.0, 12.0)
    # headboard: posts, panel, back cushion and a pillow resting on the seat cushion
    for sy in (-45.0, 45.0):
        df.box("db_head_post", "black", -105.0, sy, 0.0, 120.0, 6.0, 6.0)
    df.box("db_headboard", "white", -108.0, 0.0, 55.0, 125.0, 6.0, 100.0)
    df.box("db_back_cushion", cushion, -96.0, 0.0, 58.0, 112.0, 10.0, 88.0)
    df.box("db_pillow", pillow, -82.0, 0.0, 58.0, 84.0, 14.0, 64.0)
    df.box("db_towel", "towel", 45.0, 0.0, 60.0, 63.0, 70.0, 60.0)
    df.box("db_throw", "coral" if cushion != "coral" else "teal", -30.0, 0.0, 60.0, 64.0, 36.0, 70.0)
    bump("daybeds")


def side_table(f, lx, ly, z0):
    """A low round side table with a lantern, a popcorn tub and a cup."""
    f.cyl("st_base", "black", lx, ly, z0, z0 + 3.0, 16.0)
    f.cyl("st_stem", "black", lx, ly, z0, z0 + 44.0, 2.5)
    f.cyl("st_top", "steel", lx, ly, z0 + 44.0, z0 + 48.0, 26.0)
    lantern(f, lx, ly, z0 + 48.0)
    f.box("st_popcorn_tub", "cream", lx + 12.0, ly + 8.0, z0 + 48.0, z0 + 62.0, 14.0, 14.0)
    f.ell("st_popcorn_heap", "popcorn", lx + 12.0, ly + 8.0, z0 + 62.0, 6.0, 6.0, 3.0)
    f.cyl("st_cup", "cream", lx - 10.0, ly - 10.0, z0 + 48.0, z0 + 58.0, 4.0)
    bump("side tables")


# ------------------------------------------------------------------ screen
SCREEN_LX = 1750.0        # face plane centre, site frame (audience sits at smaller lx)
SCREEN_TOP_Z = 880.0      # top beam top; festoon diagonals land here


def build_screen(b, gz, cx, cy, yaw, name, rng, tag):
    """The 13 m screen at the +lx end: glowing picture (warm horizon, sun disc,
    letterbox bars) proud of a black frame, steel columns with back cladding and
    ribs, tie beams, a lit name sign on the top beam, speaker stacks, floodlight
    heads, and planters flanking its foot."""
    f = Frame(b, cx, cy, gz, yaw)
    yf = SCREEN_LX
    # columns and concrete feet behind the face
    for py in (-450.0, 450.0):
        f.box("scr_col", "steel", 1880.0, py, 0.0, SCREEN_TOP_Z, 50.0, 50.0)
        f.box("scr_foot", "concrete", 1880.0, py, -20.0, 30.0, 140.0, 140.0)
    # back cladding and its ribs (seen from behind / above)
    f.box("scr_back", "dark", 1925.0, 0.0, 80.0, 840.0, 8.0, 1400.0)
    for py in (-500.0, -170.0, 170.0, 500.0):
        f.box("scr_rib", "steel", 1937.0, py, 80.0, 840.0, 16.0, 6.0)
    f.box("scr_beam_top", "dark", 1880.0, 0.0, 820.0, SCREEN_TOP_Z, 60.0, 1500.0)
    # tie beams from the face frame back to the columns
    for tz in (250.0, 650.0):
        f.box("scr_tie", "steel", 1805.0, 0.0, tz - 10.0, tz + 10.0, 110.0, 50.0)
    # the picture: pale backing butted by the glowing skin, a warm horizon band,
    # black letterbox bars and a low sun disc sitting on the horizon line
    f.box("scr_face", "pale", yf, 0.0, 170.0, 760.0, 6.0, 1300.0)
    f.box("scr_picture", "screen", yf - 4.0, 0.0, 200.0, 730.0, 2.0, 1240.0)
    f.box("scr_horizon", "glow_warm", yf - 6.0, 0.0, 330.0, 430.0, 2.0, 1240.0)
    f.box("scr_bar_top", "black", yf - 6.0, 0.0, 640.0, 730.0, 2.0, 1240.0)
    f.box("scr_bar_bot", "black", yf - 6.0, 0.0, 200.0, 280.0, 2.0, 1240.0)
    f.ell("scr_sun", "glow_warm", yf - 9.0, -300.0, 500.0, 6.0, 70.0, 70.0)
    # black frame round the face, butting the picture edges all round
    f.box("scr_frame_top", "black", yf, 0.0, 760.0, 820.0, 12.0, 1360.0)
    f.box("scr_frame_bot", "black", yf, 0.0, 110.0, 170.0, 12.0, 1360.0)
    for sy in (-1.0, 1.0):
        f.box("scr_frame_side", "black", yf, sy * 680.0, 110.0, 820.0, 12.0, 60.0)
    # cool LED edge strips on the frame front, facing the audience
    f.box("scr_led_top", "glow_cool", yf - 7.0, 0.0, 788.0, 792.0, 2.0, 1320.0)
    f.box("scr_led_bot", "glow_cool", yf - 7.0, 0.0, 138.0, 142.0, 2.0, 1320.0)
    for sy in (-1.0, 1.0):
        f.box("scr_led_side", "glow_cool", yf - 7.0, sy * 680.0, 170.0, 760.0, 2.0, 4.0)
    # stub legs grounding the bottom frame in the sand
    for py in (-500.0, 0.0, 500.0):
        f.box("scr_leg", "steel", yf, py, -80.0, 110.0, 20.0, 20.0)
    # lit name board butting the top beam front, facing the seats (-lx)
    f.box("scr_sign", "sign_back", 1847.0, 0.0, SCREEN_TOP_Z, SCREEN_TOP_Z + 100.0, 6.0, 1100.0)
    f.text("scr_name", name, 1842.0, 0.0, SCREEN_TOP_Z + 50.0, 34.0, (255, 236, 210), yaw=180.0)
    # speaker stacks flanking the screen: dark boxes with steel grille lines
    for sy in (-1.0, 1.0):
        for z in (0.0, 90.0, 180.0):
            f.box("scr_speaker", "black", 1680.0, sy * 1020.0, z, z + 86.0, 70.0, 62.0)
            f.box("scr_grille", "steel", 1644.0, sy * 1020.0, z + 8.0, z + 78.0, 2.0, 50.0)
        f.box("scr_spk_base", "concrete", 1680.0, sy * 1020.0, -20.0, 0.0, 110.0, 90.0)
    # floodlight glow: emissive heads on short posts in front, aimed at the face
    for py in (-450.0, 0.0, 450.0):
        f.box("scr_flood_post", "black", 1100.0, py, 0.0, 110.0, 10.0, 10.0)
        f.box("scr_flood_head", "glow_warm", 1100.0, py, 110.0, 132.0, 46.0, 20.0, pitch=-30.0)
    # planting at the foot of the screen, clear of the picture and the speakers
    for py in (-1350.0, 1350.0):
        planter(f, rng, 1650.0, py, 0.0)
    f.light("scr_wash_" + tag, 1200.0, 0.0, 450.0, 700.0, 2800.0, (255, 226, 190))
    bump("screens")


# ------------------------------------------------------------------ popcorn bar
def build_popcorn_bar(b, gz, cx, cy, yaw, tag):
    """The popcorn bar behind the seats, left of centre: stone counter with a marble
    top and foot rail, back bar with shelf, popcorn machine, soda tower, hanging
    menu board, stools, striped awning, lit fascia sign, cooler and crates.
    Serving side faces +lx, toward the seats and the screen."""
    f = Frame(b, cx, cy, gz, yaw)
    bf = f.sub(-2050.0, 850.0)
    # plinth and floor slab
    bf.box("bar_plinth", "concrete", 0.0, 0.0, -10.0, 8.0, 520.0, 900.0)
    bf.box("bar_floor", "paver", 0.0, 0.0, 8.0, 14.0, 480.0, 860.0)
    # counter: navy body, marble top, steel reveal on the serving face, foot rail
    bf.box("bar_counter", "navy", 70.0, 0.0, 14.0, 108.0, 60.0, 760.0)
    bf.box("bar_counter_top", "marble", 70.0, 0.0, 108.0, 116.0, 84.0, 800.0)
    bf.box("bar_reveal", "steel", 101.0, 0.0, 20.0, 100.0, 2.0, 740.0)
    bf.box("bar_foot_rail", "steel", 135.0, 0.0, 33.0, 37.0, 3.0, 700.0)
    for py in (-250.0, 0.0, 250.0):
        bf.box("bar_foot_arm", "steel", 117.0, py, 33.0, 37.0, 35.0, 3.0)
    # back bar: body, marble top, a shelf on brackets with cups and jars
    bf.box("bar_back", "stone", -140.0, 0.0, 14.0, 100.0, 50.0, 760.0)
    bf.box("bar_back_top", "marble", -140.0, 0.0, 100.0, 106.0, 70.0, 780.0)
    for py in (-250.0, 0.0, 250.0):
        bf.box("bar_bracket", "steel", -140.0, py, 106.0, 190.0, 6.0, 6.0)
    bf.box("bar_shelf", "marble", -140.0, 0.0, 190.0, 196.0, 40.0, 700.0)
    for i, py in enumerate(range(-300, 301, 75)):
        bf.cyl("bar_cup", "cream", -140.0, float(py), 196.0, 206.0, 4.0)
        if i % 2 == 0:
            bf.cyl("bar_jar", "glow_warm", -140.0, float(py) + 37.0, 196.0, 214.0, 6.0)
    for i, py in enumerate(range(-320, 321, 80)):
        bf.cyl("bar_bottle", "teal" if i % 2 else "glow_warm", -140.0, float(py), 106.0, 124.0, 5.0)
    # canopy: four posts, navy roof slab, white fascia with the lit name, LED strip
    for px in (-190.0, 190.0):
        for py in (-360.0, 360.0):
            bf.box("bar_post", "white", px, py, 14.0, 330.0, 8.0, 8.0)
    bf.box("bar_roof", "navy", 0.0, 0.0, 330.0, 342.0, 520.0, 880.0)
    bf.box("bar_fascia", "white", 260.0, 0.0, 300.0, 330.0, 6.0, 880.0)
    bf.box("bar_fascia_led", "glow_warm", 264.0, 0.0, 303.0, 306.0, 2.0, 860.0)
    bf.text("bar_name", "KERNEL COVE", 266.0, 0.0, 316.0, 26.0, (40, 40, 46), yaw=0.0)
    # striped awning over the serving side, on steel arms, with a front valance
    for i in range(8):
        py = -440.0 + i * 110.0 + 55.0
        mk = "navy" if i % 2 == 0 else "cream"
        bf.boxc("bar_awning", mk, 170.0, py, 285.0, 240.0, 110.0, 3.0, pitch=10.0)
    bf.box("bar_valance", "navy", 288.0, 0.0, 258.0, 272.0, 3.0, 880.0)
    for py in (-250.0, 0.0, 250.0):
        bf.box("bar_awning_arm", "steel", 170.0, py, 280.0, 286.0, 200.0, 6.0)
    # popcorn machine on the counter (left): coral base, cream stripes, lit glass
    # case with a glowing corn heap, navy lid
    bf.box("pop_base", "coral", 70.0, -200.0, 116.0, 170.0, 64.0, 80.0)
    for py in (-230.0, -200.0, -170.0):
        bf.box("pop_stripe", "cream", 103.0, py, 120.0, 166.0, 2.0, 14.0)
    bf.box("pop_case", "glass_lit", 70.0, -200.0, 170.0, 225.0, 56.0, 70.0)
    bf.ell("pop_corn", "popcorn", 70.0, -200.0, 178.0, 22.0, 28.0, 10.0)
    bf.box("pop_lid", "navy", 70.0, -200.0, 225.0, 233.0, 62.0, 78.0)
    bf.ell("pop_lamp", "bulb_warm", 100.0, -200.0, 218.0, 4.0, 4.0, 4.0)
    # soda tower on the counter (right): steel base and column, black head, three
    # taps over a drip tray
    bf.box("soda_base", "steel", 70.0, 220.0, 116.0, 126.0, 40.0, 120.0)
    bf.cyl("soda_tower", "steel", 70.0, 220.0, 126.0, 180.0, 9.0)
    bf.box("soda_head", "black", 70.0, 220.0, 180.0, 192.0, 30.0, 36.0)
    for py in (190.0, 220.0, 250.0):
        bf.box("soda_tap", "steel", 88.0, py, 164.0, 182.0, 36.0, 6.0)
        bf.box("soda_handle", "coral", 108.0, py, 182.0, 192.0, 4.0, 5.0)
    bf.box("soda_tray", "black", 92.0, 220.0, 116.0, 122.0, 36.0, 130.0)
    # ice bucket with a bottle beside the machine
    bf.cyl("ice_bucket", "steel", 70.0, 40.0, 116.0, 134.0, 14.0, ry=16.0)
    bf.cyl("ice_bottle", "teal", 70.0, 40.0, 128.0, 156.0, 4.0)
    # menu board hung from the canopy front, with hanger rods and two lit lines
    bf.box("bar_menu", "sign_back", 235.0, 0.0, 210.0, 300.0, 4.0, 420.0)
    for py in (-160.0, 160.0):
        bf.cyl("bar_menu_hanger", "steel", 235.0, py, 300.0, 330.0, 1.5)
    bf.text("bar_menu1", "POPCORN  SODA  ICE", 240.0, 0.0, 268.0, 17.0, (255, 226, 180), yaw=0.0)
    bf.text("bar_menu2", "SALTED  SWEET  CARAMEL", 240.0, 0.0, 234.0, 13.0, (220, 220, 220), yaw=0.0)
    # warm downlights under the canopy roof (emissive discs over the counter)
    for py in (-250.0, 0.0, 250.0):
        bf.cyl("bar_downlight", "bulb_warm", 70.0, py, 327.0, 330.5, 6.0)
    # four stools in front of the counter, standing on the floor slab
    for py in (-270.0, -90.0, 90.0, 270.0):
        bf.cyl("bar_stool_base", "black", 190.0, py, 14.0, 17.0, 15.0)
        bf.cyl("bar_stool_stem", "black", 190.0, py, 17.0, 78.0, 2.6)
        bf.cyl("bar_stool_seat", "navy", 190.0, py, 78.0, 84.0, 21.0)
    # cooler at the right end, two crates stacked at the left end
    bf.box("bar_cooler", "white", -100.0, 560.0, 0.0, 80.0, 70.0, 110.0)
    bf.box("bar_cooler_lid", "navy", -100.0, 560.0, 80.0, 86.0, 74.0, 114.0)
    bf.box("bar_crate", "cream", -100.0, -560.0, 0.0, 40.0, 60.0, 60.0)
    bf.box("bar_crate2", "teal", -100.0, -560.0, 40.0, 76.0, 60.0, 60.0, yaw=15.0)
    bf.light("bar_light_" + tag, 0.0, 0.0, 280.0, 350.0, 1300.0, (255, 205, 150))
    bump("popcorn bars")


# ------------------------------------------------------------------ projector stand
def build_projector(b, gz, cx, cy, yaw, tag):
    """The projector stand behind the seats, centre line, aimed at the screen:
    plinth, post stand, body with a glowing lens, glass wind shield behind it on
    posts, an operator desk beside it and a cable coil on the plinth."""
    f = Frame(b, cx, cy, gz, yaw)
    pf = f.sub(-1500.0, 0.0)
    pf.box("prj_plinth", "concrete", 0.0, 0.0, -10.0, 12.0, 240.0, 380.0)
    pf.box("prj_stand", "black", 0.0, 0.0, 12.0, 170.0, 14.0, 14.0)
    pf.box("prj_body", "black", 0.0, 0.0, 170.0, 230.0, 90.0, 60.0)
    pf.box("prj_lens", "glow_cool", 49.0, 0.0, 185.0, 215.0, 8.0, 26.0)
    pf.box("prj_handle", "steel", 0.0, 0.0, 230.0, 238.0, 30.0, 8.0)
    pf.box("prj_vent", "steel", -46.0, 0.0, 185.0, 215.0, 2.0, 40.0)
    # glass wind shield behind the projector, on two posts standing on the plinth
    for py in (-40.0, 40.0):
        pf.box("prj_shield_post", "steel", -60.0, py, 12.0, 260.0, 6.0, 6.0)
    pf.box("prj_shield", "glass_lit", -60.0, 0.0, 170.0, 260.0, 4.0, 90.0)
    # operator desk to the left of the stand, with a small lit monitor
    pf.box("prj_desk_top", "steel", 0.0, 130.0, 95.0, 101.0, 120.0, 60.0)
    for px in (-50.0, 50.0):
        pf.box("prj_desk_leg", "stone", px, 130.0, 0.0, 95.0, 6.0, 50.0)
    pf.box("prj_monitor", "black", -30.0, 130.0, 101.0, 131.0, 44.0, 6.0)
    pf.box("prj_monitor_glass", "glow_cool", -30.0, 126.0, 105.0, 127.0, 36.0, 2.0)
    pf.cyl("prj_cable", "black", 60.0, -120.0, 12.0, 20.0, 20.0)
    bump("projectors")


# ------------------------------------------------------------------ siting
def scan_grounds(clear, cx, cy, yaw):
    """Traced ground on a grid over the bed plus the screen, bar, poles and lamps.
    Returns the samples ((x, y, z)) or None when any point has no ground."""
    f = Frame(Batch(), cx, cy, 0.0, yaw)
    pts = []
    lx0, lx1, ly0, ly1 = BED[0] - 500.0, BED[1] + 300.0, BED[2] - 300.0, BED[3] + 300.0
    lx = lx0
    while lx <= lx1 + 0.5:
        ly = ly0
        while ly <= ly1 + 0.5:
            pts.append(f.world(lx, ly))
            ly += GRID
        lx += GRID
    out = []
    for x, y in pts:
        if keepout(x, y):
            log(f"  ground sample ({x:.0f},{y:.0f}): inside the River Walk keep-out")
            return None
        try:
            z = clear.ground(x, y)
        except Exception:  # noqa: BLE001
            z = None
        if z is None:
            log(f"  ground sample ({x:.0f},{y:.0f}): no ground")
            return None
        out.append((x, y, z))
    return out


def water_near(clear, cx, cy, dirs):
    """True when a probe toward the shore finds water within 150 m (ground sunk at
    or below the bay surface level)."""
    for dx, dy in dirs:
        ln = math.hypot(dx, dy)
        dx, dy = dx / ln, dy / ln
        for d in (6000.0, 10000.0, 14000.0):
            try:
                z = clear.ground(cx + dx * d, cy + dy * d)
            except Exception:  # noqa: BLE001
                continue
            if z is not None and z <= WATER_Z + DRY_ABOVE + 10.0:
                return True
    return False


def try_site(b, clear, name, cx, cy, yaw, dirs, seed):
    """Validate and build the one beach cinema. Returns True when it was built."""
    what = f"beach cinema '{name}' at ({cx:.0f},{cy:.0f})"
    if keepout(cx, cy):
        log(f"skip {what}: inside the River Walk keep-out")
        return False
    samples = scan_grounds(clear, cx, cy, yaw)
    if not samples:
        log(f"skip {what}: no usable ground under the bed")
        return False
    zs = [s[2] for s in samples]
    if max(zs) <= WATER_Z + DRY_ABOVE:
        log(f"skip {what}: ground is water (top {max(zs):.0f}, water {WATER_Z:.0f})")
        return False
    if any(z <= WATER_Z + DRY_ABOVE for z in zs):
        log(f"skip {what}: some traces are water (lowest {min(zs):.0f})")
        return False
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the bed")
        return False
    if not water_near(clear, cx, cy, dirs):
        log(f"skip {what}: no shore water within 150 m (not a beach)")
        return False
    f = Frame(b, cx, cy, 0.0, yaw)
    x0, x1, y0, y1 = f.aabb(*FIELD)
    gz = max(zs)
    if not clear.is_clear(x0, x1, y0, y1, gz - 300.0, gz + 1200.0, margin=100.0, what=what):
        return False

    rng = random.Random(seed)
    sand_top = gz + SAND_OVER
    oz = sand_top
    # sand bed on a stone plinth from below the lowest ground, coping proud of the sand
    f2 = Frame(b, cx, cy, oz, yaw)
    bed_cx, bed_cy = (BED[0] + BED[1]) / 2.0, (BED[2] + BED[3]) / 2.0
    bed_w, bed_d = BED[1] - BED[0], BED[3] - BED[2]
    z_base = min(zs) - PLINTH_BELOW - oz
    f2.box("bed_plinth", "stone", bed_cx, bed_cy, z_base, -6.0, bed_w, bed_d)
    f2.box("bed_sand", "sand", bed_cx, bed_cy, -6.0, 0.0, bed_w - 60.0, bed_d - 60.0)
    f2.box("bed_sand_top", "sand", bed_cx, bed_cy, 0.0, 1.2, bed_w - 60.0, bed_d - 60.0)
    # coping round the sand: four strips butting at the corners, proud of the sand
    f2.box("bed_coping_n", "pale", bed_cx, BED[3] - 30.0, -6.0, 8.0, bed_w, 60.0)
    f2.box("bed_coping_s", "pale", bed_cx, BED[2] + 30.0, -6.0, 8.0, bed_w, 60.0)
    for sx in (-1.0, 1.0):
        f2.box("bed_coping_side", "pale", bed_cx + sx * (bed_w / 2.0 - 30.0), bed_cy,
               -6.0, 8.0, 60.0, bed_d - 120.0)
    # steps down at the rear entry where the bed stands proud of the ground: one
    # step per ~40 cm of drop, each tread buried into the one below
    drop = sand_top - min(zs)
    if drop > 25.0:
        nst = min(6, max(2, int(round(drop / 40.0))))
        for i in range(nst):
            top = -6.0 - i * drop / nst
            f2.box("bed_step", "stone", BED[0] - 60.0 - i * 45.0, 0.0,
                   top - drop / nst, top, 45.0, 300.0)
    bump("sand beds")

    build_screen(b, oz, cx, cy, yaw, name, rng, "main")
    # daybeds in three rows of four, facing the screen; side tables between them
    cushions = (("navy", "cream"), ("cream", "coral"), ("teal", "cream"), ("navy", "teal"))
    for r, lx in enumerate((650.0, 50.0, -550.0)):
        for i, ly in enumerate((-1125.0, -375.0, 375.0, 1125.0)):
            cm, pm = cushions[(r + i) % len(cushions)]
            daybed(f2, lx, ly, cm, pm)
        for ly in (-750.0, 0.0, 750.0):
            side_table(f2, lx + 120.0, ly, 0.0)
    build_projector(b, oz, cx, cy, yaw, "main")
    build_popcorn_bar(b, oz, cx, cy, yaw, "main")
    # planters flanking the popcorn bar front corners, clear of the stools
    for py in (370.0, 1330.0):
        planter(f2, rng, -1820.0, py, 0.0)
    # four festoon poles at the audience corners; wires across, along and diagonal
    # to the screen top beam (the diagonal ends land on the beam top, z 880)
    tops = []
    for lx, ly in ((-1250.0, -1350.0), (-1250.0, 1350.0), (1150.0, -1350.0), (1150.0, 1350.0)):
        string_pole(f2, lx, ly, 0.0)
        wx, wy = f2.world(lx, ly)
        tops.append((wx, wy, oz + 430.0))
    festoon(b, *tops[0], *tops[1])
    festoon(b, *tops[2], *tops[3])
    festoon(b, *tops[0], *tops[2])
    festoon(b, *tops[1], *tops[3])
    for sgn in (-1.0, 1.0):
        ex, ey = f2.world(1880.0, sgn * 750.0)
        festoon(b, tops[2 + (0 if sgn < 0 else 1)][0], tops[2 + (0 if sgn < 0 else 1)][1],
                tops[2 + (0 if sgn < 0 else 1)][2], ex, ey, oz + SCREEN_TOP_Z)
    # rear path lamps at the bed corners
    for ly in (-1150.0, 1150.0):
        path_lamp(f2, -2350.0, ly, 0.0)

    clear.claim(x0, x1, y0, y1, gz - 300.0, gz + 1200.0)
    log(f"{what}: built (bed top {sand_top:.0f}, spread {max(zs) - min(zs):.0f} cm)")
    bump("cinemas")
    return True


def clear_old():
    mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    return len(mine)


def run():
    log(f"par_beach_cinema: start (prefix {P}, folder {FOLDER})")
    build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = 0
    for i, (name, cx, cy, yaw, dirs) in enumerate(CANDIDATES):
        if built >= 1:
            break
        trial = Batch()
        # build into a trial batch: a rejected site queues nothing into the real run
        ok = try_site(trial, clear, name, cx, cy, yaw, dirs, 1062 + i * 100)
        if ok:
            b.merge(trial)
            built += 1
            log(f"site chosen: '{name}' ({cx:.0f},{cy:.0f}) yaw {yaw}")
        else:
            clear.rollback()
            log(f"site ({cx:.0f},{cy:.0f}) rejected, trying the next")
    if not built:
        log("no clear beach site for a beach cinema: built nothing")
    b.flush()
    log(f"skipped spots: {clear.skipped}")
    for key in sorted(COUNT):
        log(f"count {key}: {COUNT[key]}")
    log("nothing hidden, no existing actor moved or removed; only pbcix_* actors from the previous run destroyed")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_beach_cinema")

try:
    run()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[pbcix] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
