"""par_ramen_alleys (job 749): Ramen and noodle alleys (office swarm, paradise layer).

SWARM.md job table, row 749, word for word:
"| 749 | `par_ramen_alleys` | Ramen and noodle alleys: narrow lanes with counter bars, hanging lanterns,
steam vents, stools | `prmnx_` | `City/Paradise/RamenAlleys` |  | open |"

The governing text (RULES.md + SWARM.md Dec 11-13, binding where it applies):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or
  delete anything already built... The only actors you destroy are your own prefix's, at the start of your
  run." "Check every spot first. Import `unreal/Scripts/city_clear.py`, make one
  `Clearance(own_prefix=P, log=log)` at the start, and call `is_clear(...)` before you place each piece
  (or each group). If it isn't clear, skip it and log what was in the way. After you place something big,
  `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed height."
- SWARM.md top (Dec 13, utopia): tons of places to hang out and talk, added on top of what is built,
  never tearing anything out. A ramen alley is exactly that: counter seats where people sit side by side.
- SWARM.md look (City build-out / Outside cleanup): whites, greys, glass, brushed and dark metal, no
  browns, real proportions, invented names only, no people, no real brands.
- SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111": additions only, never save, destroy only your
  own prefix, `Clearance(own_prefix=...)`, bug and cleanup passes listed in the hand-in.

What it builds (label prefix prmnx_, folder City/Paradise/RamenAlleys; engine shapes and existing
materials only, no new assets, nothing hidden, nothing saved):
Up to four ramen alleys, at most one per district, tried in this order: the Night Market (ring 3,
`outskirts_plan` "market"), Old Town (ring 2, "oldtown"), the Campus (ring 3, "campus"), then Music
Row (ring 3, "music"). Each alley is a narrow 18 m x 6.4 m lane found at run time inside a block of
that district (at least 6 m inside the block line, overlapping no plan road rectangle, flat traced
ground, nothing in the River Walk keep-out), checked with `Clearance.is_clear` over its whole
footprint and full height and claimed after it is built; a blocked or steep spot is skipped and
logged, and a district with no fitting spot logs that and moves on.

Each alley, all freestanding (no existing facade is ever touched):
- dressed stone paving on a structural slab that closes the low side down to the lowest traced
  ground, with a dark drain grate strip down the walking side;
- a row of three noodle stalls along one side: stone counter tops on dark-metal bodies with brass
  foot rails, five stools per stall (navy seat, steel rim, post, base disc, foot bar) each with a
  bowl setting (bowl, broth, noodle mound, herb) on the counter, a chopstick holder and sauce bottle
  per stall, a menu panel with pale menu lines on the counter front;
- kitchens behind the counters: steel back counters with a big stockpot (rim, lid, a soft steam
  column rising to a cone extraction hood and duct) and a smaller lidded pot, a hanging shelf with
  jars and tins on brackets, an ingredient crate; back walls in brushed steel below and dark metal
  above with a brass trim rail; glass-and-steel side dividers between stalls;
- a canopy roof (cream cloth underside, dark-metal slab) on four front posts with brass collars,
  a fascia beam with a warm glow strip and each stall's invented name lit on it, short noren cloth
  panels (cream, navy, red by stall) hanging from a rod over the counter, hanging paper lanterns
  under the fascia, a row of small warm bulbs under the canopy edge, and a lidded steam vent stack
  on the roof over each stall's hood;
- an entrance gate at the head of the lane: two posts, a beam with a brass trim strip, the alley's
  invented name lit on it, and three short cloth panels hanging at the walking side;
- three lantern posts down the open side with paper lanterns hanging from arms and sagging paper-
  lantern strings between their tops, flower troughs and a crate stack in the dead pockets at the
  lane ends, a litter bin in the west pocket, and two warm shadowless point lights.
A clear walking strip (about 1.9 m between the front posts and the stool row) stays free of furniture.
Invented names only (alleys: Lantern Noodle Alley, Ember Broth Lane, The Steam Alley, Moonlight
Noodle Row; stalls cycle Moon Noodle, Ember Broth, Quiet Ladle and nine more). No browns: counters
are dark metal and pale stone, seats navy, cloth cream/navy/red.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with prmnx_, and nothing
  else. It hides nothing (this job lists no hide-not-delete actors) and never moves, rotates,
  rescales, re-materials or edits any other job's actor.
- Materials are existing assets only, loaded before anything is destroyed, so a missing material
  stops the run with the old prmnx_ build intact. Repeated parts are instanced (one
  InstancedStaticMeshComponent actor per part, mesh and material); real point lights are two per
  alley and cast no shadows.
- Every piece stands on the checked deck (bases overlap the piece below by about 0.5 cm, never
  float) and no two visible surfaces share a height over the same ground.

Run in the live editor (PC session only):
    py "Scripts/par_ramen_alleys.py"
Log: par_ramen_alleys.txt next to this script. Safe to re-run: it destroys every prmnx_ actor first.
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

P = "prmnx_"
FOLDER = "City/Paradise/RamenAlleys"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
PD = "/Game/Bay/ParkDetail/"

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path was checked against unreal/Content.
MATS = {
    "slab": [PL + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "pave": [SF + "MI_SF_Paving", LX + "M_Lifex_PaverField"],
    "stone_pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "cloth_cream": [SF + "MI_SF_AwningCream"],
    "cloth_red": [SF + "MI_SF_AwningRed"],
    "cloth_navy": [LX + "M_Lifex_UmbNavy"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "lantern_paper": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "steam": [PL + "M_PLZ_Jet"],
    "broth": [LX + "M_Lifex_FlowerGold"],
    "noodle": [LX + "M_Lifex_UmbCream"],
    "herb": [LX + "M_Lifex_FruitGreen"],
    "crate": [LX + "M_Lifex_PlanterConcrete", PL + "M_PLZ_Concrete"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
}

ALLEY_NAMES = ["Lantern Noodle Alley", "Ember Broth Lane", "The Steam Alley", "Moonlight Noodle Row"]
STALL_NAMES = ["Moon Noodle", "Ember Broth", "Quiet Ladle", "Saffron Bowl", "Cinder Noodle",
               "Alder Steam", "The Jade Pot", "Smoke and Broth", "Wren Noodle", "Golden Ladle",
               "Fig and Steam", "Pepper Bowl"]
DISTRICT_ORDER = [("market", "the Night Market"), ("oldtown", "Old Town"),
                  ("campus", "the Campus"), ("music", "Music Row")]

ALLEY_L = 1800.0        # dressed lane length (local x)
ALLEY_W = 640.0         # dressed lane width (local y): stall row, stools, walking strip, posts
BLOCK_MARGIN = 600.0    # an alley stays this far inside its block line (off street and sidewalk)
FLAT_TOL = 60.0         # max ground spread under an alley footprint (cm)
ROAD_PAD = 100.0        # an alley must clear every plan carriageway rectangle by this much
ROOF_TOP = 360.0        # clearance/claim height above the deck (covers vent stacks and finials)

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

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
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM usage on the base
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


NO_SHADOW = ("pave", "glow", "steam", "jet", "bulb", "lantern", "wire", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue. An alley builds into its own Batch, merged
    only if it succeeds, so a failed alley keeps nothing."""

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
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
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

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (festoon wires are
        world-space segments between bulb points)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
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
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (along the lane), ly left, z up from oz (the deck flag top level).
    Parts take z0..z1 (bottom and top) unless named *c."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ site checks
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= 5.0:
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


def candidate_rect(cx, cy, yaw):
    """World rect of one alley footprint at (cx, cy). Only yaw 0 / 90 are used, so the lane runs
    along world x or world y and the rect is exact."""
    if yaw == 0.0:
        return (cx - ALLEY_L / 2.0, cx + ALLEY_L / 2.0, cy - ALLEY_W / 2.0, cy + ALLEY_W / 2.0)
    return (cx - ALLEY_W / 2.0, cx + ALLEY_W / 2.0, cy - ALLEY_L / 2.0, cy + ALLEY_L / 2.0)


def check_site(clear, block_rect, cx, cy, yaw):
    """(info, reason). info is (deck_top, low_z, claim_box) when the footprint is inside its
    block, off every road, out of the keep-out, on flat dry traced ground, and is_clear over
    the whole footprint up to ROOF_TOP above the deck."""
    x0, x1, y0, y1 = candidate_rect(cx, cy, yaw)
    bx0, bx1, by0, by1 = block_rect
    if x0 < bx0 + BLOCK_MARGIN or x1 > bx1 - BLOCK_MARGIN or y0 < by0 + BLOCK_MARGIN or y1 > by1 - BLOCK_MARGIN:
        return None, "outside block margin"
    if on_road(x0, x1, y0, y1):
        return None, "on a road rectangle"
    hl, hw = ALLEY_L / 2.0, ALLEY_W / 2.0
    local_pts = [(0.0, 0.0), (-hl + 40.0, -hw + 40.0), (hl - 40.0, -hw + 40.0),
                 (hl - 40.0, hw - 40.0), (-hl + 40.0, hw - 40.0)]
    zs = []
    for (lx_, ly_) in local_pts:
        qx, qy = rel(cx, cy, yaw, lx_, ly_)
        if keepout(qx, qy):
            return None, "inside the River Walk keep-out"
        z = land(clear, qx, qy)
        if z is None:
            return None, "no land (water or nothing under it)"
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return None, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}"
    top = max(zs) + 2.0
    low = min(zs)
    z0, z1 = low - 20.0, top + ROOF_TOP
    if not clear.is_clear(x0, x1, y0, y1, z0, z1):
        why = clear.blocked_by(x0, x1, y0, y1, z0, z1) or "blocked"
        return None, f"blocked by {why}"
    return (top, low, (x0, x1, y0, y1, z0, z1)), ""


# ------------------------------------------------------------------ deck
def laid_flags(f):
    """Individual dressing flags over the structural slab, each overlapping the slab 0.5 cm, so no
    two tops share a height; the tight joints show the dark slab beneath like wet stone joints."""
    nx = max(1, int(round(ALLEY_L / 100.0)))
    ny = max(1, int(round(ALLEY_W / 100.0)))
    fx, fy = ALLEY_L / nx, ALLEY_W / ny
    for i in range(nx):
        for j in range(ny):
            lx = -ALLEY_L / 2.0 + fx * (i + 0.5)
            ly = -ALLEY_W / 2.0 + fy * (j + 0.5)
            f.box("flag", "pave", lx, ly, -3.5, 0.5, fx - 3.0, fy - 3.0)
    bump("paving flags", nx * ny)


# ------------------------------------------------------------------ small pieces (alley frame f)
def stool(f, x):
    """One counter stool at (x, -42): navy seat on a steel rim, post, base disc buried in the flags,
    and a foot bar reaching toward the counter, joined into the post."""
    y = -42.0
    f.cyl("stool_seat", "cloth_navy", x, y, 62.0, 67.0, 19.0)
    f.cyl("stool_rim", "steel", x, y, 60.0, 62.5, 20.0)
    f.cyl("stool_post", "black", x, y, 8.0, 62.0, 3.5)
    f.cyl("stool_base", "dark_metal", x, y, -1.0, 8.0, 16.0)
    f.box("stool_footbar", "steel", x, y + 10.0, 20.0, 24.0, 30.0, 16.0)   # y centre -32: into the post
    bump("stools")


def bowl_setting(f, x):
    """A bowl on the counter top (z 106) in front of a stool: bowl buried 0.5 cm in the top, broth
    0.5 cm above its rim, a noodle mound sunk in the broth and a herb garnish sunk in the mound."""
    f.cyl("bowl", "black", x, 30.0, 105.5, 111.5, 11.0)
    f.cyl("broth", "broth", x, 30.0, 110.5, 112.0, 9.5)
    f.ell("noodles", "noodle", x, 30.0, 112.3, 7.0, 7.0, 2.2)
    f.ell("herb_top", "herb", x + 3.0, 27.0, 114.0, 3.0, 3.0, 1.8)
    bump("bowl settings")


def flower_trough(f, rng, x, y, width=200.0):
    """A stone flower trough in a lane-end pocket: body, a lip overlapping it, soil below the lip
    top, clipped leaf balls sunk in the soil and alternating blooms."""
    tf = f.sub(x, y, 0.0)
    tf.box("trough_body", "planter", 0.0, 0.0, 0.0, 38.0, 36.0, width)
    tf.box("trough_lip", "stone_trim", 0.0, 0.0, 37.5, 44.0, 44.0, width + 8.0)
    tf.box("trough_soil", "soil", 0.0, 0.0, 40.0, 43.5, 28.0, width - 16.0)
    n = 4
    for i in range(n):
        u = -width / 2.0 + 25.0 + (width - 50.0) * i / (n - 1)
        tf.ell("trough_leaf", "shrub", rng.uniform(-4.0, 4.0), u, 52.0, 17.0, 17.0, 13.0)
        if i % 2 == 0:
            tf.ell("trough_flower", "flower_red" if (i // 2) % 2 else "flower_white",
                   0.0, u, 60.0, 6.5, 6.5, 5.5)
    bump("flower troughs")


def crate_stack(f, x, y):
    """Two grey ingredient crates stacked with a 0.5 cm overlap, greens mounded in the top one."""
    f.box("crate_low", "crate", x, y, -1.0, 34.0, 52.0, 52.0)
    f.box("crate_up", "crate", x + 5.0, y - 4.0, 33.5, 66.0, 44.0, 44.0)
    f.ell("crate_greens", "herb", x + 5.0, y - 4.0, 68.0, 16.0, 16.0, 8.0)   # sunk 6 cm into the top crate
    bump("crate stacks")


def waste_bin(f, x, y):
    """A dark-metal litter bin in the west pocket: body buried in the flags, steel rim, lid above."""
    f.cyl("bin_body", "dark_metal", x, y, -1.0, 82.0, 25.0)
    f.cyl("bin_rim", "steel", x, y, 78.0, 84.0, 27.0)
    f.cyl("bin_lid", "black", x, y, 83.0, 94.0, 28.0)
    bump("bins")


def lantern_post(f, x, y):
    """A lantern post on the open side: stepped base, pole, brass collar, finial, and an arm toward
    the lane (local +y) with a paper lantern hanging from a cord joined into both arm and lantern.
    Returns the finial top point (local) for the paper-lantern strings."""
    f.cyl("lamp_base", "black", x, y, -1.0, 10.0, 14.0)
    f.cyl("lamp_base", "black", x, y, 10.0, 28.0, 10.0)
    f.cyl("lamp_pole", "black", x, y, 26.0, 292.0, 5.5)
    f.cyl("lamp_collar", "brass", x, y, 282.0, 290.0, 8.0)
    f.cyl("lamp_finial", "brass", x, y, 292.0, 306.0, 3.0)
    f.rod("lamp_arm", "dark_metal", x, y + 27.0, 288.0, 62.0, 3.5, roll=90.0)   # joins into the pole
    f.cyl("lamp_cord", "wire", x, y + 55.0, 262.0, 290.0, 0.8)
    f.ell("paper_lantern", "lantern_paper", x, y + 55.0, 245.0, 15.0, 15.0, 19.0)  # top 264, into the cord
    f.cyl("lant_cap", "black", x, y + 55.0, 262.0, 266.0, 6.0)
    f.cyl("lant_cap", "black", x, y + 55.0, 223.0, 227.0, 6.0)                     # into the lantern foot
    bump("lantern posts")
    return (x, y, 302.0)


def paper_festoon(f, p0, p1, sag=55.0, step=210.0):
    """A sagging wire between two frame-local points with glowing paper lanterns hanging from it.
    Each lantern cord runs from inside the wire down into the lantern top; nothing floats."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)))
    wpts = [f.world(px, py) + (f.oz + pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        f.cyl("fst_cord", "wire", p[0], p[1], p[2] - 16.0, p[2] + 0.5, 0.7)
        f.ell("fst_lantern", "lantern_paper" if i % 2 == 0 else "bulb_amber",
              p[0], p[1], p[2] - 30.0, 13.0, 13.0, 16.0)   # top at p-14, into the cord
    bump("paper lantern spans")
    bump("paper lanterns", max(0, len(pts) - 2))


# ------------------------------------------------------------------ the stall row
def stall(name, cx, i, f, tag):
    """One noodle stall (540 cm of the row): kitchen, counter, stools, canopy fittings and vent."""
    cloth_mk = ("cloth_cream", "cloth_navy", "cloth_red")[(i + tag) % 3]   # rotation varies per alley
    # back wall: brushed steel below, dark metal above, brass trim rail proud of the seam
    f.box("back_wall_low", "steel", cx, 268.0, -1.0, 110.0, 540.0, 8.0)     # butts the upper panel at z 110
    f.box("back_wall_up", "dark_metal", cx, 268.0, 110.0, 260.5, 540.0, 8.0)
    f.box("back_trim", "brass", cx, 261.0, 106.0, 112.0, 520.0, 8.0)      # y 257..265, into the wall face
    # kitchen back counter and its steel top (top overlaps the body 0.5 cm)
    f.box("kitchen_body", "dark_metal", cx, 224.0, -1.0, 88.5, 520.0, 68.0)
    f.box("kitchen_top", "steel", cx, 223.0, 88.0, 94.0, 536.0, 78.0)
    # hanging shelf on brackets into the back wall, jars and a tin sitting in it
    f.box("shelf", "steel", cx, 246.0, 166.0, 172.0, 480.0, 40.0)         # y 226..266, into the wall
    for bx in (-180.0, 180.0):
        f.box("shelf_bracket", "dark_metal", cx + bx, 253.0, 158.0, 166.5, 6.0, 22.0)
    for off, jtop in ((-180.0, 187.0), (-90.0, 180.0), (120.0, 191.0), (195.0, 182.0)):
        f.cyl("shelf_jar", "bottle", cx + off, 244.0, 171.5, jtop, 5.0)    # feet in the shelf, varied heights
    f.box("shelf_tin", "steel", cx + 30.0, 244.0, 171.5, 183.0, 12.0, 12.0)
    # utensil rail under the shelf, strapped to the back wall, three ladles hanging from it
    f.rod("utensil_rail", "steel", cx, 250.0, 148.0, 440.0, 1.2, pitch=90.0)
    for off in (-210.0, 210.0):
        f.rod("rail_strap", "steel", cx + off, 257.0, 148.0, 14.0, 1.1, roll=90.0)   # y 250..264, into wall+rail
    for off in (-100.0, 0.0, 100.0):
        f.box("ladle_handle", "steel", cx + off, 250.0, 118.0, 149.0, 3.0, 3.0)      # top into the rail
        f.ell("ladle_cup", "steel", cx + off, 248.0, 116.0, 6.0, 6.0, 4.0)           # top into the handle
    # big stockpot with rim and lid, a steam column rising to the extraction hood and duct
    f.cyl("stockpot", "steel", cx - 150.0, 208.0, 93.5, 116.0, 19.0)
    f.cyl("pot_rim", "dark_metal", cx - 150.0, 208.0, 114.0, 118.0, 20.0)
    f.cyl("pot_lid", "steel", cx - 150.0, 208.0, 117.5, 120.0, 17.0)
    for (rr, zz, dx) in ((13.0, 124.0, -150.0), (10.0, 135.0, -143.0), (7.5, 145.0, -136.0)):
        f.ell("pot_jet", "steam", cx + dx, 208.0, zz, rr, rr, 5.0)        # flat overlapping puffs, drifting as they rise
    f.cone("hood_cone", "dark_metal", cx - 150.0, 208.0, 178.0, 208.0, 40.0)
    f.cyl("hood_duct", "steel", cx - 150.0, 208.0, 206.0, 258.0, 8.0)      # top into the canopy cloth
    # smaller lidded pot with one soft steam puff sunk in its lid
    f.cyl("side_pot", "steel", cx + 130.0, 218.0, 93.5, 110.0, 13.0)
    f.cyl("side_pot_lid", "dark_metal", cx + 130.0, 218.0, 109.5, 112.0, 11.0)
    f.ell("pot_jet", "steam", cx + 132.0, 218.0, 115.0, 7.0, 7.0, 5.0)
    # ingredient crate on the back counter, greens mounded in it
    f.box("ing_crate", "crate", cx + 205.0, 210.0, 93.5, 111.0, 44.0, 44.0)
    f.ell("crate_greens", "herb", cx + 205.0, 210.0, 113.0, 15.0, 15.0, 7.0)
    # front counter: kick plate proud of the body, pale stone top overlapping the body, brass foot rail
    f.box("counter_body", "dark_metal", cx, 42.0, -1.0, 98.5, 540.0, 60.0)
    f.box("counter_kick", "black", cx, 8.0, 0.0, 16.0, 520.0, 10.0)        # y 3..13, into the body front
    f.box("counter_top", "stone_pale", cx, 40.0, 98.0, 106.0, 540.0, 80.0)   # butts its neighbours at the divisions
    f.rod("foot_rail", "brass", cx, -4.0, 28.0, 470.0, 2.5, pitch=90.0)
    for bx in (-180.0, 180.0):
        f.box("rail_bracket", "dark_metal", cx + bx, 4.0, 24.0, 32.0, 5.0, 18.0)   # y -5..13, into body+rail
    # steel rubbing strip along the counter front, below the menu panel
    f.box("counter_strip", "steel", cx, 9.0, 33.0, 37.0, 500.0, 8.0)      # y 5..13, proud of the body front
    # menu panel on the counter front with three pale menu lines sunk in its face
    f.box("menu_board", "black", cx, 10.0, 42.0, 86.0, 210.0, 6.0)         # y 7..13, into the body front
    for lz in (52.0, 62.0, 72.0):
        f.box("menu_line", "stone_trim", cx - 10.0, 6.0, lz, lz + 2.5, 150.0, 4.0)   # faces at y 4
    # chopstick holder and sauce bottle on the counter top, feet buried 0.5 cm in it
    f.cyl("stick_holder", "black", cx + 228.0, 58.0, 105.5, 117.0, 5.0)
    f.cyl("sauce_bottle", "bottle", cx - 232.0, 60.0, 105.5, 116.0, 3.5)
    # stools and the bowls in front of them
    for off in (-200.0, -100.0, 0.0, 100.0, 200.0):
        stool(f, cx + off)
        bowl_setting(f, cx + off)
    # noren cloth over the counter: rod along the stall, carried by two straps back into the fascia
    # (fascia back face y -100), four panels hanging from the rod with gaps between them
    f.rod("noren_rod", "dark_metal", cx, -78.0, 238.0, 510.0, 1.6, pitch=90.0)
    for off in (-245.0, 245.0):
        f.rod("noren_strap", "dark_metal", cx + off, -89.0, 238.0, 30.0, 1.4, roll=90.0)   # y -104..-74
    for off in (-190.0, -65.0, 60.0, 185.0):
        f.box("noren", cloth_mk, cx + off, -78.0, 196.0, 239.0, 110.0, 2.5)   # top into the rod
        f.box("noren_hem", cloth_mk, cx + off, -78.0, 196.0, 201.0, 110.0, 4.0)   # weighted bottom hem
    # two paper lanterns hanging under the fascia, cords into fascia and lantern tops
    for off in (-165.0, 165.0):
        f.cyl("hang_cord", "wire", cx + off, -109.0, 227.0, 240.0, 0.8)
        f.ell("hang_lantern", "lantern_paper" if off < 0 else "bulb_amber",
              cx + off, -109.0, 214.0, 12.5, 12.5, 15.0)
        f.cyl("hang_cap", "black", cx + off, -109.0, 227.0, 230.0, 5.0)
    # lit stall name on the fascia front face (face at y -118; text 0.9 cm proud of it) and glow sill
    f.box("fascia_glow", "glow_warm", cx, -110.0, 236.0, 239.0, 460.0, 20.0)
    f.text(f"stall_sign_{tag}_{i}", name.upper(), cx, -118.9, 251.0, 13.0, (255, 226, 186), yaw=-90.0)
    # roof steam vent over the hood line: stack into the roof slab, collar, cap rod, cap and finial
    f.cyl("vent_stack", "steel", cx - 150.0, 208.0, 273.0, 326.0, 9.0)
    f.cyl("vent_collar", "dark_metal", cx - 150.0, 208.0, 274.0, 282.0, 12.0)
    f.cyl("vent_rod", "steel", cx - 150.0, 208.0, 326.0, 331.0, 2.0)
    f.cyl("vent_cap", "dark_metal", cx - 150.0, 208.0, 330.0, 336.0, 16.0)
    f.cyl("vent_finial", "brass", cx - 150.0, 208.0, 336.0, 341.0, 3.0)
    bump("stalls")


def stall_row(f, stall_names, tag):
    """The three-stall row: dividers, fascia, canopy roof, front posts and the bulb row, with the
    three stalls between them. Built as one freestanding row, touching no existing building."""
    for dx in (-807.0, -270.0, 270.0, 807.0):
        f.box("divider_low", "steel", dx, 168.0, -1.0, 145.0, 6.0, 192.0)        # y 72..264
        f.box("divider_glass", "glass", dx, 168.0, 144.5, 238.0, 4.0, 192.0)
        f.box("divider_post", "dark_metal", dx, 76.0, 144.5, 238.0, 7.0, 8.0)
        f.box("divider_post", "dark_metal", dx, 260.0, 144.5, 238.0, 7.0, 8.0)
        f.box("divider_rail", "dark_metal", dx, 168.0, 236.0, 244.0, 8.0, 196.0)
    for i, cx in enumerate((-540.0, 0.0, 540.0)):
        stall(stall_names[i], cx, i, f, tag)
    # fascia beam along the canopy front, brass trim strip on its bottom front edge, roof slabs
    f.box("fascia", "dark_metal", 0.0, -109.0, 238.0, 264.0, 1660.0, 18.0)        # y -118..-100
    f.box("fascia_trim", "brass", 0.0, -109.0, 238.0, 243.0, 1660.0, 20.0)
    f.box("roof_cloth", "cloth_cream", 0.0, 82.5, 254.5, 260.5, 1600.0, 345.0)    # y -90..255 underside
    f.box("roof_slab", "dark_metal", 0.0, 81.5, 260.0, 274.0, 1670.0, 393.0)      # y -115..278
    # front posts (at the stall divisions and row ends, clear of every stool), bases in the flags,
    # tops into the fascia, brass collars below the fascia
    for px in (-810.0, -270.0, 270.0, 810.0):
        f.cyl("front_post", "dark_metal", px, -108.0, -1.0, 258.0, 5.0)
        f.cyl("front_post_base", "black", px, -108.0, -1.0, 8.0, 12.0)
        f.cyl("front_post_collar", "brass", px, -108.0, 230.0, 240.0, 7.5)
    # a row of small warm bulbs on cords under the canopy front edge, over the counter
    for bx in range(-760, 761, 95):
        f.cyl("canopy_cord", "wire", float(bx), -88.0, 248.0, 255.0, 0.6)         # top into the cloth
        f.ell("canopy_bulb", "bulb_warm", float(bx), -88.0, 246.0, 3.0, 3.0, 4.0)  # top into the cord
    bump("canopy bulb rows")


def entrance_gate(f, alley_name, tag):
    """The alley gate at the head (local x -870): two posts clear of the stall row and the roof
    slab, a beam with brass trim and the lit alley name facing the lane head, and three short
    cloth panels hanging at the walking side (bottoms at 207 cm, over head height)."""
    for gy in (-285.0, 250.0):
        f.cyl("gate_post", "dark_metal", -870.0, gy, -1.0, 268.0, 6.0)
        f.cyl("gate_base", "black", -870.0, gy, -1.0, 9.0, 13.0)
        f.cyl("gate_cap", "brass", -870.0, gy, 266.0, 274.0, 8.0)
    f.box("gate_beam", "dark_metal", -870.0, -17.5, 238.0, 266.0, 12.0, 545.0)
    f.box("gate_trim", "brass", -870.0, -17.5, 236.0, 242.0, 14.0, 545.0)   # front face x -877
    for k, gy in enumerate((-245.0, -185.0, -125.0)):
        mk = "cloth_red" if k == 1 else "cloth_cream"
        f.box("gate_cloth", mk, -870.0, gy, 207.0, 239.0, 3.0, 48.0)          # top into the beam
        f.box("gate_cloth_hem", mk, -870.0, gy, 207.0, 212.0, 4.5, 48.0)      # weighted bottom hem
    # text sits 0.9 cm in front of the beam's -x face (face at x -876), above the trim strip
    f.text(f"gate_sign_{tag}", alley_name.upper(), -876.9, -17.5, 252.0, 16.0, (255, 226, 186), yaw=180.0)
    bump("entrance gates")


# ------------------------------------------------------------------ one alley
def build_alley(b, cx, cy, yaw, top, low, alley_name, stall_names, rng, tag):
    """Queue one whole alley into batch b (the caller checked and claimed the footprint)."""
    f = Frame(b, cx, cy, top, yaw)
    f.box("deck_slab", "slab", 0.0, 0.0, (low - top) - 20.0, -3.0, ALLEY_L, ALLEY_W)
    laid_flags(f)
    # drain grate strip down the walking side, segments butt-jointed over the flags
    for dx in range(-800, 801, 100):
        f.box("drain", "dark_metal", float(dx), -200.0, -2.0, 1.2, 92.0, 14.0)
    stall_row(f, stall_names, tag)
    entrance_gate(f, alley_name, tag)
    tops = [lantern_post(f, px, -285.0) for px in (-780.0, 0.0, 780.0)]
    paper_festoon(f, tops[0], tops[1])
    paper_festoon(f, tops[1], tops[2])
    flower_trough(f, rng, 848.0, 205.0, width=200.0)    # east pocket, behind the row end
    flower_trough(f, rng, -848.0, 95.0, width=200.0)    # west pocket, clear of the gate post
    crate_stack(f, 855.0, 45.0)
    waste_bin(f, -838.0, 278.0)
    f.light(f"alley_light_{tag}_a", -400.0, -160.0, 240.0, 130.0, 700.0, (255, 196, 130))
    f.light(f"alley_light_{tag}_b", 400.0, -40.0, 235.0, 130.0, 700.0, (255, 206, 140))
    bump("alleys")


def try_block(b, clear, block, district_label, alley_name, stall_names, tag):
    """Try the block's candidate alley spots (seeded shuffle of a 9 m grid, both lane directions).
    On the first fit, build into a local batch, claim the footprint and merge. Returns the alley
    centre, or None (with the skip reasons logged)."""
    bx0, bx1, by0, by1 = OP.block(block)
    rect = (bx0, bx1, by0, by1)
    bcx, bcy = (bx0 + bx1) / 2.0, (by0 + by1) / 2.0
    cands = []
    for yaw in (0.0, 90.0):
        for along in (-2700.0, -1800.0, -900.0, 0.0, 900.0, 1800.0, 2700.0):
            for across in (-2700.0, -1800.0, -900.0, 0.0, 900.0, 1800.0, 2700.0):
                if yaw == 0.0:
                    cands.append((bcx + along, bcy + across, yaw))
                else:
                    cands.append((bcx + across, bcy + along, yaw))
    random.Random(OP.seed(block) + 749).shuffle(cands)
    reasons = {}
    for (cx, cy, yaw) in cands:
        info, reason = check_site(clear, rect, cx, cy, yaw)
        if info is None:
            reasons[reason] = reasons.get(reason, 0) + 1
            continue
        top, low, claim_box = info
        local = Batch()
        snap = dict(COUNT)
        rng = random.Random(OP.seed(block) + 7490 + tag)
        try:
            build_alley(local, cx, cy, yaw, top, low, alley_name, stall_names, rng, tag)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"alley FAILED on {block} ({district_label}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            return None
        clear.claim(*claim_box)
        b.merge(local)
        log(f"built '{alley_name}' on {block} ({district_label}) at ({cx:.0f}, {cy:.0f}), "
            f"deck {top:.0f}, yaw {yaw:.0f}; stalls: {', '.join(stall_names)}")
        return (cx, cy)
    summary = ", ".join(f"{k} x{v}" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1]))
    log(f"skip {block} ({district_label}): no alley fitted ({summary or 'no candidates'})")
    return None


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)
    stall_idx = 0
    for district, district_label in DISTRICT_ORDER:
        if len(built) >= len(ALLEY_NAMES):
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        alley_name = ALLEY_NAMES[len(built)]
        stall_names = [STALL_NAMES[(stall_idx + k) % len(STALL_NAMES)] for k in range(3)]
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            at = try_block(batch, clear, block, district_label, alley_name, stall_names, len(built) + 1)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                stall_idx += 3
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district_label}: no block had room for a ramen alley")
    batch.flush()
    log(f"alleys built: {len(built)}/{len(ALLEY_NAMES)} " +
        (", ".join(f"'{ALLEY_NAMES[i]}' on {bl} ({d})" for i, (d, bl, _, _) in enumerate(built)) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("No district had a clear 18 m x 6.4 m spot for a ramen alley right now; nothing built.")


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
