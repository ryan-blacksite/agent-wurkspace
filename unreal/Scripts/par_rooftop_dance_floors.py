"""par_rooftop_dance_floors: Rooftop dance floors on the club district (job 874 of the office swarm).

SWARM.md job table, row 874, word for word:
"| 874 | `par_rooftop_dance_floors` | Rooftop dance floors on the club district: lit dance floors, a
DJ stage, lounges and a bar along the rail | `prdfx_` | `City/Paradise/RooftopDanceFloors` |  | open |"

The club district, read from SWARM.md's own themes (section 36 "The Strip" and "Themes for 35, 37, 38
and 39, the Neon District"): the Strip (south district, rows S4/S5 either side of its boulevard, with
"a few low lit malls and clubs between" the hotels) and the Neon District on the east pad ("Clubs ...
a hotel with a rooftop pool club, lounges. It should glow the most of any district after the Strip").
Those are the two club districts, and they are the same two par_rooftop_dj_decks.py (job 635) built
its rooftop clubs on; this job puts smaller, dance-floor-first floors on roofs that job did not dress.

Governing rules (RULES.md "City build-out rules", SWARM.md top utopia note and the paradise add-only
rules): additions only, never move/hide/delete anything built, destroy only own-prefix actors,
city_clear.Clearance before every piece, stand on the traced roof, invented names, no people, no real
brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces, no final pass.

What it builds (label prefix prdfx_, folder City/Paradise/RooftopDanceFloors; existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four rooftop dance floors, two on Strip hotel roofs (osoux_/stix_ slabs over the S4/S5
  blocks) and two on Neon District tower roofs (bxet_/neix_ slabs on the east pad blocks SW/SE/NW,
  never the NE globe block). Roofs are found at run time the way par_rooftop_dj_decks.py finds them:
  a lattice trace over the club-district blocks keeping flat points at least 14 m over the street/lot
  datum on a host building actor (6 of 8 neighbours level within 60 cm on the same actor), tallest
  first. A deck spot (22x16 m down to 18x13 m, yaw 0 then 90) is then validated at the candidate
  centre: a dense trace grid over the whole deck plus a 2 m ring outside it must land on the same
  host roof actor at the one height (parapets, penthouses, plant and slab edges reject the spot);
  city_clear.Clearance must be clear over the footprint with a 4 m margin; and no already-dressed
  roof piece (hangout/amenity/night/paradise prefixes, including job 635's pdjx_ rooftop clubs)
  may sit within 4 m of it. One floor per roof, floors at least 80 m apart. Everything not
  validated is skipped and logged; a floor that fails mid-build is kept whole or not at all.
- Each floor, on a jointed stone paver deck with a granite border on a screed (tops offset so nothing
  is coplanar): a glass balustrade round the edge (gate gap on the east rail, gate posts with warm
  cap lights); a lit dance floor in the middle (pale tiles, warm seams one way and
  the floor's neon colour the other, dark edge trims, neon nosing on the plinth faces);
  a DJ stage at the west end (riser deck with a neon nosing, counter with a lit front panel, two
  platters and a mixer on its top, stools behind it, a back glow wall with the venue's lit invented
  name, two speaker stacks on the riser angled in at the dancers);
  a bar along the north rail (granite pad, counter with stools, brass footrail and taps facing the
  floor, a menu board standing on the counter, back shelves of lit bottles against a warm glow
  panel on feet, a canopy on posts with pendants and a lit fascia name facing the dancers);
  lounge seating (two sofa-and-coffee-table groups along the south rail facing the floor, one
  west-facing group at the east end by the gate);
  stone planters with shrubs in the four corners; festoon poles with sagging string-light wires
  round the dance floor; two low warm point lights per floor (no shadows, capped). No people,
  no real brands, no browns.

Run in the live editor (PC session only, after jobs 36 out_south, 81 strip_infill, 43
bayx_east_towers and 635 par_rooftop_dj_decks have run):
    py "Scripts/par_rooftop_dance_floors.py"
Log: par_rooftop_dance_floors.txt next to this script. Safe to re-run.
Model: Muse Ember 1.1 Free
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "prdfx_"
FOLDER = "City/Paradise/RooftopDanceFloors"

PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first. All paths verified under unreal/Content/ on this branch.
MATS = {
    "pave": [PLZ + "M_PLZ_Stone"],
    "border": [RB + "M_RB_PathGranite"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "charcoal": [PLZ + "M_PLZ_StoneDark"],
    "black": [SF + "M_SF_BlackMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": [SH + "M_SHOP_WarmGlass"],
    "amber": [SF + "M_SF_Amber"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [SF + "M_SF_PlasterNavy"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [LX + "M_Lifex_Leaf"],
    "leafb": [LX + "M_Lifex_LeafA"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAMES = ["PULSE ROOF", "AFTERGLOW DECK", "SKYSTEP CLUB", "VELVET ORBIT"]
BAR_NAMES = ["THE HIGH POUR", "STATIC AND TONIC", "ORBIT BAR", "THE GLOW COUNTER"]
NEONS = ["neon_pink", "neon_cyan", "neon_amber", "glow_cool"]

SIZES = [(2200.0, 1600.0), (2000.0, 1450.0), (1800.0, 1300.0)]   # deck (w along stage axis, d across)
STEP = 1000.0              # candidate lattice (10 m) over the club-district blocks
ROOF_MIN_UP = 1400.0       # roof at least 14 m over the street/lot datum (par_rooftop_dj_decks rule)
FLAT_TOL = 60.0            # flat-test and support-grid height tolerance (cm)
FLAT_R = 320.0             # neighbour sampling radius for the flat test
FLAT_NEED = 6              # of the 8 neighbours
MARGIN = 400.0             # keep 4 m clear of roof plant, parapets, cores and hatches
CHECK_H = 600.0            # clearance height over the roof (tallest piece: DJ wall cap at roof + ~362)
MIN_SEP = 8000.0           # dance floors at least 80 m apart
MAX_FLOORS = 4
MAX_PER_AREA = 2
MAX_LIGHTS = 8             # two per floor
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

STRIP_PREFIXES = ("osoux_", "stix_")     # out_south hotels/clubs and strip_infill on the Strip
NEON_PREFIXES = ("bxet_", "neix_")       # bayx_east_towers and neon_infill on the east pad
# Roof pieces from earlier hangout/amenity/night/paradise jobs: a dance floor never lands within
# 4 m of one (job 635's pdjx_ rooftop clubs first: this job fills the roofs they did not take).
DRESSED_PREFIXES = (
    "pdjx_", "pdvx_", "pjrfx_", "prcx_", "prgx_", "prkx_", "prwbx_", "prtx_", "prtkx_", "prhdx_",
    "pebrx_", "pbgx_", "pisx_", "pskx_", "hrtx_", "hstx_", "hnex_", "hr3rx_", "hupx_", "hfsx_",
    "amupx_", "amnwx_", "amfsx_", "amdtx_", "nl334x_", "nl337x_", "nr3lx_", "rtopx_",
)

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
_IGN = []

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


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
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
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
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prdfx_ actor to clean up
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
    return a


NO_SHADOW = ("glass", "roofglass", "warm", "bulb", "amber", "bottle", "leaf", "glow", "neon")


class Batch:
    """Queues instances by (part label, mesh, material key, no_shadow); flush() makes one ISM actor per queue.
    A dance floor builds into its own Batch, merged only when the whole floor succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, no_shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, zc, its axis along local z before the turn."""
        if min(r, length) < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (label, mesh, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, not no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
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
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx along the floor, ly across) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the dance floor (DJ stage at -lx), ly across, z absolute world heights.
    box()/cyl() take bottom/top heights; ell() and light() take a centre height."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


def world_bbox(cx, cy, yaw, w, d):
    """(x0, x1, y0, y1) of a w x d footprint centred at cx, cy and turned by yaw."""
    r = math.radians(yaw)
    ex = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    ey = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ roof finding (par_rooftop_dj_decks' method)
def roof_at(clear, x, y):
    """(top z, actor label) under x, y, looking past HLOD stand-ins and hidden actors from the sky."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        if "HLOD" in label or "HLOD" in actor.get_class().get_name():
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)   # a hidden old building: look through it, never stand on it
            continue
        return t[5].z, label
    return None, ""


def _frange(a, b, s):
    out = []
    v = a
    while v <= b:
        out.append(v)
        v += s
    return out


def scan_rect(clear, x0, x1, y0, y1, prefixes, datum, what):
    """Flat host-roof points over one rect: a 10 m lattice, points at least ROOF_MIN_UP over datum
    whose 8 neighbours at FLAT_R are level within FLAT_TOL on the same actor. Returns [(z, x, y, host)]."""
    cands = []
    for gx in _frange(x0, x1, STEP):
        for gy in _frange(y0, y1, STEP):
            if keepout(gx, gy):
                continue
            z, who = roof_at(clear, gx, gy)
            if z is None or z < datum + ROOF_MIN_UP or not who.startswith(prefixes):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, gx + FLAT_R * math.cos(a), gy + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and wn == who:
                    good += 1
            if good >= FLAT_NEED:
                cands.append((z, gx, gy, who))
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"{what}: {len(cands)} flat roof points at least {ROOF_MIN_UP:.0f} cm over datum")
    return cands


def datum_of(clear, block):
    """Street datum for one Strip block: the lower-quartile traced ground inside it (streets sit lowest)."""
    x0, x1, y0, y1 = OP.block(block)
    zs = []
    for gx in _frange(x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, STEP * 2):
        for gy in _frange(y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP, STEP * 2):
            z = clear.ground(gx, gy)
            if z is not None and z > -6000.0:
                zs.append(z)
    if not zs:
        return None
    zs.sort()
    return zs[len(zs) // 4]


def dressed_boxes(clear):
    """[(box, label)] for every visible static-mesh component of an earlier dressed-roof job."""
    out = []
    for a in clear.eas.get_all_level_actors():
        label = a.get_actor_label()
        if not label or label.startswith(P) or not label.startswith(DRESSED_PREFIXES):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            out.append(((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z), label))
    return out


def dressed_near(dressed, x0, x1, y0, y1, z0, z1):
    """Label of an already-dressed roof piece overlapping the box grown by MARGIN, or None."""
    q = (x0 - MARGIN, x1 + MARGIN, y0 - MARGIN, y1 + MARGIN, z0, z1)
    for (b, label) in dressed:
        if CC._boxes_overlap(q, b):
            return label
    return None


def support_ok(clear, cx, cy, yaw, w, d, z, host):
    """Dense trace grid over a w x d deck plus a 2 m ring outside it: every sample must land on the
    same host roof actor at the one height, so parapet tops, plant bases and slab edges also reject.
    Ring samples first (a spot near a slab edge fails there, fast), then the interior grid."""
    hw, hd = w / 2.0, d / 2.0
    ap = 200.0
    pts = []
    for i in range(9):
        t = i / 8.0
        pts.append((-hw - ap + (w + 2 * ap) * t, -hd - ap))
        pts.append((-hw - ap + (w + 2 * ap) * t, hd + ap))
        pts.append((-hw - ap, -hd - ap + (d + 2 * ap) * t))
        pts.append((hw + ap, -hd - ap + (d + 2 * ap) * t))
    nx = max(2, int(round(w / 200.0)))
    ny = max(2, int(round(d / 200.0)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            pts.append((-hw + w * i / nx, -hd + d * j / ny))
    for (lx, ly) in pts:
        wx, wy = rel(cx, cy, yaw, lx, ly)
        zn, wn = roof_at(clear, wx, wy)
        if zn is None or abs(zn - z) > FLAT_TOL or wn != host:
            return False
    return True


def pick_spots(clear, dressed, cands, want, centres):
    """Centre-out validation of roof candidates into deck spots: [(z, x, y, yaw, w, d, host)].
    Tallest candidates first; sizes largest first; yaw 0 then 90 (axis-aligned roofs)."""
    picks = []
    for (z, x, y, who) in cands:
        if len(picks) >= want:
            break
        if any(math.hypot(x - px, y - py) < MIN_SEP for (px, py) in centres):
            continue
        if any(math.hypot(x - p[1], y - p[2]) < MIN_SEP for p in picks):
            continue
        done = False
        for (w, d) in SIZES:
            if done:
                break
            for yaw in (0.0, 90.0):
                if not support_ok(clear, x, y, yaw, w, d, z, who):
                    continue
                bx0, bx1, by0, by1 = world_bbox(x, y, yaw, w, d)
                if not clear.is_clear(bx0, bx1, by0, by1, z + 2.0, z + CHECK_H, MARGIN,
                                      what=f"dance floor deck at ({x:.0f},{y:.0f},{z:.0f})"):
                    continue
                bad = dressed_near(dressed, bx0, bx1, by0, by1, z, z + CHECK_H)
                if bad is not None:
                    log(f"skip deck at ({x:.0f},{y:.0f}) on {who}: roof already dressed by {bad}")
                    continue
                picks.append((z, x, y, yaw, w, d, who))
                done = True
                break
    return picks


# ------------------------------------------------------------------ small builders
def _rail_run(f, tag, p0, p1, deck, posts_done):
    """One straight balustrade run: posts (deduped at corners), shoe, glass pane and steel top rail
    per bay. Built in the floor frame (lx, ly), so runs are axis-aligned in local space."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if ln < 1.0:
        return
    n = max(1, int(round(ln / 180.0)))
    pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
    for (x, y) in pts:
        key = (round(x), round(y))
        if key not in posts_done:
            f.box(f"{tag}_post", "darkmetal", x, y, deck, deck + 106.0, 6.0, 6.0)
            posts_done.add(key)
    for a, b in zip(pts[:-1], pts[1:]):
        if abs(b[0] - a[0]) > abs(b[1] - a[1]):      # run along lx
            x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
            if x1 - x0 < 4:
                continue
            f.box(f"{tag}_shoe", "darkmetal", (x0 + x1) / 2.0, a[1], deck, deck + 13.0, x1 - x0, 8.0)
            f.box(f"{tag}_glass", "roofglass", (x0 + x1) / 2.0, a[1], deck + 13.0, deck + 106.0, x1 - x0, 1.4)
            f.box(f"{tag}_top", "steel", (x0 + x1) / 2.0, a[1], deck + 106.0, deck + 113.0, x1 - x0, 9.0)
        else:                                        # run along ly
            y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
            if y1 - y0 < 4:
                continue
            f.box(f"{tag}_shoe", "darkmetal", a[0], (y0 + y1) / 2.0, deck, deck + 13.0, 8.0, y1 - y0)
            f.box(f"{tag}_glass", "roofglass", a[0], (y0 + y1) / 2.0, deck + 13.0, deck + 106.0, 1.4, y1 - y0)
            f.box(f"{tag}_top", "steel", a[0], (y0 + y1) / 2.0, deck + 106.0, deck + 113.0, 9.0, y1 - y0)


def glass_rail(f, tag, hw, hd, deck):
    """Glass balustrade inset 60 cm from the deck edge, on the paver tops. The east rail has a
    150 cm gate gap centred at ly 0 (roof-stair access) with a gate post and warm cap light each side."""
    ix, iy = hw - 60.0, hd - 60.0
    gw = 75.0
    done = {(round(ix), round(gw)), (round(ix), round(-gw))}   # gate posts below replace the rail posts there
    _rail_run(f, tag, (-ix, iy), (ix, iy), deck, done)                  # north rail
    _rail_run(f, tag, (-ix, -iy), (ix, -iy), deck, done)                # south rail
    _rail_run(f, tag, (-ix, -iy), (-ix, iy), deck, done)                # west rail
    _rail_run(f, tag, (ix, iy), (ix, gw), deck, done)                   # east rail, north of the gate
    _rail_run(f, tag, (ix, -gw), (ix, -iy), deck, done)                 # east rail, south of the gate
    for s in (-1.0, 1.0):
        f.box(f"{tag}_gatepost", "darkmetal", ix, s * gw, deck, deck + 118.0, 12.0, 12.0)
        f.box(f"{tag}_gatecap", "bulb", ix, s * gw, deck + 118.0, deck + 128.0, 14.0, 14.0)
    bump("rails")


def dance_floor(f, tag, lx, ly, dw, dd, deck, neon):
    """The lit dance floor: dark plinth on the pavers, pale tiles (top deck+20), warm seams along ly
    and neon seams along lx (0.3 cm lower at the crossings, so no two tops share a plane), dark
    edge trims butted corner to corner, neon nosing strips on the plinth faces."""
    f.box(f"{tag}_plinth", "darkmetal", lx, ly, deck, deck + 18.0, dw + 80.0, dd + 80.0)
    nx = max(3, int(round(dw / 170.0)))
    ny = max(3, int(round(dd / 170.0)))
    tw, td = dw / nx, dd / ny
    for i in range(nx):
        for j in range(ny):
            f.box(f"{tag}_tile", "white", lx - dw / 2.0 + (i + 0.5) * tw, ly - dd / 2.0 + (j + 0.5) * td,
                  deck + 18.0, deck + 20.0, tw - 4.0, td - 4.0)
    for i in range(1, nx):
        f.box(f"{tag}_seam_v", "bulb", lx - dw / 2.0 + i * tw, ly, deck + 18.0, deck + 20.6, 2.0, dd)
    for j in range(1, ny):
        f.box(f"{tag}_seam_h", neon, lx, ly - dd / 2.0 + j * td, deck + 18.0, deck + 20.3, dw, 2.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_trim_n", "black", lx, ly + s * (dd / 2.0 + 20.0), deck + 18.0, deck + 22.0, dw + 80.0, 40.0)
        f.box(f"{tag}_trim_e", "black", lx + s * (dw / 2.0 + 20.0), ly, deck + 18.0, deck + 22.0, 40.0, dd)
        f.box(f"{tag}_nose_n", neon, lx, ly + s * (dd / 2.0 + 40.6), deck + 8.0, deck + 12.0, dw + 80.0, 1.2)
        f.box(f"{tag}_nose_e", neon, lx + s * (dw / 2.0 + 40.6), ly, deck + 8.0, deck + 12.0, 1.2, dd)
    bump("dance floors")


def speaker_stack(f, tag, lx, ly, deck, dance_lx, dance_ly):
    """A speaker stack on the DJ riser angled to face the dance floor: dark cabinet, two cone discs
    and a dust cap proud of its front face, a glowing status strip. The cabinet turns toward the
    dance-floor centre, given in the same (riser-local) frame as lx, ly."""
    ang = math.degrees(math.atan2(dance_ly - ly, dance_lx - lx))
    f.box(f"{tag}_cab", "black", lx, ly, deck + 25.0, deck + 235.0, 120.0, 100.0, yaw=ang)
    r = math.radians(ang)
    for dz in (85.0, 140.0):
        cx, cy = lx + math.cos(r) * 58.0, ly + math.sin(r) * 58.0
        f.ell(f"{tag}_cone", "charcoal", cx, cy, deck + 25.0 + dz, 6.0, 30.0, 30.0, yaw=ang)
        dx, dy = lx + math.cos(r) * 62.0, ly + math.sin(r) * 62.0
        f.ell(f"{tag}_dust", "black", dx, dy, deck + 25.0 + dz, 3.0, 12.0, 12.0, yaw=ang)
    sx, sy = lx + math.cos(r) * 61.0, ly + math.sin(r) * 61.0
    f.box(f"{tag}_strip", "glow_warm", sx, sy, deck + 195.0, deck + 203.0, 3.0, 96.0, yaw=ang)
    bump("speaker stacks")


def dj_stage(f, tag, hw, stage_hw, dance_lx, dance_ly, deck, name, neon):
    """The DJ stage at the west end: riser deck with a neon nosing, counter with a lit front panel,
    two platters and a mixer on its top, stools behind it, a back glow wall with the lit venue name
    facing the dancers (+lx), and speaker stacks on the riser at both front corners."""
    jf = f.sub(-hw + 235.0, 0.0)
    jf.box(f"{tag}_riser", "concrete", 0.0, 0.0, deck, deck + 25.0, 330.0, stage_hw * 2.0)
    jf.box(f"{tag}_nose", neon, 166.0, 0.0, deck + 17.0, deck + 22.0, 2.0, stage_hw * 2.0)
    # counter, service face to +lx (toward the floor); local x here is riser-centred, riser spans -165..165
    jf.box(f"{tag}_base", "black", 95.0, 0.0, deck + 25.0, deck + 125.0, 80.0, 700.0)
    jf.box(f"{tag}_top", "white", 90.0, 0.0, deck + 125.0, deck + 135.0, 110.0, 760.0)
    jf.box(f"{tag}_front", neon, 137.0, 0.0, deck + 55.0, deck + 105.0, 4.0, 640.0)
    for sy in (-180.0, 180.0):
        jf.cyl(f"{tag}_platter", "charcoal", 90.0, sy, deck + 135.0, deck + 143.0, 17.0)
        jf.cyl(f"{tag}_label", "bulb", 90.0, sy, deck + 143.0, deck + 146.0, 5.5)
    jf.box(f"{tag}_mixer", "charcoal", 90.0, 0.0, deck + 135.0, deck + 155.0, 100.0, 80.0)
    for k in range(4):
        jf.cyl(f"{tag}_knob", "brass", 90.0, -30.0 + k * 20.0, deck + 155.0, deck + 162.0, 2.5)
    # back glow wall on the riser, name facing the dancers
    for s in (-1.0, 1.0):
        jf.box(f"{tag}_wall_post", "black", -142.0, s * (stage_hw - 7.0), deck + 25.0, deck + 345.0, 14.0, 14.0)
    jf.box(f"{tag}_wall", "black", -142.0, 0.0, deck + 25.0, deck + 345.0, 12.0, stage_hw * 2.0 - 28.0)
    jf.box(f"{tag}_glow", "warm", -134.0, 0.0, deck + 75.0, deck + 315.0, 4.0, stage_hw * 2.0 - 68.0)
    jf.text(f"{tag}_name", name, -126.0, 0.0, deck + 205.0, 30.0, (255, 236, 205), yaw=0.0)
    jf.box(f"{tag}_cap", "brass", -142.0, 0.0, deck + 345.0, deck + 355.0, 20.0, stage_hw * 2.0)
    # speaker stacks on the riser, angled in at the floor (riser-local ly near its ends)
    for s in (-1.0, 1.0):
        speaker_stack(jf, f"{tag}_spk{s:+.0f}", -50.0, s * (stage_hw - 110.0), deck,
                      dance_lx - (-hw + 235.0), dance_ly)
    # stools tucked behind the counter, standing on the riser top
    for sy in (-150.0, 150.0):
        jf.cyl(f"{tag}_stool_seat", "navy", -5.0, sy, deck + 93.0, deck + 103.0, 24.0)
        jf.cyl(f"{tag}_stool_post", "steel", -5.0, sy, deck + 25.0, deck + 93.0, 3.5)
        jf.cyl(f"{tag}_stool_foot", "steel", -5.0, sy, deck + 25.0, deck + 31.0, 16.0)
    jf.light(f"{tag}_light", 25.0, 0.0, deck + 315.0, 50.0, 1000.0)
    bump("DJ stages")


def long_bar(f, tag, hd, deck, w, bar_name, neon):
    """The bar along the north rail, long axis along lx: granite pad, counter with stools, brass
    footrail and taps facing the dancers (-ly), a menu board standing on the counter, back-bar
    shelves of bottles against a warm glow panel on a kick base, a canopy on posts with pendants
    and a lit fascia name facing the floor."""
    bar_len = int(round(w * 0.52))
    bcx = 80.0   # centred a little east so the pad's west end stays clear of the DJ riser on the smallest deck
    f.box(f"{tag}_pad", "border", bcx, hd - 230.0, deck, deck + 8.0, bar_len + 100.0, 300.0)
    # back glow panel on its kick base, shelves cantilevered from it (north edges butt its face)
    f.box(f"{tag}_back_kick", "black", bcx, hd - 125.0, deck, deck + 60.0, bar_len, 12.0)
    f.box(f"{tag}_back_glow", "warm", bcx, hd - 125.0, deck + 60.0, deck + 260.0, bar_len, 12.0)
    for zi in (130.0, 195.0):
        f.box(f"{tag}_shelf", "black", bcx, hd - 161.0, deck + zi, deck + zi + 6.0, bar_len - 20.0, 60.0)
        f.box(f"{tag}_shelf_strip", "bulb", bcx, hd - 188.0, deck + zi - 4.0, deck + zi, bar_len - 60.0, 6.0)
        bx = bcx - bar_len / 2.0 + 70.0
        k = 0
        while bx <= bcx + bar_len / 2.0 - 70.0:
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl(f"{tag}_bottle", mk, bx, hd - 161.0, deck + zi + 6.0, deck + zi + 30.0, 4.6)
            f.cyl(f"{tag}_bneck", mk, bx, hd - 161.0, deck + zi + 30.0, deck + zi + 38.0, 1.6)
            bx += 110.0
            k += 1
    # canopy on four posts standing on the pad, roof slab butted on the post tops
    for px in (bcx - bar_len / 2.0 - 20.0, bcx + bar_len / 2.0 + 20.0):
        for py in (hd - 330.0, hd - 110.0):
            f.box(f"{tag}_post", "black", px, py, deck + 8.0, deck + 320.0, 16.0, 16.0)
            f.box(f"{tag}_collar", "brass", px, py, deck + 300.0, deck + 312.0, 22.0, 22.0)
    f.box(f"{tag}_roof", "darkmetal", bcx, hd - 220.0, deck + 320.0, deck + 336.0, bar_len + 100.0, 280.0)
    for px in (-300.0, 0.0, 300.0):
        f.cyl(f"{tag}_pend_rod", "black", bcx + px, hd - 220.0, deck + 280.0, deck + 320.0, 1.8)
        f.ell(f"{tag}_pendant", "bulb", bcx + px, hd - 220.0, deck + 272.0, 9.0, 9.0, 12.0)
    # counter facing the floor, on the pad
    f.box(f"{tag}_base", "darkmetal", bcx, hd - 260.0, deck + 8.0, deck + 112.0, bar_len - 80.0, 80.0)
    f.box(f"{tag}_top", "white", bcx, hd - 260.0, deck + 112.0, deck + 122.0, bar_len - 40.0, 100.0)
    f.box(f"{tag}_led", "bulb", bcx, hd - 308.0, deck + 106.0, deck + 112.0, bar_len - 120.0, 4.0)
    for px in (-bar_len / 2.0 + 120.0, 0.0, bar_len / 2.0 - 120.0):
        f.cyl(f"{tag}_rail_post", "brass", bcx + px, hd - 335.0, deck + 8.0, deck + 94.0, 2.0)
    f.box(f"{tag}_footrail", "brass", bcx, hd - 335.0, deck + 94.0, deck + 100.0, bar_len - 120.0, 4.0)
    n_stool = 4
    for i in range(n_stool):
        sx = bcx - (bar_len - 300.0) / 2.0 + i * (bar_len - 300.0) / (n_stool - 1)
        f.cyl(f"{tag}_stool_seat", "fabric_teal", sx, hd - 330.0, deck + 76.0, deck + 86.0, 24.0)
        f.cyl(f"{tag}_stool_post", "steel", sx, hd - 330.0, deck + 8.0, deck + 76.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "steel", sx, hd - 330.0, deck + 8.0, deck + 14.0, 16.0)
    for px in (-320.0, -120.0, 80.0):
        f.cyl(f"{tag}_tap", "brass", bcx + px, hd - 260.0, deck + 122.0, deck + 150.0, 2.4)
        f.box(f"{tag}_tap_head", "black", bcx + px, hd - 260.0, deck + 150.0, deck + 162.0, 10.0, 10.0)
    # menu board standing on the counter top at its east end (clear of the taps), text facing the dancers (-ly)
    mx = bcx + bar_len / 2.0 - 200.0
    f.box(f"{tag}_menu", "black", mx, hd - 260.0, deck + 122.0, deck + 212.0, 320.0, 8.0)
    f.text(f"{tag}_menu_t", "BEER WINE SPRITZ", mx, hd - 272.0, deck + 167.0, 14.0, (255, 236, 205), yaw=-90.0)
    # lit fascia hanging under the canopy's south edge, name facing the dancers
    for px in (-300.0, 300.0):
        f.cyl(f"{tag}_fascia_rod", "black", bcx + px, hd - 345.0, deck + 305.0, deck + 320.0, 1.8)
    f.box(f"{tag}_fascia", "black", bcx, hd - 345.0, deck + 235.0, deck + 305.0, bar_len - 160.0, 8.0)
    f.text(f"{tag}_bar_name", bar_name, bcx, hd - 357.0, deck + 270.0, 24.0, (255, 236, 205), yaw=-90.0)
    f.box(f"{tag}_fascia_neon", neon, bcx, hd - 345.0, deck + 305.0, deck + 312.0, bar_len - 160.0, 10.0)
    bump("bars along the rail")


def sofa_group(f, tag, lx, ly, yaw, deck, rug=True):
    """A lounge group facing local +ly: sofa (base, back on its -ly edge, cushion, two pillows),
    a coffee table with a glass and a bottle in front of it, on a rug unless rug=False."""
    sf = f.sub(lx, ly, yaw)
    if rug:
        sf.box(f"{tag}_rug", "navy", 0.0, 65.0, deck, deck + 2.0, 340.0, 300.0)
    sf.box(f"{tag}_base", "charcoal", 0.0, 0.0, deck, deck + 45.0, 220.0, 84.0)
    sf.box(f"{tag}_back", "charcoal", 0.0, -33.0, deck + 45.0, deck + 105.0, 220.0, 18.0)
    for s in (-1.0, 1.0):
        sf.box(f"{tag}_arm", "charcoal", s * 101.0, 0.0, deck + 45.0, deck + 68.0, 18.0, 84.0)
    sf.box(f"{tag}_cushion", "cream", 0.0, 9.0, deck + 45.0, deck + 63.0, 200.0, 66.0)
    sf.box(f"{tag}_pillow_a", "navy", -48.0, -9.0, deck + 63.0, deck + 88.0, 84.0, 30.0)
    sf.box(f"{tag}_pillow_b", "fabric_teal", 48.0, -9.0, deck + 63.0, deck + 88.0, 84.0, 30.0)
    sf.box(f"{tag}_ctab_top", "white", 0.0, 110.0, deck + 36.0, deck + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (88.0, 132.0):
            sf.box(f"{tag}_ctab_leg", "black", sx, sy, deck, deck + 36.0, 6.0, 6.0)
    sf.cyl(f"{tag}_glass", "glass", -25.0, 110.0, deck + 42.0, deck + 54.0, 7.0)
    sf.cyl(f"{tag}_bottle", "bottle", 25.0, 104.0, deck + 42.0, deck + 68.0, 4.6)
    sf.cyl(f"{tag}_bneck", "bottle", 25.0, 104.0, deck + 68.0, deck + 76.0, 1.6)
    bump("lounge groups")


def planter(f, tag, lx, ly, deck, flip):
    """A corner stone planter: pot, coping strips round the rim, recessed soil, three shrub clusters."""
    f.box(f"{tag}_pot", "planter", lx, ly, deck, deck + 52.0, 120.0, 120.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_cope_n", "pave", lx, ly + s * 57.0, deck + 52.0, deck + 58.0, 132.0, 12.0)
        f.box(f"{tag}_cope_e", "pave", lx + s * 57.0, ly, deck + 52.0, deck + 58.0, 12.0, 102.0)
    f.box(f"{tag}_soil", "soil", lx, ly, deck + 48.0, deck + 55.0, 96.0, 96.0)
    for (dx, dy, mk) in ((-28.0, -20.0, "leaf"), (30.0, 18.0, "leafb"), (2.0, -32.0 * flip, "leaf")):
        f.ell(f"{tag}_shrub", mk, lx + dx, ly + dy, deck + 95.0, 52.0, 48.0, 40.0)
    bump("corner planters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height), in world coordinates."""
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
        b.ell("fest_bulb", "bulb" if i % 3 else "amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def build_floor(b, tag, cx, cy, yaw, w, d, roof_z, name, bar_name, neon):
    """Queue one whole dance floor on its validated deck rect. Deck top is roof_z + 7 throughout."""
    f = Frame(b, cx, cy, yaw)
    hw, hd = w / 2.0, d / 2.0
    deck = roof_z + 7.0
    # deck: screed, jointed pavers, granite border 1 cm proud at the edge
    f.box(f"{tag}_screed", "concrete", 0.0, 0.0, roof_z + 1.0, roof_z + 3.0, w, d)
    nx = max(1, int(round(w / 112.0)))
    ny = max(1, int(round(d / 112.0)))
    for i in range(nx):
        for j in range(ny):
            f.box(f"{tag}_paver", "pave", -hw + (i + 0.5) * w / nx, -hd + (j + 0.5) * d / ny,
                  deck - 5.0, deck, w / nx - 2.0, d / ny - 2.0)
    bw = 50.0
    f.box(f"{tag}_bord_n", "border", 0.0, hd - bw / 2.0, deck - 5.0, deck + 1.0, w, bw)
    f.box(f"{tag}_bord_s", "border", 0.0, -hd + bw / 2.0, deck - 5.0, deck + 1.0, w, bw)
    f.box(f"{tag}_bord_e", "border", hw - bw / 2.0, 0.0, deck - 5.0, deck + 1.0, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "border", -hw + bw / 2.0, 0.0, deck - 5.0, deck + 1.0, bw, d - 2 * bw)
    glass_rail(f, tag, hw, hd, deck)

    dw = w - 1250.0           # dance-floor tile field (950 x 650 on the largest deck)
    dd = d - 950.0
    dance_lx = -hw + 600.0 + dw / 2.0
    dance_ly = -36.0
    stage_hw = min(480.0, hd - 260.0)
    dance_floor(f, f"{tag}_df", dance_lx, dance_ly, dw, dd, deck, neon)
    dj_stage(f, f"{tag}_dj", hw, stage_hw, dance_lx, dance_ly, deck, name, neon)
    long_bar(f, f"{tag}_bar", hd, deck, w, bar_name, neon)

    # lounges: two groups along the south rail facing the floor, one at the east end facing west
    sofa_group(f, f"{tag}_lg_sw", -hw + 670.0, -hd + 110.0, 0.0, deck, rug=True)
    sofa_group(f, f"{tag}_lg_se", hw - 420.0, -hd + 110.0, 0.0, deck, rug=True)
    sofa_group(f, f"{tag}_lg_e", hw - 140.0, hd - 450.0, 90.0, deck, rug=False)

    # corner planters, inset 160 cm from the deck edges
    planter(f, f"{tag}_pl_nw", -hw + 160.0, hd - 160.0, deck, 1.0)
    planter(f, f"{tag}_pl_ne", hw - 160.0, hd - 160.0, deck, 1.0)
    planter(f, f"{tag}_pl_sw", -hw + 160.0, -hd + 160.0, deck, -1.0)
    planter(f, f"{tag}_pl_se", hw - 160.0, -hd + 160.0, deck, -1.0)

    # festoon poles round the dance floor (50 cm clear of its plinth) and sagging wires over it
    pole_w, pole_e = -hw + 500.0, hw - 550.0
    pole_n = hd - 421.0
    pole_s = -hd + 449.0
    for px in (pole_w, pole_e):
        for py in (pole_s, pole_n):
            f.box(f"{tag}_fpole_foot", "darkmetal", px, py, deck, deck + 8.0, 30.0, 30.0)
            f.box(f"{tag}_fpole", "black", px, py, deck + 8.0, deck + 320.0, 8.0, 8.0)
            f.box(f"{tag}_fpole_cap", "brass", px, py, deck + 320.0, deck + 328.0, 12.0, 12.0)
    for (lx0, ly0, lx1, ly1) in ((pole_w, pole_s, pole_w, pole_n),
                                 (pole_e, pole_s, pole_e, pole_n),
                                 (pole_w, pole_s, pole_e, pole_s)):
        x0, y0 = f.world(lx0, ly0)
        x1, y1 = f.world(lx1, ly1)
        festoon(b, x0, y0, deck + 320.0, x1, y1, deck + 320.0)
    f.light(f"{tag}_dance_light", dance_lx, dance_ly, deck + 300.0, 55.0, 1300.0)
    f.light(f"{tag}_bar_light", 0.0, hd - 260.0, deck + 270.0, 50.0, 1100.0)
    bump("dance floors built")


# ------------------------------------------------------------------ run
def build_area(clear, dressed, batch, area, cands, centres, built):
    """Validate and build up to MAX_PER_AREA floors from one area's candidates. Picks are already
    at least MIN_SEP apart, so no two share a roof; host labels are not deduped because one ISM
    slab actor can carry many buildings' roofs."""
    picks = pick_spots(clear, dressed, cands, MAX_PER_AREA, centres)
    made = 0
    for (rz, rx, ry, yaw, w, d, who) in picks:
        if len(built) >= MAX_FLOORS or made >= MAX_PER_AREA:
            break
        idx = len(built)
        local = Batch()
        snap = dict(COUNT)
        try:
            build_floor(local, f"f{idx:02d}_", rx, ry, yaw, w, d, rz,
                        CLUB_NAMES[idx], BAR_NAMES[idx], NEONS[idx % len(NEONS)])
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"dance floor FAILED on {who} ({area}) at ({rx:.0f},{ry:.0f}): {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            continue
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, w, d)
        clear.claim(bx0, bx1, by0, by1, rz + 2.0, rz + CHECK_H)
        batch.merge(local)
        centres.append((rx, ry))
        built.append((area, rx, ry, rz, CLUB_NAMES[idx]))
        made += 1
        log(f"built {CLUB_NAMES[idx]} on {who} ({area}) at ({rx:.0f}, {ry:.0f}) roof {rz:.0f}, "
            f"deck {w:.0f}x{d:.0f} yaw {yaw:.0f}")
    log(f"{area}: {made} dance floor(s) built here")
    return made


def main():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    # The whole Neon pad sits inside city_clear's coarse bay-water rectangle, so allow_water=True
    # (the way hang_neon.py and par_rooftop_dj_decks.py use it); the Strip is unaffected.

    global _IGN
    _IGN = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P} (no other actor touched)")
    _IGN = []

    dressed = dressed_boxes(clear)
    log(f"dressed-roof pieces from earlier jobs: {len(dressed)} boxes")

    batch = Batch()
    built = []
    centres = []

    # --- Strip clubs: osoux_/stix_ hotel roofs over the S4/S5 blocks either side of the boulevard ---
    try:
        strip_blocks = [f"{c}-{r}" for c in ("A", "B", "C", "D") for r in ("S4", "S5")]
        strip_cands = []
        for block in strip_blocks:
            x0, x1, y0, y1 = OP.block(block)
            datum = datum_of(clear, block)
            if datum is None:
                log(f"strip {block}: no street datum traced, block skipped")
                continue
            strip_cands.extend(scan_rect(clear, x0 + 2000.0, x1 - 2000.0, y0 + 2000.0, y1 - 2000.0,
                                         STRIP_PREFIXES, datum, f"strip {block}"))
        strip_cands.sort(key=lambda c: (-c[0], c[1], c[2]))
        build_area(clear, dressed, batch, "strip", strip_cands, centres, built)
    except Exception as e:  # noqa: BLE001
        log(f"strip dance floors failed ({e}): continuing with the Neon District\n"
            f"{traceback.format_exc()[-1200:]}")

    # --- Neon District: bxet_/neix_ tower roofs on the SW/SE/NW east-pad blocks (never the NE globe) ---
    if len(built) < MAX_FLOORS:
        try:
            with open(BLOCKS_JSON, encoding="utf-8") as fh:
                data = json.load(fh)
            blocks = data["blocks"]
            lot_z = float(data.get("levels", {}).get("lot_top", -3720.0))
        except Exception as e:  # noqa: BLE001
            log(f"neon blocks not loaded ({e}): neon dance floors skipped")
            blocks, lot_z = [], -3720.0
        try:
            neon_cands = []
            for blk in blocks:
                if blk.get("name") not in ("SW", "SE", "NW"):
                    continue
                neon_cands.extend(scan_rect(clear, blk["x0"] + 2000.0, blk["x1"] - 2000.0,
                                            blk["y0"] + 2000.0, blk["y1"] - 2000.0,
                                            NEON_PREFIXES, lot_z, f"neon {blk['name']}"))
            neon_cands.sort(key=lambda c: (-c[0], c[1], c[2]))
            build_area(clear, dressed, batch, "neon", neon_cands, centres, built)
        except Exception as e:  # noqa: BLE001
            log(f"neon dance floors failed ({e})\n{traceback.format_exc()[-1200:]}")

    batch.flush()
    log(f"done: {len(built)} rooftop dance floors, {COUNT}")
    if not built:
        log("WARNING: no club-district roof passed every check this run; nothing was built")
    elif len(built) < MAX_FLOORS:
        log(f"note: {len(built)} of {MAX_FLOORS} dance floors built (every other validated spot "
            f"was skipped above for the reason logged)")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_ROOFTOP_DANCE_FLOORS DONE")
