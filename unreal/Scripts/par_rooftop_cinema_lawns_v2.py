"""par_rooftop_cinema_lawns_v2 (SWARM row 1087, prefix prcl2x_, folder City/Paradise/RooftopCinemaLawns2).

Ryan's request, word for word (SWARM.md row 1087): "Rooftop cinema lawns (requeued): rooftop lawns with a
big screen, beanbags, string lights and a bar cart"

Governing rules (unreal/Jobs/RULES.md): additions only, never delete or rename a file, never touch
anything that is not prcl2x_*, own materials in this job's folder only, keep out of the tower and the
office. City build-out rules: check every spot with city_clear.Clearance before placing, stand on the
traced roof slab, skip and log a spot that is not clear. Invented names only, no people, no real brands.
No final pass.

What it builds (up to three rooftop cinema lawns, each on its own roof):
- a grass lawn on the traced bare roof slab: dark sub-slab, green lawn top 18 cm over the slab, pale
  stone coping proud of the grass round the edge;
- a big screen at the +lx end: glowing off-white face in a black frame with back-to-back dark backing,
  side posts on steel feet, top and bottom rails, a lit name board on the top beam, two speaker stacks
  flanking its foot;
- beanbags as the seating (the lawn's own furniture, not lounger rows like job 382): four staggered
  rows of five squashed beanbags facing the screen in slate, teal, coral and cream, picnic blankets
  under the front row, low side tables with lanterns and cups between the rows;
- four festoon poles at the lawn corners with sagging string-light wires (the perimeter and both
  diagonals) and warm bulbs over the seats;
- a bar cart at the rear-left of the lawn: teal cart body on ball castors with a push handle, marble
  top, bottles, cups, an ice bucket with a bottle, a lantern, a lit "LAWN BAR" sign board, and crates
  beside it;
- a projector on a stand behind the seats aimed at the screen, and two stone planters with shrubs
  along the rear edge.
Two real shadowless warm point lights per lawn; every other glow is emissive material. Repeated parts
are instanced, one ISM actor per part and material. Engine shapes only; every new material is made in
/Game/City/Paradise/RooftopCinemaLawns2.

Where (found at run time, nothing guessed in advance): bare flat roofs only, found the way
par_rooftop_cinemas.py (job 382) finds them, never Ryan's tower and never a roof another job already
dressed. A 10 m lattice over every ring 2 and ring 3 block from outskirts_plan keeps flat points on a
ring 2/3 district building's own roof slab at least 15 m over street datum, grouped into connected
flat roof planes. For the largest planes it searches centre-out for a validated lawn spot (26x18 m,
then 24x17 m, either orientation): a dense trace grid over the whole deck plus a 2 m ring outside it
must land on that building's roof surface at the one height; city_clear.Clearance must be clear over
the footprint with a 4 m margin; and no already-dressed roof piece (hang_/amen_/night_/par_/prcx_/
rtopx_ prefixes) may sit within 4 m of it. One lawn per roof plane; validated spots are picked at
least 200 m apart, with at least one in ring 2 and one in ring 3 when validated spots allow, up to
three lawns. Everything not validated is skipped and logged. Look and structure follow
par_rooftop_cinemas.py (roof scan) and par_beach_cinema.py (engine-shape Batch/Frame, festoon poles).

Safety: the only actors ever destroyed are prcl2x_* from a previous run. Nothing existing is moved,
hidden, re-materialled or deleted.

Run in the live editor (PC session only):  py "Scripts/par_rooftop_cinema_lawns_v2.py"
Log: par_rooftop_cinema_lawns_v2.txt next to this script. Safe to re-run (destroys only prcl2x_*
first). Units are centimetres, z is up.
Model: Muse Ember 1.1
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "prcl2x_"
FOLDER = "City/Paradise/RooftopCinemaLawns2"
ASSETS = "/Game/City/Paradise/RooftopCinemaLawns2"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# ------------------------------------------------------------------ roof finding (par_rooftop_cinemas.py's method)
STEP = 1000.0            # scan lattice (10 m)
ROOF_MIN = 1500.0        # a roof must be at least this far above street datum G (15 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 1000.0         # clearance height over the roof (sign board top is grass + ~940)
MAX_LAWNS = 3
MAX_LIGHTS = 6           # two real lights per lawn
SEED = 108701

# ring 2 and ring 3 district building prefixes (their own scripts own these actors)
RING23_PREFIXES = ("otwx_", "sptx_", "gdnx_", "tchx_", "hilx_", "wlnx_", "lakx_", "cmpx_",
                   "estx_", "fshx_", "mktx_", "musx_", "cinx_", "rsrx_")
# surfaces that are already a finished top (a dressed roof, a deck, furniture), never a bare roof slab to build on
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana", "pergola", "lawn", "green",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign", "vent",
                "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop")
# prefixes of jobs that dress roofs: a lawn never lands within 4 m of one of their pieces, so it never
# shares a roof another job already dressed (jobs 265-289, 291-299, nights, older paradise, 382)
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
    "prcx_",
)
DressedBox = []          # [(box, label)] for those prefixes, filled in run() from the Clearance scan

ROOF_WORD = re.compile(r"(?:^|_)roof(?:_|$)|(?:^|_)slab(?:_|$)")

SIZES = [(2600.0, 1800.0), (2400.0, 1700.0)]   # lawn (w along screen axis, d across), largest first
MIN_SEP = 20000.0
NAMES = ["LAWN REEL", "THE GRASS SCREEN", "ROOF PICNIC CINEMA"]

LOG = []
COUNT = {}
M = {}
SEQ = {"text": 0}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty


def log(msg):
    LOG.append(str(msg))
    print("[prcl2x] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ materials (own folder only)
# key: (material name, rgb linear, roughness, metallic, emissive strength)
MAT_SPEC = {
    "grass": ("M_Prcl2_Grass", (0.055, 0.240, 0.060), 0.95, 0.0, 0.0),
    "sub": ("M_Prcl2_SubSlab", (0.070, 0.070, 0.075), 0.60, 0.15, 0.0),
    "stone": ("M_Prcl2_PaleStone", (0.62, 0.61, 0.58), 0.65, 0.0, 0.0),
    "planter": ("M_Prcl2_Planter", (0.42, 0.42, 0.41), 0.70, 0.0, 0.0),
    "soil": ("M_Prcl2_Soil", (0.030, 0.028, 0.025), 0.98, 0.0, 0.0),
    "leaf": ("M_Prcl2_Leaf", (0.045, 0.110, 0.035), 0.75, 0.0, 0.0),
    "leaf2": ("M_Prcl2_LeafLime", (0.075, 0.150, 0.050), 0.75, 0.0, 0.0),
    "black": ("M_Prcl2_BlackMetal", (0.015, 0.015, 0.017), 0.45, 0.30, 0.0),
    "dark": ("M_Prcl2_DarkPanel", (0.032, 0.034, 0.038), 0.50, 0.30, 0.0),
    "steel": ("M_Prcl2_Steel", (0.56, 0.57, 0.59), 0.32, 1.0, 0.0),
    "marble": ("M_Prcl2_Marble", (0.80, 0.79, 0.76), 0.30, 0.0, 0.0),
    "teal": ("M_Prcl2_TealCanvas", (0.025, 0.230, 0.240), 0.90, 0.0, 0.0),
    "slate": ("M_Prcl2_SlateCanvas", (0.120, 0.150, 0.190), 0.90, 0.0, 0.0),
    "coral": ("M_Prcl2_CoralCanvas", (0.580, 0.190, 0.120), 0.90, 0.0, 0.0),
    "cream": ("M_Prcl2_CreamCanvas", (0.780, 0.740, 0.650), 0.90, 0.0, 0.0),
    "navy": ("M_Prcl2_NavyCanvas", (0.025, 0.040, 0.100), 0.90, 0.0, 0.0),
    "sign_back": ("M_Prcl2_SignBack", (0.020, 0.022, 0.026), 0.45, 0.20, 0.0),
    "screen": ("M_Prcl2_ScreenFace", (0.88, 0.89, 0.90), 0.35, 0.0, 0.55),
    "glow_warm": ("M_Prcl2_GlowWarm", (1.00, 0.68, 0.38), 0.40, 0.0, 3.0),
    "bulb_warm": ("M_Prcl2_BulbWarm", (1.00, 0.78, 0.50), 0.40, 0.0, 10.0),
    "bottle_blue": ("M_Prcl2_BottleBlue", (0.06, 0.12, 0.32), 0.15, 0.0, 0.35),
    "bottle_green": ("M_Prcl2_BottleGreen", (0.05, 0.22, 0.09), 0.15, 0.0, 0.40),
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


NO_SHADOW = ("bulb", "glow", "screen", "wire")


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


def string_pole(f, lx, ly, z0, h=340.0):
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


def planter(f, rng, lx, ly):
    """A stone planter along the rear edge: box, soil proud of the top by 0.8 cm, shrubs."""
    f.box("pl_body", "planter", lx, ly, 0.5, 52.0, 60.0, 260.0)
    f.box("pl_soil", "soil", lx, ly, 52.8, 56.0, 48.0, 244.0)
    for off in (-80.0, 0.0, 80.0):
        shrub(f, rng, lx, ly + off, 54.0, s=0.9)
    bump("planters")


def lantern(f, lx, ly, z0):
    """A small table lantern: dark base, warm lit glass, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 2.0, 7.0)
    f.cyl("lant_glass", "bulb_warm", lx, ly, z0 + 2.0, z0 + 16.0, 5.5)
    f.cyl("lant_cap", "black", lx, ly, z0 + 16.0, z0 + 18.0, 6.0)
    bump("lanterns")


def beanbag(f, lx, ly, mk, rng):
    """One squashed beanbag on the grass (frame z0 is the lawn top): a puffy ellipsoid sunk a
    little into the grass, with a smaller dimple lobe on top and a folded throw strip."""
    yaw = rng.uniform(0.0, 180.0)
    f.ell("bean_bag", mk, lx, ly, 30.0, 68.0, 60.0, 38.0, yaw=yaw)
    f.ell("bean_top", mk, lx, ly, 58.0, 34.0, 30.0, 14.0, yaw=yaw)
    f.box("bean_throw", "cream" if mk != "cream" else "teal", lx, ly + 30.0, 34.0, 40.0, 70.0, 18.0, yaw=yaw)
    bump("beanbags")


def side_table(f, lx, ly, rng):
    """A low round side table on the grass with a lantern and a cup."""
    f.cyl("st_base", "black", lx, ly, 0.5, 3.5, 16.0)
    f.cyl("st_stem", "black", lx, ly, 0.5, 44.0, 2.5)
    f.cyl("st_top", "steel", lx, ly, 44.0, 48.5, 26.0)
    lantern(f, lx, ly, 48.5)
    f.cyl("st_cup", "cream", lx + 12.0, ly - 8.0, 48.5, 58.5, 4.0)
    bump("side tables")


# ------------------------------------------------------------------ screen, projector, bar cart
def build_screen(f, screen_x, name, rng):
    """The big screen at the +lx end of the lawn frame (f z0 is the lawn top): glowing face
    butted by its dark backing, black frame bars proud of the face, posts on feet, top beam
    with a lit name board, and speaker stacks flanking its foot."""
    # posts and feet
    for py in (-730.0, 730.0):
        f.box("scr_post", "black", screen_x, py, 0.5, 860.0, 50.0, 60.0)
        f.box("scr_foot", "steel", screen_x, py, 0.5, 26.0, 280.0, 95.0)
    f.box("scr_beam_top", "black", screen_x, 0.0, 782.0, 860.0, 60.0, 1560.0)
    f.box("scr_beam_bot", "black", screen_x, 0.0, 92.0, 140.0, 60.0, 1560.0)
    # the picture: backing butted by the glowing skin on its audience (-lx) side
    f.box("scr_back", "dark", screen_x + 20.0, 0.0, 140.0, 782.0, 32.0, 1400.0)
    f.box("scr_face", "screen", screen_x, 0.0, 140.0, 782.0, 8.0, 1400.0)
    # black frame bars proud of the face, butting it all round
    f.box("scr_bar_top", "black", screen_x - 8.0, 0.0, 767.0, 782.0, 8.0, 1400.0)
    f.box("scr_bar_bot", "black", screen_x - 8.0, 0.0, 140.0, 155.0, 8.0, 1400.0)
    for sy in (-1.0, 1.0):
        f.box("scr_bar_side", "black", screen_x - 8.0, sy * 695.0, 140.0, 782.0, 8.0, 10.0)
    # stub legs grounding the bottom beam in the grass
    for py in (-500.0, 0.0, 500.0):
        f.box("scr_leg", "steel", screen_x, py, -6.0, 92.0, 20.0, 20.0)
    # lit name board butting the top beam front, facing the lawn (-lx)
    f.box("scr_sign", "sign_back", screen_x - 34.0, 0.0, 860.5, 940.5, 8.0, 1100.0)
    f.text("scr_name", name, screen_x - 42.0, 0.0, 900.0, 36.0, (255, 236, 210), yaw=180.0)
    # warm LED strip under the top beam front
    f.box("scr_led", "glow_warm", screen_x - 32.0, 0.0, 776.0, 780.0, 4.0, 1360.0)
    # speaker stacks flanking the screen foot
    for sy in (-1.0, 1.0):
        for z in (26.0, 116.0, 206.0):
            f.box("scr_speaker", "black", screen_x - 200.0, sy * 815.0, z, z + 86.0, 60.0, 60.0)
            f.box("scr_grille", "steel", screen_x - 232.0, sy * 815.0, z + 8.0, z + 78.0, 4.0, 48.0)
        f.box("scr_spk_base", "stone", screen_x - 200.0, sy * 815.0, 0.5, 26.0, 100.0, 90.0)
    bump("screens")


def build_projector(f, lx, ly):
    """The projector behind the beanbags, centre line, aimed at the screen (+lx):
    plinth, post stand, body with a glowing lens, handle and side vents."""
    f.box("prj_plinth", "stone", lx, ly, 0.5, 10.0, 200.0, 260.0)
    f.box("prj_stand", "black", lx, ly, 10.0, 150.0, 16.0, 16.0)
    f.box("prj_body", "black", lx, ly, 150.0, 215.0, 110.0, 70.0)
    f.box("prj_lens", "glow_warm", lx + 58.0, ly, 168.0, 198.0, 8.0, 30.0)
    f.box("prj_handle", "steel", lx, ly, 215.0, 223.0, 60.0, 8.0)
    for sy in (-1.0, 1.0):
        f.box("prj_vent", "steel", lx, ly + sy * 36.0, 165.0, 200.0, 70.0, 4.0)
    bump("projectors")


def build_bar_cart(f, lx, ly, rng):
    """The bar cart at the rear-left of the lawn, serving side facing +lx (toward the seats):
    teal body on ball castors with a push handle, marble top with bottles, cups and an ice
    bucket, a lit LAWN BAR sign board on posts, and crates beside it."""
    cf = f.sub(lx, ly)
    # kick, legs and ball castors (body stands clear of the grass)
    cf.box("cart_kick", "dark", 0.0, 0.0, 14.0, 24.0, 58.0, 320.0)
    for sx in (-28.0, 28.0):
        for sy in (-145.0, 145.0):
            cf.box("cart_leg", "steel", sx, sy, 8.0, 16.0, 8.0, 8.0)
            cf.ell("cart_castor", "steel", sx, sy, 7.0, 13.0, 11.0, 10.0)
    cf.box("cart_body", "teal", 0.0, 0.0, 24.0, 102.0, 70.0, 340.0)
    cf.box("cart_stripe", "cream", 36.0, 0.0, 68.0, 76.0, 4.0, 320.0)
    cf.box("cart_top", "marble", 0.0, 0.0, 102.5, 110.5, 90.0, 380.0)
    # push handle at the rear (-lx) of the cart
    for sy in (-150.0, 150.0):
        cf.box("cart_handle_post", "steel", -52.0, sy, 24.0, 118.0, 6.0, 6.0)
    cf.box("cart_handle", "steel", -52.0, 0.0, 112.0, 118.0, 6.0, 320.0)
    # bottles, cups and an ice bucket on the marble top
    bottle_mats = ("bottle_blue", "bottle_green", "glow_warm")
    for i, by in enumerate((-140.0, -84.0, -28.0, 28.0, 84.0, 140.0)):
        cf.cyl("cart_bottle", bottle_mats[i % 3], -18.0, float(by), 110.5, 132.5, 4.5)
        cf.cyl("cart_bottle_neck", bottle_mats[i % 3], -18.0, float(by), 132.5, 140.5, 1.8)
    for by in (-60.0, 0.0, 60.0):
        cf.cyl("cart_cup", "cream", 18.0, float(by), 110.5, 120.5, 4.0)
    cf.cyl("cart_bucket", "steel", 16.0, -120.0, 110.5, 128.5, 15.0, ry=17.0)
    cf.cyl("cart_bucket_bottle", "bottle_green", 16.0, -120.0, 122.0, 150.0, 4.0)
    lantern(cf, -16.0, 118.0, 110.5)
    # lit sign board on two posts over the front edge of the top
    for sy in (-110.0, 110.0):
        cf.box("cart_sign_post", "steel", 34.0, sy, 110.5, 156.0, 5.0, 5.0)
    cf.box("cart_sign", "sign_back", 36.0, 0.0, 156.0, 196.0, 4.0, 260.0)
    cf.text("cart_name", "LAWN BAR", 41.0, 0.0, 176.0, 24.0, (255, 226, 180), yaw=0.0)
    # crates stacked beside the cart, on the grass
    cf.box("cart_crate", "cream", 0.0, 250.0, 0.5, 40.0, 60.0, 60.0)
    cf.box("cart_crate2", "navy", 0.0, 250.0, 40.5, 76.0, 60.0, 60.0, yaw=15.0)
    bump("bar carts")


# ------------------------------------------------------------------ lawn layout
LAWN_TOP = 18.0     # grass top over the roof slab (sub-slab 0..10, grass 10.8..18)


def venue_layout(w, d):
    """Local (venue-frame) footprint rects for a w x d lawn, +lx toward the screen.
    Returns a dict of positions, or None with a reason when pieces would overlap."""
    screen_x = w / 2 - 150.0
    row_xs = [screen_x - 420.0 - i * 350.0 for i in range(4)]
    col_ys = [-600.0, -300.0, 0.0, 300.0, 600.0]
    proj_x = -w / 2 + 380.0
    cart = (-w / 2 + 250.0, -d / 2 + 420.0)
    rects = []

    def rect(name, lx, ly, hx, hy):
        rects.append((name, lx - hx, lx + hx, ly - hy, ly + hy))

    # the feet under the posts (the posts themselves rise from the middle of each foot)
    rect("screenfoot0", screen_x, -730.0, 140.0, 48.0)
    rect("screenfoot1", screen_x, 730.0, 140.0, 48.0)
    for sgn in (-1.0, 1.0):
        rect(f"speaker{sgn}", screen_x - 200.0, sgn * 815.0, 50.0, 45.0)
    rect("projector", proj_x, 0.0, 100.0, 130.0)
    rect("barcart", cart[0], cart[1], 60.0, 195.0)          # body, handle and sign posts
    rect("barcrates", cart[0], cart[1] + 250.0, 35.0, 35.0)
    for ri, rx in enumerate(row_xs):
        for ci, cyv in enumerate(col_ys):
            rect(f"beanbag{ri}_{ci}", rx, cyv, 72.0, 64.0)
    for ri in range(3):
        tx = (row_xs[ri] + row_xs[ri + 1]) / 2.0
        for ty in (-450.0, -150.0, 150.0, 450.0):
            rect(f"sidetable{ri}_{ty}", tx, ty, 28.0, 28.0)
    # four corner poles, inset clear of the screen feet, the speakers and the beanbag rows
    # (a mid-edge pole would land on a beanbag, and a corner pole on the screen foot)
    hx, hy = w / 2 - 380.0, d / 2 - 150.0
    poles = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    for pi, (px, py) in enumerate(poles):
        rect(f"pole{pi}", px, py, 18.0, 18.0)
    for pi, py in enumerate((350.0, 700.0)):
        rect(f"planter{pi}", -w / 2 + 120.0, py, 30.0, 130.0)
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            if a[1] < b[2] and b[1] < a[2] and a[3] < b[4] and b[3] < a[4]:
                return None, f"{a[0]} overlaps {b[0]}"
    return {"screen_x": screen_x, "row_xs": row_xs, "col_ys": col_ys,
            "proj_x": proj_x, "cart": cart, "poles": poles, "hx": hx, "hy": hy}, ""


def build_lawn(b, idx, name, cx, cy, zroof, w, d, yaw, rng):
    """Queue one rooftop cinema lawn into b. Returns True when built, False (nothing queued
    beyond the venue batch the caller owns) when the layout was rejected."""
    lay, why = venue_layout(w, d)
    if lay is None:
        log(f"  lawn {idx} layout rejected ({why})")
        return False
    root = Frame(b, cx, cy, zroof, yaw)
    # dark sub-slab, grass lawn inset from it, pale coping proud of the grass round the edge
    root.box("deck_sub", "sub", 0.0, 0.0, 0.0, 10.0, w, d)
    root.box("deck_grass", "grass", 0.0, 0.0, 10.8, LAWN_TOP, w - 120.0, d - 120.0)
    root.box("deck_cope_n", "stone", 0.0, d / 2 - 30.0, 10.5, 19.0, w, 60.0)
    root.box("deck_cope_s", "stone", 0.0, -d / 2 + 30.0, 10.5, 19.0, w, 60.0)
    for sx in (-1.0, 1.0):
        root.box("deck_cope_side", "stone", sx * (w / 2 - 30.0), 0.0, 10.5, 19.0, 60.0, d - 120.0)
    bump("lawns")

    f = Frame(b, cx, cy, zroof + LAWN_TOP, yaw)     # lawn-top frame: z0 stands on the grass
    build_screen(f, lay["screen_x"], name, rng)
    build_projector(f, lay["proj_x"], 0.0)
    build_bar_cart(f, lay["cart"][0], lay["cart"][1], rng)
    # planters along the rear edge, clear of the cart and the projector
    for py in (350.0, 700.0):
        planter(f, rng, -w / 2 + 120.0, py)
    # beanbags: four staggered rows facing the screen, blankets under the front row
    bag_mats = ("slate", "teal", "coral", "cream", "navy")
    for ri, rx in enumerate(lay["row_xs"]):
        stag = 80.0 if ri % 2 else 0.0
        for ci, cyv in enumerate(lay["col_ys"]):
            ly = cyv + stag
            if ri == 0:
                f.box("blanket", bag_mats[(ci + 2) % 5], lx=rx, ly=ly, z0=0.8, z1=3.2,
                      sx=190.0, sy=170.0, yaw=rng.uniform(-12.0, 12.0))
            beanbag(f, rx, ly, bag_mats[(ri + ci) % 5], rng)
    # low side tables between the rows, with lanterns
    for ri in range(3):
        tx = (lay["row_xs"][ri] + lay["row_xs"][ri + 1]) / 2.0
        for ty in (-450.0, -150.0, 150.0, 450.0):
            side_table(f, tx, ty, rng)
    # festoon poles and wires: perimeter chain and both diagonals
    tops = []
    for (px, py) in lay["poles"]:
        string_pole(f, px, py, 0.0)
        wx, wy = f.world(px, py)
        tops.append((wx, wy, zroof + LAWN_TOP + 340.0))
    chain = (0, 1, 2, 3, 0)
    for a1, a2 in zip(chain[:-1], chain[1:]):
        festoon(b, *tops[a1], *tops[a2])
    festoon(b, *tops[0], *tops[2])
    festoon(b, *tops[1], *tops[3])
    # two warm lights: over the beanbags and over the bar cart
    f.light(f"seats{idx}", 0.0, 0.0, 290.0, 55.0, 1500.0, (255, 205, 150))
    f.light(f"cart{idx}", lay["cart"][0] + 60.0, lay["cart"][1], 230.0, 40.0, 1000.0, (255, 205, 150))
    bump("lawn built")
    return True


# ------------------------------------------------------------------ roof finding (par_rooftop_cinemas.py's method)
_IGN = []


def hidden_actors():
    out = []
    for a in eas.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def roof_prefix(label):
    for p in RING23_PREFIXES:
        if label.startswith(p):
            return p
    return None


def is_roof_candidate(label):
    """A ring 2/3 district building's bare roof or slab surface (never a dressed top or furniture part)."""
    p = roof_prefix(label)
    if p is None:
        return False
    core = label[len(p):].lower()
    if any(w in core for w in ROOF_EXCLUDE):
        return False
    return ROOF_WORD.search(core) is not None


def ring_blocks():
    """Every ring 2 and ring 3 block from outskirts_plan, as [(ring, district, block name)]."""
    out = []
    for ring, table in ((2, OP.DISTRICTS_RING2), (3, OP.DISTRICTS_RING3)):
        for dist in sorted(table):
            dd = table[dist]
            for c in dd["cols"]:
                for r in dd["rows"]:
                    out.append((ring, dist, f"{c}-{r}"))
    return out


def scan_block(clear, ring, dist, block):
    """Flat roof points on one block, grouped into connected planes (same slab actor, same height)."""
    x0, x1, y0, y1 = OP.block(block)
    pts = {}
    ni = int((x1 - x0) / STEP)
    nj = int((y1 - y0) / STEP)
    for i in range(ni):
        x = x0 + (i + 0.5) * STEP
        for j in range(nj):
            y = y0 + (j + 0.5) * STEP
            if keepout(x, y):
                continue
            z, who = roof_at(clear, x, y)
            if z is None or z < CP.G + ROOF_MIN or not is_roof_candidate(who):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_candidate(wn):
                    good += 1
            if good < FLAT_NEED:
                continue
            pts[(i, j)] = (x, y, z, who)
    seen = set()
    out = []
    for key0 in sorted(pts):
        if key0 in seen:
            continue
        stack = [key0]
        seen.add(key0)
        comp = []
        while stack:
            cur = stack.pop()
            comp.append(cur)
            ci, cj = cur
            x, y, z, who = pts[cur]
            for nb in ((ci + 1, cj), (ci - 1, cj), (ci, cj + 1), (ci, cj - 1)):
                if nb in seen or nb not in pts:
                    continue
                _nx, _ny, nz, nwho = pts[nb]
                if nwho == who and abs(nz - z) <= FLAT_TOL:
                    seen.add(nb)
                    stack.append(nb)
        xs = [pts[k][0] for k in comp]
        ys = [pts[k][1] for k in comp]
        zs = sorted(pts[k][2] for k in comp)
        zmed = zs[len(zs) // 2]
        bb = (min(xs) - STEP / 2, max(xs) + STEP / 2, min(ys) - STEP / 2, max(ys) + STEP / 2)
        bw, bh = bb[1] - bb[0], bb[3] - bb[2]
        if max(bw, bh) < 2500.0 or min(bw, bh) < 1800.0:
            continue
        out.append({"label": pts[comp[0]][3], "prefix": roof_prefix(pts[comp[0]][3]),
                    "z": zmed, "bbox": bb, "area": bw * bh, "npts": len(comp),
                    "ring": ring, "district": dist, "block": block})
    return out


def footprint_aabb(cx, cy, w, d, yaw):
    fw, fd = (d, w) if int(round(yaw / 90.0)) % 2 else (w, d)
    return (cx - fw / 2, cx + fw / 2, cy - fd / 2, cy + fd / 2)


def dressed_near(x0, x1, y0, y1, z):
    """A dressed-roof piece within 4 m of the footprint, or None."""
    for (box, label) in DressedBox:
        if box[0] < x1 + MARGIN and x0 - MARGIN < box[1] and box[2] < y1 + MARGIN and y0 - MARGIN < box[3] \
                and box[4] < z + CHECK_H and z < box[5]:
            return label
    return None


def support_ok(clear, cluster, cx, cy, w, d, yaw):
    """Dense trace grid over the lawn plus a 2 m ring outside it: every sample must land on this
    building's roof surface at the one height, so parapet tops, plant bases and slab edges reject."""
    pts = []
    ap = 200.0
    for i in range(9):
        t = i / 8.0
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, -d / 2 - ap))
        pts.append((-w / 2 - ap + (w + 2 * ap) * t, d / 2 + ap))
        pts.append((-w / 2 - ap, -d / 2 - ap + (d + 2 * ap) * t))
        pts.append((w / 2 + ap, -d / 2 - ap + (d + 2 * ap) * t))
    nxx = max(2, int(w / 150.0))
    nyy = max(2, int(d / 150.0))
    for i in range(nxx + 1):
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, -d / 2 + 20))
        pts.append((-w / 2 + 20 + (w - 40) * i / nxx, d / 2 - 20))
    for j in range(nyy + 1):
        pts.append((-w / 2 + 20, -d / 2 + 20 + (d - 40) * j / nyy))
        pts.append((w / 2 - 20, -d / 2 + 20 + (d - 40) * j / nyy))
    lx = -w / 2 + 75
    while lx <= w / 2 - 74:
        ly = -d / 2 + 75
        while ly <= d / 2 - 74:
            pts.append((lx, ly))
            ly += 150.0
        lx += 150.0
    for (gx, gy) in pts:
        wx, wy = rel(cx, cy, yaw, gx, gy)
        if keepout(wx, wy):
            return False, (wx, wy, None, "river walk keep-out")
        zn, who = roof_at(clear, wx, wy)
        if zn is None or abs(zn - cluster["z"]) > FLAT_TOL or roof_prefix(who) != cluster["prefix"] \
                or not is_roof_candidate(who):
            return False, (wx, wy, zn, who)
    return True, None


def try_spot(clear, cluster, w, d, yaw, tries=24):
    """Centre-out search inside the traced roof plane for one validated lawn spot. Returns (cx, cy) or None."""
    bb = cluster["bbox"]
    bx0, bx1, by0, by1 = OP.block(cluster["block"])
    fp = footprint_aabb(0.0, 0.0, w, d, yaw)
    fw, fd = fp[1] - fp[0], fp[3] - fp[2]
    cx0, cx1 = max(bb[0] + fw / 2, bx0 + fw / 2), min(bb[1] - fw / 2, bx1 - fw / 2)
    cy0, cy1 = max(bb[2] + fd / 2, by0 + fd / 2), min(bb[3] - fd / 2, by1 - fd / 2)
    if cx1 < cx0 or cy1 < cy0:
        return None
    mx, my = (bb[0] + bb[1]) / 2.0, (bb[2] + bb[3]) / 2.0
    cands = []
    gx = cx0
    while gx <= cx1 + 1:
        gy = cy0
        while gy <= cy1 + 1:
            cands.append((math.hypot(gx - mx, gy - my), gx, gy))
            gy += 250.0
        gx += 250.0
    cands.sort()
    z = cluster["z"]
    for _dist, gx, gy in cands[:tries]:
        if keepout(gx, gy):
            continue
        x0f, x1f, y0f, y1f = footprint_aabb(gx, gy, w, d, yaw)
        why = clear.blocked_by(x0f, x1f, y0f, y1f, z + 1, z + CHECK_H, margin=MARGIN)
        if why is not None:
            continue
        if dressed_near(x0f, x1f, y0f, y1f, z) is not None:
            continue
        ok, _bad = support_ok(clear, cluster, gx, gy, w, d, yaw)
        if ok:
            return gx, gy
    return None


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    return len(mine)


def run():
    log(f"par_rooftop_cinema_lawns_v2: start (prefix {P}, folder {FOLDER})")
    build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    global DressedBox
    DressedBox = [(box, who) for (box, who) in clear.boxes
                  if box is not None and who.startswith(DRESSED_PREFIXES)]
    log(f"dressed-roof pieces to keep clear of: {len(DressedBox)}")

    blocks = ring_blocks()
    log(f"ring 2 + ring 3 blocks from outskirts_plan: {len(blocks)}")
    clusters = []
    for (ring, dist, block) in blocks:
        clusters.extend(scan_block(clear, ring, dist, block))
    clusters.sort(key=lambda c: (-c["area"], c["label"], c["block"]))
    log(f"roof planes: {len(clusters)} flat ring 2/3 roof slabs at least 15 m over datum; largest:")
    for c in clusters[:25]:
        bb = c["bbox"]
        log(f"  ring{c['ring']} {c['district']} {c['block']} {c['label']} z {c['z']:.0f}, "
            f"{(bb[1] - bb[0]) / 100:.0f} x {(bb[3] - bb[2]) / 100:.0f} m traced, {c['npts']} flat points")

    # validate spots on the largest roofs first
    validated = []
    tried = 0
    for c in clusters:
        if len(validated) >= 8 or tried >= 40:
            break
        tried += 1
        found = None
        for (w, d) in SIZES:
            for vyaw in (0.0, 90.0):
                spot = try_spot(clear, c, w, d, vyaw)
                if spot:
                    found = (w, d, vyaw, spot[0], spot[1])
                    break
            if found:
                break
        if not found:
            log(f"no validated lawn spot on {c['label']} ({c['block']}, z {c['z']:.0f}): skipped")
            continue
        w, d, vyaw, gx, gy = found
        validated.append({"cluster": c, "w": w, "d": d, "yaw": vyaw, "cx": gx, "cy": gy})
        log(f"validated lawn spot: ring{c['ring']} {c['district']} {c['block']} {c['label']} at "
            f"({gx:.0f},{gy:.0f}) z {c['z']:.0f}, {w / 100:.0f} x {d / 100:.0f} m, yaw {vyaw:.0f}")
    log(f"validated spots: {len(validated)} (tried {tried} roof planes)")

    # pick order: best ring 2, best ring 3, then the rest by roof size, each at least MIN_SEP apart
    ordered = []
    for ring in (2, 3):
        cand = [v for v in validated if v["cluster"]["ring"] == ring]
        if cand:
            ordered.append(cand[0])
    for v in validated:
        if v not in ordered:
            ordered.append(v)
    picks = []
    for v in ordered:
        if len(picks) >= MAX_LAWNS:
            break
        if any(math.hypot(v["cx"] - p["cx"], v["cy"] - p["cy"]) < MIN_SEP for p in picks):
            continue
        picks.append(v)

    b = Batch()
    built = 0
    for v in picks:
        c = v["cluster"]
        name = NAMES[built % len(NAMES)]
        x0, x1, y0, y1 = footprint_aabb(v["cx"], v["cy"], v["w"], v["d"], v["yaw"])
        clear.claim(x0, x1, y0, y1, c["z"] + 1, c["z"] + CHECK_H)
        trial = Batch()
        rng = random.Random(SEED + built * 977)
        try:
            ok = build_lawn(trial, built, name, v["cx"], v["cy"], c["z"], v["w"], v["d"], v["yaw"], rng)
        except Exception as e:  # noqa: BLE001
            log(f"lawn on {c['label']} failed ({e}); its queued pieces were dropped\n"
                f"{traceback.format_exc()[-1200:]}")
            ok = False
        if not ok:
            continue
        b.merge(trial)
        built += 1
        log(f"lawn {built}: '{name}' on {c['label']} roof (ring{c['ring']} {c['district']}, block "
            f"{c['block']}) at ({v['cx']:.0f},{v['cy']:.0f}) z {c['z']:.0f}, "
            f"{v['w'] / 100:.0f} x {v['d'] / 100:.0f} m, yaw {v['yaw']:.0f}")

    b.flush()
    if not built:
        log("no clear roof for a rooftop cinema lawn: built nothing")
    log(f"skipped spots: {clear.skipped}")
    for key in sorted(COUNT):
        log(f"count {key}: {COUNT[key]}")
    log("nothing hidden, no existing actor moved or removed; only prcl2x_* actors from the previous run destroyed")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_rooftop_cinema_lawns_v2")

try:
    run()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[prcl2x] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
