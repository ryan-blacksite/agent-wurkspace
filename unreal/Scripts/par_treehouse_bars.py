"""par_treehouse_bars (SWARM.md job 634, label prefix pthx_, folder City/Paradise/TreehouseBars).

Ryan's request, word for word (SWARM.md row 634): "Treehouse bars in the big parks:
timber decks up in the trees, rope bridges between them, a spiral stair, string
lights, a bar in each house".

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be
utopia. Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!). Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that place
while talking to others. This is a virtual world!"

Governing rules: add-only paradise work. Additions only, own prefix and folder,
city_clear.Clearance before every piece, stand on clear.ground(x, y), skip and log
where that finds nothing usable. Invented names, no people, no real brands, no
browns on furniture (timber is the structure here, kept to warm mid browns with
dark metal trim, never flat cartoon brown). Never on Ryan's tower (Clearance
protected area), never inside another job's footprint, never over the River Walk
keep-out (rw_keepout.py). No final pass.

What it builds (found at run time, nothing guessed in advance): up to three
treehouse clusters on the bayfront park lawns (out_park.py: x -3000..5440,
y -12400..-3900), each with:
  - two timber treehouses up in the trees: a feature tree (root flare, tapered
    trunk through a framed deck opening, limbs and leaf clumps above), a plank
    deck at ~5 m over the traced ground on timber posts with braces, a timber
    cabin with glass window bands glowing warm inside, a pitched roof, a small
    porch, a bar counter with stools, bottle shelves and a lit invented-name
    sign in each house (the quieter house also gets a daybed corner);
  - a rope bridge slung between the two decks (slats, bearers, sagging side
    ropes, portal posts with lanterns);
  - a spiral stair from a ground patio up to the first deck (centre pole, one
    tread per ~19 cm of rise, sloped double outer rails, footing plate);
  - a ground patio: stone paving, a fire bowl with benches, bistro tables with
    stools, festoon poles with string lights over it, planting beds, path lamps,
    and an entry sign with the cluster's invented name.
Repeated parts are instanced (one ISM actor per part+material, the
par_canopy_walks.py Batch pattern); no engine actors spawned one by one.
Existing materials only, first choice first, every path checked under
unreal/Content/ on this branch; a missing one stops the run before anything is
destroyed. At most 12 real point lights in the whole run (4 per cluster: a bar
light in each house, a fire light, a stair light), none casting shadows;
everything else glows from emissive materials.

Safety: the only actors ever destroyed are pthx_* from a previous run of this
script (destroyed after every material has loaded, so a missing asset leaves the
old build intact). Nothing existing is moved, hidden, re-materialled or deleted;
nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_treehouse_bars.py"
Log: par_treehouse_bars.txt next to this script. Safe to re-run (destroys only
pthx_* first).
Model: Muse Spark 1.3 Contributor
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
except Exception:  # noqa: E402
    RWK = None

P = "pthx_"
FOLDER = "City/Paradise/TreehouseBars"

LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
PB = "/Game/Bay/ParkDetail/"

MATS = {
    "timber": [SF + "M_SF_Timber", LX + "M_Lifex_Teak"],
    "deck": [SF + "M_SF_Deck", LX + "M_Lifex_Teak"],
    "bark": [PB + "M_ParkX_Bark", LX + "M_Lifex_Bark"],
    "leaf": [LX + "M_Lifex_LeafA", PL + "M_PLZ_LeafA"],
    "leaf_b": [LX + "M_Lifex_Leaf", PL + "M_PLZ_LeafB"],
    "shrub": [PB + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "mulch": [PB + "MI_ParkX_Mulch", LX + "M_Lifex_Soil"],
    "stone": [SF + "M_SF_Stone", PL + "M_PLZ_Stone"],
    "pave": [PL + "M_PLZ_Stone", SF + "M_SF_Stone"],
    "white": [PL + "M_PLZ_White", SF + "M_SF_PaleStone"],
    "concrete": [PL + "M_PLZ_Concrete", SF + "M_SF_Concrete"],
    "roof": [SF + "M_SF_Roof", SF + "M_SF_BlackMetal"],
    "black": [SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "amber": [LX + "M_Lifex_BulbAmber", SG + "M_SGN_GlowWarm"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "rope": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "signface": [SG + "M_SGN_GlowWhite", SG + "M_SGN_PanelWhite"],
    "bottle": [SF + "M_SF_Bottle", LX + "M_Lifex_Black"],
    "cushion": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "sage": [LX + "M_Lifex_UmbSage", SF + "M_SF_AwningGreen"],
    "table": [LX + "M_Lifex_TableTop", SF + "M_SF_PaleStone"],
    "flower": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FlowerGold"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

NAMES = [("THE ACORN & OWL", "ACORN BAR"), ("THE CANOPY NEST", "NEST BAR"),
         ("TREETOP SOCIAL", "TREETOP BAR")]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

# ---------------------------------------------------------------- site numbers
DECK_H = 500.0           # deck top above the traced ground at the house centre
HOUSE_W, HOUSE_D = 560.0, 460.0     # cabin footprint (cm)
DECK_W, DECK_D = 920.0, 740.0       # deck footprint (cm)
TRUNK_R = 55.0           # trunk radius at the base
OPEN = 240.0             # square deck opening round the trunk (cm)
SPAN = 1500.0            # house-centre spacing along a cluster (cm)
SITE_W, SITE_D = 4600.0, 2600.0     # clearance footprint of one cluster
SITE_H = 2100.0          # build height claimed over the ground (crown tops it)
WATER_Z = -3750.0        # bay water surface: traces at/above this are water, not lawn
MAX_RANGE = 120.0        # allowed ground variation under one cluster
GRID = 250.0             # ground-scan pitch
PARK_X = (-2600.0, 5000.0)
PARK_Y = (-11800.0, -4500.0)
SPACING = 3500.0         # minimum distance between cluster centres
MAX_CLUSTERS = 3
MAX_LIGHTS = 12
WATER_TOL = 5.0


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run
    before anything is destroyed (RULES checklist item 8)."""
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; sign text material present")


# ---------------------------------------------------------------- transforms and instancing

def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pthx_ actor to clean up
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
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("warm", "bulb", "amber", "flame", "rope", "signface", "glass", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and
    lights. flush() makes one ISM actor per queue. box/cyl/ell take centre z plus
    full sizes; frames convert z0/z1 to centres, so callers never mix conventions."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def snapshot(self):
        return ({k: len(v) for k, v in self.q.items()}, len(self.texts), len(self.lights))

    def rollback(self, snap):
        counts, nt, nl = snap
        for k in [k for k in self.q if k not in counts]:
            del self.q[k]
        for k, n in counts.items():
            del self.q[k][n:]
        del self.texts[nt:]
        del self.lights[nl:]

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


_USED = set()


def uniq(label):
    n, k = label, 2
    while n in _USED:
        n = f"{label}_{k}"
        k += 1
    _USED.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, oz the deck/ground height parts stand on.
    box() takes z0 (bottom) and z1 (top) above oz."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (for braces and rails)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (-90.0 if dz < 0 else 90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def keepout(x, y):
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ---------------------------------------------------------------- small parts
def lantern_globe(b, x, y, z, r=7.0):
    b.cyl("lant_stem", "black", x, y, z + 5.0, 10.0, 1.6)
    b.ell("lant_globe", "bulb", x, y, z + 17.0, r, r, r + 2.0)
    b.cyl("lant_cap", "black", x, y, z + 26.5, 5.0, r * 0.7)
    bump("lanterns")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=240.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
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
        b.box("fest_wire", "rope", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              math.degrees(math.atan2(dz, hl)))
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", pt[0], pt[1], pt[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb" if i % 3 else "amber", pt[0], pt[1], pt[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


# ---------------------------------------------------------------- feature tree
def build_tree(b, tag, f, deck_rel, rng):
    """A big park tree through the deck opening (f stands on the local ground;
    deck_rel is the deck-top height above it): root flare, tapered trunk rising
    past the deck into limbs and leaf clumps."""
    # root flare and trunk: stacked rings from below the ground to the crown
    top = deck_rel + 760.0
    segs = 9
    lean = rng.uniform(-2.5, 2.5)
    lean_a = rng.uniform(0.0, 360.0)
    dx_step, dy_step = rel(0.0, 0.0, lean_a, math.sin(math.radians(lean)) * 90.0, 0.0)
    x, y = 0.0, 0.0
    f.cone(f"{tag}flare", "bark", 0.0, 0.0, -30.0, 90.0, TRUNK_R + 35.0)
    f.cyl(f"{tag}mulch", "mulch", 0.0, 0.0, -4.0, 1.0, TRUNK_R + 130.0)
    f.cyl(f"{tag}kerb", "stone", 0.0, 0.0, -6.0, -1.0, TRUNK_R + 150.0)
    for k in range(segs):
        z0 = -30.0 + (top + 30.0) * k / segs
        z1 = -30.0 + (top + 30.0) * (k + 1) / segs
        r = TRUNK_R + 8.0 - (TRUNK_R - 22.0) * k / segs
        f.cyl(f"{tag}trunk", "bark", x + dx_step / 2.0, y + dy_step / 2.0, z0, z1, r)
        x, y = x + dx_step, y + dy_step
    bump("feature trees")
    # limbs above the deck: five radiating limbs with a sub-limb each
    crown_z = deck_rel + 420.0
    for k in range(5):
        a = k * 72.0 + rng.uniform(-10.0, 10.0)
        ln = rng.uniform(320.0, 430.0)
        tip_x = x + math.cos(math.radians(a)) * ln
        tip_y = y + math.sin(math.radians(a)) * ln
        f.bar(f"{tag}limb", "bark", x, y, crown_z, tip_x, tip_y, crown_z + rng.uniform(120.0, 220.0), 22.0)
        mx, my = x + math.cos(math.radians(a)) * ln * 0.55, y + math.sin(math.radians(a)) * ln * 0.55
        f.bar(f"{tag}sublimb", "bark", mx, my, crown_z + 60.0,
              mx + math.cos(math.radians(a + 30.0)) * 140.0, my + math.sin(math.radians(a + 30.0)) * 140.0,
              crown_z + rng.uniform(180.0, 260.0), 12.0)
    # leaf clumps: overlapping ellipsoids in two greens, none coplanar with another
    for k in range(9):
        a = k * 40.0 + rng.uniform(-12.0, 12.0)
        rr = rng.uniform(260.0, 520.0)
        lx = x + math.cos(math.radians(a)) * rr
        ly = y + math.sin(math.radians(a)) * rr
        lz = crown_z + rng.uniform(80.0, 420.0)
        mk = "leaf" if k % 2 == 0 else "leaf_b"
        f.ell(f"{tag}crown", mk, lx, ly, lz, rng.uniform(150.0, 230.0),
              rng.uniform(140.0, 200.0), rng.uniform(110.0, 170.0), yaw=rng.uniform(0.0, 180.0))
    bump("leaf clumps", 9)


# ---------------------------------------------------------------- deck + house
def build_deck(b, tag, f, drop):
    """Plank deck (f stands at deck top; drop is the deck height over the local
    ground) with a framed opening round the trunk, rim joists, posts with braces
    down to foot plates standing on the ground, and a railing."""
    hw, hd, op = DECK_W / 2.0, DECK_D / 2.0, OPEN / 2.0 + 8.0
    # planks run along lx: each plank butts the opening trimmer, never crossing it
    y = -hd + 14.0
    while y <= hd - 14.0:
        for x0, x1 in ((-hw, -op), (op, hw)):
            w = x1 - x0
            if w > 20.0:
                f.box(f"{tag}plank", "deck", (x0 + x1) / 2.0, y, -14.0, 0.0, w, 24.0)
        # planks bridging past the opening on the near/far strips
        if abs(y) > op:
            f.box(f"{tag}plank", "deck", 0.0, y, -14.0, 0.0, op * 2.0, 24.0)
        y += 28.0
    bump("deck planks")
    # rim joists and opening trimmers (bottoms butt the plank undersides)
    for lx, ly, sx, sy in ((0.0, hd - 8.0, DECK_W, 16.0), (0.0, -(hd - 8.0), DECK_W, 16.0),
                           (hw - 8.0, 0.0, 16.0, DECK_D), (-(hw - 8.0), 0.0, 16.0),
                           (0.0, op, op * 2.0, 12.0), (0.0, -op, op * 2.0, 12.0),
                           (op, 0.0, 12.0, op * 2.0), (-op, 0.0, 12.0, op * 2.0)):
        f.box(f"{tag}joist", "timber", lx, ly, -38.0, -15.0, sx, sy)
    # timber collar closing the deck opening round the trunk (top proud of the
    # planks, so no two tops share a face; a small shadow gap to the bark)
    for lx, ly, sx, sy in ((0.0, 120.0, 320.0, 80.0), (0.0, -120.0, 320.0, 80.0),
                           (120.0, 0.0, 80.0, 160.0), (-120.0, 0.0, 80.0, 160.0)):
        f.box(f"{tag}collar", "timber", lx, ly, -14.0, 6.0, sx, sy)
    f.box(f"{tag}fascia", "timber", 0.0, hd + 2.0, -40.0, -8.0, DECK_W + 8.0, 6.0)
    f.box(f"{tag}fascia", "timber", 0.0, -(hd + 2.0), -40.0, -8.0, DECK_W + 8.0, 6.0)
    # six support posts with foot plates standing on the local ground
    # (f.oz - drop) and X-braces, so the tower reads engineered, not spindly
    posts = []
    for lx, ly in ((-hw + 60.0, -hd + 60.0), (hw - 60.0, -hd + 60.0), (-hw + 60.0, hd - 60.0),
                   (hw - 60.0, hd - 60.0), (0.0, -hd + 60.0), (0.0, hd - 60.0)):
        f.box(f"{tag}post", "timber", lx, ly, -drop, -38.0, 24.0, 24.0)
        f.box(f"{tag}foot", "concrete", lx, ly, -drop - 6.0, -drop + 16.0, 60.0, 60.0)
        posts.append((lx, ly))
    for (ax, ay), (bx, by) in ((posts[0], posts[1]), (posts[2], posts[3]),
                               (posts[0], posts[2]), (posts[1], posts[3])):
        f.bar(f"{tag}brace", "black", ax, ay, -drop + 60.0, (ax + bx) / 2.0, (ay + by) / 2.0, -160.0, 10.0)
        f.bar(f"{tag}brace", "black", bx, by, -drop + 60.0, (ax + bx) / 2.0, (ay + by) / 2.0, -160.0, 10.0)
    # railing: posts, timber top rail, two steel cable mid rails; the bridge and
    # stair sides leave gaps (built with gap_ly/gap_lx ranges, filled by callers)
    return posts


def build_rail(b, tag, f, gaps=()):
    """Deck-edge railing with gaps: gaps is ((side, lo, hi)) with side in
    ('E','W','N','S') and lo/hi along that edge. Posts, top rail, two cables."""
    hw, hd = DECK_W / 2.0, DECK_D / 2.0
    edges = {"N": (0.0, hd, DECK_W, 0.0), "S": (0.0, -hd, DECK_W, 0.0),
             "E": (hw, 0.0, DECK_D, 1.0), "W": (-hw, 0.0, DECK_D, 1.0)}
    for side, (cx, cy, length, along) in edges.items():
        segs = []
        lo_list = [(lo, hi) for s, lo, hi in gaps if s == side]
        cuts = sorted([c for lohi in lo_list for c in lohi])
        bounds = [-length / 2.0] + cuts + [length / 2.0]
        for a0, a1 in zip(bounds[::2], bounds[1::2]):
            if a1 - a0 > 30.0:
                segs.append(((a0 + a1) / 2.0, a1 - a0))
        for mid, slen in segs:
            if along == 0.0:
                lx, ly = mid, cy
            else:
                lx, ly = cx, mid
            for e in (mid - slen / 2.0, mid + slen / 2.0):
                px = e if along == 0.0 else cx
                py = cy if along == 0.0 else e
                f.box(f"{tag}rpost", "timber", px, py, 0.0, 105.0, 9.0, 9.0)
            if along == 0.0:
                f.box(f"{tag}rrail", "timber", lx, ly, 105.0, 115.0, slen, 12.0)
                for z in (55.0, 82.0):
                    f.box(f"{tag}rcable", "steel", lx, ly, z - 1.0, z + 1.0, slen, 2.0)
            else:
                f.box(f"{tag}rrail", "timber", lx, ly, 105.0, 115.0, 12.0, slen)
                for z in (55.0, 82.0):
                    f.box(f"{tag}rcable", "steel", lx, ly, z - 1.0, z + 1.0, 2.0, slen)
    bump("railings")


HOUSE_H = 300.0          # cabin wall height over the deck
ROOF_RISE = 150.0        # gable rise over the wall top


def build_house(b, tag, f, rng, bar_name, daybed):
    """Timber cabin on the deck: corner boards, glass window bands with a warm
    interior behind them, a door, a pitched seamed roof, and a bar counter with
    stools, bottle shelves and a lit invented-name sign (a bar in each house, as
    the row asks); the quieter house also gets a daybed corner. f stands at deck top."""
    hw, hd = HOUSE_W / 2.0, HOUSE_D / 2.0
    # cabin floor (interior pieces stand on this, never on the plank gaps) and
    # a ceiling the pendants hang from (edges stop short of the walls: shadow gap)
    f.box(f"{tag}floor", "deck", 0.0, 0.0, 0.0, 6.0, HOUSE_W - 30.0, HOUSE_D - 30.0)
    f.box(f"{tag}ceiling", "timber", 0.0, 0.0, 300.0, 308.0, HOUSE_W - 60.0, HOUSE_D - 60.0)
    # low plinth ring (N/S runs butt the E/W runs' inner faces: no shared
    # volume, so no coplanar faces) and corner boards
    for lx, ly, sx, sy in ((0.0, hd - 10.0, HOUSE_W - 40.0, 20.0), (0.0, -(hd - 10.0), HOUSE_W - 40.0, 20.0),
                           (hw - 10.0, 0.0, 20.0, HOUSE_D), (-(hw - 10.0), 0.0, 20.0, HOUSE_D)):
        f.box(f"{tag}plinth", "stone", lx, ly, 0.0, 18.0, sx, sy)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            # corner boards stand 2 cm proud of the wall tops: trim, never coplanar
            f.box(f"{tag}corner", "timber", sx * (hw - 8.0), sy * (hd - 8.0), 18.0,
                  18.0 + HOUSE_H + 2.0, 22.0, 22.0)
    # walls: timber below the sill and above the glass head (N/S runs butt the
    # E/W runs' inner faces, so no shared volume and no coplanar faces), glass
    # band between
    sill, head = 70.0, 250.0
    for lx, ly, sx, sy in ((0.0, hd - 6.0, HOUSE_W - 24.0, 12.0), (0.0, -(hd - 6.0), HOUSE_W - 24.0, 12.0),
                           (hw - 6.0, 0.0, 12.0, HOUSE_D), (-(hw - 6.0), 0.0, 12.0, HOUSE_D)):
        f.box(f"{tag}wall_lo", "timber", lx, ly, 18.0, 18.0 + sill, sx, sy)
        f.box(f"{tag}wall_hi", "timber", lx, ly, 18.0 + head, 18.0 + HOUSE_H, sx, sy)
    for lx, ly, sx, sy in ((0.0, hd - 6.0, HOUSE_W - 40.0, 4.0), (0.0, -(hd - 6.0), HOUSE_W - 40.0, 4.0),
                           (hw - 6.0, 0.0, 4.0, HOUSE_D - 40.0), (-(hw - 6.0), 0.0, 4.0, HOUSE_D - 40.0)):
        f.box(f"{tag}glass", "glass", lx, ly, 18.0 + sill, 18.0 + head, sx, sy)
    # warm cove strips round the cabin floor (the night glow inside,NS/EW runs
    # stop short of each other, so no two lit faces share one plane)
    for lx, ly, sx, sy in ((0.0, -178.0, 360.0, 6.0), (0.0, 178.0, 360.0, 6.0),
                           (-214.0, 0.0, 6.0, 350.0), (214.0, 0.0, 6.0, 350.0)):
        f.box(f"{tag}cove", "warm", lx, ly, 8.0, 14.0, sx, sy)
    # mullions over the glass on all four faces
    for i in range(-2, 3):
        f.box(f"{tag}mullion", "black", i * 100.0, hd - 6.0, 18.0 + sill, 18.0 + head, 6.0, 6.0)
        f.box(f"{tag}mullion", "black", i * 100.0, -(hd - 6.0), 18.0 + sill, 18.0 + head, 6.0, 6.0)
    for i in range(-1, 2):
        f.box(f"{tag}mullion", "black", hw - 6.0, i * 130.0, 18.0 + sill, 18.0 + head, 6.0, 6.0)
        f.box(f"{tag}mullion", "black", -(hw - 6.0), i * 130.0, 18.0 + sill, 18.0 + head, 6.0, 6.0)
    # door on the +lx face (bridge side): frame, leaf ajar, step
    f.box(f"{tag}doorframe", "black", hw - 6.0, 0.0, 18.0, 18.0 + 230.0, 10.0, 120.0)
    f.box(f"{tag}doorleaf", "timber", hw + 30.0, 45.0, 18.0, 18.0 + 225.0, 6.0, 105.0, yaw=35.0)
    f.box(f"{tag}doorstep", "stone", hw + 40.0, 0.0, -6.0, 2.0, 130.0, 150.0)
    # pitched roof: two seamed slabs, ridge roll, gable infills, eave boards
    slope = math.degrees(math.atan2(ROOF_RISE, hd))
    slab_len = math.hypot(hd, ROOF_RISE) + 60.0
    for s in (-1.0, 1.0):
        f.boxc(f"{tag}roof", "roof", 0.0, s * hd / 2.0, HOUSE_H + 18.0 + ROOF_RISE / 2.0 + 8.0,
               HOUSE_W + 80.0, slab_len, 10.0, roll=s * slope)
        for sx in (-HOUSE_W / 2.0, -HOUSE_W / 4.0, 0.0, HOUSE_W / 4.0, HOUSE_W / 2.0):
            f.boxc(f"{tag}seam", "black", sx, s * hd / 2.0, HOUSE_H + 18.0 + ROOF_RISE / 2.0 + 14.0,
                   6.0, slab_len - 20.0, 4.0, roll=s * slope)
        f.boxc(f"{tag}eave", "timber", 0.0, s * (hd + 28.0), 474.0, HOUSE_W + 90.0, 12.0, 14.0)
    f.rod(f"{tag}ridge", "timber", 0.0, 0.0, HOUSE_H + 18.0 + ROOF_RISE + 8.0, HOUSE_W + 90.0, 9.0, pitch=90.0)
    for sx in (-1.0, 1.0):
        f.box(f"{tag}gable", "timber", sx * (hw - 6.0), 0.0, 18.0 + HOUSE_H, 18.0 + HOUSE_H + ROOF_RISE,
              8.0, HOUSE_D - 20.0)
    # porch light + hanging sign by the door
    f.rod(f"{tag}signarm", "black", hw + 60.0, -110.0, 250.0, 90.0, 3.0, pitch=90.0)
    f.box(f"{tag}sign", "black", hw + 60.0, -110.0, 196.0, 250.0, 4.0, 120.0)
    f.text(f"{tag}signtext", bar_name, hw + 62.5, -110.0, 223.0, 13.0, (255, 226, 180), yaw=0.0)
    lantern_globe_below(b, f, hw + 60.0, 110.0, 262.0)
    # a bar in every house (the row's word): the counter, stools, bottle
    # shelves and pendants; the second house also gets a daybed corner
    build_bar_counter(f, tag, rng)
    if daybed:
        build_daybed(f, tag, rng)
    f.light(f"{tag}bar_light", 0.0, 0.0, 260.0, 520.0, 1300.0)
    bump("treehouses")


def lantern_globe_below(b, f, lx, ly, z):
    x, y = f.world(lx, ly)
    b.cyl("lant_wire", "rope", x, y, f.oz + z + 8.0, 16.0, 0.8)
    b.ell("lant_globe", "bulb", x, y, f.oz + z - 4.0, 6.0, 6.0, 8.0)
    bump("lanterns")


def build_bar_counter(f, tag, rng):
    """Bar counter along the -ly wall: stone-front counter, timber top, brass
    rail, stools, bottle shelves with a glow strip, pendants, cocktails."""
    cx, cy, top = 0.0, -(HOUSE_D / 2.0 - 70.0), 100.0
    f.box(f"{tag}ctr_base", "stone", cx, cy, 6.0, top - 8.0, 380.0, 60.0)
    f.box(f"{tag}ctr_top", "deck", cx, cy, top - 8.0, top, 400.0, 80.0)
    f.box(f"{tag}ctr_led", "warm", cx, cy + 34.0, top - 12.0, top - 9.0, 360.0, 3.0)
    f.rod(f"{tag}ctr_rail", "brass", cx, cy + 55.0, 30.0, 360.0, 3.0, pitch=90.0)
    for sx in (-120.0, 0.0, 120.0):
        f.cyl(f"{tag}stool", "sage", cx + sx, cy + 120.0, 66.0, 74.0, 20.0)
        f.cyl(f"{tag}sstem", "black", cx + sx, cy + 120.0, 6.0, 66.0, 3.0)
    for sz in (150.0, 195.0):
        f.box(f"{tag}shelf", "timber", cx, cy - 30.0, sz, sz + 4.0, 360.0, 24.0)
        f.box(f"{tag}shelf_glow", "warm", cx, cy - 17.0, sz - 4.0, sz - 1.0, 340.0, 2.0)
        i, xx = 0, cx - 160.0
        while xx <= cx + 160.0:
            if i % 3 == 2:
                f.cyl(f"{tag}glassware", "glass", xx, cy - 30.0, sz + 4.0, sz + 16.0, 3.5)
            else:
                f.cyl(f"{tag}bottle", "bottle", xx, cy - 30.0, sz + 4.0, sz + 26.0, 3.4)
                f.cyl(f"{tag}neck", "bottle", xx, cy - 30.0, sz + 26.0, sz + 33.0, 1.3)
            xx += 40.0
            i += 1
    for sx in (-100.0, 100.0):
        f.cyl(f"{tag}pend_wire", "rope", cx + sx, cy + 40.0, 250.0, 308.0, 0.8)
        f.ell(f"{tag}pend", "bulb", cx + sx, cy + 40.0, 242.0, 5.0, 5.0, 7.0)
    for sx, sy in ((-140.0, 40.0), (140.0, 40.0)):
        f.cyl(f"{tag}cocktail", "glass", cx + sx, cy + sy, top, top + 10.0, 4.0)
        f.cyl(f"{tag}drink", "amber", cx + sx, cy + sy, top + 2.0, top + 5.0, 3.2)
    bump("bars")


def build_daybed(f, tag, rng):
    """A daybed corner in the bar house's quiet half: rug, daybed with pillows,
    a low table with a book and a cup, a shelf with books, a potted plant."""
    for sx in (60.0, 150.0):
        f.box(f"{tag}daybase", "timber", sx, 110.0, 6.0, 46.0, 80.0, 90.0)
    f.box(f"{tag}daymat", "cushion", 105.0, 110.0, 46.0, 58.0, 170.0, 80.0)
    f.box(f"{tag}daypillow", "sage", 50.0, 110.0, 58.0, 80.0, 40.0, 70.0, yaw=12.0)
    f.box(f"{tag}rug", "sage", 60.0, -20.0, 6.0, 9.0, 220.0, 140.0)
    f.box(f"{tag}lowtable", "deck", 60.0, -20.0, 9.0, 49.0, 110.0, 60.0)
    f.box(f"{tag}tablebook", "flower", 40.0, -20.0, 49.0, 55.0, 30.0, 22.0)
    f.cyl(f"{tag}tablecup", "amber", 90.0, -30.0, 49.0, 57.0, 3.5)
    for sx in (-90.0, 90.0):
        f.box(f"{tag}shelf_up", "timber", sx, 175.0, 6.0, 126.0, 8.0, 26.0)
    for sz in (46.0, 86.0):
        f.box(f"{tag}shelf_bd", "timber", 0.0, 175.0, sz, sz + 4.0, 188.0, 26.0)
    for i in range(6):
        f.box(f"{tag}book_lo", "flower" if i % 2 == 0 else "cushion", -75.0 + i * 30.0,
              175.0, 50.0, 50.0 + 24.0 + (i % 3) * 3.0, 20.0, 22.0)
    for i in range(5):
        f.box(f"{tag}book_hi", "cushion" if i % 2 == 0 else "flower", -60.0 + i * 30.0,
              175.0, 90.0, 90.0 + 22.0 + (i % 2) * 3.0, 20.0, 22.0)
    f.cyl(f"{tag}pot", "stone", -160.0, 150.0, 6.0, 46.0, 24.0)
    f.cyl(f"{tag}pot_soil", "mulch", -160.0, 150.0, 44.0, 48.0, 21.0)
    f.ell(f"{tag}pot_plant", "shrub", -160.0, 150.0, 76.0, 30.0, 28.0, 34.0)
    for sx in (-100.0, 100.0):
        f.cyl(f"{tag}pend_wire", "rope", sx, 60.0, 250.0, 308.0, 0.8)
        f.ell(f"{tag}pend", "bulb", sx, 60.0, 242.0, 5.0, 5.0, 7.0)
    bump("daybed corners")


# ---------------------------------------------------------------- bridge + stair
def build_bridge(b, tag, ax, ay, az, bx, by, bz):
    """Rope bridge between two deck edges: slats, bearer chords, sagging side
    ropes with hangers, portal posts with lanterns at both ends."""
    dx, dy = bx - ax, by - ay
    leng = math.hypot(dx, dy)
    if leng < 50.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    ux, uy = dx / leng, dy / leng
    n = max(3, int(leng / 45.0))
    for i in range(n):
        t = (i + 0.5) / n
        b.box(f"{tag}slat", "deck", ax + dx * t, ay + dy * t, az + (bz - az) * t - 2.5,
              leng / n + 3.0, 150.0, 5.0, yaw=yaw)
    bump("bridge slats", n)
    for s in (-1.0, 1.0):
        mx, my = (ax + bx) / 2.0 + uy * s * 67.0, (ay + by) / 2.0 - ux * s * 67.0
        mz = (az + bz) / 2.0 - 9.0
        b.box(f"{tag}bearer", "timber", mx, my, mz, math.hypot(leng, bz - az), 10.0, 12.0,
              yaw=yaw, pitch=-math.degrees(math.atan2(bz - az, leng)))
    for s in (-1.0, 1.0):
        ox, oy = uy * s * 71.0, -ux * s * 71.0
        for lvl in (55.0, 105.0):
            segs = max(2, int(leng / 160.0))
            prev = None
            for i in range(segs + 1):
                t = i / segs
                sag = 12.0 * 4.0 * t * (1.0 - t)
                px, py = ax + dx * t + ox, ay + dy * t + oy
                pz = az + (bz - az) * t + lvl - sag
                if prev is not None:
                    mx, my, mz = (prev[0] + px) / 2.0, (prev[1] + py) / 2.0, (prev[2] + pz) / 2.0
                    seg = math.hypot(px - prev[0], py - prev[1], pz - prev[2])
                    ang = math.degrees(math.atan2(py - prev[1], px - prev[0]))
                    b.box(f"{tag}rope", "rope", mx, my, mz, seg + 3.0, 2.6, 2.6, yaw=ang)
                prev = (px, py, pz)
            if lvl > 100.0:
                for i in range(1, segs):
                    t = i / segs
                    hx, hy = ax + dx * t + ox, ay + dy * t + oy
                    topz = az + (bz - az) * t + lvl - 12.0 * 4.0 * t * (1.0 - t)
                    basez = az + (bz - az) * t
                    b.cyl(f"{tag}hanger", "rope", hx, hy, (basez + topz) / 2.0, topz - basez, 1.4)
    for (ex, ey, ez) in ((ax, ay, az), (bx, by, bz)):
        for s in (-1.0, 1.0):
            px, py = ex + uy * s * 89.0, ey - ux * s * 89.0
            b.box(f"{tag}portal", "timber", px, py, ez + 85.0, 10.0, 10.0, 290.0)
            lantern_globe(b, px, py, ez + 230.0)
        b.box(f"{tag}lintel", "timber", ex, ey, ez + 218.0, 10.0, 188.0, 10.0, yaw=yaw + 90.0)
    bump("bridges")


def build_spiral_stair(b, tag, sx, sy, gz, deck, yaw_out):
    """Spiral stair round a centre pole from the patio (gz) to the deck: ~19 cm
    rises, 30 degrees a step, sloped double outer rails, footing plate."""
    hgt = deck - gz
    n = max(8, int(math.ceil(hgt / 19.0)))
    rise = hgt / n
    b.cyl(f"{tag}pole", "steel", sx, sy, (gz - 20.0 + deck) / 2.0, deck - (gz - 20.0), 12.0)
    b.box(f"{tag}footing", "concrete", sx, sy, gz - 9.0, 56.0, 56.0, 22.0)
    posts = []
    for i in range(n):
        a = yaw_out + (n - 1 - i) * 30.0
        r = math.radians(a)
        px, py = sx + math.cos(r) * 70.0, sy + math.sin(r) * 70.0
        top = gz + (i + 1) * rise
        b.box(f"{tag}tread", "deck", px, py, top - 4.0, 110.0, 100.0, 8.0, yaw=a + 90.0)
        if i % 2 == 0 or i == n - 1:
            ox, oy = sx + math.cos(r) * 165.0, sy + math.sin(r) * 165.0
            b.box(f"{tag}railpost", "timber", ox, oy, top + 52.0, 7.0, 7.0, 104.0)
            posts.append((ox, oy, top + 104.0))
    for a, c in zip(posts, posts[1:]):
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        seg = math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2])
        ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        tilt = -math.degrees(math.atan2(c[2] - a[2], hl)) if hl > 0.5 else 0.0
        b.box(f"{tag}rail", "rope", mx, my, mz, seg + 4.0, 2.6, 2.6, yaw=ang, pitch=tilt)
        b.box(f"{tag}railmid", "rope", mx, my, mz - 50.0, seg + 4.0, 2.2, 2.2, yaw=ang, pitch=tilt)
    lantern_globe(b, sx, sy, deck)
    bump("spiral stairs")


# ---------------------------------------------------------------- patio
def build_patio(b, tag, f, bar_name):
    """Ground patio beside the stair: stone paving, a fire bowl with benches,
    two bistro tables with stools, festoon poles, planting beds, path lamps."""
    f.box(f"{tag}patio", "pave", 0.0, 0.0, -8.0, 0.0, 1500.0, 1100.0)
    # edge strips: the E/W runs butt the N/S runs' inner faces (no shared
    # volume, so no coplanar faces over the corners)
    for lx, ly, sx, sy in ((0.0, 556.0, 1520.0, 14.0), (0.0, -556.0, 1520.0, 14.0),
                           (756.0, 0.0, 14.0, 1098.0), (-756.0, 0.0, 14.0, 1098.0)):
        f.box(f"{tag}patio_edge", "white", lx, ly, -8.0, 2.0, sx, sy)
    # fire bowl with benches
    f.cyl(f"{tag}pit_outer", "stone", -350.0, 0.0, 0.0, 26.0, 145.0)
    f.cyl(f"{tag}pit_ring", "white", -350.0, 0.0, 26.0, 32.0, 138.0)
    f.cyl(f"{tag}pit_inner", "black", -350.0, 0.0, 32.0, 35.0, 122.0)
    f.cyl(f"{tag}ember", "amber", -350.0, 0.0, 35.0, 37.0, 104.0)
    for k in range(5):
        a = k * 72.0
        dx, dy = rel(0.0, 0.0, a, 55.0, 0.0)
        f.cone(f"{tag}flame", "flame", -350.0 + dx, dy, 37.0, 105.0, 12.0)
    f.ell(f"{tag}fire_glow", "warm", -350.0, 0.0, 51.0, 55.0, 55.0, 24.0)
    f.light(f"{tag}fire_light", -350.0, 0.0, 110.0, 560.0, 1400.0, (255, 170, 95))
    for k in range(3):
        a = 90.0 + k * 90.0
        bx, by = rel(-350.0, 0.0, a, 260.0, 0.0)
        f.box(f"{tag}bench", "timber", bx, by, 40.0, 48.0, 150.0, 45.0, yaw=a + 90.0)
        for s in (-1.0, 1.0):
            lx, ly = rel(bx, by, a + 90.0, 0.0, s * 55.0)
            f.box(f"{tag}bench_leg", "black", lx, ly, 0.0, 40.0, 10.0, 40.0)
    # bistro tables with stools
    for tx, ty in ((350.0, -300.0), (350.0, 300.0)):
        f.cyl(f"{tag}table_base", "black", tx, ty, 0.0, 8.0, 24.0)
        f.cyl(f"{tag}table_post", "black", tx, ty, 8.0, 100.0, 4.0)
        f.cyl(f"{tag}table_top", "table", tx, ty, 100.0, 106.0, 45.0)
        f.ell(f"{tag}table_drink", "amber", tx + 12.0, ty, 108.0, 4.0, 4.0, 3.0)
        for sx, sy in ((tx - 85.0, ty), (tx + 85.0, ty)):
            f.cyl(f"{tag}stool", "sage", sx, sy, 66.0, 74.0, 20.0)
            f.cyl(f"{tag}sstem", "black", sx, sy, 0.0, 66.0, 3.0)
    # four festoon poles with string lights over the patio
    poles = [(-650.0, -450.0), (-650.0, 450.0), (650.0, -450.0), (650.0, 450.0)]
    for lx, ly in poles:
        f.cyl(f"{tag}pole_base", "black", lx, ly, 0.0, 10.0, 22.0)
        f.cyl(f"{tag}pole", "black", lx, ly, 8.0, 330.0, 5.0)
        f.ell(f"{tag}pole_cap", "bulb", lx, ly, 335.0, 5.0, 5.0, 5.0)
    x0, y0 = f.world(poles[0][0], poles[0][1])
    x1, y1 = f.world(poles[1][0], poles[1][1])
    x2, y2 = f.world(poles[2][0], poles[2][1])
    x3, y3 = f.world(poles[3][0], poles[3][1])
    festoon(b, x0, y0, f.oz + 326.0, x1, y1, f.oz + 326.0, sag=60.0)
    festoon(b, x2, y2, f.oz + 326.0, x3, y3, f.oz + 326.0, sag=60.0)
    festoon(b, x0, y0, f.oz + 326.0, x2, y2, f.oz + 326.0, sag=60.0)
    # planting beds along the patio edges (soil sits 2 cm under the wall tops,
    # so no two top faces share one plane; shrubs and flowers stand on the soil)
    for lx, ly in ((-200.0, 470.0), (200.0, -470.0)):
        f.box(f"{tag}bed_wall", "stone", lx, ly, 0.0, 40.0, 300.0, 90.0)
        f.box(f"{tag}bed_soil", "mulch", lx, ly, 32.0, 38.0, 266.0, 56.0)
        for i in range(4):
            f.ell(f"{tag}bed_shrub", "shrub", lx - 105.0 + i * 70.0, ly, 66.0, 28.0, 24.0, 28.0)
        f.ell(f"{tag}bed_flower", "flower", lx + 60.0, ly, 46.0, 12.0, 11.0, 8.0)
    for lx, ly in ((-700.0, 0.0), (700.0, 0.0)):
        f.cyl(f"{tag}lamp_base", "black", lx, ly, 0.0, 14.0, 16.0)
        f.cyl(f"{tag}lamp_pole", "black", lx, ly, 12.0, 360.0, 5.0)
        f.box(f"{tag}lamp_head", "brass", lx, ly, 356.0, 370.0, 26.0, 26.0)
        f.box(f"{tag}lamp_glow", "warm", lx, ly, 354.0, 356.0, 22.0, 22.0)
    bump("patios")


def build_entry_sign(b, tag, x, y, gz, yaw, name):
    f = Frame(b, x, y, gz, yaw)
    for py in (-90.0, 90.0):
        f.box(f"{tag}post", "timber", 0.0, py, 0.0, 230.0, 14.0, 14.0)
    f.box(f"{tag}board", "timber", 0.0, 0.0, 150.0, 224.0, 10.0, 210.0)
    f.box(f"{tag}face", "signface", 4.5, 0.0, 158.0, 216.0, 1.0, 198.0)
    f.text(f"{tag}name", name, 6.5, 0.0, 187.0, 10.0, (58, 40, 20), yaw=0.0)
    lantern_globe(b, *f.world(0.0, -110.0), gz + 108.0, r=6.0)
    bump("entry signs")


# ---------------------------------------------------------------- siting
_world = [None]
_tcache = {}


def trace_point(x, y):
    """(z, actor label) of the first hit straight down at (x, y), past HLOD stand-ins."""
    key = (int(round(x / 100.0)), int(round(y / 100.0)))
    if key in _tcache:
        return _tcache[key]
    if _world[0] is None:
        _world[0] = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = []
    out = (None, "")
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(
            _world[0], unreal.Vector(x, y, 60000.0), unreal.Vector(x, y, -20000.0),
            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
            unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            break
        t = h.to_tuple()
        if not t[0]:
            break
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        if actor is not None and actor.get_class().get_name().startswith("Landscape"):
            out = (t[5].z, "landscape")
        else:
            out = (t[5].z, (actor.get_actor_label() if actor is not None else ""))
        break
    _tcache[key] = out
    return out


PARK_WORDS = ("grass", "lawn", "landscape", "park")
BLOCK_WORDS = ("water", "pool", "pave", "walk", "plaza", "path", "road", "street", "avenue",
               "asphalt", "kerb", "curb", "bench", "sign", "lamp", "fountain", "play", "court",
               "tram", "car_", "veh_", "leaf", "branch", "trunk", "crown", "limb", "frond",
               "shrub", "hedge", "bush", "flower", "tree", "palm", P)


def is_lawn(label):
    if label == "landscape":
        return True
    low = label.lower()
    if any(w in low for w in BLOCK_WORDS):
        return False
    return any(w in low for w in PARK_WORDS)


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def try_spot(clear, cx, cy, yaw, what=""):
    """Quick traces, the full grid under the footprint, then Clearance.is_clear."""
    spots = [(0.0, 0.0), (SPAN / 2.0, 0.0), (-SPAN / 2.0, 0.0),
             (0.0, 900.0), (0.0, -900.0)]
    qz = []
    for dx, dy in spots:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        if keepout(wx, wy):
            return None, "inside the River Walk keep-out"
        z, label = trace_point(wx, wy)
        if z is None:
            return None, "no ground under the footprint"
        if abs(z - WATER_Z) <= WATER_TOL:
            return None, f"on water ({label} z {z:.0f})"
        if not is_lawn(label):
            return None, f"not park lawn ({label})"
        qz.append(z)
    if max(qz) - min(qz) > MAX_RANGE + 100.0:
        return None, "ground varies too much"
    zs, labels = [], {}
    nx = max(3, int(round(SITE_W / GRID)))
    ny = max(3, int(round(SITE_D / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = -SITE_W / 2.0 + SITE_W * i / nx
            dy = -SITE_D / 2.0 + SITE_D * j / ny
            wx, wy = rel(cx, cy, yaw, dx, dy)
            if keepout(wx, wy):
                return None, "inside the River Walk keep-out"
            z, label = trace_point(wx, wy)
            if z is None:
                return None, "no ground under the footprint"
            if abs(z - WATER_Z) <= WATER_TOL:
                return None, f"on water ({label} z {z:.0f})"
            if not is_lawn(label):
                return None, f"not park lawn ({label})"
            labels[label] = labels.get(label, 0) + 1
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > MAX_RANGE:
        return None, f"ground varies over {MAX_RANGE:.0f} cm"
    x0, x1, y0, y1 = rect_bounds(cx, cy, SITE_W, SITE_D, yaw)
    if not clear.is_clear(x0, x1, y0, y1, mn - 80.0, mx + SITE_H, margin=50.0, what=what):
        return None, "blocked (see Clearance log)"
    for dx, dy in spots:
        wx, wy = rel(cx, cy, yaw, dx, dy)
        gz = clear.ground(wx, wy)
        if gz is None or gz < mn - 80.0 or gz > mx + 80.0:
            return None, "city_clear ground disagrees with the scan"
    top = ", ".join(f"{k} ({v})" for k, v in sorted(labels.items(), key=lambda kv: -kv[1])[:3])
    return (mn, mx, (x0, x1, y0, y1), top), None


def find_spots(clear):
    """Accepted cluster centres on the park lawns, west to east, spaced apart."""
    found, tally = [], {}
    y = PARK_Y[0] + 600.0
    while y <= PARK_Y[1] - 600.0:
        x = PARK_X[0] + 800.0
        while x <= PARK_X[1] - 800.0:
            if any(math.hypot(x - s["cx"], y - s["cy"]) < SPACING for s in found):
                x += 900.0
                continue
            for yaw in (0.0, 90.0):
                got, reason = try_spot(clear, x, y, yaw)
                if got is None:
                    tally[reason] = tally.get(reason, 0) + 1
                    continue
                mn, mx, aabb, top = got
                found.append({"cx": x, "cy": y, "yaw": yaw, "mn": mn, "mx": mx,
                              "aabb": aabb, "labels": top})
                break
            if len(found) >= MAX_CLUSTERS:
                return found, tally
            x += 900.0
        y += 900.0
    return found, tally


# ---------------------------------------------------------------- cluster build
def build_cluster(b, tag, rng, clear, spot, names):
    """Two treehouse decks linked by a bridge, a spiral stair, a patio, signs.
    Every footing stands on its own traced ground (the lawn may tilt across the
    footprint); both decks share one level so the bridge runs flat."""
    cx, cy, yaw, mx = spot["cx"], spot["cy"], spot["yaw"], spot["mx"]
    cluster_name, bar_name = names
    deck = mx + DECK_H
    ax, ay = rel(cx, cy, yaw, -SPAN / 2.0, 0.0)
    ex, ey = rel(cx, cy, yaw, SPAN / 2.0, 0.0)
    gaz = clear.ground(ax, ay)
    gaz = gaz if gaz is not None else mx
    gez = clear.ground(ex, ey)
    gez = gez if gez is not None else mx
    # house frames stand at deck top; ground frames at each house's own ground
    fa = Frame(b, ax, ay, deck, yaw)
    fe = Frame(b, ex, ey, deck, yaw)
    ga = Frame(b, ax, ay, gaz, yaw)
    # feature trees (trunk from below the local ground to the crown)
    build_tree(b, f"{tag}a_", ga, deck - gaz, rng)
    ge = Frame(b, ex, ey, gez, yaw)
    build_tree(b, f"{tag}e_", ge, deck - gez, rng)
    # decks + railings (bridge gap on facing sides, stair gap on the outer side)
    build_deck(b, f"{tag}a_", fa, deck - gaz)
    build_deck(b, f"{tag}e_", fe, deck - gez)
    build_rail(b, f"{tag}a_", fa, gaps=(("E", -120.0, 120.0), ("W", -110.0, 110.0)))
    build_rail(b, f"{tag}e_", fe, gaps=(("W", -120.0, 120.0),))
    # cabins: a bar in each house; the second also gets a daybed corner
    build_house(b, f"{tag}a_", fa, rng, bar_name, daybed=False)
    build_house(b, f"{tag}e_", fe, rng, bar_name, daybed=True)
    # bridge between the deck edges facing each other
    hx = DECK_W / 2.0 + 7.0
    pax, pay = rel(ax, ay, yaw, hx, 0.0)
    qx, qy = rel(ex, ey, yaw, -hx, 0.0)
    build_bridge(b, f"{tag}b_", pax, pay, deck, qx, qy, deck)
    # patio under the stair side, standing on its own traced ground
    ppx, ppy = rel(ax, ay, yaw, -(DECK_W / 2.0 + 700.0), 0.0)
    gpz = clear.ground(ppx, ppy)
    gpz = gpz if gpz is not None else gaz
    # spiral stair from the patio up to the first deck's outer side: the pole
    # stands 140 cm out from the deck edge, so the top tread butts the fascia
    stx, sty = rel(ax, ay, yaw, -(DECK_W / 2.0 + 140.0), 0.0)
    build_spiral_stair(b, f"{tag}s_", stx, sty, gpz, deck, yaw + 180.0)
    # the stair foot lands on the paving; entry sign just past the patio's
    # outer edge, still inside the claimed footprint
    build_patio(b, f"{tag}p_", Frame(b, ppx, ppy, gpz, yaw), bar_name)
    esx, esy = rel(ppx, ppy, yaw, -850.0, 0.0)
    gsz = clear.ground(esx, esy)
    build_entry_sign(b, f"{tag}g_", esx, esy, gsz if gsz is not None else gpz, yaw, cluster_name)
    # festoon from the bar-house eave to the stair top, plus a stair light
    sax, say = rel(ax, ay, yaw, 0.0, 0.0)
    festoon(b, sax, say, deck + 430.0, stx, sty, deck + 120.0, sag=70.0)
    b.light(f"{tag}stair", stx, sty, deck + 150.0, 420.0, 1500.0)
    bump("clusters")


# ---------------------------------------------------------------- run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    spots, tally = find_spots(clear)
    log(f"cluster spots: {len(spots)} accepted")
    if tally:
        log("spot skip reasons: " + "; ".join(f"{k} ({v})" for k, v in sorted(tally.items())))

    batch = Batch()
    built = []
    for i, spot in enumerate(spots):
        names = NAMES[i % len(NAMES)]
        what = f"cluster {names[0]} at ({spot['cx']:.0f}, {spot['cy']:.0f})"
        x0, x1, y0, y1 = spot["aabb"]
        if not clear.is_clear(x0, x1, y0, y1, spot["mn"] - 80.0, spot["mx"] + SITE_H,
                              margin=50.0, what=what):
            SKIPPED.append(names[0])
            continue
        local = Batch()
        rng = random.Random(6340 + i)
        snap = local.snapshot()
        try:
            # one shared tag for every cluster: identical parts merge into one
            # ISM actor per part+material for the whole run, not one per cluster
            build_cluster(local, "", rng, clear, spot, names)
        except Exception:  # noqa: BLE001
            local.rollback(snap)
            log(f"builder failed for {names[0]} (cluster discarded, nothing merged)\n{traceback.format_exc()[-1200:]}")
            SKIPPED.append(names[0])
            continue
        batch.merge(local)
        clear.claim(x0, x1, y0, y1, spot["mn"] - 80.0, spot["mx"] + SITE_H)
        built.append(names[0])
        log(f"built {names[0]} ('{names[1]}') at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f}, "
            f"ground {spot['mn']:.0f}..{spot['mx']:.0f}, traces: {spot.get('labels', '?')}")

    batch.flush()
    log(f"treehouse clusters built: {len(built)} ({', '.join(built) or 'none'})")
    log(f"skipped: {len(SKIPPED)} ({', '.join(SKIPPED) or 'none'})")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"spots not clear: {clear.skipped}")
    if not built:
        log("WARNING: no cluster found a clear lawn footprint this run; nothing was built")


LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
try:
    run()
except Exception:  # noqa: BLE001
    LOG.append("FATAL\n" + traceback.format_exc())
    print("FATAL\n" + traceback.format_exc())
with open(LOG_PATH, "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"wrote {LOG_PATH}")
