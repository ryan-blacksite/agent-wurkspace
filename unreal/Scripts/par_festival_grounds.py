"""par_festival_grounds: A music festival ground in ring 3 (job 577 of the office swarm).

SWARM.md job row 577, word for word:
"| 577 | `par_festival_grounds` | A music festival ground in ring 3: a big main stage with a light rig,
a lawn, a second tent stage, food and drink rows, a lit entrance arch | `pfgx_` |
`City/Paradise/FestivalGrounds` |  | open |"

Governing text (SWARM.md, "More utopia (573-592, Dec 13): add-only", word for word):
'Ryan (Dec 13): "Apartments can't be normal apartments... absurd amenities like lagunas/wave
pools with beaches and water parks (that the user can actually go on)... And everything
beautiful! LFG" Same rules as 550-569: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing usable. Invented names, no people, no real brands, no browns on furniture,
never Ryan's tower, never inside another job's footprint, clear of every earlier hangout and
paradise job's pieces. 573, 574 and 583 join the apartment pool decks from the amenity jobs
and 553's lazy rivers without moving them; slides must be rideable (a continuous tube with a
walkable launch). 584 builds on the boulevards' pavements only, never the road. 581 goes on
the lagoon side of the bay clear of every boat lane (bay_boats, water taxis 394). 588 goes on
sand only. Every RULES.md pass holds. No final pass.'

City build-out rules (RULES.md): additions only, every spot checked clear with
`Scripts/city_clear.py`, scripts only, never move/replace/delete another job's actors. Look:
modern Dubai-style downtown, whites, light and mid greys, glass, brushed and dark metal, dark
greys and blacks, no browns, real proportions, invented names only.

What it builds (label prefix pfgx_, folder City/Paradise/FestivalGrounds; existing materials
and engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- ONE festival ground on the first fitting ring-3 block at run time (music S8/S7/S6/S5 first,
  a festival belongs with the music; then market S4/S3/S2/S1, then cinema S10/S9), centred in
  its 90 m block with room to spare, traced dry land everywhere under it, one big
  `Clearance.is_clear` box over the whole site so it never lands on another job's pieces.
- A turf festival pad with a paved central aisle and gate court, a big main stage at the
  north end facing the lawn (raised deck, back wall, roof on four truss towers, front light
  truss with par cans, LED screen wings, flown line arrays plus ground subs, deck monitors,
  mics, drum riser, amps, front barrier, FOH mix tent), and an open lawn with festoon poles.
- A second tent stage on the east side facing west (deck, six-pole fabric canopy, back wall,
  speakers, rug floor).
- Food and drink rows on both flanks (stall huts with counters, awnings, menu boards, stools;
  two bars with back bars and lit bottles), shared tables with umbrellas, bins, planters.
- A lit entrance arch at the south end with the invented festival name, ticket booths, a
  marquee board, restrooms and a water station, a perimeter fence with a gate gap, hedges,
  corner trees and bollard/lantern lights. Repeated parts are instanced (one ISM actor per
  part); point lights cast no shadows and are capped, the rest of the night glow is emissive.
  No people, no real brands, no browns.

Run in the live editor (PC session only, after the ring 3 districts it sits between):
    py "Scripts/par_festival_grounds.py"
Log: par_festival_grounds.txt next to this script. Safe to re-run: it destroys every pfgx_
actor first (after every reused asset path has been loaded, so a missing asset stops the run
before anything is destroyed) and then rebuilds on the same block.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pfgx_"
FOLDER = "City/Paradise/FestivalGrounds"

PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [LX + "M_Lifex_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "steel": [PLZ + "M_PLZ_Steel"],
    "brush": [LX + "M_Lifex_BrushedSteel"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "brass": [SF + "M_SF_BrassGold"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "red": [LX + "M_Lifex_AwningRed"],
    "rattan": [SF + "M_SF_Rattan"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "bloom": [PD + "M_ParkX_Bloom"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

FEST_NAME = "MEADOWLINE FEST"
TENT_NAME = "GROVE TENT"
BAR_NAMES = ("MEADOW BAR", "GROVE BAR")
STALLS = [
    ("SUNDAZE BITES", "cream"), ("PALM SODA", "teal"), ("NEON NOODLE", "navy"),
    ("HALO TACOS", "red"), ("COMET COFFEE", "sage"), ("LUNA LEMONADE", "cream"),
    ("ORBIT WRAPS", "teal"),
]

SITE_HX, SITE_HY = 3600.0, 3900.0   # festival pad half-extents (72 x 78 m in a 90 m block)
GRASS_HALF = 4300.0                  # grass surround (stops 2 m inside the block line)
FLAT_TOL = 400.0                     # max traced ground spread under the site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 12
CLAIM_H = 2000.0                     # clearance box height over the traced ground

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing key stops the run before anything is destroyed."""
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
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "neon", "warmstrip", "bottle", "bloom")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights."""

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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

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
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]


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
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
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
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 heights."""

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

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    try:
        z = clear.ground(x, y)
    except Exception:  # noqa: BLE001
        return None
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
def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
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
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def string_pole(f, lx, ly, z0, h=460.0):
    """A black string-light pole with a brushed cap."""
    f.cyl("fest_post", "black", lx, ly, z0, z0 + h, 3.5)
    f.cyl("fest_cap", "brush", lx, ly, z0 + h, z0 + h + 8.0, 5.0)
    f.ell("fest_finial", "brush", lx, ly, z0 + h + 14.0, 4.0, 4.0, 6.0)
    bump("festoon posts")


def bollard(f, lx, ly, z0):
    """A slim black path bollard with a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def lantern(f, lx, ly, z0):
    """A garden lantern: black post, warm glass globe, cap."""
    f.cyl("lant_base", "black", lx, ly, z0, z0 + 6.0, 14.0)
    f.cyl("lant_post", "black", lx, ly, z0 + 6.0, z0 + 170.0, 3.0)
    f.ell("lant_globe", "bulb_warm", lx, ly, z0 + 182.0, 11.0, 11.0, 12.0)
    f.cyl("lant_cap", "black", lx, ly, z0 + 192.0, z0 + 205.0, 15.0)
    bump("lanterns")


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers."""
    f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, z0 + 70.0, z0 + 72.0, 34.0)
    f.ell("pl_shrub", "leaf", lx, ly, z0 + 100.0, 34.0, 34.0, 28.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 26.0, 0.0)
        f.ell("pl_flower", rng.choice(("leaf", "bloom", "cream")), x, y, z0 + 75.0, 7.0, 7.0, 5.0)
    bump("planters")


def tree(f, rng, lx, ly, z0, s=1.0):
    """A small leafy tree: a tapered trunk with limbs and overlapping leaf clumps."""
    f.cyl("tr_trunk", "trunk", lx, ly, z0, z0 + 260.0 * s, 11.0 * s)
    f.cyl("tr_limb_a", "trunk", lx + 40.0 * s, ly, z0 + 200.0 * s, z0 + 320.0 * s, 6.0 * s)
    f.cyl("tr_limb_b", "trunk", lx - 40.0 * s, ly, z0 + 200.0 * s, z0 + 310.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 360.0, 120.0, 110.0, 90.0, "leaf"),
             (70.0, 30.0, 310.0, 80.0, 75.0, 60.0, "leaf2"),
             (-70.0, -20.0, 320.0, 85.0, 70.0, 65.0, "leaf"),
             (10.0, -60.0, 400.0, 70.0, 65.0, 55.0, "leaf2")]
    for bx, by, bz, rx, ry, rz, mk in blobs:
        f.ell("tr_crown", mk, lx + bx * s, ly + by * s, z0 + bz * s, rx * s, ry * s, rz * s,
              yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def table_set(f, rng, lx, ly, z0, umb_mk="cream"):
    """A round patio table with four stools and a market umbrella."""
    f.cyl("tb_ped", "black", lx, ly, z0, z0 + 72.0, 4.0)
    f.cyl("tb_foot", "black", lx, ly, z0, z0 + 4.0, 30.0)
    f.cyl("tb_top", "white", lx, ly, z0 + 72.0, z0 + 76.0, 70.0)
    f.cyl("tb_rim", "steel", lx, ly, z0 + 73.0, z0 + 77.0, 71.0)
    for k in range(4):
        sx, sy = rel(lx, ly, k * 90.0 + 45.0, 105.0, 0.0)
        f.cyl("tb_stool", "rattan", sx, sy, z0 + 40.0, z0 + 46.0, 22.0)
        f.cyl("tb_stool_leg", "black", sx, sy, z0, z0 + 40.0, 3.0)
    f.cyl("tb_umb_pole", "black", lx, ly, z0 + 76.0, z0 + 250.0, 2.2)
    for k in range(4):
        cx, cy = rel(lx, ly, k * 90.0, 66.0, 0.0)
        f.boxc("tb_umb_panel", umb_mk, cx, cy, z0 + 238.0 + k * 0.12, 140.0, 190.0, 2.0,
               yaw=k * 90.0, pitch=-12.0)
    f.cyl("tb_umb_finial", "brush", lx, ly, z0 + 250.0, z0 + 262.0, 3.0)
    bump("table sets")


def litter_bin(f, lx, ly, z0):
    """A dark steel litter bin with a rim."""
    f.cyl("bin_body", "darkmetal", lx, ly, z0, z0 + 88.0, 26.0)
    f.cyl("bin_rim", "black", lx, ly, z0 + 88.0, z0 + 96.0, 28.0)
    f.box("bin_slot", "black", lx, ly + 20.0, z0 + 60.0, z0 + 78.0, 30.0, 2.0)
    bump("litter bins")


def barrier_run(b, x0, y0, x1, y1, gz):
    """A crowd barrier run: steel feet, uprights and two horizontal rails with a mesh band."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 0.5:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    n = max(2, int(round(ln / 220.0)))
    for i in range(n + 1):
        d = ln * i / n
        px = x0 + math.cos(math.radians(yaw)) * d
        py = y0 + math.sin(math.radians(yaw)) * d
        b.box("bar_foot", "steel", px, py, gz + 2.0, 60.0, 12.0, 8.0, yaw=yaw)
        b.box("bar_post", "steel", px, py, gz + 60.0, 8.0, 8.0, 110.0)
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    b.box("bar_rail_top", "brush", mx, my, gz + 108.0, ln, 6.0, 6.0, yaw=yaw)
    b.box("bar_rail_mid", "brush", mx, my, gz + 70.0, ln, 5.0, 5.0, yaw=yaw)
    b.box("bar_mesh", "darkmetal", mx, my, gz + 42.0, ln, 2.0, 56.0, yaw=yaw)
    bump("barrier runs")


def fence_run(b, x0, y0, x1, y1, gz, gaps):
    """A black ranch fence between two points with gate gaps ((a0, a1) along the run)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 0.5:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    n = max(2, int(round(ln / 400.0)))
    for i in range(n + 1):
        d = ln * i / n
        if any(a0 - 60.0 <= d <= a1 + 60.0 for a0, a1 in gaps):
            continue
        px = x0 + math.cos(math.radians(yaw)) * d
        py = y0 + math.sin(math.radians(yaw)) * d
        b.box("fen_post", "black", px, py, gz + 55.0, 8.0, 8.0, 110.0)
    edges = sorted([0.0] + [v for g in gaps for v in g] + [ln])
    for a, c in zip(edges[0::2], edges[1::2]):
        if c - a < 50.0:
            continue
        mx = x0 + math.cos(math.radians(yaw)) * (a + c) / 2.0
        my = y0 + math.sin(math.radians(yaw)) * (a + c) / 2.0
        for zh in (75.0, 105.0):
            b.box("fen_rail", "black", mx, my, gz + zh, c - a, 6.0, 6.0, yaw=yaw)
    bump("fence runs")


def hedge(b, x0, y0, x1, y1, gz, gaps=()):
    """A clipped hedge between two points with soil under it."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 0.5:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    d = 0.0
    while d < ln:
        seg = min(300.0, ln - d)
        mid = d + seg / 2.0
        if any(a0 <= mid <= a1 for a0, a1 in gaps):
            d += seg
            continue
        px, py = x0 + ux * mid, y0 + uy * mid
        b.box("hdg_soil", "soil", px, py, gz - 2.0, seg, 90.0, 24.0, yaw=yaw)
        b.box("hdg_leaf", "leaf", px, py, gz + 62.0, seg + 30.0, 100.0, 110.0, yaw=yaw)
        b.box("hdg_top", "leaf2", px, py, gz + 108.0, seg, 80.0, 22.0, yaw=yaw)
        d += seg
    bump("hedges")


# ------------------------------------------------------------------ main stage
def build_main_stage(b, cx, cy, gz):
    """The big stage at the north end, facing the lawn to the south (-y)."""
    f = Frame(b, cx, cy, gz, 0.0)
    dw, dd = 2400.0, 1100.0          # deck 24 x 11 m
    dy = 3000.0                      # deck centre ly
    # deck body and walking top (one surface at 150; skirting proud of the body)
    f.box("stg_body", "concrete", 0.0, dy, 0.0, 132.0, dw, dd)
    f.box("stg_top", "black", 0.0, dy, 132.0, 150.0, dw, dd)
    f.box("stg_skirt", "darkmetal", 0.0, dy - dd / 2.0 - 1.0, 10.0, 140.0, dw - 40.0, 4.0)
    # LED nosing strip and the lit festival name on the skirt face
    f.box("stg_led", "bulb_warm", 0.0, dy - dd / 2.0 + 4.0, 118.0, 130.0, dw - 120.0, 4.0)
    f.box("stg_sign", "black", 0.0, dy - dd / 2.0 - 3.0, 40.0, 118.0, 1100.0, 8.0)
    f.text("stg_name", FEST_NAME, 0.0, dy - dd / 2.0 - 11.0, 79.0, 34.0, (255, 236, 205), yaw=270.0)
    # stage steps at both front corners (two treads down to the turf, cheek walls grounded)
    for sgn in (-1.0, 1.0):
        f.box("stg_step_a", "steel", sgn * (dw / 2.0 - 180.0), dy - dd / 2.0 - 60.0, 0.0, 100.0, 360.0, 120.0)
        f.box("stg_step_b", "steel", sgn * (dw / 2.0 - 180.0), dy - dd / 2.0 - 150.0, 0.0, 50.0, 360.0, 120.0)
        f.box("stg_rail", "brush", sgn * (dw / 2.0 - 330.0), dy - dd / 2.0 - 105.0, 0.0, 150.0, 6.0, 240.0)
    # back wall with vertical fins and a warm strip over it
    f.box("stg_back", "white", 0.0, dy + dd / 2.0 + 15.0, 150.0, 950.0, dw, 30.0)
    for i in range(13):
        px = -dw / 2.0 + 120.0 + i * ((dw - 240.0) / 12.0)
        f.box("stg_fin", "darkmetal", px, dy + dd / 2.0 - 2.0, 150.0, 952.0, 24.0, 8.0)
    f.box("stg_backstrip", "warmstrip", 0.0, dy + dd / 2.0 - 1.0, 950.0, 962.0, dw - 80.0, 4.0)
    # four truss towers at the deck corners carrying the roof (legs run to the turf
    # through the deck, so nothing floats and nothing shares a visible top face)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = sx * (dw / 2.0 - 60.0), dy + sy * (dd / 2.0 - 60.0)
            for ox, oy in ((-24.0, -24.0), (24.0, -24.0), (-24.0, 24.0), (24.0, 24.0)):
                f.box("stg_truss_leg", "steel", px + ox, py + oy, 0.0, 1150.0, 10.0, 10.0)
            for zh in (350.0, 550.0, 750.0, 950.0):
                f.box("stg_truss_ring", "steel", px, py, zh, zh + 12.0, 76.0, 76.0)
            f.box("stg_truss_cap", "black", px, py, 1150.0, 1180.0, 90.0, 90.0)
    # roof slab with overhangs, a hanging front fascia with a brass band and neon,
    # and the lit crest facing the lawn (nothing coplanar: trims tuck into each other)
    f.box("stg_roof", "white", 0.0, dy, 1150.0, 1190.0, dw + 500.0, dd + 500.0)
    f.box("stg_roof_dark", "black", 0.0, dy, 1190.0, 1212.0, dw + 520.0, dd + 520.0)
    f.box("stg_roof_fascia", "black", 0.0, dy - (dd + 500.0) / 2.0, 1050.0, 1152.0, dw + 500.0, 12.0)
    f.box("stg_roof_brass", "brass", 0.0, dy - (dd + 500.0) / 2.0 - 7.0, 1126.0, 1148.0,
          dw + 500.0, 8.0)
    f.box("stg_roof_raceway", "black", 0.0, dy - (dd + 500.0) / 2.0 - 10.0, 1076.0, 1096.0,
          dw - 600.0, 6.0)
    f.box("stg_roof_neon", "neon_pink", 0.0, dy - (dd + 500.0) / 2.0 - 15.0, 1080.0, 1092.0,
          dw - 600.0, 3.0)
    f.text("stg_crest", "MEADOWLINE", 0.0, dy - (dd + 500.0) / 2.0 - 10.0, 1010.0, 40.0,
           (255, 220, 235), yaw=270.0)
    # front light truss between the towers with par cans and two moving heads
    f.box("stg_lx_truss", "black", 0.0, dy - dd / 2.0 + 60.0, 980.0, 1040.0, dw - 120.0, 50.0)
    for i in range(8):
        px = -dw / 2.0 + 260.0 + i * ((dw - 520.0) / 7.0)
        f.box("stg_par_yoke", "black", px, dy - dd / 2.0 + 60.0, 940.0, 980.0, 24.0, 24.0)
        f.cyl("stg_par_can", "black", px, dy - dd / 2.0 + 60.0, 880.0, 940.0, 14.0)
        f.ell("stg_par_lens", "bulb_amber" if i % 2 else "glow_cool", px, dy - dd / 2.0 + 44.0,
              878.0, 11.0, 11.0, 6.0)
    for sx in (-1.0, 1.0):
        f.box("stg_mover_base", "black", sx * 700.0, dy - dd / 2.0 + 60.0, 1040.0, 1060.0, 40.0, 40.0)
        f.box("stg_mover_arm", "steel", sx * 700.0, dy - dd / 2.0 + 60.0, 1060.0, 1120.0, 16.0, 16.0)
        f.ell("stg_mover_head", "glow_white", sx * 700.0, dy - dd / 2.0 + 60.0, 1132.0, 16.0, 16.0, 12.0)
    # LED screen wings on the deck flanks (frames, glowing faces, hoods)
    for sx in (-1.0, 1.0):
        f.box("stg_screen_post", "black", sx * (dw / 2.0 + 220.0), dy - 100.0, 150.0, 700.0, 40.0, 40.0)
        f.box("stg_screen_frame", "black", sx * (dw / 2.0 + 220.0), dy - 100.0, 650.0, 1100.0, 620.0, 30.0)
        f.box("stg_screen_face", "glow_cool", sx * (dw / 2.0 + 220.0), dy - 100.0 - 17.0, 670.0, 1080.0,
              580.0, 3.0)
        f.box("stg_screen_hood", "black", sx * (dw / 2.0 + 220.0), dy - 100.0, 1100.0, 1128.0, 660.0, 60.0)
    # flown line arrays beside the screens plus ground sub stacks
    for sx in (-1.0, 1.0):
        for k in range(4):
            f.box("stg_array", "black", sx * (dw / 2.0 + 520.0), dy, 700.0 + k * 62.0, 762.0 + k * 62.0,
                  90.0, 110.0)
            f.box("stg_array_face", "darkmetal", sx * (dw / 2.0 + 520.0) - sx * 46.0, dy,
                  706.0 + k * 62.0, 756.0 + k * 62.0, 3.0, 90.0)
        f.box("stg_array_bump", "steel", sx * (dw / 2.0 + 520.0), dy, 950.0, 990.0, 60.0, 60.0)
        f.rod("stg_array_hang", "steel", sx * (dw / 2.0 + 520.0), dy + 55.0, 1065.0, 150.0, 4.0)
        f.rod("stg_array_hang_b", "steel", sx * (dw / 2.0 + 520.0), dy - 55.0, 1065.0, 150.0, 4.0)
        for k in range(2):
            f.box("stg_sub", "black", sx * (dw / 2.0 + 120.0), dy - dd / 2.0 - 200.0 - k * 130.0,
                  150.0, 260.0, 220.0, 120.0)
            f.box("stg_sub_face", "darkmetal", sx * (dw / 2.0 + 120.0), dy - dd / 2.0 - 262.0 - k * 130.0,
                  160.0, 250.0, 200.0, 3.0)
    # deck gear on the walking top (z 150): drum riser, amps, mics, monitors, keyboard
    df = f.sub(0.0, 0.0, 0.0, 150.0)
    df.box("stg_riser", "darkmetal", -600.0, dy + 250.0, 0.0, 30.0, 420.0, 300.0)
    df.box("stg_kick", "white", -600.0, dy + 250.0, 30.0, 100.0, 70.0, 70.0)
    for sx in (-520.0, -680.0):
        df.cyl("stg_cym_stand", "steel", sx, dy + 140.0, 30.0, 170.0, 2.2)
        df.cyl("stg_cym", "brass", sx, dy + 140.0, 168.0, 174.0, 28.0)
    for mx in (-200.0, 200.0, 600.0):
        df.cyl("stg_mic_pole", "steel", mx, dy - 150.0, 0.0, 165.0, 1.8)
        df.ell("stg_mic_head", "black", mx, dy - 150.0, 172.0, 6.0, 6.0, 9.0)
    for mx in (-350.0, 350.0):
        df.box("stg_monitor", "black", mx, dy - 320.0, 0.0, 28.0, 90.0, 70.0)
        df.box("stg_monitor_top", "concrete", mx, dy - 320.0, 28.0, 35.0, 70.0, 50.0)
    for sgn in (-1.0, 1.0):
        df.box("stg_amp", "black", sgn * 950.0, dy + 300.0, 0.0, 120.0, 120.0, 90.0)
        df.box("stg_amp_grille", "concrete", sgn * 950.0, dy + 238.0, 10.0, 100.0, 96.0, 3.0)
    df.box("stg_keys", "black", 500.0, dy + 150.0, 90.0, 104.0, 150.0, 95.0)
    df.box("stg_keys_stand_a", "darkmetal", 440.0, dy + 150.0, 0.0, 90.0, 8.0, 76.0)
    df.box("stg_keys_stand_b", "darkmetal", 560.0, dy + 150.0, 0.0, 90.0, 8.0, 76.0)
    # front barrier across the lawn and the FOH mix tent behind it
    barrier_run(b, cx - 1300.0, cy + 1700.0, cx + 1300.0, cy + 1700.0, gz + 8.0)
    ff = Frame(b, cx, cy + 600.0, gz, 0.0)
    ff.box("foh_slab", "concrete", 0.0, 0.0, -4.0, 6.0, 640.0, 420.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            ff.cyl("foh_post", "black", sx * 290.0, sy * 180.0, 6.0, 270.0, 4.0)
    ff.box("foh_roof", "navy", 0.0, 0.0, 270.0, 282.0, 680.0, 460.0)
    ff.box("foh_desk", "black", 0.0, 40.0, 6.0, 110.0, 420.0, 120.0)
    ff.box("foh_desk_glow", "glow_cool", 0.0, -22.0, 70.0, 100.0, 400.0, 3.0)
    ff.box("foh_rack_a", "black", -260.0, 40.0, 6.0, 150.0, 80.0, 120.0)
    ff.box("foh_rack_b", "black", 260.0, 40.0, 6.0, 150.0, 80.0, 120.0)
    ff.text("foh_sign", "MIX", 0.0, -23.0, 85.0, 16.0, (200, 220, 255), yaw=270.0)
    bump("main stages")
    f.light("stg_wash", 0.0, dy - 300.0, 900.0, 320.0, 2600.0, (190, 215, 255))
    f.light("stg_warm", 0.0, dy + 200.0, 700.0, 200.0, 1500.0, (255, 205, 150))


# ------------------------------------------------------------------ tent stage
def build_tent_stage(b, cx, cy, gz, rng):
    """The second tent stage on the east side, facing west into its side lawn."""
    f = Frame(b, cx + 2300.0, cy - 300.0, gz, 0.0)
    # deck with skirting and a rug floor (rug lips 2 cm over the deck top)
    f.box("tnt_deck", "concrete", 0.0, 0.0, 0.0, 110.0, 1400.0, 1000.0)
    f.box("tnt_top", "black", 0.0, 0.0, 110.0, 128.0, 1400.0, 1000.0)
    f.box("tnt_rug", "navy", -100.0, 0.0, 128.0, 134.0, 900.0, 700.0)
    f.box("tnt_skirt", "darkmetal", -702.0, 0.0, 10.0, 118.0, 4.0, 960.0)
    f.box("tnt_sign", "black", -706.0, 0.0, 40.0, 108.0, 8.0, 700.0)
    f.text("tnt_name", TENT_NAME, -712.0, 0.0, 74.0, 26.0, (255, 236, 205), yaw=180.0)
    # six poles and a fabric canopy with scalloped valance and a neon ridge
    for sx in (-1.0, 0.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("tnt_pole", "brush", sx * 620.0, sy * 420.0, 0.0, 620.0, 6.0)
            f.cyl("tnt_foot", "steel", sx * 620.0, sy * 420.0, 0.0, 10.0, 20.0)
    f.box("tnt_canopy", "cream", 0.0, 0.0, 620.0, 646.0, 1480.0, 1020.0)
    f.box("tnt_ridge", "neon_amber", 0.0, 0.0, 646.0, 660.0, 1480.0, 20.0)
    for sy in (-1.0, 1.0):
        for i in range(8):
            px = -700.0 + i * 200.0
            f.box("tnt_valance", "red" if i % 2 == 0 else "cream", px, sy * 510.0, 560.0, 622.0,
                  200.0, 6.0)
    # back wall with fins and a warm strip, side speaker stacks angled in
    f.box("tnt_back", "white", 702.0, 0.0, 0.0, 560.0, 30.0, 1000.0)
    for i in range(7):
        f.box("tnt_fin", "darkmetal", 684.0, -420.0 + i * 140.0, 0.0, 562.0, 8.0, 24.0)
    f.box("tnt_backstrip", "warmstrip", 685.0, 0.0, 540.0, 552.0, 4.0, 900.0)
    for sy in (-1.0, 1.0):
        sf = f.sub(-850.0, sy * 620.0, 15.0 if sy < 0 else -15.0, 0.0)
        for k in range(3):
            sf.box("tnt_spk", "black", 0.0, 0.0, k * 55.0, k * 55.0 + 55.0, 70.0, 85.0)
            sf.box("tnt_spk_face", "darkmetal", 36.0, 0.0, k * 55.0 + 8.0, k * 55.0 + 47.0, 3.0, 62.0)
    # small deck gear: keys, two mics, monitors, amps
    df = f.sub(0.0, 0.0, 0.0, 128.0)
    df.box("tnt_keys", "black", 300.0, 100.0, 90.0, 104.0, 150.0, 95.0)
    for mx in (-200.0, 100.0):
        df.cyl("tnt_mic", "steel", mx, -200.0, 0.0, 165.0, 1.8)
        df.ell("tnt_mic_head", "black", mx, -200.0, 172.0, 6.0, 6.0, 9.0)
    for mx in (-350.0, 350.0):
        df.box("tnt_mon", "black", mx, -350.0, 0.0, 28.0, 90.0, 70.0)
    df.box("tnt_amp", "black", 550.0, -300.0, 0.0, 110.0, 110.0, 80.0)
    # festoon poles round the side lawn with one span each side
    tops = []
    for px, py in ((-900.0, -800.0), (-900.0, 800.0), (900.0, -800.0), (900.0, 800.0)):
        string_pole(f, px, py, 0.0)
        tops.append((f.ox + px, f.oy + py, gz + 460.0))
    festoon(b, *tops[0], *tops[1])
    festoon(b, *tops[2], *tops[3])
    planter(f, rng, -700.0, -560.0, 0.0)
    planter(f, rng, -700.0, 560.0, 0.0)
    f.light("tnt_light", 0.0, 0.0, 560.0, 160.0, 1200.0, (255, 205, 150))
    bump("tent stages")


# ------------------------------------------------------------------ stalls, bars, tables
def build_stall(f, name, accent, yaw=0.0):
    """One food stall facing local +x of its own frame: hut, counter, awning, menu, stools."""
    sf = f.sub(0.0, 0.0, yaw, 0.0)
    sf.box("stl_slab", "concrete", 0.0, 0.0, -4.0, 6.0, 520.0, 420.0)
    sf.box("stl_base", "white", 0.0, -40.0, 6.0, 100.0, 480.0, 340.0)
    sf.box("stl_glass", "glass", 118.0, -40.0, 100.0, 220.0, 236.0, 300.0)
    for sy in (-1.0, 1.0):
        sf.box("stl_mull", "black", 118.0, -40.0 + sy * 150.0, 100.0, 220.0, 240.0, 8.0)
    sf.box("stl_back", "white", -190.0, -40.0, 6.0, 220.0, 40.0, 340.0)
    sf.box("stl_roof", "black", 0.0, -40.0, 220.0, 238.0, 560.0, 460.0)
    sf.box("stl_fascia", "black", 262.0, -40.0, 190.0, 222.0, 12.0, 440.0)
    sf.text("stl_name", name, 270.0, -40.0, 205.0, 18.0, (255, 236, 205))
    # flat awning on steel posts, butted to the fascia and hanging a valance
    sf.boxc("stl_awning", "cream", 360.0, -40.0, 246.0, 180.0, 450.0, 8.0)
    for i in range(5):
        py = -220.0 + i * 90.0
        sf.boxc("stl_awning_stripe", accent, 360.0, -40.0 + py + 45.0, 243.0, 180.0, 88.0, 8.0)
    for i in range(5):
        py = -220.0 + i * 90.0
        sf.cyl("stl_awning_post", "steel", 445.0, -40.0 + py + 45.0, 0.0, 242.0, 3.5)
    sf.box("stl_valance", accent, 449.0, -35.0, 228.0, 244.0, 3.0, 450.0)
    sf.box("stl_counter", "stone", 240.0, -40.0, 6.0, 100.0, 60.0, 380.0)
    sf.box("stl_counter_top", "white", 240.0, -40.0, 100.0, 108.0, 90.0, 400.0)
    sf.box("stl_menu", "glow_warm", 120.0, 140.0, 120.0, 200.0, 3.0, 90.0)
    for sy in (95.0, 185.0):
        sf.box("stl_menupost", "black", 120.0, sy, 6.0, 124.0, 8.0, 8.0)
    sf.text("stl_menu_text", "MENU", 123.0, 140.0, 160.0, 10.0, (60, 38, 20))
    for sy in (-140.0, 0.0, 140.0):
        sf.cyl("stl_stool", "rattan", 360.0, -40.0 + sy, 46.0, 52.0, 20.0)
        sf.cyl("stl_stool_leg", "black", 360.0, -40.0 + sy, 6.0, 46.0, 3.0)
    sf.box("stl_shelf", "steel", -160.0, -40.0, 130.0, 136.0, 40.0, 280.0)
    for i in range(5):
        sf.cyl("stl_jar", "bottle", -160.0, -150.0 + i * 55.0, 136.0, 160.0, 5.0)
    bump("stalls")


def build_bar(f, name, accent):
    """One drink bar facing local +x: stone hut, counter, back bar with lit bottles, awning."""
    bf = f.sub(0.0, 0.0, 0.0, 0.0)
    bf.box("bar_end_a", "stone", 0.0, -260.0, 0.0, 250.0, 420.0, 24.0)
    bf.box("bar_end_b", "stone", 0.0, 260.0, 0.0, 250.0, 420.0, 24.0)
    bf.box("bar_back", "stone", -198.0, 0.0, 0.0, 250.0, 24.0, 500.0)
    bf.box("bar_serve", "stone", 170.0, 0.0, 0.0, 100.0, 40.0, 500.0)
    bf.box("bar_counter", "white", 185.0, 0.0, 100.0, 110.0, 110.0, 500.0)
    bf.box("bar_led", "bulb_warm", 192.0, 0.0, 88.0, 94.0, 6.0, 480.0)
    bf.box("bar_roof", "concrete", -10.0, 0.0, 250.0, 276.0, 520.0, 580.0)
    bf.box("bar_fascia", "black", 242.0, 0.0, 222.0, 252.0, 12.0, 560.0)
    bf.box("bar_sign", "black", 253.0, 0.0, 196.0, 246.0, 8.0, 520.0)
    bf.text("bar_name", name, 258.0, 0.0, 236.0, 22.0, (255, 236, 205))
    bf.box("bar_awning", accent, 330.0, 0.0, 242.0, 250.0, 160.0, 540.0)
    for sgn in (-1.0, 1.0):
        bf.cyl("bar_awning_post", "steel", 390.0, sgn * 220.0, 0.0, 242.0, 3.5)
    for sy in (-180.0, -60.0, 60.0, 180.0):
        bf.cyl("bar_stool", "rattan", 310.0, sy, 46.0, 52.0, 20.0)
        bf.cyl("bar_stool_leg", "black", 310.0, sy, 0.0, 46.0, 3.0)
    bf.box("bar_cabinet", "darkmetal", -160.0, 0.0, 0.0, 85.0, 70.0, 460.0)
    bf.box("bar_worktop", "white", -160.0, 0.0, 85.0, 95.0, 90.0, 480.0)
    bf.box("bar_glassback", "glass", -183.0, 0.0, 96.0, 235.0, 2.0, 460.0)
    for zi in (105.0, 160.0, 215.0):
        bf.box("bar_shelf", "darkmetal", -165.0, 0.0, zi, zi + 6.0, 30.0, 420.0)
        for i in range(6):
            bf.cyl("bar_bottle", "bottle", -165.0, -175.0 + i * 70.0, zi + 6.0, zi + 30.0, 4.6)
    bf.box("bar_backled", "bulb_warm", -170.0, 0.0, 243.0, 248.0, 26.0, 460.0)
    bf.light("bar_light", 330.0, 0.0, 230.0, 60.0, 900.0)
    bump("bars")


# ------------------------------------------------------------------ entrance arch
def build_entrance(b, cx, cy, gz, rng):
    """The lit entrance arch at the south end, gate court, booths and marquee."""
    f = Frame(b, cx, cy - 3400.0, gz, 0.0)
    # gate court pavers with a stone border, proud of the turf (no coplanar faces)
    f.box("gate_court", "pave", 0.0, 0.0, 2.0, 10.0, 2000.0, 900.0)
    f.box("gate_edge_n", "stone", 0.0, 450.0, 2.0, 16.0, 2000.0, 14.0)
    f.box("gate_edge_s", "stone", 0.0, -450.0, 2.0, 16.0, 2000.0, 14.0)
    # two pylons and a truss beam with the festival name on both faces
    for sx in (-1.0, 1.0):
        f.box("arch_foot", "concrete", sx * 700.0, 0.0, -6.0, 10.0, 220.0, 220.0)
        f.box("arch_pylon", "white", sx * 700.0, 0.0, 8.0, 850.0, 160.0, 160.0)
        f.box("arch_pylon_band", "darkmetal", sx * 700.0, 0.0, 700.0, 730.0, 170.0, 170.0)
        f.box("arch_neon", "neon_cyan", sx * 700.0 - sx * 82.0, 0.0, 60.0, 680.0, 3.0, 10.0)
        planter(f, rng, sx * 700.0, 260.0, 0.0)
    f.box("arch_beam", "black", 0.0, 0.0, 848.0, 1050.0, 1540.0, 120.0)
    f.box("arch_beam_neon", "neon_pink", 0.0, -62.0, 880.0, 892.0, 1500.0, 3.0)
    f.box("arch_beam_neon_b", "neon_pink", 0.0, 62.0, 880.0, 892.0, 1500.0, 3.0)
    f.text("arch_name", FEST_NAME, 0.0, -66.0, 968.0, 44.0, (255, 240, 220), yaw=270.0)
    f.text("arch_name_b", FEST_NAME, 0.0, 66.0, 968.0, 44.0, (255, 240, 220), yaw=90.0)
    f.text("arch_sub", "RING 3  -  THREE DAYS", 0.0, -66.0, 890.0, 18.0, (255, 220, 235), yaw=270.0)
    # ticket booths flanking the court, barrier arms over the lanes
    for sx in (-1.0, 1.0):
        bf = f.sub(sx * 1150.0, 0.0, 0.0, 0.0)
        bf.box("tix_slab", "concrete", 0.0, 0.0, -4.0, 8.0, 300.0, 260.0)
        bf.box("tix_base", "white", 0.0, 0.0, 8.0, 92.0, 280.0, 240.0)
        bf.box("tix_glass", "glass", 0.0, 0.0, 92.0, 212.0, 260.0, 220.0)
        bf.box("tix_roof", "black", 0.0, 0.0, 212.0, 230.0, 320.0, 280.0)
        bf.box("tix_sign", "black", 0.0, -122.0, 230.0, 290.0, 280.0, 10.0)
        bf.text("tix_name", "TICKETS", 0.0, -129.0, 260.0, 16.0, (255, 220, 170), yaw=270.0)
        bf.light("tix_light", 0.0, 0.0, 200.0, 90.0, 500.0, (255, 215, 170))
    # marquee board west of the gate with the invented lineup (clear of the restrooms)
    mf = Frame(b, cx - 2900.0, cy - 3400.0, gz + 8.0, 0.0)
    for sx in (-1.0, 1.0):
        mf.box("mq_post", "black", sx * 260.0, 0.0, -40.0, 560.0, 24.0, 24.0)
        mf.box("mq_foot", "concrete", sx * 260.0, 0.0, -40.0, 6.0, 90.0, 90.0)
    mf.box("mq_board", "black", 0.0, 0.0, 560.0, 900.0, 700.0, 26.0)
    mf.box("mq_face", "cream", 0.0, -14.0, 570.0, 890.0, 680.0, 2.0)
    mf.box("mq_trim_top", "neon_amber", 0.0, 0.0, 900.0, 916.0, 720.0, 30.0)
    mf.box("mq_trim_bot", "neon_amber", 0.0, 0.0, 544.0, 560.0, 720.0, 30.0)
    mf.text("mq_name", FEST_NAME, 0.0, -16.0, 810.0, 20.0, (120, 20, 20), yaw=270.0)
    mf.text("mq_line1", "MEADOWLINE  +  GLASSWING", 0.0, -16.0, 740.0, 13.0, (120, 20, 20), yaw=270.0)
    mf.text("mq_line2", "+  PALM STATIC  +  VELVET COMET", 0.0, -16.0, 690.0, 13.0, (120, 20, 20), yaw=270.0)
    mf.text("mq_line3", "GATES AT NOON", 0.0, -16.0, 630.0, 13.0, (120, 20, 20), yaw=270.0)
    bump("entrance arches")


# ------------------------------------------------------------------ the lot
def build_ground(b, cx, cy, gz):
    """Soil base, grass surround, turf pad, the central aisle and the gate walk."""
    b.box("lot_soil", "soil", cx, cy, gz - 23.0, GRASS_HALF * 2.0, GRASS_HALF * 2.0, 44.0)
    b.box("lot_grass", "grass", cx, cy, gz - 1.0, GRASS_HALF * 2.0, GRASS_HALF * 2.0, 6.0)
    b.box("lot_turf", "turf", cx, cy, gz + 3.0, SITE_HX * 2.0, SITE_HY * 2.0, 10.0)
    pad = gz + 8.0
    # central aisle from the gate court to the lawn and a cross walk to the flanks
    b.box("lot_aisle", "pave", cx, cy - 875.0, pad + 0.4, 600.0, 4150.0, 0.8)
    b.box("lot_cross", "pave", cx, cy - 2300.0, pad + 1.2, 5600.0, 400.0, 0.8)
    for ex in (-1.0, 1.0):
        b.box("lot_edge", "kerb", cx + ex * 310.0, cy - 1100.0, pad + 0.4, 12.0, 4600.0, 3.0)
    for i, ay in enumerate((-2900.0, -2300.0, -1700.0, -1100.0, -500.0, 100.0, 700.0, 1300.0)):
        bollard(Frame(b, cx + 380.0, cy + ay, pad, 0.0), 0.0, 0.0, 0.0)
        bollard(Frame(b, cx - 380.0, cy + ay, pad, 0.0), 0.0, 0.0, 0.0)
    return pad


def build_festival(b, cx, cy, gz, rng, district, block):
    """Everything on the lot, in world coords round (cx, cy) with turf top gz + 8."""
    pad = build_ground(b, cx, cy, gz)
    lot = Frame(b, cx, cy, pad, 0.0)
    build_main_stage(b, cx, cy, pad)
    build_tent_stage(b, cx, cy, pad, rng)
    # west food row: four stalls facing east (+x)
    west_y = (1400.0, 600.0, -200.0, -1000.0)
    for i, wy in enumerate(west_y):
        name, accent = STALLS[i % len(STALLS)]
        sf = Frame(b, cx - 2800.0, cy + wy, pad, 0.0)
        build_stall(sf, name, accent, yaw=0.0)
    # west bar south of the stalls, facing east
    wf = Frame(b, cx - 2800.0, cy - 1800.0, pad, 0.0)
    build_bar(wf, BAR_NAMES[0], "teal")
    # east drink row: three stalls facing west (-x) south of the tent stage
    east_y = (-1400.0, -2000.0, -2600.0)
    for i, ey in enumerate(east_y):
        name, accent = STALLS[(i + 4) % len(STALLS)]
        sf = Frame(b, cx + 2800.0, cy + ey, pad, 0.0)
        build_stall(sf, name, accent, yaw=180.0)
    # east bar north of the drink row, clear of the tent deck, facing west
    ef = Frame(b, cx + 2800.0, cy + 700.0, pad, 180.0)
    build_bar(ef, BAR_NAMES[1], "navy")
    # shared tables with umbrellas between the rows and the lawn
    for i, (tx, ty) in enumerate(((-1500.0, 800.0), (-1500.0, -200.0), (-1500.0, -1200.0),
                                  (1500.0, 800.0), (1500.0, -1600.0), (600.0, -1400.0),
                                  (-600.0, -1400.0), (0.0, -2600.0))):
        table_set(lot, rng, tx, ty, 0.0, umb_mk=("cream" if i % 2 else "navy"))
    for bx, by in ((-1500.0, 300.0), (1500.0, 300.0), (-1500.0, -700.0), (1500.0, -2100.0)):
        litter_bin(lot, bx, by, 0.0)
    # lawn festoon poles: two lines across the lawn with spans
    for ex in (-1100.0, 1100.0):
        tops = []
        for py in (1500.0, 700.0, -100.0, -900.0):
            string_pole(lot, ex, py, 0.0)
            tops.append((cx + ex, cy + py, pad + 460.0))
        for a, c in zip(tops, tops[1:]):
            festoon(b, *a, *c)
    # lanterns along the cross walk
    for i, lx in enumerate((-2400.0, -1200.0, 0.0, 1200.0, 2400.0)):
        lantern(lot, lx, -2050.0, 0.0)
        if i % 2 == 0:
            lantern(lot, lx + 600.0, -2550.0, 0.0)
    # restrooms west-south, water station east-south
    rf = Frame(b, cx - 2200.0, cy - 3300.0, pad, 0.0)
    rf.box("wc_slab", "concrete", 0.0, 0.0, -4.0, 6.0, 700.0, 500.0)
    rf.box("wc_walls", "white", 0.0, 0.0, 6.0, 280.0, 660.0, 460.0)
    rf.box("wc_band", "black", 0.0, 0.0, 240.0, 258.0, 670.0, 470.0)
    rf.box("wc_roof", "black", 0.0, 0.0, 280.0, 296.0, 700.0, 500.0)
    rf.box("wc_door", "steel", 150.0, 233.0, 6.0, 216.0, 110.0, 6.0)
    rf.box("wc_door_glow", "warmstrip", 150.0, 236.0, 216.0, 226.0, 110.0, 4.0)
    rf.box("wc_vent", "steel", -180.0, 0.0, 296.0, 340.0, 60.0, 60.0)
    rf.text("wc_sign", "RESTROOMS", 0.0, 236.0, 262.0, 10.0, (220, 220, 220), yaw=90.0)
    wf2 = Frame(b, cx + 2200.0, cy - 3300.0, pad, 0.0)
    wf2.box("h2o_slab", "pave", 0.0, 0.0, 2.0, 10.0, 500.0, 300.0)
    wf2.box("h2o_body", "steel", 0.0, 0.0, 10.0, 220.0, 420.0, 120.0)
    wf2.box("h2o_face", "glass", 0.0, 62.0, 60.0, 180.0, 380.0, 3.0)
    for i in range(4):
        wf2.cyl("h2o_tap", "brush", -150.0 + i * 100.0, 80.0, 10.0, 90.0, 3.0)
        wf2.cyl("h2o_basin", "white", -150.0 + i * 100.0, 110.0, 10.0, 24.0, 22.0)
    wf2.box("h2o_strip", "glow_warm", 0.0, 64.0, 190.0, 200.0, 380.0, 2.0)
    wf2.text("h2o_sign", "WATER", 0.0, 66.0, 240.0, 14.0, (200, 230, 255), yaw=90.0)
    bump("amenities")
    # entrance arch, gate court, booths, marquee
    build_entrance(b, cx, cy, pad, rng)
    # entry aprons from the fence gates to the block's south line (paved, lipped over grass)
    for sx in (-1.0, 1.0):
        b.box("lot_apron", "pave", cx + sx * 800.0, cy - 4175.0, pad - 9.0, 700.0, 550.0, 8.0)
    # perimeter fence round the turf with gate gaps on the south for the entry lanes
    E = SITE_HX
    south_gaps = ((E - 1300.0, E - 300.0), (E + 300.0, E + 1300.0))
    fence_run(b, cx - E, cy + SITE_HY, cx + E, cy + SITE_HY, pad, [])
    fence_run(b, cx - E, cy - SITE_HY, cx + E, cy - SITE_HY, pad, [south_gaps[0], south_gaps[1]])
    fence_run(b, cx - E, cy - SITE_HY, cx - E, cy + SITE_HY, pad, [])
    fence_run(b, cx + E, cy - SITE_HY, cx + E, cy + SITE_HY, pad, [])
    # hedges inside the north and side fences
    hedge(b, cx - E + 150.0, cy + SITE_HY - 150.0, cx + E - 150.0, cy + SITE_HY - 150.0, pad)
    hedge(b, cx - E + 150.0, cy - SITE_HY + 150.0, cx - E + 150.0, cy + SITE_HY - 150.0, pad)
    hedge(b, cx + E - 150.0, cy - SITE_HY + 150.0, cx + E - 150.0, cy + SITE_HY - 150.0, pad)
    # corner trees on the grass (outside the turf, standing on the grass top)
    for i, (tx, ty) in enumerate(((-GRASS_HALF + 700.0, GRASS_HALF - 700.0),
                                  (GRASS_HALF - 700.0, GRASS_HALF - 700.0),
                                  (-GRASS_HALF + 700.0, -GRASS_HALF + 700.0),
                                  (GRASS_HALF - 700.0, -GRASS_HALF + 700.0))):
        tree(Frame(b, 0.0, 0.0, 0.0, 0.0).sub(cx + tx, cy + ty, 0.0, gz + 2.0),
             rng, 0.0, 0.0, 0.0, s=0.9 + 0.1 * (i % 3))
    planter(lot, rng, -900.0, -3150.0, 0.0)
    planter(lot, rng, 900.0, -3150.0, 0.0)
    log(f"built {FEST_NAME} festival ground on {block} ({district}) at ({cx:.0f}, {cy:.0f}, turf {pad:.0f})")


# ------------------------------------------------------------------ siting
def candidate_blocks():
    """Ring-3 blocks for the festival: music first (a festival belongs with the music),
    then market, then cinema. Rows outer-first so the ground sits at the city edge."""
    out = []
    for district, rows in (("music", ("S8", "S7", "S6", "S5")),
                           ("market", ("S4", "S3", "S2", "S1")),
                           ("cinema", ("S10", "S9"))):
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            continue
        for row in rows:
            for blk in sorted((x for x in blocks if x.endswith("-" + row)), key=OP.seed):
                out.append((district, blk))
    return out


def try_block(b, clear, district, block):
    """Try the block as the festival site. Returns (cx, cy, gz) or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    # the turf (72 x 78 m), the gate court and the entry lanes to the block's south line
    # must all stay on the block (50 cm of slack)
    if not (cx - GRASS_HALF >= x0 - 50.0 and cx + GRASS_HALF <= x1 + 50.0
            and cy - 4500.0 >= y0 - 50.0 and cy + GRASS_HALF <= y1 + 50.0):
        log(f"skip {block} ({district}): site does not fit inside the block")
        return None
    for qx, qy in ((cx - SITE_HX, cy + SITE_HY), (cx + SITE_HX, cy + SITE_HY),
                   (cx - SITE_HX, cy - SITE_HY), (cx + SITE_HX, cy - SITE_HY),
                   (cx, cy), (cx, cy + 3000.0), (cx + 2300.0, cy - 300.0),
                   (cx, cy - 3400.0), (cx - 2900.0, cy - 3400.0),
                   (cx - 2800.0, cy - 1800.0), (cx + 2800.0, cy + 700.0)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - SITE_HX, cy - SITE_HY), (cx + SITE_HX, cy - SITE_HY),
           (cx - SITE_HX, cy + SITE_HY), (cx + SITE_HX, cy + SITE_HY), (cx, cy),
           (cx, cy + 3000.0), (cx + 2300.0, cy - 300.0), (cx, cy - 3400.0),
           (cx - 2800.0, cy - 1800.0), (cx + 2800.0, cy + 700.0),
           (cx - 800.0, cy - 4175.0), (cx + 800.0, cy - 4175.0),
           (cx - GRASS_HALF + 700.0, cy + GRASS_HALF - 700.0),
           (cx + GRASS_HALF - 700.0, cy - GRASS_HALF + 700.0)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land at ({qx:.0f}, {qy:.0f})")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    # one box over the whole site (turf, gate court, entry lanes, corner trees), so the
    # festival never lands on another job's pieces and later pieces never double-book it
    if not clear.is_clear(cx - GRASS_HALF, cx + GRASS_HALF, cy - 4500.0, cy + GRASS_HALF, gz - 300.0,
                           gz + CLAIM_H, what=f"festival ground {block} ({district})"):
        return None
    return (cx, cy, gz)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    master = Batch()
    placed = None
    for district, block in candidate_blocks():
        rng = random.Random(OP.seed("pfgx-" + block))
        at = try_block(master, clear, district, block)
        if at is None:
            SKIPPED.append(f"{block} ({district})")
            continue
        cx, cy, gz = at
        site = Batch()
        snap = dict(COUNT)
        try:
            build_festival(site, cx, cy, gz, rng, district, block)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            SKIPPED.append(f"{block} ({district}) failed")
            log(f"festival FAILED on {block} ({district}), nothing from it kept: "
                f"{e}\n{traceback.format_exc()[-1200:]}")
            continue
        master.merge(site)
        clear.claim(cx - GRASS_HALF, cx + GRASS_HALF, cy - 4500.0, cy + GRASS_HALF, gz - 300.0,
                    gz + CLAIM_H)
        placed = (district, block, cx, cy)
        break
    if placed is None:
        log("no ring-3 block had room for the festival ground; nothing built")
        SKIPPED.append("all candidate blocks")

    master.flush()
    if placed is not None:
        log(f"festival ground built: 1 on {placed[1]} ({placed[0]})")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
