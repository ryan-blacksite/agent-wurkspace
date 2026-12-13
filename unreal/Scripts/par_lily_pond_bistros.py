"""par_lily_pond_bistros: lily pond bistros in the parks (SWARM.md job 875).

SWARM.md job table, row 875, word for word:
"| 875 | `par_lily_pond_bistros` | Lily pond bistros in the parks: bistro terraces on the edge of lily
ponds with little bridges and lanterns | `plpbx_` | `City/Paradise/LilyPondBistros` |  | open |"

Governing rules (RULES.md; SWARM.md "City build-out", "Outside cleanup" and
"Wave 2 (Ryan, Dec 12 night): jobs 80-111"): additions only, destroy only your own
prefix, every spot checked first with city_clear.Clearance and claimed when built,
stand on clear.ground(x, y), stay in your job's places, invented names only, no
people, no real brands, no browns, every RULES.md self-review pass holds. The Dec 13
utopia rule applies: this job only ADDS quiet hangout places (bistro terraces where
people sit over a pond) on top of what is built. Nothing is hidden, moved or removed
except this script's own plpbx_ actors.

What it builds (label prefix plpbx_, folder City/Paradise/LilyPondBistros; existing
materials and engine shapes only, no new assets):
- Up to three lily-pond bistro sites, one per district at most, tried in order:
  gardens, wellness, lakeside, campus, oldtown, resort, estates, sports. Candidate
  centres are each block's centre and four quadrant offsets, inside outskirts_plan.py
  blocks only, at least 5 m inside the block line (so never on asphalt), outside the
  River Walk keep-out, on dry traced land varying at most 250 cm, and fully clear
  (Clearance) of every existing actor, which includes every earlier paradise job.
  A district with no fitting block is logged and the next is tried; a site that
  cannot be built whole is skipped whole, never half-built.
- Each site is a 50 x 38 m stone terrace carrying:
  - an elliptical lily pond (two-course stone rim open at the bridge landings and
    the east inflow, dark floor, still water) with lily pads and lotus on the water,
    koi held just under the surface, reeds, boulders and a small inflow cascade;
  - a little arched footbridge across the pond's short axis: eleven deck slabs on a
    52 cm rise, stone abutments, posts, top and mid rails, brass post caps and small
    lit lantern boxes on the four end posts;
  - a paved bistro deck on the pond's west bank: six round tables with pedestals,
    cups and a flower vase, two chairs per table facing the table (the west chairs
    face the pond), parasols over the west row, long stone planters between the
    deck and the water, and four lit lantern posts;
  - a small bistro kiosk on the north-west lawn: paved pad, stone counter with a
    brass rail, taps and stools, a back shelf with lit bottles, a deep roof on four
    posts, three hanging lanterns and a lit invented-name sign facing south;
  - lanterns throughout: two stone lanterns and a third on the east bank, bollard
    path lights along the entry and north paths, paved paths from the south entry
    (stone piers, beam and lit sign) to the bridge and on north;
  - planting: three ornamental trees, round shrub planters, a bamboo screen on the
    north edge, ferns and moss mounds, all at fixed spots clear of paths and water.
  Repeated parts are instanced (one ISM actor per part); point lights cast no
  shadows and are capped at 9 (pond, deck and kiosk per site), the rest of the glow
  is emissive. No people, no real brands, no browns (pale stone, white, granite-dark
  stone, black and brushed steel, brass only as small taps/rails/caps, green planting
  with white and pink lotus, warm light).

Run in the live editor (PC session only):
    py "Scripts/par_lily_pond_bistros.py"
Log: par_lily_pond_bistros.txt next to this script. Never saves. Safe to re-run:
every existing material path is loaded and verified first (a missing asset stops
the run before anything is destroyed), then every plpbx_ actor is destroyed and
the sites are rebuilt on the same blocks. Units are cm, z is up.
Model: Muse Ember 1.1 Free.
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

P = "plpbx_"
FOLDER = "City/Paradise/LilyPondBistros"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "grass": [PD + "MI_ParkX_Grass", RB + "M_RBT_Lawn"],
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
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Glow"],
    "foam": [PLZ + "M_PLZ_White"],
    "glow": [SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "pine": [PD + "MI_ParkX_Leaf_shrub_a", PLZ + "M_PLZ_Shrub"],
    "flowerwhite": [LX + "M_Lifex_FlowerWhite"],
    "flowerpink": [PD + "M_ParkX_Bloom"],
    "bark": [PD + "M_ParkX_Bark", PLZ + "M_PLZ_Trunk"],
    "bamboo": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "planter": [SF + "M_SF_Planter", LX + "M_Lifex_PlanterStone"],
    "cushion_sage": [LX + "M_Lifex_UmbSage"],
    "cushion_navy": [LX + "M_Lifex_UmbNavy"],
    "cushion_cream": [LX + "M_Lifex_UmbCream"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

BISTRO_NAMES = ["LILY POND BISTRO", "HERON AND LILY", "THE BRIDGE BISTRO"]
ENTRY_NAMES = ["LILY POND GARDENS", "HERON POND GARDEN", "MOON POND GARDEN"]
DISTRICT_ORDER = ["gardens", "wellness", "lakeside", "campus", "oldtown", "resort", "estates", "sports"]
SITE_W, SITE_D = 5000.0, 3800.0     # one bistro terrace, 50 x 38 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SITES = 3
MAX_LIGHTS = 9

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
CONE = "/Engine/BasicShapes/Cone"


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


NO_SHADOW = ("glow", "bulb", "glass", "jet", "foam", "lantern", "bloom", "flower", "shelf")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A site builds into its own Batch, merged only
    when the whole site succeeds.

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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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


# ------------------------------------------------------------------ site layout (local cm, site 5000 x 3800)
POND_CX, POND_CY, POND_RX, POND_RY = 550.0, 0.0, 1000.0, 680.0
WATER_TOP = 12.5                      # pond water surface above the terrace top
DECK_X0, DECK_X1 = -2400.0, -620.0    # bistro deck paving, west bank
DECK_Y0, DECK_Y1 = -900.0, 900.0
DECK_TOP = 4.0                        # deck paving top above the terrace top
PATH_X = POND_CX                      # the north-south path runs over the bridge line
PATH_HW = 110.0                       # half width of that path
KIOSK_CX, KIOSK_CY = -1700.0, 1450.0


# ------------------------------------------------------------------ small parts
def boulder(f, rng, lx, ly, z0, s):
    """A half-buried irregular rock."""
    f.ell("boulder", rng.choice(("stone", "stonedark", "stone")), lx, ly, z0 + s * 0.28,
          s * rng.uniform(0.85, 1.2), s * rng.uniform(0.7, 1.05), s * rng.uniform(0.42, 0.62),
          yaw=rng.uniform(0.0, 360.0))
    bump("boulders")


def stone_lantern(f, rng, lx, ly, z0, s=1.0, lit=True):
    """A stone lantern (toro): base, stem, firebox with warm panes proud of its faces, cap and jewel."""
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


def bollard(f, lx, ly, z0):
    """A low path light: a dark bollard with a warm glowing cap."""
    f.cyl("bollard_post", "black", lx, ly, z0, z0 + 58.0, 5.5)
    f.cyl("bollard_collar", "steel", lx, ly, z0 + 58.0, z0 + 64.0, 7.0)
    f.box("bollard_cap", "bulb", lx, ly, z0 + 64.0, z0 + 72.0, 13.0, 13.0)
    bump("bollards")


def lantern_post(f, lx, ly, z0):
    """A deck lantern post: flared base, slim pole, warm glass head with a dark cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 30.0, 11.0)
    f.cyl("lamp_ring", "brass", lx, ly, z0 + 26.0, z0 + 31.0, 12.5)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 28.0, z0 + 204.0, 4.0)
    f.box("lamp_head", "black", lx, ly, z0 + 200.0, z0 + 208.0, 24.0, 24.0)
    f.box("lamp_glass", "lantern", lx, ly, z0 + 208.0, z0 + 238.0, 18.0, 18.0)
    f.box("lamp_lens", "bulb", lx, ly, z0 + 212.0, z0 + 234.0, 12.0, 12.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + 238.0, z0 + 262.0, 17.0)
    f.ell("lamp_finial", "brass", lx, ly, z0 + 266.0, 2.5, 2.5, 4.0)
    bump("lantern posts")


def ornamental_tree(f, rng, lx, ly, z0, s=1.0, accent=False):
    """A small ornamental park tree: tapering trunk splitting into limbs, flattened irregular
    canopy pads in varied greens (one accent tree carries red-flower pads)."""
    lean = rng.uniform(0.0, 360.0)
    tx, ty = rel(0.0, 0.0, lean, 16.0 * s, 0.0)   # limb base overlaps the trunk (radii 15 + 8)
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 6.0, z0 + 210.0 * s, 15.0 * s)
    f.cyl("tree_root", "bark", lx, ly, z0 - 4.0, z0 + 26.0 * s, 24.0 * s)
    f.cyl("tree_limb", "bark", lx + tx, ly + ty, z0 + 180.0 * s, z0 + 285.0 * s, 8.0 * s)
    pads = [(10.0, 0.0, 330.0, 150.0, 125.0), (85.0, 45.0, 270.0, 105.0, 88.0),
            (-80.0, -40.0, 285.0, 95.0, 80.0), (30.0, -95.0, 255.0, 80.0, 66.0)]
    for dx, dy, hz, rx, ry in pads:
        px, py = rel(0.0, 0.0, lean, dx * s, 0.0)
        mk = rng.choice(("leaf", "leaf2", "pine")) if not accent else rng.choice(("leaf", "leaf2", "flowerpink"))
        f.ell("tree_pad", mk, lx + px + 0.4 * tx, ly + py + dy * s + 0.4 * ty, z0 + hz * s,
              rx * s, ry * s, 34.0 * s, yaw=lean + rng.uniform(-25.0, 25.0))
        f.ell("tree_pad_top", "leaf2", lx + px + 0.4 * tx, ly + py + dy * s + 0.4 * ty,
              z0 + (hz + 18.0) * s, rx * 0.68 * s, ry * 0.68 * s, 20.0 * s, yaw=lean)
    bump("ornamental trees")


def planter_shrub(f, rng, lx, ly, z0, s=1.0):
    """A round stone planter with soil and a clipped shrub of offset leaf masses."""
    r = 58.0 * s
    f.cyl("planter_pot", "planter", lx, ly, z0, z0 + 52.0 * s, r)
    f.cyl("planter_soil", "soil", lx, ly, z0 + 46.0 * s, z0 + 53.0 * s, r - 8.0)
    f.ell("planter_bush", "pine", lx, ly, z0 + 100.0 * s, r * 0.82, r * 0.82, 50.0 * s,
          yaw=rng.uniform(0.0, 360.0))
    f.ell("planter_bush2", "leaf", lx + r * 0.32, ly - r * 0.22, z0 + 84.0 * s,
          r * 0.5, r * 0.5, 34.0 * s, yaw=rng.uniform(0.0, 360.0))
    bump("planter shrubs")


def fern_clump(f, rng, lx, ly, z0, s=1.0):
    for _ in range(4):
        a = rng.uniform(0.0, 360.0)
        dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 20.0) * s, 0.0)
        f.ell("fern", rng.choice(("leaf", "leaf2", "pine")), lx + dx, ly + dy,
              z0 + rng.uniform(10.0, 22.0) * s, rng.uniform(16.0, 26.0) * s,
              rng.uniform(16.0, 26.0) * s, rng.uniform(8.0, 13.0) * s, yaw=a)
    bump("ferns")


def moss_mound(f, rng, lx, ly, z0, s=1.0):
    f.ell("moss", "grass", lx, ly, z0 + 2.0, rng.uniform(40.0, 80.0) * s,
          rng.uniform(35.0, 70.0) * s, rng.uniform(7.0, 13.0) * s, yaw=rng.uniform(0.0, 360.0))
    bump("moss mounds")


def stone_bench(f, lx, ly, z0, yaw):
    """A stone bench facing local +x of its turn: two supports, a slab seat and a back slat."""
    bf = f.sub(lx, ly, yaw, 0.0)
    for sy in (-70.0, 70.0):
        bf.box("bench_leg", "stonedark", 0.0, sy, z0, z0 + 42.0, 40.0, 30.0)
        bf.box("bench_back_post", "stonedark", -26.0, sy, z0 + 42.0, z0 + 92.0, 10.0, 12.0)
    bf.box("bench_seat", "palestone", 0.0, 0.0, z0 + 42.0, z0 + 54.0, 58.0, 190.0)
    bf.box("bench_back", "palestone", -27.0, 0.0, z0 + 62.0, z0 + 86.0, 8.0, 190.0)
    bump("benches")


# ------------------------------------------------------------------ site pieces
def build_platform(f, cx, cy, pz, foot, hw, hd):
    """The stone terrace: a body buried to below the lowest traced ground, a grass skin on top
    (skin bottom butt-jointed to the body top), and a low kerb ring with a gap at the south
    entry path. Returns the terrace top height."""
    f.b.box("terrace_body", "stone", cx, cy, (foot + pz - 2.0) / 2.0, 2 * hw, 2 * hd, pz - 2.0 - foot)
    f.b.box("terrace_grass", "grass", cx, cy, pz - 1.0, 2 * hw, 2 * hd, 2.0)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),          # north kerb
                             (-hw + 15.0, 0.0, 30.0, 2 * hd - 60.0),    # west kerb
                             (hw - 15.0, 0.0, 30.0, 2 * hd - 60.0)):    # east kerb
        f.b.box("kerb", "kerb", cx + lx, cy + ly, pz + 9.0, sx, sy, 18.0)
    for gx0, gx1 in ((-hw, PATH_X - 170.0), (PATH_X + 170.0, hw)):     # south kerb, entry gap at the path
        f.b.box("kerb_s", "kerb", cx + (gx0 + gx1) / 2.0, cy - hd + 15.0, pz + 9.0,
                gx1 - gx0, 30.0, 18.0)
    return pz


def build_entry_paths(f, rng, cx, cy, pz, name):
    """The south entry (piers, beam, lit sign facing the arriving visitor), the paved paths
    (entry -> bridge -> north lawn, bistro deck -> south path), and their bollards."""
    sf = Frame(f.b, cx, cy, pz, 0.0)
    for gx in (PATH_X - 190.0, PATH_X + 190.0):
        sf.box("entry_pier", "stone", gx, -1780.0, 0.0, 240.0, 56.0, 56.0)
        sf.box("entry_pier_cap", "stonedark", gx, -1780.0, 240.0, 254.0, 76.0, 76.0)
    sf.box("entry_beam", "darkmetal", PATH_X, -1780.0, 254.0, 272.0, 440.0, 18.0)
    sf.box("entry_sign", "black", PATH_X, -1783.0, 170.0, 254.0, 380.0, 10.0)
    sf.text("entry_name", name, PATH_X, -1794.0, 205.0, 27.0, (255, 244, 224), yaw=-90.0)
    # paved paths, embedded 2 cm into the grass skin so their tops stand 4 cm proud;
    # the west path butts the deck's south-east corner and the south path's west face
    sf.box("path_s", "pave", PATH_X, (-1900.0 + -1000.0) / 2.0, -2.0, DECK_TOP, 2 * PATH_HW, 900.0)
    sf.box("path_n", "pave", PATH_X, (1000.0 + 1900.0) / 2.0, -2.0, DECK_TOP, 2 * PATH_HW, 900.0)
    sf.box("path_w", "pave", (DECK_X1 + PATH_X - PATH_HW) / 2.0, -1050.0, -2.0, DECK_TOP,
           PATH_X - PATH_HW - DECK_X1, 300.0)
    for by in (-1600.0, -1200.0, 1250.0, 1650.0):
        for bx in (PATH_X - 140.0, PATH_X + 140.0):
            bollard(sf, bx, by, 0.0)   # bollards stand on the grass beside the path, not on it
    bump("entries")


def _rim_gap(mx, my):
    """True when a rim segment midpoint is at a bridge landing (due north/south) or at the
    east inflow: the rim stays open there."""
    a = math.degrees(math.atan2(my / POND_RY, mx / POND_RX)) % 360.0
    for centre in (90.0, 270.0):
        d = abs(a - centre)
        if min(d, 360.0 - d) < 10.0:
            return True
    return min(a, 360.0 - a) < 12.0


def build_pond(f, rng, cx, cy, pz):
    """The lily pond: two-course elliptical stone rim (open at the bridge landings and the
    east inflow), dark floor, still water, lily pads and lotus on the surface (never under
    the bridge deck), koi just under the surface, reeds, edge boulders, and a small inflow
    cascade at the east gap."""
    pf = Frame(f.b, cx + POND_CX, cy + POND_CY, pz, 0.0)
    n = 32
    for course_z, cap in ((4.0, False), (24.0, True)):
        off = 0.5 if cap else 0.0          # cap course joints staggered half a segment
        ring = [(math.cos(math.radians((k + off) * 360.0 / n)) * POND_RX,
                 math.sin(math.radians((k + off) * 360.0 / n)) * POND_RY) for k in range(n)]
        for k in range(n):
            x0, y0 = ring[k]
            x1, y1 = ring[(k + 1) % n]
            x, y = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            if _rim_gap(x, y):
                continue
            yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
            seg = math.hypot(x1 - x0, y1 - y0)
            if cap:
                pf.boxc("pond_cap", "palestone", x, y, course_z, seg + 6.0, 72.0, 12.0, yaw=yaw)
            else:
                pf.boxc("pond_rim", "stone", x, y, course_z, seg + 6.0, 60.0, 34.0, yaw=yaw)
    # inflow cascade east of the rim gap: stacked stones, a falling sheet, foam below
    boulder(pf, rng, POND_RX + 80.0, -70.0, 0.0, 62.0)
    boulder(pf, rng, POND_RX + 110.0, 60.0, 22.0, 54.0)
    boulder(pf, rng, POND_RX + 60.0, 0.0, 44.0, 46.0)
    pf.box("inflow_lip", "stone", POND_RX + 15.0, 0.0, 72.0, 78.0, 60.0, 52.0)
    pf.box("inflow_sheet", "water", POND_RX - 10.0, 0.0, 13.0, 78.0, 4.0, 52.0)
    pf.box("inflow_streak", "jet", POND_RX - 7.0, 0.0, 30.0, 52.0, 2.0, 16.0)
    for _ in range(6):
        pf.ell("inflow_foam", "foam", POND_RX - rng.uniform(10.0, 70.0), rng.uniform(-30.0, 30.0),
               WATER_TOP + 1.0, rng.uniform(6.0, 13.0), rng.uniform(6.0, 11.0), 2.8)
    pf.ell("pond_floor", "stonedark", 0.0, 0.0, 2.0, POND_RX - 30.0, POND_RY - 30.0, 4.0)
    pf.ell("pond_water", "water", 0.0, 0.0, 10.0, POND_RX - 40.0, POND_RY - 40.0, 2.5)
    placed = 0
    tries = 0
    while placed < 16 and tries < 80:      # lily pads on the water top, clear of the bridge line
        tries += 1
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.22, 0.78)
        lx = math.cos(math.radians(a)) * (POND_RX - 110.0) * rr
        ly = math.sin(math.radians(a)) * (POND_RY - 90.0) * rr
        if abs(lx) < 210.0:
            continue
        r = rng.uniform(11.0, 22.0)
        pf.cyl("lily", rng.choice(("leaf2", "leaf2", "leaf")), lx, ly, WATER_TOP + 0.5, WATER_TOP + 2.5, r)
        if rng.random() < 0.45:
            pf.ell("lotus", rng.choice(("flowerwhite", "flowerpink")), lx + 4.0, ly + 2.0,
                   WATER_TOP + 5.0, 5.0, 5.0, 4.0)
        placed += 1
    for _ in range(8):                     # koi held just under the surface, clear of the bridge line
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.6)
        kx = math.cos(math.radians(a)) * (POND_RX - 120.0) * rr
        ky = math.sin(math.radians(a)) * (POND_RY - 100.0) * rr
        if abs(kx) < 210.0:
            kx += 260.0 if kx >= 0 else -260.0
        mk = rng.choice(("flowerwhite", "flowerpink", "leaf2"))
        pf.ell("koi", mk, kx, ky, WATER_TOP - 3.0, rng.uniform(11.0, 15.0),
               rng.uniform(4.0, 5.5), 2.0, yaw=a)
        tx, ty = rel(kx, ky, a + 180.0, 11.0, 0.0)
        pf.ell("koi_tail", mk, tx, ty, WATER_TOP - 3.0, 6.0, 3.0, 1.5, yaw=a)
    for k in range(18):                    # reeds at the water's edge, away from gaps and the bridge
        a = k * 20.0 + rng.uniform(-6.0, 6.0)
        if min(abs(a % 360.0 - 90.0), 18.0) < 18.0 or min(abs(a % 360.0 - 270.0), 18.0) < 18.0:
            continue
        if min(a % 360.0, 360.0 - a % 360.0) < 18.0:
            continue
        ar = math.radians(a)
        px, py = math.cos(ar) * (POND_RX - 55.0), math.sin(ar) * (POND_RY - 55.0)
        pf.cyl("reed", "leaf", px, py, WATER_TOP - 8.0, WATER_TOP + rng.uniform(38.0, 68.0), 1.4)
    for k in range(9):                     # edge boulders outside the rim, away from the gaps
        a = k * 40.0 + rng.uniform(-10.0, 10.0)
        if min(abs(a % 360.0 - 90.0), 360.0 - abs(a % 360.0 - 90.0)) < 22.0:
            continue
        if min(abs(a % 360.0 - 270.0), 360.0 - abs(a % 360.0 - 270.0)) < 22.0:
            continue
        ar = math.radians(a)
        boulder(pf, rng, math.cos(ar) * (POND_RX + 55.0), math.sin(ar) * (POND_RY + 48.0), 0.0,
                rng.uniform(28.0, 52.0))
    pf.light("pond_glow", 0.0, 0.0, 90.0, 220.0, 900.0, (190, 225, 255))
    bump("ponds")
    bump("lily pads", placed)


def build_bridge(f, rng, cx, cy, pz):
    """The little arched footbridge across the pond's short axis: eleven slabs on a 52 cm
    rise between stone abutments on both banks, posts, top and mid rails both sides, brass
    caps and lit lantern boxes on the four end posts. The deck runs along y, so its arc
    tilt is a roll (about x)."""
    pf = Frame(f.b, cx + POND_CX, cy + POND_CY, pz, 0.0)
    for sy in (-1.0, 1.0):
        pf.box("bridge_abut", "stone", 0.0, sy * 910.0, -10.0, 20.0, 260.0, 170.0)
        pf.box("bridge_abut_cap", "palestone", 0.0, sy * 910.0, 20.0, 26.0, 280.0, 190.0)
    n = 12                                  # deck sample points, 11 slabs between them
    ys = [-840.0 + 1680.0 * j / (n - 1) for j in range(n)]
    zs = [30.0 + 52.0 * math.sin(math.pi * j / (n - 1)) for j in range(n)]
    for j in range(n - 1):
        dy, dz = ys[j + 1] - ys[j], zs[j + 1] - zs[j]
        seg = math.hypot(dy, dz)
        zc = (zs[j] + zs[j + 1]) / 2.0
        roll = math.degrees(math.atan2(dz, dy))
        pf.box("bridge_slab", "palestone", 0.0, (ys[j] + ys[j + 1]) / 2.0, zc - 5.0, zc + 5.0,
               190.0, seg + 3.0, yaw=0.0, pitch=0.0, roll=roll)
        for sx in (-80.0, 80.0):            # dark edge beams under the deck slabs
            pf.box("bridge_beam", "darkmetal", sx, (ys[j] + ys[j + 1]) / 2.0, zc - 16.0, zc - 5.0,
                   12.0, seg + 3.0, yaw=0.0, pitch=0.0, roll=roll)
    for sx in (-88.0, 88.0):
        for j in range(n):
            end = j in (0, n - 1)
            top = zs[j] + (98.0 if end else 78.0)
            pf.box("bridge_post", "darkmetal", sx, ys[j], zs[j] - 4.0, top, 7.0, 7.0)
            if end:
                pf.box("bridge_lantern", "lantern", sx, ys[j], top, top + 16.0, 15.0, 15.0)
                pf.box("bridge_lantern_lens", "bulb", sx, ys[j], top + 3.0, top + 13.0, 10.0, 10.0)
                pf.cone("bridge_lantern_cap", "darkmetal", sx, ys[j], top + 16.0, top + 28.0, 13.0)
            else:
                pf.ell("bridge_post_cap", "brass", sx, ys[j], top + 2.0, 4.5, 4.5, 3.0)
        for off in (78.0, 42.0):
            for j in range(n - 1):
                dy = ys[j + 1] - ys[j]
                dz = zs[j + 1] - zs[j]
                seg = math.hypot(dy, dz)
                zc = (zs[j] + zs[j + 1]) / 2.0 + off
                roll = math.degrees(math.atan2(dz, dy))
                pf.box("bridge_rail", "darkmetal", sx, (ys[j] + ys[j + 1]) / 2.0, zc - 4.0, zc + 4.0,
                       6.0, seg + 3.0, yaw=0.0, pitch=0.0, roll=roll)
    bump("bridges")


def bistro_chair(f, lx, ly, z0, yaw, cushion_key):
    """A bistro side chair facing local +x of its turn: slim black legs, a cushioned seat and
    two back slats. The sitter faces +x, the back is at -x."""
    cf = f.sub(lx, ly, yaw, 0.0)
    for dx in (-16.0, 16.0):
        for dy in (-17.0, 17.0):
            cf.box("chair_leg", "black", dx, dy, z0, z0 + 42.0, 5.0, 5.0)
    for dy in (-17.0, 17.0):
        cf.box("chair_back_post", "black", -19.0, dy, z0 + 42.0, z0 + 92.0, 5.0, 5.0)
    cf.box("chair_seat_frame", "darkmetal", 0.0, 0.0, z0 + 42.0, z0 + 46.0, 42.0, 44.0)
    cf.box("chair_cushion", cushion_key, 0.0, 0.0, z0 + 46.0, z0 + 52.0, 38.0, 40.0)
    cf.box("chair_back_lo", "darkmetal", -20.0, 0.0, z0 + 62.0, z0 + 72.0, 5.0, 42.0)
    cf.box("chair_back_hi", "darkmetal", -20.0, 0.0, z0 + 80.0, z0 + 90.0, 5.0, 42.0)
    bump("bistro chairs")


def bistro_table(f, rng, lx, ly, cushion_key, parasol=False):
    """A round bistro table on the deck with two chairs facing it (the west chair faces the
    pond, east), cups, a flower vase and a candle; the west row carries a parasol."""
    tf = f.sub(lx, ly, 0.0, 0.0)
    z0 = DECK_TOP
    tf.cyl("table_base", "black", 0.0, 0.0, z0, z0 + 9.0, 27.0)
    tf.cyl("table_pole", "black", 0.0, 0.0, z0 + 9.0, z0 + 68.0, 5.0)
    tf.cyl("table_top", "palestone", 0.0, 0.0, z0 + 68.0, z0 + 76.0, 44.0)
    top = z0 + 76.0
    tf.cyl("table_cup", "cushion_cream", -18.0, -12.0, top, top + 6.0, 4.0)
    tf.cyl("table_cup", "cushion_cream", 16.0, 14.0, top, top + 6.0, 4.0)
    tf.cyl("table_vase", "glass", 6.0, -20.0, top, top + 11.0, 3.2)
    tf.ell("table_flower", rng.choice(("flowerwhite", "flowerpink")), 6.0, -20.0, top + 13.0, 4.0, 4.0, 3.5)
    tf.cyl("table_candle", "lantern", -8.0, 18.0, top, top + 10.0, 4.5)
    bistro_chair(tf, -82.0, 0.0, z0, 0.0, cushion_key)        # west chair faces east, over the pond
    bistro_chair(tf, 82.0, 0.0, z0, 180.0, cushion_key)       # east chair faces west, to its table
    if parasol:
        tf.cyl("parasol_pole", "black", 0.0, 0.0, z0, z0 + 205.0, 3.0)
        tf.cone("parasol_top", "cushion_cream", 0.0, 0.0, z0 + 188.0, z0 + 226.0, 155.0)
        tf.cone("parasol_rim", "cushion_navy", 0.0, 0.0, z0 + 183.0, z0 + 190.0, 155.0)
        tf.ell("parasol_finial", "brass", 0.0, 0.0, z0 + 230.0, 3.5, 3.5, 5.0)
    bump("bistro tables")


def build_bistro_deck(f, rng, cx, cy, pz):
    """The paved bistro deck on the pond's west bank: paving, six tables with chairs and
    parasols, long stone planters between the deck and the water, four lantern posts."""
    sf = Frame(f.b, cx, cy, pz, 0.0)
    sf.box("deck_pave", "pave", (DECK_X0 + DECK_X1) / 2.0, 0.0, -2.0, DECK_TOP,
           DECK_X1 - DECK_X0, DECK_Y1 - DECK_Y0)
    for jy in (-450.0, 0.0, 450.0):          # paving joints standing 1.2 cm proud of the deck
        sf.box("deck_joint", "stonedark", (DECK_X0 + DECK_X1) / 2.0, jy, DECK_TOP, DECK_TOP + 1.2,
               DECK_X1 - DECK_X0 - 20.0, 3.0)
    sf.box("deck_joint_x", "stonedark", (DECK_X0 + DECK_X1) / 2.0, 0.0, DECK_TOP, DECK_TOP + 1.2,
           3.0, DECK_Y1 - DECK_Y0 - 20.0)
    cushions = ("cushion_sage", "cushion_navy", "cushion_cream")
    k = 0
    for tx in (-2100.0, -1250.0):
        for ty in (-650.0, 0.0, 650.0):
            bistro_table(sf, rng, tx, ty, cushions[k % 3], parasol=(tx < -1700.0))
            k += 1
    for py in (-600.0, 0.0, 600.0):          # long planters on the grass between deck and water
        shp = Frame(f.b, cx - 552.0, cy + py, pz, 0.0)
        shp.box("long_planter", "planter", 0.0, 0.0, 0.0, 36.0, 46.0, 340.0)
        shp.box("long_planter_soil", "soil", 0.0, 0.0, 30.0, 37.0, 34.0, 328.0)
        for oy in (-105.0, 0.0, 105.0):
            shp.ell("long_shrub", rng.choice(("pine", "leaf")), 0.0, oy, 62.0,
                    24.0, 34.0, 26.0, yaw=rng.uniform(0.0, 360.0))
    for (px, py) in ((-2350.0, 850.0), (-2350.0, -850.0), (-700.0, 850.0), (-700.0, -850.0)):
        lantern_post(sf, px, py, DECK_TOP)
    sf.light("deck_light", -1500.0, 0.0, 220.0, 300.0, 1100.0, (255, 205, 150))
    bump("bistro decks")


def build_kiosk(f, rng, cx, cy, pz, name):
    """The bistro kiosk on the north-west lawn: paved pad, stone counter with a brass rail,
    taps and a candle, three stools on its south side, a back shelf with lit bottles, four
    posts and a deep roof, three hanging lanterns and a lit invented-name sign facing south."""
    kf = Frame(f.b, cx + KIOSK_CX, cy + KIOSK_CY, pz, 0.0)
    kf.box("kiosk_pad", "pave", 0.0, 0.0, -2.0, DECK_TOP, 1200.0, 640.0)
    ft = DECK_TOP
    # counter along the north side, stools south of it facing the counter (north)
    kf.box("kiosk_counter", "stonedark", 0.0, 90.0, ft, ft + 92.0, 520.0, 62.0)
    kf.box("kiosk_top", "palestone", 0.0, 90.0, ft + 92.0, ft + 100.0, 540.0, 78.0)
    kf.box("kiosk_rail", "brass", 0.0, 56.0, ft + 22.0, ft + 28.0, 480.0, 5.0)
    for kx in (-160.0, 0.0, 160.0):
        kf.cyl("kiosk_tap", "brass", kx, 90.0, ft + 100.0, ft + 138.0, 2.6)
        kf.cyl("kiosk_seat", "white", kx, -35.0, ft + 66.0, ft + 74.0, 18.0)
        kf.cyl("kiosk_seat_cushion", "cushion_cream", kx, -35.0, ft + 74.0, ft + 80.0, 17.0)
        kf.cyl("kiosk_pole", "black", kx, -35.0, ft, ft + 68.0, 3.0)
        kf.cyl("kiosk_base", "black", kx, -35.0, ft, ft + 4.0, 19.0)
    for gx in (-140.0, 140.0):
        kf.cyl("kiosk_glass", "glass", gx, 70.0, ft + 100.0, ft + 116.0, 3.6)
    kf.cyl("kiosk_candle", "lantern", -220.0, 90.0, ft + 100.0, ft + 112.0, 4.0)
    # back bar north of the counter: dark panel, two lit shelves with bottles
    kf.box("kiosk_back", "black", 0.0, 185.0, ft, ft + 210.0, 480.0, 10.0)
    for i in range(2):
        sz = ft + 80.0 + i * 58.0
        kf.box("kiosk_shelf", "glass", 0.0, 172.0, sz, sz + 4.0, 440.0, 30.0)
        kf.box("kiosk_shelfglow", "shelfglow", 0.0, 176.0, sz + 4.5, sz + 6.0, 430.0, 8.0)
        for j in range(7):
            bx = -180.0 + j * 60.0 + rng.uniform(-5.0, 5.0)
            bh = rng.uniform(16.0, 26.0)
            kf.cyl("kiosk_bottle", rng.choice(("bottle", "glass", "glow", "flowerpink")),
                   bx, 172.0, sz + 4.0, sz + 4.0 + bh, rng.uniform(3.0, 4.2))
    # menu board (pale card on its south face) and a display case on the pad's east end
    kf.box("kiosk_menu", "black", 330.0, 90.0, ft, ft + 120.0, 8.0, 90.0)
    kf.box("kiosk_menu_card", "palestone", 330.0, 43.0, ft + 20.0, ft + 100.0, 70.0, 3.0)
    kf.box("kiosk_case", "glass", 300.0, -120.0, ft, ft + 84.0, 90.0, 160.0)
    kf.box("kiosk_case_inner", "cushion_cream", 300.0, -120.0, ft + 14.0, ft + 74.0, 76.0, 146.0)
    kf.box("kiosk_case_base", "darkmetal", 300.0, -120.0, ft, ft + 14.0, 96.0, 166.0)
    # posts, deep roof, warm underglow, hanging lanterns, lit sign facing south
    for gx in (-280.0, 280.0):
        for gy in (-170.0, 200.0):
            kf.box("kiosk_post", "black", gx, gy, ft, ft + 252.0, 14.0, 14.0)
    kf.box("kiosk_roof", "concrete", 0.0, 15.0, ft + 256.0, ft + 274.0, 700.0, 510.0)
    kf.box("kiosk_fascia", "black", 0.0, 15.0, ft + 240.0, ft + 256.0, 680.0, 490.0)
    kf.box("kiosk_glowstrip", "glow", 0.0, -222.0, ft + 236.0, ft + 240.0, 620.0, 3.0)
    for lx in (-190.0, 0.0, 190.0):
        kf.cyl("kiosk_cord", "black", lx, -150.0, ft + 196.0, ft + 240.0, 1.0)
        kf.cyl("kiosk_cap", "black", lx, -150.0, ft + 186.0, ft + 196.0, 9.0)
        kf.ell("hanging_lantern", "lantern", lx, -150.0, ft + 172.0, 13.0, 13.0, 15.0)
        kf.cyl("kiosk_base_cap", "black", lx, -150.0, ft + 154.0, ft + 160.0, 7.0)
    kf.box("kiosk_sign", "black", 0.0, -205.0, ft + 186.0, ft + 232.0, 520.0, 8.0)
    for hx in (-200.0, 200.0):
        kf.cyl("kiosk_sign_hanger", "black", hx, -205.0, ft + 232.0, ft + 240.0, 1.5)
    kf.text("kiosk_name", name, 0.0, -212.0, ft + 209.0, 24.0, (255, 244, 224), yaw=-90.0)
    kf.light("kiosk_light", 0.0, -60.0, ft + 190.0, 340.0, 950.0, (255, 205, 150))
    bump("bistro kiosks")


def build_planting(f, rng, cx, cy, pz):
    """Trees, round planters, a bamboo screen, ferns and moss at fixed spots clear of the
    paths, the deck, the kiosk pad and the pond; benches facing the water; stone lanterns."""
    sf = Frame(f.b, cx, cy, pz, 0.0)
    ornamental_tree(sf, rng, 2050.0, 1450.0, 0.0, 1.15)
    ornamental_tree(sf, rng, 2150.0, -1450.0, 0.0, 1.0, accent=True)
    ornamental_tree(sf, rng, -2050.0, -1500.0, 0.0, 1.05)
    for i in range(5):                       # bamboo screen along the north edge, east of the kiosk
        bx = 1250.0 + i * 280.0 + rng.uniform(-30.0, 30.0)
        for _ in range(6):
            a = rng.uniform(0.0, 360.0)
            dx, dy = rel(0.0, 0.0, a, rng.uniform(0.0, 34.0), 0.0)
            h = rng.uniform(210.0, 340.0)
            sf.cyl("bamboo_cane", "bamboo", bx + dx, 1780.0 + dy, -3.0, -3.0 + h, rng.uniform(2.2, 3.4))
            sf.ell("bamboo_top", "bamboo", bx + dx, 1780.0 + dy, h - 12.0,
                   rng.uniform(16.0, 26.0), rng.uniform(16.0, 26.0), rng.uniform(11.0, 17.0), yaw=a)
        bump("bamboo clumps")
    for (px, py) in ((1950.0, 850.0), (1950.0, -850.0), (-2300.0, 650.0), (-2300.0, -650.0)):
        planter_shrub(sf, rng, px, py, DECK_TOP if px < 0 else 0.0, 1.0)
    for (fx, fy) in ((1750.0, 1150.0), (1750.0, -1150.0), (-850.0, -1350.0), (-850.0, 1350.0),
                     (1150.0, 1150.0)):
        fern_clump(sf, rng, fx, fy, 0.0, rng.uniform(0.8, 1.2))
    for (mx, my) in ((1700.0, 550.0), (2250.0, -350.0), (-1500.0, -1300.0), (950.0, -1500.0),
                     (-1000.0, 1600.0)):
        moss_mound(sf, rng, mx, my, 0.0, rng.uniform(0.7, 1.1))
    stone_bench(sf, 1980.0, 0.0, 0.0, 180.0)          # east bank, facing west over the pond
    stone_bench(sf, 1350.0, -1150.0, 0.0, 90.0)       # south bank, facing north over the pond
    stone_lantern(sf, rng, 1500.0, -950.0, 0.0, 0.95)
    stone_lantern(sf, rng, -450.0, 950.0, 0.0, 1.0)
    stone_lantern(sf, rng, 1950.0, 300.0, 0.0, 0.9)
    bump("planting groups")


# ------------------------------------------------------------------ one site on one block
def try_spot(b, clear, cx, cy, block, district, bistro_name, entry_name, rng):
    """Try one site centre. Returns True when built (pieces merged, box claimed)."""
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 200.0, hd + 200.0
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}) centre ({cx:.0f},{cy:.0f}): inside the River Walk keep-out")
            return False
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}) centre ({cx:.0f},{cy:.0f}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}) centre ({cx:.0f},{cy:.0f}): ground varies "
            f"{max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return False
    gz = max(zs)
    foot = min(zs) - 100.0
    pz = gz + 12.0                  # terrace top: covers the highest traced ground by 12 cm
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + 900.0,
                          what=f"lily pond bistro {block} ({district})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        f = Frame(local, 0.0, 0.0, 0.0)
        build_platform(f, cx, cy, pz, foot, hw, hd)
        build_entry_paths(f, rng, cx, cy, pz, entry_name)
        build_pond(f, rng, cx, cy, pz)
        build_bridge(f, rng, cx, cy, pz)
        build_bistro_deck(f, rng, cx, cy, pz)
        build_kiosk(f, rng, cx, cy, pz, bistro_name)
        build_planting(f, rng, cx, cy, pz)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"bistro FAILED at {block} ({district}) centre ({cx:.0f},{cy:.0f}), nothing kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, pz + 900.0)
    b.merge(local)
    log(f"built {bistro_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, terrace {pz:.0f})")
    return True


def try_block(b, clear, block, district, bistro_name, entry_name, rng):
    """Try the block centre, then its four quadrant spots. Returns True when one fits."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 200.0, hd + 200.0
    for (ox, oy, tag) in ((0.0, 0.0, "centre"), (-1200.0, -900.0, "SW"), (1200.0, -900.0, "SE"),
                          (-1200.0, 900.0, "NW"), (1200.0, 900.0, "NE")):
        qx, qy = cx + ox, cy + oy
        if (qx - gx < x0 + 500.0 or qx + gx > x1 - 500.0
                or qy - gd < y0 + 500.0 or qy + gd > y1 - 500.0):
            continue
        log(f"try {block} ({district}) {tag} spot ({qx:.0f},{qy:.0f})")
        if try_spot(b, clear, qx, qy, block, district, bistro_name, entry_name, rng):
            return True
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    bump("destroyed", len(gone))

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_SITES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = None
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("plpbx-" + block))
            bistro_name = BISTRO_NAMES[len(built) % len(BISTRO_NAMES)]
            entry_name = ENTRY_NAMES[len(built) % len(ENTRY_NAMES)]
            if try_block(batch, clear, block, district, bistro_name, entry_name, rng):
                placed_here = block
                break
        if placed_here is None:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a lily pond bistro")
        else:
            built.append((district, placed_here))
            log(f"{district}: lily pond bistro placed ({len(built)}/{MAX_SITES})")

    batch.flush()
    log(f"bistros built: {len(built)}/{MAX_SITES} " +
        (", ".join(f"{BISTRO_NAMES[i % len(BISTRO_NAMES)]} ({d} {blk})"
                   for i, (d, blk) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} bistro(s) built; job 875 asks for lily pond bistros in the "
            "parks (every park district was tried; see the skip lines above)")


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
