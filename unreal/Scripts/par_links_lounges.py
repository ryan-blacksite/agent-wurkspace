"""par_links_lounges: a seaside golf course clubhouse on the outskirts (job 715 of the office swarm).

SWARM.md job row 715, word for word:
"| 715 | `par_links_lounges` | A seaside golf course clubhouse on the outskirts: a clubhouse with a terrace bar, a putting green, a few links holes along the shore | `plnkx_` | `City/Paradise/LinksLounges` |  | open |"

Governing text (SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)"): add-only
hangouts for every family, with the same rules as 650-669: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. Every RULES.md pass
holds. No final pass.

What it builds (label prefix plnkx_, folder City/Paradise/LinksLounges; existing
materials, engine shapes and existing project meshes only, no new assets, nothing hidden,
nothing removed except its own prefix):
- One "DUNEHOUSE LINKS" seaside links lounge on the first fitting outer ring 3 block
  tried in order: a 72 x 74 m site centred in its 90 m block (5 m+ inside the block line,
  so by construction off the avenues and cross streets, which run between blocks), traced
  dry land everywhere under it (spread at most 300 cm), clear of every existing building
  with `city_clear.Clearance`, and clear of the River Walk keep-out. A block with no
  land, water under it, or too much slope is logged and the next is tried.
- A single-storey clubhouse (white render, full glass front to the course, flat roof with
  a parapet cap): a terrace bar with a stone counter, stools, a back bar with lit
  bottles, lounge sofas, dining tables with parasols, planters with palms, festoon
  strings, glass rails, and a lit fascia sign with the invented name.
- A putting green beside the clubhouse (three cups with flagsticks, a bench, a sign).
- Three short links holes running north toward a shore lagoon along the east edge: tee
  boxes with markers, mowed fairway bands, a sand bunker with raked ripples beside each
  fairway, dune mounds between holes, and a green with a cup, flagstick and ring at each
  end. The lagoon is a sand beach sloping into a water sheet with stone edging, steps
  visible under the surface, and a small timber jetty.
- A south entry gate with pylons and the lit name, a check-in kiosk, paved walks, a
  perimeter fence with a gate gap, palms in stone planters, shrubs and flower dots.
  Point lights cast no shadows and are capped; the rest of the night glow is emissive.
  No people, no real brands, no browns.

Run in the live editor (PC session only):
    py "Scripts/par_links_lounges.py"
Log: par_links_lounges.txt next to this script. Safe to re-run: it destroys every
plnkx_ actor first (after every reused asset path has been loaded, so a missing asset
stops the run before anything is destroyed) and then rebuilds on the same block.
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

P = "plnkx_"
FOLDER = "City/Paradise/LinksLounges"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
GD = "/Game/City/Grid/"
TR = "/Game/City/Traffic/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified in unreal/Content.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "asphalt": [GD + "MI_Grid_Asphalt_Cross"],
    "paint": [GD + "MI_Grid_PaintWhite"],
    "soil": [PLZ + "M_PLZ_Soil"],
    "sand": [BAY + "M_Bay_Sand"],
    "rock": [BAY + "MI_Bay_Rock"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "blinds": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": [TR + "M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "water": [PLZ + "M_PLZ_Water"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "fabric_red": [SF + "M_SF_AwningRed"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "leaf": [LX + "M_Lifex_Leaf"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAME = "DUNEHOUSE LINKS"
BAR_NAME = "TERRACE BAR"
# Outer ring 3 edge blocks first (quietest outskirts ground), then resort/lakeside rows.
EDGE_BLOCKS = ["K-S9", "J-S9", "K-S10", "J-S10", "K-N9", "J-N9",
               "K-N8", "J-N8", "G-S10", "F-S10", "G-N9", "F-N9"]

SITE_W, SITE_D = 7200.0, 7400.0   # one facility's site, 72 x 74 m
APRON = 250.0                      # grass apron past the site edge
FLAT_TOL = 300.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 14

# Facility frame (origin at the clubhouse terrace centre, +y toward the holes/shore).
CLUB_HW, CLUB_HD = 1500.0, 700.0  # clubhouse half width / half depth
CLUB_CY = -2600.0                 # clubhouse centre ly
TERR_D = 900.0                    # terrace depth north of the clubhouse front
HOLE_X = (-2500.0, -500.0, 1500.0)
FAIR_HW = 650.0                   # fairway half width
TEE_Y, GREEN_Y = -1000.0, 2400.0
LAG_X0, LAG_X1 = 2500.0, 3300.0   # shore lagoon strip (east edge)
LAG_Y0, LAG_Y1 = -3300.0, 3300.0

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
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue."""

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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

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


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 200.0, 18.0)
    for z0b, z1b in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, z0b, z1b, 200.0, 6.0)
    for sx in (-88.0, 88.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A ribbed market parasol: a black pole, two stacked fabric discs and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 240.0, 2.5)
    # two stacked shrinking discs read as a ribbed canopy from below
    f.cyl("par_canopy", mk, lx, ly, z0 + 214.0, z0 + 230.0, 118.0, ry=118.0)
    f.cyl("par_canopy_top", mk, lx, ly, z0 + 230.0, z0 + 244.0, 70.0, ry=70.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 242.0, z0 + 256.0, 3.0)
    bump("parasols")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    bump("chairs")


def dining_table(f, lx, ly, z0, mk):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 72.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    parasol(f, lx, ly, z0 + 78.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 34.0, 0.0)
        f.cyl("dtab_glass", "glass", cx, cy, z0 + 78.0, z0 + 90.0, 3.4)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", sx, sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "bloom", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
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
        b.box("fest_wire", "blinds", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, pt in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "blinds", pt[0], pt[1], pt[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", pt[0], pt[1], pt[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ clubhouse
CLUB_H = 420.0       # clubhouse wall height (single storey + parapet)
TERR_Z = 40.0        # terrace slab top above the pad


def build_clubhouse(f, rng):
    """White-render clubhouse with a glass front to the course, entry canopy, flat
    roof and parapet. (The terrace bar is built by build_terrace_bar.)"""
    cx, cyd = 0.0, CLUB_CY
    # plinth and floor
    f.box("club_plinth", "stone", cx, cyd, -40.0, 40.0, 2 * CLUB_HW + 120.0, 2 * CLUB_HD + 120.0)
    f.box("club_floor", "concrete", cx, cyd, 40.0, 52.0, 2 * CLUB_HW, 2 * CLUB_HD)
    # back and side walls: white piers with a lit glass band (front is full glass)
    for (wz0, wz1, gz0, gz1) in ((52.0, 52.0 + CLUB_H, 52.0 + 120.0, 52.0 + CLUB_H - 90.0),):
        for k in range(11):
            xw = -CLUB_HW + (2 * CLUB_HW / 10.0) * k
            f.box("club_pier", "white", xw, cyd - CLUB_HD, wz0, wz1, 34.0, 26.0)
        f.box("club_wall_lo", "white", cx, cyd - CLUB_HD, wz0, gz0, 2 * CLUB_HW, 26.0)
        f.box("club_wall_hi", "white", cx, cyd - CLUB_HD, gz1, wz1, 2 * CLUB_HW, 26.0)
        f.box("club_glass_b", "glass", cx, cyd - CLUB_HD, gz0 + 2.0, gz1 - 2.0, 2 * CLUB_HW, 4.0)
        for sx in (-1.0, 1.0):
            f.box("club_side_lo", "white", sx * CLUB_HW, cyd, wz0, gz0, 26.0, 2 * CLUB_HD)
            f.box("club_side_hi", "white", sx * CLUB_HW, cyd, gz1, wz1, 26.0, 2 * CLUB_HD)
            f.box("club_side_gl", "glass", sx * CLUB_HW, cyd, gz0 + 2.0, gz1 - 2.0, 4.0, 2 * CLUB_HD)
    # glass front (faces the course, +y): mullions every bay, glass between, open door bays
    fy = cyd + CLUB_HD
    for k in range(11):
        xw = -CLUB_HW + (2 * CLUB_HW / 10.0) * k
        f.box("club_mull", "darkmetal", xw, fy, 52.0, 52.0 + CLUB_H - 60.0, 14.0, 14.0)
    for k in range(10):
        bx = -CLUB_HW + (2 * CLUB_HW / 10.0) * (k + 0.5)
        if k in (4, 5):
            # open door bays: dark inset + fanlight above the opening
            f.box("club_door", "darkmetal", bx, fy, 52.0, 52.0 + 240.0, 260.0, 6.0)
            f.box("club_fan", "glass", bx, fy, 52.0 + 250.0, 52.0 + CLUB_H - 60.0, 260.0, 4.0)
        else:
            f.box("club_glass", "glass", bx, fy, 54.0, 52.0 + CLUB_H - 62.0, 264.0, 4.0)
    # entry canopy over the two door bays on slim brackets, with a lit step below
    f.box("club_canopy", "darkmetal", cx, fy + 75.0, 52.0 + 300.0, 52.0 + 330.0, 700.0, 150.0)
    for sx in (-280.0, 280.0):
        f.box("club_bracket", "darkmetal", sx, fy + 75.0, 52.0 + 270.0, 52.0 + 300.0, 8.0, 150.0)
    f.box("club_step", "stone", cx, fy + 60.0, -2.0, 54.0, 700.0, 220.0)
    # roof slab with an edge fascia and a parapet cap
    rz = 52.0 + CLUB_H
    f.box("club_roof", "concrete", cx, cyd, rz, rz + 36.0, 2 * CLUB_HW + 60.0, 2 * CLUB_HD + 60.0)
    # fascia stands proud of the roof slab's north edge (slab ends at fy + 30)
    f.box("club_fascia", "darkmetal", cx, fy + 36.0, rz, rz + 60.0, 2 * CLUB_HW + 60.0, 12.0)
    f.text("club_name", CLUB_NAME, cx, fy + 44.0, rz + 30.0, 64.0, (255, 214, 140), yaw=90.0)
    f.box("club_para", "white", cx, cyd - CLUB_HD - 6.0, rz + 36.0, rz + 116.0,
          2 * CLUB_HW + 72.0, 24.0)
    # warm interior glow behind the glass: an emissive band just inside the front
    f.box("club_glow", "glow_warm", cx, fy - 60.0, 52.0 + 40.0, 52.0 + 120.0, 2 * CLUB_HW - 80.0, 6.0)
    f.light("club_light", cx, cyd, 52.0 + CLUB_H + 160.0, 50.0, 1200.0)
    bump("clubhouses", 1)


def build_terrace_bar(f, rng):
    """The terrace north of the clubhouse: bar counter, stools, bottle shelf, lounge
    and dining sets, planters, festoons, glass rails."""
    tz = TERR_Z
    ty0, ty1 = CLUB_CY + CLUB_HD + 40.0, CLUB_CY + CLUB_HD + 40.0 + TERR_D
    tyc = (ty0 + ty1) / 2.0
    # terrace slab with a stone edge fascia (top 2 proud of the pad grass skin)
    f.box("terr_slab", "stonewhite", 0.0, tyc, -2.0, tz, 2 * CLUB_HW + 200.0, TERR_D)
    f.box("terr_edge", "stone", 0.0, ty1, -2.0, tz, 2 * CLUB_HW + 200.0, 18.0)
    # bar counter along the west half with stone top, LED strip, stools, bottle shelf
    f.box("bar_counter", "darkmetal", -800.0, tyc - 100.0, tz, tz + 104.0, 900.0, 70.0)
    f.box("bar_top", "stonewhite", -800.0, tyc - 100.0, tz + 104.0, tz + 112.0, 940.0, 96.0)
    f.box("bar_led", "bulb_warm", -800.0, tyc - 63.0, tz + 94.0, tz + 100.0, 900.0, 4.0)
    for k in range(6):
        sx = -1150.0 + k * 140.0
        f.cyl("bar_stool_seat", "fabric_navy", sx, tyc - 10.0, tz + 62.0, tz + 72.0, 24.0)
        f.cyl("bar_stool_post", "steel", sx, tyc - 10.0, tz, tz + 62.0, 3.5)
    for zi in (tz + 130.0, tz + 185.0):
        f.box("bar_shelf", "darkmetal", -800.0, tyc - 240.0, zi, zi + 6.0, 900.0, 30.0)
        for k in range(9):
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl("bar_bottle", mk, -1160.0 + k * 90.0, tyc - 240.0, zi + 6.0, zi + 32.0, 4.6)
    f.light("bar_light", -800.0, tyc - 100.0, tz + 300.0, 50.0, 1000.0)
    # lounge and dining sets on the open terrace
    sofa(f, 700.0, tyc + 100.0, tz, 180.0)
    coffee_table(f, 700.0, tyc - 150.0, tz)
    sofa(f, 1500.0, tyc - 100.0, tz, 270.0)
    coffee_table(f, 1250.0, tyc - 100.0, tz)
    dining_table(f, 300.0, tyc + 150.0, tz, "fabric_sage")
    dining_table(f, -300.0, tyc - 250.0, tz, "fabric_cream")
    bench(f, 1900.0, tyc + 200.0, tz, yaw=180.0)
    palm_at(f, rng, -1500.0, tyc + 250.0, tz, scale=0.9)
    palm_at(f, rng, 2100.0, tyc + 250.0, tz, scale=0.9)
    palm_at(f, rng, 2100.0, tyc - 300.0, tz, scale=0.85)
    # sign board on two posts facing the course, and festoons over the terrace
    for pxx in (-200.0, 600.0):
        f.box("bar_sign_post", "darkmetal", pxx, ty1 - 30.0, tz, tz + 300.0, 10.0, 10.0)
    f.box("bar_sign", "blinds", 200.0, ty1 - 30.0, tz + 200.0, tz + 300.0, 900.0, 12.0)
    f.text("bar_name", BAR_NAME, 200.0, ty1 - 22.0, tz + 250.0, 40.0,
           (255, 214, 140), yaw=90.0)
    # festoon posts at the four wire ends, on the slab inside its edge
    for (fx, fy) in ((-1540.0, ty0 + 60.0), (1540.0, ty0 + 60.0),
                     (-1540.0, ty1 - 60.0), (1540.0, ty1 - 60.0)):
        f.box("fest_post", "darkmetal", fx, fy, 0.0, tz + 360.0, 12.0, 12.0)
        f.cyl("fest_lamp", "bulb_warm", fx, fy, tz + 360.0, tz + 378.0, 8.0)
    wx0, wy0 = f.world(-1540.0, ty0 + 60.0)
    wx1, wy1 = f.world(1540.0, ty0 + 60.0)
    festoon(f.b, wx0, wy0, f.oz + tz + 340.0, wx1, wy1, f.oz + tz + 340.0)
    wx2, wy2 = f.world(-1540.0, ty1 - 60.0)
    wx3, wy3 = f.world(1540.0, ty1 - 60.0)
    festoon(f.b, wx2, wy2, f.oz + tz + 340.0, wx3, wy3, f.oz + tz + 340.0)
    f.light("bar_terrace", 200.0, tyc, tz + 300.0, 45.0, 1100.0)
    # glass rails round the terrace edges (set inside the slab edge, never overhanging)
    f.box("terr_rail_n", "steel", 0.0, ty1 - 12.0, tz, tz + 100.0, 2 * CLUB_HW + 200.0, 6.0)
    f.box("terr_glass_n", "glass", 0.0, ty1 - 12.0, tz + 12.0, tz + 94.0,
          2 * CLUB_HW + 188.0, 3.0)
    for sx in (-1.0, 1.0):
        f.box("terr_rail_s", "steel", sx * (CLUB_HW + 100.0), tyc, tz, tz + 100.0, 6.0, TERR_D)
        f.box("terr_glass_s", "glass", sx * (CLUB_HW + 100.0), tyc, tz + 12.0, tz + 94.0, 3.0,
              TERR_D - 12.0)
    bump("terrace bars", 1)


def build_putting_green(f, rng):
    """Practice green west of the clubhouse: turf, three cups with flags, bench, sign."""
    gx0, gx1, gy = -3300.0, -1900.0, CLUB_CY - 200.0
    gxc = (gx0 + gx1) / 2.0
    f.box("putt_base", "soil", gxc, gy, 0.0, 6.0, gx1 - gx0, 1400.0)
    f.box("putt_turf", "turf", gxc, gy, 6.0, 12.0, gx1 - gx0, 1400.0)
    f.box("putt_rim_s", "stone", gxc, gy - 700.0, 0.0, 14.0, gx1 - gx0 + 40.0, 20.0)
    f.box("putt_rim_n", "stone", gxc, gy + 700.0, 0.0, 14.0, gx1 - gx0 + 40.0, 20.0)
    for (hx, hy, flag) in ((gxc - 350.0, gy - 350.0, "fabric_red"),
                            (gxc + 100.0, gy + 50.0, "fabric_navy"),
                            (gxc - 100.0, gy + 400.0, "fabric_sage")):
        f.cyl("putt_cup", "chrome", hx, hy, 10.0, 14.0, 6.0)
        f.cyl("putt_stick", "steel", hx, hy, 12.0, 200.0, 2.0)
        f.box("putt_flag", flag, hx + 24.0, hy, 160.0, 192.0, 48.0, 2.0)
    f.box("putt_sign_post", "darkmetal", gxc + 850.0, gy + 450.0, 0.0, 120.0, 10.0, 10.0)
    f.box("putt_sign", "blinds", gxc + 850.0, gy + 450.0, 120.0, 180.0, 6.0, 200.0)
    f.text("putt_name", "PUTTING", gxc + 844.0, gy + 450.0, 150.0, 22.0,
           (255, 236, 205), yaw=180.0)
    bench(f, gxc + 850.0, gy - 200.0, 2.0, yaw=180.0)
    bump("putting greens", 1)


# ------------------------------------------------------------------ links holes
def build_hole(f, rng, hx, num):
    """One short links hole: tee box with markers, mowed fairway bands, a bunker,
    dune mounds, and a green with a cup, flagstick and ring."""
    # tee box: turf pad, stone edge, two markers, a numbered sign
    f.box("tee_base", "soil", hx, TEE_Y, 0.0, 6.0, 500.0, 400.0)
    f.box("tee_turf", "turf", hx, TEE_Y, 6.0, 12.0, 500.0, 400.0)
    for s in (-1.0, 1.0):
        f.cyl("tee_mark", "stonewhite", hx + s * 150.0, TEE_Y - 120.0, 12.0, 26.0, 8.0)
    f.box("tee_post", "darkmetal", hx + 320.0, TEE_Y, 0.0, 120.0, 10.0, 10.0)
    f.box("tee_sign", "blinds", hx + 320.0, TEE_Y, 120.0, 170.0, 90.0, 6.0)
    f.text("tee_num", f"{num}", hx + 320.0, TEE_Y + 5.0, 145.0, 22.0,
           (255, 236, 205), yaw=90.0)
    # fairway: mowed stripe bands between tee and green, butted edge to edge
    y, k = TEE_Y + 250.0, 0
    while y < GREEN_Y - 500.0:
        y1 = min(y + 300.0, GREEN_Y - 500.0)
        mk = "turf" if k % 2 == 0 else "grass"
        f.box("fair_turf", mk, hx, (y + y1) / 2.0, 2.0, 8.0, 2 * FAIR_HW, y1 - y)
        y, k = y1, k + 1
    bump("fairway bands", k)
    # bunker beside the fairway: sand disc with a stone rim and raked ripples.
    # Hole 3 sits closest to the lagoon, so its bunker goes on the west side.
    if num == 3:
        bx = hx - FAIR_HW - 420.0
    elif num % 2:
        bx = hx + FAIR_HW + 420.0
    else:
        bx = hx - FAIR_HW - 420.0
    by = (TEE_Y + GREEN_Y) / 2.0
    f.cyl("bunk_rim", "stone", bx, by, 0.0, 10.0, 330.0)
    f.cyl("bunk_sand", "sand", bx, by, 8.0, 14.0, 300.0)
    for rr in (240.0, 180.0, 120.0):
        f.cyl("bunk_ring", "soil", bx, by, 14.0, 15.0, rr)
    # dune mounds in the gap between this hole's fairway and the next (holes 1-2
    # only: hole 3 has the lagoon on its east side, so nothing is built past it).
    # Centred mid-gap (350 past the fairway edge) so the mounds edge both fairways
    # without covering either one's mowed bands.
    if num < 3:
        dx = hx + FAIR_HW + 350.0
        for (my, s) in ((TEE_Y + 900.0, 1.0), (TEE_Y + 2200.0, 1.25)):
            f.ell("dune", "grass", dx, my, 0.0, 280.0 * s, 220.0 * s, 70.0 * s)
            shrub_at(f, rng, dx + 100.0 * s, my + 80.0, 55.0 * s, scale=0.7)
    # green: turf disc skirted into the pad, pale ring, cup, flagstick, pennant
    f.cyl("green_disc", "turf", hx, GREEN_Y, -2.0, 12.0, 480.0)
    f.cyl("green_ring", "paint", hx, GREEN_Y, 12.0, 13.0, 430.0)
    f.cyl("green_cup", "chrome", hx, GREEN_Y, 10.0, 14.0, 6.0)
    f.cyl("green_stick", "steel", hx, GREEN_Y, 12.0, 260.0, 2.0)
    flag = ("fabric_red", "fabric_navy", "fabric_sage")[num % 3]
    f.box("green_flag", flag, hx + 30.0, GREEN_Y, 210.0, 250.0, 60.0, 2.0)
    bench(f, hx + FAIR_HW + 150.0, GREEN_Y + 300.0, 2.0, yaw=0.0)
    bump("links holes", 1)


def build_shore(f, rng):
    """The shore lagoon along the east edge: a sand beach sloping down into a water
    sheet held by stone rim walls, submerged entry steps, a small jetty with
    lanterns, and dune grass with a bench facing the water. Everything sits on
    or above the pad top (nothing buried in the pad body)."""
    lag_yc = (LAG_Y0 + LAG_Y1) / 2.0
    lag_len = LAG_Y1 - LAG_Y0
    wat_x0, wat_x1 = LAG_X0 - 20.0, LAG_X1 + 20.0
    wat_cx = (wat_x0 + wat_x1) / 2.0
    # sand bed under the whole lagoon, skirted into the pad
    f.box("shore_bed", "sand", (LAG_X0 + LAG_X1) / 2.0, lag_yc, -2.0, 6.0,
          LAG_X1 - LAG_X0 + 500.0, lag_len)
    # stone rim walls round the water (tops 30 proud of the sand)
    f.box("shore_rim_w", "stone", wat_x0 - 20.0, lag_yc, -2.0, 30.0, 40.0, lag_len)
    f.box("shore_rim_e", "stone", wat_x1 + 20.0, lag_yc, -2.0, 30.0, 40.0, lag_len)
    f.box("shore_rim_s", "stone", wat_cx, LAG_Y0, -2.0, 30.0, wat_x1 - wat_x0 + 80.0, 40.0)
    f.box("shore_rim_n", "stone", wat_cx, LAG_Y1, -2.0, 30.0, wat_x1 - wat_x0 + 80.0, 40.0)
    # water sheet inside the rims (top 24, 6 below the rim tops)
    f.box("shore_water", "water", wat_cx, lag_yc, 4.0, 24.0, wat_x1 - wat_x0, lag_len - 80.0)
    # sand beach sloping down into the water from the west: two dry steps and one
    # submerged step (top 20, below the water top, so it reads through the shallows)
    f.box("shore_sand_hi", "sand", wat_x0 + 190.0, lag_yc, -2.0, 34.0, 300.0, lag_len - 80.0)
    f.box("shore_sand_mid", "sand", wat_x0 + 440.0, lag_yc, -2.0, 28.0, 200.0, lag_len - 80.0)
    f.box("shore_sand_low", "sand", wat_x0 + 600.0, lag_yc, -2.0, 20.0, 120.0, lag_len - 80.0)
    # small jetty: pale deck on dark piles with a steel rail and two lanterns
    jx, jy = wat_cx + 60.0, 400.0
    for s in (-1.0, 1.0):
        for qy in (-350.0, 0.0, 350.0):
            f.cyl("jetty_pile", "darkmetal", jx + s * 95.0, jy + qy, 0.0, 72.0, 9.0)
        f.box("jetty_rail", "steel", jx + s * 100.0, jy, 72.0, 172.0, 6.0, 900.0)
    f.box("jetty_deck", "concrete", jx, jy, 60.0, 72.0, 220.0, 900.0)
    for qy in (-400.0, 400.0):
        f.cyl("jetty_lamp_post", "darkmetal", jx - 80.0, jy + qy, 72.0, 222.0, 5.0)
        f.cyl("jetty_lamp", "bulb_warm", jx - 80.0, jy + qy, 222.0, 240.0, 7.0)
    # dune grass mounds west of the rim with shrubs, and a bench facing the water
    for my in (-2400.0, -800.0, 1200.0, 2600.0):
        f.ell("shore_dune", "grass", LAG_X0 - 1350.0, my, 0.0, 300.0, 220.0, 70.0)
        shrub_at(f, rng, LAG_X0 - 1250.0, my + 90.0, 55.0, scale=0.7)
    bench(f, LAG_X0 - 500.0, 400.0, 2.0, yaw=0.0)
    flower_dot(f, rng, LAG_X0 - 1000.0, -300.0, 2.0)
    flower_dot(f, rng, LAG_X0 - 1000.0, 1100.0, 2.0)
    bump("shore lagoons", 1)


def build_gate(f, rng):
    """South entry: pylons with the lit name, check-in kiosk, paths, bollards."""
    gy = -SITE_D / 2.0 + 150.0
    # entry walk runs from the south fence gate gap (|x| < 480) to the clubhouse plinth
    f.box("path_gate", "pave", 0.0, -3630.0, -2.0, 6.0, 700.0, 540.0)
    f.box("path_holes", "pave", -500.0, -600.0, -2.0, 6.0, 5200.0, 220.0)
    f.box("path_shore", "pave", LAG_X0 - 850.0, 0.0, -2.0, 6.0, 220.0, LAG_Y1 - LAG_Y0 - 400.0)
    for s in (-1.0, 1.0):
        f.box("gate_pylon", "stone", s * 420.0, gy, 0.0, 260.0, 60.0, 60.0)
        f.box("gate_cap", "blinds", s * 420.0, gy, 260.0, 276.0, 76.0, 76.0)
        f.cyl("gate_lamp", "bulb_warm", s * 420.0, gy, 276.0, 300.0, 12.0)
    f.box("gate_beam", "darkmetal", 0.0, gy, 300.0, 330.0, 900.0, 24.0)
    f.box("gate_sign", "blinds", 0.0, gy, 330.0, 400.0, 760.0, 10.0)
    f.text("gate_name", CLUB_NAME, 0.0, gy + 8.0, 365.0, 30.0, (255, 214, 140), yaw=90.0)
    f.light("gate_light", 0.0, gy, 360.0, 35.0, 800.0, (255, 214, 140))
    f.box("kiosk_body", "white", -800.0, gy + 95.0, 0.0, 260.0, 260.0, 160.0)
    # glass band sunk 2 into the east face so its outer face reads proud, never coplanar
    f.box("kiosk_glass", "glass", -671.0, gy + 95.0, 110.0, 220.0, 6.0, 120.0)
    f.box("kiosk_roof", "blinds", -800.0, gy + 95.0, 260.0, 284.0, 320.0, 220.0)
    f.text("kiosk_sign", "CHECK-IN", -660.0, gy + 95.0, 240.0, 20.0, (255, 236, 205), yaw=0.0)
    for bx in (-700.0, -450.0, 450.0, 700.0):
        bollard(f, bx, gy + 100.0, 6.0)
    bump("gates", 1)


def build_fence(f, rng):
    """Perimeter fence posts and rails, inset from the site edge, with a south gate gap."""
    hw, hd = SITE_W / 2.0 - 150.0, SITE_D / 2.0 - 150.0
    xs = [hw * -1.0 + k * 400.0 for k in range(int(2 * hw / 400.0) + 1)]
    ys = [hd * -1.0 + k * 400.0 for k in range(int(2 * hd / 400.0) + 1)]
    for x in xs:
        if abs(x) >= 480.0:
            f.box("fence_post_s", "darkmetal", x, -hd, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_n", "darkmetal", x, hd, 0.0, 150.0, 10.0, 10.0)
    for y in ys:
        f.box("fence_post_w", "darkmetal", -hw, y, 0.0, 150.0, 10.0, 10.0)
        f.box("fence_post_e", "darkmetal", hw, y, 0.0, 150.0, 10.0, 10.0)
    for zc in (60.0, 130.0):
        f.box("fence_rail_n", "steel", 0.0, hd, zc - 3.0, zc + 3.0, 2 * hw, 4.0)
        f.box("fence_rail_w", "steel", -hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_e", "steel", hw, 0.0, zc - 3.0, zc + 3.0, 4.0, 2 * hd)
        f.box("fence_rail_sw", "steel", (-hw - 480.0) / 2.0, -hd, zc - 3.0, zc + 3.0,
              hw - 480.0, 4.0)
        f.box("fence_rail_se", "steel", (hw + 480.0) / 2.0, -hd, zc - 3.0, zc + 3.0,
              hw - 480.0, 4.0)
    for (qx, qy) in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd)):
        f.box("fence_corner", "darkmetal", qx, qy, 0.0, 150.0, 14.0, 14.0)
    bump("fence runs", 1)


def build_planting(f, rng):
    """Palms in planters round the edges, shrubs along the fence, flower dots."""
    for x in (-3000.0, -1500.0, 500.0, 2000.0):
        palm_at(f, rng, x, SITE_D / 2.0 - 450.0, 0.0)
    for (px, py) in ((-3350.0, 1500.0), (-3350.0, 2700.0), (2300.0, 2900.0),
                     (-1800.0, -3350.0), (1800.0, -3350.0)):
        palm_at(f, rng, px, py, 0.0, scale=1.05)
    for x in (-2000.0, -1650.0, -1300.0, 1300.0, 1650.0, 2000.0):
        shrub_at(f, rng, x, -SITE_D / 2.0 + 450.0, 0.0, scale=0.85)
        flower_dot(f, rng, x + 90.0, -SITE_D / 2.0 + 560.0, 0.0)
    for qx, qy in ((-3350.0, 300.0), (-3350.0, 650.0), (2300.0, 3300.0)):
        shrub_at(f, rng, qx, qy, 0.0, scale=0.75)
    bump("planting beds", 1)


def pad(b, cx, cy, gz, foot, hw, hd):
    """The facility ground: grass apron, pad body, grass skin. Returns the pad top."""
    gx, gd = hw + APRON, hd + APRON                     # grass apron past the fence
    b.box("grass_soil", "soil", cx, cy, foot, gz + 5.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a grass skin over the pad body (its top is pz; distinct from the apron top below it)
    b.box("pad_grass", "grass", cx, cy, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    return gz + 14.0


def try_block(b, clear, block, rng):
    """Try the block's centre as the facility site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + APRON, hd + APRON
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd),
           (cx + 3100.0, cy + 3100.0), (cx + 3100.0, cy - 3100.0)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block}: no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2100.0,
                          what=f"links lounges {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        f = Frame(local, cx, cy, pz, 0.0)
        build_clubhouse(f, rng)
        build_terrace_bar(f, rng)
        build_putting_green(f, rng)
        for i, hx in enumerate(HOLE_X):
            build_hole(f, rng, hx, i + 1)
        build_shore(f, rng)
        build_gate(f, rng)
        build_fence(f, rng)
        build_planting(f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"facility FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 2100.0)
    b.merge(local)
    log(f"built {CLUB_NAME} + {BAR_NAME} on {block} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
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
    built = None

    for block in EDGE_BLOCKS:
        rng = random.Random(OP.seed("plnkx-" + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(block)
    if built is None:
        log("ERROR: no outer ring 3 block had room for the links lounges "
            "(every block was tried; see the skip lines above)")

    batch.flush()
    if built is not None:
        log(f"facility built: 1/1 on {built[0]}")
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
