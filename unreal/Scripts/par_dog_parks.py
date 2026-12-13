"""par_dog_parks: Dog parks in the neighbourhoods (job 565 of the office swarm).

SWARM.md job row 565, word for word:
"| 565 | `par_dog_parks` | Dog parks in the neighbourhoods: fenced lawns, agility hoops and
ramps, water fountains, shade trees, benches, a coffee window | `pdgx_` |
`City/Paradise/DogParks` |  | open |"

Governing text (SWARM.md, "Utopia nights out (550-569, Dec 13): add-only"):
"Ryan (Dec 13): "Tons of places to hang out like clubs, bars, pubs, lounges rooftop views
(like Athens!) ... just add that stuff in everywhere." Same rules as 418-423: additions
only, your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, never inside another
job's footprint, and keep clear of every earlier paradise and hangout job's pieces (read
their prefixes at run time). 551, 562 and 569 sit on sand only and never cut a beach from
318-323. 553 joins the apartment pool decks from the amenity jobs and never moves them.
554 stays on the canal banks and promenades. 555 keeps the boulevard's road and kerbs;
pieces go on pavements and the median only. Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family). No final pass."

And (SWARM.md, top of file, Ryan's utopia rule, in short): the city is a utopia loaded with
places to hang out, added in everywhere, nothing torn out. Every city job adds places where
people gather and talk on top of what is built and never tears out, moves or swaps a built
building for this.

What it builds (label prefix pdgx_, folder City/Paradise/DogParks; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three dog parks in the neighbourhoods (district_plan.theme_blocks("neighborhoods"):
  outskirts_plan "southwest", columns E-G x rows S4-S6, nine 90 m blocks). Candidate sites
  (a 38 x 31 m apron with the fence centred on it) are generated on a 9 m lattice inside
  every block (apron edge at least 6 m inside the block line, so job 34's sidewalks stay
  clear), shuffled once with a fixed seed, and taken in that order. A site is built whole
  or not at all: traced dry land at nine points under the apron (spread at most 250 cm),
  outside the River Walk keep-out, and clear of every existing building, tree and earlier
  job's piece with city_clear.Clearance (checked over the whole apron footprint up to
  950 cm over the ground, then claimed). A spot that is not clear is skipped and logged;
  the next candidate is tried.
- Each park: a fenced lawn (welded-bar fence 130 cm high with posts, top and mid rails,
  vertical bars and a double gate with taller gate posts on the south side), a grass lawn
  inside the fence on its own turf skin over a soil body, an entrance path and a lit
  entrance sign beam over the gate with the park's invented name on both faces.
- Agility course on coloured rubber mats along the fence's long axis: a hoop jump (ring of
  butted segments between two uprights), a bar jump on standards, a slatted A-frame ramp,
  a teeter seesaw on a fulcrum barrel, a fabric tunnel with end rings and straps, six
  weave poles and a pause table.
- A people-and-dog water fountain unit inside the east fence (bubbler basin with a jet and
  foam for people, low drinking bowl for dogs) on a stone pad; four shade trees at the
  lawn corners (root flare, leaning two-stage trunk, layered crowns in three greens);
  benches inside the fence facing the course and outside by the coffee terrace; a waste
  bin and a bag dispenser by the gate.
- A coffee window outside the south fence, west of the gate: a stone serving hut with a
  counter, brass rail, back-bar shelves with bottles, an espresso machine and cups, a
  lit menu board, pendant globes, a sloped awning on steel arms, stools along the counter
  and a lit fascia sign with the invented name BARK & BREW. Two cafe tables with parasols
  and a festoon string on poles beside it, bollard path lights along the entrance path,
  planters flanking the path, shrub and flower planting outside the fence.
- Every park follows the traced ground: the apron top sits 11 cm over the highest sampled
  ground, the fenced lawn 8 cm over the apron, and every footing runs 100 cm under the
  lowest sampled ground, so nothing floats or shows a gap. Whites, greys, glass, brushed
  and dark metal; colour only in the rubber mats, fabrics and flowers. No people, no real
  brands. Point lights cast no shadows and are capped (two per park); the rest of the
  night glow is emissive.

Run in the live editor (PC session only, after job 39 out_southwest whose blocks it
dresses around):
    py "Scripts/par_dog_parks.py"
Log: par_dog_parks.txt next to this script. Safe to re-run: it reloads every reused asset
path first (a missing asset stops the run before anything is destroyed), then destroys
every pdgx_ actor and rebuilds the same parks on the same sites.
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
except Exception:  # noqa: E402
    RWK = None

P = "pdgx_"
FOLDER = "City/Paradise/DogParks"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first, same order as the other paradise jobs.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "mulch": [PD + "MI_ParkX_Mulch"],
    "soil": [LX + "M_Lifex_Soil"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "white": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "water": [PLZ + "M_PLZ_Water"],
    "jet": [PLZ + "M_PLZ_Jet", PLZ + "M_PLZ_Water"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "bark": [PD + "MI_ParkX_Bark"],
    "leaf_a": [PD + "MI_ParkX_Leaf_plane"],
    "leaf_b": [PD + "MI_ParkX_Leaf_lime"],
    "leaf_c": [PLZ + "M_PLZ_LeafC"],
    "shrub": [PLZ + "M_PLZ_Shrub"],
    "mat_sage": [SF + "M_SF_PlasterSage"],
    "mat_navy": [SF + "M_SF_PlasterNavy"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

PARK_NAMES = ["MARLOWE DOG PARK", "TINGWALD DOG PARK", "OSPREY DOG PARK"]
COFFEE_NAME = "BARK & BREW"
MAX_PARKS = 3
MAX_LIGHTS = 8
FLAT_TOL = 250.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
CLEAR_H = 950.0                    # clearance box height over the site ground (cm)
LATTICE = 900.0                    # candidate spacing inside a block (cm)
BLOCK_KEEP = 600.0                 # apron edge at least this far inside the block line (cm)

# Site geometry, local to the fence centre (x east, y north, z up from the lawn top P).
HW = 1500.0                        # fence half width (x): 30 m run
HD = 1000.0                        # fence half depth (y): 20 m run
APRON_X = 1900.0                   # apron half width (38 m across)
APRON_YN = 1250.0                  # apron north edge past the fence centre (y +1250)
APRON_YS = -1850.0                 # apron south edge: coffee terrace and entrance path

LOG = []
COUNT = {}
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
    """Existing materials only. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "water", "jet", "bloom", "flower", "foam")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only
    when the whole park succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, key, p0, p1, r, mat, shadow=True):
        """A z-up, 100 cm tall, 50 cm radius cylinder mesh stretched from p0 (bottom) to p1 (top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(key, CYL, mat, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1].replace('.uasset', '')}", mesh,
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
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def seg(self, label, mk, p0, p1, r):
        """A cylinder from local p0 to local p1 (each (lx, ly, z above the frame))."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        self.b.seg(label, (x0, y0, self.oz + p0[2]), (x1, y1, self.oz + p1[2]), r, mk)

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


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def bench(f, lx, ly, z0, yaw=0.0):
    """A park bench, 2 m: pale stone slats on steel end frames, backrest behind (-ly), faces +ly."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def tree(f, rng, lx, ly, z0, leaf):
    """A shade tree: root flare, two-stage leaning trunk, layered crown with a dark core."""
    tz = z0
    hs = rng.uniform(0.9, 1.15)
    k = rng.uniform(0.9, 1.15)
    f.cyl("tree_flare", "bark", lx, ly, tz - 20.0, tz + 60.0, 42.0)
    f.cyl("tree_trunk_lo", "bark", lx, ly, tz + 40.0, tz + 300.0 * hs, 26.0)
    ox = rng.uniform(-45.0, 45.0)
    oy = rng.uniform(-45.0, 45.0)
    top = tz + 520.0 * hs
    f.seg("tree_trunk_hi", "bark", (lx, ly, tz + 280.0 * hs), (lx + ox, ly + oy, top), 17.0)
    cx, cy = lx + ox, ly + oy
    f.ell("tree_core", "shrub", cx, cy, top + 60.0 * hs, 115.0 * k, 115.0 * k, 105.0 * k)
    f.ell("tree_crown", leaf, cx, cy, top + 130.0 * hs, 205.0 * k, 205.0 * k, 165.0 * k)
    f.ell("tree_crown", leaf, cx + 150.0 * k, cy - 90.0 * k, top + 40.0 * hs, 135.0 * k, 135.0 * k,
          115.0 * k)
    f.ell("tree_crown", leaf, cx - 140.0 * k, cy + 100.0 * k, top + 50.0 * hs, 145.0 * k, 145.0 * k,
          120.0 * k)
    f.ell("tree_crown", leaf, cx + 20.0 * k, cy + 130.0 * k, top + 205.0 * hs, 125.0 * k, 125.0 * k,
          105.0 * k)
    bump("shade trees")


def shrub_at(f, rng, lx, ly, z0, mk="shrub", scale=1.0):
    f.ell("shrub", mk, lx, ly, z0 + 42.0 * scale, 68.0 * scale, 58.0 * scale, 46.0 * scale,
          yaw=rng.uniform(0.0, 180.0))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 13.0, 11.0, 9.0)
    bump("flower dots")


def planter_box(f, lx, ly, z0):
    """A stone planter flanking the entrance path."""
    f.box("plant_body", "planter", lx, ly, z0, z0 + 40.0, 64.0, 180.0)
    f.box("plant_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, 52.0, 168.0)
    for v in (-55.0, 0.0, 55.0):
        f.ell("plant_shrub", "shrub", lx, ly + v, z0 + 72.0, 30.0, 34.0, 30.0)
    bump("planters")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, four sloped fabric panels and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        f.boxc("par_panel", mk, cx, cy, z0 + 232.0 + k * 0.12, 150.0, 200.0, 2.0, yaw=a, pitch=-12.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 240.0, z0 + 254.0, 3.0)
    bump("parasols")


def cafe_table(f, lx, ly, z0, mk):
    """A round cafe table with two stools and a parasol."""
    f.cyl("cafe_base", "black", lx, ly, z0, z0 + 3.0, 24.0)
    f.cyl("cafe_post", "black", lx, ly, z0 + 3.0, z0 + 72.0, 3.0)
    f.cyl("cafe_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 76.0, 38.0)
    for sgn, dyaw in ((1.0, 180.0), (-1.0, 0.0)):
        cf = f.sub(lx + sgn * 78.0, ly, dyaw, z0)
        cf.box("stool_seat", mk, 0.0, 0.0, 62.0, 70.0, 44.0, 44.0)
        cf.cyl("stool_post", "steel", 0.0, 0.0, 4.0, 62.0, 3.5)
        cf.cyl("stool_foot", "steel", 0.0, 0.0, 0.0, 4.0, 16.0)
    parasol(f, lx, ly, z0 + 76.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 30.0, 0.0)
        f.cyl("cafe_glass", "glass", cx, cy, z0 + 76.0, z0 + 88.0, 3.4)
    bump("cafe tables")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=270.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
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
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ fence
def build_fence(f):
    """The welded-bar fence round the lawn: posts, rails, vertical bars, double gate south."""
    fh = 130.0
    # rails: bottom, mid and top on all four sides (corner joints overlap inside the corner posts)
    sides = []
    for fy in (HD, -HD):
        sides.append((fy, True))
    for fx in (HW, -HW):
        sides.append((fx, False))

    def rail_runs(along_x, fixed):
        """(a0, a1) runs along one side, skipping the gate opening on the south side."""
        if along_x:
            if fixed < 0:
                return [(-HW, -130.0), (130.0, HW)]
            return [(-HW, HW)]
        return [(-HD, HD)]

    for (fixed, along_x) in sides:
        for (a0, a1) in rail_runs(along_x, fixed):
            mid = (a0 + a1) / 2.0
            ln = a1 - a0
            if along_x:
                f.box("fence_rail_top", "darkmetal", mid, fixed, fh - 8.0, fh - 3.0, ln, 4.0)
                f.box("fence_rail_mid", "darkmetal", mid, fixed, 62.0, 66.0, ln, 3.5)
                f.box("fence_rail_bot", "darkmetal", mid, fixed, 6.0, 10.0, ln, 3.5)
            else:
                f.box("fence_rail_top", "darkmetal", fixed, mid, fh - 8.0, fh - 3.0, 4.0, ln)
                f.box("fence_rail_mid", "darkmetal", fixed, mid, 62.0, 66.0, 3.5, ln)
                f.box("fence_rail_bot", "darkmetal", fixed, mid, 6.0, 10.0, 3.5, ln)
    # vertical welded bars every 50 cm, skipping the gate opening
    xs = [x for x in range(int(-HW), int(HW) + 1, 50)]
    ys = [y for y in range(int(-HD), int(HD) + 1, 50)]
    for x in xs:
        if abs(x) >= 130:
            f.box("fence_bar", "darkmetal", float(x), -HD, 12.0, fh - 8.0, 1.8, 1.8)
        f.box("fence_bar", "darkmetal", float(x), HD, 12.0, fh - 8.0, 1.8, 1.8)
    for y in ys:
        if abs(y) < HD - 1:
            f.box("fence_bar", "darkmetal", -HW, float(y), 12.0, fh - 8.0, 1.8, 1.8)
            f.box("fence_bar", "darkmetal", HW, float(y), 12.0, fh - 8.0, 1.8, 1.8)
    # posts: corners, every 250 cm along the sides, gate posts taller with ball finials
    for (px, py) in ((-HW, -HD), (HW, -HD), (-HW, HD), (HW, HD)):
        f.cyl("fence_post", "black", px, py, -12.0, fh + 4.0, 6.0)
        f.ell("fence_postball", "black", px, py, fh + 10.0, 8.0, 8.0, 8.0)
    for x in range(int(-HW) + 250, int(HW), 250):
        if abs(x) >= 130:
            f.cyl("fence_post", "black", float(x), -HD, -12.0, fh + 4.0, 5.0)
        f.cyl("fence_post", "black", float(x), HD, -12.0, fh + 4.0, 5.0)
    for y in range(int(-HD) + 250, int(HD), 250):
        f.cyl("fence_post", "black", -HW, float(y), -12.0, fh + 4.0, 5.0)
        f.cyl("fence_post", "black", HW, float(y), -12.0, fh + 4.0, 5.0)
    for sgn in (-1.0, 1.0):
        f.cyl("gate_post", "black", sgn * 130.0, -HD, -12.0, fh + 18.0, 7.0)
        f.ell("gate_postball", "brass", sgn * 130.0, -HD, fh + 24.0, 9.0, 9.0, 9.0)
        f.box("gate_postfoot", "stone", sgn * 130.0, -HD, -6.0, 6.0, 30.0, 30.0)
    # double gate: two framed panels filling the opening, hinges on the gate posts
    for sgn in (-1.0, 1.0):
        gx = sgn * 65.0
        f.box("gate_panel_top", "steel", gx, -HD, fh - 14.0, fh - 9.0, 128.0, 3.5)
        f.box("gate_panel_bot", "steel", gx, -HD, 12.0, 17.0, 128.0, 3.5)
        f.box("gate_panel_mid", "steel", gx, -HD, 64.0, 68.0, 128.0, 3.5)
        for off in (-58.0, -20.0, 20.0, 58.0):
            f.box("gate_panel_bar", "steel", gx + off, -HD, 17.0, fh - 14.0, 2.0, 2.0)
        f.box("gate_panel_stile_l", "darkmetal", gx - 62.0, -HD, 12.0, fh - 9.0, 4.0, 4.0)
        f.box("gate_panel_stile_r", "darkmetal", gx + 62.0, -HD, 12.0, fh - 9.0, 4.0, 4.0)
        for hz in (26.0, 104.0):
            f.cyl("gate_hinge", "brass", sgn * 128.0, -HD, hz, hz + 10.0, 3.2)
        f.ell("gate_latch", "brass", sgn * 8.0, -HD - 5.0, 88.0, 4.0, 3.0, 6.0)
    bump("fence panels")


# ------------------------------------------------------------------ agility
def agility_mat(f, cx, cy, sx, sy, mk):
    f.box("agility_mat", mk, cx, cy, 0.0, 4.0, sx, sy)
    bump("agility mats")


def build_agility(f):
    """The agility course along the long axis (y = 0), on rubber mats standing on the lawn (z 0..4)."""
    mz = 4.0
    # hoop jump at x -1000: two uprights and an open ring threaded through them
    agility_mat(f, -1000.0, 0.0, 210.0, 210.0, "mat_navy")
    hx, hy, cz, rr = -1000.0, 0.0, mz + 108.0, 52.0
    for sgn in (-1.0, 1.0):
        f.cyl("hoop_leg", "steel", hx, hy + sgn * (rr + 6.0), mz, cz, 4.0)
        f.box("hoop_foot", "darkmetal", hx, hy + sgn * (rr + 6.0), mz, mz + 6.0, 44.0, 14.0)
    ring_pts = [(hx, hy + rr * math.cos(math.radians(d)), cz + rr * math.sin(math.radians(d)))
                for d in range(0, 360, 30)]
    for i in range(len(ring_pts)):
        f.seg("hoop_ring", "steel", ring_pts[i], ring_pts[(i + 1) % len(ring_pts)], 3.5)
    # bar jump at x -450: two standards, feet and a banded bar
    agility_mat(f, -450.0, 0.0, 210.0, 210.0, "mat_sage")
    jx = -450.0
    for sgn in (-1.0, 1.0):
        f.box("jump_standard", "steel", jx, sgn * 62.0, mz, mz + 86.0, 7.0, 7.0)
        f.box("jump_foot", "darkmetal", jx, sgn * 62.0, mz, mz + 6.0, 52.0, 12.0)
        f.ell("jump_knob", "brass", jx, sgn * 62.0, mz + 90.0, 5.0, 5.0, 5.0)
    f.rod("jump_bar", "white", jx, -46.5, mz + 70.0, 47.0, 3.6, roll=90.0)
    f.rod("jump_bar", "fabric_navy", jx, 0.0, mz + 70.0, 46.0, 3.8, roll=90.0)
    f.rod("jump_bar", "white", jx, 46.5, mz + 70.0, 47.0, 3.6, roll=90.0)
    # A-frame ramp at x 150: two slatted planks meeting at an apex platform
    agility_mat(f, 150.0, 0.0, 470.0, 170.0, "mat_navy")
    ax, apex_h, half_run = 150.0, 175.0, 175.0
    plank_len = math.hypot(half_run, apex_h)
    ang = math.degrees(math.atan2(apex_h, half_run))
    ux, uz = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for sgn, pitch in ((1.0, -ang), (-1.0, ang)):
        pcx = ax + sgn * half_run / 2.0
        pcz = mz + apex_h / 2.0
        f.boxc("aframe_plank", "steel", pcx, 0.0, pcz, plank_len, 92.0, 5.0, pitch=pitch)
        # slats sitting on the plank's top face, walking down from the apex
        dx = sgn * ux
        dz = -uz
        nx, nz = -dz, dx
        if nz < 0:
            nx, nz = -nx, -nz
        for d in (42.0, 96.0, 150.0, 204.0):
            if d > plank_len - 12.0:
                continue
            sxp = ax + dx * d + nx * 4.0
            szp = mz + apex_h + dz * d + nz * 4.0
            wx, wy = f.world(sxp, 0.0)
            f.b.box("aframe_slat", "darkmetal", wx, wy, f.oz + szp, 20.0, 92.0, 3.0, f.yaw, pitch, 0.0)
        # foot pad where the plank meets the mat
        f.box("aframe_foot", "darkmetal", ax + sgn * half_run, 0.0, mz, mz + 5.0, 26.0, 96.0)
    f.box("aframe_apex", "darkmetal", ax, 0.0, mz + apex_h - 4.0, mz + apex_h + 4.0, 42.0, 98.0)
    # teeter seesaw at x 720: fulcrum barrel, tilted plank, end stops
    agility_mat(f, 720.0, 0.0, 310.0, 130.0, "mat_sage")
    tz = mz + 36.0
    f.box("teeter_base", "stone", 720.0, 0.0, mz, mz + 16.0, 56.0, 76.0)
    f.rod("teeter_barrel", "darkmetal", 720.0, 0.0, tz, 72.0, 11.0, roll=90.0)
    tang = 8.0
    f.boxc("teeter_plank", "steel", 720.0, 0.0, tz + 13.0, 270.0, 38.0, 5.0, pitch=-tang)
    for sgn in (-1.0, 1.0):
        ex = 720.0 + sgn * 118.0
        ez = tz + 13.0 - sgn * math.sin(math.radians(tang)) * 118.0
        f.boxc("teeter_cap", "fabric_navy", ex, 0.0, ez + 4.0, 26.0, 40.0, 4.0, pitch=-tang)
        bump("teeter caps")
    # fabric tunnel along x at y -550: body, dark open ends, straps
    agility_mat(f, -200.0, -550.0, 350.0, 130.0, "mat_sage")
    tcz = mz + 46.0
    f.rod("tunnel_body", "fabric_navy", -200.0, -550.0, tcz, 300.0, 46.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        f.rod("tunnel_mouth", "black", -200.0 + sgn * 156.0, -550.0, tcz, 12.0, 43.0, pitch=90.0)
        f.rod("tunnel_strap", "steel", -200.0 + sgn * 110.0, -550.0, tcz, 10.0, 49.0, pitch=90.0)
    # weave poles: six poles in a line along the north side
    agility_mat(f, -345.0, 550.0, 980.0, 140.0, "mat_navy")
    for i in range(6):
        wx = -800.0 + i * 135.0
        f.cyl("weave_pole", "white", wx, 550.0, mz, mz + 96.0, 3.5)
        f.cyl("weave_base", "darkmetal", wx, 550.0, mz, mz + 5.0, 12.0)
    # pause table south-east of the lane, on its own mat
    px, py = 1080.0, -420.0
    agility_mat(f, px, py, 180.0, 120.0, "mat_sage")
    f.box("pause_top", "steel", px, py, mz + 50.0, mz + 57.0, 135.0, 72.0)
    f.box("pause_edge", "darkmetal", px, py, mz + 57.0, mz + 60.0, 139.0, 76.0)
    for dx in (-52.0, 52.0):
        for dy in (-26.0, 26.0):
            f.cyl("pause_leg", "darkmetal", px + dx, py + dy, mz, mz + 50.0, 4.0)


def build_water_station(f):
    """People-and-dog fountain unit inside the east fence on a stone pad (z 0 = lawn top)."""
    f.box("fountain_pad", "stone", 1300.0, 330.0, 0.0, 7.0, 340.0, 560.0)
    # people's bubbler: pedestal, basin, rim disc, water sheet on the rim, bubbler head and jet
    bx, by = 1330.0, 470.0
    f.cyl("bubbler_pedestal", "steel", bx, by, 7.0, 84.0, 10.0)
    f.cyl("bubbler_base", "darkmetal", bx, by, 7.0, 16.0, 24.0)
    f.cyl("bubbler_basin", "steel", bx, by, 84.0, 95.0, 36.0)
    f.cyl("bubbler_rim", "darkmetal", bx, by, 95.0, 97.0, 38.0)
    f.cyl("bubbler_water", "water", bx, by, 97.0, 99.0, 31.0)
    f.cyl("bubbler_head", "darkmetal", bx, by, 97.0, 110.0, 4.0)
    f.cyl("bubbler_jet", "jet", bx, by, 110.0, 126.0, 2.4)
    f.ell("bubbler_spray", "jet", bx, by, 128.0, 7.0, 7.0, 5.0)
    # dog bowl beside it: low pedestal, wide bowl, water sheet
    dx, dy = 1330.0, 190.0
    f.box("dogbowl_pedestal", "stone", dx, dy, 7.0, 24.0, 52.0, 52.0)
    f.cyl("dogbowl_bowl", "steel", dx, dy, 24.0, 38.0, 32.0)
    f.cyl("dogbowl_rim", "darkmetal", dx, dy, 38.0, 40.0, 34.0)
    f.cyl("dogbowl_water", "water", dx, dy, 40.0, 42.0, 28.0)
    f.cyl("dogbowl_fill", "steel", dx, dy + 33.0, 7.0, 34.0, 5.0)
    bump("water fountains", 2)


# ------------------------------------------------------------------ coffee window
def coffee_window(f, rng):
    """The coffee window outside the south fence: serving hut facing local +y of its subframe.
    f is the outside frame (oz = apron top); the hut stands on its own slab."""
    cf = f.sub(-950.0, -1450.0, 180.0, 0.0)   # yaw 180: local +y (the serving hatch) faces south
    cf.box("ksk_slab", "stone", 0.0, 30.0, 0.0, 8.0, 560.0, 560.0)
    hf = cf.sub(0.0, 0.0, 0.0, 8.0)
    # hut walls: side walls, back wall, low serving wall, counter with brass rail
    hf.box("ksk_side_w", "stone", -230.0, 0.0, 0.0, 260.0, 24.0, 340.0)
    hf.box("ksk_side_e", "stone", 230.0, 0.0, 0.0, 260.0, 24.0, 340.0)
    hf.box("ksk_back", "stone", 0.0, -158.0, 0.0, 260.0, 436.0, 24.0)
    hf.box("ksk_serve_wall", "stone", 0.0, 140.0, 0.0, 100.0, 436.0, 40.0)
    hf.box("ksk_counter", "stonewhite", 0.0, 150.0, 100.0, 108.0, 480.0, 80.0)
    hf.box("ksk_led", "bulb_warm", 0.0, 112.0, 90.0, 96.0, 440.0, 4.0)
    hf.boxc("ksk_rail", "brass", 0.0, 196.0, 66.0, 440.0, 4.0, 4.0)
    # glazed side window on the west wall, dark glass with a slim frame
    hf.box("ksk_sideglass", "glass", -244.0, 0.0, 96.0, 196.0, 5.0, 210.0)
    hf.box("ksk_sideglass_frame", "black", -245.0, 0.0, 196.0, 203.0, 6.0, 222.0)
    hf.box("ksk_sideglass_sill", "black", -245.0, 0.0, 89.0, 96.0, 6.0, 222.0)
    # roof slab with dark fascia band and the lit name panel butted to its face
    hf.box("ksk_roof", "concrete", 0.0, -9.0, 260.0, 282.0, 520.0, 400.0)
    hf.box("ksk_fascia", "black", 0.0, 186.0, 234.0, 282.0, 520.0, 14.0)
    hf.box("ksk_sign", "black", 0.0, 196.0, 196.0, 244.0, 420.0, 10.0)
    hf.text("ksk_name", COFFEE_NAME, 0.0, 204.0, 220.0, 24.0, (255, 236, 205), yaw=90.0)
    # back bar: shelves with bottles, warm glow strip, espresso machine and cup stack
    for zi in (120.0, 175.0, 230.0):
        hf.box("ksk_shelf", "darkmetal", 0.0, -140.0, zi, zi + 6.0, 380.0, 30.0)
        for i in range(7):
            bx = -150.0 + i * 50.0 + (12.0 if int(zi) % 2 else 0.0)
            mk = "bottle" if (i + int(zi)) % 3 else "glass"
            hf.cyl("ksk_bottle", mk, bx, -140.0, zi + 6.0, zi + 31.0, 4.6)
    hf.box("ksk_backled", "bulb_warm", 0.0, -124.0, 211.0, 216.0, 380.0, 4.0)
    hf.box("ksk_machine", "steel", 130.0, 30.0, 108.0, 152.0, 104.0, 64.0)
    hf.box("ksk_machine_top", "darkmetal", 130.0, 30.0, 152.0, 158.0, 108.0, 68.0)
    hf.rod("ksk_cuprail", "brass", 130.0, 30.0, 166.0, 96.0, 1.8, pitch=90.0)
    for dx in (-30.0, 0.0, 30.0):
        hf.cyl("ksk_cup", "white", 130.0 + dx, 30.0, 158.0, 168.0, 5.0)
    hf.cyl("ksk_grinder", "black", -40.0, 24.0, 108.0, 140.0, 11.0)
    hf.cyl("ksk_grinder_cap", "darkmetal", -40.0, 24.0, 140.0, 146.0, 12.0)
    # menu board beside the hatch, glowing face
    hf.box("ksk_menu_post", "black", 260.0, 120.0, 0.0, 190.0, 10.0, 10.0)
    hf.box("ksk_menu", "glow_warm", 260.0, 120.0, 120.0, 200.0, 170.0, 6.0)
    hf.text("ksk_menu_text", "ESPRESSO MUFFINS", 260.0, 124.0, 160.0, 11.0, (60, 38, 20), yaw=90.0)
    # awning over the counter on two steel arms, pendant globes under the fascia
    hf.box("ksk_awning", "fabric_cream", 0.0, 250.0, 250.0, 258.0, 480.0, 200.0, pitch=-10.0)
    for sx in (-200.0, 200.0):
        hf.cyl("ksk_arm", "steel", sx, 200.0, 108.0, 252.0, 3.0)
    for sx in (-150.0, 0.0, 150.0):
        hf.cyl("ksk_pendant_rod", "black", sx, 205.0, 196.0, 214.0, 1.4)
        hf.ell("ksk_pendant", "bulb_warm", sx, 205.0, 188.0, 9.0, 9.0, 10.0)
    # stools along the serving counter (outside, on the queue slab)
    for i in range(4):
        sx = -165.0 + i * 110.0
        cf.cyl("ksk_stool_seat", "fabric_navy", sx, 262.0, 70.0, 78.0, 22.0)
        cf.cyl("ksk_stool_post", "steel", sx, 262.0, 12.0, 70.0, 3.5)
        cf.cyl("ksk_stool_foot", "steel", sx, 262.0, 8.0, 12.0, 15.0)
    hf.light("ksk_light", 0.0, 0.0, 300.0, 50.0, 950.0)
    bump("coffee windows")


# ------------------------------------------------------------------ one park
def park_base(b, cx, cy, gz, foot):
    """Ground works: apron, fenced-lawn turf skin, entrance path. Returns (A, P) tops."""
    ax0, ax1 = cx - APRON_X, cx + APRON_X
    ay0, ay1 = cy + APRON_YS, cy + APRON_YN
    b.box("apron_soil", "soil", cx, (ay0 + ay1) / 2.0, foot, gz + 5.0, ax1 - ax0, ay1 - ay0)
    b.box("apron_grass", "grass", cx, (ay0 + ay1) / 2.0, gz + 5.0, gz + 11.0, ax1 - ax0, ay1 - ay0)
    A = gz + 11.0
    # fenced lawn: soil body and turf skin inside the fence line (top distinct from the apron)
    b.box("lawn_soil", "soil", cx, cy, foot, gz + 17.0, 2 * HW, 2 * HD)
    b.box("lawn_turf", "turf", cx, cy, gz + 17.0, gz + 19.0, 2 * HW, 2 * HD)
    P = gz + 19.0
    # entrance path from the apron south edge to the gate (top 3 cm over the apron grass)
    b.box("path_gate", "pave", cx, cy - 1425.0, A, A + 3.0, 240.0, 850.0)
    # kerb edging round the apron, with a gap where the path meets the south edge
    b.box("kerb_n", "kerb", cx, ay1 - 15.0, foot, A + 14.0, ax1 - ax0, 30.0)
    b.box("kerb_e", "kerb", ax1 - 15.0, cy + (APRON_YN + APRON_YS) / 2.0, foot, A + 14.0, 30.0,
          ay1 - ay0)
    b.box("kerb_w", "kerb", ax0 + 15.0, cy + (APRON_YN + APRON_YS) / 2.0, foot, A + 14.0, 30.0,
          ay1 - ay0)
    b.box("kerb_s_w", "kerb", cx + (-APRON_X - 140.0) / 2.0, ay0 + 15.0, foot, A + 14.0,
          APRON_X - 140.0, 30.0)
    b.box("kerb_s_e", "kerb", cx + (140.0 + APRON_X) / 2.0, ay0 + 15.0, foot, A + 14.0,
          APRON_X - 140.0, 30.0)
    return A, P


def build_park(b, cx, cy, gz, foot, name, rng):
    """The whole dog park with its fence centre at (cx, cy); (A, P) come from park_base."""
    A, P = park_base(b, cx, cy, gz, foot)
    fin = Frame(b, cx, cy, P, 0.0)      # inside-fence elements stand on the lawn top P
    fout = Frame(b, cx, cy, A, 0.0)     # outside elements stand on the apron grass A
    build_fence(fin)
    build_agility(fin)
    build_water_station(fin)
    # shade trees at the four lawn corners, clear of the course and the weave line
    leaves = ["leaf_a", "leaf_b", "leaf_c", "leaf_a"]
    for k, (tx, ty) in enumerate(((-1250.0, -750.0), (1250.0, -750.0),
                                  (-1250.0, 750.0), (1250.0, 750.0))):
        tree(fin, rng, tx, ty, 0.0, leaves[k % len(leaves)])
    # benches inside facing the course from the north fence, outside facing the fence
    bench(fin, -550.0, 830.0, 0.0, yaw=180.0)
    bench(fin, 550.0, 830.0, 0.0, yaw=180.0)
    bench(fout, 720.0, -1550.0, 0.0, yaw=0.0)
    # waste bin and bag dispenser inside by the gate
    fin.cyl("dog_bin", "darkmetal", 300.0, -800.0, 0.0, 84.0, 26.0)
    fin.cyl("dog_bin_lid", "black", 300.0, -800.0, 84.0, 96.0, 30.0)
    fin.cyl("bag_post", "black", 440.0, -800.0, 0.0, 132.0, 4.0)
    fin.box("bag_box", "steel", 440.0, -800.0, 82.0, 132.0, 42.0, 16.0)
    fin.text("bag_text", "BAGS", 440.0, -810.0, 107.0, 11.0, (30, 30, 32), yaw=270.0)
    bump("bins and dispensers", 2)
    # entrance sign beam over the gate, name on both faces
    gf = fout.sub(0.0, -HD, 0.0, 0.0)
    for sgn in (-1.0, 1.0):
        gf.box("gate_sign_post", "stone", sgn * 185.0, 0.0, 0.0, 215.0, 30.0, 30.0)
        gf.box("gate_sign_cap", "stonewhite", sgn * 185.0, 0.0, 215.0, 224.0, 38.0, 38.0)
    gf.box("gate_beam", "black", 0.0, 0.0, 196.0, 218.0, 400.0, 16.0)
    gf.box("gate_signpanel", "black", 0.0, 0.0, 218.0, 268.0, 400.0, 10.0)
    gf.text("gate_name_s", name, 0.0, -8.0, 243.0, 20.0, (255, 236, 205), yaw=270.0)
    gf.text("gate_name_n", name, 0.0, 8.0, 243.0, 20.0, (255, 236, 205), yaw=90.0)
    gf.boxc("gate_lamp", "bulb_warm", 0.0, 0.0, 190.0, 30.0, 12.0, 14.0)
    gf.light("gate_light", 0.0, 0.0, 230.0, 35.0, 750.0)
    bump("entrance signs")
    # outside planting: shrubs along the north fence, flower beds east and west
    for sx in (-1200.0, -400.0, 400.0, 1200.0):
        shrub_at(fout, rng, sx, 1120.0, 0.0, scale=rng.uniform(0.9, 1.2))
    for sgn in (-1.0, 1.0):
        fout.box("bed_mulch", "mulch", sgn * 1720.0, -150.0, -4.0, 3.0, 180.0, 1500.0)
        for wy in (-750.0, -150.0, 450.0):
            shrub_at(fout, rng, sgn * 1720.0, wy, 3.0, scale=rng.uniform(0.8, 1.1))
            flower_dot(fout, rng, sgn * 1720.0, wy + 240.0 if wy < 450 else wy - 240.0, 3.0)
    # bollard lights flanking the entrance path, planters at its foot
    for (bx, by) in ((-175.0, -1250.0), (175.0, -1250.0), (-175.0, -1650.0), (175.0, -1650.0)):
        bollard(fout, bx, by, 0.0)
    planter_box(fout, -420.0, -1600.0, 0.0)
    planter_box(fout, 420.0, -1600.0, 0.0)
    # coffee window west of the gate, cafe tables east of the hut, festoon over the terrace edge
    coffee_window(fout, rng)
    cafe_table(fout, -200.0, -1400.0, 0.0, "fabric_cream")
    cafe_table(fout, 300.0, -1600.0, 0.0, "fabric_navy")
    for (px, py) in ((-450.0, -1150.0), (550.0, -1150.0)):
        fout.cyl("fest_pole", "black", px, py, 0.0, 380.0, 4.0)
        fout.cyl("fest_foot", "darkmetal", px, py, 0.0, 5.0, 12.0)
    wx0, wy0 = fout.world(-450.0, -1150.0)
    wx1, wy1 = fout.world(550.0, -1150.0)
    festoon(b, wx0, wy0, fout.oz + 374.0, wx1, wy1, fout.oz + 374.0)
    bump("dog parks")
    return A, P


def try_site(b, clear, block, cx, cy, name, rng):
    """Try one candidate site (fence centre cx, cy). Returns True when built and claimed."""
    x0, x1, y0, y1 = OP.block(block)
    ax0, ax1 = cx - APRON_X, cx + APRON_X
    ay0, ay1 = cy + APRON_YS, cy + APRON_YN
    if (ax0 < x0 + BLOCK_KEEP or ax1 > x1 - BLOCK_KEEP
            or ay0 < y0 + BLOCK_KEEP or ay1 > y1 - BLOCK_KEEP):
        return False
    acy = (ay0 + ay1) / 2.0
    pts = [(ax0 + 250.0, ay0 + 250.0), (ax1 - 250.0, ay0 + 250.0),
           (ax0 + 250.0, ay1 - 250.0), (ax1 - 250.0, ay1 - 250.0),
           (cx, acy), (ax0 + 250.0, acy), (ax1 - 250.0, acy),
           (cx, ay0 + 250.0), (cx, ay1 - 250.0)]
    for (qx, qy) in pts:
        if keepout(qx, qy):
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): inside the River Walk keep-out")
            return False
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} at ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} at ({cx:.0f}, {cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm "
            f"over limit {FLAT_TOL:.0f}")
        return False
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(ax0, ax1, ay0, ay1, foot, gz + CLEAR_H,
                          what=f"dog park {block} at ({cx:.0f}, {cy:.0f})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        A, P = build_park(local, cx, cy, gz, foot, name, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"park FAILED on {block} at ({cx:.0f}, {cy:.0f}), nothing from it kept: {e}\n"
            f"{traceback.format_exc()[-1200:]}")
        return False
    clear.claim(ax0, ax1, ay0, ay1, foot, gz + CLEAR_H)
    b.merge(local)
    log(f"built {name} on {block} at ({cx:.0f}, {cy:.0f}, apron {A:.0f}, lawn {P:.0f})")
    return True


def candidates():
    """All lattice candidate fence centres in the neighbourhoods blocks, shuffled once."""
    out = []
    for block in DP.theme_blocks("neighborhoods"):
        x0, x1, y0, y1 = OP.block(block)
        cx_lo, cx_hi = x0 + BLOCK_KEEP + APRON_X, x1 - BLOCK_KEEP - APRON_X
        cy_lo, cy_hi = y0 + BLOCK_KEEP - APRON_YS, y1 - BLOCK_KEEP - APRON_YN
        nx = max(1, int((cx_hi - cx_lo) / LATTICE) + 1)
        ny = max(1, int((cy_hi - cy_lo) / LATTICE) + 1)
        for i in range(nx):
            for j in range(ny):
                cx = cx_lo + i * LATTICE
                cy = cy_lo + j * LATTICE
                out.append((block, cx, cy))
    random.Random(565565).shuffle(out)
    return out


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy, name)
    tried = 0

    for (block, cx, cy) in candidates():
        if len(built) >= MAX_PARKS:
            break
        # never crowd two parks: the claim blocks overlaps, this keeps a street gap between them
        if any(abs(cx - bx) < 4600.0 and abs(cy - by) < 4600.0 for _, bx, by, _ in built):
            continue
        name = PARK_NAMES[len(built) % len(PARK_NAMES)]
        rng = random.Random(OP.seed(block) * 7919 + int(cx // 100) * 31 + int(cy // 100))
        tried += 1
        if try_site(batch, clear, block, cx, cy, name, rng):
            built.append((block, cx, cy, name))

    batch.flush()
    log(f"dog parks built: {len(built)}/{MAX_PARKS} " +
        (", ".join(f"{n} ({blk} at {x:.0f}, {y:.0f})" for blk, x, y, n in built) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log(f"candidates tried: {tried}; spots not clear: {clear.skipped}")
    if len(built) < MAX_PARKS:
        log(f"NOTE: only {len(built)} of {MAX_PARKS} parks built; every lattice candidate in the "
            "neighbourhoods blocks was tried (see the skip lines above)")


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
