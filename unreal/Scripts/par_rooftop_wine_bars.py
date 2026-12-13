"""par_rooftop_wine_bars: Rooftop wine bars on the luxury streets (job 862 of the office swarm).

SWARM.md job table, row 862, word for word:
"| 862 | `par_rooftop_wine_bars` | Rooftop wine bars on the luxury streets: wine walls behind glass, high tables, olive trees in planters, city views | `prwbx_` | `City/Paradise/RooftopWineBars` |  | open |"

Governing text (SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)" and the paradise
add-only rules from jobs 550-592), word for word in the parts that govern this job: "697-716 are add-only
hangouts for every family, with the same rules as 650-669: own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing, invented names,
no people, no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's
pieces. ... Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix prwbx_, folder City/Paradise/RooftopWineBars; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to 4 rooftop wine bars on the luxury streets: two over Uptown (the north district's luxury shopping
  streets, job 35) and two over Fashion Row (the ring 3 flagship streets, job 194). Roofs are found at run
  time with downward traces the way city_rooftops.py / par_canopy_bars.py do: a lattice over the district
  blocks, keeping flat points at least 8 m over the local street datum on a building actor, clustered by
  (host actor, height). Tallest clusters first (the city-view rule). One bar per roof plane and per host
  building, bars at least 80 m apart.
- A bar spot (20x14 m down to 16x11 m) is searched centre-out inside the traced flat area and must pass all
  of: a dense trace grid over the whole deck landing on the host roof at the one height (parapets,
  penthouses and slab edges reject the spot); city_clear.Clearance over its footprint with a 4 m margin;
  and no already-dressed roof piece (hangout / amenity / night prefixes for these districts, plus rtopx_)
  within 4 m of the footprint. The validated box is then claimed. Everything not validated is skipped and
  logged.
- Each bar, on a jointed stone paver deck with a granite border (all tops offset so nothing is coplanar):
  a glass balustrade round the edge (gate gap on the stair side, warm cap lights at the gate posts); a wine
  wall along the back (dark wood-look panel in charcoal - never brown - bottle cubbies with lit bottles,
  a glass front, a brass sign band carrying the bar's lit invented name, a warm strip light); three or four
  high poseur tables with stools (stone tops, steel pedestals, glasses and a bottle on each); a lounge
  corner (banquette, coffee table, rug); potted olive trees and shrub planters; a vine pergola over the
  tables with festoon strings and hanging lanterns; two low warm point lights per bar (no shadows, capped).
  No people, no real brands, no browns.

Run in the live editor (PC session only, after jobs 35 out_north and 194 r3_fashion):
    py "Scripts/par_rooftop_wine_bars.py"
Log: par_rooftop_wine_bars.txt next to this script. Safe to re-run.
Model: Muse Spark 1.3 Contributor
"""

import math
import os
import random
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import outskirts_plan as OP  # noqa: E402
import rw_keepout as RWK  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "prwbx_"
FOLDER = "City/Paradise/RooftopWineBars"

# ------------------------------------------------------------------ site search
STEP = 800.0              # scan lattice (8 m) over the district blocks
ROOF_MIN_UP = 800.0       # roof at least 8 m over the block street datum (flagship roofs count)
FLAT_TOL = 60.0           # neighbours count as the same roof within this (cm)
FLAT_R = 320.0            # neighbour sampling radius for the flat test
FLAT_NEED = 6             # of the 8 neighbours
DENSE_TOL = 25.0          # dense validation grid tolerance (cm)
MARGIN = 400.0            # keep 4 m clear of plant, parapets, cores and hatches
CHECK_H = 450.0           # clearance height over the roof (pergola top is deck + ~350)
MAX_BARS = 4
MAX_PER_AREA = 2
MAX_LIGHTS = 8            # two per bar
MIN_SEP = 8000.0          # bars at least 80 m apart
SEED = 86217

AREAS = ("uptown", "fashion")   # the luxury streets: Uptown shops, Fashion Row flagships

# Roofs in these districts already dressed by earlier hangout / amenity / night jobs: skip them whole.
DRESSED_PREFIXES = ("hupx_", "amupx_", "hfsx_", "amfsx_", "hr3rx_", "nr3lx_", "rtopx_",
                    "plbx_", "hstx_", "nl334x_", "nl337x_")

SIZES = [(2000.0, 1400.0), (1800.0, 1250.0), (1600.0, 1100.0)]
NAMES = ["HAUT VIGNE", "THE SKY CUVEE", "TERROIR ROOF", "VELVET VINTAGE"]

# ------------------------------------------------------------------ materials (all verified under unreal/Content/)
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
MATS = {
    "pave": [PLZ + "M_PLZ_Stone"],
    "border": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "charcoal": [PLZ + "M_PLZ_StoneDark"],
    "black": [SF + "M_SF_BlackMetal"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "amber": [SF + "M_SF_Amber"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [SF + "M_SF_PlasterNavy"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "bark": [LX + "M_Lifex_Bark"],
    "leaf": [LX + "M_Lifex_Leaf"],
    "leafb": [LX + "M_Lifex_LeafA"],
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
NO_SHADOW = ("glass", "roofglass", "warm", "bulb", "amber", "bottle", "leaf")

M = {}
L = []
COUNTS = {}

HOST_RE = re.compile(r"^(onorx_|onwx_|fshx_|hqk_|bldk_|entx_|towx_|upl_|upix_|stix_|artix_)")

def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNTS[key] = COUNTS.get(key, 0) + n


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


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


# ------------------------------------------------------------------ instancing
_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prwbx_ actor to clean up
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


class Batch:
    """Queues instances by (part label, mesh, material key, no_shadow); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, no_shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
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
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNTS.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx along the bar, ly across) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the bar (wine wall at -lx), ly across, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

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


# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
_IGN = []


def sky_trace(world, x, y):
    """(top z, label of the actor hit) under (x, y): a downward trace from the sky past HLOD stand-ins
    and hidden actors. Roof discovery only: every placed height still comes from the validated roof z."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000.0),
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


def host_ok(label):
    """A roof hit this job may build on: a district / tower building actor, never our own, never the sky."""
    if not label or label.startswith(P):
        return False
    return HOST_RE.match(label) is not None


def scan_area(world, clear, area):
    """Flat roof points over one district: [(x, y, z, label)]."""
    pts = []
    for block in OP.district_blocks(area):
        x0, x1, y0, y1 = OP.block(block)
        for gx in _frange(x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, STEP):
            for gy in _frange(y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP, STEP):
                if RWK.rw_keepout(gx, gy):
                    continue
                z, who = sky_trace(world, gx, gy)
                if z is None or not host_ok(who):
                    continue
                ok = 0
                for k in range(8):
                    a = math.radians(k * 45.0)
                    zn, whon = sky_trace(world, gx + FLAT_R * math.cos(a), gy + FLAT_R * math.sin(a))
                    if zn is not None and abs(zn - z) <= FLAT_TOL and whon == who:
                        ok += 1
                if ok >= FLAT_NEED:
                    pts.append((gx, gy, z, who))
    return pts


def _frange(a, b, s):
    out = []
    v = a
    while v <= b:
        out.append(v)
        v += s
    return out


def cluster(pts):
    """Group flat points by (host actor, height band): biggest clusters first, tallest first."""
    groups = {}
    for (x, y, z, who) in pts:
        key = (who, round(z / FLAT_TOL))
        groups.setdefault(key, []).append((x, y, z))
    out = []
    for (who, _band), gp in groups.items():
        if len(gp) < 6:
            continue
        xs = [p[0] for p in gp]
        ys = [p[1] for p in gp]
        out.append({"host": who, "z": sum(p[2] for p in gp) / len(gp),
                    "x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys), "n": len(gp)})
    out.sort(key=lambda g: -g["z"])
    return out


def datum_of(clear, block):
    """Street datum for one block: the lowest traced ground inside it (streets sit lowest)."""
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
    return zs[len(zs) // 4]   # lower quartile: the street level, not a roof


def dressed_boxes(clear):
    """[(box, label)] for every visible static-mesh component of an already-dressed roof job."""
    out = []
    for a in clear.eas.get_all_level_actors():
        label = a.get_actor_label()
        if not label or not label.startswith(DRESSED_PREFIXES):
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


def validate(world, clear, dressed, g, w, d):
    """Centre-out search for a w x d deck inside cluster g. Returns (cx, cy, z, yaw) or None."""
    cx0, cy0 = (g["x0"] + g["x1"]) / 2.0, (g["y0"] + g["y1"]) / 2.0
    for yaw in (0.0, 90.0):
        ew, ed = (w, d) if yaw == 0.0 else (d, w)   # deck footprint in world x, y at this yaw
        hw, hd = ew / 2.0, ed / 2.0
        for ox in _offsets(g["x1"] - g["x0"] - ew - 2 * MARGIN):
            for oy in _offsets(g["y1"] - g["y0"] - ed - 2 * MARGIN):
                cx, cy = cx0 + ox, cy0 + oy
                x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
                # dense grid: every sample lands on the host roof at the one height
                bad = 0
                nx = max(2, int(round((x1 - x0) / 200.0)))
                ny = max(2, int(round((y1 - y0) / 200.0)))
                for i in range(nx + 1):
                    for j in range(ny + 1):
                        zn, whon = sky_trace(world, x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny)
                        if zn is None or abs(zn - g["z"]) > DENSE_TOL or whon != g["host"]:
                            bad += 1
                            break
                    if bad:
                        break
                if bad:
                    continue
                zc, whoc = sky_trace(world, cx, cy)   # deck height from its own centre, not the cluster mean
                if zc is None or abs(zc - g["z"]) > DENSE_TOL or whoc != g["host"]:
                    continue
                z = zc
                if not clear.is_clear(x0, x1, y0, y1, z + 2.0, z + CHECK_H, MARGIN,
                                      what=f"wine bar deck on {g['host']}"):
                    continue
                who = dressed_near(dressed, x0, x1, y0, y1, z, z + CHECK_H)
                if who is not None:
                    log(f"skip deck at ({cx:.0f}, {cy:.0f}) on {g['host']}: roof already dressed by {who}")
                    continue
                return cx, cy, z, yaw
    return None


def _offsets(span):
    if span <= 0:
        return []
    out = [0.0]
    s = min(400.0, span / 2.0)
    while s <= span / 2.0:
        out.extend((s, -s))
        s += 400.0
    return out


# ------------------------------------------------------------------ small builders
def glass_rail(f, tag, x0, x1, y0, y1, ztop, gate_w=300.0):
    """A glass balustrade round the deck rect with a gate gap centred on the west edge."""
    n = max(1, int(round((x1 - x0) / 200.0)))
    for i in range(n + 1):
        lx = x0 + (x1 - x0) * i / n
        f.box(f"{tag}_post_n", "steel", lx, y1, ztop, ztop + 108.0, 8.0, 8.0)
        f.box(f"{tag}_post_s", "steel", lx, y0, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe_n", "steel", (x0 + x1) / 2.0, y1, ztop, ztop + 12.0, x1 - x0, 10.0)
    f.box(f"{tag}_glass_n", "roofglass", (x0 + x1) / 2.0, y1, ztop + 12.0, ztop + 105.0, x1 - x0, 4.0)
    f.box(f"{tag}_shoe_s", "steel", (x0 + x1) / 2.0, y0, ztop, ztop + 12.0, x1 - x0, 10.0)
    f.box(f"{tag}_glass_s", "roofglass", (x0 + x1) / 2.0, y0, ztop + 12.0, ztop + 105.0, x1 - x0, 4.0)
    _side_run(f, tag, x1, y0, y1, ztop)   # east rail, full length
    # west rail in two runs leaving the stair gate gap centred on the edge
    for (ly0, ly1) in ((y0, -gate_w / 2.0), (gate_w / 2.0, y1)):
        f.box(f"{tag}_post_w", "steel", x0, (ly0 + ly1) / 2.0, ztop, ztop + 108.0, 8.0, 8.0)
        f.box(f"{tag}_shoe_w", "steel", x0, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, ly1 - ly0)
        f.box(f"{tag}_glass_w", "roofglass", x0, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, ly1 - ly0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_gatepost", "steel", x0, s * gate_w / 2.0, ztop, ztop + 118.0, 12.0, 12.0)
        f.box(f"{tag}_gatelight", "bulb", x0, s * gate_w / 2.0, ztop + 118.0, ztop + 128.0, 14.0, 14.0)
    bump("rails")


def _side_run(f, tag, lx, y0, y1, ztop):
    """East rail: posts, shoe and glass over the full side length."""
    n = max(1, int(round(abs(y1 - y0) / 200.0)))
    for i in range(n + 1):
        ly = y0 + (y1 - y0) * i / n
        f.box(f"{tag}_post_e", "steel", lx, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe_e", "steel", lx, (y0 + y1) / 2.0, ztop, ztop + 12.0, 10.0, abs(y1 - y0))
    f.box(f"{tag}_glass_e", "roofglass", lx, (y0 + y1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(y1 - y0))


def potted_olive(f, tag, lx, ly, z0, seed, planter_r=95.0, h=380.0):
    """A potted olive: round stone planter, short gnarled trunk with two leaning limbs, loose silvery crown."""
    rng = random.Random(seed)
    f.cyl(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, planter_r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + 50.0, z0 + 58.0, planter_r - 8.0)
    gz = z0 + 58.0
    f.cyl(f"{tag}_trunk", "bark", lx, ly, gz - 10.0, gz + h * 0.38, 15.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 20.0, ly, gz + h * 0.38 + 28.0, 120.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly - 20.0, gz + h * 0.38 + 28.0, 120.0, 8.0, roll=-38.0)
    for i in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(15.0, 85.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(50.0, 90.0)
        mk = "leaf" if i % 2 == 0 else "leafb"
        f.ell(f"{tag}_crown", mk, lx + dx, ly + dy, gz + h * rng.uniform(0.55, 0.82),
              sc, sc * 0.9, sc * 0.55, yaw=a)
    bump("olives")


def planter_shrub(f, tag, lx, ly, z0):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub."""
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


def bottle_row(f, tag, lx, ly0, ly1, z0, step=22.0):
    """Bottles standing in a row along y at lx, on shelf top z0."""
    ly = ly0
    i = 0
    while ly <= ly1:
        mk = "amber" if i % 3 == 2 else "bottle"   # every third bottle reads as lit amber glass
        f.cyl(f"{tag}_body", mk, lx, ly, z0, z0 + 26.0, 6.0)
        f.cyl(f"{tag}_neck", mk, lx, ly, z0 + 26.0, z0 + 37.0, 2.2)
        ly += step
        i += 1


def wine_wall(f, tag, wx, wy0, wy1, deck, name):
    """The wine wall: charcoal panel, three lit bottle shelves behind a glass front, brass sign band."""
    f.box(f"{tag}_back", "charcoal", wx, (wy0 + wy1) / 2.0, deck, deck + 260.0, 30.0, wy1 - wy0)
    for zi, z in enumerate((deck + 60.0, deck + 125.0, deck + 190.0)):
        f.box(f"{tag}_shelf", "black", wx + 22.0, (wy0 + wy1) / 2.0, z, z + 5.0, 40.0, wy1 - wy0 - 20.0)
        bottle_row(f, f"{tag}_s{zi}", wx + 22.0, wy0 + 30.0, wy1 - 30.0, z + 5.0)
        f.box(f"{tag}_strip", "bulb", wx + 30.0, (wy0 + wy1) / 2.0, z + 44.0, z + 48.0, 4.0, wy1 - wy0 - 40.0)
    f.box(f"{tag}_glass", "glass", wx + 48.0, (wy0 + wy1) / 2.0, deck + 40.0, deck + 250.0, 4.0, wy1 - wy0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_gframe", "brass", wx + 48.0, (wy0 + wy1) / 2.0 + s * (wy1 - wy0) / 2.0,
              deck + 40.0, deck + 250.0, 8.0, 8.0)
    f.box(f"{tag}_band", "brass", wx + 20.0, (wy0 + wy1) / 2.0, deck + 260.0, deck + 300.0, 60.0, wy1 - wy0)
    f.text(f"{tag}_sign", name, wx + 55.0, (wy0 + wy1) / 2.0, deck + 280.0, 34.0, (255, 230, 190))
    bump("wine walls")


def high_table(f, tag, lx, ly, ztop, seed):
    """A high poseur table: stone top on a steel pedestal, three stools, glasses and a bottle."""
    rng = random.Random(seed)
    f.cyl(f"{tag}_top", "white", lx, ly, ztop + 102.0, ztop + 108.0, 55.0)
    f.cyl(f"{tag}_edge", "brass", lx, ly, ztop + 96.0, ztop + 102.0, 55.5)
    f.cyl(f"{tag}_ped", "steel", lx, ly, ztop, ztop + 96.0, 6.0)
    f.cyl(f"{tag}_foot", "black", lx, ly, ztop, ztop + 6.0, 32.0)
    for k in range(3):
        a = rng.uniform(0.0, 360.0)
        sx, sy = rel(lx, ly, a, 95.0, 0.0)
        f.cyl(f"{tag}_seat", "navy", sx, sy, ztop + 72.0, ztop + 80.0, 21.0)
        f.cyl(f"{tag}_post", "black", sx, sy, ztop + 8.0, ztop + 72.0, 3.5)
        f.cyl(f"{tag}_sfoot", "black", sx, sy, ztop, ztop + 8.0, 20.0)
    for k in range(2):
        a = rng.uniform(0.0, 360.0)
        gx, gy = rel(lx, ly, a, 25.0, 0.0)
        f.cyl(f"{tag}_cup", "glass", gx, gy, ztop + 111.0, ztop + 119.0, 3.2)
        f.cyl(f"{tag}_stem", "glass", gx, gy, ztop + 108.0, ztop + 111.0, 1.2)
    f.cyl(f"{tag}_bottle", "bottle", lx + 12.0, ly - 10.0, ztop + 108.0, ztop + 134.0, 6.0)
    f.cyl(f"{tag}_bneck", "bottle", lx + 12.0, ly - 10.0, ztop + 134.0, ztop + 145.0, 2.2)
    bump("high tables")


def lounge_corner(f, tag, lx, ly, ztop):
    """A banquette facing the view with a rug, coffee table, book, candle and vase."""
    f.box(f"{tag}_rug", "navy", lx, ly, ztop, ztop + 2.0, 420.0, 300.0)
    f.box(f"{tag}_seat", "cream", lx - 120.0, ly, ztop + 40.0, ztop + 58.0, 90.0, 280.0)
    f.box(f"{tag}_back", "cream", lx - 162.0, ly, ztop + 58.0, ztop + 110.0, 12.0, 280.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_pillow", "navy", lx - 152.0, ly + s * 70.0, ztop + 62.0, ztop + 100.0, 16.0, 50.0)
    f.box(f"{tag}_table", "white", lx + 60.0, ly, ztop + 34.0, ztop + 40.0, 120.0, 70.0)
    for sx in (10.0, 110.0):
        for sy in (-25.0, 25.0):
            f.box(f"{tag}_tleg", "black", lx + sx, ly + sy, ztop + 2.0, ztop + 34.0, 5.0, 5.0)
    f.box(f"{tag}_book", "amber", lx + 40.0, ly, ztop + 40.0, ztop + 44.0, 30.0, 22.0)
    f.box(f"{tag}_candle", "bulb", lx + 80.0, ly + 12.0, ztop + 40.0, ztop + 52.0, 8.0, 8.0)
    f.cyl(f"{tag}_vase", "glass", lx + 30.0, ly - 18.0, ztop + 40.0, ztop + 62.0, 7.0)
    bump("lounges")


def pergola(f, tag, cx, cy, w, d, ztop, seed):
    """Four posts, perimeter beams butted edge to edge, open slats, vines and a festoon loop."""
    rng = random.Random(seed)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "black", cx + sx * w / 2.0, cy + sy * d / 2.0, ztop, ztop + 280.0, 14.0, 14.0)
    for sx in (-1.0, 1.0):
        f.box(f"{tag}_beam_y", "black", cx + sx * w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 24.0)
    for sy in (-1.0, 1.0):
        f.box(f"{tag}_beam_x", "black", cx, cy + sy * d / 2.0, ztop + 268.0, ztop + 280.0, w - 12.0, 12.0)
    x = cx - w / 2.0 + 30.0
    while x <= cx + w / 2.0 - 30.0:
        f.box(f"{tag}_slat", "darkmetal", x, cy, ztop + 296.0, ztop + 304.0, 10.0, d + 24.0)
        x += 60.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)
    for _ in range(14):
        mk = "leaf" if rng.random() < 0.5 else "leafb"
        f.ell(f"{tag}_vine", mk, rng.uniform(cx - w / 2.0 + 20.0, cx + w / 2.0 - 20.0),
              rng.uniform(cy - d / 2.0 + 20.0, cy + d / 2.0 - 20.0), ztop + rng.uniform(300.0, 318.0),
              rng.uniform(40.0, 70.0), rng.uniform(35.0, 60.0), rng.uniform(14.0, 22.0))
    corners = [(cx - w / 2.0, cy - d / 2.0), (cx - w / 2.0, cy + d / 2.0),
               (cx + w / 2.0, cy + d / 2.0), (cx + w / 2.0, cy - d / 2.0)]
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 45.0 * 4.0 * t * (1.0 - t)
            px = p0[0] + (p1[0] - p0[0]) * t
            py = p0[1] + (p1[1] - p0[1]) * t
            pz = ztop + 280.0 - sag
            if prev is not None:
                mx, my, mz = (prev[0] + px) / 2.0, (prev[1] + py) / 2.0, (prev[2] + pz) / 2.0
                ln = math.hypot(px - prev[0], py - prev[1])
                ang = math.degrees(math.atan2(py - prev[1], px - prev[0]))
                f.box(f"{tag}_wire", "black", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_bulb", "bulb", px, py, pz - 8.0, 4.0, 4.0, 5.0)
            prev = (px, py, pz)
    bump("pergolas")


def build_bar(b, tag, cx, cy, yaw, w, d, roof_z, name, idx):
    """Queue one rooftop wine bar on the validated deck rect (deck top 7 cm over the host roof)."""
    f = Frame(b, cx, cy, yaw)
    hw, hd = w / 2.0, d / 2.0
    deck = roof_z + 7.0
    f.box(f"{tag}_screed", "concrete", 0.0, 0.0, roof_z + 1.0, roof_z + 3.0, w, d)
    nx = max(1, int(round(w / 112.0)))
    ny = max(1, int(round(d / 112.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "pave", -hw + (i + 0.5) * w / nx, -hd + (j + 0.5) * d / ny,
                   deck - 2.5, w / nx - 2.0, d / ny - 2.0, 5.0)
    f.box(f"{tag}_bord_n", "border", 0.0, hd - 25.0, deck - 5.0, deck + 1.0, w, 50.0)
    f.box(f"{tag}_bord_s", "border", 0.0, -hd + 25.0, deck - 5.0, deck + 1.0, w, 50.0)
    f.box(f"{tag}_bord_e", "border", hw - 25.0, 0.0, deck - 5.0, deck + 1.0, 50.0, d - 100.0)
    f.box(f"{tag}_bord_w", "border", -hw + 25.0, 0.0, deck - 5.0, deck + 1.0, 50.0, d - 100.0)
    glass_rail(f, tag, -hw + 60.0, hw - 60.0, -hd + 60.0, hd - 60.0, deck)
    # wine wall along the west end, tables under the pergola, lounge facing the east view
    wine_wall(f, tag, -hw + 160.0, -hd + 320.0, hd - 320.0, deck, name)
    pergola(f, tag + "_pg", 60.0, 0.0, w - 760.0, d - 420.0, deck, SEED + idx * 131)
    for k, ly in enumerate((-260.0, 60.0, 380.0)[: max(2, int((d - 500.0) // 320.0))]):
        high_table(f, f"{tag}_ht{k}", 60.0, ly - 160.0, deck, SEED + idx * 1000 + k * 77)
    lounge_corner(f, tag + "_lg", hw - 420.0, 0.0, deck)
    potted_olive(f, tag + "_ol_a", -hw + 320.0, hd - 220.0, deck, SEED + idx * 10 + 1)
    potted_olive(f, tag + "_ol_b", -hw + 320.0, -hd + 220.0, deck, SEED + idx * 10 + 2)
    potted_olive(f, tag + "_ol_c", hw - 260.0, -hd + 220.0, deck, SEED + idx * 10 + 3, planter_r=85.0, h=340.0)
    planter_shrub(f, tag + "_sh_a", hw - 300.0, hd - 300.0, deck)
    planter_shrub(f, tag + "_sh_b", -60.0, -hd + 260.0, deck)
    f.light(f"{tag}_bar_light", -hw + 420.0, 0.0, deck + 260.0, 1600.0, 2600.0)
    f.light(f"{tag}_deck_light", hw - 420.0, 0.0, deck + 300.0, 1200.0, 2600.0)
    bump("bars")


# ------------------------------------------------------------------ run
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    world = clear.world

    global _IGN
    _IGN = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")
    _IGN = []

    dressed = dressed_boxes(clear)
    log(f"dressed-roof pieces from earlier jobs: {len(dressed)} boxes")

    b = Batch()
    built = 0
    centres = []
    hosts = set()
    for area in AREAS:
        if built >= MAX_BARS:
            break
        blocks = OP.district_blocks(area)
        datums = {}
        for block in blocks:
            z = datum_of(clear, block)
            if z is not None:
                datums[block] = z
        log(f"{area}: {len(blocks)} blocks, street datum on {len(datums)}")
        pts = scan_area(world, clear, area)
        log(f"{area}: {len(pts)} flat roof points")
        groups = cluster(pts)
        log(f"{area}: {len(groups)} roof clusters")
        made = 0
        for g in groups:
            if built >= MAX_BARS or made >= MAX_PER_AREA:
                break
            if g["host"] in hosts:
                continue
            blk = None
            for block in blocks:
                x0, x1, y0, y1 = OP.block(block)
                if x0 <= (g["x0"] + g["x1"]) / 2.0 <= x1 and y0 <= (g["y0"] + g["y1"]) / 2.0 <= y1:
                    blk = block
                    break
            if blk is None or blk not in datums:
                continue
            if g["z"] < datums[blk] + ROOF_MIN_UP:
                continue
            if any(math.hypot((g["x0"] + g["x1"]) / 2.0 - bx, (g["y0"] + g["y1"]) / 2.0 - by) < MIN_SEP
                   for (bx, by) in centres):
                continue
            for (w, d) in SIZES:
                fits = ((g["x1"] - g["x0"] >= w + 2 * MARGIN and g["y1"] - g["y0"] >= d + 2 * MARGIN)
                        or (g["x1"] - g["x0"] >= d + 2 * MARGIN and g["y1"] - g["y0"] >= w + 2 * MARGIN))
                if not fits:
                    continue
                spot = validate(world, clear, dressed, g, w, d)
                if spot is None:
                    continue
                cx, cy, z, yaw = spot
                tag = f"b{built:02d}_"
                name = NAMES[built % len(NAMES)]
                hw, hd = (w / 2.0, d / 2.0) if yaw == 0.0 else (d / 2.0, w / 2.0)
                build_bar(b, tag, cx, cy, yaw, w, d, z, name, built)
                clear.claim(cx - hw, cx + hw, cy - hd, cy + hd, z, z + CHECK_H + 100.0)
                centres.append((cx, cy))
                hosts.add(g["host"])
                built += 1
                made += 1
                bump("wine bars")
                log(f"built {name} on {g['host']} ({area}) at ({cx:.0f}, {cy:.0f}) "
                    f"roof {z:.0f}, deck {w:.0f}x{d:.0f}, {z - datums[blk]:.0f} cm over the street")
                break
            else:
                log(f"skip cluster on {g['host']} ({area}): no {SIZES[0][0]:.0f}x{SIZES[0][1]:.0f} deck "
                    f"validated inside {g['x1'] - g['x0']:.0f}x{g['y1'] - g['y0']:.0f} cm of flat roof")
        log(f"{area}: {made} wine bar(s) built here")

    b.flush()
    log(f"done: {built} rooftop wine bars, {COUNTS}")
    if not built:
        log("WARNING: no luxury-street roof passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(L) + "\n")
print("PAR_ROOFTOP_WINE_BARS DONE")
