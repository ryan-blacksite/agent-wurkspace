"""par_bioluminescent_bay (SWARM.md job 779, label prefix pbiox_, folder City/Paradise/GlowCove):
Glowing night swim cove: a calm cove with soft blue glowing water at night, kayak racks, a
beach bar (rideable: swimmable).

Ryan's request, word for word (SWARM.md job table row 779): "Glowing night swim cove: a calm
cove with soft blue glowing water at night, kayak racks, a beach bar (rideable: swimmable)".

Governing section (SWARM.md, "Passes on 712-751 and paradise layer 7 (759-796, Dec 13)"),
word for word in substance: 777-796 are add-only hangouts with the same rules as 739-758:
own prefix and folder, city_clear.Clearance before every piece, stand on clear.ground(x, y),
skip and log where that finds nothing, invented names, no people, no real brands, no browns
on furniture, never Ryan's tower, clear of every earlier job's pieces. The rideable ones
(778 lazy canal tubes, 779 bioluminescent bay, 784 rope courses, 790 harbor swim baths, 792
rooftop mini golf) must be usable by the user. Anything in the bay stays clear of every boat
lane. Every RULES.md pass holds. No final pass.

What it builds and where (found at run time, nothing guessed): up to two glowing night-swim
coves on the north pad's natural shore (the candidate band par_kayak_launches.py job 408
probed successfully: centre x -4050..8250, y 44500..49100, every candidate fully traced with
clear.ground before anything is built). Each cove is one checked and claimed site
(64 x 44 m, axis aligned, water to the north) with:
  - a stone plinth, a sand field, and a paved south terrace;
  - a raised cove basin at the seaward (north) side, looked over a low rock lip toward
    the bay (the par_mermaid_lagoons pattern, so the water is never hidden inside a solid
    deck): sandy floor, stone walls and coping,
    wide sand entry steps inside the south wall and stone treads over it, a swim ladder,
    wet sand and foam at the waterline, and flanked by staggered arms of real
    SM_Terrx_Rock boulders and a low rock lip at the seaward edge, with a gap on the east
    for the sand path down to the bay;
  - the glowing water: a pool-water slab with a soft-blue emissive plankton-sparkle field
    scattered on its surface, glowing marker buoys, an emissive strip just above the
    waterline on the inner walls, and two shadowless blue point lights over the basin
    (the rest of the glow is emissive material, no new assets are made);
  - a beach bar on the south-west terrace: canopy on steel posts, stone counter with a
    foot rail, glazed back bar with lit shelves and bottles, stools on the customer side,
    and a lit invented-name sign on the canopy valance;
  - kayak racks on the south-east terrace: an A-frame rack with four kayaks (hull, cockpit
    well and rim, seat, foot braces, toggles), a standing paddleboard rack with fins and
    leashes, spare paddles in a bin;
  - dressing: an entry sign, loungers and umbrellas, a fire-pit lounge, a lifeguard chair,
    two sand daybeds, palms (the real SM_ext_palm mesh when it loads), planter beds with
    real shrubs, tiki torches, path lamps, festoon lights over the terrace, and warm
    shadowless point lights at the bar, sign and fire.
Invented names only ("LUMEN COVE", "MOONGLADE COVE"), no people, no real brands, no browns
(grey composite and stone, white, brushed steel, black metal, teal and cream canvas).
Every spot passes Clearance.is_clear first and is claimed after; a cove that fits nowhere
is logged and skipped, and the run ends cleanly with what fit. Sites are tested clear of
the River Walk keep-out (rw_keepout.py), the ship channel lane (city_ocean.py constants,
cited not imported), the bay piers, marina berths, port search water, day-club islands and
party barges, and of every earlier job's pieces through Clearance. Nothing floats over bay
water: the basin stands on the traced dry shore and the bay itself is only probed (and
looked at) to the north; the sand path on the east side leads down toward it.

Materials and meshes: existing assets only, first choice first, every path verified under
unreal/Content/ on this branch and re-checked at run time before anything is destroyed, so
a missing asset stops the run with the old build intact. No new assets are created.

Safety: the only actors ever destroyed are pbiox_* from a previous run of this script.
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_bioluminescent_bay.py"
Log: par_bioluminescent_bay.txt next to this script. Never saves. Safe to re-run
(destroys only pbiox_* first).
Units are centimetres, z is up. Bay water surface z -3750 (tower_city_bay.py / RULES.md).
Model: Muse Ember 1.1 Free
"""

import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

P = "pbiox_"
FOLDER = "City/Paradise/GlowCove"

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PL = "/Game/City/Plazas/"
PB = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"
FU = "/Game/City/Furniture/"
SKY = "/Game/City/Paradise/SkyPools/"
BAY = "/Game/Bay/"

# Existing materials only, first choice first. A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was verified
# under unreal/Content/ on this branch.
MATS = {
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "foam": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "stone": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "stone_light": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_dark": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "deck": [PL + "M_PLZ_Concrete", RB + "M_RB_Pavers"],
    "sand": [BAY + "M_Bay_Sand", SF + "MI_SF_Sand"],
    "sand_wet": [PL + "M_PLZ_Stone", BAY + "M_Bay_Sand"],
    "water_glow": [SKY + "M_Pskx_PoolWater", PL + "M_PLZ_Water"],
    "glow_blue": [SKY + "M_Pskx_GlowTeal", SG + "M_SGN_GlowCool", BAY + "East/Infill/M_Neix_GlowTeal"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glass": [SF + "MI_SF_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "glass_teal": [BAY + "MI_Bay_GlassTeal", SF + "MI_SF_Glass"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "dark_metal": [FU + "M_Furn_DarkMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", "/Game/Materials/Exterior/M_Ext_Black"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "teal_fab": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "navy_fab": [LX + "M_Lifex_UmbNavy"],
    "sun_fab": [LX + "M_Lifex_FruitYellow"],
    "rose_fab": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_AwningRed"],
    "hull_blue": [TR + "M_Traf_Paint_blue", SF + "MI_SF_PaintNavy"],
    "hull_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "hull_pearl": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_argento"],
    "hull_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "gelwhite": [BAY + "BoatsDetail/M_Boatd_GelWhite", PL + "M_PLZ_White"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", SG + "M_SGN_GlowWarm"],
    "rock": [BAY + "MI_Bay_Rock", PL + "M_PLZ_Stone"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "bark": [LX + "M_Lifex_Bark", PB + "MI_ParkX_BarkDark"],
    "leaf": [PB + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": [PB + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "rope": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real project meshes (loaded before anything is destroyed; a missing mesh is logged once
# and its builder falls back to a built piece). Paths verified under unreal/Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",                    # pivot at the base
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",                  # pivot at the soil
    "rock1": "/Game/Bay/TerrainDetail/SM_Terrx_Rock1",             # ~1 m lumpy rock, centred
    "rock2": "/Game/Bay/TerrainDetail/SM_Terrx_Rock2",             # ~1 m lumpy rock, centred
}
REAL = {}
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (read from its bounds when it loads)

NAMES = ["LUMEN COVE", "MOONGLADE COVE"]
SUBS = ["NIGHT SWIM COVE", "GLOWING WATER - SWIM SLOWLY"]

SITE_W, SITE_D = 6400.0, 4400.0   # one cove site, axis aligned (lx east, ly north/seaward)
SAMPLE_DIV = (8, 6)               # ground samples per site dimension (edges included)
MAX_RANGE = 200.0                 # max traced-ground spread under a site (cm)
MAX_SITES = 2
BAY_WATER_Z = -3750.0             # bay water surface (tower_city_bay.py / RULES.md)
MIN_DRY_Z = BAY_WATER_Z + 8.0     # a pad sample at or below this is water, not shore

# Candidate centres on the north pad's natural shore (the band par_kayak_launches probed):
# scanned south to north, west to east, in 600 cm steps.
SCAN_X = (-4050.0, 8250.0)
SCAN_Y = (44500.0, 49100.0)
SCAN_STEP = 600.0
WATER_NEAR, WATER_FAR = 2600.0, 4400.0   # probed bay water this far north of a centre counts

# Lagoon basin, local to the site frame (deck top is lz 0, sand field top +3, terrace +6).
LAG_LX, LAG_LY = 0.0, 650.0       # basin centre
LAG_W, LAG_D = 4200.0, 2600.0     # basin outer size
WALL_H = 170.0                    # wall top over the deck
WALL_T = 24.0                     # wall thickness
FLOOR_T = 8.0                     # basin floor slab top over the deck
WATER_T = 150.0                   # glowing-water top (142 cm of swimmable water over the floor)
TERR_Z = 6.0                      # paved terrace top over the deck
SAND_Z = 3.0                      # sand field top over the deck

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0

# Hard exclusions (x0, x1, y0, y1): bay piers, marina berths, port search water, day-club
# islands and party barges (par_kayak_launches.py / par_boardwalk.py / par_island_clubs.py).
EXCL_RECTS = [
    ("bay pier 1 deck", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2 deck", 6300.0, 10200.0, -4800.0, -3800.0),
    ("marina berths", 6200.0, 17700.0, 5400.0, 12100.0),
    ("port search water", 9000.0, 25000.0, 11000.0, 33000.0),
    ("SOLSTICE CAY island", 11950.0, 18050.0, -7800.0, -3200.0),
    ("PALMIRA CAY island", 16950.0, 23050.0, -3800.0, 800.0),
    ("CORALINE CAY island", 18450.0, 24550.0, 1200.0, 5800.0),
    ("NEON TIDE barge", 19900.0, 24100.0, 1300.0, 3700.0),
    ("VELVET CURRENT barge", 18400.0, 22600.0, -4700.0, -2300.0),
    ("GOLDEN WAKE barge", 19900.0, 24100.0, -8700.0, -6300.0),
    ("HARBOUR LIGHT barge", 18400.0, 22600.0, 4300.0, 6700.0),
]

LOG = []
COUNT = {}
M = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the
    run before anything is destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log("material %s: first choice missing, using %s" % (key, path))
                break
        else:
            raise RuntimeError("no existing material for '%s' (tried %s)" % (key, ", ".join(paths)))
    log("materials: %d existing assets loaded, none created" % len(M))


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once and its builder uses the fallback."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log("  note: real mesh %s missing (%s): built piece used instead" % (key, path))
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log("  note: palm bounds not read (%s); assuming %.0f cm" % (e, PALM_H[0]))
    log("real meshes: %d of %d loaded%s" % (len(REAL), len(MESH_PATHS),
        "; palm %.0f cm tall at scale 1" % PALM_H[0] if "palm" in REAL else ""))


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component).
    mat None keeps the mesh's own slot materials (a real kit mesh)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pbiox_ actor to clean up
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("glow", "bulb", "water", "glass", "uplight", "foam", "flame", "sparkle", "lit")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError("material key %r is not in MATS" % mk)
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


_USED_LABELS = set()


def uniq(label):
    n, k = label, 2
    while n in _USED_LABELS:
        n = "%s_%d" % (label, k)
        k += 1
    _USED_LABELS.add(n)
    return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (outward normal)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east, ly north (seaward on the north shore), lz up from oz.
    box() takes lx, ly, z0 (bottom), z1 (top), sx (along x), sy (along y)."""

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

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        # positive pitch raises local +x: the bar's top end sits at z1
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy (yaw 0 sites)."""
    return cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ site search
def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def excluded(x0, x1, y0, y1):
    """Named hard exclusion (piers, marina, port water, islands, barges), or None."""
    for name, ex0, ex1, ey0, ey1 in EXCL_RECTS:
        if rects_overlap((x0, x1, y0, y1), (ex0, ex1, ey0, ey1)):
            return name
    return None


def site_samples(cx, cy):
    pts = []
    for i in range(SAMPLE_DIV[0] + 1):
        x = cx - SITE_W / 2.0 + SITE_W * i / SAMPLE_DIV[0]
        for j in range(SAMPLE_DIV[1] + 1):
            pts.append((x, cy - SITE_D / 2.0 + SITE_D * j / SAMPLE_DIV[1]))
    return pts


def water_probe_north(clear, cx, cy):
    """Distance (cm) north of a centre to the first probed bay water (ground at or below the
    bay surface), or None. Probed with clear.ground only: the surface over the bay reads at
    the bay water height, dry shore reads above it."""
    dist = WATER_NEAR
    while dist <= WATER_FAR + 1.0:
        for lat in (-1500.0, 0.0, 1500.0):
            z = clear.ground(cx + lat, cy + dist)
            if z is not None and z <= BAY_WATER_Z + 8.0:
                return dist
        dist += 200.0
    return None


def check_candidate(clear, cx, cy):
    """(True, glo, ghi, water_dist) when a cove site centred at cx, cy fits, else
    (False, reason). Every sample must be dry traced shore (never water, never no-ground),
    level within MAX_RANGE, outside the River Walk keep-out and the ship lane."""
    x0, x1, y0, y1 = rect_bounds(cx, cy, SITE_W, SITE_D)
    hit = excluded(x0, x1, y0, y1)
    if hit is not None:
        return False, "inside %s" % hit
    zs = []
    for (x, y) in site_samples(cx, cy):
        if RWK.rw_keepout(x, y):
            return False, "inside the River Walk keep-out at (%.0f, %.0f)" % (x, y)
        if in_shipping_lane(x, y):
            return False, "inside the ship channel lane at (%.0f, %.0f)" % (x, y)
        z = clear.ground(x, y)
        if z is None:
            return False, "no ground traced at (%.0f, %.0f)" % (x, y)
        if z <= MIN_DRY_Z:
            return False, "at/below bay water at (%.0f, %.0f) z %.0f" % (x, y, z)
        zs.append(z)
    glo, ghi = min(zs), max(zs)
    if ghi - glo > MAX_RANGE:
        return False, "ground range %.0f over %.0f x %.0f is too steep" % (ghi - glo, SITE_W, SITE_D)
    dist = water_probe_north(clear, cx, cy)
    if dist is None:
        return False, "no bay water %.0f-%.0f cm north" % (WATER_NEAR, WATER_FAR)
    return True, glo, ghi, dist


# ------------------------------------------------------------------ groundworks
def build_plinth(f, w, d, mn, mx):
    """Stone plinth under the whole site, its cap, and the deck slab. Returns the deck-top z
    (the site frame's oz from then on). Basin and terrace pieces stand on that slab."""
    f.b.box("plinth", "stone", f.ox, f.oy, (mn - 100.0 + mx + 20.0) / 2.0,
            w + 300.0, d + 300.0, mx + 20.0 - (mn - 100.0), f.yaw)
    f.b.box("plinth_cap", "pavers_dark", f.ox, f.oy, mx + 25.0, w + 308.0, d + 308.0, 6.0, f.yaw)
    f.b.box("deck", "pavers", f.ox, f.oy, mx + 27.0, w, d, 8.0, f.yaw)
    bump("plinths")
    return mx + 31.0


def build_surfaces(f):
    """Sand field over the whole deck and the paved south terrace over it. The east side
    stays sand (the walk down to the bay through the gap in the east rock arm), so no
    paver strip fights the boulders. No two tops share a height over the same ground:
    sand top +3, terrace top +6."""
    f.box("sand_field", "sand", 0.0, 0.0, -2.0, SAND_Z, SITE_W, SITE_D)
    # south terrace: ly -2200..-1150
    f.box("terrace", "pavers", 0.0, -1675.0, SAND_Z, TERR_Z, SITE_W, 1050.0)
    # darker paver border inset on the terrace's south edge
    f.box("terrace_inlay", "pavers_dark", 0.0, -2050.0, TERR_Z, TERR_Z + 1.5, SITE_W - 720.0, 60.0)
    bump("surfaces")


# ------------------------------------------------------------------ the cove basin
def build_basin(f, rng):
    """The raised cove basin: sandy floor, stone walls and coping, wide sand steps inside
    the south wall, stone entry treads over it, a swim ladder, the glowing water slab with
    its sparkle field, glow strip at the waterline, foam, and glowing marker buoys."""
    # sandy floor with scattered darker wet patches lying on it (off the entry steps)
    f.box("basin_floor", "sand", LAG_LX, LAG_LY, 0.0, FLOOR_T, LAG_W, LAG_D)
    for _ in range(10):
        px = LAG_LX + rng.uniform(-LAG_W / 2.0 + 300.0, LAG_W / 2.0 - 300.0)
        py = LAG_LY + rng.uniform(-LAG_D / 2.0 + 300.0, LAG_D / 2.0 - 300.0)
        if -1100.0 < px < 1100.0 and py < 200.0:
            continue    # keep the sand entry steps clear
        f.ell("basin_patch", "sand_wet", px, py, FLOOR_T + 1.0,
              rng.uniform(60.0, 150.0), rng.uniform(50.0, 110.0), 3.0, yaw=rng.uniform(0.0, 180.0))
    # stone walls on all four sides (side walls full length, end walls butt between them)
    f.box("basin_wall", "stone", LAG_LX - LAG_W / 2.0 + WALL_T / 2.0, LAG_LY, 0.0, WALL_H, WALL_T, LAG_D)
    f.box("basin_wall", "stone", LAG_LX + LAG_W / 2.0 - WALL_T / 2.0, LAG_LY, 0.0, WALL_H, WALL_T, LAG_D)
    f.box("basin_wall", "stone", LAG_LX, LAG_LY - LAG_D / 2.0 + WALL_T / 2.0, 0.0, WALL_H,
          LAG_W - 2 * WALL_T, WALL_T)
    f.box("basin_wall", "stone", LAG_LX, LAG_LY + LAG_D / 2.0 - WALL_T / 2.0, 0.0, WALL_H,
          LAG_W - 2 * WALL_T, WALL_T)
    # the glowing water: one open slab between the walls, top below the coping
    f.box("basin_water", "water_glow", LAG_LX, LAG_LY, FLOOR_T, WATER_T,
          LAG_W - 2 * WALL_T, LAG_D - 2 * WALL_T)
    # coping ring proud of the walls (side runs cover the corners, end runs butt between)
    cop_w = 64.0
    for sgn in (-1.0, 1.0):
        f.box("basin_coping", "white", LAG_LX + sgn * (LAG_W / 2.0 - WALL_T / 2.0), LAG_LY,
              WALL_H, WALL_H + 7.0, cop_w, LAG_D + 2 * cop_w)
        f.box("basin_coping", "white", LAG_LX, LAG_LY + sgn * (LAG_D / 2.0 - WALL_T / 2.0),
              WALL_H, WALL_H + 7.0, LAG_W - WALL_T - cop_w, cop_w)
    # emissive glow strip just above the waterline on the inner wall faces (the south run
    # is split around the sand entry steps)
    in_x = LAG_W / 2.0 - WALL_T          # inner face offset in lx
    in_sy = LAG_LY - LAG_D / 2.0 + WALL_T
    in_ny = LAG_LY + LAG_D / 2.0 - WALL_T
    for sgn in (-1.0, 1.0):
        f.box("basin_glowstrip", "glow_blue", LAG_LX + sgn * (in_x - 3.0), (in_sy + in_ny) / 2.0,
              WATER_T + 2.0, WATER_T + 10.0, 6.0, in_ny - in_sy - 12.0)
    f.box("basin_glowstrip", "glow_blue", LAG_LX, in_ny - 3.0, WATER_T + 2.0, WATER_T + 10.0,
          2 * in_x, 6.0)
    for (gx0, gx1) in ((-in_x, -1050.0), (1050.0, in_x)):
        f.box("basin_glowstrip", "glow_blue", (gx0 + gx1) / 2.0, in_sy + 3.0,
              WATER_T + 2.0, WATER_T + 10.0, gx1 - gx0, 6.0)
    # wide sand steps inside the south wall, descending north into the water
    step_tops = (165.0, 118.0, 70.0)
    for k, top in enumerate(step_tops):
        f.box("beach_step", "sand", 0.0, in_sy + 120.0 + k * 240.0, FLOOR_T, top, 2000.0, 240.0)
    f.box("beach_wet", "sand_wet", 0.0, in_sy + 110.0, 165.0, 167.0, 1920.0, 200.0)
    # foam strips where the top step meets the water
    for i in range(5):
        bx = -800.0 + i * 400.0 + rng.uniform(-25.0, 25.0)
        f.box("beach_foam", "foam", bx, in_sy + 246.0 + rng.uniform(-12.0, 12.0),
              WATER_T, WATER_T + 3.0, 220.0, 24.0, yaw=rng.uniform(-8.0, 8.0))
    # entry over the south wall: a landing on the coping, five stone treads down to a sill
    # stone on the sand, with cheek walls either side
    land_y = LAG_LY - LAG_D / 2.0 + WALL_T / 2.0
    f.box("entry_landing", "white", 0.0, land_y, WALL_H + 7.0, WALL_H + 15.0, 1800.0, 210.0)
    for k, top in enumerate((180.0, 144.0, 108.0, 72.0, 36.0)):
        f.box("entry_step", "white", 0.0, land_y - 105.0 - 27.5 - k * 55.0, FLOOR_T, top, 1800.0, 55.0)
    f.box("entry_sill", "stone", 0.0, land_y - 405.0, SAND_Z, SAND_Z + 9.0, 1800.0, 50.0)
    for sgn in (-1.0, 1.0):
        f.box("entry_cheek", "stone", sgn * 915.0, land_y - 242.5, 0.0, 150.0, 30.0, 275.0)
    # swim ladder just inside the west wall, rails grabbing over the coping line
    for sy in (-60.0, 60.0):
        f.cyl("basin_ladder", "steel", LAG_LX - in_x + 26.0, 200.0 + sy, FLOOR_T, WALL_H + 60.0, 4.0)
    for z in (40.0, 82.0, 124.0):
        f.rod("basin_rung", "steel", LAG_LX - in_x + 26.0, 200.0, z, 120.0, 3.0, yaw=0.0, pitch=0.0, roll=90.0)
    # plankton sparkles on the water surface: soft-blue emissive discs, off the entry steps
    for _ in range(46):
        px = LAG_LX + rng.uniform(-in_x + 160.0, in_x - 160.0)
        py = in_sy + rng.uniform(240.0, (in_ny - in_sy) - 160.0)
        if -1050.0 < px < 1050.0 and py < in_sy + 420.0:
            continue
        f.ell("sparkle", "glow_blue", px, py, WATER_T + 1.2,
              rng.uniform(14.0, 38.0), rng.uniform(10.0, 26.0), 1.2, yaw=rng.uniform(0.0, 180.0))
    bump("sparkles")
    # glowing marker buoys floating inside the basin corners
    for (bx, by) in ((-1850.0, LAG_LY - 1000.0), (1850.0, LAG_LY - 1000.0),
                     (-1850.0, LAG_LY + 1000.0), (1850.0, LAG_LY + 1000.0)):
        f.ell("buoy_float", "gelwhite", bx, by, WATER_T + 4.0, 22.0, 22.0, 16.0)
        f.cyl("buoy_glow", "glow_blue", bx, by, WATER_T + 14.0, WATER_T + 26.0, 9.0)
        f.cyl("buoy_pole", "dark_metal", bx, by, WATER_T + 26.0, WATER_T + 66.0, 3.0)
        bump("glow buoys")
    # two soft-blue lights over the water sell the bioluminescence at night (no shadows)
    f.light("basin_glow_light", -1000.0, LAG_LY, 320.0, 700.0, 2200.0, (110, 200, 255))
    f.light("basin_glow_light", 1000.0, LAG_LY, 320.0, 700.0, 2200.0, (110, 200, 255))
    # sand berms banked against the outside of the walls, so the basin reads as a cove
    # scooped into the beach rather than a raised pool (the entry steps stay clear)
    for sgn in (-1.0, 1.0):
        f.box("basin_berm", "sand", sgn * 2250.0, LAG_LY, SAND_Z, SAND_Z + 33.0, 220.0, LAG_D)
        f.box("basin_berm", "sand", sgn * 1550.0, LAG_LY - LAG_D / 2.0 - 110.0,
              SAND_Z, SAND_Z + 37.0, 1100.0, 180.0)
    f.box("basin_berm", "sand", 0.0, LAG_LY + LAG_D / 2.0 + 125.0, SAND_Z, SAND_Z + 33.0, 4200.0, 200.0)
    bump("sand berms")
    bump("cove basins")


def rock(f, rng, lx, ly, base_z, hgt):
    """One real lumpy SM_Terrx_Rock boulder, centred, sunk a little into the sand."""
    key = "rock1" if rng.random() < 0.5 else "rock2"
    if key in REAL:
        f.mesh("cove_rock", MESH_PATHS[key], "rock", lx, ly, base_z + hgt * 0.42,
               yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-8.0, 8.0), roll=rng.uniform(-8.0, 8.0),
               sx=rng.uniform(1.8, 2.8), sy=rng.uniform(1.4, 2.1), sz=hgt / 100.0)
    else:
        f.ell("cove_rock", "rock", lx, ly, base_z + hgt * 0.4,
              rng.uniform(120.0, 170.0), rng.uniform(95.0, 140.0), hgt * 0.5,
              yaw=rng.uniform(0.0, 360.0))
    bump("cove rocks")


def build_rock_arms(f, rng):
    """Staggered boulder arms east and west of the basin, a low lip at the seaward edge
    (gap in the middle, and a gap on the east for the path down to the bay)."""
    for sgn in (-1.0, 1.0):
        ly = -500.0
        while ly <= 1750.0:
            if sgn > 0 and ly > 1550.0:
                ly += 340.0
                continue    # east path gap toward the bay
            rock(f, rng, sgn * rng.uniform(2380.0, 2560.0), ly + rng.uniform(-40.0, 40.0),
                 SAND_Z, rng.uniform(120.0, 190.0))
            ly += 340.0
    # flanking boulders at the south ends of the arms, either side of the entry steps
    rock(f, rng, -1350.0, -820.0, SAND_Z, rng.uniform(110.0, 150.0))
    rock(f, rng, 1350.0, -820.0, SAND_Z, rng.uniform(110.0, 150.0))
    # low seaward lip, gap in the middle (the view over the bay) and at the east path
    lx = -2600.0
    while lx <= 2600.0:
        if -650.0 < lx < 650.0 or lx > 2300.0:
            lx += 420.0
            continue
        rock(f, rng, lx + rng.uniform(-40.0, 40.0), 2080.0 + rng.uniform(-40.0, 40.0),
             SAND_Z, rng.uniform(60.0, 100.0))
        lx += 420.0
    bump("rock arms")


# ------------------------------------------------------------------ planting and small pieces
def palm(f, rng, lx, ly, z0, h):
    """A palm: the real SM_ext_palm mesh scaled to h when it loads, else a slim ringed
    trunk with a leaf-card crown. The rng draws are the same either way."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    fronds = [(k * 360.0 / 9.0 + rng.uniform(-8.0, 8.0), rng.uniform(-30.0, 30.0)) for k in range(9)]
    if "palm" in REAL:               # pivot at the base; bounds height set the scale at load
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=la, sx=s)
        f.cyl("palm_uplight", "glow_blue", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
        bump("palms")
        return
    segs, sh = 7, (h - 60.0) / 7.0
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    for a, tilt in fronds:
        f.ell("palm_leaf", "leaf", x, y, top + 30.0, 120.0, 26.0, 8.0, yaw=a, pitch=tilt)
    f.ell("palm_nuts", "sun_fab", x, y, top, 22.0, 22.0, 22.0)
    f.cyl("palm_uplight", "glow_blue", lx, ly, z0 + 2.0, z0 + 7.0, 18.0)
    bump("palms")


def planter_bed(f, rng, lx, ly, length, width):
    """A long low stone planter with soil and clipped shrubs (walls round an open bed)."""
    h, t = 40.0, 16.0
    x0, x1, y0, y1 = lx - length / 2.0, lx + length / 2.0, ly - width / 2.0, ly + width / 2.0
    for i, (a0, a1, b0, b1) in enumerate(((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1),
                                         (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))):
        f.box("bed_wall", "stone", (a0 + a1) / 2.0, (b0 + b1) / 2.0, -2.0, h, a1 - a0, b1 - b0)
        if i < 2:
            f.box("bed_cap", "white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0, a1 - a0 + 4.0, b1 - b0)
        else:
            f.box("bed_cap", "white", (a0 + a1) / 2.0, (b0 + b1) / 2.0, h, h + 4.0, a1 - a0, b1 - b0 - 4.0)
    f.box("bed_soil", "soil", lx, ly, h - 6.0, h, length - 2 * t, width - 2 * t)
    n = max(2, int(length / 90.0))
    for i in range(n):
        x = lx - length / 2.0 + 60.0 + (length - 120.0) * i / max(1, n - 1)
        if "shrub" in REAL:
            f.mesh("bed_shrub", MESH_PATHS["shrub"], None, x, ly, h,
                   yaw=float((int(x * 3) + int(ly * 7)) % 360), sx=0.55)
        else:
            f.ell("bed_shrub", "box_leaf", x, ly, h + 28.0, 28.0, width * 0.22, 28.0)
        if i % 2 == 0:
            f.ell("bed_flower", "rose_fab", x + 16.0, ly - width * 0.18, h + 22.0, 11.0, 10.0, 8.0)
    bump("planter beds")


def stool(f, lx, ly, seat_mk="cream"):
    """A round bar stool: weighted disc foot, steel column, footrest ring, cushioned seat."""
    f.cyl("stool_base", "black", lx, ly, 0.0, 5.0, 27.0)
    f.cyl("stool_hub", "dark_metal", lx, ly, 5.0, 9.0, 17.0)
    f.cyl("stool_post", "steel", lx, ly, 9.0, 66.0, 3.5)
    f.cyl("stool_ring", "steel", lx, ly, 30.0, 33.0, 14.0)
    f.cyl("stool_seatbase", "black", lx, ly, 66.0, 70.0, 21.0)
    f.cyl("stool_seat", seat_mk, lx, ly, 70.0, 78.0, 33.0)
    bump("stools")


def umbrella(f, lx, ly, mk="cream"):
    """A parasol: a weighted base, a pole, a fabric cone canopy and a finial ball."""
    f.cyl("umb_base", "dark_metal", lx, ly, 0.0, 9.0, 26.0)
    f.cyl("umb_pole", "steel", lx, ly, 9.0, 245.0, 2.5)
    f.cone("umb_canopy", mk, lx, ly, 245.0, 305.0, 145.0)
    f.ell("umb_finial", "brass", lx, ly, 309.0, 5.0, 5.0, 5.0)
    bump("umbrellas")


def lounger(f, lx, ly, yaw):
    """A poolside lounger: a dark frame, a cushion pad, a stepped reclined back, a towel.
    Faces yaw (feet toward yaw, backrest at the far end)."""
    lf = f.sub(lx, ly, yaw)
    for u in (-68.0, 68.0):
        for v in (-24.0, 24.0):
            lf.box("lounger_leg", "black", u, v, 0.0, 30.0, 6.0, 6.0)
    lf.box("lounger_frame", "dark_metal", 0.0, 0.0, 30.0, 38.0, 176.0, 64.0)
    lf.box("lounger_pad", "cream", 0.0, 0.0, 38.0, 48.0, 168.0, 58.0)
    lf.box("lounger_back0", "cream", -82.0, 0.0, 38.0, 52.0, 14.0, 58.0)
    lf.box("lounger_back1", "cream", -90.0, 0.0, 52.0, 86.0, 14.0, 58.0)
    lf.box("lounger_towel", "teal_fab", 30.0, 0.0, 48.0, 51.0, 100.0, 40.0)
    bump("loungers")


def lifeguard_chair(f, lx, ly, yaw):
    """A lifeguard chair facing yaw: splayed white legs, a navy seat, back rest, canopy."""
    gf = f.sub(lx, ly, yaw)
    for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        gf.bar("guard_leg", "white", sx * 92.0, sy * 62.0, 0.0, sx * 62.0, sy * 48.0, 258.0, 11.0)
    gf.box("guard_floor", "white", 0.0, 0.0, 258.0, 270.0, 210.0, 160.0)
    gf.box("guard_back", "white", -100.0, 0.0, 270.0, 392.0, 11.0, 160.0)
    gf.box("guard_seat", "navy_fab", -56.0, 0.0, 284.0, 300.0, 58.0, 118.0)
    gf.box("guard_footrest", "white", 95.0, 0.0, 200.0, 210.0, 24.0, 140.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            gf.cyl("guard_roof_post", "white", sx * 95.0, sy * 68.0, 270.0, 400.0, 4.0)
    gf.box("guard_roof", "cream", 0.0, 0.0, 400.0, 412.0, 250.0, 200.0)
    gf.box("guard_sign", "rose_fab", 108.0, 0.0, 300.0, 356.0, 5.0, 150.0)
    bump("lifeguard chairs")


def tiki_torch(f, lx, ly, z0):
    """A tiki torch: dark base, pale shaft with brass bands, brass cup, flame and glow."""
    f.cyl("torch_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 5.0, 12.0)
    f.cyl("torch_shaft", "cream", lx, ly, z0 + 5.0, z0 + 155.0, 2.6)
    f.cyl("torch_band", "brass", lx, ly, z0 + 150.0, z0 + 157.0, 3.2)
    f.cyl("torch_cup", "brass", lx, ly, z0 + 155.0, z0 + 167.0, 5.0)
    f.ell("torch_flame", "flame", lx, ly, z0 + 185.0, 4.0, 4.0, 18.0)
    f.ell("torch_glow", "glow_warm", lx, ly, z0 + 178.0, 9.0, 9.0, 12.0)
    bump("tiki torches")


def lamp_post(f, lx, ly, h=420.0, light=False):
    """A slim path light: a dark pole on a base plate, a brass head with a glowing underside."""
    f.cyl("lamp_base", "dark_metal", lx, ly, -2.0, 12.0, 16.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, 10.0, h - 40.0, 5.0)
    f.box("lamp_head", "brass", lx, ly, h - 44.0, h - 30.0, 26.0, 26.0)
    f.box("lamp_glow", "glow_warm", lx, ly, h - 46.0, h - 44.0, 22.0, 22.0)
    if light:
        f.light("path_light", lx, ly, h - 60.0, 260.0, 650.0, (255, 210, 160))
    bump("path lamps")


def festoon(f, p0, p1, sag=55.0):
    """One sagging festoon wire between two frame points (lx, ly, z): wire segments and bulbs."""
    w0 = f.world(p0[0], p0[1])
    w1 = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    span = math.hypot(w1[0] - w0[0], w1[1] - w0[1])
    sag = min(sag, span * 0.08)
    n = max(4, int(math.ceil(span / 260.0)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((w0[0] + (w1[0] - w0[0]) * t, w0[1] + (w1[1] - w0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        f.b.box("festoon_wire", "dark_metal", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
                math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
                math.degrees(math.atan2(dz, hl)))
        bump("festoon spans")
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("festoon_holder", "dark_metal", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        f.b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0,
                4.0, 4.0, 5.5)
        bump("festoon bulbs")


def daybed(f, lx, ly, yaw):
    """A sand daybed facing yaw: low frame, mattress pad, bolster and pillows."""
    df = f.sub(lx, ly, yaw)
    df.box("daybed_base", "dark_metal", 0.0, 0.0, 18.0, 40.0, 220.0, 190.0)
    for u in (-95.0, 95.0):
        for v in (-80.0, 80.0):
            df.box("daybed_leg", "dark_metal", u, v, 0.0, 18.0, 6.0, 6.0)
    df.box("daybed_pad", "cream", 0.0, 0.0, 40.0, 56.0, 210.0, 180.0)
    df.boxc("daybed_bolster", "teal_fab", -95.0, 0.0, 66.0, 26.0, 150.0, 20.0)
    for sy in (-50.0, 50.0):
        df.box("daybed_pillow", "white", -60.0, sy, 56.0, 68.0, 36.0, 44.0)
    bump("sand daybeds")


# ------------------------------------------------------------------ beach bar
def build_beach_bar(f, rng, name):
    """The beach bar on the south-west terrace, front facing the basin (north, +ly):
    grey deck, steel canopy posts, stone counter with foot rail, glazed lit back bar with
    bottles, stools on the customer side, a lit name sign on the north valance."""
    b1 = f.sub(-1850.0, -1650.0, 0.0, TERR_Z)
    b1.box("bar_deck", "deck", 0.0, 0.0, 0.0, 4.0, 1540.0, 900.0)
    s = b1.sub(0.0, 0.0, 0.0, 4.0)
    # canopy on four steel posts standing on the deck
    for sx in (-620.0, 620.0):
        for sy in (-340.0, 340.0):
            s.cyl("bar_post", "steel", sx, sy, 0.0, 300.0, 7.0)
            s.cyl("bar_post_foot", "dark_metal", sx, sy, 0.0, 6.0, 18.0)
    s.box("bar_canopy", "cream", 0.0, 0.0, 300.0, 312.0, 1500.0, 860.0)
    s.box("bar_canopy_trim", "teal_fab", 0.0, 0.0, 312.0, 318.0, 1540.0, 900.0)
    s.box("bar_valance_n", "cream", 0.0, 430.0, 252.0, 300.0, 1500.0, 8.0)
    s.box("bar_valance_s", "cream", 0.0, -430.0, 252.0, 300.0, 1500.0, 8.0)
    s.box("bar_valance_glow", "glow_warm", 0.0, 436.0, 248.0, 252.0, 1440.0, 2.0)
    # counter: stone body, pale top with a nosing, brass foot rail on the customer side
    s.box("bar_counter", "stone", 0.0, 180.0, 0.0, 108.0, 1400.0, 70.0)
    for k in range(16):                 # fluted dark fins on the counter's customer face
        s.box("bar_fin", "dark_metal", -660.0 + 88.0 * k, 217.0, 20.0, 100.0, 6.0, 4.0)
    s.box("bar_top", "white", 0.0, 180.0, 108.0, 116.0, 1480.0, 110.0)
    s.rod("bar_footrail", "brass", 0.0, 262.0, 30.0, 1300.0, 4.0, yaw=0.0, pitch=90.0)
    for sx in (-520.0, -170.0, 170.0, 520.0):
        s.rod("bar_rail_post", "brass", sx, 238.0, 30.0, 54.0, 3.0, yaw=0.0, pitch=0.0, roll=90.0)
    # back bar: cabinet, glowing shelves with bottles behind real teal glass
    s.box("back_cabinet", "dark_metal", 0.0, -320.0, 0.0, 210.0, 1300.0, 60.0)
    s.box("back_top", "white", 0.0, -320.0, 210.0, 218.0, 1340.0, 76.0)
    for z in (110.0, 160.0):
        s.box("back_shelf", "dark_metal", 0.0, -304.0, z, z + 5.0, 1240.0, 50.0)
        s.box("back_strip", "glow_warm", 0.0, -282.0, z - 6.0, z - 3.0, 1220.0, 2.0)
        for i in range(11):
            bx = -540.0 + 108.0 * i + rng.uniform(-6.0, 6.0)
            s.cyl("back_bottle", ("sun_fab", "glass_teal", "rose_fab")[(i + int(z)) % 3],
                  bx, -304.0, z + 5.0, z + 35.0, 7.0)
            bump("back bar bottles")
    s.box("back_glass", "glass_teal", 0.0, -274.0, 96.0, 208.0, 1280.0, 3.0)
    for sx in (-620.0, -310.0, 0.0, 310.0, 620.0):
        s.box("back_mullion", "dark_metal", sx, -274.0, 96.0, 208.0, 8.0, 5.0)
    for sx in (-300.0, 0.0, 300.0):    # shakers on the back-bar top
        s.cyl("back_shaker", "steel", sx, -320.0, 218.0, 246.0, 7.0)
    # glasses and a tip jar on the counter top
    for gx, gy in ((-420.0, 150.0), (-140.0, 210.0), (180.0, 150.0), (440.0, 210.0)):
        s.cyl("bar_glass", "glass_teal", gx, gy, 116.0, 132.0, 5.0)
    s.cyl("tip_jar", "glass", 60.0, 180.0, 116.0, 136.0, 6.0)
    # stools on the customer side (north of the counter)
    for i, sx in enumerate((-480.0, -160.0, 160.0, 480.0)):
        stool(s, sx, 330.0, "teal_fab" if i % 2 else "cream")
    s.light("bar_light", 0.0, 0.0, 260.0, 500.0, 1300.0, (255, 214, 170))
    # lit invented name on the north valance, facing the basin
    tag = "bar_" + name[:10].replace(" ", "_").lower()
    s.text(tag, name, 0.0, 442.0, 276.0, 44.0, (255, 226, 180), yaw=90.0)
    bump("beach bars")


# ------------------------------------------------------------------ kayak racks
def kayak_hull(f, lx, ly, zc, yaw, hull_mk):
    """A sit-on-top kayak lying level: tapered hull, recessed dark cockpit inside a raised
    rim, seat with backrest, foot braces, deck bungees and bow/stern toggle handles."""
    bf = f.sub(lx, ly, yaw)
    bf.ell("kayak_hull", hull_mk, -30.0, 0.0, zc, 200.0, 31.0, 20.0)
    bf.ell("kayak_bow", hull_mk, 172.0, 0.0, zc + 3.0, 58.0, 19.0, 13.0)
    bf.ell("kayak_stern", hull_mk, -202.0, 0.0, zc + 2.0, 48.0, 21.0, 12.0)
    bf.ell("kayak_cockpit", "black", -10.0, 0.0, zc + 20.0, 62.0, 18.0, 5.0)
    for sy in (-19.0, 19.0):
        bf.box("kayak_rim", "black", -10.0, sy, zc + 24.0, zc + 27.0, 127.0, 5.0)
    for sx in (-76.0, 56.0):
        bf.box("kayak_rim", "black", sx, 0.0, zc + 24.0, zc + 27.0, 5.0, 43.0)
    bf.box("kayak_seat", "black", -42.0, 0.0, zc + 22.0, zc + 26.0, 42.0, 30.0)
    bf.boxc("kayak_backrest", "black", -64.0, 0.0, zc + 30.0, 5.0, 28.0, 14.0, pitch=-14.0)
    for sy in (-13.0, 13.0):
        bf.box("kayak_foot", "dark_metal", 40.0, sy, zc + 14.0, zc + 20.0, 8.0, 4.0)
    for k in range(3):
        bf.box("kayak_bungee", "rope", 110.0 + 16.0 * k, 0.0, zc + 15.0, zc + 16.5, 2.0, 34.0)
    bf.box("kayak_toggle", "rope", 224.0, 0.0, zc + 3.0, zc + 9.0, 9.0, 10.0)
    bf.box("kayak_toggle", "rope", -244.0, 0.0, zc + 3.0, zc + 9.0, 9.0, 10.0)
    bump("kayaks")


def build_kayak_racks(f, rng):
    """A-frame kayak rack with four kayaks, and a standing paddleboard rack with a paddle
    bin, on the south-east terrace."""
    r = f.sub(1750.0, -1450.0, 0.0, TERR_Z)
    hulls = ("hull_blue", "hull_red", "hull_pearl", "hull_green")
    for ax in (-260.0, 260.0):          # A-frames
        for sgn in (-1.0, 1.0):
            r.box("rack_leg", "dark_metal", ax, sgn * 48.0, 0.0, 196.0, 12.0, 12.0, roll=sgn * 10.0)
            r.box("rack_foot", "dark_metal", ax, sgn * 64.0, 0.0, 3.0, 18.0, 36.0)
        r.box("rack_apex", "dark_metal", ax, 0.0, 190.0, 200.0, 14.0, 140.0)
        r.box("rack_cross", "dark_metal", ax, 0.0, 60.0, 68.0, 12.0, 120.0)
    for rz in (70.0, 150.0):            # long rails the hulls lie across
        for sy in (-22.0, 22.0):
            r.box("rack_rail", "dark_metal", 0.0, sy, rz - 4.0, rz + 4.0, 620.0, 10.0)
            for k in range(4):
                r.box("rack_cradle", "black", -150.0 + 100.0 * k, sy, rz + 4.0, rz + 8.0, 64.0, 12.0)
    for k, hm in enumerate(hulls):
        kayak_hull(r, -150.0 + 100.0 * k, -55.0 if k % 2 == 0 else 55.0,
                   92.0 if k < 2 else 172.0, 90.0 if k % 2 == 0 else -90.0, hm)
    bump("kayak racks")
    # standing paddleboard rack south of the A-frame: five boards tilted back on a rail
    br = f.sub(1750.0, -1980.0, 0.0, TERR_Z)
    boards = ("teal_fab", "cream", "hull_blue", "hull_red", "hull_pearl")
    br.box("boards_base", "dark_metal", 0.0, 0.0, 0.0, 30.0, 620.0, 90.0)
    br.box("boards_back", "dark_metal", 0.0, 42.0, 30.0, 330.0, 620.0, 12.0)
    br.box("boards_back_cap", "steel", 0.0, 42.0, 330.0, 336.0, 620.0, 16.0)
    for k, bm in enumerate(boards):
        bx = -240.0 + 120.0 * k
        bf = br.sub(bx, 8.0)
        bf.box("board", bm, 0.0, 0.0, 30.0, 350.0, 80.0, 11.0, roll=10.0)
        for sx in (-40.0, 40.0):        # pale rail band round the edge
            bf.box("board_rail", "white", sx, 0.0, 32.0, 348.0, 4.0, 13.0, roll=10.0)
        bf.box("board_rail", "white", 0.0, 0.0, 32.0, 36.0, 76.0, 13.0, roll=10.0)
        bf.box("board_rail", "white", 0.0, 0.0, 344.0, 348.0, 76.0, 13.0, roll=10.0)
        bf.box("board_pad", "black", 0.0, -6.5, 200.0, 292.0, 58.0, 2.0, roll=10.0)
        bf.ell("board_nose", bm, 0.0, 0.0, 348.0, 40.0, 5.5, 20.0, roll=10.0)
        bf.ell("board_tail", bm, 0.0, 0.0, 32.0, 40.0, 5.5, 20.0, roll=10.0)
        bf.box("board_fin", "black", 0.0, 10.0, 30.0, 60.0, 3.0, 24.0, roll=10.0)
        bf.box("board_leash", "rope", 0.0, -8.0, 40.0, 44.0, 3.0, 3.0)
        bump("paddleboards")
    # spare-paddle bin at the rack end, paddles leaning with blades down
    br.box("paddle_bin", "dark_metal", 360.0, 0.0, 0.0, 70.0, 70.0, 70.0)
    br.box("paddle_bin_rim", "steel", 360.0, 0.0, 70.0, 74.0, 76.0, 76.0)
    for k in range(3):
        px, py = 348.0 + 12.0 * k, -12.0 + 12.0 * k
        br.rod("paddle_shaft", "steel", px, py, 120.0, 220.0, 2.5, roll=14.0)
        br.box("paddle_blade", "cream", px, py - 34.0, 42.0, 78.0, 46.0, 4.0, roll=14.0)
        br.box("paddle_grip", "black", px, py + 30.0, 222.0, 234.0, 16.0, 4.0, roll=14.0)
        bump("paddles")
    bump("board racks")


# ------------------------------------------------------------------ dressing
def entry_sign(f, name, sub):
    """The cove entrance sign by the south steps: stone pillars, a panel and lit
    invented-name text on both faces. Faces south (-y) toward the approach."""
    for sx in (-360.0, 360.0):
        f.box("sign_pillar", "stone", sx, -1740.0, -2.0, 300.0, 60.0, 60.0)
        f.box("sign_pillar_cap", "white", sx, -1740.0, 300.0, 312.0, 76.0, 76.0)
    f.box("sign_panel", "dark_metal", 0.0, -1740.0, 200.0, 310.0, 780.0, 14.0)
    f.box("sign_panel_face", "stone_light", 0.0, -1748.0, 206.0, 304.0, 752.0, 2.0)
    tag = "entry_" + name[:10].replace(" ", "_").lower()
    f.text(tag, name, 0.0, -1756.0, 268.0, 46.0, (255, 236, 200), yaw=-90.0)
    f.text(tag + "_sub", sub, 0.0, -1756.0, 224.0, 24.0, (255, 226, 180), yaw=-90.0)
    f.text(tag + "_b", name, 0.0, -1724.0, 268.0, 46.0, (255, 236, 200), yaw=90.0)
    f.light("sign_light", 0.0, -1800.0, 250.0, 300.0, 800.0)
    bump("entry signs")


def build_fire_lounge(f, rng, lx, ly):
    """A fire-pit lounge: stone ring, bowl and flames, three sofas facing the fire."""
    lf = f.sub(lx, ly, 0.0)
    for k in range(10):
        a = math.radians(k * 36.0)
        lf.box("fire_stone", "stone", 88.0 * math.cos(a), 88.0 * math.sin(a), 0.0, 30.0,
               26.0, 44.0, yaw=math.degrees(a) + 90.0)
    lf.cyl("fire_bowl", "black", 0.0, 0.0, 0.0, 36.0, 52.0)
    lf.cyl("fire_coal", "black", 0.0, 0.0, 36.0, 42.0, 44.0)
    lf.cone("fire_flame", "flame", 0.0, 0.0, 60.0, 118.0, 17.0)
    lf.cone("fire_flame", "bulb_amber", 6.0, -4.0, 59.0, 99.0, 10.0)
    lf.light("fire_light", 0.0, 0.0, 150.0, 500.0, 850.0, (255, 170, 90))
    # sofas face the fire: west sofa faces east, east sofa west, south sofa north
    for (sx, sy, syaw) in ((-200.0, 0.0, 0.0), (200.0, 0.0, 180.0), (0.0, -200.0, 90.0)):
        sf = lf.sub(sx, sy, syaw)
        sf.box("sofa_base", "dark_metal", 0.0, 0.0, 18.0, 40.0, 90.0, 200.0)
        sf.box("sofa_seat", "cream", 0.0, 0.0, 40.0, 56.0, 84.0, 190.0)
        sf.box("sofa_back", "cream", -48.0, 0.0, 40.0, 100.0, 20.0, 200.0)
    bump("fire-pit lounges")


def build_dressing(f, rng, name, sub):
    """Palms, beds, loungers, lifeguard, fire lounge, daybeds, torches, lamps, festoon
    court and the entry sign. Terrace pieces stand on the terrace frame (top +6)."""
    tf = f.sub(0.0, 0.0, 0.0, TERR_Z)
    for (lx, ly, z0) in ((-2850.0, -1950.0, TERR_Z), (2850.0, -1950.0, TERR_Z),
                         (-2850.0, 300.0, SAND_Z), (3050.0, 900.0, SAND_Z)):
        palm(f, rng, lx + rng.uniform(-40.0, 40.0), ly + rng.uniform(-40.0, 40.0), z0,
             rng.uniform(580.0, 720.0))
    planter_bed(tf, rng, -700.0, -2080.0, 700.0, 130.0)
    planter_bed(tf, rng, 700.0, -2080.0, 700.0, 130.0)
    lounger(tf, 500.0, -1600.0, 90.0)
    lounger(tf, 950.0, -1600.0, 90.0)
    umbrella(tf, 725.0, -1600.0, "cream")
    lifeguard_chair(tf, 1350.0, -1300.0, 90.0)
    build_fire_lounge(tf, rng, -800.0, -1350.0)
    daybed(f, -2820.0, -1050.0, 90.0)
    daybed(tf, 2700.0, -1500.0, 90.0)
    for (lx, ly) in ((-1400.0, -1150.0), (1400.0, -1150.0), (-2300.0, -900.0), (2300.0, -900.0)):
        tiki_torch(f, lx, ly, SAND_Z)
    lamp_post(tf, -2900.0, -1200.0, light=True)
    lamp_post(tf, 2900.0, -1200.0, light=False)
    # festoon court over the terrace centre: four poles (the south pair on the terrace,
    # the north pair on the sand just past its edge), wires with bulbs between the tops
    tops = []
    for lx, ly in ((-1150.0, -2150.0), (1150.0, -2000.0)):
        tf.cyl("festoon_pole", "dark_metal", lx, ly, 0.0, 330.0, 5.0)
        tf.boxc("festoon_cap", "bulb_warm", lx, ly, 334.0, 10.0, 10.0, 8.0)
        tops.append((lx, ly, TERR_Z + 330.0))
    for lx, ly in ((1150.0, -1150.0), (-1150.0, -1150.0)):
        f.cyl("festoon_pole", "dark_metal", lx, ly, SAND_Z, SAND_Z + 330.0, 5.0)
        f.boxc("festoon_cap", "bulb_warm", lx, ly, SAND_Z + 334.0, 10.0, 10.0, 8.0)
        tops.append((lx, ly, SAND_Z + 330.0))
    for a, c in zip(tops, tops[1:] + tops[:1]):
        festoon(f, a, c)
    entry_sign(tf, name, sub)
    bump("dressing")


# ------------------------------------------------------------------ run
def build_site(master, clear, cx, cy, name, sub, seed):
    """Queue one cove site centred at (cx, cy) into master. Returns (True, deckz) or
    (False, reason). The spot is re-traced here: nothing stands on a guessed height."""
    tmp = Batch()
    rng = random.Random(seed)
    f = Frame(tmp, cx, cy, 0.0, 0.0)
    glo, ghi = None, None
    for (x, y) in site_samples(cx, cy):
        z = clear.ground(x, y)
        if z is None:
            return False, "ground vanished at (%.0f, %.0f)" % (x, y)
        glo = z if glo is None else min(glo, z)
        ghi = z if ghi is None else max(ghi, z)
    deckz = build_plinth(f, SITE_W, SITE_D, glo, ghi)
    f.oz = deckz
    build_surfaces(f)
    build_basin(f, rng)
    build_rock_arms(f, rng)
    build_beach_bar(f, rng, name)
    build_kayak_racks(f, rng)
    build_dressing(f, rng, name, sub)
    master.merge(tmp)
    return True, deckz


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_real_meshes()          # real kit meshes (each with its built fallback)
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None or unreal.load_asset(CONE) is None:
        raise RuntimeError("engine basic shapes did not load")
    # destroy only this job's own actors, after every asset has loaded
    doomed = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in doomed:
        ea.destroy_actor(a)
    log("removed %d old %s actors" % (len(doomed), P))
    # allow_water: the north shore sits inside city_clear's coarse WATER plan rectangles
    # (east candidates past x 6500), yet the site itself is dry traced shore - the dry
    # sampling and the north water probe in check_candidate keep every piece on land
    # (the par_kayak_launches / beach_north_pad precedent).
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    master = Batch()
    made = 0
    found_aabbs = []
    tally = {}
    ys = []
    y = SCAN_Y[0]
    while y <= SCAN_Y[1] + 1.0:
        ys.append(y)
        y += SCAN_STEP
    xs = []
    x = SCAN_X[0]
    while x <= SCAN_X[1] + 1.0:
        xs.append(x)
        x += SCAN_STEP
    for cy in ys:
        if made >= MAX_SITES:
            break
        for cx in xs:
            if made >= MAX_SITES:
                break
            aabb = rect_bounds(cx, cy, SITE_W, SITE_D)
            grown = (aabb[0] - 300.0, aabb[1] + 300.0, aabb[2] - 300.0, aabb[3] + 300.0)
            if any(rects_overlap(grown, fa) for fa in found_aabbs):
                continue
            ok = check_candidate(clear, cx, cy)
            if ok[0] is not True:
                cat = "".join(ch for ch in ok[1] if not ch.isdigit()).strip()
                tally[cat] = tally.get(cat, 0) + 1
                continue
            _, glo, ghi, dist = ok
            deckz = ghi + 31.0
            if not clear.is_clear(aabb[0] - 150.0, aabb[1] + 150.0, aabb[2] - 150.0, aabb[3] + 150.0,
                                  glo - 150.0, deckz + 900.0, margin=50.0,
                                  what="glow cove site at (%.0f, %.0f)" % (cx, cy)):
                tally["blocked by Clearance"] = tally.get("blocked by Clearance", 0) + 1
                continue
            snap = master.snapshot()
            done, info = build_site(master, clear, cx, cy, NAMES[made % len(NAMES)],
                                    SUBS[made % len(SUBS)], 779000 + made * 977)
            if done is not True:
                master.rollback(snap)
                log("cove at (%.0f, %.0f): %s (site discarded)" % (cx, cy, info))
                tally["builder failed"] = tally.get("builder failed", 0) + 1
                continue
            if not clear.claim(aabb[0] - 150.0, aabb[1] + 150.0, aabb[2] - 150.0, aabb[3] + 150.0,
                               glo - 150.0, info + 900.0):
                master.rollback(snap)
                log("cove at (%.0f, %.0f): claim failed after build, rolled back" % (cx, cy))
                continue
            found_aabbs.append(grown)
            made += 1
            log("glow cove %d (%s) at (%.0f, %.0f), deck z %.0f, ground %.0f..%.0f, "
                "bay water probed %.0f cm north"
                % (made, NAMES[(made - 1) % len(NAMES)], cx, cy, info, glo, ghi, dist))
    master.flush()
    log("glow coves built: %d; instances: %s" % (made, COUNT))
    for k in sorted(COUNT):
        log("  %s: %s" % (k, COUNT[k]))
    if tally:
        log("skip reasons (candidates refused before Clearance):")
        for k in sorted(tally, key=lambda kk: -tally[kk]):
            log("  %s: %d" % (k, tally[k]))


LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt" if "__file__" in globals() \
    else "par_bioluminescent_bay.txt"

try:
    run()
except Exception:
    LOG.append(traceback.format_exc())
    print(traceback.format_exc())

try:
    with open(LOG_PATH, "w") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception as e:  # noqa: BLE001
    print("could not write log: %s" % e)
