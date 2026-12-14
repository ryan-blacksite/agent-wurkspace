"""par_waterfall_grotto_bars: waterfall grotto bars at the Lagoon Resort (SWARM.md job 954).

SWARM.md job table, row 954, word for word:
"| 954 | `par_waterfall_grotto_bars` | Waterfall grotto bars: bars set in rock grottos
behind small waterfalls with pool seating | `pwgbx_` | `City/Paradise/GrottoBars` |  | open |"

SWARM.md, "Passes on 825-917 and paradise layer 11 (918-958, Dec 14)", word for word (the part
that governs this job): "918-940 are photoreal passes on done scripts by a different AI family
from the author; each pass also brings the script up to the merge gate rules at the top of this
file (assets only under `/Game/Jobs/<job>/`, no tower/office paths, own prefix only), or the
gate sends it back. 941-958 are add-only hangouts for every family: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where
that finds nothing, invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, clear of every earlier job's pieces and every boat lane. The rideable ones
(par_lagoon_zipline, par_lazy_river_loop) must be usable by the user. Every merge gate and
RULES.md rule holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas
+ Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out
and enjoy the ambiance of that place while talking to others."

What it builds (label prefix pwgbx_, folder City/Paradise/GrottoBars; engine shapes and
existing project materials and meshes only, no new assets, nothing hidden, nothing removed
except its own prefix):
- Up to 2 waterfall grotto bars on dry, flat, clear ground in the Lagoon Resort district
  (ring 3 southwest E-K x S9-S10, DP.theme_blocks("resort")), one per block, at least 40 m
  apart, each an invented named place ("VEILFALL GROTTO", "MISTBARROW HOLLOW").
- Each grotto is one designed composition on a 30 x 24 m paver deck:
  - a rock grotto shell of stacked real SM_Terrx_Rock1/2 boulders (two side walls, a back
    wall with three waterfall slots, a stepped boulder roof, a brow over the mouth,
    stalactites, SM_Terrx_Bush greenery on the outer faces), mouth opening onto the pool;
  - three small waterfalls pouring from slots in the back wall over a rock ledge into the
    pool: translucent falling sheets with bright cores, foam beds, drifting mist cards and
    cool uplights;
  - a wading pool in front of the falls: pale tiled floor, submerged entry steps, stone rim
    walls with limestone coping, dark water, underwater glow lenses and a cool light;
  - a bar inside the grotto behind the falling water: stone plinth with the SM_Pskx kit
    counter and pale top, a brass foot rail on floor posts, a kit back bar with lit shelves
    and lit glass bottles in three colours, pendant glows and a warm shadowless light;
  - pool seating: four kit stools on stone plinths standing in the pool facing the bar
    through the waterfalls, plus a stone drink ledge along the pool's back rim;
  - a sun deck in front: SM_Pskx kit loungers with side tables and a parasol, SM_Pskx
    planters with real SM_ext_palm palms, SM_ext_shrub/SM_Terrx_Bush shrubs, a fire bowl,
    festoon strings on poles, bollard lights, a lit name panel on posts at the deck
    entry with the grotto's name, and a warm light over the deck.
- Repeated parts are instanced (one ISM actor per part); point lights cast no shadows and
  are capped, the rest of the night glow is emissive. No people, no real brands, no browns
  on furniture (bark/soil only inside planters).

Where (found at run time, nothing guessed in advance): candidate centres on resort blocks,
centre-out per block nearest the resort centre first, yaw facing the district centre. Every
candidate must pass, in order: River Walk keep-out clear at centre and footprint corners,
dry traced land (never water) at every sample of a 9 x 7 grid with at most 200 cm of
spread, at least 40 m from a grotto already built this run, and a clear 3D box from 2 m
under to 15 m over the ground. The footprint is claimed before building. Anything failing
is skipped and logged.

Run in the live editor (PC session only, after the resort district 198 is built):
    py "Scripts/par_waterfall_grotto_bars.py"
Log: par_waterfall_grotto_bars.txt next to this script. Safe to re-run: it destroys every
pwgbx_ actor first (after every reused asset path has loaded, so a missing asset stops the
run before anything is destroyed).
Model: Muse Spark 1.3 (Qwen-local builder).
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import outskirts_plan as OP  # noqa: E402 -- import-safe, no Unreal calls

try:
    import rw_keepout as RWK  # noqa: E402 -- import-safe
except Exception:  # noqa: BLE001
    RWK = None

P = "pwgbx_"
FOLDER = "City/Paradise/GrottoBars"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
BAY = "/Game/Bay/"
RB = "/Game/City/RealBuildings/"
SKY = "/Game/City/Paradise/SkyPools/"
TD = "/Game/Bay/TerrainDetail/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "pavers": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "paveedge": [LX + "M_Lifex_PaverBorder", PLZ + "M_PLZ_StoneDark"],
    "stone": [BAY + "MI_Bay_Stone", PLZ + "M_PLZ_Stone"],
    "stonedark": [BAY + "M_Bay_Coast", PLZ + "M_PLZ_StoneDark"],
    "rockboulder": [BAY + "MI_Bay_Rock", TD + "M_Terrx_Limestone"],
    "rockpale": [TD + "M_Terrx_Limestone", BAY + "MI_Bay_StoneWhite"],
    "palestone": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "water": [PLZ + "M_PLZ_Water", BAY + "M_Bay_Water"],
    "falls": [BAY + "MI_Bay_GlassTeal", SF + "M_SF_Glass"],
    "foam": [PLZ + "M_PLZ_Glow", SG + "M_SGN_GlowWhite"],
    "mist": [SG + "M_SGN_GlowWhite", PLZ + "M_PLZ_Glow"],
    "glowwarm": [SG + "M_SGN_GlowWarm"],
    "glowcool": [SG + "M_SGN_GlowCool"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "blackmetal": [SF + "M_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [PLZ + "M_PLZ_Steel", LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "umbrellacream": [LX + "M_Lifex_UmbCream"],
    "countertop": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_StoneDark"],
    "fabric": [SKY + "M_Pskx_Fabric"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_BlackStone"],
    "bottlegreen": [SKY + "M_Pskx_BottleGreen"],
    "bottleclear": [SKY + "M_Pskx_BottleClear"],
    "bottleblue": [SKY + "M_Pskx_BottleBlue"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real meshes (all verified to exist before the run destroys anything). The SM_Pskx kit
# pieces are single-material local-coordinate meshes with the anchor at the footprint
# centre and z = 0 at the bottom; SM_ext_palm/SM_ext_shrub carry their own materials
# (instanced with mat None); SM_Terrx_Rock1/2 are ~100 cm lumpy boulders.
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
PALM_H = [470.0]   # SM_ext_palm height at scale 1, measured in load_materials
ROCKS = ("/Game/Bay/TerrainDetail/SM_Terrx_Rock1", "/Game/Bay/TerrainDetail/SM_Terrx_Rock2")
BUSHES = ("/Game/Bay/TerrainDetail/SM_Terrx_Bush1", "/Game/Bay/TerrainDetail/SM_Terrx_Bush2")
PSK = {n: SKY + "SM_Pskx_" + n for n in (
    "LoungeFrame", "LoungeFabric", "StableTop", "StableStem", "UmbBase", "UmbPole",
    "UmbCanopy", "PlanterStone", "PlanterCope", "PlanterSoil", "BarBody", "BarTop",
    "BarFins", "BackFrame", "BackShelf", "BackStrip", "StoolMetal", "StoolSeat",
    "StoolBack", "Bottle", "Ladder")}
MESH_REQ = (PALM, SHRUB) + ROCKS + BUSHES + tuple(PSK.values())

NAMES = ["VEILFALL GROTTO", "MISTBARROW HOLLOW"]

FP_W, FP_D = 3000.0, 2400.0   # deck footprint, cm (local x by local y)
FLAT_TOL = 200.0              # max traced ground spread under a site, cm
WATER_TOL = 5.0
WANT = 2
MIN_SPACING = 4000.0          # cm between built grotto centres
CLAIM_TOP = 1500.0            # claim/check this far over the ground (roof, festoons)
MAX_LIGHTS = 18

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
    COUNT[key] = COUNT.get(key, n) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    for path in MESH_REQ:
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh asset missing: {path}")
    try:
        bb = unreal.load_asset(PALM).get_bounding_box()
        PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
    except Exception as e:  # noqa: BLE001
        log(f"note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"materials: {len(M)} existing assets loaded, none created; sign text material, "
        f"{len(MESH_REQ)} required meshes and palm height ({PALM_H[0]:.0f} cm at scale 1) present")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glowwarm", "glowcool", "bulb", "foam", "mist", "falls", "glass", "water",
             "shelfglow", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor
    per queue. NOTE: box/cyl/ell all take centre z plus full sizes; frames convert z0/z1
    to centres, so callers never mix conventions."""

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

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real mesh instance: scale factors are direct (the meshes are modelled in cm).
        mk None keeps the mesh's own materials (palms, shrubs, bushes)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, zc, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 190, 120)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            shadow = (mk is None) or not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk if mk else 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M.get(mk) if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local frame: lx forward, ly left, oz the height the parts stand on.
    Parts take z0..z1 (heights above oz) unless *c (a centre height above oz)."""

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real mesh instance at local (lx, ly), its anchor z above the frame's oz."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + z, yaw=self.yaw + yaw, pitch=pitch, roll=roll,
                    sx=sx, sy=sy, sz=sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 190, 120)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of dry land at x, y: clear.ground, but None over water (or no ground)."""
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
def lantern_bollard(b, x, y, z, r=7.0):
    """A slim black bollard with a warm glowing globe under a cap (emissive, never a
    real light). The pole buries 190 cm, so it stands on paving or bare ground alike."""
    b.cyl("bol_pole", "black", x, y, z - 60.0, 260.0, 4.5)
    b.ell("bol_globe", "glowwarm", x, y, z + 78.0, r, r, r + 2.0)
    b.cyl("bol_cap", "black", x, y, z + 88.0, 5.0, r * 0.75)
    bump("bollards")


def festoon(f, lx0, ly0, lx1, ly1, zc, sag=60.0, step=240.0):
    """A sagging wire with warm bulbs between two local points (above head height)."""
    x0, y0 = f.world(lx0, ly0)
    x1, y1 = f.world(lx1, ly1)
    z0 = f.oz + zc
    z1 = f.oz + zc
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
        f.b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
    for p in pts[1:-1]:
        f.b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        f.b.ell("fest_bulb", "bulb", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
    bump("festoon spans")


def planter_palm(f, rng, lx, ly):
    """A real SM_Pskx kit planter (chamfered stone, coping, soil) with a real SM_ext_palm
    (pivot at the base, its own materials) planted in the soil."""
    f.mesh("pln_stone", PSK["PlanterStone"], "planter", lx, ly, 0.0, yaw=rng.uniform(0.0, 360.0))
    f.mesh("pln_cope", PSK["PlanterCope"], "palestone", lx, ly, 0.0)
    f.mesh("pln_soil", PSK["PlanterSoil"], "soil", lx, ly, 0.0)
    h = rng.uniform(430.0, 500.0)
    s = h / PALM_H[0]
    f.mesh("pln_palm", PALM, None, lx, ly, 52.0, yaw=rng.uniform(0.0, 360.0),
           pitch=rng.uniform(-3.0, 3.0), roll=rng.uniform(-3.0, 3.0),
           sx=s, sy=s, sz=s * rng.uniform(0.95, 1.05))
    bump("planters")


def shrub_clump(f, rng, lx, ly, r=45.0):
    """A soil hummock with a real SM_ext_shrub and a SM_Terrx_Bush planted in it (no pot:
    reads planted)."""
    f.cyl("shrub_soil", "soil", lx, ly, -4.0, 16.0, r + 5.0)
    for k in range(2):
        mesh = SHRUB if k == 0 else BUSHES[(1 + int(abs(lx))) % 2]
        s = rng.uniform(0.75, 1.0) if k == 0 else rng.uniform(0.4, 0.65)
        f.mesh("shrub_bush" if k == 0 else "shrub_bush2", mesh, None,
               lx + (0.0 if k == 0 else rng.uniform(-25.0, 25.0)),
               ly + (0.0 if k == 0 else rng.uniform(-25.0, 25.0)),
               10.0, yaw=rng.uniform(0.0, 360.0), sx=s, sy=s, sz=s * rng.uniform(0.75, 0.95))
    bump("shrubs")


def lounger(f, rng, lx, ly, yaw):
    """A real SM_Pskx kit lounger: chamfered dark-metal frame with a light-grey fabric
    cushion. The kit lounger's back rises at -x, so the yaw is flipped 180 deg to keep
    the head end on the intended side."""
    g = f.sub(lx, ly, yaw + 180.0)
    g.mesh("lng_frame", PSK["LoungeFrame"], "darkmetal", 0.0, 0.0, 0.0)
    g.mesh("lng_fabric", PSK["LoungeFabric"], "fabric", 0.0, 0.0, 0.0)
    bump("loungers")


def side_table(f, lx, ly):
    """A real SM_Pskx kit side table (stone top on a metal stem) with a lantern glass
    resting on the top."""
    f.mesh("tbl_stem", PSK["StableStem"], "darkmetal", lx, ly, 0.0)
    f.mesh("tbl_top", PSK["StableTop"], "palestone", lx, ly, 0.0)
    f.ell("tbl_glow", "glowwarm", lx, ly, 66.0, 8.0, 8.0, 10.0)
    bump("side tables")


def umbrella(f, lx, ly, yaw):
    """A real SM_Pskx kit parasol: turned base disc, slim pole, cream turned canopy."""
    f.mesh("umb_base", PSK["UmbBase"], "darkmetal", lx, ly, 0.0)
    f.mesh("umb_pole", PSK["UmbPole"], "darkmetal", lx, ly, 0.0)
    f.mesh("umb_canopy", PSK["UmbCanopy"], "umbrellacream", lx, ly, 0.0, yaw=yaw)
    bump("umbrellas")


# ------------------------------------------------------------------ grotto build
# Local layout (lx forward toward the deck entrance, ly left):
#   back wall x -1300 | bar counter x -900 | falls ledge plane x -300 |
#   pool x -320..+800 | sun deck x +800..+1500
POOL_X0, POOL_X1 = -320.0, 800.0   # pool extent along x (back edge under the falls)
POOL_RY = 450.0                    # pool half width along y
FLOOR_TOP = -150.0                 # basin floor top, local z (deck paving top is 0)
WATER_BOT, WATER_TOP = -38.0, -30.0  # water slab above the floor
BACK_X = -1300.0                   # inner face of the back wall
FALLS_X = -300.0                   # falls ledge plane (mouth of the grotto)
FALLS_LIP_Z = 380.0                # waterfall spillway lip height
FALLS = (-280.0, 0.0, 280.0)       # the three falls slots, ly centres
FALLS_W = 180.0                    # each sheet width


def build_deck(f, rng):
    """Paver deck with granite edge band and a stone skirt down to the ground."""
    f.box("deck_pave", "pavers", 0.0, 0.0, -14.0, 0.0, FP_W, FP_D)
    f.box("deck_band_n", "paveedge", 0.0, FP_D / 2.0 - 40.0, -14.0, 2.0, FP_W, 80.0)
    f.box("deck_band_s", "paveedge", 0.0, -FP_D / 2.0 + 40.0, -14.0, 2.0, FP_W, 80.0)
    f.box("deck_band_e", "paveedge", FP_W / 2.0 - 40.0, 0.0, -14.0, 2.0, 80.0, FP_D)
    # Skirt walls bury the deck edge on the low side (deck top 200 cm max over ground).
    f.box("deck_skirt_n", "stonedark", 0.0, FP_D / 2.0 - 5.0, -420.0, -14.0, FP_W, 10.0)
    f.box("deck_skirt_s", "stonedark", 0.0, -FP_D / 2.0 + 5.0, -420.0, -14.0, FP_W, 10.0)
    f.box("deck_skirt_e", "stonedark", FP_W / 2.0 - 5.0, 0.0, -420.0, -14.0, 10.0, FP_D)
    f.box("deck_skirt_w", "stonedark", -FP_W / 2.0 + 5.0, 0.0, -420.0, -14.0, 10.0, FP_D)
    bump("deck")


def build_pool(f, rng):
    """The wading pool basin: walls round an open centre, pale floor, steps, water."""
    x0, x1 = POOL_X0, POOL_X1
    y0, y1 = -POOL_RY, POOL_RY
    # Floor slab (top at FLOOR_TOP; 20 cm thick so no coplanar face with the deck).
    f.box("pool_floor", "palestone", (x0 + x1) / 2.0, 0.0, FLOOR_TOP - 20.0, FLOOR_TOP, x1 - x0, y1 - y0)
    # Rim walls: 60 cm thick, from the floor up past the deck (+45), coping to +60.
    # The back (west) rim closes the basin; the falls pour over it into the water.
    f.box("pool_wall_w", "stone", x0 - 30.0, 0.0, FLOOR_TOP, 45.0, 60.0, y1 - y0 + 120.0)
    f.box("pool_wall_e", "stone", x1 + 30.0, 0.0, FLOOR_TOP, 45.0, 60.0, y1 - y0 + 120.0)
    f.box("pool_wall_n", "stone", (x0 + x1) / 2.0, y1 + 30.0, FLOOR_TOP, 45.0, x1 - x0, 60.0)
    f.box("pool_wall_s", "stone", (x0 + x1) / 2.0, y0 - 30.0, FLOOR_TOP, 45.0, x1 - x0, 60.0)
    f.box("pool_cope_w", "palestone", x0 - 30.0, 0.0, 45.0, 60.0, 76.0, y1 - y0 + 136.0)
    f.box("pool_cope_e", "palestone", x1 + 30.0, 0.0, 45.0, 60.0, 76.0, y1 - y0 + 136.0)
    f.box("pool_cope_n", "palestone", (x0 + x1) / 2.0, y1 + 30.0, 45.0, 60.0, x1 - x0 + 16.0, 76.0)
    f.box("pool_cope_s", "palestone", (x0 + x1) / 2.0, y0 - 30.0, 45.0, 60.0, x1 - x0 + 16.0, 76.0)
    # Water: one thin slab, its top 30 cm under the deck so the edge reads as a real pool.
    f.box("pool_water", "water", (x0 + x1) / 2.0, 0.0, WATER_BOT, WATER_TOP, x1 - x0 - 8.0, y1 - y0 - 8.0)
    # Submerged entry steps on the deck (+x) end, three treads down from the coping.
    for i in range(3):
        f.box("pool_step", "palestone", x1 - 90.0 - i * 55.0, 0.0,
              FLOOR_TOP + 30.0 + i * 38.0, FLOOR_TOP + 68.0 + i * 38.0, 55.0, 320.0)
    # Stone drink pedestals in the water between the stool pairs (elbows rest here).
    for py in (-180.0, 180.0):
        f.box("pool_pedestal", "stone", 250.0, py, FLOOR_TOP, 58.0, 50.0, 50.0)
        f.box("pool_pedestal_cap", "palestone", 250.0, py, 58.0, 64.0, 60.0, 60.0)
    # A real SM_Pskx kit swim ladder at the north-east corner: rails rise over the
    # coping, standing 22 cm off the pool floor, rungs in the water.
    f.mesh("pool_ladder", PSK["Ladder"], "steel", x1 - 60.0, POOL_RY - 160.0, 0.0)
    bump("swim ladders")
    # Underwater glow lenses on the side walls, just under the surface (emissive only).
    for lx in (-20.0, 350.0, 650.0):
        f.box("pool_lens_n", "glowcool", lx, POOL_RY - 4.0, -70.0, -50.0, 40.0, 4.0)
        f.box("pool_lens_s", "glowcool", lx, -POOL_RY + 4.0, -70.0, -50.0, 40.0, 4.0)
    bump("pool")


def build_rock_shell(f, rng, tag):
    """The grotto from real lumpy SM_Terrx_Rock1/2 boulders (MI_Bay_Rock bodies, pale
    M_Terrx_Limestone caps): side walls flanking the pool and falls, a back wall with
    three waterfall slots, a stepped boulder roof, a brow over the mouth, stalactites;
    the moss tufts are real SM_Terrx_Bush meshes (their own materials)."""
    # Side walls: three courses each, two boulders per course (joints staggered), one
    # pale cap boulder on top; feet sunk below the deck so nothing floats.
    for side in (-1.0, 1.0):
        yc = side * (POOL_RY + 170.0)
        for i, (lx, w, h) in enumerate([(-1050.0, 260.0, 260.0), (-750.0, 300.0, 330.0),
                                        (-450.0, 300.0, 300.0)]):
            for j in (-1.0, 1.0):
                bh = h * rng.uniform(0.92, 1.06)
                bw = w * rng.uniform(0.52, 0.66)
                f.mesh(f"rock_side_{i}", ROCKS[(i + int(j > 0)) % 2], "rockboulder",
                       lx + j * w * 0.26 + rng.uniform(-20.0, 20.0),
                       yc + rng.uniform(-25.0, 25.0), bh * 0.5 - 15.0,
                       yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-6.0, 6.0),
                       roll=rng.uniform(-6.0, 6.0), sx=bw / 100.0,
                       sy=rng.uniform(1.7, 2.1), sz=bh / 100.0)
            ch = rng.uniform(130.0, 190.0)
            f.mesh(f"rock_side_up_{i}", ROCKS[i % 2], "rockpale",
                   lx + rng.uniform(-30.0, 30.0), yc + rng.uniform(-20.0, 20.0),
                   h + ch * 0.5 - 20.0, yaw=rng.uniform(0.0, 360.0),
                   pitch=rng.uniform(-6.0, 6.0), roll=rng.uniform(-6.0, 6.0),
                   sx=rng.uniform(1.2, 1.6), sy=rng.uniform(1.3, 1.7), sz=ch / 100.0)
        # Boulder toes flanking the mouth.
        f.mesh("rock_toe", ROCKS[int(side > 0) % 2], "rockboulder",
               FALLS_X - 40.0, side * (POOL_RY + 40.0), 55.0,
               yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-8.0, 8.0),
               sx=1.6, sy=1.4, sz=1.5)
    # Back wall: piers of stacked boulders in the gaps between the three falls slots
    # (slots span -360..-200, -80..80, 200..360; gap centres at -140, 140, outer +-490),
    # lintel course above the slots.
    for side in (-1.0, 1.0):
        for k, py in enumerate((side * 140.0, side * 490.0)):
            f.mesh("rock_back_pier", ROCKS[(k + int(side > 0)) % 2], "rockboulder",
                   BACK_X + 60.0 + rng.uniform(-15.0, 15.0), py + rng.uniform(-10.0, 10.0), -10.0,
                   yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-4.0, 4.0),
                   sx=2.2, sy=1.0, sz=3.2)
            f.mesh("rock_back_pier", ROCKS[(k + 1) % 2], "rockboulder",
                   BACK_X + 60.0 + rng.uniform(-15.0, 15.0), py + rng.uniform(-10.0, 10.0), 280.0,
                   yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-4.0, 4.0),
                   sx=2.2, sy=1.0, sz=3.0)
    f.mesh("rock_back_cap", ROCKS[1], "rockpale", BACK_X + 60.0, 0.0, 505.0,
           yaw=rng.uniform(0.0, 360.0), sx=2.4, sy=5.0, sz=1.6)
    # Ledge boulders in the gaps between the falls slots, carrying the spillway lips.
    for ly in (-420.0, -140.0, 140.0, 420.0):
        f.mesh("rock_ledge", ROCKS[0], "rockboulder", FALLS_X - 60.0, ly,
               FALLS_LIP_Z - 40.0, yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-4.0, 4.0),
               sx=1.6, sy=0.8, sz=1.8)
    # Roof: four steps up toward the back, each a row of four wide boulders spanning wall
    # to wall with small light gaps between them (a grotto should leak a little sky).
    for i in range(4):
        lx = FALLS_X - 120.0 - i * 220.0
        z0 = 480.0 + i * 45.0
        for j, ly in enumerate((-420.0, -140.0, 140.0, 420.0)):
            f.mesh(f"rock_roof_{i}", ROCKS[(i + j) % 2], "rockboulder",
                   lx + rng.uniform(-25.0, 25.0), ly + rng.uniform(-25.0, 25.0),
                   z0 + rng.uniform(30.0, 55.0), yaw=rng.uniform(0.0, 360.0),
                   pitch=rng.uniform(-5.0, 5.0), roll=rng.uniform(-5.0, 5.0),
                   sx=rng.uniform(2.1, 2.6), sy=rng.uniform(2.6, 3.2),
                   sz=rng.uniform(1.0, 1.5))
    # Brow boulders over the mouth carrying the falls sightline (bases above head height).
    for j in range(5):
        ly = -440.0 + j * 220.0
        sz = rng.uniform(1.3, 1.7)
        f.mesh("rock_brow", ROCKS[j % 2], "rockboulder",
               FALLS_X - 60.0 + rng.uniform(-20.0, 20.0), ly + rng.uniform(-20.0, 20.0),
               420.0 + sz * 50.0, yaw=rng.uniform(0.0, 360.0),
               pitch=rng.uniform(-4.0, 4.0), sx=rng.uniform(1.8, 2.2),
               sy=rng.uniform(2.0, 2.6), sz=sz)
    # Stalactites under the brow and first roof steps (slim pale teeth).
    for i in range(7):
        ly = -POOL_RY + 60.0 + i * ((2.0 * POOL_RY - 120.0) / 6.0)
        ln = rng.uniform(50.0, 110.0)
        f.cyl("rock_stalact", "rockpale", FALLS_X - rng.uniform(40.0, 160.0), ly,
              430.0 - ln, 432.0, rng.uniform(7.0, 12.0))
    # Bush and fern clumps on the outer rock faces (real meshes, their own materials;
    # never inside the water).
    for i in range(10):
        side = -1.0 if i % 2 else 1.0
        lx = rng.uniform(BACK_X, FALLS_X)
        s = rng.uniform(0.5, 0.85)
        f.mesh("rock_bush", BUSHES[i % 2], None, lx,
               side * (POOL_RY + rng.uniform(200.0, 280.0)),
               rng.uniform(200.0, 420.0), yaw=rng.uniform(0.0, 360.0),
               sx=s, sy=s, sz=s * rng.uniform(0.7, 0.9))
    bump("rock shell " + tag)


def build_falls(f, tag):
    """Three small waterfalls from slots in the back wall: lips, falling sheets, foam,
    mist and uplights."""
    for k, ly in enumerate(FALLS):
        # Spillway lip in the slot (pale stone, water sheets over it).
        f.box(f"falls_lip_{k}", "palestone", FALLS_X - 10.0, ly, FALLS_LIP_Z - 14.0, FALLS_LIP_Z,
              70.0, FALLS_W)
        f.box(f"falls_channel_{k}", "water", FALLS_X - 60.0, ly, FALLS_LIP_Z - 12.0, FALLS_LIP_Z - 4.0,
              90.0, FALLS_W - 20.0)
        # Falling sheet: a thin translucent panel from the lip to the pool surface, with
        # a brighter inner streak so it reads as moving water, not glass.
        drop_top, drop_bot = FALLS_LIP_Z - 6.0, WATER_TOP + 2.0
        f.box(f"falls_sheet_{k}", "falls", FALLS_X + 26.0, ly, drop_bot, drop_top, 8.0, FALLS_W - 20.0)
        f.box(f"falls_streak_{k}", "foam", FALLS_X + 30.0, ly, drop_bot + 60.0, drop_top - 40.0, 4.0, 60.0)
        # Foam bed where the sheet lands + a drifting foam streak on the pool.
        f.ell(f"falls_foam_{k}", "foam", FALLS_X + 120.0, ly, WATER_TOP + 10.0, 110.0, 110.0, 14.0)
        # Mist: one soft emissive card drifting off each sheet (unlit glow, no shadow).
        f.ell(f"falls_mist_{k}", "mist", FALLS_X + 200.0 + k * 40.0, ly + (k - 1) * 40.0,
              WATER_TOP + 120.0 + k * 30.0, 90.0, 72.0, 60.0)
        # Cool uplight washing the sheet (emissive lens; one real cool light per grotto).
        f.box(f"falls_uplight_{k}", "glowcool", FALLS_X + 120.0, ly,
              WATER_TOP + 4.0, WATER_TOP + 16.0, 30.0, 30.0)
    f.light("falls_light", FALLS_X + 260.0, 0.0, 320.0, 900.0, 2200.0, rgb=(150, 200, 255))
    bump("waterfalls " + tag)


def build_grotto_bar(f, rng, name):
    """The bar inside the grotto behind the falling water, from the real SM_Pskx kit: a
    stone plinth on the deck carries the chamfered kit counter and top; the kit
    back bar stands against the back wall with lit shelves and lit glass bottles; the
    brass foot rail rides on posts standing on the plinth."""
    bx = BACK_X + 420.0  # counter line, inside the cave facing the falls (+x)
    # Plinth on the deck (top 8 cm over the paving), kit bar on top of it.
    f.box("bar_plinth", "stone", bx, 0.0, 0.0, 8.0, 110.0, 560.0)
    f.mesh("bar_body", PSK["BarBody"], "stone", bx, 0.0, 8.0)
    f.mesh("bar_top", PSK["BarTop"], "countertop", bx, 0.0, 8.0)
    f.mesh("bar_fins", PSK["BarFins"], "darkmetal", bx, 0.0, 8.0)
    # Brass foot rail on the falls side, standing on three posts down to the plinth.
    f.box("bar_rail", "brass", bx + 95.0, 0.0, 100.0, 108.0, 14.0, 540.0)
    for ly in (-240.0, 0.0, 240.0):
        f.cyl("bar_rail_post", "brass", bx + 95.0, ly, 8.0, 108.0, 3.5)
    # Kit back bar against the rock: frame, lit shelves, glow strip, glass bottles.
    f.mesh("bar_back_frame", PSK["BackFrame"], "darkmetal", bx - 260.0, 0.0, 8.0)
    f.mesh("bar_back_shelves", PSK["BackShelf"], "countertop", bx - 260.0, 0.0, 8.0)
    f.mesh("bar_back_strip", PSK["BackStrip"], "shelfglow", bx - 260.0, 0.0, 8.0)
    bottle_mats = ("bottlegreen", "bottleclear", "bottleblue")
    for s, z in enumerate((70.0, 120.0, 170.0)):  # shelf tops above the plinth line
        for k in range(9):
            f.mesh(f"bar_bottle_{s}_{k}", PSK["Bottle"], bottle_mats[(k + s) % 3],
                   bx - 264.0 + rng.uniform(-4.0, 4.0), -225.0 + k * 56.0 + rng.uniform(-8.0, 8.0),
                   8.0 + z, yaw=rng.uniform(0.0, 360.0),
                   sx=rng.uniform(0.9, 1.15), sy=rng.uniform(0.9, 1.15),
                   sz=rng.uniform(0.85, 1.2))
        bump("bottles")
    # Pendant glows over the counter + a warm shadowless light in the grotto. The wires
    # run up into the roof boulders (step i=2 bottoms out at 525-550 over the counter).
    for ly in (-180.0, 0.0, 180.0):
        f.cyl("bar_pendant_wire", "black", bx, ly, 320.0, 540.0, 1.5)
        f.ell("bar_pendant", "bulb", bx, ly, 300.0, 10.0, 10.0, 13.0)
    f.light("bar_light", bx + 120.0, 0.0, 330.0, 700.0, 1800.0, rgb=(255, 190, 120))
    bump("grotto bar")


def build_entry_sign(f, name):
    """The grotto's lit name on a stone panel between two posts at the deck entry."""
    for py in (-90.0, 90.0):
        f.cyl("sign_post", "stonedark", 1350.0, py, 0.0, 260.0, 9.0)
    f.box("sign_panel", "stonedark", 1344.0, 0.0, 170.0, 260.0, 10.0, 220.0)
    f.text("sign_name", name, 1350.0, 0.0, 215.0, 36.0, (255, 220, 170), yaw=0.0)
    bump("entry sign")


def build_pool_seats(f, rng):
    """Pool seating: four kit stools on stone plinths standing in the pool facing the
    bar through the waterfalls, seats just over the water."""
    for i, ly in enumerate((-270.0, -90.0, 90.0, 270.0)):
        f.cyl(f"pool_stool_plinth_{i}", "stonedark", 250.0, ly, FLOOR_TOP, -94.0, 24.0)
        f.mesh(f"pool_stool_metal_{i}", PSK["StoolMetal"], "darkmetal", 250.0, ly, -94.0, yaw=180.0)
        f.mesh(f"pool_stool_seat_{i}", PSK["StoolSeat"], "fabric", 250.0, ly, -94.0, yaw=180.0)
        f.mesh(f"pool_stool_back_{i}", PSK["StoolBack"], "darkmetal", 250.0, ly, -94.0, yaw=180.0)
    bump("pool stools")


def build_sundeck(f, rng, name):
    """Loungers, tables, umbrellas, planters, fire bowl and lights on the deck."""
    # Four loungers in two pairs facing the pool and falls, with side tables + umbrellas.
    for i, (lx, ly) in enumerate([(1050.0, -600.0), (1050.0, 600.0), (1350.0, -600.0), (1350.0, 600.0)]):
        lounger(f, rng, lx, ly, 180.0)
        side_table(f, lx, ly + (-160.0 if ly < 0 else 160.0))
        if i % 2 == 0:
            umbrella(f, lx + 40.0, ly + (260.0 if ly < 0 else -260.0), 0.0)
    # Fire bowl between the pairs (stone drum, emissive coals, brass rim).
    f.cyl("fire_bowl", "stonedark", 1200.0, 0.0, 0.0, 60.0, 55.0)
    f.cyl("fire_coals", "glowwarm", 1200.0, 0.0, 60.0, 72.0, 42.0)
    f.cyl("fire_rim", "brass", 1200.0, 0.0, 60.0, 68.0, 56.0)
    # Palms in planters at the deck corners, shrubs along the deck edges.
    for lx, ly in [(500.0, -1000.0), (500.0, 1000.0), (1400.0, -1000.0), (1400.0, 1000.0)]:
        planter_palm(f, rng, lx, ly)
    for lx in (950.0, 1200.0):
        shrub_clump(f, rng, lx, -1030.0)
        shrub_clump(f, rng, lx, 1030.0)
    # Festoon strings across the deck on three poles + warm deck light.
    f.cyl("fest_pole_w", "blackmetal", 850.0, -950.0, 0.0, 340.0, 6.0)
    f.cyl("fest_pole_e", "blackmetal", 850.0, 950.0, 0.0, 340.0, 6.0)
    f.cyl("fest_pole_n", "blackmetal", 1400.0, 0.0, 0.0, 340.0, 6.0)
    festoon(f, 850.0, -950.0, 1400.0, 0.0, 335.0)
    festoon(f, 850.0, 950.0, 1400.0, 0.0, 335.0)
    f.light("deck_light", 1200.0, 0.0, 380.0, 600.0, 2000.0, rgb=(255, 200, 140))
    # Bollards along the deck entry edge.
    x0, y0 = f.world(1450.0, -800.0)
    x1, y1 = f.world(1450.0, 800.0)
    for i in range(5):
        t = i / 4.0
        lantern_bollard(f.b, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, f.oz)
    build_entry_sign(f, name)
    bump("sun deck")


# ------------------------------------------------------------------ site search
def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The cardinal yaw facing the district centre (r3_resort's convention)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS["resort"]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


SAMPLE_LX = tuple(-FP_W / 2.0 + (FP_W / 8.0) * i for i in range(9))
SAMPLE_LY = tuple(-FP_D / 2.0 + (FP_D / 6.0) * j for j in range(7))


def try_spot(clear, cx, cy, yaw, where):
    """Ground/keep-out probe for one candidate centre. Returns (mn, mx, aabb) or (None, why)."""
    if keepout(cx, cy):
        return None, "river walk keep-out"
    for dx, dy in ((FP_W / 2.0, FP_D / 2.0), (FP_W / 2.0, -FP_D / 2.0),
                   (-FP_W / 2.0, FP_D / 2.0), (-FP_W / 2.0, -FP_D / 2.0)):
        px, py = rel(cx, cy, yaw, dx, dy)
        if keepout(px, py):
            return None, "river walk keep-out (corner)"
    zs = []
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            px, py = rel(cx, cy, yaw, lx, ly)
            z = land(clear, px, py)
            if z is None:
                return None, "no dry ground"
            zs.append(z)
    mn, mx = min(zs), max(zs)
    if mx - mn > FLAT_TOL:
        return None, f"ground spread {mx - mn:.0f} over {FLAT_TOL:.0f}"
    hx, hy = FP_W / 2.0 + 50.0, FP_D / 2.0 + 50.0
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    ex, ey = abs(ca) * hx + abs(sa) * hy, abs(sa) * hx + abs(ca) * hy
    aabb = (cx - ex, cx + ex, cy - ey, cy + ey)
    return (mn, mx, aabb), ""


def find_spots(clear):
    """The first WANT accepted spots on resort blocks, one per block, centre-out."""
    found = []
    tally = {}
    blocks = DP.theme_blocks("resort")
    centre = DP.DISTRICTS["resort"]["centre"]
    order = sorted(blocks, key=lambda bl: math.hypot(block_centre(bl)[0] - centre[0],
                                                     block_centre(bl)[1] - centre[1]))
    for block in order:
        if len(found) >= WANT:
            break
        yaw = front_yaw(block)
        cxb, cyb = block_centre(block)
        bx0, bx1, by0, by1 = OP.block(block)
        lim = min(bx1 - bx0, by1 - by0) / 2.0 - max(FP_W, FP_D) / 2.0 - 1200.0
        offs = [(0.0, 0.0)]
        for step in (1200.0, 2400.0):
            if lim >= step:
                for dx, dy in ((step, 0.0), (-step, 0.0), (0.0, step), (0.0, -step)):
                    offs.append((dx, dy))
        for dx, dy in offs:
            if len(found) >= WANT:
                break
            cx, cy = cxb + dx, cyb + dy
            if any(math.hypot(cx - s["cx"], cy - s["cy"]) < MIN_SPACING for s in found):
                continue
            got, reason = try_spot(clear, cx, cy, yaw, f"resort block {block}")
            if got is None:
                tally[reason] = tally.get(reason, 0) + 1
                continue
            mn, mx, aabb = got
            if not clear.is_clear(aabb[0], aabb[1], aabb[2], aabb[3], mn - 200.0, mx + CLAIM_TOP,
                                  what=f"grotto bar site resort {block}"):
                tally["clearance blocked"] = tally.get("clearance blocked", 0) + 1
                continue
            clear.claim(aabb[0], aabb[1], aabb[2], aabb[3], mn - 200.0, mx + CLAIM_TOP)
            found.append({"cx": cx, "cy": cy, "yaw": yaw, "mn": mn, "mx": mx,
                          "where": f"resort block {block}"})
            log(f"site {len(found)}: '{NAMES[len(found) - 1]}' on {block} at ({cx:.0f}, {cy:.0f}) "
                f"yaw {yaw:.0f}, ground {mn:.0f}..{mx:.0f}")
            break  # one grotto bar per block; move on so they spread over the resort
    if tally:
        log("spot rejections: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return found


# ------------------------------------------------------------------ run
def build_site(batch, spot, name, rng):
    f = Frame(batch, spot["cx"], spot["cy"], spot["mx"], spot["yaw"])
    build_deck(f, rng)
    build_pool(f, rng)
    build_rock_shell(f, rng, name)
    build_falls(f, name)
    build_grotto_bar(f, rng, name)
    build_pool_seats(f, rng)
    build_sundeck(f, rng, name)
    log(f"built '{name}' at ({spot['cx']:.0f}, {spot['cy']:.0f}) yaw {spot['yaw']:.0f} "
        f"on {spot['where']}: deck top {spot['mx']:.1f}")


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    spots = find_spots(clear)
    if not spots:
        SKIPPED.append("no clear site: nothing built")
        log("WARNING: no candidate site passed; nothing was built")
        return

    batch = Batch()
    for i, spot in enumerate(spots):
        rng = random.Random(9540 + i)
        build_site(batch, spot, NAMES[i], rng)
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
