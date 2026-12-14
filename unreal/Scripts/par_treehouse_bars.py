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

Photoreal pass (job 673 `pass_par_treehouse_bars`, same prefix pthx_, same folder, this
script edited in place; a different AI family from its author). The pass rule (SWARM.md,
"Detail and props (94-111)"): real meshes instead of engine cubes, real thickness and
materials, lit glass, no browns, no people; keep what it places where it places it unless
something is plainly wrong, and log any move.

What the pass changed (every move is logged in the run log):
- Real kit meshes where the kit has one, each loaded before anything is destroyed and
  falling back to the built piece when missing: patio benches on the ParkX slat seat/back
  and chamfered bar; bar and bistro stools on SM_f9_stool_back; bar bottles and glasses on
  the CEO bottle/glass meshes; the daybed pot on SM_Lifex_RoundPlanter; and the tree crown
  on SM_Lifex_LeafA/B leaf-card clusters sized from their own bounds.
- Plainly wrong geometry fixed: the cabin's gable roof slabs crossed each other at the
  ridge and its eave boards floated a metre and a half above the eaves (the slabs now run
  ridge to eave and the gable infill is a stepped triangle); the cabin floor covered the
  tree (it is a ring round the trunk now); the spiral stair was wound half a turn off, so
  its top tread stood away from the deck instead of butting it; the stair handrail sloped
  against its posts and used rope (it is a steel rail on the right slope); the patio bench
  legs stood outside the seat in depth; the bridge bearers tilted the wrong way when the
  decks differ; the entry-sign face sat inside its board and its text was brown; the
  path-lamp glow was a 2 cm sliver under the brass head.
- Look: the tree crown now clears the cabin roof (it started inside it), the deck collar
  no longer runs through the deck planks, railings get intermediate posts, the cabin gets a
  warm lit band behind its glass, the bar shelves stand on the back wall instead of
  floating, and cluster spacing is wider than a cluster so two candidate spots cannot
  overlap. Timber stays the structure (this is a timber treehouse); every soft furnishing,
  trim and sign uses the non-brown palette.

Safety: the only actors ever destroyed are pthx_* from a previous run of this
script (destroyed after every material has loaded, so a missing asset leaves the
old build intact). Nothing existing is moved, hidden, re-materialled or deleted;
nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_treehouse_bars.py"
Log: pass_par_treehouse_bars.txt next to this script (the pass edits the script under
its pass job name). Safe to re-run (destroys only pthx_* first).
Model: Muse Spark 1.3 Contributor (job 634); photoreal pass SubQ Savant 1.4 Free (job 673)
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

# Real kit meshes for the photoreal pass (optional: a missing one is logged once and the built
# piece is used instead). Bounds are read when one loads, never guessed.
REAL = {
    "leaf_a": LX + "SM_Lifex_LeafA",            # crossed leaf-card cluster, ~100 cm, centred
    "leaf_b": LX + "SM_Lifex_LeafB",
    "trunk": LX + "SM_Lifex_Trunk",             # 100 tall, r 50 at the foot tapering to 40, centred
    "bench_seat": PB + "SM_ParkX_SlatSeat",     # 180 long (own y), 9 deep, 4 thick, centred
    "bench_back": PB + "SM_ParkX_SlatBack",     # 180 x 3 x 8, centred
    "bench_bar": PB + "SM_ParkX_Bar",           # 100 cm chamfered bar, centred
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",   # faces +x, pivot at the floor
    "round_planter": LX + "SM_Lifex_RoundPlanter",              # foot z 0, rim top z 50, r 61
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
MESH = {}          # mesh key -> loaded StaticMesh
MESH_BOX = {}      # mesh key -> its bounding box at scale 1
BOTTLE_KEYS = ("bottle_wine", "bottle_gin")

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
OPEN = 172.0             # square deck opening round the trunk (cm): the collar's outer edge
COLLAR_IN = 52.0         # collar's inner edge, clear of the bark at deck height
FLOOR_GAP = 90.0         # cabin floor/ceiling ring round the trunk: 4 cm outside the collar
SPAN = 1500.0            # house-centre spacing along a cluster (cm)
# Clearance footprint of one cluster, in the cluster's own frame (lx forward).
# Asymmetric on purpose: the patio and its entry sign reach ~2.8 km one way
# (-x) while the deck and crown reach ~1.8 km the other, so a centred box
# would leave the patio outside the claimed (and checked) site.
SITE_X0, SITE_X1 = -3000.0, 1800.0
SITE_Y0, SITE_Y1 = -1300.0, 1300.0
SITE_H = 2100.0          # build height claimed over the ground (crown tops it)
WATER_Z = -3750.0        # bay water surface: traces at/above this are water, not lawn
MAX_RANGE = 120.0        # allowed ground variation under one cluster
GRID = 250.0             # ground-scan pitch
PARK_X = (-2600.0, 5000.0)
PARK_Y = (-11800.0, -4500.0)
SPACING = max(SITE_X1 - SITE_X0, SITE_Y1 - SITE_Y0) + 300.0   # minimum between cluster centres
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


def load_meshes():
    """The optional real kit meshes, loaded before anything is destroyed (a missing one is
    logged and the built piece stands in). Bounds are read here, never guessed."""
    for key, path in REAL.items():
        if not eal.does_asset_exist(path):
            log(f"  pass mesh {key} missing ({path}): the built piece is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"  pass mesh {key} did not load ({path}): the built piece is used")
            continue
        MESH[key] = sm
        try:
            MESH_BOX[key] = sm.get_bounding_box()
        except Exception as e:  # noqa: BLE001
            log(f"  mesh {key}: bounds not read ({e}); the built piece is used")
    log(f"pass meshes: {len(MESH)} of {len(REAL)} loaded, bounds read for {len(MESH_BOX)}")


def mesh_size(key):
    """(sx, sy, sz) of a loaded kit mesh at scale 1, or None."""
    bb = MESH_BOX.get(key)
    if bb is None:
        return None
    return (bb.max.x - bb.min.x, bb.max.y - bb.min.y, bb.max.z - bb.min.z)


# ---------------------------------------------------------------- transforms and instancing

def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def mesh_tag(mesh):
    """A short name for ISM labels: a real mesh object or a mesh path string."""
    if isinstance(mesh, str):
        return mesh.rsplit("/", 1)[-1]
    return mesh.get_name()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM). mat None keeps the
    mesh's own material slots (the real kit meshes)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    # Map Check: flag ISM use on every material the component carries (kit meshes keep their own)
    for used in list(comp.get_materials()) + ([mat] if mat is not None else []):
        base = used.get_base_material() if used is not None and hasattr(used, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, mk, x, y, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (`key` in REAL). False when it is not loaded."""
        sm = MESH.get(key)
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if sm is None or min(sx, sy, sz) <= 0.0:
            return False
        self._put(label, sm, mk, xform(x, y, zc, yaw, pitch, roll, sx, sy, sz))
        return True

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
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], mesh_tag(kv[0][1]), kv[0][2] or "")):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{mk or 'kit'}_{mesh_tag(mesh)}", mesh, None if mk is None else M[mk], ts, shadow)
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

    def mesh(self, label, key, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        return self.b.mesh(label, key, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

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
def leaf_mass(f, label, mk, lx, ly, z, rx, ry, rz, yaw=0.0, key="leaf_a"):
    """A mass of foliage: the real leaf-card cluster scaled to the ellipsoid it replaces (its
    bounds read at load), over a smaller matte core; the plain ellipsoid when it is missing.
    Same centre and size either way."""
    size = mesh_size(key)
    if size is not None and min(size) > 1.0:
        bb = MESH_BOX[key]
        cen = ((bb.max.x + bb.min.x) / 2.0, (bb.max.y + bb.min.y) / 2.0, (bb.max.z + bb.min.z) / 2.0)
        sx, sy, sz = 2.0 * rx / size[0], 2.0 * ry / size[1], 2.0 * rz / size[2]
        r = math.radians(yaw)
        ox, oy = cen[0] * sx, cen[1] * sy
        if f.mesh(label, key, None, lx - (math.cos(r) * ox - math.sin(r) * oy),
                  ly - (math.sin(r) * ox + math.cos(r) * oy), z - cen[2] * sz,
                  yaw, sx=sx, sy=sy, sz=sz):
            f.ell(label + "_core", mk, lx, ly, z, rx * 0.52, ry * 0.52, rz * 0.52, yaw)
            return
    f.ell(label, mk, lx, ly, z, rx, ry, rz, yaw)


def put_on_floor(f, label, key, lx, ly, z0, yaw=0.0, height=None):
    """A real kit mesh standing on z0: scaled to `height` (its own height when None) and
    dropped so its lowest point is exactly on z0. False when the mesh or its bounds is missing."""
    size = mesh_size(key)
    if size is None or size[2] < 1.0:
        return False
    s = (height / size[2]) if height else 1.0
    return f.mesh(label, key, None, lx, ly, z0 - MESH_BOX[key].min.z * s, yaw, sx=s)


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
    segs = 24
    lean = rng.uniform(-1.2, 1.2)   # the trunk stays inside its openings (90 cm ring)
    lean_a = rng.uniform(0.0, 360.0)
    dx_step, dy_step = rel(0.0, 0.0, lean_a, math.sin(math.radians(lean)) * 90.0, 0.0)
    x, y = 0.0, 0.0
    f.cone(f"{tag}flare", "bark", 0.0, 0.0, -30.0, 90.0, TRUNK_R + 35.0)
    f.cyl(f"{tag}mulch", "mulch", 0.0, 0.0, -4.0, 6.0, TRUNK_R + 130.0)
    f.cyl(f"{tag}kerb", "stone", 0.0, 0.0, -6.0, 4.0, TRUNK_R + 150.0)
    if "trunk" in MESH:
        # the real trunk mesh tapers 50 -> 40 over its 100 cm, so stacked segments
        # with each next radius 0.8 of the last make one continuous tapered trunk
        nseg = 5
        seg_h = (top + 30.0) / nseg
        dsx, dsy = dx_step * segs / nseg, dy_step * segs / nseg
        r = TRUNK_R + 8.0
        for k in range(nseg):
            z0 = -30.0 + seg_h * k
            f.mesh(f"{tag}trunk", "trunk", None, x + dsx / 2.0, y + dsy / 2.0, z0 + seg_h / 2.0,
                   yaw=lean_a, sx=r / 50.0, sy=r / 50.0, sz=seg_h / 100.0)
            x, y = x + dsx, y + dsy
            r *= 0.8
        bump("trunk meshes", nseg)
    else:
        for k in range(segs):
            z0 = -30.0 + (top + 30.0) * k / segs
            z1 = -30.0 + (top + 30.0) * (k + 1) / segs
            r = TRUNK_R + 8.0 - (TRUNK_R - 22.0) * k / segs
            f.cyl(f"{tag}trunk", "bark", x + dx_step / 2.0, y + dy_step / 2.0, z0, z1, r)
            x, y = x + dx_step, y + dy_step
        bump("trunk rings", segs)
    bump("feature trees")
    # limbs above the roof (the cabin ridge is ~490 over the deck): five radiating
    # limbs with a sub-limb each, then leaf clumps in two greens over them
    crown_z = deck_rel + 600.0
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
    # leaf clumps: overlapping masses in two greens, none coplanar with another
    for k in range(9):
        a = k * 40.0 + rng.uniform(-12.0, 12.0)
        rr = rng.uniform(260.0, 520.0)
        lx = x + math.cos(math.radians(a)) * rr
        ly = y + math.sin(math.radians(a)) * rr
        lz = crown_z + rng.uniform(100.0, 400.0)
        mk = "leaf" if k % 2 == 0 else "leaf_b"
        leaf_mass(f, f"{tag}crown", mk, lx, ly, lz, rng.uniform(150.0, 230.0),
                  rng.uniform(140.0, 200.0), rng.uniform(110.0, 170.0), rng.uniform(0.0, 180.0),
                  key="leaf_a" if k % 2 == 0 else "leaf_b")
    bump("leaf clumps", 9)


# ---------------------------------------------------------------- deck + house
def build_deck(b, tag, f, drop):
    """Plank deck (f stands at deck top; drop is the deck height over the local
    ground) with a framed opening round the trunk, rim joists, posts with braces
    down to foot plates standing on the ground, and a railing."""
    hw, hd, op = DECK_W / 2.0, DECK_D / 2.0, OPEN / 2.0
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
                           (hw - 8.0, 0.0, 16.0, DECK_D - 32.0), (-(hw - 8.0), 0.0, 16.0, DECK_D - 32.0),
                           (0.0, op, op * 2.0, 12.0), (0.0, -op, op * 2.0, 12.0),
                           (op, 0.0, 12.0, op * 2.0 - 12.0), (-op, 0.0, 12.0, op * 2.0 - 12.0)):
        f.box(f"{tag}joist", "timber", lx, ly, -38.0, -15.0, sx, sy)
    # timber collar closing the deck opening round the trunk (top proud of the
    # planks, so no two tops share a face; a small shadow gap to the bark). Its
    # outer edge is the opening the planks butt, so it never runs through them.
    co, ci = op, COLLAR_IN
    cm, cw = (co + ci) / 2.0, co - ci
    for lx, ly, sx, sy in ((0.0, cm, 2.0 * co, cw), (0.0, -cm, 2.0 * co, cw),
                           (cm, 0.0, cw, 2.0 * ci), (-cm, 0.0, cw, 2.0 * ci)):
        f.box(f"{tag}collar", "timber", lx, ly, -14.0, 6.0, sx, sy)
    for lx, ly, sx, sy in ((0.0, hd + 2.0, DECK_W + 8.0, 6.0), (0.0, -(hd + 2.0), DECK_W + 8.0, 6.0),
                           (hw + 2.0, 0.0, 6.0, DECK_D - 8.0), (-(hw + 2.0), 0.0, 6.0, DECK_D - 8.0)):
        f.box(f"{tag}fascia", "timber", lx, ly, -40.0, -8.0, sx, sy)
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
            npst = max(1, int(math.ceil(slen / 150.0)))   # a post every 1.5 m at most
            for k in range(npst + 1):
                e = mid - slen / 2.0 + slen * k / npst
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
    # a ceiling the pendants hang from (edges stop short of the walls: shadow
    # gap). Both are rings round the trunk: the tree grows through the cabin.
    o = FLOOR_GAP
    for z0, z1, mk, sw, sd in ((0.0, 6.0, "deck", HOUSE_W - 30.0, HOUSE_D - 30.0),
                               (300.0, 308.0, "timber", HOUSE_W - 60.0, HOUSE_D - 60.0)):
        hx, hy = sw / 2.0, sd / 2.0
        for lx, ly, sx, sy in ((0.0, (o + hy) / 2.0, sw, hy - o), (0.0, -(o + hy) / 2.0, sw, hy - o),
                               ((o + hx) / 2.0, 0.0, hx - o, 2.0 * o), (-(o + hx) / 2.0, 0.0, hx - o, 2.0 * o)):
            f.box(f"{tag}floor" if z0 == 0.0 else f"{tag}ceiling", mk, lx, ly, z0, z1, sx, sy)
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
    # a warm band behind the glass on the three open faces (the lit rooms seen
    # through the glazing). The -ly wall is the bar's shelf wall, lit by its
    # shelf strips instead.
    for lx, ly, sx, sy in ((0.0, hd - 16.0, HOUSE_W - 80.0, 2.0),
                           (hw - 16.0, 0.0, 2.0, HOUSE_D - 80.0), (-(hw - 16.0), 0.0, 2.0, HOUSE_D - 80.0)):
        f.box(f"{tag}glow_band", "warm", lx, ly, 18.0 + sill + 12.0, 18.0 + head - 8.0, sx, sy)
    # warm cove strips round the cabin floor (the night glow inside,NS/EW runs
    # stop short of each other, so no two lit faces share one plane)
    for lx, ly, sx, sy in ((0.0, -178.0, 360.0, 6.0), (0.0, 178.0, 360.0, 6.0),
                           (-214.0, 0.0, 6.0, 350.0), (214.0, 0.0, 6.0, 350.0)):
        f.box(f"{tag}cove", "warm", lx, ly, 8.0, 14.0, sx, sy)
    # black sill trim under the glass band (hides the glass/wall seam), the E/W
    # runs kept short of the N/S runs so no two boxes share a face
    for lx, ly, sx, sy in ((0.0, hd - 6.0, HOUSE_W - 40.0, 14.0), (0.0, -(hd - 6.0), HOUSE_W - 40.0, 14.0),
                           (hw - 6.0, 0.0, 14.0, HOUSE_D - 16.0), (-(hw - 6.0), 0.0, 14.0, HOUSE_D - 16.0)):
        f.box(f"{tag}sill", "black", lx, ly, 18.0 + sill - 2.0, 18.0 + sill + 2.0, sx, sy)
    # mullions over the glass on all four faces
    for i in range(-2, 3):
        f.box(f"{tag}mullion", "black", i * 100.0, hd - 6.0, 18.0 + sill, 18.0 + head - 2.0, 6.0, 6.0)
        f.box(f"{tag}mullion", "black", i * 100.0, -(hd - 6.0), 18.0 + sill, 18.0 + head - 2.0, 6.0, 6.0)
    for i in range(-1, 2):
        f.box(f"{tag}mullion", "black", hw - 6.0, i * 130.0, 18.0 + sill, 18.0 + head - 2.0, 6.0, 6.0)
        f.box(f"{tag}mullion", "black", -(hw - 6.0), i * 130.0, 18.0 + sill, 18.0 + head - 2.0, 6.0, 6.0)
    # door on the +lx face (bridge side): a real frame round an open doorway,
    # leaf ajar, step
    for py in (-55.0, 55.0):
        f.box(f"{tag}doorjamb", "black", hw - 6.0, py, 18.0, 18.0 + 220.0, 10.0, 10.0)
    f.box(f"{tag}doorhead", "black", hw - 6.0, 0.0, 18.0 + 220.0, 18.0 + 230.0, 10.0, 120.0)
    f.box(f"{tag}doorleaf", "timber", hw + 35.0, -12.0, 18.0, 18.0 + 220.0, 6.0, 105.0, yaw=-35.0)
    f.box(f"{tag}doorstep", "stone", hw + 40.0, 0.0, -6.0, 2.0, 130.0, 150.0)
    # pitched roof: two seamed slabs running ridge (ly 0) to eave (ly +-(hd+30)),
    # so they meet at the ridge instead of crossing each other, with a square
    # opening round the trunk, plus the ridge roll, stepped gable infills and
    # eave boards under the slab edges
    slope = math.degrees(math.atan2(ROOF_RISE, hd))
    tan_s, cos_s = math.tan(math.radians(slope)), math.cos(math.radians(slope))
    ridge_z = 18.0 + HOUSE_H + ROOF_RISE
    y_e = hd + 30.0
    z_e = ridge_z - y_e * tan_s
    half_x = HOUSE_W / 2.0 + 40.0
    hole = FLOOR_GAP          # the trunk opening, the same ring as the floor and ceiling

    def roof_piece(label, mk, x0, x1, y0, y1, thick, lift):
        """One sloped roof piece from y0 to y1 on one side of the ridge, x0..x1 wide."""
        if abs(y1 - y0) < 1.0 or abs(x1 - x0) < 1.0:
            return
        yc = (y0 + y1) / 2.0
        f.boxc(label, mk, (x0 + x1) / 2.0, yc, ridge_z - abs(yc) * tan_s + lift * cos_s,
               abs(x1 - x0), abs(y1 - y0) / cos_s, thick, roll=(slope if yc > 0.0 else -slope))

    for s in (-1.0, 1.0):
        roof_piece(f"{tag}roof", "roof", -half_x, -hole, 0.0, s * y_e, 10.0, 0.0)
        roof_piece(f"{tag}roof", "roof", hole, half_x, 0.0, s * y_e, 10.0, 0.0)
        roof_piece(f"{tag}roof", "roof", -hole, hole, s * hole, s * y_e, 10.0, 0.0)
        for sx in (-half_x + 40.0, -half_x / 2.0, half_x / 2.0, half_x - 40.0):
            roof_piece(f"{tag}seam", "black", sx - 3.0, sx + 3.0, 0.0, s * y_e, 4.0, 7.0)
        f.box(f"{tag}eave", "timber", 0.0, s * (y_e + 2.0), z_e - 12.0, z_e + 2.0, HOUSE_W + 90.0, 10.0)
    for sx0, sx1 in ((-half_x - 45.0, -hole), (hole, half_x + 45.0)):
        f.rod(f"{tag}ridge", "timber", (sx0 + sx1) / 2.0, 0.0, ridge_z + 8.0, sx1 - sx0, 9.0, pitch=90.0)
    # gable infill: a stepped triangle that stays inside the roof planes
    steps = 10
    for sx in (-1.0, 1.0):
        for k in range(steps):
            z0 = 18.0 + HOUSE_H + ROOF_RISE * k / steps
            z1 = 18.0 + HOUSE_H + ROOF_RISE * (k + 1) / steps
            half = max(2.0, (ridge_z - z1) / tan_s - 6.0)
            f.box(f"{tag}gable", "timber", sx * (hw - 6.0), 0.0, z0, z1 + 0.5, 8.0, 2.0 * half)
    # porch light + hanging sign by the door
    f.rod(f"{tag}signarm", "black", hw + 30.0, -110.0, 253.0, 60.0, 3.0, pitch=90.0)
    f.box(f"{tag}sign", "black", hw + 60.0, -110.0, 196.0, 250.0, 4.0, 120.0)
    f.text(f"{tag}signtext", bar_name, hw + 64.0, -110.0, 223.0, 13.0, (255, 226, 180), yaw=0.0)
    lantern_globe_below(b, f, hw + 60.0, 110.0, 262.0)
    # a bar in every house (the row's word): the counter, stools, bottle
    # shelves and pendants; the second house also gets a daybed corner
    build_bar_counter(f, tag, rng)
    if daybed:
        build_daybed(f, tag, rng)
    f.light(f"{tag}bar_light", 0.0, -140.0, 260.0, 520.0, 1300.0)
    bump("treehouses")


def lantern_globe_below(b, f, lx, ly, z):
    """A wall-bracket lantern: the arm reaches back to lx - 60, the wire hangs from it."""
    f.box("lant_arm", "black", lx - 30.0, ly, z + 16.0, z + 20.0, 60.0, 2.0)
    x, y = f.world(lx, ly)
    b.cyl("lant_wire", "rope", x, y, f.oz + z + 8.0, 16.0, 0.8)
    b.ell("lant_globe", "bulb", x, y, f.oz + z - 4.0, 6.0, 6.0, 8.0)
    bump("lanterns")


def build_bar_counter(f, tag, rng):
    """Bar counter along the -ly wall: stone-front counter with a black kick, timber
    top with an LED reveal, brass foot rail, real stools, bottle shelves on the wall
    with a glow strip, pendants, cocktails."""
    hd = HOUSE_D / 2.0
    cx, top = 0.0, 100.0
    cy = -(hd - 6.0 - 30.0)          # 60 deep, back against the wall's inner face
    f.box(f"{tag}ctr_base", "stone", cx, cy, 6.0, top - 11.0, 380.0, 60.0)   # top under the sill trim
    f.box(f"{tag}ctr_kick", "black", cx, cy - 3.0, 0.0, 5.5, 380.0, 54.0)
    f.box(f"{tag}ctr_top", "deck", cx, cy + 5.0, top - 10.0, top, 400.0, 70.0)
    f.box(f"{tag}ctr_led", "warm", cx, cy + 34.0, top - 14.0, top - 11.0, 360.0, 3.0)
    f.rod(f"{tag}ctr_rail", "brass", cx, cy + 52.0, 26.0, 360.0, 3.0, pitch=90.0)
    for sx in (-120.0, 0.0, 120.0):
        if not put_on_floor(f, f"{tag}stool", "stool", cx + sx, cy + 82.0, 0.0, yaw=-90.0, height=74.0):
            f.cyl(f"{tag}stool", "sage", cx + sx, cy + 82.0, 37.0, 70.0, 20.0)
            f.cyl(f"{tag}sstem", "black", cx + sx, cy + 82.0, 0.0, 37.0, 3.0)
    wall = -(hd - 6.0)
    for sz in (150.0, 195.0):
        f.box(f"{tag}shelf", "timber", cx, wall + 12.0, sz, sz + 4.0, 360.0, 24.0)
        f.box(f"{tag}shelf_glow", "warm", cx, wall + 24.0, sz - 4.0, sz - 1.0, 340.0, 2.0)
        i, xx = 0, cx - 160.0
        while xx <= cx + 160.0:
            if i % 3 == 2:
                if not put_on_floor(f, f"{tag}glassware", "glass_wine", xx, wall + 12.0, sz + 4.0,
                                    height=12.0):
                    f.cyl(f"{tag}glassware", "glass", xx, wall + 12.0, sz + 4.0, sz + 16.0, 3.5)
            else:
                key = BOTTLE_KEYS[i % 2]
                if not put_on_floor(f, f"{tag}bottle", key, xx, wall + 12.0, sz + 4.0, height=27.0):
                    f.cyl(f"{tag}bottle", "bottle", xx, wall + 12.0, sz + 4.0, sz + 26.0, 3.4)
                    f.cyl(f"{tag}neck", "bottle", xx, wall + 12.0, sz + 26.0, sz + 33.0, 1.3)
            xx += 40.0
            i += 1
    for sx in (-100.0, 100.0):
        f.cyl(f"{tag}pend_wire", "rope", cx + sx, cy + 40.0, 250.0, 304.0, 0.8)
        f.ell(f"{tag}pend", "bulb", cx + sx, cy + 40.0, 242.0, 5.0, 5.0, 7.0)
    for sx, sy in ((-140.0, 20.0), (140.0, 20.0)):
        if not put_on_floor(f, f"{tag}cocktail", "glass_rocks", cx + sx, cy + sy, top, height=10.0):
            f.cyl(f"{tag}cocktail", "glass", cx + sx, cy + sy, top, top + 10.0, 4.0)
            f.cyl(f"{tag}drink", "amber", cx + sx, cy + sy, top + 2.0, top + 5.0, 3.2)
    bump("bars")


def build_daybed(f, tag, rng):
    """A daybed corner in the bar house's quiet half: rug, daybed with pillows,
    a low table with a book and a cup, a shelf with books, a potted plant. It
    stands along the E wall, clear of the trunk ring round the tree."""
    f.box(f"{tag}rug", "sage", 170.0, 80.0, 6.5, 9.5, 140.0, 180.0)
    for sy in (40.0, 120.0):
        f.box(f"{tag}daybase", "timber", 175.0, sy, 6.5, 46.0, 80.0, 90.0)
    f.box(f"{tag}daymat", "cushion", 175.0, 80.0, 46.0, 58.0, 80.0, 170.0)
    f.box(f"{tag}daypillow", "sage", 175.0, 8.0, 58.0, 80.0, 70.0, 42.0, yaw=12.0)
    f.box(f"{tag}lowtable", "deck", 60.0, 150.0, 9.5, 49.5, 110.0, 60.0)
    f.box(f"{tag}tablebook", "flower", 40.0, 150.0, 49.5, 55.5, 30.0, 22.0)
    f.cyl(f"{tag}tablecup", "amber", 80.0, 140.0, 49.5, 57.5, 3.5)
    for sx in (-90.0, 90.0):
        f.box(f"{tag}shelf_up", "timber", sx, 205.0, 6.0, 126.0, 8.0, 26.0)
    for sz in (44.0, 84.0):
        f.box(f"{tag}shelf_bd", "timber", 0.0, 205.0, sz, sz + 4.0, 172.0, 26.0)
    for i in range(6):
        f.box(f"{tag}book_lo", "flower" if i % 2 == 0 else "cushion", -75.0 + i * 30.0,
              205.0, 48.5, 72.5 + (i % 3) * 3.0, 20.0, 22.0)
    for i in range(5):
        f.box(f"{tag}book_hi", "cushion" if i % 2 == 0 else "flower", -60.0 + i * 30.0,
              205.0, 88.5, 110.5 + (i % 2) * 3.0, 20.0, 22.0)
    if f.mesh(f"{tag}pot", "round_planter", "stone", -180.0, 160.0, 6.5, sx=24.0 / 61.0):
        rim = 6.5 + 50.0 * 24.0 / 61.0
    else:
        f.cyl(f"{tag}pot", "stone", -180.0, 160.0, 6.5, 46.0, 24.0)
        rim = 46.0
    f.cyl(f"{tag}pot_soil", "mulch", -180.0, 160.0, rim - 4.0, rim + 2.0, 21.0)
    f.ell(f"{tag}pot_plant", "shrub", -180.0, 160.0, rim + 30.0, 30.0, 28.0, 34.0)
    for sx in (-100.0, 100.0):
        f.cyl(f"{tag}pend_wire", "rope", sx, 60.0, 250.0, 304.0, 0.8)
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
              leng / n - 2.0, 150.0, 5.0, yaw=yaw)
    bump("bridge slats", n)
    for s in (-1.0, 1.0):
        mx, my = (ax + bx) / 2.0 + uy * s * 67.0, (ay + by) / 2.0 - ux * s * 67.0
        mz = (az + bz) / 2.0 - 9.0
        b.box(f"{tag}bearer", "timber", mx, my, mz, math.hypot(leng, bz - az), 10.0, 12.0,
              yaw=yaw, pitch=math.degrees(math.atan2(bz - az, leng)))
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
                    tilt = math.degrees(math.atan2(pz - prev[2], math.hypot(px - prev[0], py - prev[1])))
                    b.box(f"{tag}rope", "rope", mx, my, mz, seg + 3.0, 2.6, 2.6, yaw=ang, pitch=tilt)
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
        b.box(f"{tag}lintel", "timber", ex, ey, ez + 218.0, 168.0, 10.0, 10.0, yaw=yaw + 90.0)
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
            ox, oy = sx + math.cos(r) * 122.0, sy + math.sin(r) * 122.0   # just outside the tread edge
            b.box(f"{tag}railpost", "timber", ox, oy, top + 52.0, 7.0, 7.0, 104.0)
            posts.append((ox, oy, top + 104.0))
    for a, c in zip(posts, posts[1:]):
        mx, my, mz = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0
        seg = math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2])
        ang = math.degrees(math.atan2(c[1] - a[1], c[0] - a[0]))
        hl = math.hypot(c[0] - a[0], c[1] - a[1])
        tilt = math.degrees(math.atan2(c[2] - a[2], hl)) if hl > 0.5 else 0.0
        b.box(f"{tag}rail", "steel", mx, my, mz, seg + 4.0, 3.0, 3.0, yaw=ang, pitch=tilt)
        b.box(f"{tag}railmid", "steel", mx, my, mz - 50.0, seg + 4.0, 2.0, 2.0, yaw=ang, pitch=tilt)
    lantern_globe(b, sx, sy, deck)
    bump("spiral stairs")


# ---------------------------------------------------------------- patio
def park_bench(f, lx, ly, z0, yaw, back=False):
    """A 1.8 m park bench facing local -x of its turn: ParkX slat seat (and back) on
    chamfered black bar frames when the kit meshes load, else a timber seat on legs."""
    bf = f.sub(lx, ly, yaw, z0)
    if "bench_seat" in MESH:
        for k in range(5):
            bf.mesh("bench_slat", "bench_seat", None, -20.0 + k * 10.5, 0.0, 44.0)
        if back:
            for k in range(2):
                bf.mesh("bench_slat_back", "bench_back", None, -26.0, 0.0, 64.0 + k * 11.0)
        for side in (-80.0, 80.0):
            bf.mesh("bench_frame", "bench_bar", "black", 22.0, side, 22.0, sx=0.04, sy=0.05, sz=0.44)
            if back:
                bf.mesh("bench_frame", "bench_bar", "black", -26.0, side, 39.0, sx=0.04, sy=0.05, sz=0.78)
            bf.mesh("bench_frame", "bench_bar", "black", -2.0, side, 42.0, sx=0.52, sy=0.04, sz=0.04)
        if back:
            bf.mesh("bench_frame", "bench_bar", "black", -26.0, 0.0, 76.0, sx=0.035, sy=1.68, sz=0.04)
    else:
        bf.box("bench_seat", "timber", 0.0, 0.0, 40.0, 48.0, 45.0, 150.0)
        for side in (-55.0, 55.0):
            bf.box("bench_leg", "black", 0.0, side, 0.0, 40.0, 40.0, 10.0)
    bump("benches")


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
        park_bench(f, bx, by, 0.0, yaw=a, back=False)   # seat faces the fire
    # bistro tables with stools
    for tx, ty in ((350.0, -300.0), (350.0, 300.0)):
        f.cyl(f"{tag}table_base", "black", tx, ty, 0.0, 8.0, 24.0)
        f.cyl(f"{tag}table_post", "black", tx, ty, 8.0, 100.0, 4.0)
        f.cyl(f"{tag}table_top", "table", tx, ty, 100.0, 106.0, 45.0)
        f.ell(f"{tag}table_drink", "amber", tx + 12.0, ty, 108.0, 4.0, 4.0, 3.0)
        for sx, sy in ((tx - 85.0, ty), (tx + 85.0, ty)):
            if not put_on_floor(f, f"{tag}stool", "stool", sx, sy, 0.0,
                                yaw=0.0 if sx < tx else 180.0):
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
        f.cyl(f"{tag}lamp_pole", "black", lx, ly, 12.0, 356.0, 5.0)
        f.box(f"{tag}lamp_glow", "warm", lx, ly, 356.0, 366.0, 22.0, 22.0)
        f.box(f"{tag}lamp_head", "brass", lx, ly, 366.0, 376.0, 26.0, 26.0)
        f.cone(f"{tag}lamp_cap", "black", lx, ly, 376.0, 388.0, 18.0)
    bump("patios")


def build_entry_sign(b, tag, x, y, gz, yaw, name):
    f = Frame(b, x, y, gz, yaw)
    for py in (-90.0, 90.0):
        f.box(f"{tag}post", "timber", 0.0, py, 0.0, 230.0, 14.0, 14.0)
    f.box(f"{tag}board", "timber", 0.0, 0.0, 150.0, 224.0, 10.0, 210.0)
    f.box(f"{tag}face", "signface", 5.5, 0.0, 158.0, 216.0, 1.0, 198.0)
    f.text(f"{tag}name", name, 7.0, 0.0, 187.0, 10.0, (30, 28, 26), yaw=0.0)
    lantern_globe(b, *f.world(0.0, -90.0), gz + 230.0, r=6.0)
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


def site_bounds(cx, cy, yaw):
    """World AABB of the cluster's clearance footprint (an off-centre box in its own frame)."""
    pts = [rel(cx, cy, yaw, lx, ly) for lx in (SITE_X0, SITE_X1) for ly in (SITE_Y0, SITE_Y1)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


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
    nx = max(3, int(round((SITE_X1 - SITE_X0) / GRID)))
    ny = max(3, int(round((SITE_Y1 - SITE_Y0) / GRID)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            dx = SITE_X0 + (SITE_X1 - SITE_X0) * i / nx
            dy = SITE_Y0 + (SITE_Y1 - SITE_Y0) * j / ny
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
    x0, x1, y0, y1 = site_bounds(cx, cy, yaw)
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
    if gaz is None:
        log(f"  note: no ground traced at house A ({ax:.0f}, {ay:.0f}); using the site max {mx:.0f}")
        gaz = mx
    gez = clear.ground(ex, ey)
    if gez is None:
        log(f"  note: no ground traced at house B ({ex:.0f}, {ey:.0f}); using the site max {mx:.0f}")
        gez = mx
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
    build_rail(b, f"{tag}a_", fa, gaps=(("E", -100.0, 100.0), ("W", -110.0, 110.0)))
    build_rail(b, f"{tag}e_", fe, gaps=(("W", -100.0, 100.0),))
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
    if gpz is None:
        log(f"  note: no ground traced at the patio ({ppx:.0f}, {ppy:.0f}); using house A's {gaz:.0f}")
        gpz = gaz
    # spiral stair from the patio up to the first deck's outer side: the pole
    # stands 120 cm out from the deck edge, so the top tread butts the fascia
    # (the pass moved it in 20 cm: at 140 it stopped short of the deck)
    stx, sty = rel(ax, ay, yaw, -(DECK_W / 2.0 + 120.0), 0.0)
    build_spiral_stair(b, f"{tag}s_", stx, sty, gpz, deck, yaw)
    # the stair foot lands on the paving; entry sign just past the patio's
    # outer edge, still inside the claimed footprint
    build_patio(b, f"{tag}p_", Frame(b, ppx, ppy, gpz, yaw), bar_name)
    esx, esy = rel(ppx, ppy, yaw, -850.0, 0.0)
    gsz = clear.ground(esx, esy)
    if gsz is None:
        log(f"  note: no ground traced at the entry sign ({esx:.0f}, {esy:.0f}); using the patio's {gpz:.0f}")
        gsz = gpz
    build_entry_sign(b, f"{tag}g_", esx, esy, gsz, yaw, cluster_name)
    # festoon from the bar-house eave corner to the stair top (it used to start
    # inside the roof), plus a stair light
    sax, say = rel(ax, ay, yaw, -300.0, -240.0)
    festoon(b, sax, say, deck + 300.0, stx, sty, deck + 120.0, sag=60.0)
    b.light(f"{tag}stair", stx, sty, deck + 150.0, 420.0, 1500.0)
    bump("clusters")


# ---------------------------------------------------------------- run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run intact
    load_meshes()               # optional kit meshes, also before anything is destroyed
    log("pass moves (logged once): roof slabs re-laid ridge-to-eave with a ring round the trunk (they "
        "crossed at the ridge); cabin floor and ceiling ringed round the trunk; stair pole 140 -> 120 cm "
        "from the deck edge (top tread butts the fascia); stair wound the other way (top tread faces the "
        "deck); crown raised to deck + 600 (above the cabin ridge); festoon start from inside the roof to "
        "the cabin eave")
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
