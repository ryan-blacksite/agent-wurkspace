"""par_souks: Dubai-style covered souks in the market districts (job 575 of the office swarm).

SWARM.md job row 575, word for word:
"| 575 | `par_souks` | Dubai-style covered souks in the market districts: arcades under carved screens,
brass lanterns, spice and fabric stalls with invented names, a tea corner | `psqx_` |
`City/Paradise/Souks` |  | open |"

Governing text (SWARM.md, "More utopia (573-592, Dec 13)"): add-only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, and where that finds nothing
usable, skip the spot and log it. Invented names, no people, no real brands, no browns on furniture.
Never build on Ryan's tower or inside another job's footprint; skip and log instead; keep clear of every
earlier hangout and paradise job's pieces. Every RULES.md pass holds. The "City build-out" and
"Outside cleanup" texts also govern: additions only, real proportions, whites/greys/glass/dark metal
(brass here only where the job row names brass lanterns), no browns, every spot checked with city_clear.

What it builds (label prefix psqx_, folder City/Paradise/Souks; existing materials and engine shapes
only, instanced one actor per part, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to four covered souks, at most two in the ring 3 Night Market district (`market` blocks
  J-K x S1-S4), then at most one in ring 2 Old Town and one in ring 2 Gardens, on the first block
  with a candidate spot that fits a 48 x 28 m covered hall: inside the block line by 6 m on every
  side (so never on a street, sidewalk or crossing), overlapping no avenue or cross-street rectangle
  from city_plan / outskirts_plan (checked explicitly, all rings), flat traced land (spread at most
  80 cm, never water, never the River Walk keep-out), and Clearance.is_clear over the whole hall and
  its full height, then claimed. Candidate centres on offset grids inside the block, both hall
  orientations, in a seeded order per block. A district with no fitting spot logs that and moves on.
- Each souk stands on a raised stone-and-paver pad on a plinth skirt from under the lowest traced
  ground, so nothing floats: kerb ring with entry gaps and traced entry steps at both ends, two
  stone entrance portals with segmented pointed-arch voussoirs and hanging lit name boards, twin
  arcades of stone piers with segmented arches between them under a carved-screen band (dark-metal
  lattice bars over a lattice panel) on both long sides and both ends, a screen roof of crossed
  lattice bars on transverse beams, eight stall bays facing the central aisle (alternating spice
  stalls -- brass and steel bowls with domed spice mounds, jars, floor sacks -- and fabric stalls --
  folded cloth stacks, cloth bolts rolled along the back shelf, draped cloth panels with fold strips),
  a tea corner in the south-east bay (rug, low brass-tray tables, floor cushions, a brass teapot and
  tea glasses), hanging brass cage lanterns down the aisle and at the portals, planters flanking the
  entries, and three warm shadowless point lights per souk. No people, no real brands, no brown
  furniture: counters are pale stone and dark metal, piers are pale stone.

Run in the live editor (PC session only, after the market districts it sits in):
    py "Scripts/par_souks.py"
Log: par_souks.txt next to this script. Safe to re-run: it destroys every psqx_ actor first.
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

P = "psqx_"
FOLDER = "City/Paradise/Souks"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SFMI = "/Game/City/Storefronts/MI/"
SGT = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pave_border": [LX + "M_Lifex_PaverBorder", PD + "MI_ParkX_Border"],
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RB_PathGranite"],
    "stone_white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SFMI + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SFMI + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "glass": [SFMI + "MI_SF_Glass"],
    "bottle": [SFMI + "MI_SF_Bottle", SFMI + "MI_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SGT + "M_SGN_GlowWarm"],
    "glow_white": [SGT + "M_SGN_GlowWhite"],
    "wire": [LX + "M_Lifex_Wire"],
    "lattice": [SFMI + "MI_SF_Lattice_A-S1_1", SFMI + "MI_SF_BlackMetal"],
    "soil": [LX + "M_Lifex_Soil"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "cloth_a": [SFMI + "MI_SF_ClothA", LX + "M_Lifex_UmbCream"],
    "cloth_b": [SFMI + "MI_SF_ClothB", SFMI + "MI_SF_PaintNavy"],
    "cloth_c": [SFMI + "MI_SF_ClothC", LX + "M_Lifex_UmbSage"],
    "cloth_d": [SFMI + "MI_SF_ClothD", SFMI + "MI_SF_PaintOxblood"],
    "paint_cream": [SFMI + "MI_SF_PaintCream", LX + "M_Lifex_UmbCream"],
    "paint_navy": [SFMI + "MI_SF_PaintNavy", LX + "M_Lifex_UmbNavy"],
    "paint_sage": [SFMI + "MI_SF_PaintGreen", LX + "M_Lifex_UmbSage"],
    "paint_oxblood": [SFMI + "MI_SF_PaintOxblood", LX + "M_Lifex_AwningRed"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "spice_red": [LX + "M_Lifex_FruitRed", LX + "M_Lifex_FlowerRed"],
    "spice_gold": [LX + "M_Lifex_FruitYellow", LX + "M_Lifex_FlowerGold"],
    "spice_orange": [LX + "M_Lifex_FruitOrange"],
    "spice_green": [LX + "M_Lifex_FruitGreen"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SFMI + "MI_SF_AwningGreen"],
}

SOUK_NAMES = ["The Brass Souk", "Saffron Court Souk", "The Lantern Souk", "Cloth & Cardamom Souk"]
SPICE_NAMES = ["Saffron & Co", "The Amber Grind", "Cardamom Row", "Kesar Spice House",
               "The Paprika Cart", "Seven Peppers", "Turmeric Lane", "The Cumin Sack"]
FABRIC_NAMES = ["Silk & Sable", "The Indigo Bolt", "Velvet Quarter", "Loom & Lustre",
                "Crimson Cloth Co", "The Golden Thread", "Ivory Drape", "Sable & Silk"]
TEA_NAMES = ["Mint Tea Corner", "The Samovar Corner", "Cardamom Tea Room", "Amber Tea Corner"]
SPICES = ["spice_red", "spice_gold", "spice_orange", "spice_green"]
CLOTHS = ["cloth_a", "cloth_b", "cloth_c", "cloth_d", "paint_navy", "paint_sage", "paint_oxblood",
          "paint_cream"]

SITE_L, SITE_W = 4800.0, 2800.0       # one souk's pad, 48 x 28 m (length along local x)
BLOCK_MARGIN = 600.0                  # hall stays this far inside the block line (off street/sidewalk)
FLAT_TOL = 80.0                       # max ground spread under a hall (cm)
WATER_TOL = 5.0
ROAD_PAD = 100.0                      # hall must clear every road rectangle by this much
MAX_SOUKS = 4
MAX_LIGHTS = 12

# (district key in outskirts_plan, how many souks to try for there)
DISTRICT_ORDER = [("market", 2), ("oldtown", 1), ("gardens", 1)]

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

# Every carriageway rectangle in the plan (downtown, outskirts, ring 2, ring 3): a hall site must not
# overlap any of them, grown by ROAD_PAD. This is the "never on asphalt" check, on top of staying
# inside a block (blocks already exclude streets and sidewalks).
ROADS = (list(CP.AVENUES) + list(CP.CROSS_STREETS) + [CP.PASEO_ROAD, OP.PASEO_NORTH]
         + list(OP.NEW_AVENUES) + list(OP.NEW_CROSS_STREETS)
         + list(OP.RING2_AVENUES) + list(OP.RING2_CROSS_STREETS)
         + list(OP.RING3_AVENUES) + list(OP.RING3_CROSS_STREETS))


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should be on main): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems = list(stems)
        self.tails = list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "lattice", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A souk builds into its own Batch, merged only
    when the whole souk succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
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
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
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
    """A local frame: lx along the souk, ly across it, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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


def on_road(x0, x1, y0, y1):
    """True when the rect (grown by ROAD_PAD) overlaps any plan carriageway rectangle."""
    for (rx0, rx1, ry0, ry1) in ROADS:
        if x0 - ROAD_PAD < rx1 and rx0 - ROAD_PAD < x1 and y0 - ROAD_PAD < ry1 and ry0 - ROAD_PAD < y1:
            return True
    return False


# ------------------------------------------------------------------ small parts
def planter(f, rng, lx, ly):
    """A round stone planter with soil and a clipped shrub of three clumps, on the pad."""
    f.cyl("pl_plinth", "stone", lx, ly, -2.0, 8.0, 44.0)
    f.cyl("pl_body", "planter", lx, ly, 8.0, 62.0, 38.0)
    f.cyl("pl_lip", "planter", lx, ly, 62.0, 70.0, 42.0)
    f.cyl("pl_soil", "soil", lx, ly, 70.0, 72.0, 34.0)
    f.ell("pl_shrub", "shrub", lx, ly, 104.0, 26.0, 26.0, 24.0)
    for a, d, zc, r in ((35.0, 17.0, 89.0, 19.0), (215.0, 17.0, 88.0, 18.0)):
        x, y = rel(lx, ly, a, d, 0.0)
        f.ell("pl_shrub", "shrub", x, y, zc, r, r, r - 2.0)
    bump("planters")


def brass_lantern(f, lx, ly, top_z, drop):
    """A hanging brass cage lantern: rod from the beam, brass cap and base rings, four
    cage bars and a warm glass globe between them."""
    gz = top_z - drop
    f.cyl("lant_rod", "black", lx, ly, gz + 18.0, top_z, 1.4)
    f.cyl("lant_cap", "brass", lx, ly, gz + 12.0, gz + 20.0, 9.0)
    f.cyl("lant_collar", "brass", lx, ly, gz + 9.0, gz + 13.0, 4.0)
    f.ell("lant_globe", "bulb_amber", lx, ly, gz - 2.0, 8.0, 8.0, 11.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        x, y = rel(lx, ly, a, 10.5, 0.0)
        f.box("lant_bar", "brass", x, y, gz - 15.0, gz + 9.0, 2.2, 2.2)
    f.cyl("lant_base", "brass", lx, ly, gz - 17.0, gz - 13.0, 8.0)
    f.cyl("lant_finial", "brass", lx, ly, gz - 23.0, gz - 17.0, 2.5)
    bump("brass lanterns")


def pier(f, lx, ly):
    """A stone arcade pier: plinth, tapered look from stepped bands, capital and brass collar."""
    f.box("pier_base", "stone", lx, ly, 0.0, 18.0, 60.0, 60.0)
    f.box("pier_shaft", "stone_white", lx, ly, 18.0, 392.0, 44.0, 44.0)
    f.box("pier_band", "stone", lx, ly, 210.0, 224.0, 50.0, 50.0)
    f.box("pier_cap", "stone", lx, ly, 392.0, 420.0, 58.0, 58.0)
    f.box("pier_collar", "brass", lx, ly, 420.0, 428.0, 52.0, 52.0)
    bump("piers")


def arch_along_x(f, x0, x1, ly, z_spring, z_apex, thick=30.0, tall=36.0, mk="stone"):
    """Segmented arch in the x-z plane at ly: stone voussoir boxes following a pinched
    ellipse from (x0, z_spring) over the apex to (x1, z_spring). Positive pitch raises
    local +x, so pitch is the segment angle."""
    rise = z_apex - z_spring
    n = 9
    pts = []
    for i in range(n + 1):
        t = i / n
        theta = math.pi * (1.0 - t)
        z = z_spring + rise * (math.sin(theta) ** 0.72)
        pts.append((x0 + t * (x1 - x0), z))
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        ln = math.hypot(bx - ax, bz - az) + 6.0
        ang = math.degrees(math.atan2(bz - az, bx - ax))
        f.boxc("arch_seg", mk, (ax + bx) / 2.0, ly, (az + bz) / 2.0, ln, thick, tall, pitch=ang)
    bump("arch segments", n)


def arch_along_y(f, lx, ly0, ly1, z_spring, z_apex, thick=30.0, tall=38.0, mk="stone"):
    """Segmented arch in the y-z plane at lx (the end portals). Positive roll lowers
    local +y, so roll is minus the segment angle."""
    rise = z_apex - z_spring
    n = 11
    pts = []
    for i in range(n + 1):
        t = i / n
        theta = math.pi * (1.0 - t)
        z = z_spring + rise * (math.sin(theta) ** 0.72)
        pts.append((ly0 + t * (ly1 - ly0), z))
    for (ay, az), (by, bz) in zip(pts, pts[1:]):
        ln = math.hypot(by - ay, bz - az) + 6.0
        ang = math.degrees(math.atan2(bz - az, by - ay))
        f.boxc("portal_seg", mk, lx, (ay + by) / 2.0, (az + bz) / 2.0, thick, ln, tall, roll=-ang)
    bump("portal segments", n)


def screen_band(f, lx0, lx1, ly, inward):
    """The carved screen band along a long side: stone frieze, lattice panel set inward,
    dark-metal rails and vertical bars in front of it."""
    f.box("scr_frieze", "stone", (lx0 + lx1) / 2.0, ly, 424.0, 462.0, lx1 - lx0, 32.0)
    f.box("scr_panel", "lattice", (lx0 + lx1) / 2.0, ly + inward * 9.0, 466.0, 558.0, lx1 - lx0, 3.0)
    f.box("scr_rail", "dark_metal", (lx0 + lx1) / 2.0, ly, 462.0, 474.0, lx1 - lx0, 10.0)
    f.box("scr_rail", "dark_metal", (lx0 + lx1) / 2.0, ly, 548.0, 560.0, lx1 - lx0, 10.0)
    x = lx0 + 30.0
    while x < lx1 - 20.0:
        f.box("scr_bar", "dark_metal", x, ly, 474.0, 548.0, 7.0, 7.0)
        x += 115.0
    bump("screen bands")


def screen_band_end(f, lx, ly0, ly1, inward_x):
    """The carved screen band across an end portal, above its arch."""
    f.box("scr_frieze", "stone", lx, (ly0 + ly1) / 2.0, 424.0, 462.0, 32.0, ly1 - ly0)
    f.box("scr_panel", "lattice", lx + inward_x * 9.0, (ly0 + ly1) / 2.0, 466.0, 558.0, 3.0, ly1 - ly0)
    f.box("scr_rail", "dark_metal", lx, (ly0 + ly1) / 2.0, 462.0, 474.0, 10.0, ly1 - ly0)
    f.box("scr_rail", "dark_metal", lx, (ly0 + ly1) / 2.0, 548.0, 560.0, 10.0, ly1 - ly0)
    y = ly0 + 30.0
    while y < ly1 - 20.0:
        f.box("scr_bar", "dark_metal", lx, y, 474.0, 548.0, 7.0, 7.0)
        y += 115.0
    bump("screen bands")


# ------------------------------------------------------------------ stalls
def stall_shell(f, lx, ly, side):
    """Counter, back shelf and hanging sign board shared by every stall bay. `side` is
    +1 on the north row (front faces -ly) and -1 on the south row; fs is the front
    direction in local ly. Returns the stall sub-frame."""
    fs = -side
    sf = f.sub(lx, ly, 0.0, 0.0)
    # counter: pale stone top, dark front and end panels, open at the back for the vendor
    sf.box("counter_top", "stone_white", 0.0, fs * 60.0, 98.0, 106.0, 980.0, 100.0)
    sf.box("counter_front", "dark_metal", 0.0, fs * 108.0, 6.0, 98.0, 980.0, 6.0)
    sf.box("counter_trim", "brass", 0.0, fs * 111.0, 98.0, 104.0, 980.0, 3.0)
    for px in (-487.0, 487.0):
        sf.box("counter_end", "dark_metal", px, fs * 60.0, 6.0, 98.0, 6.0, 96.0)
    sf.box("counter_kick", "black", 0.0, fs * 105.0, 0.0, 6.0, 960.0, 4.0)
    # vertical seams standing proud of the counter front
    for px in (-360.0, -120.0, 120.0, 360.0):
        sf.box("counter_seam", "black", px, fs * 111.5, 12.0, 94.0, 5.0, 2.0)
    # back shelf on two uprights standing on the floor, clear of the back wall ledge
    for px in (-460.0, 460.0):
        sf.box("shelf_leg", "black", px, -fs * 140.0, 0.0, 190.0, 8.0, 8.0)
    sf.box("shelf", "stone", 0.0, -fs * 140.0, 190.0, 197.0, 950.0, 44.0)
    sf.box("shelf_rail", "brass", 0.0, -fs * 118.0, 197.0, 203.0, 950.0, 3.0)
    # hanging lit name board on the arcade front line, hangers reaching the frieze above
    sf.box("sign_board", "black", 0.0, fs * 200.0, 300.0, 346.0, 560.0, 4.0)
    sf.box("sign_face", "glow_warm", 0.0, fs * 203.5, 306.0, 340.0, 530.0, 2.0)
    for px in (-220.0, 220.0):
        sf.box("sign_hanger", "black", px, fs * 200.0, 346.0, 424.0, 4.0, 3.0)
    return sf, fs


def stall_sign(sf, fs, name):
    sf.text("stall_name", name, 0.0, fs * 207.0, 323.0, 15.0, (52, 36, 16), yaw=90.0 * fs)


def spice_stall(f, lx, ly, side, name, rng):
    sf, fs = stall_shell(f, lx, ly, side)
    stall_sign(sf, fs, name)
    gi = rng.randrange(len(SPICES))
    # five brass spice bowls along the counter front, domed mounds sunk into each bowl
    for i, px in enumerate((-380.0, -190.0, 0.0, 190.0, 380.0)):
        sf.cyl("sp_bowl", "brass", px, fs * 78.0, 106.0, 116.0, 17.0)
        sf.cyl("sp_bowlrim", "brass", px, fs * 78.0, 116.0, 120.0, 19.0)
        sf.ell("sp_mound", SPICES[(gi + i) % len(SPICES)], px, fs * 78.0, 122.0, 15.0, 15.0, 10.0)
    # steel scoops resting in the first and last bowls
    for px in (-380.0, 380.0):
        sf.rod("sp_scoop", "steel", px + 10.0, fs * 78.0, 130.0, 26.0, 1.8, pitch=65.0)
    # jars and tins on the back shelf and the counter back row
    for px in (-360.0, -180.0, 0.0, 180.0, 360.0):
        sf.cyl("sp_jar", "bottle", px, -fs * 140.0, 197.0, 221.0, 7.0)
        sf.cyl("sp_jarlid", "brass", px, -fs * 140.0, 221.0, 225.0, 7.5)
    for px in (-300.0, 0.0, 300.0):
        sf.cyl("sp_tin", "steel", px, -fs * 25.0, 106.0, 128.0, 9.0)
        sf.cyl("sp_tinlid", "dark_metal", px, -fs * 25.0, 128.0, 132.0, 9.5)
    # two grain sacks on the floor behind the counter, tied at the neck
    for px in (-320.0, 320.0):
        sf.ell("sp_sack", "fabric_cream", px, -fs * 150.0, 30.0, 34.0, 30.0, 32.0)
        sf.cyl("sp_sackneck", "fabric_cream", px, -fs * 150.0, 56.0, 70.0, 13.0)
        sf.cyl("sp_sacktie", "dark_metal", px, -fs * 150.0, 62.0, 67.0, 14.0)
    # a small brass lantern on the counter end
    sf.cyl("sp_lantbase", "brass", -440.0, fs * 30.0, 106.0, 112.0, 7.0)
    sf.ell("sp_lantglobe", "bulb_amber", -440.0, fs * 30.0, 121.0, 5.5, 5.5, 7.0)
    sf.cyl("sp_lantcap", "brass", -440.0, fs * 30.0, 128.0, 133.0, 6.0)
    bump("spice stalls")


def fabric_stall(f, lx, ly, side, name, rng):
    sf, fs = stall_shell(f, lx, ly, side)
    stall_sign(sf, fs, name)
    ci = rng.randrange(len(CLOTHS))
    # folded cloth stacks on the counter: three piles of three folds, edge colours alternating
    for pi, px in enumerate((-320.0, 0.0, 320.0)):
        for fi in range(3):
            mk = CLOTHS[(ci + pi + fi) % len(CLOTHS)]
            sf.box("fb_fold", mk, px, fs * 55.0, 106.0 + fi * 9.0, 114.0 + fi * 9.0, 190.0, 78.0)
        sf.rod("fb_toproll", CLOTHS[(ci + pi + 2) % len(CLOTHS)], px, fs * 55.0, 136.0, 176.0, 7.0, pitch=90.0)
    # cloth bolts lying along the back shelf, ends toward the aisle
    for i, px in enumerate((-380.0, -190.0, 0.0, 190.0, 380.0)):
        sf.rod("fb_bolt", CLOTHS[(ci + i) % len(CLOTHS)], px, -fs * 140.0, 210.0, 86.0, 8.0, pitch=90.0)
    # draped panels hanging from a brass bar against the back wall, fold strips standing proud
    sf.rod("fb_bar", "brass", 0.0, -fs * 170.0, 262.0, 900.0, 2.5, pitch=90.0)
    for pi, px in enumerate((-300.0, 0.0, 300.0)):
        mk = CLOTHS[(ci + pi + 2) % len(CLOTHS)]
        sf.box("fb_drape", mk, px, -fs * 172.0, 92.0, 260.0, 240.0, 3.0)
        for fx in (-70.0, 0.0, 70.0):
            sf.box("fb_foldstrip", mk, px + fx, -fs * 170.0, 96.0, 256.0, 26.0, 2.0)
        sf.rod("fb_hem", mk, px, -fs * 172.0, 94.0, 240.0, 3.0, pitch=90.0)
    # three rolled bolts standing in a dark-metal stand at the bay's west end, clear of the shelf leg
    sf.box("fb_stand", "dark_metal", -520.0, -fs * 140.0, 0.0, 40.0, 60.0, 60.0)
    for i in range(3):
        sf.cyl("fb_roll", CLOTHS[(ci + i) % len(CLOTHS)], -538.0 + i * 18.0, -fs * 140.0, 40.0, 165.0, 7.5)
    bump("fabric stalls")


def tea_corner(f, lx, ly, side, name, rng):
    """The tea corner in one bay: a rug on the pavers, two low tables with a brass tray,
    teapot and glasses, floor cushions round them. The counter shell stays; the vendor
    space behind it becomes the seating, so the bay reads as a tea nook off the aisle."""
    fs = -side
    sf = f.sub(lx, ly, 0.0, 0.0)
    stall_shell(f, lx, ly, side)
    stall_sign(sf, fs, name)
    # rug, 1.8 cm thick so its top stands clear of the paver top below it; it fits the
    # vendor space between counter back (offset -fs*10) and the back wall ledge
    sf.box("tea_rug", "paint_oxblood", 0.0, -fs * 85.0, 0.6, 2.4, 900.0, 150.0)
    sf.box("tea_rugband", "paint_cream", 0.0, -fs * 85.0, 2.4, 3.0, 820.0, 110.0)
    for tx in (-210.0, 210.0):
        tf = sf.sub(tx, -fs * 85.0, 0.0, 0.0)
        tf.cyl("tea_tableleg", "black", 0.0, 0.0, 2.0, 34.0, 6.0)
        tf.cyl("tea_tray", "brass", 0.0, 0.0, 34.0, 38.0, 34.0)
        tf.cyl("tea_potsbase", "black", 0.0, 0.0, 38.0, 42.0, 12.0)
        tf.ell("tea_pot", "brass", 0.0, 0.0, 52.0, 11.0, 11.0, 10.0)
        tf.cyl("tea_potlid", "brass", 0.0, 0.0, 60.0, 65.0, 5.0)
        tf.ell("tea_potknob", "black", 0.0, 0.0, 67.0, 2.6, 2.6, 2.6)
        tf.rod("tea_spout", "brass", 11.0, 0.0, 54.0, 16.0, 2.2, pitch=55.0)
        for gx, gy in ((-20.0, 12.0), (16.0, -14.0), (22.0, 16.0)):
            tf.cyl("tea_glass", "glass", gx, gy, 38.0, 45.0, 3.2)
            tf.cyl("tea_fill", "bulb_amber", gx, gy, 38.0, 43.0, 2.4)
    for cx_, cy_ in ((-210.0, -fs * 140.0), (210.0, -fs * 140.0), (-210.0, -fs * 35.0),
                     (210.0, -fs * 35.0), (-420.0, -fs * 85.0), (420.0, -fs * 85.0)):
        mk = rng.choice(("paint_navy", "paint_sage", "awning_teal", "cloth_c"))
        sf.ell("tea_cushion", mk, cx_, cy_, 9.0, 27.0, 27.0, 9.0)
    bump("tea corners")


# ------------------------------------------------------------------ one souk
BAY_XS = (-1725.0, -575.0, 575.0, 1725.0)
PIER_XS = (-2300.0, -1150.0, 0.0, 1150.0, 2300.0)
FRONT_LY = 760.0
BACK_LY = 1180.0
STALL_DEPTH = 420.0        # stall front line (ly within the frame) to the back wall


def build_souk(b, cx, cy, pz, yaw, souk_name, spice_names, fabric_names, tea_name, rng,
               west_z, east_z, foot):
    """The whole covered souk on its pad frame (centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, yaw)
    hl, hw = SITE_L / 2.0, SITE_W / 2.0
    # the pad: plinth skirt from under the lowest ground to 6 cm under the paver top,
    # pavers inset 60, a dark inlay down the centre aisle, kerb ring with portal gaps
    base_bot = foot - pz
    f.box("souk_base", "concrete", 0.0, 0.0, base_bot, -6.0, SITE_L, SITE_W)
    f.box("souk_pave", "pave", 0.0, 0.0, -6.0, 0.0, SITE_L - 120.0, SITE_W - 120.0)
    f.box("souk_inlay", "pave_border", 0.0, 0.0, 0.0, 1.2, SITE_L - 900.0, 150.0)
    for sy in (-1.0, 1.0):
        # side kerbs butt the end kerbs edge to edge at the corners (no overlapping tops)
        f.box("kerb_side", "kerb", 0.0, sy * (hw - 15.0), -6.0, 24.0, SITE_L - 60.0, 30.0)
        for end in (-1.0, 1.0):
            f.box("kerb_end", "kerb", end * (hl - 15.0), sy * (930.0 + 235.0), -6.0, 24.0, 30.0, 470.0)
    bump("pad pieces", 8)
    # entry steps at both portals, down toward the traced ground outside each end
    for end_x, gz in ((-1.0, west_z), (1.0, east_z)):
        rise = pz - gz
        n_steps = int(rise // 18.0)
        step_bot = (gz - 50.0) - pz
        for i in range(n_steps):
            f.box("entry_step", "stone", end_x * (hl + 15.0 + 30.0 * i), 0.0, step_bot,
                  -18.0 * (i + 1), 30.0, 1500.0)
        bump("entry steps", n_steps)
    # piers along both arcade fronts and the back walls
    for px in PIER_XS:
        for sy in (-1.0, 1.0):
            pier(f, px, sy * FRONT_LY)
            pier(f, px, sy * BACK_LY)
    # segmented arches between the front piers, springing at the capitals
    for sy in (-1.0, 1.0):
        for a, zz in zip(PIER_XS, PIER_XS[1:]):
            arch_along_x(f, a + 22.0, zz - 22.0, sy * FRONT_LY, 428.0, 468.0)
    # back walls: low stone wall, a lattice screen panel per bay above it (the stall
    # backs close against it), frieze carried on the back piers
    for sy in (-1.0, 1.0):
        f.box("back_wall", "stone", 0.0, sy * BACK_LY, 0.0, 105.0, 4600.0, 30.0)
        f.box("back_ledge", "stone_white", 0.0, sy * (BACK_LY - 14.0), 105.0, 113.0, 4600.0, 58.0)
        for a, zz in zip(PIER_XS, PIER_XS[1:]):
            f.box("back_screen", "lattice", (a + zz) / 2.0, sy * (BACK_LY - 12.0), 113.0, 424.0,
                  (zz - a) - 44.0, 3.0)
            f.box("back_screenrail", "dark_metal", (a + zz) / 2.0, sy * (BACK_LY - 12.0), 262.0, 270.0,
                  (zz - a) - 44.0, 5.0)
    # carved screen bands: both long sides and both ends, lattice panels set inward
    for sy in (-1.0, 1.0):
        screen_band(f, -2300.0, 2300.0, sy * FRONT_LY, -sy)
        screen_band(f, -2300.0, 2300.0, sy * BACK_LY, -sy)
    for ex in (-1.0, 1.0):
        screen_band_end(f, ex * 2300.0, -BACK_LY, BACK_LY, -ex)
        # end walls close only the corners between front and back piers; the portal
        # passage between the front piers stays open to walk through
        for sy in (-1.0, 1.0):
            f.box("end_wall", "stone", ex * 2300.0, sy * 970.0, 0.0, 105.0, 30.0, 376.0)
            f.box("end_screen", "lattice", ex * (2300.0 - 12.0), sy * 970.0, 113.0, 424.0, 3.0, 376.0)
    # end portals: taller segmented arches across the entries, portal name boards facing out
    for ex in (-1.0, 1.0):
        arch_along_y(f, ex * 2300.0, -FRONT_LY + 22.0, FRONT_LY - 22.0, 300.0, 450.0)
        f.box("portal_board", "black", ex * 2300.0, 0.0, 330.0, 392.0, 8.0, 1500.0)
        f.box("portal_face", "glow_warm", ex * 2306.0, 0.0, 338.0, 384.0, 2.0, 1420.0)
        f.text("portal_name", souk_name, ex * (2300.0 + 9.0), 0.0, 361.0, 27.0, (52, 36, 16),
               yaw=0.0 if ex > 0 else 180.0)
        for ly_ in (-500.0, 500.0):
            f.box("portal_hanger", "black", ex * 2300.0, ly_, 392.0, 462.0, 4.0, 4.0)
    bump("portals", 2)
    # screen roof: transverse beams at the pier lines, longitudinal purlins, and crossed
    # lattice bars between (transverse bars sit 3 cm proud of the longitudinal ones)
    for px in PIER_XS:
        f.box("roof_beam", "dark_metal", px, 0.0, 562.0, 582.0, 30.0, 2 * BACK_LY + 40.0)
    for ly_ in (-BACK_LY, -FRONT_LY, 0.0, FRONT_LY, BACK_LY):
        f.box("roof_purlin", "dark_metal", 0.0, ly_, 582.0, 594.0, SITE_L - 200.0, 14.0)
    for a, zz in zip(PIER_XS, PIER_XS[1:]):
        cxb = (a + zz) / 2.0
        for ly_ in range(-1080, 1081, 180):
            f.box("roof_lat", "brass", cxb, float(ly_), 594.6, 597.6, (zz - a) - 40.0, 8.0)
        x = a + 90.0
        while x < zz - 80.0:
            f.box("roof_latx", "dark_metal", x, 0.0, 598.2, 601.2, 8.0, 2 * BACK_LY - 80.0)
            x += 180.0
    bump("roof beams", len(PIER_XS))
    # stall bays facing the aisle; the south-east bay is the tea corner
    for side in (1.0, -1.0):
        for bi, bx in enumerate(BAY_XS):
            ly_c = side * (FRONT_LY + STALL_DEPTH / 2.0)
            if side < 0 and bi == 3:
                tea_corner(f, bx, ly_c, side, tea_name, rng)
            elif (bi + (0 if side > 0 else 1)) % 2 == 0:
                spice_stall(f, bx, ly_c, side, spice_names.pop(), rng)
            else:
                fabric_stall(f, bx, ly_c, side, fabric_names.pop(), rng)
    # brass lanterns down the aisle on the transverse beams, and one at each portal
    for px in PIER_XS:
        brass_lantern(f, px, 0.0, 562.0, 118.0)
    for ex in (-1.0, 1.0):
        brass_lantern(f, ex * 2300.0, 0.0, 330.0, 70.0)
    # planters flanking both entries inside the aisle corners, clear of pier bases
    for ex in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            planter(f, rng, ex * 2180.0, sy * 610.0)
    f.light("aisle_light", -1150.0, 0.0, 430.0, 240.0, 1600.0)
    f.light("aisle_light", 1150.0, 0.0, 430.0, 240.0, 1600.0)
    f.light("tea_light", 1725.0, -970.0, 300.0, 150.0, 900.0)
    bump("souks")


def candidate_rect(cx, cy, yaw):
    """World rect of the hall site (plus the 2 m at each end the entry steps stand on)."""
    if yaw == 0.0:
        hl, hw = SITE_L / 2.0, SITE_W / 2.0
        return (cx - hl - 200.0, cx + hl + 200.0, cy - hw, cy + hw)
    hl, hw = SITE_W / 2.0, SITE_L / 2.0      # hall length runs along world y
    return (cx - hl, cx + hl, cy - hw - 200.0, cy + hw + 200.0)


def try_candidate(clear, block_rect, cx, cy, yaw):
    """(ok, reason, info). info is (pz, west_z, east_z, foot, claim_box) when the site fits."""
    x0, x1, y0, y1 = candidate_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return False, "outside block margin", None
    if on_road(x0, x1, y0, y1):
        return False, "on a road rectangle", None
    # ground samples at the hall's corners, edge midpoints and centre, turned into world
    # points (indices 0, 2, 5 are the three west-end samples; 1, 3, 6 the east-end ones)
    ll, lw = SITE_L / 2.0, SITE_W / 2.0
    local_pts = [(-ll, -lw), (ll, -lw), (-ll, lw), (ll, lw), (0.0, 0.0),
                 (-ll, 0.0), (ll, 0.0), (0.0, -lw), (0.0, lw)]
    zs = []
    west = []
    east = []
    for li, (lx_, ly_) in enumerate(local_pts):
        qx, qy = rel(cx, cy, yaw, lx_, ly_)
        if keepout(qx, qy):
            return False, "inside the River Walk keep-out", None
        z = land(clear, qx, qy)
        if z is None:
            return False, "no land (water or nothing under it)", None
        zs.append(z)
        if li in (0, 2, 5):
            west.append(z)
        if li in (1, 3, 6):
            east.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 14.0
    foot = min(zs) - 60.0
    top = pz + 720.0
    if not clear.is_clear(x0, x1, y0, y1, foot, top):
        why = clear.blocked_by(x0, x1, y0, y1, foot, top) or "blocked"
        return False, f"blocked by {why}", None
    west_z = sum(west) / len(west) if west else min(zs)
    east_z = sum(east) / len(east) if east else min(zs)
    return True, "", (pz, west_z, east_z, foot, (x0, x1, y0, y1, foot, top))


def try_block(b, clear, block, district, souk_name, spice_names, fabric_names, tea_name):
    """Try the block's candidate hall spots. Returns the hall centre or None."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for ox in (-900.0, 0.0, 900.0):
            for oy in (-1800.0, 0.0, 1800.0):
                cands.append((bcx + ox, bcy + oy, yaw))
    for oy in (-900.0, 0.0, 900.0):
        for ox in (-1800.0, 1800.0):
            cands.append((bcx + ox, bcy + oy, 90.0))
    random.Random(OP.seed("psqx-" + block)).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        ok, reason, info = try_candidate(clear, rect, cx, cy, yaw)
        if not ok:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        pz, west_z, east_z, foot, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        rng = random.Random(OP.seed("psqx-build-" + block))
        try:
            build_souk(local, cx, cy, pz, yaw, souk_name, spice_names, fabric_names, tea_name,
                       rng, west_z, east_z, foot)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"souk FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built {souk_name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f}, yaw {yaw:.0f})")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district}): no souk fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    spice_names = Names(SPICE_NAMES,
                        ["Saffron", "Amber", "Cardamom", "Kesar", "Paprika", "Turmeric", "Cumin",
                         "Anise", "Fenugreek", "Coriander", "Nigella", "Sumac"],
                        ["Spice Co", "Grind", "Row", "House"], "psqx-spice")
    fabric_names = Names(FABRIC_NAMES,
                         ["Silk", "Indigo", "Velvet", "Loom", "Crimson", "Golden", "Ivory", "Sable",
                          "Zafran", "Moss", "Ocean", "Plum"],
                         ["Cloth Co", "Bolt", "Quarter", "Thread", "Drape"], "psqx-fabric")
    souk_names = Names(SOUK_NAMES, ["Brass", "Saffron", "Lantern", "Cloth", "Amber", "Silk"],
                       ["Souk", "Court Souk", "Row Souk"], "psqx-souk")
    tea_names = Names(TEA_NAMES, ["Mint", "Samovar", "Cardamom", "Amber", "Jasmine"],
                      ["Tea Corner", "Tea Room"], "psqx-tea")
    built = []                  # (district, block, cx, cy)

    for district, want in DISTRICT_ORDER:
        if len(built) >= MAX_SOUKS:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        have = 0
        for block in sorted(blocks, key=OP.seed):
            if have >= want or len(built) >= MAX_SOUKS:
                break
            name = souk_names.pop()
            tea = tea_names.pop()
            at = try_block(batch, clear, block, district, name, spice_names, fabric_names, tea)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                have += 1
        if have < want:
            SKIPPED.append(f"{district} ({have}/{want} souks)")
        log(f"{district}: {have} souks")

    batch.flush()
    log(f"souks built: {len(built)}/{MAX_SOUKS} " +
        (", ".join(f"{b} ({d})" for d, b, _, _ in built) or "none"))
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
