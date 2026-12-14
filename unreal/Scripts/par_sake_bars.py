"""par_sake_bars (SWARM.md job 1116, label prefix psb3x_, folder City/Paradise/SakeBars).

SWARM.md job table, row 1116, word for word:
"| 1116 | `par_sake_bars` | Sake bars: lantern-lit Japanese bars with wooden counters and small garden
patios | `psb3x_` | `City/Paradise/SakeBars` |  | open |"

Governing rules (RULES.md "City build-out rules", and the paradise-layer rules it points to):
add-only hangouts with their own prefix and folder, `city_clear.Clearance` before every piece, stand
on `clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. Utopia rule
(SWARM.md, Dec 13): places to hang out and talk, added on top of what is built, never tearing anything
out. The only actors destroyed are psb3x_* from a previous run of this script.

What it builds (label prefix psb3x_, folder City/Paradise/SakeBars; existing materials and engine
shapes only, no new assets, nothing hidden, nothing moved, nothing saved):
- Up to three sake bars, at most one per district, tried in order: the Night Market (ring 3,
  "market"), Old Town (ring 2, "oldtown"), the Campus (ring 3, "campus"), then the Garden District
  (ring 2, "gardens"). A site is a 30 x 24 m terrace at a block centre from `outskirts_plan.py`, at
  least 5 m inside the block line (so never on asphalt), on dry traced land varying at most 250 cm,
  fully clear of every existing actor (which includes every earlier job's pieces wherever they stand),
  and clear of the River Walk keep-out. A district with no fitting block is logged and the next is
  tried; a bar that cannot be built is skipped whole, never half-built.
- Each bar: a stone-edged terrace with a low pale-stone wall, a gate with a lit invented-name sign
  and two stone lanterns; a raked gravel garden patio with stepping stones from the gate to the bar,
  a stone water basin (tsukubai) with a bamboo spout, a cloud-pruned pine, a maple, bamboo clumps,
  moss, ferns, shrubs, and two stone benches facing the bar; and an open-fronted sake pavilion on a
  stone platform with a wooden floor: black posts, glass side and back walls with slim mullions,
  noren cloth panels across the open front, a row of hanging paper lanterns under the eave, a flat
  overhanging roof with a warm fascia glow strip and the lit bar name, a wooden counter with a pale
  stone top, brass foot rail and a warm under-strip, five stools facing the bar, tokkuri flasks and
  cups on the counter, a sake barrel at its end, and a back bar with two lit glass shelves of bottles.
Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and are capped.
No people, no real brands. Invented names only: Cedar Lantern, Moonwater, The Still Cup.

Run in the live editor (PC session only, after the ring 2 / ring 3 districts it sits between):
    py "Scripts/par_sake_bars.py"
Log: par_sake_bars.txt next to this script. Safe to re-run: it destroys every psb3x_ actor first (after
every reused asset path has been loaded, so a missing asset stops the run before anything is destroyed)
and then rebuilds the same bars on the same blocks.
Model: Muse Ember 1.1 Free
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

P = "psb3x_"
FOLDER = "City/Paradise/SakeBars"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
# Existing materials only, first choice first. Every path verified against unreal/Content/ in git
# (this worktree sparse-checks Content out, so paths were checked with `git ls-files`).
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "gravel": [BAY + "M_Bay_Sand"],
    "stone": [PL + "M_PLZ_Stone"],
    "stonedark": [PL + "M_PLZ_StoneDark"],
    "palestone": [SF + "MI_SF_PaleStone"],
    "concrete": [PL + "M_PLZ_Concrete"],
    "wood": [SF + "MI_SF_IntWood"],
    "deck": [SF + "MI_SF_Deck"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PL + "M_PLZ_DarkMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lantern": [RB + "M_RB_Lantern"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow"],
    "counterglow": [LX + "M_Lifex_CounterGlow"],
    "wire": [LX + "M_Lifex_Wire"],
    "rattan": [LX + "M_Lifex_Rattan"],
    "cloth_cream": [SF + "MI_SF_AwningCream"],
    "cloth_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "soil": [PL + "M_PLZ_Soil"],
    "water": [PL + "M_PLZ_Water"],
    "leaf": [PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [PD + "MI_ParkX_Leaf_shrub_a"],
    "pine": [PD + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "maple": [LX + "M_Lifex_FlowerRed"],
    "maplegold": [LX + "M_Lifex_BulbAmber"],
    "bark": [PD + "M_ParkX_Bark"],
    "bamboo": [PD + "MI_ParkX_Leaf_plane"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

BAR_NAMES = ["CEDAR LANTERN SAKE BAR", "MOONWATER SAKE HOUSE", "THE STILL CUP SAKE BAR"]
DISTRICT_ORDER = ["market", "oldtown", "campus", "gardens"]
SITE_W, SITE_D = 3000.0, 2400.0     # one bar's terrace, 30 x 24 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_BARS = 3
MAX_LIGHTS = 8                      # two per bar (pavilion + garden), never more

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
    """Existing materials only. A key with nothing loadable stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    log(f"materials: {len(M)} existing materials loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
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


NO_SHADOW = ("glow", "bulb", "glass", "counter", "lantern", "water", "line")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A bar builds into its own Batch, merged only
    when the whole bar succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, -90 faces -y)."""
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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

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
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock."""
    f.ell("boulder", rng.choice(("stone", "stonedark", "stone")), lx, ly, z0 + s * 0.28,
          s * rng.uniform(0.85, 1.2), s * rng.uniform(0.7, 1.05), s * rng.uniform(0.42, 0.62),
          yaw=rng.uniform(0.0, 360.0))
    bump("boulders")


def stone_lantern(f, rng, lx, ly, z0, s=1.0, lit=True):
    """A Japanese stone lantern (toro): base, stem, firebox with warm panes, cap and jewel."""
    f.cyl("toro_base", "stone", lx, ly, z0, z0 + 22.0 * s, 30.0 * s)
    f.cyl("toro_stem", "stone", lx, ly, z0 + 20.0 * s, z0 + 92.0 * s, 12.0 * s)
    f.box("toro_box", "stone", lx, ly, z0 + 92.0 * s, z0 + 132.0 * s, 44.0 * s, 44.0 * s)
    if lit:
        for dx, dy in ((22.5 * s, 0.0), (-22.5 * s, 0.0), (0.0, 22.5 * s), (0.0, -22.5 * s)):
            if dx:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      3.0, 20.0 * s)
            else:
                f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                      20.0 * s, 3.0)
        f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def niwaki(f, rng, lx, ly, z0, s=1.0):
    """A cloud-pruned pine: leaning trunk with layered foliage pads."""
    lean = rng.uniform(0.0, 360.0)
    tx, ty = rel(0.0, 0.0, lean, 26.0 * s, 0.0)
    f.cyl("pine_trunk", "bark", lx, ly, z0 - 6.0, z0 + 150.0 * s, 16.0 * s)
    f.cyl("pine_limb", "bark", lx + tx, ly + ty, z0 + 130.0 * s, z0 + 210.0 * s, 9.0 * s)
    pads = [(0.0, 0.0, 215.0, 95.0, 80.0), (55.0, 30.0, 175.0, 70.0, 60.0), (-50.0, -25.0, 180.0, 62.0, 55.0)]
    for i, (dx, dy, hz, rx, ry) in enumerate(pads):
        px, py = rel(0.0, 0.0, lean, dx * s, 0.0)
        qx, qy = lx + tx * (0.4 + 0.2 * i) + px, ly + ty * (0.4 + 0.2 * i) + dy * s
        f.ell("pine_pad", "pine", qx, qy, z0 + hz * s, rx * s, ry * s, 16.0 * s,
              yaw=rng.uniform(0.0, 360.0))
        f.ell("pine_pad_top", "leaf", qx, qy, z0 + (hz + 10.0) * s, rx * 0.7 * s, ry * 0.7 * s,
              10.0 * s, yaw=rng.uniform(0.0, 360.0))
    bump("pines")


def maple(f, rng, lx, ly, z0, s=1.0):
    """A Japanese maple: slim dark trunk and red/gold foliage."""
    f.cyl("maple_trunk", "bark", lx, ly, z0 - 4.0, z0 + 190.0 * s, 10.0 * s)
    f.cyl("maple_limb_a", "bark", lx, ly, z0 + 150.0 * s, z0 + 240.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 260.0, 110.0), (70.0, 40.0, 220.0, 70.0), (-65.0, -30.0, 225.0, 66.0),
             (10.0, -60.0, 205.0, 55.0)]
    for dx, dy, hz, r in blobs:
        f.ell("maple_leaf", rng.choice(("maple", "maple", "maplegold")),
              lx + dx * s, ly + dy * s, z0 + hz * s, r * s, r * 0.85 * s, r * 0.55 * s,
              yaw=rng.uniform(0.0, 360.0))
    bump("maples")


def bamboo_clump(f, rng, lx, ly, z0, s=1.0, n=7):
    """A bamboo clump: rattan canes with green leaf tops."""
    for _ in range(n):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 40.0) * s, 0.0)
        h = rng.uniform(220.0, 380.0) * s
        f.cyl("bamboo_cane", "rattan", lx + dx, ly + dy, z0 - 3.0, z0 + h, rng.uniform(2.2, 3.4))
        f.ell("bamboo_top", "bamboo", lx + dx, ly + dy, z0 + h - 12.0, rng.uniform(18.0, 28.0),
              rng.uniform(18.0, 28.0), rng.uniform(12.0, 18.0), yaw=a)
    bump("bamboo clumps")


def moss_mound(f, rng, lx, ly, z0, s=1.0):
    f.ell("moss", "pine", lx, ly, z0 + 2.0, rng.uniform(40.0, 80.0) * s,
          rng.uniform(35.0, 70.0) * s, rng.uniform(7.0, 13.0) * s, yaw=rng.uniform(0.0, 360.0))
    bump("moss mounds")


def fern_clump(f, rng, lx, ly, z0, s=1.0):
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 20.0) * s, 0.0)
        f.ell("fern", rng.choice(("leaf", "leaf2", "pine")), lx + dx, ly + dy,
              z0 + rng.uniform(10.0, 22.0) * s, rng.uniform(16.0, 26.0) * s,
              rng.uniform(16.0, 26.0) * s, rng.uniform(8.0, 13.0) * s, yaw=a)
    bump("ferns")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone bench facing local +x of its turn: two supports and a slab seat, sage sit pad."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 60.0, 190.0)
    bf.box("bench_pad", "cushion_sage", 0.0, 0.0, z0 + 54.0, z0 + 60.0, 52.0, 170.0)
    bump("benches")


# ------------------------------------------------------------------ site pieces
# Local layout (cm, site centre origin; bar pavilion north at +y, gate south at -y):
# terrace 3000 x 2400 (x by y); pavilion centre (0, +620), 1700 x 760; garden patio south of it.
PAV_CY = 620.0
PAV_W, PAV_D = 1700.0, 760.0
GRAVEL_X0, GRAVEL_X1 = -1250.0, 1250.0
GRAVEL_Y0, GRAVEL_Y1 = -1000.0, 120.0


def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The stone-edged terrace: a body from below grade and a grass skin on top."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 1.0) / 2.0, 2 * hw, 2 * hd, pz - 1.0 - foot)
    f.b.box("terrace_grass", "grass", cx, cy, pz + 1.0, 2 * hw, 2 * hd, 2.0)
    pz_top = pz + 2.0
    # stone kerb ring on the terrace edge (the south run leaves the gate gap x -250..250)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        f.b.box("kerb", "stonedark", cx + lx, cy + ly, pz_top + 11.0, sx, sy, 22.0)
    f.b.box("kerb_s_w", "stonedark", cx + (-hw - 250.0) / 2.0, cy - hd + 15.0, pz_top + 11.0,
            hw - 250.0, 30.0, 22.0)
    f.b.box("kerb_s_e", "stonedark", cx + (250.0 + hw) / 2.0, cy - hd + 15.0, pz_top + 11.0,
            hw - 250.0, 30.0, 22.0)
    return pz_top


def build_wall_gate(f, cx, cy, pz, hw, hd, name, rng):
    """The pale stone garden wall with a dark cap, and the entry gate with sign and lanterns."""
    wx0, wx1, wy0, wy1 = cx - hw + 60.0, cx + hw - 60.0, cy - hd + 60.0, cy + hd - 60.0
    for (x0, y0, x1, y1) in ((wx0, wy1 - 40.0, wx1, wy1), (wx0, wy0, wx1, wy0 + 40.0),
                             (wx0, wy0, wx0 + 40.0, wy1), (wx1 - 40.0, wy0, wx1, wy1)):
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if y0 == wy0 and x1 - x0 > 500.0:
            # south wall in two runs, leaving the gate gap x -250..250
            for gx0, gx1 in ((wx0, cx - 250.0), (cx + 250.0, wx1)):
                gx = (gx0 + gx1) / 2.0
                f.b.box("wall", "palestone", gx, my, pz + 65.0, gx1 - gx0, 40.0, 130.0)
                f.b.box("wall_cap", "stonedark", gx, my, pz + 137.0, gx1 - gx0 + 8.0, 52.0, 14.0)
        else:
            if y1 - y0 < x1 - x0:
                capx, capy = (x1 - x0) + 8.0, y1 - y0
            else:
                capx, capy = x1 - x0, (y1 - y0) + 8.0
            f.b.box("wall", "palestone", mx, my, pz + 65.0, x1 - x0, y1 - y0, 130.0)
            f.b.box("wall_cap", "stonedark", mx, my, pz + 137.0, capx, capy, 14.0)
    # gate pillars and beam over the gap, sign facing the arriving visitor (south, -y)
    for gx in (cx - 250.0, cx + 250.0):
        f.b.box("gate_pillar", "stone", gx, wy0 + 20.0, pz + 130.0, 56.0, 56.0, 260.0)
        f.b.box("gate_cap", "stonedark", gx, wy0 + 20.0, pz + 269.0, 76.0, 76.0, 18.0)
        stone_lantern(f, rng, gx, wy0 + 130.0, pz, 0.8)
    f.b.box("gate_beam", "darkmetal", cx, wy0 + 20.0, pz + 268.0, 560.0, 20.0, 20.0)
    f.b.box("gate_sign", "black", cx, wy0 + 20.0, pz + 201.0, 300.0, 10.0, 50.0)
    f.b.text("gate_name", name, cx, wy0 + 13.0, pz + 201.0, -90.0, 26.0, (255, 244, 224))
    f.b.box("gate_step", "stone", cx, wy0 + 20.0, pz + 0.5, 500.0, 120.0, 5.0)
    bump("gates")


def build_garden(f, rng, cx, cy, pz):
    """The gravel garden patio: raked gravel, stepping path, water basin, pines, maple, bamboo,
    benches facing the bar, stone lanterns and warm garden light."""
    gx, gw = (GRAVEL_X0 + GRAVEL_X1) / 2.0, GRAVEL_X1 - GRAVEL_X0
    gy, gd = (GRAVEL_Y0 + GRAVEL_Y1) / 2.0, GRAVEL_Y1 - GRAVEL_Y0
    f.b.box("gravel_bed", "gravel", cx + gx, cy + gy, pz + 4.0, gw, gd, 8.0)
    gt = pz + 8.0
    y = GRAVEL_Y0 + 20.0
    while y <= GRAVEL_Y1 - 10.0:      # rake lines along x, tops just proud of the gravel
        f.b.box("rake_line", "stonedark", cx + gx, cy + y, gt + 0.6, gw - 60.0, 3.0, 1.2)
        y += 30.0
        bump("rake lines")
    n = max(3, int(gw / 220.0))
    for i in range(n):
        ex = GRAVEL_X0 + 60.0 + (gw - 120.0) * i / max(1, n - 1)
        for ey in (GRAVEL_Y0 + 24.0, GRAVEL_Y1 - 24.0):
            f.b.ell("gravel_edge", "stone", cx + ex, cy + ey, gt + 2.0,
                    rng.uniform(14.0, 22.0), rng.uniform(12.0, 20.0), rng.uniform(5.0, 8.0),
                    yaw=rng.uniform(0.0, 360.0))
    # stepping stones: gate (south) to the pavilion front, with a gentle jog past the basin
    def stepping_run(pts):
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            seg = math.hypot(bx - ax, by - ay)
            steps = max(1, int(seg / 70.0))
            for k in range(steps):
                t = (k + 0.5) / steps
                sx = ax + (bx - ax) * t + rng.uniform(-8.0, 8.0)
                sy = ay + (by - ay) * t + rng.uniform(-8.0, 8.0)
                f.b.cyl("stepping", "palestone", cx + sx, cy + sy, pz + 6.5, 5.0,
                        rng.uniform(34.0, 46.0), yaw=rng.uniform(0.0, 360.0))
                bump("stepping stones")

    stepping_run([(0.0, -1080.0), (0.0, -500.0), (-180.0, -150.0), (0.0, 180.0)])
    # tsukubai water basin west of the path: stone bowl, still water, bamboo spout on a post
    bx, by = -750.0, -550.0
    f.b.box("basin_slab", "stone", cx + bx, cy + by, pz + 9.0, 130.0, 130.0, 10.0)
    f.b.cyl("basin_bowl", "stonedark", cx + bx, cy + by, pz + 32.0, 46.0, 45.0)
    f.b.cyl("basin_water", "water", cx + bx, cy + by, pz + 52.0, 4.0, 34.0)
    bf = Frame(f.b, cx + bx - 90.0, cy + by, pz, 0.0)
    bf.cyl("basin_post", "rattan", 0.0, 0.0, 0.0, 95.0, 5.0)
    bf.rod("basin_spout", "rattan", 45.0, 0.0, 88.0, 110.0, 4.0, roll=90.0)
    for (lx, ly) in ((-820.0, -430.0), (-680.0, -660.0)):
        boulder(f, rng, cx + lx, cy + ly, gt, 45.0)
    # planting: pine west, maple east, bamboo at the north corners, moss and ferns, gate shrubs
    niwaki(f, rng, cx - 1100.0, cy - 150.0, pz, 1.1)
    maple(f, rng, cx + 1120.0, cy - 350.0, pz, 0.9)
    bamboo_clump(f, rng, cx - 1150.0, cy + 1020.0, pz, 0.9)
    bamboo_clump(f, rng, cx + 1150.0, cy + 1020.0, pz, 0.85)
    bamboo_clump(f, rng, cx + 1250.0, cy - 850.0, pz, 0.8)
    for (mx, my) in ((-950.0, -50.0), (980.0, -150.0), (-350.0, -950.0), (700.0, -900.0)):
        moss_mound(f, rng, cx + mx, cy + my, gt, rng.uniform(0.8, 1.2))
    for (fx, fy) in ((-1000.0, -450.0), (1000.0, -650.0)):
        fern_clump(f, rng, cx + fx, cy + fy, gt, 1.0)
    for sx in (-1.0, 1.0):       # soil discs and shrubs inside the gate
        f.b.cyl("gate_soil", "soil", cx + sx * 420.0, cy - 1020.0, pz + 4.0, 8.0, 62.0)
        f.b.ell("gate_shrub", "shrub", cx + sx * 420.0, cy - 1020.0, pz + 34.0, 52.0, 48.0, 30.0,
                yaw=rng.uniform(0.0, 360.0))
    stone_bench(f, cx - 500.0, cy - 780.0, gt, 90.0)      # facing the bar to the north
    stone_bench(f, cx + 500.0, cy - 780.0, gt, 90.0)
    stone_lantern(f, rng, cx - 300.0, cy - 450.0, gt, 0.85)   # by the path, clear of the stones
    stone_lantern(f, rng, cx + 300.0, cy + 40.0, gt, 0.85)
    f.light("garden_light", cx, cy - 420.0, pz + 190.0, 280.0, 1100.0, (255, 210, 160))
    bump("garden patios")


def paper_lantern(pf, lx, ly, ztop):
    """A hanging paper lantern: cord, caps, warm ribbed body."""
    pf.cyl("paper_cord", "wire", lx, ly, ztop - 22.0, ztop, 1.0)
    pf.cyl("paper_cap", "black", lx, ly, ztop - 30.0, ztop - 22.0, 9.0)
    pf.ell("paper_lantern", "lantern", lx, ly, ztop - 48.0, 15.0, 15.0, 19.0)
    pf.cyl("paper_base", "black", lx, ly, ztop - 70.0, ztop - 66.0, 7.0)
    bump("paper lanterns")


def build_pavilion(f, rng, cx, cy, pz, bar_name):
    """The sake pavilion: stone platform, wooden floor, black posts, glass sides and back,
    open front with noren panels and paper lanterns, wooden counter with stools, back bar."""
    px, py = cx, cy + PAV_CY
    hw, hd = PAV_W / 2.0, PAV_D / 2.0
    pf = Frame(f.b, px, py, pz, 0.0)
    pf.box("pav_platform", "stone", 0.0, 0.0, -30.0, 6.0, PAV_W + 120.0, PAV_D + 120.0)
    pf.box("pav_floor", "wood", 0.0, 0.0, 6.0, 10.0, PAV_W + 40.0, PAV_D + 40.0)
    ft = 10.0
    # deck to the south, joining the garden path
    pf.box("pav_deck", "deck", 0.0, -(hd + 90.0), -4.0, 4.0, PAV_W - 100.0, 180.0)
    # posts: corners and mid-spans on all four sides
    for gx in (-hw, -hw / 2.0, 0.0, hw / 2.0, hw):
        for gy in (-hd, hd):
            pf.box("pav_post", "black", gx, gy, ft, ft + 260.0, 14.0, 14.0)
    for gy in (0.0,):            # side mid-span posts (corners already posted by the rows above)
        for gx in (-hw, hw):
            pf.box("pav_post_side", "black", gx, gy, ft, ft + 260.0, 14.0, 14.0)
    for gy in (-hd, hd):
        pf.box("pav_sill", "darkmetal", 0.0, gy, ft, ft + 10.0, PAV_W, 8.0)
        pf.box("pav_head", "darkmetal", 0.0, gy, ft + 250.0, ft + 260.0, PAV_W, 8.0)
        x = -hw + 62.5
        while x < hw - 30.0:      # slim vertical mullions
            pf.box("pav_mullion", "darkmetal", x, gy, ft + 10.0, ft + 250.0, 6.0, 6.0)
            x += 125.0
    # north wall: full glass, set 2 cm inside the bars. South face stays open (noren + lanterns).
    pf.box("pav_glass_n", "glass", 0.0, hd - 2.0, ft + 10.0, ft + 250.0, PAV_W - 8.0, 2.0)
    for gx in (-hw, hw):
        pf.box("pav_sill_e", "darkmetal", gx, 0.0, ft, ft + 10.0, 8.0, PAV_D)
        pf.box("pav_head_e", "darkmetal", gx, 0.0, ft + 250.0, ft + 260.0, 8.0, PAV_D)
        pf.box("pav_glass_e", "glass", gx + (2.0 if gx < 0 else -2.0), 0.0, ft + 10.0, ft + 250.0,
               2.0, PAV_D - 8.0)
        y = -hd + 62.5
        while y < hd - 30.0:
            pf.box("pav_mullion_e", "darkmetal", gx, y, ft + 10.0, ft + 250.0, 6.0, 6.0)
            y += 125.0
    # roof: thin slab with a deep overhang, dark fascia, warm underglow strips on both long edges
    pf.box("pav_roof", "concrete", 0.0, 0.0, ft + 260.0, ft + 278.0, PAV_W + 220.0, PAV_D + 220.0)
    pf.box("pav_fascia", "black", 0.0, 0.0, ft + 244.0, ft + 260.0, PAV_W + 200.0, PAV_D + 200.0)
    f.b.box("pav_glowstrip_s", "glow", px, py - (hd + 96.0), pz + ft + 242.0, PAV_W - 60.0, 3.0, 4.0)
    f.b.box("pav_glowstrip_n", "glow", px, py + (hd + 96.0), pz + ft + 242.0, PAV_W - 60.0, 3.0, 4.0)
    # noren rod and cloth panels across the open front (centre gap is the entry)
    pf.rod("noren_rod", "rattan", 0.0, -(hd + 12.0), ft + 196.0, PAV_W - 120.0, 2.2, pitch=90.0)
    for i, nx in enumerate((-600.0, -300.0, 300.0, 600.0)):
        mk = "cloth_cream" if i % 2 == 0 else "cloth_navy"
        pf.box("noren", mk, nx, -(hd + 12.0), ft + 118.0, ft + 194.0, 240.0, 3.0)
        bump("noren panels")
    # paper lanterns: five under the south eave, two over the counter inside
    for lx in (-640.0, -320.0, 0.0, 320.0, 640.0):
        paper_lantern(pf, lx, -(hd + 70.0), ft + 244.0)
    for lx in (-280.0, 280.0):
        paper_lantern(pf, lx, -140.0, ft + 250.0)
    # wooden counter along the inside of the open front, pale stone top, brass rail, warm strip
    pf.box("bar_body", "wood", 0.0, -140.0, ft, ft + 96.0, 1000.0, 60.0)
    pf.box("bar_top", "palestone", 0.0, -140.0, ft + 96.0, ft + 104.0, 1020.0, 78.0)
    pf.box("bar_rail", "brass", 0.0, -174.0, ft + 20.0, ft + 26.0, 980.0, 5.0)
    for bx in (-300.0, 0.0, 300.0):      # rail brackets back to the counter body (no floating rail)
        pf.box("bar_bracket", "brass", bx, -176.0, ft + 20.0, ft + 24.0, 6.0, 14.0)
    pf.box("bar_glow", "counterglow", 0.0, -171.5, ft + 90.0, ft + 94.0, 980.0, 3.0)
    for k in range(5):
        sx = -400.0 + k * 200.0
        pf.cyl("bar_seat", "cushion_navy", sx, -265.0, ft + 44.0, ft + 52.0, 19.0)
        pf.cyl("bar_pole", "black", sx, -265.0, ft, ft + 46.0, 3.0)
        pf.cyl("bar_base", "black", sx, -265.0, ft, ft + 4.0, 20.0)
        pf.cyl("bar_cup", "cushion_cream", sx, -150.0, ft + 104.0, ft + 110.0, 4.0)
    for tx in (-320.0, 0.0, 320.0):      # tokkuri flasks on the counter
        pf.cyl("tokkuri", "glass", tx, -125.0, ft + 104.0, ft + 120.0, 6.0)
        pf.cyl("tokkuri_neck", "glass", tx, -125.0, ft + 120.0, ft + 126.0, 2.6)
    # sake barrel at the east end of the counter, dark bands round it
    pf.cyl("sake_barrel", "wood", 640.0, -140.0, ft, ft + 54.0, 30.0)
    pf.cyl("barrel_band_a", "darkmetal", 640.0, -140.0, ft + 10.0, ft + 15.0, 31.5)
    pf.cyl("barrel_band_b", "darkmetal", 640.0, -140.0, ft + 40.0, ft + 45.0, 31.5)
    pf.cyl("barrel_top", "palestone", 640.0, -140.0, ft + 54.0, ft + 58.0, 28.0)
    # back bar along the north wall: dark panel, foliage backing, two lit glass shelves of bottles
    pf.box("back_panel", "black", 0.0, hd - 28.0, ft, ft + 220.0, 1000.0, 10.0)
    pf.box("back_green", "leaf", 0.0, hd - 22.0, ft + 30.0, ft + 210.0, 980.0, 3.0)
    for k in range(2):
        sz = ft + 80.0 + k * 60.0
        pf.box("back_shelf", "glass", 0.0, hd - 48.0, sz, sz + 4.0, 960.0, 30.0)
        pf.box("back_glow", "shelfglow", 0.0, hd - 40.0, sz + 4.5, sz + 6.0, 940.0, 20.0)
        for j in range(9):
            bx = -400.0 + j * 100.0 + rng.uniform(-8.0, 8.0)
            bh = rng.uniform(18.0, 28.0)
            pf.cyl("bottle", rng.choice(("bottle", "bottle", "glass", "bulb_amber")), bx, hd - 48.0,
                   sz + 4.0, sz + 4.0 + bh, rng.uniform(3.2, 4.4))
            bump("back bottles")
    # menu board on the west glass wall inside, facing east into the room
    pf.box("menu_board", "black", -(hw - 16.0), -60.0, ft + 110.0, ft + 168.0, 4.0, 130.0)
    pf.text("menu_text", "SAKE LIST", -(hw - 8.0), -60.0, ft + 148.0, 11.0, (255, 226, 180), yaw=0.0)
    # lit fascia name over the open front, facing the garden (south)
    pf.box("pav_sign_panel", "black", 0.0, -(hd + 104.0), ft + 196.0, ft + 248.0, 720.0, 8.0)
    pf.text("pav_name", bar_name, 0.0, -(hd + 112.0), ft + 222.0, 28.0, (255, 244, 224), yaw=-90.0)
    pf.light("pav_light", 0.0, 0.0, ft + 200.0, 460.0, 1200.0, (255, 205, 150))
    bump("sake pavilions")


# ------------------------------------------------------------------ one bar on one block
def try_block(b, clear, block, district, bar_name, rng):
    """Try the block's centre as a sake-bar site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"sake bar {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        pz = build_platform(f, cx, cy, gz, foot, hw, hd)
        build_wall_gate(f, cx, cy, pz, hw, hd, bar_name, rng)
        build_garden(f, rng, cx, cy, pz)
        build_pavilion(f, rng, cx, cy, pz, bar_name)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"bar FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {bar_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_BARS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("psb3x-" + block))
            bar_name = BAR_NAMES[len(built) % len(BAR_NAMES)]
            at = try_block(batch, clear, block, district, bar_name, rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a sake bar")
        else:
            log(f"{district}: sake bar placed ({len(built)}/{MAX_BARS})")

    batch.flush()
    log(f"sake bars built: {len(built)}/{MAX_BARS} " +
        (", ".join(f"{BAR_NAMES[i % len(BAR_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} sake bar(s) built; job 1116 asks for sake bars (every district "
            "was tried; see the skip lines above)")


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
