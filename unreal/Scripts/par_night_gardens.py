"""par_night_gardens: night gardens in the estates (SWARM.md job 706).

SWARM.md job table, row 706, word for word:
"| 706 | `par_night_gardens` | Night gardens in the estates: lit pathways, glowing planters, a reflecting pool with floating lights, benches, a tea pavilion | `pnghx_` | `City/Paradise/NightGardens` |  | open |"

SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)", the intro that governs
this job, word for word: "697-716 are add-only hangouts for every family, with the same rules
as 650-669: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces. ...
Every RULES.md pass holds. No final pass."

What it builds (label prefix pnghx_, folder City/Paradise/NightGardens; engine shapes and
existing materials only, no new assets, nothing hidden, nothing removed except its own
prefix): up to two walled night gardens in The Estates (ring 3 north-west, district
"estates", blocks H-K x N8-N9). Each garden is a stone-edged lawn terrace with a lit paver
loop path, a still reflecting pool with floating lights and lily pads, glowing planters,
stone benches, garden trees and white night-blooming flowers, stone lanterns, a festoon-lit
wire over the loop, an entry with piers and a lit name sign, and an open tea pavilion with
a low stone table, floor cushions and a hanging lantern. Invented names only ("GARDEN OF
LANTERNS", "NIGHT BLOOM GARDEN", "MOONVIEW TEA HOUSE", "FIREFLY TEA HOUSE"). No people,
no real brands, no browns on furniture (pale stone, dark metal, brass, cream/sage/navy
cloth). Point lights cast no shadows and are capped at five per garden; the rest of the
night glow is emissive.

Where (nothing guessed): the estates' blocks from district_plan.theme_blocks("estates").
The estate_park block is found by replaying r3_estates.assign_uses exactly (same THEMES
shares, same outskirts_plan.seed, same centre); that only chooses which block to try first.
Every garden site is one lawn quadrant of that block first (offsets +-2650, clear of the
fountain plaza, hedges, walks and allee trees by geometry), then quadrant sites on the
other estates blocks, each ground-sampled (all dry land, spread at most FLAT_TOL) and fully
checked with Clearance (site plus margin, full height) before anything is built, then
claimed. A blocked or steep candidate is skipped and logged; a district with no room logs
that and the script ends cleanly with what it did build.

Run in the live editor (PC session only, after the ring 3 district job 193):
    py "Scripts/par_night_gardens.py"
Log: par_night_gardens.txt next to this script. Safe to re-run: it loads every material
first (so a missing asset stops the run before anything is destroyed), then destroys every
pnghx_ actor and rebuilds the same gardens on the same blocks.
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

P = "pnghx_"
FOLDER = "City/Paradise/NightGardens"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path verified under unreal/Content/ on this branch.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stonedark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "palestone": [SF + "M_SF_PaleStone", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", LX + "M_Lifex_LeafA"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_c"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_Bloom"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

GARDENS = [
    {"name": "GARDEN OF LANTERNS", "tea": "MOONVIEW TEA HOUSE"},
    {"name": "NIGHT BLOOM GARDEN", "tea": "FIREFLY TEA HOUSE"},
]

SITE_W, SITE_D = 2000.0, 1600.0   # one garden terrace, 20 x 16 m
FLAT_TOL = 200.0                  # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 10                   # five shadowless point lights per garden, two gardens
WANT = 2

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


NO_SHADOW = ("glow", "bulb", "glass", "lantern", "water", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A garden builds into its own Batch, merged only
    when the whole garden succeeds.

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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


# ------------------------------------------------------------------ r3_estates.assign_uses replayed
# Copied exactly (same THEMES shares, same outskirts_plan.seed, same centre rule) so the
# estate_park block is predicted on the same block r3_estates built it on. The prediction
# only chooses which block to try first; every placement still passes Clearance, so a wrong
# prediction loses a garden instead of building through something.
def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least;
    the rest by largest remainder), placed by a fixed seed. The club is forced onto the block
    nearest the district centre, the gatehouse onto the N8 block nearest the centre's x."""
    mix = DP.THEMES["estates"]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed("estates-uses")).shuffle(uses)
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    club = min(blocks, key=lambda bl: math.hypot((OP.block(bl)[0] + OP.block(bl)[1]) / 2.0 - centre[0],
                                                 (OP.block(bl)[2] + OP.block(bl)[3]) / 2.0 - centre[1]))
    if out.get(club) != "country_club":
        other = next(bl for bl in out if out[bl] == "country_club")
        out[club], out[other] = "country_club", out[club]
    n8 = [bl for bl in blocks if bl.endswith("-N8")]
    gate = min(n8, key=lambda bl: abs((OP.block(bl)[0] + OP.block(bl)[1]) / 2.0 - centre[0]))
    if out.get(gate) != "gatehouse" and gate != club:
        other = next(bl for bl in out if out[bl] == "gatehouse")
        out[gate], out[other] = "gatehouse", out[gate]
    return out, counts


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def garden_tree(f, rng, lx, ly, z0, h):
    """A small garden tree: a tapering trunk, four limbs, and a layered crown of overlapping
    leaf masses with white night blooms (never one smooth ball)."""
    r0 = 11.0 + h / 130.0
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.28
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.sub(lx + dx, ly + dy, yaw=a, z=z0 + h * 0.52).boxc("tree_limb", "bark", 0.0, 0.0, 0.0,
                                                            ln, r0 * 0.76, r0 * 0.76)
    crown = h * 0.30
    for _ in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.60) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.60)
        f.ell("tree_crown", rng.choice(("leaf", "leaf", "leaf2")), lx + dx, ly + dy, zc,
              s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", "leaf", lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    for _ in range(6):      # white night blooms riding on the crown
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.3, 0.85) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        f.ell("night_bloom", "flowerwhite", lx + dx, ly + dy, z0 + h * rng.uniform(0.7, 0.95),
              rng.uniform(6.0, 10.0), rng.uniform(6.0, 10.0), rng.uniform(5.0, 8.0))
    bump("trees")


def shrub_cluster(f, rng, lx, ly, z0, s=1.0):
    """A clipped shrub as three overlapping flattened masses, never one smooth ball."""
    for (dx, dy, r) in ((0.0, 0.0, 40.0), (33.0, 12.0, 30.0), (-29.0, -9.0, 26.0)):
        px, py = rel(0.0, 0.0, rng.uniform(0.0, 360.0), dx * s, dy * s)
        f.ell("shrub", rng.choice(("shrub", "leaf", "leaf2")), lx + px, ly + py,
              z0 + r * 0.45 * s, r * s, r * 0.85 * s, r * 0.55 * s, yaw=rng.uniform(0.0, 360.0))
    bump("shrubs")


def stone_bench(f, lx, ly, z0, yaw):
    """A pale stone garden bench, 1.9 m, facing local +x of its turn: two block legs and a
    seat slab with a warmer top course."""
    bf = f.sub(lx, ly, yaw, z=z0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, 0.0, 42.0, 40.0, 30.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, 42.0, 54.0, 60.0, 190.0)
    bf.box("bench_top", "white", 0.0, 0.0, 54.0, 57.0, 56.0, 186.0)
    bump("benches")


def stone_lantern(f, rng, lx, ly, z0, s=1.0):
    """A stone garden lantern (toro): base, stem, firebox with warm panes, cap and jewel."""
    f.cyl("toro_base", "stone", lx, ly, z0, z0 + 22.0 * s, 30.0 * s)
    f.cyl("toro_stem", "stone", lx, ly, z0 + 20.0 * s, z0 + 92.0 * s, 12.0 * s)
    f.box("toro_box", "stone", lx, ly, z0 + 92.0 * s, z0 + 132.0 * s, 44.0 * s, 44.0 * s)
    for dx, dy in ((22.5 * s, 0.0), (-22.5 * s, 0.0), (0.0, 22.5 * s), (0.0, -22.5 * s)):
        if dx:
            f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                  3.0, 20.0 * s)
        else:
            f.box("toro_pane", "lantern", lx + dx, ly + dy, z0 + 100.0 * s, z0 + 124.0 * s,
                  20.0 * s, 3.0)
    # panes sit just proud of the firebox faces (box is 44 wide, panes at +-22.5)
    f.ell("toro_glow", "bulb", lx, ly, z0 + 112.0 * s, 8.0 * s, 8.0 * s, 8.0 * s)
    f.box("toro_cap", "stonedark", lx, ly, z0 + 132.0 * s, z0 + 150.0 * s, 64.0 * s, 64.0 * s)
    f.ell("toro_jewel", "stone", lx, ly, z0 + 158.0 * s, 8.0 * s, 8.0 * s, 10.0 * s)
    bump("stone lanterns")


def glow_planter(f, rng, lx, ly, z0):
    """A glowing planter: a stone box with soil, a clipped shrub, and a warm emissive band
    round its rim so the planting reads at night."""
    s = 120.0
    f.box("planter_base", "stone", lx, ly, z0 - 2.0, z0 + 10.0, s + 12.0, s + 12.0)
    f.box("planter_body", "stone", lx, ly, z0 + 10.0, z0 + 58.0, s, s)
    f.box("planter_lip", "palestone", lx, ly, z0 + 58.0, z0 + 68.0, s + 10.0, s + 10.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 62.0, z0 + 66.0, s - 8.0, s - 8.0)
    f.box("planter_glow_n", "glow", lx, ly + s / 2.0 + 1.0, z0 + 30.0, z0 + 38.0, s - 20.0, 2.0)
    f.box("planter_glow_s", "glow", lx, ly - s / 2.0 - 1.0, z0 + 30.0, z0 + 38.0, s - 20.0, 2.0)
    shrub_cluster(f, rng, lx, ly, z0 + 66.0, 0.8)
    bump("glowing planters")


def path_bollard(f, lx, ly, z0, h=70.0):
    """A low dark path light: a slim post with a warm glowing head (emissive, no point light)."""
    f.cyl("bollard_post", "black", lx, ly, z0 - 2.0, z0 + h - 12.0, 5.0)
    f.box("bollard_head", "bulb", lx, ly, z0 + h - 13.0, z0 + h, 14.0, 14.0)
    bump("path bollards")


# ------------------------------------------------------------------ one garden (site frame at its centre, yaw 0)
# Layout (local cm, site 2000 x 1600): paver loop (outer 1480 x 920), reflecting pool
# just north of centre, tea pavilion on the south lawn, entry spur on the east edge, two
# festoon wires over the loop, glowing planters on the corners, trees on the lawns.
def build_terrace(f, cx, cy, pz, foot, hw, hd):
    """The garden's stone-edged lawn terrace: a body from below grade, grass skin on top
    (top pz), and a kerb ring standing proud of the grass."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 2.0) / 2.0, 2 * hw, 2 * hd, pz - 2.0 - foot)
    f.b.box("terrace_grass", "grass", cx, cy, pz - 1.0, 2 * hw, 2 * hd, 2.0)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (0.0, -(hd - 15.0), 2 * hw, 30.0),
                             (-(hw - 15.0), 0.0, 30.0, 2 * hd - 60.0)):
        f.b.box("kerb", "kerb", cx + lx, cy + ly, pz + 11.0, sx, sy, 22.0)
    # east kerb in two runs, leaving the entry-spur gap (y +-100) open
    for sy in (-1.0, 1.0):
        f.b.box("kerb", "kerb", cx + hw - 15.0, cy + sy * 435.0, pz + 11.0, 30.0, 670.0, 22.0)


def build_paths(f, cx, cy, pz):
    """The lit paver loop: two 1080 x 200 runs north/south, two 200 x 720 runs east/west
    butted edge to edge (never overlapping), a dark inlay line, and emissive bollards."""
    # runs (butted, not overlapped: N/S span x +-540, E/W fill x 540..740)
    for sy in (-1.0, 1.0):
        f.b.box("path_ns", "pave", cx, cy + sy * 360.0, pz + 4.0, 1080.0, 200.0, 12.0)
        f.b.box("path_inlay_ns", "stonedark", cx, cy + sy * 360.0, pz + 10.6, 900.0, 40.0, 1.2)
    for sx in (-1.0, 1.0):
        f.b.box("path_ew", "pave", cx + sx * 640.0, cy, pz + 4.0, 200.0, 720.0, 12.0)
        f.b.box("path_inlay_ew", "stonedark", cx + sx * 640.0, cy, pz + 10.6, 40.0, 560.0, 1.2)
    # entry spur: butted to the east run, reaching the terrace edge
    f.b.box("path_spur", "pave", cx + 870.0, cy, pz + 4.0, 260.0, 200.0, 12.0)
    # bollards on the outer side of each run (local coords: f stands at cx, cy).
    # South bollards skip the middle: the pavilion platform stands there.
    for i in range(-2, 3):
        path_bollard(f, i * 270.0, 500.0, 0.0)
    for i in (-540.0, 540.0):
        path_bollard(f, i, -500.0, 0.0)
    for i in (-300.0, 300.0):   # north side of the south run, flanking the pool approach
        path_bollard(f, i, -240.0, 0.0)
    for i in (-1, 0, 1):
        path_bollard(f, -780.0, i * 270.0, 0.0)
    for i in (-1, 1):       # east skips the middle: the entry spur leaves there
        path_bollard(f, 780.0, i * 270.0, 0.0)
    f.light("path_glow_n", 0.0, 360.0, 120.0, 320.0, 900.0)
    f.light("path_glow_s", 0.0, -360.0, 120.0, 320.0, 900.0)
    bump("paths")


def build_pool(f, rng, cx, cy, pz):
    """The reflecting pool: stone rim strips and pale caps round an open basin, dark floor,
    still water, floating lights riding on the surface, lily pads, and a cool glow above."""
    px, py = cx, cy + 20.0
    rw, rd = 980.0, 420.0
    ww, wd = 850.0, 290.0   # 5 cm inside the rim opening (430/150): a shadow gap, never coplanar
    pf = Frame(f.b, px, py, pz, 0.0)
    for sy in (-1.0, 1.0):     # long rim strips take the corners; end strips fill between them
        pf.box("pool_rim", "stone", 0.0, sy * (rd / 2.0 - 30.0), -4.0, 50.0, rw, 60.0)
        pf.box("pool_cap", "palestone", 0.0, sy * (rd / 2.0 - 30.0), 46.0, 58.0, rw + 10.0, 70.0)
        pf.box("pool_rim", "stone", sy * (rw / 2.0 - 30.0), 0.0, -4.0, 50.0, 60.0, rd - 120.0)
        pf.box("pool_cap", "palestone", sy * (rw / 2.0 - 30.0), 0.0, 46.0, 58.0, 70.0, rd - 132.0)
    pf.box("pool_floor", "stonedark", 0.0, 0.0, 2.0, 8.0, ww, wd)
    pf.box("pool_water", "water", 0.0, 0.0, 6.0, 30.0, ww, wd)   # top z +30
    for _ in range(10):        # floating lights lapped into the water so no faces are coplanar
        fx = rng.uniform(-ww / 2.0 + 60.0, ww / 2.0 - 60.0)
        fy = rng.uniform(-wd / 2.0 + 60.0, wd / 2.0 - 60.0)
        r = rng.uniform(8.0, 14.0)
        pf.cyl("float_light", "bulb", fx, fy, 29.0, 33.0, r)
    for _ in range(4):         # lily pads floating just above the surface
        fx = rng.uniform(-ww / 2.0 + 80.0, ww / 2.0 - 80.0)
        fy = rng.uniform(-wd / 2.0 + 80.0, wd / 2.0 - 80.0)
        pf.cyl("lily", "leaf2", fx, fy, 31.0, 33.0, rng.uniform(18.0, 26.0))
        if rng.random() < 0.5:
            pf.ell("lotus", "flowerwhite", fx + 5.0, fy + 3.0, 36.0, 5.0, 5.0, 4.0)
    pf.light("pool_glow", 0.0, 0.0, 200.0, 260.0, 950.0, (190, 225, 255))
    bump("reflecting pools")


def build_pavilion(f, cx, cy, pz, tea_name):
    """The open tea pavilion on the south lawn: a stone platform, four dark posts, a flat
    roof with fascia and a warm glow strip, glass on the south and sides, open to the pool
    on the north, with a low stone table, floor cushions, a hanging lantern and a lit name."""
    px, py = cx, cy - 625.0
    pw, pd = 640.0, 300.0
    pf = Frame(f.b, px, py, pz, 0.0)
    pf.box("tea_platform", "stone", 0.0, 0.0, -4.0, 14.0, pw, pd)
    pf.box("tea_floor", "palestone", 0.0, 0.0, 14.0, 18.0, pw - 40.0, pd - 40.0)
    for sx in (-290.0, 290.0):
        for sy in (-120.0, 120.0):
            pf.box("tea_post", "black", sx, sy, 18.0, 282.0, 14.0, 14.0)
            pf.box("tea_post_base", "steel", sx, sy, 14.0, 26.0, 22.0, 22.0)
    pf.box("tea_roof", "concrete", 0.0, 0.0, 282.0, 296.0, pw + 60.0, pd + 60.0)
    pf.box("tea_fascia_n", "black", 0.0, (pd + 60.0) / 2.0 - 4.0, 268.0, 300.0, pw + 60.0, 10.0)
    pf.box("tea_fascia_s", "black", 0.0, -((pd + 60.0) / 2.0 - 4.0), 268.0, 300.0, pw + 60.0, 10.0)
    pf.box("tea_glowstrip", "glow", 0.0, (pd + 60.0) / 2.0 - 4.0, 264.0, 268.0, pw - 100.0, 3.0)
    # south glass with dark mullions between the posts, side glass post to post; north stays open
    pf.box("tea_sill_s", "darkmetal", 0.0, -pd / 2.0 + 8.0, 52.0, 60.0, pw - 60.0, 6.0)
    pf.box("tea_glass_s", "glass", 0.0, -pd / 2.0 + 8.0, 60.0, 240.0, pw - 60.0, 3.0)
    for gx in (-160.0, 0.0, 160.0):
        pf.box("tea_mullion_s", "darkmetal", gx, -pd / 2.0 + 8.0, 60.0, 240.0, 8.0, 6.0)
    for sx in (-1.0, 1.0):
        pf.box("tea_glass_e", "glass", sx * (pw / 2.0 - 30.0), -10.0, 60.0, 240.0, 3.0, 260.0)
        pf.box("tea_sill_e", "darkmetal", sx * (pw / 2.0 - 30.0), -10.0, 52.0, 60.0, 6.0, 260.0)
    # low stone table with floor cushions, pot and cups
    pf.box("tea_table_top", "stonedark", 0.0, -20.0, 50.0, 58.0, 190.0, 95.0)
    for dx in (-70.0, 70.0):
        pf.box("tea_table_leg", "black", dx, -20.0, 18.0, 51.0, 12.0, 70.0)
    pf.cyl("tea_pot", "black", -30.0, -20.0, 58.0, 74.0, 8.0)
    pf.cyl("tea_cup_a", "white", 28.0, -38.0, 58.0, 66.0, 4.5)
    pf.cyl("tea_cup_b", "white", 28.0, -2.0, 58.0, 66.0, 4.5)
    for i, (ox, oy) in enumerate(((-150.0, -20.0), (150.0, -20.0), (0.0, -95.0), (0.0, 62.0))):
        pf.box("cushion", ("cushion_sage", "cushion_navy", "cushion_cream")[i % 3],
               ox, oy, 18.0, 30.0, 55.0, 55.0)
    # hanging paper lantern over the table and the lit name hung from the roof
    pf.cyl("paper_cord", "black", 0.0, -20.0, 200.0, 282.0, 1.0)
    pf.ell("paper_lantern", "lantern", 0.0, -20.0, 184.0, 13.0, 13.0, 16.0)
    pf.box("tea_sign_panel", "black", 0.0, (pd + 60.0) / 2.0 + 1.0, 238.0, 282.0, 440.0, 6.0)
    pf.text("tea_name", tea_name, 0.0, (pd + 60.0) / 2.0 + 5.0, 260.0, 22.0, (255, 244, 224), yaw=90.0)
    # step up the platform's east edge, clear of the benches north of it and the lantern south
    pf.box("tea_step", "stone", 350.0, -60.0, -4.0, 8.0, 60.0, 140.0)
    pf.light("tea_light", 0.0, -20.0, 185.0, 380.0, 950.0, (255, 205, 150))
    bump("tea pavilions")


def build_festoon(f, cx, cy, pz):
    """Two festoon wires over the loop (north and south): slim dark poles, a level wire,
    and vertical dropper cords of varying lengths with warm bulbs (no sloped pieces)."""
    for sy in (-1.0, 1.0):
        wy = sy * 300.0
        for sx in (-1.0, 1.0):
            px = cx + sx * 850.0
            # Batch.box takes a centre and full sizes: footing pz-2..pz+28, pole pz+20..pz+490
            f.b.box("fest_foot", "stone", px, cy + wy, pz + 13.0, 40.0, 40.0, 30.0)
            f.b.cyl("fest_pole", "black", px, cy + wy, pz + 255.0, 470.0, 6.0)
            f.b.box("fest_cap", "brass", px, cy + wy, pz + 492.0, 10.0, 10.0, 10.0)
        f.b.box("fest_wire", "black", cx, cy + wy, pz + 484.0, 1700.0, 2.0, 2.0)
        n = 13
        for k in range(n):
            bx = cx - 780.0 + 1560.0 * k / (n - 1.0)
            sag = 30.0 + 80.0 * math.sin(math.pi * k / (n - 1.0))   # longer droppers mid-span
            # dropper spans the wire underside (pz+483) down past the bulb top
            f.b.box("fest_drop", "black", bx, cy + wy, pz + 476.5 - sag / 2.0, 1.5, 1.5, sag + 13.0)
            f.b.ell("fest_bulb", "bulb", bx, cy + wy, pz + 466.0 - sag, 7.0, 7.0, 9.0)
    bump("festoon wires")


def build_entry(f, cx, cy, pz, garden_name):
    """The east entry: two stone piers with globe lights flanking the spur, and a lit name
    sign on posts facing the arriving visitor."""
    for sy in (-1.0, 1.0):
        # Batch.box/cyl take a centre and full sizes: pier pz-2..pz+130, cap lapped on top
        f.b.box("entry_pier", "stone", cx + 940.0, cy + sy * 190.0, pz + 64.0, 56.0, 56.0, 132.0)
        f.b.box("entry_cap", "stonedark", cx + 940.0, cy + sy * 190.0, pz + 135.0, 72.0, 72.0, 14.0)
        f.b.cyl("entry_stem", "black", cx + 940.0, cy + sy * 190.0, pz + 148.0, 16.0, 3.0)
        f.b.ell("entry_globe", "bulb", cx + 940.0, cy + sy * 190.0, pz + 165.0, 12.0, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        f.b.cyl("sign_post", "black", cx + 880.0, cy + 300.0 + sy * 130.0, pz + 75.0, 150.0, 5.0)
    f.b.box("sign_panel", "black", cx + 880.0, cy + 300.0, pz + 78.0, 8.0, 268.0, 64.0)
    f.b.box("sign_rail", "brass", cx + 880.0, cy + 300.0, pz + 142.0, 10.0, 276.0, 6.0)
    f.b.text("entry_name", garden_name, cx + 886.0, cy + 300.0, pz + 78.0, 0.0, 26.0, (255, 244, 224))
    f.b.light("entry_light", cx + 880.0, cy + 300.0, pz + 170.0, 300.0, 800.0)
    bump("entries")


def build_garden(b, clear, rng, cx, cy, pz, garden):
    """All of one night garden on its claimed terrace (pz is the grass top). f stands at the
    site centre, so every Frame-taking helper below gets LOCAL coords with z0 = 0 (the
    Batch-taking builders above take world coords: they are passed cx, cy, pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    build_paths(f, cx, cy, pz)
    build_pool(f, rng, cx, cy, pz)
    build_pavilion(f, cx, cy, pz, garden["tea"])
    build_festoon(f, cx, cy, pz)
    build_entry(f, cx, cy, pz, garden["name"])
    stone_bench(f, -430.0, -520.0, 0.0, 90.0)    # facing the pool across the south path
    stone_bench(f, 430.0, -520.0, 0.0, 90.0)
    for (ox, oy) in ((-880.0, 560.0), (880.0, 560.0), (-880.0, -560.0), (880.0, -560.0)):
        glow_planter(f, rng, ox, oy, 0.0)
    stone_lantern(f, rng, -420.0, -625.0, 0.0, 0.9)
    stone_lantern(f, rng, 420.0, -625.0, 0.0, 0.9)
    garden_tree(f, rng, -880.0, 700.0, 0.0, rng.uniform(700.0, 850.0))
    garden_tree(f, rng, 880.0, 700.0, 0.0, rng.uniform(700.0, 850.0))
    garden_tree(f, rng, -880.0, -700.0, 0.0, rng.uniform(650.0, 800.0))
    garden_tree(f, rng, 880.0, -700.0, 0.0, rng.uniform(650.0, 800.0))
    for (ox, oy) in ((-870.0, 0.0), (870.0, -380.0), (-870.0, 380.0), (850.0, -150.0)):
        shrub_cluster(f, rng, ox, oy, 0.0, rng.uniform(0.9, 1.2))
    for _ in range(10):       # white night blooms scattered on the lawns, clear of every piece
        mx = rng.uniform(-940.0, 940.0)
        my = rng.uniform(-740.0, 740.0)
        if abs(mx) < 620.0 and 260.0 < abs(my) < 560.0:
            continue          # the N/S path runs
        if 490.0 < abs(mx) < 790.0 and abs(my) < 410.0:
            continue          # the E/W path runs
        if abs(mx) > 790.0:
            continue          # entry spur, sign, piers, corner planters
        if mx > 700.0 and abs(my) < 160.0:
            continue          # entry spur mouth
        if abs(mx) < 560.0 and -260.0 < my < 330.0:
            continue          # the pool basin
        if abs(mx) < 380.0 and -810.0 < my < -460.0:
            continue          # the pavilion platform
        if 300.0 < abs(mx) < 560.0 and -580.0 < my < -460.0:
            continue          # the south benches
        f.ell("lawn_bloom", rng.choice(("flowerwhite", "bloom")), mx, my, 8.0,
              rng.uniform(9.0, 16.0), rng.uniform(9.0, 16.0), rng.uniform(6.0, 10.0))


# ------------------------------------------------------------------ one garden site on one block
def try_site(b, clear, block, dx, dy, garden, rng):
    """Try a SITE_W x SITE_D garden site at (block centre + dx, dy). Returns (cx, cy)."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0 + dx, (y0 + y1) / 2.0 + dy
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 200.0, hd + 200.0
    if cx - gx < x0 or cx + gx > x1 or cy - gd < y0 or cy + gd > y1:
        log(f"skip garden on {block} at ({dx:.0f}, {dy:.0f}): site leaves the block")
        return None
    for qx, qy in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                   (cx + hw, cy + hd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip garden on {block}: inside the River Walk keep-out")
            return None
    zs = []
    for (qx, qy) in ((cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd),
                     (cx + hw, cy + hd), (cx, cy), (cx - hw, cy), (cx + hw, cy),
                     (cx, cy - hd), (cx, cy + hd)):
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip garden on {block} at ({dx:.0f}, {dy:.0f}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip garden on {block} at ({dx:.0f}, {dy:.0f}): "
            f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz, foot = max(zs), min(zs) - 60.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 950.0,
                          what=f"night garden on {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = gz + 6.0
        build_terrace(Frame(local, 0.0, 0.0, 0.0), cx, cy, pz, foot, hw, hd)
        build_garden(local, clear, rng, cx, cy, pz, garden)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"garden FAILED on {block} at ({dx:.0f}, {dy:.0f}), nothing from it kept: "
            f"{e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 950.0)
    b.merge(local)
    log(f"built {garden['name']} on {block} at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    bump("gardens")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    # reset per-run state so a second run in the same editor session rebuilds identically
    # (otherwise COUNT would double and the light cap would stop the re-run placing lights)
    LOG.clear()
    COUNT.clear()
    SKIPPED.clear()
    SEQ.update(text=0, light=0)
    _capped[0] = False
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy)

    try:
        blocks = DP.theme_blocks("estates")
        centre = DP.DISTRICTS["estates"]["centre"]
        uses, counts = assign_uses(blocks, centre)
        log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
        log("predicted r3_estates uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
        park = next((bl for bl in blocks if uses[bl] == "estate_park"), None)
        rest = [bl for bl in sorted(blocks, key=OP.seed) if bl != park]
        ordered = ([park] if park else []) + rest
    except Exception as e:  # noqa: BLE001
        log(f"use prediction failed ({e}); trying every estates block in seed order")
        try:
            ordered = sorted(DP.theme_blocks("estates"), key=OP.seed)
        except Exception as e2:  # noqa: BLE001
            log(f"ERROR: no estates blocks found: {e2}")
            SKIPPED.append("estates (no blocks)")
            ordered = []

    quad = (2650.0, 2650.0)
    for block in ordered:
        if len(built) >= WANT:
            break
        for i, (dx, dy) in enumerate(((quad[0], quad[1]), (-quad[0], quad[1]),
                                     (quad[0], -quad[1]), (-quad[0], -quad[1]))):
            if len(built) >= WANT:
                break
            rng = random.Random(OP.seed(f"pnghx-{block}-{i}"))
            at = try_site(batch, clear, block, dx, dy, GARDENS[len(built) % len(GARDENS)], rng)
            if at is not None:
                built.append((block, at[0], at[1]))

    batch.flush()
    log("gardens built: " + (", ".join(f"{GARDENS[i % len(GARDENS)]['name']} ({blk})"
                                       for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no night garden fitted anywhere in the estates (see the skip lines above)")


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
