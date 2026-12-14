"""1099. par_magic_show_theaters (prefix pmstx_, folder City/Paradise/MagicTheaters).

Ryan's request, word for word (SWARM.md row 1099): "Magic show theaters: small velvet
theaters with marquee lights and a lobby cocktail bar".

Governing rules (unreal/Jobs/RULES.md): additions only, never delete or rename a file,
never touch anything that is not pmstx_*, own materials in this job's folder only, keep
out of the tower and the office. City build-out rules: check every spot with
city_clear.Clearance before placing, stand on traced ground, skip and log a spot that
is not clear. Invented names only, no people, no real brands. No final pass.

What it builds (up to three small magic theaters, one per district tried first in the
Cinema Quarter, then Music Row, then the Arts District, filled to three from either):
- a low stone hall on a stone-paved pad: pale limestone end and back walls with a dark
  stone base band, brass string course and white cornice, applied warm windows, a
  full-height glass front with slim black mullions and double doors, a deep flat roof
  slab with parapet, coping, roof deck, louvred HVAC plant, a vent and a hatch;
- a projecting marquee over the doors: dark canopy with a lit soffit and bulb rows, a
  tall black fascia with a brass edge carrying the theater's invented name and the
  night's act in lit letters with a bulb border, a perpendicular blade sign reading
  MAGIC with a bulb edge, and steel tie rods;
- inside, seen through the glass: a raised stage against pleated velvet curtains
  (crimson and plum panels) with a pelmet, bulb strip and side legs, footlights, and
  three illusion props (a magician's table with a top hat, wand and card fan, a
  sawing cabinet with a glowing porthole, a crystal ball on a stand, and a floating
  brass hoop over the table); three raked tiers of velvet seats (48) facing the
  stage with step lights; a ring chandelier, wall sconces and framed posters;
- a lobby cocktail bar along the west wall: stone counter with a marble top and
  brass foot rail, five velvet stools, a mirrored back-bar with glass shelves and
  bottles, three globe pendants and a hanging menu board; a box office with a
  TICKETS sign, a host stand by the doors and a coat rail;
- outside: a red carpet from the doors to the drop-off with brass stanchions and a
  sagging velvet rope, poster cases on the front piers, a paved forecourt with
  standing tables, benches, stone planters with shrubs, bollards, festoon string
  lights, a bin, an asphalt drop-off strip with kerbs and two parked cars, and a
  lit pylon sign at the corner.
Repeated parts are instanced (one ISM actor per part and material). Point lights
cast no shadows (four per theater); every other glow is emissive material. No
people, no real brands, invented names only, no browns on furniture (velvet,
marble, brass and dark metal instead). Engine shapes only; every new material is
made in /Game/City/Paradise/MagicTheaters.

Where (found at run time, nothing guessed in advance): the blocks of
district_plan.theme_blocks("cinema") (the Cinema Quarter, ring 3 south) first, then
theme_blocks("music") (Music Row) and theme_blocks("arts") (the Arts District),
each block tried in seeded order (outskirts_plan.seed) at its centre first, then at
four +-9 m offsets that still keep the 54 x 40 m apron inside the block line. A
candidate passes only when traced ground (clear.ground, land but never the bay
water surface) exists at all nine sample points of the apron, varies by at most
outskirts_plan.SLOPE_BUILD (600 cm, so the stone plinth steps into the slope and
nothing floats), is outside the River Walk keep-out, and the whole apron box is
clear under city_clear.Clearance. The theater then stands on a stone plinth from
120 cm under the lowest sampled ground to a paved pad at the highest sampled
ground + 18 cm, and the apron is claimed so nothing else this run lands on it.
One theater per block at most.

Safety: the only actors ever destroyed are pmstx_* from a previous run. Nothing
existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_magic_show_theaters.py"
Log: par_magic_show_theaters.txt next to this script. Safe to re-run (destroys only
pmstx_* first). Units are centimetres, z is up.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pmstx_"
FOLDER = "City/Paradise/MagicTheaters"
ASSETS = "/Game/City/Paradise/MagicTheaters"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WATER_TOL = 5.0            # a traced ground within this of the bay surface counts as water
APX, APY = 2700.0, 2000.0  # apron half extents (54 x 40 m incl. the grass ring)
SITE_W = 4800.0            # paved pad, lx (along the frontage)
SITE_D = 3400.0            # paved pad, ly (front is +ly)
BLOCK_INSET = 400.0        # the apron stays this far inside the block line
CANDIDATE_OFFSETS = [(0.0, 0.0), (900.0, 900.0), (-900.0, -900.0), (-900.0, 900.0), (900.0, -900.0)]
MAX_THEATERS = 3
MAX_LIGHTS = 12            # four real lights per theater; the rest is emissive only

THEATER_NAMES = ["THE VELVET HAT", "MIRAGE MAGIC THEATRE", "THE LEVITAS",
                 "GOLDEN SLEIGHT", "THE VANISHING POINT", "ABRACADABRA HALL",
                 "THE MAGUS ROOM", "WONDER AND WAND"]
NAME_STEMS = ["Velvet", "Mirage", "Levitas", "Sable", "Ember", "Wren",
              "Gilded", "Harlow", "Tamsin", "Voss", "Quenby", "Marlowe"]
NAME_TAILS = ["Magic Theatre", "Illusion Hall", "Matinee Room", "Parlour",
              "Theatre of Magic", "Wonder Room"]
ACTS = ["TONIGHT ILLUSIONS AT EIGHT", "THE GREAT VANISH LATE SHOW",
        "CLOSE-UP MAGIC FRIDAYS", "PARLOUR ILLUSIONS SUNDAYS",
        "ONE NIGHT ONLY SLEIGHT OF HAND"]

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
    print("[pmstx] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (own folder only)
# key: (material name, rgb linear, roughness, metallic, emissive strength)
MAT_SPEC = {
    "stone": ("M_Pmstx_Stone", (0.30, 0.30, 0.31), 0.70, 0.0, 0.0),
    "pale": ("M_Pmstx_PaleStone", (0.72, 0.71, 0.68), 0.60, 0.0, 0.0),
    "stone_dark": ("M_Pmstx_StoneDark", (0.16, 0.16, 0.18), 0.75, 0.0, 0.0),
    "concrete": ("M_Pmstx_Concrete", (0.44, 0.44, 0.45), 0.85, 0.0, 0.0),
    "pave": ("M_Pmstx_Pave", (0.50, 0.50, 0.49), 0.80, 0.0, 0.0),
    "band": ("M_Pmstx_PaverBand", (0.26, 0.26, 0.28), 0.80, 0.0, 0.0),
    "asphalt": ("M_Pmstx_Asphalt", (0.10, 0.10, 0.11), 0.90, 0.0, 0.0),
    "kerb": ("M_Pmstx_Kerb", (0.62, 0.62, 0.60), 0.80, 0.0, 0.0),
    "grass": ("M_Pmstx_Grass", (0.10, 0.28, 0.10), 0.95, 0.0, 0.0),
    "soil": ("M_Pmstx_Soil", (0.030, 0.028, 0.025), 0.98, 0.0, 0.0),
    "leaf": ("M_Pmstx_Leaf", (0.045, 0.090, 0.030), 0.70, 0.0, 0.0),
    "leaf2": ("M_Pmstx_LeafLime", (0.070, 0.130, 0.045), 0.70, 0.0, 0.0),
    "velvet_red": ("M_Pmstx_VelvetRed", (0.300, 0.025, 0.045), 0.95, 0.0, 0.0),
    "velvet_plum": ("M_Pmstx_VelvetPlum", (0.150, 0.030, 0.110), 0.95, 0.0, 0.0),
    "velvet_navy": ("M_Pmstx_VelvetNavy", (0.020, 0.035, 0.090), 0.95, 0.0, 0.0),
    "carpet": ("M_Pmstx_CarpetRed", (0.420, 0.030, 0.050), 1.00, 0.0, 0.0),
    "cream": ("M_Pmstx_Cream", (0.80, 0.77, 0.70), 0.90, 0.0, 0.0),
    "black": ("M_Pmstx_BlackMetal", (0.015, 0.015, 0.017), 0.40, 0.20, 0.0),
    "dark": ("M_Pmstx_DarkPanel", (0.030, 0.032, 0.035), 0.50, 0.30, 0.0),
    "steel": ("M_Pmstx_Steel", (0.56, 0.57, 0.59), 0.30, 1.0, 0.0),
    "brass": ("M_Pmstx_Brass", (0.55, 0.38, 0.12), 0.35, 1.0, 0.0),
    "marble": ("M_Pmstx_Marble", (0.84, 0.83, 0.80), 0.18, 0.0, 0.0),
    "sign_back": ("M_Pmstx_SignBack", (0.020, 0.022, 0.026), 0.45, 0.20, 0.0),
    "glass_lit": ("M_Pmstx_GlassLit", (0.85, 0.82, 0.72), 0.15, 0.0, 0.9),
    "glass_cool": ("M_Pmstx_GlassCool", (0.45, 0.65, 0.80), 0.15, 0.0, 0.8),
    "glow_warm": ("M_Pmstx_GlowWarm", (1.00, 0.72, 0.42), 0.40, 0.0, 3.0),
    "glow_amber": ("M_Pmstx_GlowAmber", (1.00, 0.62, 0.20), 0.40, 0.0, 3.0),
    "bulb_warm": ("M_Pmstx_BulbWarm", (1.00, 0.78, 0.50), 0.40, 0.0, 10.0),
    "mirror": ("M_Pmstx_Mirror", (0.65, 0.70, 0.75), 0.08, 1.0, 0.0),
    "car_black": ("M_Pmstx_CarBlack", (0.020, 0.020, 0.025), 0.25, 0.60, 0.0),
    "car_silver": ("M_Pmstx_CarSilver", (0.55, 0.57, 0.60), 0.25, 0.80, 0.0),
    "car_glass": ("M_Pmstx_CarGlass", (0.06, 0.09, 0.13), 0.12, 0.10, 0.0),
    "tyre": ("M_Pmstx_Tyre", (0.018, 0.018, 0.020), 0.85, 0.0, 0.0),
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


class Names:
    """Invented theater names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self):
        self.pool = list(THEATER_NAMES)
        random.Random(OP.seed("pmstx-names")).shuffle(self.pool)
        self.rng = random.Random(OP.seed("pmstx-more-names"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"THE {self.rng.choice(NAME_STEMS).upper()} {self.rng.choice(NAME_TAILS).upper()}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free theater name")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pmstx_ actor to clean up next run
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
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


NO_SHADOW = ("bulb", "glow", "glass", "mirror")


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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")   # first: a failure below still leaves a pmstx_ actor
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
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
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light cap reached ({MAX_LIGHTS}): {label} is emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights
    above the frame) unless *c (a centre height). World pieces follow the frame yaw.
    Site frames run yaw 0 (lx = world +x/east, ly = +y/north, so the front faces +ly)."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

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

    def seg(self, label, mk, p0, p1, thick):
        """A square bar between two frame-local points (lx, ly, z). Positive pitch raises +x."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        z0, z1 = self.oz + p0[2], self.oz + p1[2]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or hl < 0.5:
            return
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, ln, thick, thick,
                   math.degrees(math.atan2(dy, dx)), math.degrees(math.atan2(dz, hl)), 0.0)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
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
        x, y = rel(lx, ly, k * 60.0, 30.0, 0.0)
        f.ell("pl_flower", rng.choice(("leaf2", "cream", "bulb_warm")), x, y, z0 + 66.0, 5.5, 5.5, 4.5)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass collar, a warm glowing head under a drip cap."""
    f.cyl("boll_base", "dark", lx, ly, z0 - 2.0, z0 + 3.0, 11.0)
    f.cyl("boll_base_ring", "brass", lx, ly, z0 + 3.0, z0 + 5.0, 9.0)
    f.cyl("boll_pole", "black", lx, ly, z0 + 4.0, z0 + 64.0, 5.0)
    f.cyl("boll_band", "brass", lx, ly, z0 + 60.0, z0 + 66.0, 6.2)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 65.0, z0 + 82.0, 4.6)
    f.cyl("boll_cap", "black", lx, ly, z0 + 81.0, z0 + 88.0, 6.6)
    f.cyl("boll_cap_top", "dark", lx, ly, z0 + 88.0, z0 + 90.0, 4.4)
    bump("bollards")


def bench(f, lx, ly, z0, yaw):
    """A slatted stone-and-black bench, facing the sub-frame's +lx."""
    bf = f.sub(lx, ly, yaw, z0)
    for i in range(5):                       # five stone seat slats, 9 cm wide with 1 cm joints
        bf.box("bench_seat", "pale", -20.0 + i * 10.0, 0.0, 42.0, 47.0, 9.0, 300.0)
    bf.box("bench_rail", "black", 0.0, 0.0, 38.0, 42.0, 46.0, 292.0)
    for i in range(4):                      # four back slats stepping back as they rise
        bf.box("bench_back", "black", -22.0 - i * 1.5, 0.0, 47.0 + i * 11.0, 56.0 + i * 11.0, 4.0, 300.0)
    bf.box("bench_top", "brass", -27.0, 0.0, 89.0, 96.0, 7.0, 304.0)
    for sy in (-125.0, 125.0):
        bf.box("bench_leg", "dark", 0.0, sy, 0.0, 38.0, 40.0, 8.0)
        bf.box("bench_leg_foot", "brass", 0.0, sy, 0.0, 3.0, 46.0, 12.0)
    bump("benches")


def standing_table(f, lx, ly, z0):
    """A round standing drinks table for the forecourt, with two stools facing it."""
    f.cyl("stand_top", "marble", lx, ly, z0 + 104.0, z0 + 109.0, 42.0)
    f.cyl("stand_rim", "brass", lx, ly, z0 + 102.0, z0 + 105.0, 43.0)
    f.cyl("stand_stem", "black", lx, ly, z0, z0 + 104.0, 4.0)
    f.cyl("stand_ring", "brass", lx, ly, z0 + 22.0, z0 + 25.0, 15.0)
    f.cyl("stand_foot", "black", lx, ly, z0, z0 + 4.0, 27.0)
    f.cyl("stand_candle", "cream", lx, ly, z0 + 109.0, z0 + 121.0, 3.2)
    f.ell("stand_flame", "bulb_warm", lx, ly, z0 + 124.0, 2.0, 2.0, 3.0)
    for sx, yaw in ((-100.0, 0.0), (100.0, 180.0)):
        sf = f.sub(lx + sx, ly, yaw, z0)
        sf.cyl("stand_stool_seat", "velvet_plum", 0.0, 0.0, 74.0, 82.0, 19.0)
        sf.cyl("stand_stool_rim", "brass", 0.0, 0.0, 72.0, 75.0, 20.0)
        sf.cyl("stand_stool_stem", "steel", 0.0, 0.0, 0.0, 74.0, 2.6)
        sf.cyl("stand_stool_ring", "brass", 0.0, 0.0, 24.0, 27.0, 14.0)
        sf.cyl("stand_stool_foot", "black", 0.0, 0.0, 0.0, 4.0, 17.0)
    bump("standing tables")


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
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "glow_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def string_pole(f, lx, ly, z0, h=430.0):
    """A black string-light pole with a steel collar and finial; wire top at z0+h."""
    f.cyl("fest_post", "black", lx, ly, z0, z0 + h, 3.5)
    f.cyl("fest_base", "black", lx, ly, z0, z0 + 5.0, 16.0)
    f.cyl("fest_collar", "steel", lx, ly, z0 + h, z0 + h + 8.0, 5.0)
    f.ell("fest_finial", "steel", lx, ly, z0 + h + 14.0, 4.0, 4.0, 6.0)
    bump("festoon posts")


def ring(f, label, mk, lx, ly, z0, z1, r, thick=3.0, n=16):
    """A closed ring of n short bars turned round (lx, ly), joints overlapped a hair."""
    chord = 2.0 * r * math.sin(math.pi / n) + 0.6
    for i in range(n):
        a = 360.0 * i / n
        px, py = rel(lx, ly, a + 180.0 / n, r, 0.0)
        f.box(label, mk, px, py, z0, z1, chord, thick, yaw=a + 90.0 + 180.0 / n)


def sconce(f, lx, ly, zc, face_yaw):
    """A brass wall sconce: plate, arm and a warm globe with a cap, facing face_yaw."""
    sf = f.sub(lx, ly, face_yaw)
    sf.box("sconce_plate", "brass", 0.0, 0.0, zc - 14.0, zc + 14.0, 2.0, 16.0)
    sf.rod("sconce_arm", "brass", 6.0, 0.0, zc, 12.0, 1.2, pitch=90.0)
    sf.ell("sconce_globe", "bulb_warm", 15.0, 0.0, zc, 7.0, 7.0, 9.0)
    sf.cyl("sconce_cap", "brass", 15.0, 0.0, zc + 8.0, zc + 11.0, 3.0)
    bump("sconces")


def framed_poster(f, lx, ly, zc, w, h, face_yaw, face_mk="velvet_navy"):
    """A framed show poster on a wall: dark back, art face with a gold moon, brass frame."""
    pf = f.sub(lx, ly, face_yaw)
    pf.box("post_back", "black", 0.0, 0.0, zc - h / 2.0, zc + h / 2.0, 3.0, w)
    pf.box("post_face", face_mk, 2.0, 0.0, zc - h / 2.0 + 5.0, zc + h / 2.0 - 5.0, 1.0, w - 10.0)
    pf.ell("post_moon", "glow_amber", 3.5, -w * 0.18, zc + h * 0.16, 2.0, 16.0, 16.0)
    pf.boxc("post_card", "cream", 3.5, w * 0.16, zc - h * 0.14, 1.5, 26.0, 34.0)
    for sy in (-1.0, 1.0):
        pf.box("post_frame_v", "brass", 2.5, sy * (w / 2.0 - 1.5), zc - h / 2.0, zc + h / 2.0, 2.5, 3.0)
    for sz in (-1.0, 1.0):
        pf.box("post_frame_h", "brass", 2.5, 0.0, zc + sz * (h / 2.0 - 1.5) - 1.5,
               zc + sz * (h / 2.0 - 1.5) + 1.5, 2.5, w)
    bump("posters")


def seat(f, lx, ly, z0):
    """One velvet theater seat facing -ly (toward the stage): pedestal, cushion,
    backrest with a dark shell proud behind it, and armrests at both sides."""
    f.box("seat_ped", "dark", lx, ly + 4.0, z0, z0 + 40.0, 10.0, 34.0)
    f.box("seat_foot", "black", lx, ly + 4.0, z0, z0 + 4.0, 30.0, 44.0)
    f.box("seat_shell", "dark", lx, ly - 2.0, z0 + 36.0, z0 + 44.0, 54.0, 48.0)
    f.boxc("seat_cushion", "velvet_red", lx, ly - 2.0, z0 + 49.0, 52.0, 46.0, 10.0)
    f.box("seat_back", "velvet_red", lx, ly + 24.0, z0 + 42.0, z0 + 98.0, 52.0, 10.0)
    f.box("seat_back_shell", "dark", lx, ly + 30.5, z0 + 42.0, z0 + 98.0, 54.0, 3.0)
    f.boxc("seat_back_top", "velvet_plum", lx, ly + 26.0, z0 + 92.0, 52.0, 12.0, 12.0)
    for sx in (-29.0, 29.0):
        f.box("seat_arm", "dark", lx + sx, ly, z0 + 58.0, z0 + 66.0, 6.0, 46.0)
        f.box("seat_arm_post", "black", lx + sx, ly - 16.0, z0 + 44.0, z0 + 58.0, 5.0, 5.0)
    bump("seats")


def parked_car(f, lx, ly, z0, yaw, body_mk):
    """A parked luxury sedan on the drop-off (z0 is the drive top): a box-built body
    with a raked glasshouse, pillars, mirrors, bumpers, grille and lit lamps."""
    cf = f.sub(lx, ly, yaw, z0)
    L, W = 470.0, 190.0
    cf.box("car_sill", "black", 0.0, 0.0, 26.0, 42.0, L - 34.0, W + 2.0)
    cf.box("car_body", body_mk, 0.0, 0.0, 40.0, 82.0, L, W)
    cf.box("car_shoulder", body_mk, -6.0, 0.0, 82.0, 93.0, L - 66.0, W - 10.0)
    cf.box("car_hood", body_mk, 137.0, 0.0, 82.0, 89.0, 196.0, W - 18.0)
    cf.box("car_boot", body_mk, -137.0, 0.0, 82.0, 91.0, 196.0, W - 16.0)
    # raked glasshouse: three shrinking layers read as raked screens from any angle
    cf.box("car_cabin_lo", "car_glass", -20.0, 0.0, 93.0, 111.0, 246.0, W - 30.0)
    cf.box("car_cabin_mid", "car_glass", -23.0, 0.0, 111.0, 127.0, 222.0, W - 42.0)
    cf.box("car_cabin_hi", "car_glass", -27.0, 0.0, 127.0, 139.0, 188.0, W - 56.0)
    cf.box("car_roof", body_mk, -30.0, 0.0, 139.0, 145.0, 168.0, W - 62.0)
    for sy in (-1.0, 1.0):
        cf.box("car_pillar_a", "black", 99.0, sy * (W / 2.0 - 18.0), 93.0, 139.0, 7.0, 7.0)
        cf.box("car_pillar_c", "black", -138.0, sy * (W / 2.0 - 18.0), 93.0, 139.0, 7.0, 7.0)
        cf.box("car_pillar_b", "black", -20.0, sy * (W / 2.0 - 20.0), 93.0, 139.0, 6.0, 6.0)
        cf.box("car_mirror", body_mk, 92.0, sy * (W / 2.0 + 7.0), 96.0, 104.0, 14.0, 18.0)
        cf.box("car_handle", "brass", -34.0, sy * (W / 2.0 + 1.8), 78.0, 81.0, 22.0, 3.0)
    cf.box("car_bumper_f", "dark", L / 2.0 - 4.0, 0.0, 30.0, 46.0, 12.0, W - 4.0)
    cf.box("car_bumper_r", "dark", -L / 2.0 + 4.0, 0.0, 30.0, 46.0, 12.0, W - 4.0)
    cf.box("car_grille", "black", L / 2.0 + 2.0, 0.0, 50.0, 68.0, 4.0, 92.0)
    for i in range(3):
        cf.box("car_grille_slat", "steel", L / 2.0 + 4.2, 0.0, 54.0 + i * 5.0, 56.0 + i * 5.0, 1.0, 88.0)
    cf.box("car_plate", "cream", -L / 2.0 - 1.0, 0.0, 48.0, 60.0, 2.0, 40.0)
    for sx in (-150.0, 150.0):
        for sy in (-1.0, 1.0):
            cf.rod("car_tyre", "tyre", sx, sy * (W / 2.0 - 10.0), 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_hub", "steel", sx, sy * (W / 2.0 + 3.0), 36.0, 8.0, 17.0, roll=90.0)
            cf.rod("car_hub_cap", "brass", sx, sy * (W / 2.0 + 7.5), 36.0, 2.0, 6.0, roll=90.0)
    for sy in (-1.0, 1.0):
        cf.ell("car_head", "glow_warm", L / 2.0 + 5.0, sy * 60.0, 62.0, 8.0, 18.0, 9.0)
        cf.box("car_head_ring", "steel", L / 2.0 + 2.0, sy * 60.0, 54.0, 70.0, 3.0, 38.0)
        cf.box("car_tail_l", "glow_amber", -L / 2.0 - 1.5, sy * 60.0, 60.0, 72.0, 2.0, 38.0)
    bump("parked cars")


def pad(b, cx, cy, mn, gz):
    """The theater's ground: a stone plinth stepping into the slope, a grass ring,
    and the paved pad with an asphalt drop-off along the front. Returns the pad top
    the theater stands on (gz + 18)."""
    pz = gz + 18.0
    f = Frame(b, cx, cy, pz, 0.0)
    f.box("plinth", "stone_dark", 0.0, 0.0, mn - 120.0 - pz, -16.0, 2 * APX, 2 * APY)
    f.box("grass_soil", "soil", 0.0, 0.0, -16.0, -2.0, 2 * APX, 2 * APY)
    # grass ring round the pave, its top 0.5 cm below the pad top (never coplanar)
    for sy in (-1.0, 1.0):
        f.box("grass_ring", "grass", 0.0, sy * (APY - 150.0), -2.0, -0.5, 2 * APX, 300.0)
    for sx in (-1.0, 1.0):
        f.box("grass_ring", "grass", sx * (APX - 150.0), 0.0, -2.0, -0.5, 300.0, 2 * APY - 600.0)
    f.box("pad_pave", "pave", 0.0, 0.0, -2.0, 0.0, SITE_W, SITE_D)
    # a 30 cm paver band along the pad's north, east and west edges (the drive covers the south)
    f.box("pad_band", "band", 0.0, SITE_D / 2.0 - 15.0, 0.0, 0.6, SITE_W - 60.0, 30.0)
    for sx in (-1.0, 1.0):
        f.box("pad_band", "band", sx * (SITE_W / 2.0 - 15.0), 0.0, 0.0, 0.6, 30.0, SITE_D)
    # asphalt drop-off along the front (south edge of the pad in frame terms: +ly),
    # its top 0.8 cm over the pave, with a kerb strip butting its inner edge
    f.box("drive_asphalt", "asphalt", 0.0, 1500.0, 0.0, 0.8, SITE_W, 400.0)
    f.box("drive_kerb", "kerb", 0.0, 1292.0, 0.0, 4.0, SITE_W, 16.0)
    # a pale stop line across the drop-off at the carpet crossing
    f.box("drive_line", "cream", 0.0, 1420.0, 0.8, 1.4, 340.0, 14.0)
    return pz


# ------------------------------------------------------------------ the hall shell
def build_shell(f):
    """Walls, glass front, doors, roof and interior lining. The hall spans lx +-1300,
    ly -1125 (back) .. +525 (front), walls to z 620; the front faces +ly."""
    # floor slab (top +5) and a carpet runner down the centre aisle
    f.box("hall_floor", "pale", 0.0, -300.0, -6.0, 5.0, 2720.0, 1770.0)
    f.box("aisle_runner", "carpet", 0.0, -100.0, 5.0, 6.5, 300.0, 1400.0)
    # end and back walls (stone), front piers and header
    f.box("wall_west", "stone", -1285.0, -300.0, 0.0, 620.0, 30.0, 1650.0)
    f.box("wall_east", "stone", 1285.0, -300.0, 0.0, 620.0, 30.0, 1650.0)
    f.box("wall_back", "stone", 0.0, -1110.0, 0.0, 620.0, 2540.0, 30.0)
    f.box("pier_west", "stone", -1175.0, 510.0, 0.0, 620.0, 250.0, 30.0)
    f.box("pier_east", "stone", 1175.0, 510.0, 0.0, 620.0, 250.0, 30.0)
    f.box("front_header", "stone", 0.0, 510.0, 475.0, 620.0, 2600.0, 30.0)
    # dark stone base band, brass string course and pale cornice, proud of every face
    for sx in (-1.0, 1.0):
        f.boxc("base_band", "stone_dark", sx * 1302.0, -300.0, 45.0, 4.0, 1650.0, 90.0)
        f.boxc("string_course", "brass", sx * 1302.0, -300.0, 605.0, 4.0, 1650.0, 14.0)
        f.boxc("cornice", "pale", sx * 1304.0, -300.0, 631.0, 8.0, 1680.0, 22.0)
    f.boxc("base_band_back", "stone_dark", 0.0, -1127.0, 45.0, 2600.0, 4.0, 90.0)
    f.boxc("string_course_back", "brass", 0.0, -1127.0, 605.0, 2600.0, 4.0, 14.0)
    f.boxc("cornice_back", "pale", 0.0, -1129.0, 631.0, 2640.0, 8.0, 22.0)
    f.boxc("base_band_front", "stone_dark", -1175.0, 527.0, 45.0, 250.0, 4.0, 90.0)
    f.boxc("base_band_front", "stone_dark", 1175.0, 527.0, 45.0, 250.0, 4.0, 90.0)
    f.boxc("string_course_front", "brass", 0.0, 527.0, 605.0, 2600.0, 4.0, 14.0)
    f.boxc("cornice_front", "pale", 0.0, 529.0, 631.0, 2640.0, 8.0, 22.0)
    # full-height glass front (proud 2 cm of the pier faces), sill and slim mullions
    f.boxc("front_glass", "glass_lit", 0.0, 525.0, 245.0, 2100.0, 4.0, 460.0)
    f.box("front_sill", "stone_dark", 0.0, 525.0, 0.0, 15.0, 2110.0, 16.0)
    for lx in (-1050.0, -750.0, -450.0, -150.0, 150.0, 450.0, 750.0, 1050.0):
        f.box("front_mullion", "black", lx, 525.0, 15.0, 475.0, 10.0, 10.0)
    # double doors in the glass, proud of it, with brass pulls and a header strip
    for sgn in (-1.0, 1.0):
        f.box("door_leaf", "dark", sgn * 61.0, 529.0, 5.0, 232.0, 110.0, 6.0)
        f.boxc("door_glass", "glass_lit", sgn * 61.0, 533.0, 130.0, 84.0, 3.0, 140.0)
        f.cyl("door_pull", "brass", sgn * 12.0, 535.0, 95.0, 135.0, 1.5)
    f.boxc("door_header", "brass", 0.0, 530.0, 236.0, 250.0, 6.0, 8.0)
    # applied warm windows on the end and back walls: pale surround, lit glass proud of it
    for sx in (-1.0, 1.0):
        for wy in (-800.0, -300.0, 200.0):
            f.boxc("win_surround", "pale", sx * 1301.5, wy, 300.0, 3.0, 170.0, 290.0)
            f.boxc("win_glass", "glass_lit", sx * 1304.0, wy, 300.0, 2.0, 140.0, 240.0)
            f.boxc("win_sill", "stone_dark", sx * 1303.0, wy, 148.0, 6.0, 180.0, 10.0)
    for wx in (-600.0, 600.0):
        f.boxc("win_surround_b", "pale", wx, -1126.5, 300.0, 170.0, 3.0, 290.0)
        f.boxc("win_glass_b", "glass_lit", wx, -1129.0, 300.0, 140.0, 2.0, 240.0)
    # velvet wall liners inside the end walls, with a brass rail, posters and sconces
    for sx in (-1.0, 1.0):
        f.boxc("wall_liner", "velvet_plum", sx * 1268.0, -300.0, 245.0, 4.0, 1400.0, 310.0)
        f.boxc("liner_rail", "brass", sx * 1265.0, -300.0, 404.0, 3.0, 1400.0, 8.0)
        face = 0.0 if sx < 0 else 180.0
        for py in (-720.0, -160.0, 300.0):
            framed_poster(f, sx * 1264.0, py, 250.0, 180.0, 230.0, face)
        for sy in (-920.0, -440.0, 40.0):
            sconce(f, sx * 1264.0, sy, 300.0, face)
    # ceiling panel, warm cove strips round its edge and downlight discs
    f.box("ceiling", "dark", 0.0, -300.0, 545.0, 560.0, 2540.0, 1620.0)
    for sx in (-1.0, 1.0):
        f.boxc("cove_strip", "glow_warm", sx * 1260.0, -300.0, 541.5, 6.0, 1620.0, 7.0)
    f.boxc("cove_strip_b", "glow_warm", 0.0, -1102.0, 541.5, 2540.0, 6.0, 7.0)
    f.boxc("cove_strip_f", "glow_warm", 0.0, 502.0, 541.5, 2540.0, 6.0, 7.0)
    for lx in (-800.0, 0.0, 800.0):
        for ly in (-800.0, -300.0, 200.0):
            f.cyl("downlight", "bulb_warm", lx, ly, 540.0, 546.0, 6.0)
    # roof slab, parapet with pale coping, a lit edge strip, plant, vent and hatch
    f.box("roof_slab", "dark", 0.0, -300.0, 620.0, 685.0, 2640.0, 1690.0)
    for sy in (-1.0, 1.0):
        f.boxc("parapet", "stone", 0.0, -300.0 + sy * 825.0, 715.0, 2640.0, 24.0, 60.0)
        f.boxc("coping", "pale", 0.0, -300.0 + sy * 825.0, 750.0, 2652.0, 32.0, 10.0)
    for sx in (-1.0, 1.0):
        f.boxc("parapet", "stone", sx * 1308.0, -300.0, 715.0, 24.0, 1690.0, 60.0)
        f.boxc("coping", "pale", sx * 1308.0, -300.0, 750.0, 32.0, 1702.0, 10.0)
    f.boxc("roof_glow_edge", "glow_warm", 0.0, 532.0, 688.5, 2640.0, 10.0, 7.0)
    for sx in (-1.0, 1.0):
        f.boxc("roof_glow_edge", "glow_warm", sx * 1312.0, -300.0, 688.5, 10.0, 1690.0, 7.0)
    # louvred HVAC plant on the back-left of the roof
    f.box("hvac_body", "dark", -800.0, -800.0, 685.0, 755.0, 320.0, 230.0)
    f.boxc("hvac_top", "steel", -800.0, -800.0, 763.0, 340.0, 250.0, 16.0)
    for i in range(4):
        f.boxc("hvac_slat", "steel", -800.0, -678.0, 700.0 + i * 15.0, 290.0, 4.0, 12.0, pitch=30.0)
    # vent stack and roof hatch
    f.cyl("vent_stack", "dark", 700.0, -850.0, 685.0, 790.0, 22.0)
    f.cyl("vent_cap", "steel", 700.0, -850.0, 790.0, 802.0, 31.0)
    f.box("roof_hatch", "stone_dark", 600.0, 200.0, 685.0, 702.0, 210.0, 170.0)
    f.rod("hatch_handle", "steel", 600.0, 200.0, 708.0, 70.0, 2.0, pitch=90.0)
    bump("halls")


# ------------------------------------------------------------------ marquee
def build_marquee(f, name, act):
    """The projecting marquee over the doors: canopy with a lit soffit and bulb
    rows, a tall fascia carrying the name and tonight's act in lit letters with a
    bulb border, tie rods, and a perpendicular MAGIC blade sign."""
    # canopy slab and its cream soffit inset (butted under the slab)
    f.box("marq_canopy", "dark", 0.0, 715.0, 305.0, 335.0, 1500.0, 380.0)
    f.box("marq_soffit", "cream", 0.0, 715.0, 300.0, 305.0, 1400.0, 320.0)
    # soffit bulbs: front row, two side rows and three centre rows
    for lx in range(-660, 661, 120):
        f.ell("marq_soffit_bulb", "bulb_warm", float(lx), 880.0, 296.0, 4.5, 4.5, 5.0)
    for sx in (-1.0, 1.0):
        for ly in range(560, 881, 110):
            f.ell("marq_soffit_bulb", "bulb_warm", sx * 710.0, float(ly), 296.0, 4.5, 4.5, 5.0)
    for lx in (-350.0, 0.0, 350.0):
        for ly in range(620, 881, 130):
            f.ell("marq_soffit_bulb", "bulb_warm", lx, float(ly), 296.0, 4.5, 4.5, 5.0)
    # fascia: front panel, side cheeks, brass cap and bottom edge
    f.boxc("marq_fascia", "sign_back", 0.0, 905.0, 475.0, 1500.0, 8.0, 280.0)
    for sx in (-1.0, 1.0):
        f.boxc("marq_cheek", "sign_back", sx * 750.0, 715.0, 475.0, 8.0, 380.0, 280.0)
    f.boxc("marq_cap", "brass", 0.0, 905.0, 620.0, 1520.0, 16.0, 10.0)
    f.boxc("marq_edge", "brass", 0.0, 905.0, 340.0, 1520.0, 16.0, 10.0)
    # lit letters on the fascia front (face at ly 909): name over tonight's act
    f.text("marq_name", name, 0.0, 912.0, 505.0, 54.0, (255, 232, 190), yaw=90.0)
    f.text("marq_act", act, 0.0, 912.0, 405.0, 30.0, (255, 205, 150), yaw=90.0)
    # bulb border round the fascia front
    for lx in range(-690, 691, 115):
        f.ell("marq_border_bulb", "bulb_warm", float(lx), 912.0, 598.0, 4.0, 4.0, 5.0)
        f.ell("marq_border_bulb", "bulb_warm", float(lx), 912.0, 352.0, 4.0, 4.0, 5.0)
    for sx in (-1.0, 1.0):
        for z in range(410, 581, 85):
            f.ell("marq_border_bulb", "bulb_warm", sx * 720.0, 912.0, float(z), 4.0, 4.0, 5.0)
    # steel tie rods from the fascia top corners back to the facade string course
    for sx in (-1.0, 1.0):
        f.boxc("marq_anchor", "brass", sx * 700.0, 528.0, 605.0, 30.0, 6.0, 30.0)
        f.seg("marq_tie", "steel", (sx * 700.0, 900.0, 600.0), (sx * 700.0, 535.0, 605.0), 2.5)
    # perpendicular blade sign at the east end: MAGIC facing east, bulb columns
    f.boxc("blade_panel", "sign_back", 790.0, 1010.0, 490.0, 6.0, 300.0, 220.0)
    f.boxc("blade_edge_t", "brass", 790.0, 1010.0, 604.0, 10.0, 310.0, 8.0)
    f.boxc("blade_edge_b", "brass", 790.0, 1010.0, 376.0, 10.0, 310.0, 8.0)
    f.text("blade_name", "MAGIC", 796.0, 1010.0, 490.0, 54.0, (255, 232, 190), yaw=0.0)
    for z in range(405, 586, 45):
        f.ell("blade_bulb", "bulb_warm", 795.0, 1010.0, float(z), 4.0, 4.0, 5.0)
        f.ell("blade_bulb", "bulb_warm", 785.0, 1010.0, float(z), 4.0, 4.0, 5.0)
    for z in (560.0, 430.0):
        f.rod("blade_arm", "steel", 770.0, 880.0, z, 44.0, 2.2, pitch=90.0)
    f.seg("blade_brace", "steel", (788.0, 1140.0, 595.0), (754.0, 640.0, 475.0), 2.2)
    f.light("marquee_light", 0.0, 800.0, 330.0, 1200.0, 2200.0, (255, 205, 150))
    bump("marquees")


# ------------------------------------------------------------------ stage and seats
def build_stage(f, rng):
    """The raised stage with pleated velvet curtains, footlights and illusion
    props, the raked seat tiers, the chandelier and the auditorium light."""
    ST = 95.0   # stage top
    f.box("stage_platform", "stone_dark", 0.0, -875.0, 5.0, ST, 2200.0, 500.0)
    f.boxc("stage_nosing", "pale", 0.0, -622.0, 94.0, 2200.0, 6.0, 8.0)
    f.boxc("stage_inlay", "brass", 0.0, -760.0, ST + 0.8, 2100.0, 6.0, 1.6)
    # pleated velvet curtain: alternating crimson and plum panels with a slight
    # depth jitter, hung from the pelmet (bottom at 440) to the stage top
    for i in range(19):
        lx = -1035.0 + i * 115.0
        mk = "velvet_red" if i % 2 == 0 else "velvet_plum"
        f.box("curtain_panel", mk, lx, -1095.0 + rng.uniform(-2.0, 2.0), ST, 440.0, 112.0, 12.0)
    # pelmet valance with a gold trim strip and a bulb row along its front foot
    f.box("pelmet", "velvet_navy", 0.0, -1085.0, 440.0, 520.0, 2300.0, 30.0)
    f.boxc("pelmet_trim", "brass", 0.0, -1067.0, 445.0, 2300.0, 3.0, 10.0)
    for lx in range(-1092, 1093, 115):
        f.ell("pelmet_bulb", "bulb_warm", float(lx), -1067.0, 436.0, 4.0, 4.0, 5.0)
    # angled curtain legs framing the stage mouth, clear of the front seat row
    f.box("curtain_leg", "velvet_red", 1030.0, -830.0, ST, 440.0, 330.0, 12.0, yaw=32.0)
    f.box("curtain_leg", "velvet_red", -1030.0, -830.0, ST, 440.0, 330.0, 12.0, yaw=-32.0)
    # footlights along the stage front edge
    for lx in range(-990, 991, 220):
        f.cyl("foot_base", "black", float(lx), -640.0, ST, ST + 6.0, 5.0)
        f.ell("foot_bulb", "bulb_warm", float(lx), -640.0, ST + 10.0, 4.0, 4.0, 5.0)
    # centre prop: the magician's table with a top hat, wand and a fan of cards
    f.cyl("prop_table_base", "dark", 0.0, -860.0, ST, ST + 6.0, 26.0)
    f.cyl("prop_table_stem", "black", 0.0, -860.0, ST + 6.0, ST + 73.0, 4.5)
    f.cyl("prop_table_rim", "brass", 0.0, -860.0, ST + 70.0, ST + 74.0, 57.0)
    f.cyl("prop_table_top", "marble", 0.0, -860.0, ST + 73.0, ST + 81.0, 56.0)
    f.cyl("hat_brim", "black", -18.0, -868.0, ST + 81.0, ST + 84.5, 24.0)
    f.cyl("hat_crown", "black", -18.0, -868.0, ST + 84.5, ST + 107.0, 15.0)
    f.cyl("hat_band", "velvet_red", -18.0, -868.0, ST + 84.5, ST + 93.0, 15.6)
    f.rod("wand", "cream", 14.0, -845.0, ST + 86.0, 48.0, 1.3, pitch=80.0)
    f.rod("wand_tip", "brass", 31.0, -845.0, ST + 90.0, 8.0, 2.0, pitch=80.0)
    for i in range(5):
        f.boxc("card_fan", "cream", 32.0, -882.0, ST + 92.0, 16.0, 1.2, 22.0, yaw=-40.0 + i * 20.0)
    # left prop: the sawing cabinet on a plinth, glowing porthole on its front
    f.box("cab_plinth", "stone_dark", -720.0, -860.0, ST, ST + 13.0, 220.0, 115.0)
    f.box("cab_body", "velvet_plum", -720.0, -860.0, ST + 13.0, ST + 93.0, 200.0, 95.0)
    f.boxc("cab_top", "velvet_plum", -720.0, -870.0, ST + 118.0, 150.0, 70.0, 50.0)
    for sx in (-1.0, 1.0):
        f.boxc("cab_corner", "brass", -720.0 + sx * 97.0, -814.0, ST + 53.0, 4.0, 4.0, 80.0)
    f.rod("cab_port_rim", "brass", -720.0, -811.0, ST + 60.0, 3.0, 27.0, roll=90.0)
    f.rod("cab_port", "glow_amber", -720.0, -810.0, ST + 60.0, 5.0, 24.0, roll=90.0)
    # right prop: a crystal ball on a tripod stand
    f.cyl("ball_base", "dark", 720.0, -860.0, ST, ST + 5.0, 30.0)
    f.cyl("ball_ped", "black", 720.0, -860.0, ST, ST + 55.0, 6.0)
    for a in (90.0, 210.0, 330.0):
        dx, dy = rel(0.0, 0.0, a, 38.0, 0.0)
        f.seg("ball_leg", "steel", (720.0, -860.0, ST + 35.0), (720.0 + dx, -860.0 + dy, ST + 2.0), 4.0)
    f.cyl("ball_collar", "brass", 720.0, -860.0, ST + 55.0, ST + 63.0, 20.0)
    f.ell("crystal_ball", "glass_cool", 720.0, -860.0, ST + 87.0, 26.0, 26.0, 26.0)
    # a brass hoop floating over the table, a small glow orb at its heart
    ring(f, "float_hoop", "brass", 0.0, -860.0, ST + 200.0, ST + 206.0, 48.0, 3.0, 16)
    f.ell("float_orb", "glow_amber", 0.0, -860.0, ST + 203.0, 7.0, 7.0, 7.0)
    bump("stage props", 4)
    # raked seat tiers: platforms stepping up away from the stage, glow nosings
    for (ly_c, top) in ((-110.0, 52.0), (160.0, 99.0)):
        f.box("tier_platform", "stone_dark", 0.0, ly_c, 2.0, top, 1600.0, 270.0)
        f.boxc("tier_nosing", "glow_warm", 0.0, ly_c - 137.0, top - 6.0, 1600.0, 4.0, 8.0)
    for (ly_c, z0) in ((-380.0, 5.0), (-110.0, 52.0), (160.0, 99.0)):
        for sgn in (-1.0, 1.0):
            for i in range(8):
                seat(f, sgn * (715.0 - i * 70.0), ly_c, z0)
    # ring chandelier over the auditorium, hung on three chains from the ceiling
    f.cyl("chand_canopy", "brass", 0.0, -150.0, 540.0, 545.0, 9.0)
    f.cyl("chand_stem", "brass", 0.0, -150.0, 436.0, 540.0, 1.4)
    ring(f, "chand_ring", "brass", 0.0, -150.0, 430.0, 436.0, 130.0, 3.0, 16)
    for i in range(16):
        px, py = rel(0.0, -150.0, 22.5 * i, 130.0, 0.0)
        f.cyl("chand_cup", "brass", px, py, 427.0, 430.0, 3.0)
        f.ell("chand_bulb", "bulb_warm", px, py, 422.0, 3.0, 3.0, 5.0)
    for a in (30.0, 150.0, 270.0):
        px, py = rel(0.0, -150.0, a, 130.0, 0.0)
        f.seg("chand_chain", "brass", (px, py, 436.0), (0.0, -150.0, 538.0), 1.0)
    f.light("stage_light", 0.0, -780.0, 380.0, 900.0, 2000.0, (255, 226, 190))
    f.light("auditorium_light", 0.0, -150.0, 420.0, 700.0, 1800.0, (255, 205, 150))
    bump("stages")


# ------------------------------------------------------------------ lobby cocktail bar
def build_lobby(f, rng):
    """The lobby cocktail bar along the west wall, the box office, host stand
    and coat rail, all seen through the glass front."""
    # counter: stone body, marble top proud all round, steel reveal, brass foot rail
    f.boxc("bar_body", "stone", -1140.0, 190.0, 57.5, 70.0, 480.0, 105.0)
    f.boxc("bar_top", "marble", -1140.0, 190.0, 114.0, 90.0, 520.0, 8.0)
    f.boxc("bar_reveal", "steel", -1102.0, 190.0, 60.0, 3.0, 460.0, 80.0)
    f.rod("bar_foot_rail", "brass", -1075.0, 190.0, 35.0, 440.0, 2.2, roll=90.0)
    for ly in (-30.0, 190.0, 410.0):
        f.rod("bar_rail_arm", "steel", -1090.0, ly, 35.0, 35.0, 1.8, pitch=90.0)
    # back bar against the wall: body, marble top, mirror, two shelves and bottles
    f.boxc("backbar_body", "dark", -1255.0, 190.0, 52.5, 35.0, 520.0, 95.0)
    f.boxc("backbar_top", "marble", -1255.0, 190.0, 103.5, 45.0, 540.0, 7.0)
    f.boxc("backbar_mirror", "mirror", -1268.0, 190.0, 185.0, 3.0, 500.0, 130.0)
    bottle_mks = ("glass_cool", "glow_amber", "velvet_navy")
    for (sh_z, base_z) in ((173.0, 176.0), (218.0, 221.0)):
        f.boxc("backbar_shelf", "marble", -1248.0, 190.0, sh_z, 28.0, 480.0, 6.0)
        for i, ly in enumerate(range(-30, 411, 55)):
            mk = bottle_mks[(i + (0 if base_z < 200.0 else 1)) % 3]
            f.cyl("backbar_bottle", mk, -1248.0, float(ly), base_z, base_z + 16.0, 4.5)
    for i, ly in enumerate(range(-40, 421, 58)):
        f.cyl("backbar_bottle", bottle_mks[i % 3], -1255.0, float(ly), 107.0, 123.0, 4.5)
    # three globe pendants over the counter
    for ly in (10.0, 190.0, 370.0):
        f.cyl("pend_rod", "steel", -1140.0, ly, 118.0, 300.0, 1.2)
        f.ell("pend_globe", "bulb_warm", -1140.0, ly, 292.0, 11.0, 11.0, 14.0)
        f.cyl("pend_cap", "brass", -1140.0, ly, 302.0, 306.0, 4.0)
    # five velvet stools facing the counter (+lx), in front of the foot rail
    for ly in (-10.0, 90.0, 190.0, 290.0, 390.0):
        f.cyl("stool_foot", "black", -1005.0, ly, 5.0, 9.0, 17.0)
        f.cyl("stool_stem", "steel", -1005.0, ly, 5.0, 79.0, 2.6)
        f.cyl("stool_ring", "brass", -1005.0, ly, 29.0, 32.0, 14.0)
        f.cyl("stool_rim", "brass", -1005.0, ly, 76.0, 80.0, 20.0)
        f.cyl("stool_seat", "velvet_plum", -1005.0, ly, 79.0, 87.0, 19.0)
    # hanging menu board over the counter front, lit letters facing the lobby
    f.boxc("bar_menu", "sign_back", -1040.0, 190.0, 255.0, 4.0, 300.0, 90.0)
    for ly in (90.0, 290.0):
        f.cyl("bar_menu_hanger", "steel", -1040.0, ly, 300.0, 330.0, 1.2)
    f.text("bar_menu1", "COCKTAILS", -1036.0, 190.0, 268.0, 24.0, (255, 226, 180), yaw=0.0)
    f.text("bar_menu2", "APERITIFS  TONICS", -1036.0, 190.0, 238.0, 13.0, (255, 226, 180), yaw=0.0)
    f.light("bar_light", -1080.0, 190.0, 250.0, 500.0, 1500.0, (255, 205, 150))
    bump("lobby bars")
    # box office at the front-right: pale desk, dark top, glass screen, TICKETS sign
    f.boxc("box_body", "pale", 1080.0, 330.0, 55.0, 180.0, 320.0, 100.0)
    f.boxc("box_top", "dark", 1080.0, 330.0, 108.5, 200.0, 340.0, 7.0)
    f.boxc("box_screen", "glass_lit", 985.0, 330.0, 151.0, 4.0, 280.0, 78.0)
    for ly in (210.0, 450.0):
        f.cyl("box_screen_post", "steel", 985.0, ly, 112.0, 190.0, 2.5)
    f.text("box_sign", "TICKETS", 978.0, 330.0, 151.0, 22.0, (255, 226, 180), yaw=180.0)
    # host stand by the doors and a coat rail along the east wall
    f.boxc("host_stand", "dark", -300.0, 380.0, 55.0, 36.0, 36.0, 100.0)
    f.boxc("host_top", "marble", -300.0, 380.0, 112.0, 54.0, 42.0, 4.0, pitch=-18.0)
    for ly in (-80.0, 30.0, 140.0):
        f.cyl("coat_post", "steel", 1180.0, ly, 5.0, 180.0, 2.5)
        f.cyl("coat_base", "black", 1180.0, ly, 5.0, 9.0, 14.0)
    f.rod("coat_bar", "steel", 1180.0, 30.0, 175.0, 220.0, 2.0, roll=90.0)
    for ly in (-40.0, 20.0, 80.0, 130.0):
        f.boxc("coat", "velvet_navy", 1180.0, float(ly), 132.0, 18.0, 30.0, 86.0)
    bump("box offices")


# ------------------------------------------------------------------ forecourt
def build_forecourt(f, name, rng):
    """Red carpet and rope queue, poster cases, planters, standing tables,
    benches, bollards, festoon lights, the drop-off cars and the pylon sign."""
    # red carpet from the doors to the drop-off, brass-edged, proud of the pave
    f.box("carpet", "carpet", 0.0, 912.0, 0.0, 1.6, 300.0, 775.0)
    for sx in (-1.0, 1.0):
        f.boxc("carpet_edge", "brass", sx * 152.0, 912.0, 1.0, 4.0, 775.0, 2.0)
    # brass stanchions with a sagging velvet rope along both carpet sides
    for sx in (-1.0, 1.0):
        tops = []
        for ly in (650.0, 900.0, 1150.0):
            f.cyl("stanch_base", "brass", sx * 210.0, ly, 0.0, 3.0, 11.0)
            f.cyl("stanch_pole", "steel", sx * 210.0, ly, 3.0, 88.0, 2.2)
            f.ell("stanch_ball", "brass", sx * 210.0, ly, 92.0, 5.0, 5.0, 5.0)
            tops.append((sx * 210.0, ly, 88.0))
        for a, c in zip(tops, tops[1:]):
            mid = ((a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, 66.0)
            f.seg("queue_rope", "velvet_red", a, mid, 3.0)
            f.seg("queue_rope", "velvet_red", mid, c, 3.0)
    # poster cases on the front piers, facing the street (+ly)
    for sx in (-1.0, 1.0):
        framed_poster(f, sx * 1175.0, 527.0, 235.0, 180.0, 230.0, 90.0)
    # planters flanking the doors under the marquee, and two at the forecourt sides
    for lx, ly in ((-550.0, 700.0), (550.0, 700.0), (-1850.0, 950.0), (1850.0, 950.0)):
        planter(f, rng, lx, ly, 0.0)
    # standing tables, benches facing in, and a bin beside the carpet
    standing_table(f, -1250.0, 1050.0, 0.0)
    standing_table(f, 1250.0, 1050.0, 0.0)
    bench(f, -1700.0, 300.0, 0.0, 0.0)
    bench(f, 1700.0, 300.0, 0.0, 180.0)
    f.cyl("bin_body", "dark", 380.0, 620.0, 0.0, 84.0, 26.0)
    f.cyl("bin_rim", "steel", 380.0, 620.0, 80.0, 86.0, 27.5)
    f.cyl("bin_lid", "black", 380.0, 620.0, 84.0, 96.0, 30.0)
    bump("bins")
    # bollards along the front edge of the pad, leaving the carpet crossing open;
    # they stand on the asphalt (top +0.8)
    for lx in (-2160.0, -1680.0, -1200.0, -720.0, 720.0, 1200.0, 1680.0, 2160.0):
        bollard(f, lx, 1620.0, 0.8)
    # two parked cars on the drop-off, clear of the carpet and the pylon island
    parked_car(f, -1400.0, 1500.0, 0.8, 0.0, "car_black")
    parked_car(f, 900.0, 1500.0, 0.8, 180.0, "car_silver")
    # festoon poles at the pad corners: a wire rectangle round the forecourt plus
    # two spans landing on the marquee top corners (all clear of the hall)
    tops = {}
    for (lx, ly, z0) in ((-2250.0, 1500.0, 0.8), (2250.0, 1500.0, 0.8),
                         (-2250.0, -1500.0, 0.0), (2250.0, -1500.0, 0.0)):
        string_pole(f, lx, ly, z0)
        wx, wy = f.world(lx, ly)
        tops[(lx, ly)] = (wx, wy, f.oz + z0 + 430.0)
    festoon(f.b, *tops[(-2250.0, 1500.0)], *tops[(2250.0, 1500.0)])
    festoon(f.b, *tops[(-2250.0, -1500.0)], *tops[(2250.0, -1500.0)])
    festoon(f.b, *tops[(-2250.0, 1500.0)], *tops[(-2250.0, -1500.0)])
    festoon(f.b, *tops[(2250.0, 1500.0)], *tops[(2250.0, -1500.0)])
    for sx in (-1.0, 1.0):
        ex, ey = f.world(sx * 750.0, 905.0)
        festoon(f.b, *tops[(sx * 2250.0, 1500.0)], ex, ey, f.oz + 625.0)
    # lit pylon sign on a stone island at the drop-off corner, double-sided
    words = name.split()
    short = " ".join(words[1:3]) if words and words[0] == "THE" and len(words) > 2 else (words[0] if words else "MAGIC")
    f.boxc("pylon_island", "stone_dark", 2150.0, 1500.0, 7.0, 220.0, 220.0, 14.0)
    f.cyl("pylon_post", "black", 2150.0, 1500.0, 14.0, 360.0, 9.0)
    f.boxc("pylon_panel", "sign_back", 2150.0, 1500.0, 450.0, 320.0, 10.0, 180.0)
    f.boxc("pylon_edge_t", "brass", 2150.0, 1506.0, 544.0, 330.0, 4.0, 8.0)
    f.boxc("pylon_edge_b", "brass", 2150.0, 1506.0, 356.0, 330.0, 4.0, 8.0)
    f.text("pylon_name_f", short, 2150.0, 1508.0, 450.0, 34.0, (255, 232, 190), yaw=90.0)
    f.text("pylon_name_b", short, 2150.0, 1492.0, 450.0, 34.0, (255, 232, 190), yaw=-90.0)
    for lx in range(2030, 2271, 60):
        f.ell("pylon_bulb", "bulb_warm", float(lx), 1508.0, 530.0, 3.5, 3.5, 4.5)
        f.ell("pylon_bulb", "bulb_warm", float(lx), 1508.0, 370.0, 3.5, 3.5, 4.5)
    for tx in (2030.0, 2270.0):
        f.seg("pylon_strut", "steel", (2150.0, 1500.0, 300.0), (tx, 1500.0, 365.0), 3.0)
    bump("pylons")


def build_theater(b, cx, cy, pz, name, act, rng):
    """One complete magic theater on its pad: shell, marquee, stage, lobby bar
    and forecourt, all in the site frame at pad top pz."""
    f = Frame(b, cx, cy, pz, 0.0)
    build_shell(f)
    build_marquee(f, name, act)
    build_stage(f, rng)
    build_lobby(f, rng)
    build_forecourt(f, name, rng)
    bump("theaters")


# ------------------------------------------------------------------ siting
def try_site(batch, clear, cx, cy, block, district, names, built_count):
    """Try one candidate centre. Returns (cx, cy) when a theater was built there, else None."""
    what = f"theater {block} ({district})"
    pts = [(cx - APX, cy - APY), (cx + APX, cy - APY), (cx - APX, cy + APY), (cx + APX, cy + APY),
           (cx, cy), (cx - APX, cy), (cx + APX, cy), (cx, cy - APY), (cx, cy + APY)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {what} at ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > OP.SLOPE_BUILD:
        log(f"skip {what} at ({cx:.0f}, {cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm over "
            f"limit {OP.SLOPE_BUILD:.0f}")
        return None
    for (qx, qy) in [(cx, cy)] + [(cx + dx, cy + dy) for dx in (-APX, APX) for dy in (-APY, APY)]:
        if keepout(qx, qy):
            log(f"skip {what} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return None
    gz, mn = max(zs), min(zs)
    pz = gz + 18.0
    foot, top = mn - 120.0, pz + 900.0
    if not clear.is_clear(cx - APX, cx + APX, cy - APY, cy + APY, foot, top, what=what):
        return None
    name = names.pop()
    act = ACTS[built_count % len(ACTS)]
    rng = random.Random(OP.seed("pmstx-" + block))
    local = Batch()
    snap = dict(COUNT)
    try:
        pz2 = pad(local, cx, cy, mn, gz)
        build_theater(local, cx, cy, pz2, name, act, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"theater FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - APX, cx + APX, cy - APY, cy + APY, foot, top)
    batch.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz2:.0f})")
    return (cx, cy)


def district_blocks(theme, outskirts_key, label):
    try:
        blocks = DP.theme_blocks(theme)
        log(f"{label}: {len(blocks)} blocks from district_plan.theme_blocks({theme!r})")
        return blocks
    except Exception as e:  # noqa: BLE001
        log(f"skip district_plan for {label} ({e}); falling back to outskirts_plan {outskirts_key!r}")
        return OP.district_blocks(outskirts_key)


def seek_one(batch, clear, label, blocks, used_blocks, tried, built, names):
    """Find one theater site in this district. Returns True when one was built. Candidates
    already tried this run are not retried: claims only ever add obstacles, so a rejected
    spot stays rejected."""
    for block in sorted(blocks, key=OP.seed):
        if block in used_blocks:
            continue
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for (ox, oy) in CANDIDATE_OFFSETS:
            cx, cy = bcx + ox, bcy + oy
            if (cx - APX < x0 + BLOCK_INSET or cx + APX > x1 - BLOCK_INSET
                    or cy - APY < y0 + BLOCK_INSET or cy + APY > y1 - BLOCK_INSET):
                continue
            key = (block, cx, cy)
            if key in tried:
                continue
            tried.add(key)
            at = try_site(batch, clear, cx, cy, block, label, names, len(built))
            if at is not None:
                used_blocks.add(block)
                built.append((label, block, at[0], at[1]))
                return True
    log(f"{label}: no block had room for a magic theater this run")
    return False


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    return len(mine)


def run():
    log(f"par_magic_show_theaters: start (prefix {P}, folder {FOLDER})")
    build_materials()            # before anything is destroyed: a missing material stops the run
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names()
    districts = [("cinema", "cinema", "Cinema Quarter"),
                 ("music", "music", "Music Row"),
                 ("arts", "west", "Arts District")]
    blocks_by_label = {}
    for theme, key, label in districts:
        try:
            blocks_by_label[label] = district_blocks(theme, key, label)
        except Exception as e:  # noqa: BLE001
            log(f"skip {label}: no blocks ({e})")
            blocks_by_label[label] = []
    built = []                  # (district label, block, cx, cy)
    used_blocks = set()
    tried = set()

    for _theme, _key, label in districts:
        if len(built) >= MAX_THEATERS:
            break
        if blocks_by_label[label]:
            seek_one(batch, clear, label, blocks_by_label[label], used_blocks, tried, built, names)
    while len(built) < MAX_THEATERS:
        progress = False
        for _theme, _key, label in districts:
            if len(built) >= MAX_THEATERS:
                break
            if blocks_by_label[label] and seek_one(batch, clear, label, blocks_by_label[label],
                                                   used_blocks, tried, built, names):
                progress = True
        if not progress:
            break

    batch.flush()
    per = {}
    for label, _b, _x, _y in built:
        per[label] = per.get(label, 0) + 1
    log(f"theaters built: {len(built)}/{MAX_THEATERS} " +
        ("; ".join(f"{label} {per.get(label, 0)}" for _t, _k, label in districts) or "none") +
        (", ".join(f"{b} ({d}) at ({x:.0f}, {y:.0f})" for d, b, x, y in built) or ", none placed"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no clear site in the Cinema, Music or Arts districts this run; nothing was built")
    log("nothing hidden, no existing actor moved or removed; only pmstx_* actors from the previous run destroyed")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_magic_show_theaters")

try:
    run()
except Exception:  # noqa: BLE001
    LOG.append("ERROR:\n" + traceback.format_exc())
    print("[pmstx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


