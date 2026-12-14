"""951. par_floating_cinema_barges (prefix pfcbx_, folder City/Paradise/CinemaBarges).

Ryan's request, word for word: "Floating cinema barges: barges with a big screen, deck
loungers and a snack bar, moored in calm water off the boat lanes".

Governing section (SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14),
add-only hangouts"): own prefix and folder, city_clear.Clearance before every piece,
stand on clear.ground(x, y) (on the water's surface here: the build height is the bay
water surface and a site is skipped when ground() finds dry land), skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, clear of every earlier job's pieces and every boat lane. The
rideable ones (par_lagoon_zipline, par_lazy_river_loop) must be usable by the user;
this job is not rideable. Every merge gate and RULES.md rule holds. No final pass.

What it builds (checked at run time, nothing guessed in advance: every site whose whole
field box is clear gets a barge, up to three): self-contained floating cinema barges in
open bay water, each with a big glowing screen on the bow (steel pontoon hull, planked
deck, 16 m screen face in a black frame on columns with back cladding, top beam with a
lit invented-name sign, LED edge strips, speaker stacks, floodlight glow heads), a
tiered lounger deck facing it (front tier plus a raised rear platform with a lit step,
nine daybed loungers with cushions, pillows and towels, side tables with lanterns),
an aboard snack bar hut (counter with steel reveal and LED line, back bar with cups and
menu board, canopy with downlights, stools, cooler), corner festoon poles with warm
string-light strands, mooring piles with rope lines, fenders, cleats, nav lights, a
stern swim ladder and two stern planters with real kit shrubs. One real shadowless
warm point light per barge (over the snack counter); everything else reads lit from
emissive materials. All instanced: one ISM actor per part and material.

Where (world x, y, yaw deg, first clear sites win, max three barges): S1 (1500, 16000,
90) and S2 (3500, 1100, 90) in the north-east bay water, S3 (18000, -5500, 0) south of
the party barges, S4 (19000, 8500, 0) east of the marina. Each field is checked for bay
water under every corner, the River Walk keep-out, the ship-channel lane, the marina
and port keep-outs, dry ground, shallow floors and Clearance obstacles before anything
is built there.

Helpers read: city_clear.py (Clearance with allow_water=True, the floating-job habit
from jobs 29/371/372; is_clear/claim for every field) and rw_keepout.py (every site
corner is kept out of the River Walk). Look follows par_floating_cinema.py (screen face
proud of a black frame, back cladding, lit sign, floodlight glow) and
par_party_barges.py (pontoon hulls, planked decks, bar hut, festoon strands). Engine
shapes plus the project's own kit meshes (festoon bulbs, cushions, shrubs); no
generated meshes. New flat materials only in /Game/Jobs/par_floating_cinema_barges;
everything else reuses bay/kit materials verified under unreal/Content/ on this
branch.

Safety: the only actors ever destroyed are pfcbx_* from a previous run. Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_floating_cinema_barges.py"
Log: par_floating_cinema_barges.txt next to this script. Never saves. Safe to re-run
(destroys only pfcbx_* first). Units are cm, z is up. Water surface z -3750.
Model: Muse Spark 1.3 Contributor
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pfcbx_"
FOLDER = "City/Paradise/CinemaBarges"
ASSETS = "/Game/Jobs/par_floating_cinema_barges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
# Project kit meshes reused instead of engine shapes (all verified under unreal/Content/).
BULB = "/Game/City/Hangout/BeachClub/SM_Hbcx_Bulb"          # lathe festoon bulb, 7 cm across
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                 # strap-leaf shrub, pivot at the soil
CUSHION = "/Game/City/Hangout/BeachClub/SM_Hbcx_Cushion"    # 180 x 84 x 22 chamfered cushion
CUSHION_SQ = "/Game/City/Hangout/BeachClub/SM_Hbcx_CushionSq"   # 60 x 60 x 20 chamfered cushion

WZ = -3750.0            # bay water surface (tower_city_bay.WZ)
DECK = WZ + 75.0        # barge deck top, 75 cm over the water
MARGIN = 50.0           # cm clearance margin
MAX_BARGES = 3

# The bay as tower_city_bay.py lays it out: A = x >= 6500, y >= -9000; B = -2500..6500, y >= 6500.
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0), (-2500.0, 6500.0, 6500.0, 60000.0))

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm).
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)   # city_marina (job 29)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)    # port_entry island search (job 61)

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0        # heading deg, half width deg, falloff, ramp start

# Candidate barge fields (cx, cy, yaw deg), each built when clear until MAX_BARGES.
# Local frame: the screen stands at +lx and faces -lx; the audience sits toward -lx.
SITES = (
    (1500.0, 16000.0, 90.0),
    (3500.0, 11000.0, 90.0),
    (18000.0, -5500.0, 0.0),
    (19000.0, 8500.0, 0.0),
)
NAMES = ("MOONLIT REEL", "TIDEFLICK", "STARBOARD SCREEN")

# Whole-field box in the site frame (hull + piles, loungers, snack hut, strands).
FIELD = (-2200.0, 2200.0, -1200.0, 1200.0)

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, candela, radius)
WORLD = None


def log(msg):
    L.append(str(msg))
    print("[pfcbx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_MESHES = {}


def mesh_asset(path):
    """The cached kit mesh at path, or None when it is missing (the caller falls back to an engine shape)."""
    if path not in _MESHES:
        _MESHES[path] = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if _MESHES[path] is None:
            log(f"  mesh {path} missing on this branch: the engine-shape fallback is used")
    return _MESHES[path]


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
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(transforms, False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "glass", "screen", "flame", "rope")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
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

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """Queue a kit mesh (a path or a loaded asset). False when it is missing: the caller falls back."""
        if isinstance(sm, str):
            sm = mesh_asset(sm)
        if sm is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._add(key, sm, mat, xform(x, y, z, yaw, pitch, sx, sy, sz, roll))
        return True

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +lx forward, +ly left, z up from oz; yaw is the heading."""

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

    def mesh(self, key, sm, mat, lx, ly, lz, yaw=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.w(lx, ly)
        return self.b.mesh(key, sm, mat, x, y, self.oz + lz, self.yaw + yaw, sx=sx, sy=sy, sz=sz)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive).
# Shared bay/kit materials are only loaded, never changed. New flat materials are made
# only under /Game/Jobs/par_floating_cinema_barges (merge gate rule 5).
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pfcbx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "hull": ("/Game/Bay/M_Bay_Steel", "M_Pfcbx_HullSteel", (0.16, 0.17, 0.18), 0.45, 0.85, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pfcbx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pfcbx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "glass_lit": (None, "M_Pfcbx_GlassLit", (1.0, 0.80, 0.52), 0.15, 0.0, 2.6),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pfcbx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "navy": ("/Game/City/StreetLife/M_Lifex_UmbNavy", "M_Pfcbx_Navy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "cream": ("/Game/City/StreetLife/M_Lifex_UmbCream", "M_Pfcbx_Cream", (0.80, 0.78, 0.72), 0.90, 0.0, 0.0),
    "canvas": ("/Game/City/Hangout/BeachClub/M_Hbcx_CanvasNavy", "M_Pfcbx_Canvas", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "steel": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pfcbx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "stone": ("/Game/City/Plazas/M_PLZ_StoneDark", "M_Pfcbx_Stone", (0.05, 0.05, 0.055), 0.5, 0.0, 0.0),
    "marble": ("/Game/City/Plazas/M_PLZ_White", "M_Pfcbx_CounterTop", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "soil": ("/Game/City/Hangout/BeachClub/M_Hbcx_Soil", "M_Pfcbx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "leaf": ("/Game/City/Plazas/M_PLZ_Shrub", "M_Pfcbx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "screen": (None, "M_Pfcbx_Screen", (0.78, 0.85, 0.92), 0.50, 0.0, 1.35),
    "led": (None, "M_Pfcbx_Led", (0.55, 0.80, 1.0), 0.4, 0.0, 6.0),
    "rope": (None, "M_Pfcbx_Rope", (0.72, 0.72, 0.69), 0.90, 0.0, 0.0),
    "lens": (None, "M_Pfcbx_Lens", (0.75, 0.88, 1.0), 0.15, 0.0, 8.0),
    "nav_red": (None, "M_Pfcbx_NavRed", (0.90, 0.05, 0.03), 0.4, 0.0, 6.0),
    "nav_grn": (None, "M_Pfcbx_NavGreen", (0.03, 0.80, 0.10), 0.4, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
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
    log(f"materials: {reused} reused from the bay kit, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ furniture
def bar_stool(f, M, lx, ly, z0=0.0):
    """A bar-height stool: base, stem, seat."""
    g = f.sub(lx, ly, dz=z0)
    g.cyl("stool_base", M["black"], 0.0, 0.0, -1.0, 2.5, 19.0)
    g.cyl("stool_stem", M["hull"], 0.0, 0.0, 2.5, 62.0, 2.6)
    g.cyl("stool_seat", M["navy"], 0.0, 0.0, 62.0, 67.0, 21.0)


def lantern(f, M, lx, ly, z):
    """A small table lantern with warm lit glass, a dark base and cap, and a bright core."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass_lit"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["bulb"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def planter_box(f, M, lx, ly, length, dz=0.0):
    """A hollow steel planter with soil and real kit shrubs (checked by the caller)."""
    hw = length / 2.0
    f.box("planter_wall", M["hull"], lx - 18.0, ly, 27.5 + dz, 4.0, length, 57.0)
    f.box("planter_wall", M["hull"], lx + 18.0, ly, 27.5 + dz, 4.0, length, 57.0)
    f.box("planter_wall", M["hull"], lx, ly - hw + 2.0, 27.5 + dz, 40.0, 4.0, 57.0)
    f.box("planter_wall", M["hull"], lx, ly + hw - 2.0, 27.5 + dz, 40.0, 4.0, 57.0)
    f.slab("planter_soil", M["soil"], lx - 16.0, lx + 16.0, ly - hw + 4.0, ly + hw - 4.0,
           42.0 + dz, 48.0 + dz)
    f.box("planter_coping", M["white"], lx - 18.0, ly, 58.0 + dz, 7.0, length + 4.0, 4.0)
    f.box("planter_coping", M["white"], lx + 18.0, ly, 58.0 + dz, 7.0, length + 4.0, 4.0)
    for i, dy in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        if not f.mesh("leaf_shrub", SHRUB, None, lx, ly + dy, 48.0 + dz,
                      yaw=(i * 120.0) % 360.0, sx=0.55, sy=0.55, sz=0.5):
            f.ell("leaf_shrub", M["leaf"], lx, ly + dy, 72.0 + dz, 22.0, 22.0, 26.0,
                  yaw=(i * 120.0) % 360.0)
    count("planters")


def strand(b, M, f, a, b_, top_a, top_b):
    """A festoon wire between site-frame points a and b (each (lx, ly)) with warm bulbs."""
    ax, ay = f.w(*a)
    bx, by = f.w(*b_)
    az, bz = f.oz + top_a, f.oz + top_b
    span = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
    sag = min(0.045 * span, 34.0)
    n = max(2, int(span / 150.0))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t,
                    az + (bz - az) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["black"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            if not b.mesh("bulb", BULB, M["bulb"], x, y, z - 5.5, sx=0.8, sy=0.8, sz=0.8):
                b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 1.5, z + 0.5, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ level work
def floor_z(x, y):
    """Traced floor just below the water surface (starts under the water so the water plane is not the hit)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def drive_pile(b, M, x, y, z_top, tag):
    """A steel mooring pile driven into the traced seabed (or 3 m under the water when no floor)."""
    fz = floor_z(x, y)
    z0 = (fz - 50.0) if fz is not None else (WZ - 300.0)
    b.cyl("moor_pile", M["hull"], x, y, z0, z_top, 18.0)
    b.cyl("moor_band", M["white"], x, y, z_top - 40.0, z_top - 15.0, 19.0)
    b.cyl("moor_cap", M["black"], x, y, z_top, z_top + 8.0, 21.0)
    count("piles")
    return z_top


def pile_with_line(f, M, lx, ly, cx_off, cy_off, deck_z, tag):
    """A pile outside the hull with a rope to a deck bollard (local coords)."""
    wx, wy = f.w(lx, ly)
    z_top = f.oz + deck_z + 80.0
    drive_pile(f.b, M, wx, wy, z_top, tag)
    ex, ey = f.w(lx + cx_off, ly + cy_off)
    f.b.cyl("moor_bollard", M["hull"], ex, ey, f.oz + deck_z, f.oz + deck_z + 26.0, 7.0)
    f.b.cyl("moor_bollard_cap", M["black"], ex, ey, f.oz + deck_z + 26.0, f.oz + deck_z + 30.0, 8.5)
    world_rod(f.b, "rope", M["rope"], (wx, wy, z_top - 10.0), (ex, ey, f.oz + deck_z + 28.0), 4.0)


def lounger(f, M, lx, ly, dz=0.0):
    """One deck lounger facing +lx (the screen): base, chamfered seat cushion, backrest, pillow, towel."""
    g = f.sub(lx, ly, dz=75.0 + dz)  # deck top is oz + 75; dz lifts onto the rear platform
    g.box("lounger_base", M["white"], 0.0, 0.0, 16.5, 190.0, 90.0, 33.0)
    if not g.mesh("lounger_cushion", CUSHION, M["navy"], 5.0, 0.0, 35.5, sx=1.0, sy=1.0, sz=0.6):
        g.box("lounger_cushion", M["navy"], 5.0, 0.0, 38.0, 180.0, 86.0, 14.0)
    g.box("lounger_back", M["white"], -80.0, 0.0, 55.0, 30.0, 90.0, 90.0, pitch=18.0)
    if not g.mesh("lounger_pillow", CUSHION_SQ, M["cream"], -58.0, 0.0, 78.0,
                  sx=0.7, sy=0.7, sz=0.6):
        g.box("lounger_pillow", M["cream"], -58.0, 0.0, 76.0, 10.0, 60.0, 18.0)
    g.box("lounger_towel", M["cream"], 35.0, 0.0, 44.6, 80.0, 56.0, 3.0)
    count("loungers")


# ------------------------------------------------------------------ one cinema barge
# Site frame: screen at +lx facing -lx; audience tiers toward -lx; snack hut starboard.
def build_barge(b, M, clear, f, name, tag):
    """A whole cinema barge: hull, screen, tiers, loungers, snack hut, lights, mooring."""
    x0, x1, y0, y1 = f.aabb(*FIELD)
    what = f"cinema barge {tag} ({name})"
    if not clear.is_clear(x0, x1, y0, y1, WZ - 260.0, WZ + 1200.0, margin=MARGIN, what=what):
        return False

    # hull: dark steel pontoon box with rub strakes, pale deck, LED toe strips, boot stripe
    f.slab("hull", M["hull"], -1700.0, 1700.0, -700.0, 700.0, -150.0, 60.0)
    f.slab("hull_strake", M["black"], -1708.0, 1708.0, -708.0, -700.0, 20.0, 40.0)
    f.slab("hull_strake", M["black"], -1708.0, 1708.0, 700.0, 708.0, 20.0, 40.0)
    # deck in 60 cm boards over a dark subdeck: real caulk shadow lines, not one flat slab
    f.slab("deck_base", M["black"], -1700.0, 1700.0, -700.0, 700.0, 59.0, 73.6)
    for k in range(24):
        bx0 = -1700.0 + k * (3400.0 / 24)
        f.slab("deck_plank", M["deck"], bx0, bx0 + (3400.0 / 24) - 0.8, -700.0, 700.0, 73.0, 75.0)
    f.slab("deck_edge", M["led"], -1700.0, 1700.0, -704.0, -700.0, 71.0, 74.0)
    f.slab("deck_edge", M["led"], -1700.0, 1700.0, 700.0, 704.0, 71.0, 74.0)
    for sx in (-1.0, 1.0):
        f.box("hull_boot", M["white"], sx * 1700.5, 0.0, 5.0, 2.0, 1400.0, 10.0)
    # stainless perimeter handrail round the stern and sides (open at the screen end)
    for px in range(-1640, 1061, 180):
        for py in (-690.0, 690.0):
            f.cyl("rail_post", M["steel"], px, py, 75.0, 168.0, 2.0)
    for py in range(-510, 511, 180):
        f.cyl("rail_post", M["steel"], -1690.0, py, 75.0, 168.0, 2.0)
    for hz in (120.0, 165.0):
        for sy in (-690.0, 690.0):
            f.box("rail_bar", M["steel"], -290.0, sy, hz, 2710.0, 4.0, 3.0)
        f.box("rail_bar", M["steel"], -1690.0, 0.0, hz, 4.0, 1380.0, 3.0)
    # lit portholes along both hull sides (warm dots at the waterline at night)
    for px in range(-1500, 1501, 500):
        for sy in (-701.0, 701.0):
            f.box("porthole_rim", M["black"], px, sy, -40.0, 18.0, 2.0, 18.0)
            f.box("porthole", M["bulb"], px, sy * 1.002, -40.0, 13.0, 2.0, 13.0)

    # screen columns and back cladding (the face stands west of them, toward the loungers)
    for py in (-750.0, -375.0, 0.0, 375.0, 750.0):
        f.box("scr_col", M["hull"], 1180.0, py, 557.5, 40.0, 40.0, 975.0)
    f.box("scr_back", M["black"], 1200.0, 0.0, 525.0, 10.0, 1600.0, 740.0)
    for py in (-500.0, 0.0, 500.0):
        f.box("scr_rib", M["hull"], 1193.0, py, 525.0, 24.0, 8.0, 740.0)
    f.box("scr_beam_top", M["hull"], 1180.0, 0.0, 905.0, 60.0, 1700.0, 40.0)
    # the glowing face, 16 x 6.5 m, its foot 1.25 m over the deck, proud of the columns;
    # a 3 cm black bezel reveal all round
    f.box("screen_face", M["screen"], 1160.0, 0.0, 525.0, 8.0, 1594.0, 654.0)
    f.box("scr_frame_top", M["black"], 1164.0, 0.0, 865.0, 12.0, 1660.0, 60.0)
    f.box("scr_frame_bot", M["black"], 1164.0, 0.0, 170.0, 12.0, 1660.0, 60.0)
    for sy in (-1.0, 1.0):
        f.box("scr_frame_side", M["black"], 1164.0, sy * 830.0, 525.0, 12.0, 60.0, 755.0)
    # cool LED edge strips on the frame front, facing the loungers, a continuous outline
    f.box("screen_led_top", M["led"], 1156.0, 0.0, 865.0, 2.0, 1640.0, 3.0)
    f.box("screen_led_bot", M["led"], 1156.0, 0.0, 170.0, 2.0, 1640.0, 3.0)
    for sy in (-1.0, 1.0):
        f.box("screen_led_side", M["led"], 1156.0, sy * 830.0, 525.0, 2.0, 3.0, 755.0)
    # stub legs grounding the bottom frame to the deck
    for py in (-600.0, 0.0, 600.0):
        f.box("scr_leg", M["hull"], 1164.0, py, 122.5, 24.0, 24.0, 95.0)
    # AV cabinet under the screen: a dark vented cabinet with steel vent slots
    f.box("av_rack", M["black"], 1060.0, 0.0, 135.0, 60.0, 600.0, 120.0)
    for py in range(-250, 251, 62):
        f.box("av_vent", M["steel"], 1029.0, py, 135.0, 2.0, 40.0, 6.0)

    # top sign with the barge's invented name, facing the loungers (-lx)
    for sy in (-500.0, 500.0):
        f.box("sign_post", M["hull"], 1180.0, sy, 950.0, 8.0, 8.0, 80.0)
    f.box("sign_panel", M["black"], 1182.0, 0.0, 1030.0, 10.0, 1100.0, 100.0)
    f.box("sign_led", M["led"], 1176.0, 0.0, 982.0, 2.0, 1080.0, 3.0)
    f.text(f"{tag}_screen", name, 1174.0, 0.0, 1030.0, 180.0, 48.0, WHITE_TEXT)
    count("signs")
    # white anchor lights on the sign posts; red to port (+y), green to starboard (-y)
    for sy in (-500.0, 500.0):
        f.ell("bulb_anchor", M["bulb"], 1180.0, sy, 993.0, 7.0, 7.0, 7.0)
    f.box("navlite_red", M["nav_red"], 1650.0, 690.0, 90.0, 8.0, 8.0, 10.0)
    f.box("navlite_grn", M["nav_grn"], 1650.0, -690.0, 90.0, 8.0, 8.0, 10.0)

    # speaker stacks flanking the screen: dark boxes with steel grille lines
    for sy in (-620.0, 620.0):
        for zc in (119.5, 209.0, 298.5):
            f.box("speaker_box", M["black"], 1000.0, sy, zc, 90.0, 70.0, 89.0)
            f.box("speaker_grille", M["hull"], 954.0, sy, zc, 2.0, 60.0, 69.0)
        f.box("speaker_base", M["hull"], 1000.0, sy, 81.0, 110.0, 90.0, 12.0)

    # floodlight glow: emissive heads on short posts in front of the screen, aimed at it
    for py in (-450.0, 450.0):
        f.box("flood_post", M["black"], 800.0, py, 105.0, 12.0, 12.0, 120.0)
        f.box("flood_head", M["lens"], 800.0, py, 150.0, 60.0, 24.0, 30.0, pitch=30.0)

    # tiered lounger deck: front tier on the deck, rear platform raised 45 cm with a lit step
    f.slab("tier_rear", M["deck"], -1650.0, -1050.0, -700.0, 500.0, 75.0, 120.0)
    f.box("tier_riser", M["black"], -1050.0, -100.0, 97.5, 4.0, 1200.0, 45.0)
    f.box("tier_riser_led", M["led"], -1052.5, -100.0, 100.0, 2.0, 1180.0, 2.0)
    f.box("tier_step", M["deck"], -1000.0, 0.0, 86.0, 100.0, 500.0, 22.0)
    f.box("step_led", M["led"], -949.0, 0.0, 86.0, 2.0, 480.0, 2.0)
    for lx in (650.0, 150.0):
        for ly in (-495.0, -165.0, 165.0):
            lounger(f, M, lx, ly)
    for ly in (-495.0, -165.0, 165.0):
        lounger(f, M, -1400.0, ly, dz=45.0)
    # side tables with lanterns between the front-tier loungers
    for lx in (650.0, 150.0):
        for ly in (-330.0, 0.0):
            g = f.sub(lx, ly)
            g.cyl("table_stem", M["hull"], 0.0, 0.0, 75.0, 125.0, 3.0)
            g.cyl("table_top", M["marble"], 0.0, 0.0, 125.0, 129.0, 28.0)
            lantern(g, M, 0.0, 0.0, 129.0)
            g.box("popcorn", M["cream"], 14.0, -10.0, 137.0, 14.0, 14.0, 16.0)

    # snack bar hut along the starboard edge: counter, stools, back bar, canopy
    f.box("counter_plinth", M["black"], -100.0, 450.0, 82.25, 1560.0, 45.0, 16.5)
    f.box("snack_counter", M["stone"], -100.0, 450.0, 136.0, 1600.0, 55.0, 92.0)
    f.box("snack_top", M["marble"], -100.0, 450.0, 186.0, 1640.0, 71.0, 8.0)
    f.box("counter_reveal", M["steel"], -100.0, 421.8, 136.0, 1580.0, 1.6, 88.0)
    f.box("counter_led", M["led"], -100.0, 421.5, 88.0, 1560.0, 2.0, 2.0)
    f.rod("foot_rail", M["steel"], (-880.0, 401.0, 120.0), (680.0, 401.0, 120.0), 4.0)
    for bx in (-700.0, -100.0, 500.0):
        f.box("foot_rail_arm", M["steel"], bx, 412.0, 120.0, 3.0, 22.0, 3.0)
    f.box("snack_backcab", M["stone"], -100.0, 620.0, 125.0, 1400.0, 40.0, 100.0)
    f.box("snack_backtop", M["marble"], -100.0, 620.0, 176.5, 1420.0, 50.0, 3.0)
    f.slab("snack_shelf", M["stone"], -800.0, 600.0, 610.0, 630.0, 240.0, 243.0)
    for bx in range(-750, 601, 150):
        f.cyl("cup", M["white"], bx, 620.0, 243.0, 253.0, 4.0)
        if (bx // 150) % 2 == 0:
            f.box("popcorn", M["cream"], bx + 60.0, 620.0, 251.0, 14.0, 14.0, 16.0)
    f.box("menu_panel", M["black"], -100.0, 651.0, 300.0, 600.0, 6.0, 120.0)
    f.text(f"{tag}_menu", "POPCORN  SODA  CANDY", -100.0, 647.0, 300.0, 270.0, 14.0, WHITE_TEXT)
    for mx in (-380.0, 180.0):
        f.box("menu_hanger", M["steel"], mx, 651.0, 390.0, 3.0, 3.0, 60.0)
    for px in (-880.0, 680.0):
        for py in (410.0, 670.0):
            f.box("canopy_post", M["white"], px, py, 249.5, 8.0, 8.0, 349.0)
    for py in range(400, 681, 56):
        f.box("canopy_rafter", M["white"], -100.0, py, 418.0, 1650.0, 6.0, 6.0)
    f.box("canopy_roof", M["canvas"], -100.0, 540.0, 426.0, 1680.0, 300.0, 12.0)
    for px in (-750.0, -100.0, 550.0):
        for py in (470.0, 600.0):
            f.cyl("canopy_downlight", M["bulb"], px, py, 412.0, 414.5, 5.0)
    f.box("canopy_fascia", M["white"], -100.0, 385.0, 402.0, 1680.0, 8.0, 44.0)
    f.box("canopy_led", M["led"], -100.0, 380.5, 383.0, 1660.0, 2.0, 2.0)
    f.text(f"{tag}_snack", "SNACKS", -100.0, 380.0, 402.0, 270.0, 26.0, WHITE_TEXT)
    count("signs")
    for px in (-700.0, -100.0, 500.0):
        bar_stool(f, M, px, 330.0, 75.0)
    f.box("cooler", M["white"], 780.0, 580.0, 115.0, 120.0, 70.0, 80.0)
    f.box("cooler_lid", M["navy"], 780.0, 580.0, 158.0, 124.0, 74.0, 6.0)

    # four festoon poles at the deck corners, strands over the audience (never across the screen face)
    for px in (-1600.0, 1050.0):
        for py in (-620.0, 620.0):
            f.cyl("festoon_pole", M["black"], px, py, 75.0, 595.0, 2.5)
            f.cyl("pole_fixture", M["black"], px, py, 595.0, 603.0, 7.0)
            f.ell("bulb_pole", M["bulb"], px, py, 606.0, 5.0, 5.0, 5.0)
    strand(b, M, f, (-1600.0, 620.0), (-1600.0, -620.0), 595.0, 595.0)
    strand(b, M, f, (-1600.0, 620.0), (1050.0, 620.0), 595.0, 595.0)
    strand(b, M, f, (-1600.0, -620.0), (1050.0, -620.0), 595.0, 595.0)
    strand(b, M, f, (1050.0, 620.0), (1190.0, 760.0), 595.0, 905.0)
    strand(b, M, f, (1050.0, -620.0), (1190.0, -760.0), 595.0, 905.0)
    strand(b, M, f, (-1600.0, 620.0), (-880.0, 670.0), 595.0, 432.0)
    count("string_strands", 6)

    # stern planters with kit shrubs, flanking the rear platform (platform top is deck + 45)
    planter_box(f, M, -1550.0, 380.0, 200.0, 120.0)
    planter_box(f, M, -1550.0, -550.0, 200.0, 120.0)

    # deck dressing kept clear of the screen sightlines: cleats, fenders, swim ladder
    for px, py in ((-1600.0, 620.0), (1600.0, 620.0), (-1600.0, -620.0), (1600.0, -620.0)):
        f.box("cleat", M["hull"], px, py, 77.0, 30.0, 10.0, 8.0)
    for py in (-708.0, 708.0):
        for px in (-1200.0, -400.0, 400.0, 1200.0):
            f.box("fender", M["white"], px, py, 15.0, 60.0, 18.0, 50.0)
    for lx in (-30.0, 30.0):
        f.rod("ladder_rail", M["hull"], (lx - 1700.0, 0.0, 75.0), (lx - 1700.0, 0.0, -80.0), 3.0)
    for z in (50.0, 20.0, -10.0, -40.0):
        f.rod("ladder_rung", M["hull"], (-1730.0, 0.0, z), (-1670.0, 0.0, z), 2.0)

    # mooring: four steel piles outside the corners, lines to deck bollards
    # (offsets run inboard so each bollard lands on the deck, inside the rail line)
    for px, py in ((-1950.0, -950.0), (-1950.0, 950.0), (1950.0, -950.0), (1950.0, 950.0)):
        pile_with_line(f, M, px, py, 300.0 if px < 0 else -300.0,
                       300.0 if py < 0 else -300.0, 75.0, f"{tag} barge")

    wx, wy = f.w(-100.0, 540.0)
    LIGHT_Q.append((f"snack_{tag}", wx, wy, WZ + 320.0, 700.0, 1200.0))
    clear.claim(x0, x1, y0, y1, WZ - 260.0, WZ + 1200.0)
    count("barges")
    log(f"{what}: built, deck top {DECK:.0f}, 9 loungers, snack hut, 6 festoon strands")
    return True


# ------------------------------------------------------------------ siting and run
def try_site(b, M, clear, cx, cy, yaw, name, tag):
    """Try one candidate field. True when the barge was built."""
    f = Frame(b, cx, cy, WZ, yaw)
    x0, x1, y0, y1 = f.aabb(*FIELD)
    what = f"barge field {tag} at ({cx:.0f},{cy:.0f})"
    for px, py in ((cx, cy), (x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        if not on_water(px, py):
            log(f"skip {what}: reaches out of the bay water at ({px:.0f},{py:.0f})")
            return False
        if RWK.rw_keepout(px, py):
            log(f"skip {what}: inside the River Walk keep-out at ({px:.0f},{py:.0f})")
            return False
    if in_shipping_lane(cx, cy):
        log(f"skip {what}: inside a shipping lane")
        return False
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        log(f"skip {what}: overlaps the marina berths (job 29)")
        return False
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        log(f"skip {what}: overlaps the port island search (job 61)")
        return False
    gz = clear.ground(cx, cy)
    if gz is not None and gz > WZ + 30.0:
        log(f"skip {what}: dry ground at z {gz:.0f} (water {WZ:.0f})")
        return False
    fz = floor_z(cx, cy)
    if fz is not None and fz > WZ - 190.0:
        log(f"skip {what}: water too shallow (floor {fz:.0f}, water {WZ:.0f})")
        return False
    return build_barge(b, M, clear, f, name, tag)


def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    log(f"par_floating_cinema_barges: start (prefix {P}, folder {FOLDER})")
    M = build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = 0
    for (cx, cy, yaw) in SITES:
        if built >= MAX_BARGES:
            break
        if try_site(b, M, clear, cx, cy, yaw, NAMES[built % len(NAMES)], f"b{built}"):
            log(f"site chosen: ({cx:.0f},{cy:.0f}) yaw {yaw}")
            built += 1
        else:
            log(f"site ({cx:.0f},{cy:.0f}) rejected, trying the next")
    if not built:
        log("no clear site for the floating cinema barges: built nothing")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"skipped spots: {clear.skipped}")
    for key in sorted(STAT):
        log(f"count {key}: {STAT[key]}")
    log("nothing hidden, no existing actor moved or removed; only pfcbx_* actors from the previous run destroyed")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_floating_cinema_barges")

try:
    run()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pfcbx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
