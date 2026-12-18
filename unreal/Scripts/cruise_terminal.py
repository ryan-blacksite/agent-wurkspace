"""1184 cruise_terminal (prefix crtx_, folder City/Attractions/Cruise/Terminal).

SWARM.md row 1184, word for word:
    "Cruise terminal on the `cruise_terminal` site: a check-in hall, a lounge bar, a
    WurkShipBoard departures board, a 450 m WurkShipBerth and a covered WurkGangway
    boarding bridge to the liner's deck 5, and a waterfront plaza."

What it builds and where (all inside the `cruise_terminal` site that sys_attraction_sites
(1162) reserved; the site rect and the voyage points are read from
unreal/Scripts/attractions_sites.json when it exists, else the first candidate rect of
sys_attraction_sites is used):
- The wharf itself: a paved quay platform over the site (a solid wharf block down into
  the water when the site is new ground on open water), with a fendered quay face, edge
  stripe, bollards, capstans, bitts, ladders, life rings and quay lamps along a 450 m berth.
- A berth pier reaching out from the quay face at the berth, on piles, with bollards,
  fenders, cleats, a mooring hut, lamps and a spiral stair tower up to deck-5 height.
- The check-in hall: 180 m wide, 100 m deep, 18 m tall; glass front on piers, side and back
  walls with window bands, a clerestory skylight roof, a floor, check-in counters with
  screens, queue rails, self-service kiosks, security arches, seating, planters and a
  hanging ring chandelier. WurkDoor-tagged sliding entrance leaves.
- The lounge bar beside the hall: a glass pavilion with an L bar, back bar with bottles,
  stools, sofa clusters, pendant lights and a terrace with umbrellas and loungers.
- The WurkShipBoard departures board: a big framed board on the hall's back wall; the
  board text actor is tagged WurkShipBoard so WurkitVoyage fills it with the timetable.
- The 450 m WurkShipBerth: a berth marker actor at the voyage's terminal point tagged
  WurkShipBerth (name: Wurk Ocean Terminal), over the fendered quay edge and pier.
- The covered WurkGangway boarding bridge: an enclosed, lit walkway on columns from the
  boarding gallery at the hall front over the plaza and quay to the berth pier stair
  tower at deck-5 height; its landing deck is tagged WurkGangway.
- A waterfront plaza between the hall and the quay: patterned paving, a round fountain
  with jets and a sculpture, palm groups, planters, benches, a pergola with festoon
  lights, two food kiosks and flagpoles.
- Behind the hall: a baggage/security service block with a roof plant, and a taxi drop-off
  lane with a canopy, bollards and a sign. Lawns and hedges fill the rest.
Rules this script keeps: additions only; at the start it destroys only crtx_ actors and
nothing else; it never moves, hides or edits another job's actor; no people, no real
brands, invented names only; point lights cast no shadows; materials are reused where
they exist and the rest are made in /Game/City/Attractions/Cruise/Terminal; no save,
delete or shell calls.

Run in the live editor (PC session only):
    py "Scripts/cruise_terminal.py"
Log: cruise_terminal.txt next to this script. Safe to re-run: destroys every crtx_*
actor first, then rebuilds. Units are cm, z is up.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "crtx_"
FOLDER = "City/Attractions/Cruise/Terminal"
ASSETS = "/Game/City/Attractions/Cruise/Terminal"
SITES_JSON = os.path.join(HERE, "attractions_sites.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WZ = -3750.0                  # water surface (city_plan.WATER_Z)
FALLBACK_RECT = (-440000.0, -360000.0, 10000.0, 70000.0)
FALLBACK_WAY = [(-440000.0 - 82000.0 * i, 40000.0, WZ) for i in range(6)]

MARGIN = 50.0

L = []
STAT = {}
TEXT_Q = []                   # (label, words, x, y, z, yaw, size, color, tags)
LIGHT_Q = []                  # (label, x, y, z, intensity, radius)
M = {}
WORLD = None
CLEAR = None
SEA = None

# layout, filled from the site in plan()
LAY = {}


def log(msg):
    L.append(str(msg))
    print("[crtx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms, instancing, tags
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True):
    """One InstancedStaticMeshComponent (one mesh, one material) on actor a, filled.
    world_space=False for parts of a placed actor (the gangway landing): own space."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh {mesh} did not load for {a.get_actor_label()}")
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
        if _m is None:
            continue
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
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    add_ism(a, mesh, mat, transforms, shadow)
    return a


def set_tags(a, tags):
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log(f"  note: tags {tags} not set on {a.get_actor_label()}: {e}")


def special_actor(label, parts, tags, x, y, z, folder=""):
    """One tagged actor at (x, y, z) carrying one ISM per queued part, instances in its own space."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + folder)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for (key, mesh, _mname), (_m, mat, ts) in sorted(parts.items()):
        if not ts:
            continue
        add_ism(a, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW), world_space=False)
    set_tags(a, tags)
    return a


def bare_actor(label, x, y, z, tags, folder=""):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + folder)
    set_tags(a, tags)
    return a


NO_SHADOW = ("glow", "bulb", "led", "lens", "screen", "glass", "strip", "flag", "jet", "water")
EMISSIVE = set()


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mesh, mat, []))[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z, h, r, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, z, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (_m, mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not (key.startswith(NO_SHADOW) or mat in EMISSIVE))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward (inland), +y to its left, z from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return (min(p[0] for p in pts), max(p[0] for p in pts),
                min(p[1] for p in pts), max(p[1] for p in pts))

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r, yaw=0.0, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + (z0 + z1) / 2.0, abs(z1 - z0), r, self.yaw + yaw, pitch)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def tube(self, key, mat, a, b, r):
        """A round tube from local point a to b: rails read as real stainless."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or r < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(math.hypot(dx, dy), dz))
        x, y = self.w((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        self.b.cyl(key, mat, x, y, self.oz + (a[2] + b[2]) / 2.0, ln, r, self.yaw + yaw, pitch)

    def ramp(self, key, mat, lx0, lx1, ly, z0, z1, width, thick):
        """A sloped slab from (lx0, z0) to (lx1, z1) (z values are frame heights)."""
        if lx1 < lx0:
            lx0, lx1, z0, z1 = lx1, lx0, z1, z0
        ln = math.hypot(lx1 - lx0, z1 - z0)
        if ln < 0.5:
            return
        pitch = math.degrees(math.atan2(z1 - z0, lx1 - lx0))
        self.box(key, mat, (lx0 + lx1) / 2.0, ly, (z0 + z1) / 2.0, ln, width, thick, pitch=pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color, tags=None):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color, tags))

    def light(self, label, lx, ly, lz, intensity, radius):
        x, y = self.w(lx, ly)
        LIGHT_Q.append((label, x, y, self.oz + lz, intensity, radius))


WHITE_TEXT = unreal.Color(r=240, g=246, b=252, a=255)
WARM_TEXT = unreal.Color(r=255, g=214, b=160, a=255)
COOL_TEXT = unreal.Color(r=170, g=220, b=255, a=255)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "pave": ("/Game/Bay/MI_Bay_PaveLight", "M_Crtx_Pave", (0.70, 0.71, 0.70), 0.60, 0.0, 0.0),
    "pavedark": ("/Game/Bay/MI_Bay_Pave", "M_Crtx_PaveDark", (0.42, 0.43, 0.45), 0.65, 0.0, 0.0),
    "stone": ("/Game/Bay/MI_Bay_StoneWhite", "M_Crtx_Stone", (0.84, 0.84, 0.82), 0.35, 0.0, 0.0),
    "gridstone": ("/Game/Bay/MI_Bay_GridStone", "M_Crtx_GridStone", (0.52, 0.53, 0.52), 0.50, 0.0, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Crtx_Steel", (0.62, 0.63, 0.65), 0.28, 1.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Crtx_White", (0.88, 0.89, 0.89), 0.30, 0.0, 0.0),
    "glass": ("/Game/Bay/MI_Bay_GlassSilver", "M_Crtx_Glass", (0.42, 0.52, 0.60), 0.05, 0.6, 0.0),
    "dglass": ("/Game/Bay/MI_Bay_DarkGlass", "M_Crtx_DarkGlass", (0.02, 0.03, 0.045), 0.10, 0.2, 0.0),
    "asphalt": ("/Game/Bay/MI_Bay_Asphalt", "M_Crtx_Asphalt", (0.15, 0.15, 0.16), 0.80, 0.0, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Crtx_Black", (0.012, 0.012, 0.014), 0.50, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Crtx_Bulb", (1.0, 0.76, 0.46), 0.40, 0.0, 12.0),
    "glowwarm": ("/Game/City/Signage/M_SGN_GlowWarm", "M_Crtx_GlowWarm", (1.0, 0.62, 0.28), 0.40, 0.0, 8.0),
    "glowwhite": ("/Game/City/Signage/M_SGN_GlowWhite", "M_Crtx_GlowWhite", (0.90, 0.95, 1.0), 0.40, 0.0, 8.0),
    "glowcool": ("/Game/City/Signage/M_SGN_GlowCool", "M_Crtx_GlowCool", (0.35, 0.70, 1.0), 0.40, 0.0, 8.0),
    "leaf": ("/Game/Bay/M_Bay_Leaf", "M_Crtx_Leaf", (0.05, 0.10, 0.04), 0.70, 0.0, 0.0),
    "teak": (None, "M_Crtx_Teak", (0.52, 0.36, 0.19), 0.75, 0.0, 0.0),
    "navy": (None, "M_Crtx_Navy", (0.030, 0.055, 0.13), 0.50, 0.0, 0.0),
    "coral": (None, "M_Crtx_Coral", (0.55, 0.10, 0.12), 0.60, 0.0, 0.0),
    "sea": (None, "M_Crtx_Sea", (0.02, 0.20, 0.26), 0.15, 0.1, 0.0),
    "brass": (None, "M_Crtx_Brass", (0.75, 0.55, 0.25), 0.30, 1.0, 0.0),
    "screen": (None, "M_Crtx_Screen", (0.15, 0.45, 0.75), 0.30, 0.0, 5.0),
    "water": (None, "M_Crtx_Water", (0.02, 0.22, 0.30), 0.05, 0.2, 0.0),
    "lounge": (None, "M_Crtx_Lounge", (0.05, 0.05, 0.07), 0.80, 0.0, 0.0),
    "cushion": (None, "M_Crtx_Cushion", (0.08, 0.10, 0.16), 0.90, 0.0, 0.0),
    "red": (None, "M_Crtx_Red", (0.65, 0.05, 0.05), 0.50, 0.0, 2.0),
    "green": (None, "M_Crtx_Green", (0.05, 0.45, 0.15), 0.50, 0.0, 2.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    out = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        if emit:
            EMISSIVE.add(mat)
        out[key] = mat
    log(f"materials: {reused} reused, {made} made in {ASSETS}")
    return out


# ------------------------------------------------------------------ site plan
def read_site():
    """(rect, ground z, new_ground, voyage waypoints) from sys_attraction_sites' json, or fallbacks."""
    rect, z, new_ground = FALLBACK_RECT, WZ, True
    way = list(FALLBACK_WAY)
    try:
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        sites = data.get("sites", {})
        s = sites.get("cruise_terminal") or {}
        if "x0" in s:
            rect = (float(s["x0"]), float(s["x1"]), float(s["y0"]), float(s["y1"]))
            z = float(s.get("z", WZ))
            new_ground = bool(s.get("new_ground", False))
        v = (sites.get("voyage") or {}).get("waypoints")
        if v:
            way = [(float(w[0]), float(w[1]), float(w[2]) if len(w) > 2 else WZ) for w in v]
        log(f"site plan read from {SITES_JSON}")
    except FileNotFoundError:
        log(f"no site plan at {SITES_JSON}: using the first cruise_terminal candidate rect")
    except Exception:  # noqa: BLE001
        log("site plan unreadable; using fallbacks:\n" + traceback.format_exc())
    return rect, z, new_ground, way


def plan(rect, z0, new_ground, way):
    """Fill LAY: the worldwide frame datum, the berth point and the local layout numbers."""
    x0, x1, y0, y1 = rect
    ymid = (y0 + y1) / 2.0
    bx, by, bz = way[0]
    front_west = bx < (x0 + x1) / 2.0
    fw_x = x0 if front_west else x1
    yaw = 0.0 if front_west else 180.0
    quay = max(WZ + 250.0, z0 + 100.0)
    deck5 = max(quay + 700.0, bz + 1900.0)
    ly_b0 = (by - ymid) if front_west else (ymid - by)
    ly_pier = max(-8000.0, min(8000.0, ly_b0 + 6000.0))
    # local x of the berth point: 0 at the site's front edge, negative out in the water
    lx_b0 = (bx - fw_x) if front_west else (fw_x - bx)
    # the berth pier reaches out from the quay face (local x 4000) past the berth point
    pier_len = max(2600.0, min(36000.0, (4000.0 - lx_b0) + 1200.0))
    LAY.update({
        "rect": rect, "ymid": ymid, "fw_x": fw_x, "yaw": yaw, "quay": quay, "deck5": deck5,
        "b": (bx, by, bz), "ly_b0": ly_b0, "ly_pier": ly_pier,
        "pier_x0": 4000.0 - pier_len, "pier_len": pier_len,
        "over_water": bool(new_ground or abs(z0 - WZ) < 200.0), "z0": z0,
    })
    log(f"layout: site ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}) datum z {z0:.0f}, front "
        f"{'west' if front_west else 'east'} edge, quay top {quay:.0f}, berth at ({bx:.0f}, {by:.0f}) "
        f"local ({lx_b0:.0f}, {ly_b0:.0f}), pier at ly {ly_pier:.0f} length {pier_len:.0f}")


def zone(f, lx0, lx1, ly0, ly1, z0, z1, what, clr=None):
    x0, x1, y0, y1 = f.aabb(lx0, lx1, ly0, ly1)
    return (clr or CLEAR).is_clear(x0, x1, y0, y1, z0, z1, margin=MARGIN, what=what)


def claim(f, lx0, lx1, ly0, ly1, z0, z1, clr=None):
    x0, x1, y0, y1 = f.aabb(lx0, lx1, ly0, ly1)
    return (clr or CLEAR).claim(x0, x1, y0, y1, z0, z1)


# ------------------------------------------------------------------ shared street parts
def _rot(lx, ly, yaw, dx, dy):
    r = math.radians(yaw)
    return lx + math.cos(r) * dx - math.sin(r) * dy, ly + math.sin(r) * dx + math.cos(r) * dy


def palm(f, M, lx, ly, h=1000.0, lean=140.0, yaw=0.0):
    """A palm: a leaning segmented trunk and a crown of fronds."""
    px, pz = lx, 0.0
    n = 5
    for i in range(n):
        t = (i + 1) / n
        nx = lx + lean * t * t
        nz = h * t
        f.cyl("palm_trunk", M["teak"], (px + nx) / 2.0, ly, (pz + nz) / 2.0, nz - pz, 24.0 - 5.0 * t)
        px, pz = nx, nz
    cx, cz = px, pz
    f.ell("palm_crown", M["leaf"], cx, ly, cz, 80.0, 80.0, 55.0)
    for k in range(9):
        a = yaw + k * 40.0
        f.box("palm_frond", M["leaf"], cx + 150.0 * math.cos(math.radians(a)),
              ly + 150.0 * math.sin(math.radians(a)), cz - 20.0 - 15.0 * (k % 3),
              420.0, 90.0, 8.0, yaw=a, pitch=-16.0)
    for k in range(3):
        f.ell("coconut", M["teak"], cx - 20.0, ly + (k - 1) * 24.0, cz - 30.0, 17.0, 17.0, 17.0)
    count("palms")


def shrub(f, M, lx, ly, r=90.0):
    f.ell("shrub", M["leaf"], lx, ly, r * 0.55, r, r * 0.85, r * 0.65)
    f.ell("shrub", M["leaf"], lx + r * 0.7, ly + r * 0.3, r * 0.45, r * 0.6, r * 0.6, r * 0.5)


def hedge(f, M, lx0, lx1, ly, w=90.0, h=110.0):
    f.box("hedge", M["leaf"], (lx0 + lx1) / 2.0, ly, h / 2.0, abs(lx1 - lx0), w, h)


def planter(f, M, lx, ly, w=200.0, d=200.0, h=72.0, plant="palm"):
    f.box("planter", M["stone"], lx, ly, h / 2.0, w, d, h)
    f.box("planter_rim", M["stone"], lx, ly, h + 3.0, w + 14.0, d + 14.0, 6.0)
    f.box("planter_soil", M["black"], lx, ly, h - 1.0, w - 26.0, d - 26.0, 4.0)
    if plant == "palm":
        palm(f, M, lx, ly, h=620.0, lean=70.0)
    elif plant == "shrub":
        shrub(f, M, lx, ly, r=min(w, d) * 0.38)
    elif plant == "flower":
        f.ell("flowerbed", M["coral"], lx, ly, h + 22.0, w * 0.34, d * 0.34, 26.0)


def bench(f, M, lx, ly, yaw=0.0):
    for dx in (-90.0, 90.0):
        x, y = _rot(lx, ly, yaw, dx, 0.0)
        f.box("bench_leg", M["steel"], x, y, 20.0, 10.0, 46.0, 40.0, yaw=yaw)
    f.box("bench_seat", M["white"], lx, ly, 46.0, 220.0, 48.0, 8.0, yaw=yaw)
    bx, by = _rot(lx, ly, yaw, 0.0, -20.0)
    f.box("bench_back", M["white"], bx, by, 74.0, 220.0, 8.0, 38.0, yaw=yaw, pitch=-10.0)


def lamp_post(f, M, lx, ly, h=760.0, yaw=0.0):
    f.box("lamp_base", M["steel"], lx, ly, 15.0, 62.0, 62.0, 30.0, yaw=yaw)
    f.cyl("lamp_pole", M["steel"], lx, ly, 30.0, h, 9.0)
    ax, ay = _rot(lx, ly, yaw, 60.0, 0.0)
    f.box("lamp_arm", M["steel"], ax, ay, h - 14.0, 120.0, 12.0, 10.0, yaw=yaw)
    hx, hy = _rot(lx, ly, yaw, 120.0, 0.0)
    f.box("lamp_head", M["steel"], hx, hy, h - 34.0, 92.0, 42.0, 18.0, yaw=yaw)
    f.box("lamp_led", M["glowwhite"], hx, hy, h - 44.0, 78.0, 32.0, 5.0, yaw=yaw)
    count("lamps")


def sag_lights(f, M, ax, ay, az, bx, by, bz, sag=45.0, step=140.0):
    dx, dy, dz = bx - ax, by - ay, bz - az
    ln = math.hypot(dx, dy)
    n = max(1, int(round(ln / step)))
    prev = None
    for i in range(n + 1):
        t = i / n
        px, py = ax + dx * t, ay + dy * t
        pz = az + dz * t - sag * 4.0 * t * (1.0 - t)
        if prev is not None:
            f.rod("festoon_wire", M["black"], prev, (px, py, pz), 2.0)
        f.ell("festoon_bulb", M["bulb"], px, py, pz - 9.0, 5.0, 5.0, 7.0)
        prev = (px, py, pz)


def railing(f, M, lx0, lx1, ly, z0=0.0, top=105.0, step=160.0):
    n = max(1, int(round(abs(lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box("rail_post", M["steel"], lx, ly, z0 + top / 2.0, 8.0, 8.0, top)
    f.tube("rail_top", M["steel"], (lx0, ly, z0 + top), (lx1, ly, z0 + top), 3.0)
    f.tube("rail_mid", M["steel"], (lx0, ly, z0 + top * 0.55), (lx1, ly, z0 + top * 0.55), 2.0)


# ------------------------------------------------------------------ the wharf and quay
def build_platform(f, M):
    """The wharf block under the whole terminal and its paved, striped top."""
    over = LAY["over_water"]
    z0 = LAY["z0"]
    base = (WZ - 900.0) if over else min(z0, LAY["quay"]) - 300.0
    f.slab("wharf_block", M["stone"], 4000.0, 74000.0, -28000.0, 28000.0, base - LAY["quay"], 0.0)
    # paving bands on top, each 2 cm proud, never two at one height
    f.slab("paving_quay", M["pave"], 4000.0, 22000.0, -27800.0, 27800.0, 2.0, 5.0)
    f.slab("paving_plaza", M["gridstone"], 22000.0, 34000.0, -24000.0, 24000.0, 2.0, 5.0)
    f.slab("paving_hall", M["pavedark"], 34000.0, 44000.0, -9000.0, 9000.0, 2.0, 5.0)
    f.slab("paving_road", M["asphalt"], 56200.0, 74000.0, -20000.0, 20000.0, 2.0, 4.0)
    f.slab("lawn_a", M["leaf"], 44000.0, 56000.0, -27800.0, -14000.0, 2.0, 4.0)
    f.slab("lawn_b", M["leaf"], 44000.0, 56000.0, 14000.0, 27800.0, 2.0, 4.0)
    f.slab("lawn_c", M["leaf"], 22000.0, 34000.0, -27800.0, -24000.0, 2.0, 4.0)
    f.slab("lawn_d", M["leaf"], 22000.0, 34000.0, 24000.0, 27800.0, 2.0, 4.0)
    f.slab("lawn_e", M["leaf"], 4000.0, 22000.0, -27800.0, -24000.0, 2.0, 4.0)
    f.slab("lawn_f", M["leaf"], 4000.0, 22000.0, 24000.0, 27800.0, 2.0, 4.0)
    f.slab("lawn_g", M["leaf"], 56000.0, 74000.0, -27800.0, -20000.0, 2.0, 4.0)
    f.slab("lawn_h", M["leaf"], 56000.0, 74000.0, 20000.0, 27800.0, 2.0, 4.0)
    # kerb line where the road meets the plaza lawns
    f.box("road_kerb", M["stone"], 56200.0, 0.0, 12.0, 20.0, 40000.0, 24.0)
    count("wharf")


def build_quay_edge(f, M, ly0, ly1):
    """Fenders, bollards, capstans, bitts, ladders, life rings and the edge stripe along the face."""
    # edge stripe and a low kerb at the very edge
    f.box("edge_stripe", M["glowwarm"], 4120.0, 0.0, 1.5, 240.0, 56000.0, 1.0)
    f.box("edge_kerb", M["stone"], 4300.0, 0.0, 8.0, 60.0, 56000.0, 16.0)
    # fenders hanging on the face (just outside the wharf wall at lx 4000)
    ly = ly0 + 400.0
    while ly <= ly1:
        f.box("fender_band", M["black"], 3960.0, ly, -190.0, 80.0, 170.0, 380.0)
        f.box("fender_strap", M["steel"], 3970.0, ly, -10.0, 60.0, 12.0, 30.0)
        ly += 2000.0
    # bollards every 30 m along the berth, capstans and bitts every 90 m
    ly = ly0 + 1000.0
    i = 0
    while ly <= ly1:
        bollard(f, M, 4700.0, ly)
        if i % 3 == 1:
            capstan(f, M, 5600.0, ly)
        if i % 3 == 2:
            bitts(f, M, 5600.0, ly)
        ly += 3000.0
        i += 1
    # ladders and life rings
    ly = ly0 + 2500.0
    while ly <= ly1:
        ladder(f, M, ly)
        ly += 6000.0
    ly = ly0 + 4500.0
    while ly <= ly1:
        life_ring(f, M, 4650.0, ly)
        ly += 6000.0
    # quay lamps along the walkway
    ly = -26000.0
    while ly <= 26000.0:
        lamp_post(f, M, 6200.0, ly, yaw=-90.0)
        ly += 3000.0
    f.light("quay", 7000.0, ly0 * 0.5, 800.0, 2600.0, 6000.0)
    f.light("quay", 7000.0, ly1 * 0.5, 800.0, 2600.0, 6000.0)


def bollard(f, M, lx, ly):
    f.cyl("bollard", M["black"], lx, ly, 0.0, 70.0, 22.0)
    f.cyl("bollard_cap", M["black"], lx, ly, 70.0, 85.0, 27.0)
    f.box("bollard_base", M["black"], lx, ly, 6.0, 92.0, 92.0, 12.0)


def capstan(f, M, lx, ly):
    f.cyl("capstan", M["steel"], lx, ly, 0.0, 42.0, 34.0)
    f.cyl("capstan_drum", M["steel"], lx, ly, 42.0, 68.0, 25.0)
    f.cyl("capstan_top", M["black"], lx, ly, 68.0, 74.0, 30.0)


def bitts(f, M, lx, ly):
    for dy in (-32.0, 32.0):
        f.cyl("bitt", M["black"], lx, ly + dy, 0.0, 62.0, 16.0)
    f.box("bitt_cross", M["black"], lx, ly, 52.0, 22.0, 90.0, 18.0)


def ladder(f, M, ly):
    for dy in (-22.0, 22.0):
        f.box("ladder_rail", M["steel"], 3990.0, ly + dy, -210.0, 10.0, 10.0, 420.0)
    for i in range(9):
        f.box("ladder_rung", M["steel"], 3990.0, ly, -30.0 - i * 44.0, 8.0, 44.0, 8.0)


def life_ring(f, M, lx, ly):
    f.box("ring_post", M["steel"], lx, ly, 60.0, 10.0, 10.0, 120.0)
    f.ell("ring_donut", M["coral"], lx, ly, 105.0, 32.0, 10.0, 32.0)
    f.box("ring_sign", M["glowwhite"], lx, ly, 160.0, 6.0, 46.0, 30.0)


def berth_pier(f, M):
    """The berth finger in the water: deck on piles, furniture, hut, and the stair tower."""
    x0, x1 = LAY["pier_x0"], 4000.0
    ly = LAY["ly_pier"]
    hw = 1200.0
    d = WZ + 120.0
    dz = d - LAY["quay"]                       # pier deck height in the frame (below the quay)
    g = Frame(f.b, f.ox, f.oy, f.oz + dz, f.yaw)   # frame standing on the pier deck
    f.slab("pier_deck", M["pavedark"], x0, x1, ly - hw, ly + hw, dz - 30.0, dz)
    for s in (-1.0, 1.0):
        f.box("pier_edge_beam", M["stone"], (x0 + x1) / 2.0, ly + s * (hw - 60.0),
              dz - 15.0, x1 - x0, 60.0, 90.0)
    px = x0 + 300.0
    while px <= x1:
        for s in (-1.0, 1.0):
            f.cyl("pier_pile", M["pavedark"], px, ly + s * (hw - 80.0),
                  WZ - 1500.0 - LAY["quay"], dz - 40.0, 26.0)
        f.box("pier_cross", M["stone"], px, ly, dz - 60.0, 40.0, 2.0 * hw - 60.0, 40.0)
        px += 600.0
    # furniture on the pier deck (frame g: z 0 is the deck top)
    px = x0 + 600.0
    while px <= x1 - 300.0:
        bollard(g, M, px, ly - hw + 220.0)
        g.box("pier_cleat", M["steel"], px + 300.0, ly + hw - 180.0, 3.0, 60.0, 20.0, 6.0)
        px += 1200.0
    px = x0 + 500.0
    while px <= x1:
        g.box("pier_fender", M["black"], px, ly + hw + 20.0, -200.0, 150.0, 40.0, 400.0)
        px += 1000.0
    # mooring hut
    hx = x0 + 700.0
    g.slab("hut_walls", M["white"], hx - 200.0, hx + 200.0, ly - 500.0, ly + 500.0, 0.0, 300.0)
    g.box("hut_roof", M["navy"], hx, ly, 330.0, 500.0, 1200.0, 40.0)
    g.box("hut_window", M["dglass"], hx - 205.0, ly, 160.0, 8.0, 700.0, 160.0)
    g.box("hut_door", M["navy"], hx + 205.0, ly - 300.0, 110.0, 8.0, 90.0, 220.0)
    # lamps down the pier
    px = x0 + 1500.0
    while px < x1 - 600.0:
        lamp_post(g, M, px, ly + hw - 260.0, h=520.0, yaw=180.0)
        px += 3000.0
    f.light("pier", (x0 + x1) / 2.0, ly, dz + 400.0, 1600.0, 4000.0)
    # steps up to the quay at the root
    step_h = -dz / 6.0
    for i in range(6):
        h = (i + 1) * step_h
        f.box("pier_step", M["stone"], x1 - 150.0 - i * 40.0, ly, dz + h / 2.0, 40.0, 900.0, h)
    # spiral stair tower at the pier head, up to deck 5
    build_stair_tower(f, M, x0 + 500.0, ly, d)
    count("berth_pier")


def build_stair_tower(f, M, cx, cy, base):
    """A round stair tower from the pier deck up to the gangway landing (deck 5)."""
    top = LAY["deck5"]
    rise = top - base
    z0 = base - LAY["quay"]
    f.cyl("tower_core", M["white"], cx, cy, z0 - 30.0, z0 + rise, 120.0)
    n = 56
    for i in range(n):
        a = math.radians(i * 6.4)
        z = z0 + (i + 0.5) * rise / n
        f.box("tower_step", M["steel"], cx + 330.0 * math.cos(a), cy + 330.0 * math.sin(a), z,
              150.0, 300.0, 8.0, yaw=math.degrees(a) + 90.0)
        f.box("tower_bal", M["glass"], cx + 500.0 * math.cos(a), cy + 500.0 * math.sin(a), z + 55.0,
              10.0, 200.0, 100.0, yaw=math.degrees(a) + 90.0)
    f.light("tower", cx, cy, z0 + rise + 100.0, 900.0, 2000.0)


# ------------------------------------------------------------------ the gangway bridge
def build_gangway(f, M):
    """Covered bridge from the boarding gallery to the stair tower, rising to deck 5."""
    ly = LAY["ly_pier"]
    x_tower = LAY["pier_x0"] + 500.0
    x_gal = 31500.0
    z0 = 850.0                 # boarding gallery floor, above the quay
    z1 = LAY["deck5"] - LAY["quay"]
    seg = 12
    for i in range(seg):
        t0, t1 = i / seg, (i + 1) / seg
        lx0 = x_gal + (x_tower - x_gal) * t0
        lx1 = x_gal + (x_tower - x_gal) * t1
        zz0 = z0 + (z1 - z0) * t0
        zz1 = z0 + (z1 - z0) * t1
        f.ramp("br_deck", M["white"], lx0, lx1, ly, zz0, zz1, 800.0, 34.0)
        f.ramp("br_glass", M["glass"], lx0, lx1, ly - 395.0, zz0 + 40.0, zz1 + 40.0, 10.0, 110.0)
        f.ramp("br_glass", M["glass"], lx0, lx1, ly + 395.0, zz0 + 40.0, zz1 + 40.0, 10.0, 110.0)
        f.ramp("br_roof", M["white"], lx0, lx1, ly, zz0 + 330.0, zz1 + 330.0, 940.0, 26.0)
        f.ramp("br_light", M["glowwhite"], lx0 + 20.0, lx1 - 20.0, ly, zz0 + 300.0, zz1 + 300.0, 60.0, 6.0)
        f.box("br_post", M["steel"], lx0, ly - 400.0, (zz0 + zz0 + 330.0) / 2.0, 12.0, 12.0, 330.0)
        f.box("br_post", M["steel"], lx0, ly + 400.0, (zz0 + zz0 + 330.0) / 2.0, 12.0, 12.0, 330.0)
        if i % 2 == 0 and lx0 > 4200.0:
            for s in (-1.0, 1.0):
                f.box("br_col", M["steel"], lx0, ly + s * 300.0, (zz0 - 30.0) / 2.0,
                      30.0, 30.0, zz0 - 30.0)
    # the tagged landing deck at the tower end
    lb = Batch()
    lf = Frame(lb, 0.0, 0.0, 0.0, 0.0)
    lf.box("landing_deck", M["white"], 0.0, 0.0, 0.0, 1100.0, 1000.0, 30.0)
    lf.box("landing_kerb", M["steel"], 520.0, 0.0, 20.0, 60.0, 1000.0, 40.0)
    lf.box("landing_kerb", M["steel"], -520.0, 0.0, 20.0, 60.0, 1000.0, 40.0)
    xw, yw = f.w(x_tower, ly)
    special_actor("gangway_landing", lb.q, ["WurkGangway"], xw, yw, LAY["deck5"], folder="/Berth")
    count("gangway")
    log(f"gangway bridge: {abs(x_gal - x_tower) / 100.0:.0f} m covered, deck-5 landing at "
        f"({xw:.0f}, {yw:.0f}, {LAY['deck5']:.0f}) tagged WurkGangway")


def build_gallery(f, M):
    """The boarding gallery at the hall front: upper floor, stairs up, doors, roof."""
    ly = LAY["ly_pier"]
    x0, x1 = 31600.0, 34000.0
    f.slab("gal_floor", M["stone"], x0, x1, ly - 1200.0, ly + 1200.0, 830.0, 850.0)
    f.slab("gal_lower", M["pavedark"], x0, x1, ly - 1200.0, ly + 1200.0, 2.0, 6.0)
    for lx in (x0 + 200.0, x1 - 200.0):
        for lyy in (ly - 1100.0, ly + 1100.0):
            f.box("gal_col", M["steel"], lx, lyy, 425.0, 50.0, 50.0, 850.0)
    f.box("gal_roof", M["white"], (x0 + x1) / 2.0, ly, 1180.0, x1 - x0 + 400.0, 2600.0, 40.0)
    f.box("gal_glass", M["glass"], x0 + 20.0, ly, 1000.0, 10.0, 2200.0, 240.0)
    # stairs from the plaza up to the gallery front
    for i in range(17):
        h = (i + 1) * 50.0
        f.box("gal_step", M["stone"], x0 - 60.0 - i * 52.0, ly, h / 2.0, 52.0, 800.0, h)
    for s in (-1.0, 1.0):
        for i in range(6):
            f.box("gal_rail", M["steel"], x0 - 100.0 - i * 160.0, ly + s * 410.0,
                  900.0 - i * 130.0, 10.0, 10.0, 110.0)
    f.light("gallery", (x0 + x1) / 2.0, ly, 1100.0, 1200.0, 3000.0)


# ------------------------------------------------------------------ the check-in hall
def build_hall(f, M):
    X0, X1 = 34000.0, 44000.0
    Y = 9000.0
    H = 1800.0
    f.slab("hall_floor", M["stone"], X0 + 40.0, X1, -Y, Y, 6.0, 24.0)
    f.box("hall_runner", M["navy"], (X0 + X1) / 2.0, 0.0, 25.0, X1 - X0 - 2000.0, 1800.0, 2.0)
    # front piers and glass
    ly = -Y
    while ly <= Y + 1.0:
        f.box("hall_pier", M["white"], X0, ly, H / 2.0, 140.0, 140.0, H)
        ly += 1500.0
    ly = -Y + 750.0
    while ly < Y - 1.0:
        if abs(ly) > 1800.0:
            f.box("hall_glass", M["glass"], X0 + 25.0, ly, 950.0, 10.0, 1320.0, 1700.0)
            f.box("hall_mullion", M["steel"], X0 + 25.0, ly, 950.0, 12.0, 20.0, 1700.0)
        ly += 1500.0
    # door frame band over the entrance bays
    f.box("hall_entry_head", M["navy"], X0, 0.0, 1740.0, 60.0, 3600.0, 120.0)
    # side walls: base, glass band, top band
    for s in (-1.0, 1.0):
        cx = (X0 + X1) / 2.0
        f.box("hall_side_base", M["white"], cx, s * Y, 500.0, X1 - X0, 70.0, 1000.0)
        f.box("hall_side_glass", M["glass"], cx, s * (Y - 5.0), 1250.0, X1 - X0 - 1200.0, 12.0, 500.0)
        f.box("hall_side_top", M["white"], cx, s * Y, 1650.0, X1 - X0, 70.0, 300.0)
    # back wall with a central opening
    for a, b in ((-Y, -1200.0), (1200.0, Y)):
        f.box("hall_back", M["white"], X1, (a + b) / 2.0, H / 2.0, 60.0, b - a, H)
    f.box("hall_back_head", M["white"], X1, 0.0, 1450.0, 60.0, 2400.0, 700.0)
    # roof, fascia, clerestory ridge
    f.box("hall_roof", M["white"], (X0 + X1) / 2.0, 0.0, H + 100.0, X1 - X0 + 1200.0, 2.0 * Y + 1200.0, 200.0)
    f.box("hall_fascia", M["black"], X0 - 495.0, 0.0, H + 60.0, 70.0, 2.0 * Y + 1200.0, 280.0)
    f.box("hall_ridge_frame", M["white"], 39000.0, 0.0, H + 310.0, 3200.0, 13000.0, 220.0)
    f.box("hall_ridge_glass", M["glass"], 39000.0, 0.0, H + 450.0, 2800.0, 12600.0, 60.0)
    for lyy in range(-5, 6):
        f.box("hall_ridge_mull", M["steel"], 39000.0, lyy * 2400.0, H + 440.0, 3000.0, 20.0, 80.0)
    # check-in counters
    for i in range(10):
        cy = -6750.0 + i * 1500.0
        f.box("counter_base", M["navy"], 37600.0, cy, 52.0, 70.0, 700.0, 104.0)
        f.box("counter_top", M["white"], 37600.0, cy, 108.0, 92.0, 720.0, 8.0)
        f.box("counter_screen", M["screen"], 37560.0, cy, 152.0, 6.0, 280.0, 42.0)
        f.box("counter_stem", M["black"], 37600.0, cy, 1030.0, 4.0, 4.0, 1440.0)
        f.box("counter_lamp", M["bulb"], 37600.0, cy, 300.0, 22.0, 22.0, 22.0)
        f.box("counter_seat", M["cushion"], 37900.0, cy, 55.0, 50.0, 50.0, 12.0)
        f.cyl("counter_seat_leg", M["steel"], 37900.0, cy, 10.0, 50.0, 5.0)
        f.box("counter_sign", M["glowwhite"], 37600.0, cy, 260.0, 8.0, 120.0, 30.0)
    # queue rails, serpentine in front of the counters
    for row in range(3):
        rx = 36400.0 - row * 400.0
        for k in range(8):
            f.cyl("que_post", M["steel"], rx, -6000.0 + k * 1600.0, 0.0, 100.0, 6.0)
        for k in range(7):
            f.box("que_belt", M["black"], rx, -5200.0 + k * 1600.0, 92.0, 6.0, 1450.0, 6.0)
    # self-service kiosks
    for i in range(6):
        ky = -7500.0 + i * 900.0
        f.box("kiosk_body", M["white"], 35200.0, ky, 70.0, 60.0, 120.0, 140.0)
        f.box("kiosk_screen", M["screen"], 35235.0, ky, 120.0, 6.0, 90.0, 70.0)
        f.box("kiosk_base", M["black"], 35200.0, ky, 4.0, 70.0, 130.0, 8.0)
    # security arches by the back doors
    for i in range(4):
        sy = -1800.0 + i * 1200.0
        for dy in (-350.0, 350.0):
            f.box("sec_post", M["steel"], 42800.0, sy + dy, 120.0, 60.0, 40.0, 240.0)
        f.box("sec_arch", M["steel"], 42800.0, sy, 255.0, 60.0, 740.0, 30.0)
        f.box("sec_screen", M["screen"], 42760.0, sy, 255.0, 6.0, 200.0, 30.0)
    # seating rows and planters
    for s in (-1.0, 1.0):
        for row in range(3):
            for k in range(5):
                sx = 40500.0 + row * 400.0
                sy = s * (3500.0 + k * 300.0)
                f.box("seat", M["cushion"], sx, sy, 48.0, 50.0, 60.0, 10.0)
                f.box("seat_back", M["cushion"], sx + 22.0, sy, 75.0, 10.0, 60.0, 55.0)
                f.cyl("seat_leg", M["steel"], sx, sy, 0.0, 43.0, 5.0)
    for lyy in (-8200.0, 8200.0):
        planter(f, M, 35800.0, lyy, w=260.0, d=160.0, plant="shrub")
        planter(f, M, 42000.0, lyy, w=260.0, d=160.0, plant="flower")
    # the ring chandelier
    for k in range(24):
        a = math.radians(k * 15.0)
        f.box("chand_glow", M["glowwhite"], 39000.0 + 900.0 * math.cos(a), 900.0 * math.sin(a),
              1480.0, 250.0, 64.0, 30.0, yaw=math.degrees(a))
    for k in range(8):
        a = math.radians(k * 45.0)
        f.box("chand_rod", M["steel"], 39000.0 + 900.0 * math.cos(a), 900.0 * math.sin(a),
              1690.0, 4.0, 4.0, 420.0)
    # signs
    f.text("hall_name", "WURK OCEAN TERMINAL", X0 - 30.0, 0.0, 1560.0, 180.0, 150.0, WHITE_TEXT)
    f.text("hall_checkin", "CHECK-IN  A  B  C", 37200.0, 0.0, 1450.0, 180.0, 70.0, COOL_TEXT)
    f.text("hall_gate", "BOARDING", 33000.0, LAY["ly_pier"], 1500.0, 180.0, 60.0, WARM_TEXT)
    # the departures board on the back wall
    f.box("board_frame", M["black"], 43830.0, 0.0, 1280.0, 40.0, 2500.0, 1180.0)
    f.box("board_panel", M["dglass"], 43805.0, 0.0, 1280.0, 10.0, 2380.0, 1060.0)
    f.box("board_header", M["glowcool"], 43795.0, 0.0, 1790.0, 6.0, 2380.0, 70.0)
    f.text("board_title", "DEPARTURES", 43785.0, 0.0, 1790.0, 180.0, 44.0, COOL_TEXT)
    f.light("hall", 39000.0, 0.0, 1500.0, 3000.0, 7000.0)
    f.light("hall", 36200.0, 0.0, 1300.0, 1800.0, 5000.0)
    count("hall")


def build_lounge(f, M):
    X0, X1 = 34000.0, 40000.0
    Y0, Y1 = 9035.0, 14200.0
    H = 800.0
    f.slab("lng_floor", M["teak"], X0, X1, Y0, Y1, 6.0, 22.0)
    f.box("lng_carpet", M["lounge"], (X0 + X1) / 2.0, (Y0 + Y1) / 2.0, 23.0, X1 - X0 - 600.0,
          Y1 - Y0 - 600.0, 2.0)
    # glass walls with a door gap on the hall side
    f.box("lng_glass", M["glass"], X0 + 20.0, (Y0 + Y1) / 2.0, 420.0, 10.0, Y1 - Y0, 760.0)
    f.box("lng_glass", M["glass"], (X0 + X1) / 2.0, Y1 - 10.0, 420.0, X1 - X0, 10.0, 760.0)
    f.box("lng_glass", M["glass"], X1 - 10.0, (Y0 + Y1) / 2.0, 420.0, 10.0, Y1 - Y0, 760.0)
    for lx in (X0 + 20.0, X1 - 10.0):
        for lyy in (Y0, Y1 - 10.0):
            f.box("lng_mull", M["steel"], lx, lyy, 420.0, 22.0, 22.0, 760.0)
    # roof and fascia
    f.box("lng_roof", M["white"], (X0 + X1) / 2.0, (Y0 + Y1) / 2.0, H + 20.0, X1 - X0 + 400.0,
          Y1 - Y0 + 400.0, 40.0)
    f.box("lng_fascia", M["navy"], (X0 + X1) / 2.0, Y1 + 190.0, H + 20.0, X1 - X0 + 400.0, 20.0, 60.0)
    # L bar: front counter and return
    f.box("bar_base",  M["navy"], 38000.0, 12800.0, 55.0, 900.0, 120.0, 110.0)
    f.box("bar_top", M["stone"], 38000.0, 12800.0, 113.0, 960.0, 160.0, 6.0)
    f.box("bar_base", M["navy"], 38350.0, 12000.0, 55.0, 120.0, 1500.0, 110.0)
    f.box("bar_top", M["stone"], 38350.0, 12000.0, 113.0, 160.0, 1560.0, 6.0)
    # back bar with bottles
    f.box("backbar", M["navy"], 39800.0, 12600.0, 100.0, 100.0, 2600.0, 200.0)
    for k in range(9):
        f.box("backbar_shelf", M["steel"], 39730.0, 11500.0 + k * 250.0, 170.0, 30.0, 220.0, 6.0)
        for j in range(4):
            mk = ("coral", "green", "brass", "glowwarm")[(k + j) % 4]
            f.cyl("bottle", M[mk], 39700.0, 11400.0 + k * 250.0 + j * 50.0, 176.0, 30.0, 7.0)
    # stools
    for k in range(8):
        sy = 11200.0 + k * 400.0
        f.cyl("stool_seat", M["cushion"], 37400.0, sy, 62.0, 74.0, 24.0)
        f.cyl("stool_leg", M["steel"], 37400.0, sy, 0.0, 62.0, 5.0)
        f.cyl("stool_foot", M["steel"], 37400.0, sy, 2.0, 4.0, 18.0)
    # sofa clusters and low tables
    for i, (cx, cy) in enumerate(((35200.0, 10500.0), (35200.0, 13000.0), (36400.0, 9900.0),
                                 (36600.0, 13600.0))):
        f.box("sofa_base", M["cushion"], cx, cy, 24.0, 240.0, 90.0, 48.0)
        f.box("sofa_back", M["cushion"], cx - 110.0, cy, 44.0, 20.0, 90.0, 40.0)
        f.box("sofa_arm", M["cushion"], cx, cy - 45.0, 34.0, 240.0, 12.0, 20.0)
        f.box("sofa_arm", M["cushion"], cx, cy + 45.0, 34.0, 240.0, 12.0, 20.0)
        f.cyl("low_table", M["stone"], cx + 240.0, cy, 20.0, 40.0, 44.0)
    # pendant lights over the bar
    for k in range(6):
        py = 11400.0 + k * 400.0
        f.box("pend_stem", M["black"], 37800.0, py, 520.0, 3.0, 3.0, 540.0)
        f.ell("pend_shade", M["brass"], 37800.0, py, 240.0, 34.0, 34.0, 30.0)
        f.ell("pend_bulb", M["bulb"], 37800.0, py, 222.0, 12.0, 12.0, 12.0)
    # plants
    planter(f, M, 34300.0, 9400.0, w=120.0, d=120.0, plant="palm")
    planter(f, M, 39600.0, 9400.0, w=120.0, d=120.0, plant="shrub")
    # terrace outside
    f.slab("ter_floor", M["teak"], 34200.0, 39600.0, 14400.0, 17600.0, 2.0, 8.0)
    for k in range(6):
        tx = 34700.0 + k * 900.0
        f.cyl("umb_pole", M["steel"], tx, 16000.0, 8.0, 260.0, 4.0)
        f.cyl("umb_top", M["white"], tx, 16000.0, 260.0, 275.0, 180.0)
        f.box("lounger", M["white"], tx, 15200.0, 26.0, 170.0, 55.0, 8.0)
        f.box("lounger_back", M["white"], tx - 80.0, 15200.0, 55.0, 8.0, 55.0, 50.0, pitch=-30.0)
    railing(f, M, 34200.0, 39600.0, 17700.0)
    f.text("lng_name", "HORIZON LOUNGE", 37000.0, Y1 - 5.0, 640.0, 0.0, 70.0, WARM_TEXT)
    f.light("lounge", 37000.0, 12000.0, 600.0, 1500.0, 4000.0)
    f.light("lounge", 36000.0, 11000.0, 500.0, 800.0, 2800.0)
    count("lounge")


def build_service(f, M):
    """Baggage hall and offices behind the hall, plus its roof plant."""
    X0, X1 = 44100.0, 56000.0
    Y = 14000.0
    H = 1400.0
    f.slab("serv_block", M["white"], X0, X1, -Y, Y, 2.0, H)
    f.box("serv_band", M["glass"], (X0 + X1) / 2.0, -Y - 5.0, 950.0, X1 - X0 - 2000.0, 12.0, 500.0)
    f.box("serv_band", M["glass"], (X0 + X1) / 2.0, Y + 5.0, 950.0, X1 - X0 - 2000.0, 12.0, 500.0)
    f.box("serv_roofedge", M["black"], (X0 + X1) / 2.0, -Y - 20.0, H + 20.0, X1 - X0, 40.0, 80.0)
    f.box("serv_roofedge", M["black"], (X0 + X1) / 2.0, Y + 20.0, H + 20.0, X1 - X0, 40.0, 80.0)
    # loading canopy at the back
    f.box("load_canopy", M["steel"], X1 + 600.0, 0.0, 700.0, 1400.0, 12000.0, 40.0)
    for lyy in (-5000.0, 0.0, 5000.0):
        f.cyl("load_col", M["steel"], X1 + 1200.0, lyy, 0.0, 680.0, 12.0)
        f.box("load_door", M["navy"], X1 - 5.0, lyy, 250.0, 10.0, 600.0, 460.0)
    for k in range(6):
        f.box("roof_plant", M["steel"], 46500.0 + k * 1600.0, -8000.0, H + 60.0, 500.0, 400.0, 120.0)
    for k in range(4):
        f.box("roof_solar", M["dglass"], 48000.0 + k * 1800.0, 9000.0, H + 40.0, 1400.0, 900.0, 12.0, pitch=12.0)
    f.text("serv_sign", "BAGGAGE  /  STAFF", 45000.0, -Y - 8.0, 1180.0, 270.0, 55.0, WHITE_TEXT)
    count("service")


def build_dropoff(f, M):
    """The taxi drop-off loop with its canopy, bollards and sign."""
    for s in (-1.0, 1.0):
        f.box("drop_kerb", M["stone"], 63000.0, s * 4600.0, 14.0, 13200.0, 40.0, 28.0)
    f.box("drop_lane", M["asphalt"], 63000.0, 0.0, 8.0, 13200.0, 9000.0, 6.0)
    for lx in (57000.0, 60000.0, 63000.0, 66000.0, 69000.0):
        for s in (-1.0, 1.0):
            f.box("drop_dash", M["white"], lx, s * 4400.0, 11.5, 300.0, 24.0, 1.0)
    # canopy over the pick-up curb
    for lx in (59500.0, 62500.0, 65500.0):
        for s in (-1.0, 1.0):
            f.cyl("drop_col", M["steel"], lx, s * 5200.0, 0.0, 640.0, 14.0)
    f.box("drop_roof", M["white"], 62500.0, 0.0, 660.0, 9000.0, 12000.0, 34.0)
    f.box("drop_roof_edge", M["navy"], 62500.0, 0.0, 660.0, 9200.0, 12200.0, 10.0)
    for k in range(10):
        f.box("drop_light", M["glowwhite"], 58500.0 + k * 900.0, 0.0, 640.0, 200.0, 200.0, 6.0)
    for lx in (59000.0, 61000.0, 63000.0, 65000.0, 67000.0):
        f.box("drop_bollard", M["black"], lx, 4800.0, 45.0, 30.0, 30.0, 90.0)
    f.box("cart_rack", M["steel"], 68000.0, -6000.0, 60.0, 300.0, 600.0, 120.0)
    for k in range(3):
        f.box("cart", M["steel"], 68000.0, -6000.0 + (k - 1) * 160.0, 30.0, 120.0, 100.0, 50.0)
    f.text("drop_sign", "TAXI  /  DROP-OFF", 62500.0, 0.0, 520.0, 270.0, 70.0, WHITE_TEXT)
    f.light("dropoff", 62500.0, 0.0, 500.0, 1400.0, 4000.0)


# ------------------------------------------------------------------ the waterfront plaza
def build_plaza(f, M):
    cx, cy = 27000.0, 0.0
    # paving pattern: contrasting cross bands on the plaza paving
    f.box("plaza_band", M["stone"], 27000.0, 0.0, 6.0, 12000.0, 300.0, 2.0)
    f.box("plaza_band", M["stone"], 27000.0, 0.0, 6.0, 300.0, 24000.0, 2.0)
    # fountain: ring wall, water, jets, sculpture
    for k in range(36):
        a = math.radians(k * 10.0)
        f.box("fount_wall", M["stone"], cx + 1300.0 * math.cos(a), cy + 1300.0 * math.sin(a),
              30.0, 260.0, 80.0, 60.0, yaw=math.degrees(a) + 90.0)
    f.cyl("fount_water", M["water"], cx, cy, 10.0, 24.0, 1290.0)
    f.cyl("fount_base", M["stone"], cx, cy, 0.0, 12.0, 1400.0)
    for k in range(12):
        a = math.radians(k * 30.0)
        jx, jy = cx + 700.0 * math.cos(a), cy + 700.0 * math.sin(a)
        f.cyl("jet", M["water"], jx, jy, 26.0, 300.0, 8.0)
        f.ell("jet_tip", M["glowwhite"], jx, jy, 310.0, 12.0, 12.0, 22.0)
    f.cyl("sculpt_core", M["steel"], cx, cy, 24.0, 500.0, 60.0)
    for k in range(3):
        for j in range(20):
            a = math.radians(j * 18.0 + k * 6.0)
            r = 260.0 - k * 60.0
            f.box("sculpt_ring", M["brass"], cx + r * math.cos(a), cy + r * math.sin(a),
                  420.0 + k * 80.0, 120.0, 40.0, 40.0, yaw=math.degrees(a) + 90.0)
    f.light("plaza", cx, cy, 500.0, 2200.0, 5000.0)
    # benches round the fountain, facing it
    for k in range(8):
        a = math.radians(k * 45.0 + 22.0)
        bench(f, M, cx + 2400.0 * math.cos(a), cy + 2400.0 * math.sin(a),
              yaw=math.degrees(a) + 270.0)
    # palm groups
    for px, py in ((23600.0, 9000.0), (24200.0, -9500.0), (30500.0, 8500.0), (31000.0, -9000.0),
                   (23000.0, 18000.0), (32000.0, 18000.0), (23000.0, -18000.0), (32000.0, -18000.0),
                   (26000.0, 14000.0), (28500.0, -14000.0)):
        palm(f, M, px, py, h=950.0 + (px + py) % 200.0, lean=120.0)
    # pergola with festoon lights
    px0, px1, py = 25200.0, 28200.0, -17000.0
    for lx in (px0, px1):
        for s in (-1.0, 1.0):
            f.box("perg_post", M["white"], lx, py + s * 900.0, 160.0, 24.0, 24.0, 320.0)
    for s in (-1.0, 1.0):
        f.box("perg_beam", M["white"], (px0 + px1) / 2.0, py + s * 900.0, 330.0, px1 - px0, 26.0, 26.0)
    lx = px0
    while lx <= px1:
        f.box("perg_slat", M["white"], lx, py, 348.0, 14.0, 1900.0, 12.0)
        lx += 150.0
    sag_lights(f, M, px0, py, 320.0, px1, py, 320.0, sag=60.0, step=160.0)
    for k in range(3):
        bench(f, M, (px0 + px1) / 2.0, py - 500.0 + k * 500.0, yaw=180.0)
    # kiosks
    kiosk(f, M, 24500.0, 15500.0, "BAYSIDE BITES")
    kiosk(f, M, 29500.0, -15500.0, "SALT & CITRUS")
    # flagpoles on the plaza, clear of the gangway line
    for k in range(3):
        fx = 25000.0
        fy = 13000.0 + k * 1700.0
        f.cyl("flag_pole", M["steel"], fx, fy, 0.0, 1400.0, 8.0)
        f.box("flag", M[("coral", "white", "sea")[k]], fx + 10.0, fy + 60.0, 1280.0, 6.0, 160.0, 90.0)
    # entrance planters
    for s in (-1.0, 1.0):
        planter(f, M, 33800.0, s * 10500.0, w=400.0, d=200.0, h=90.0, plant="palm")
    count("plaza")


def kiosk(f, M, lx, ly, name):
    f.slab("kiosk_walls", M["white"], lx - 160.0, lx + 160.0, ly - 220.0, ly + 220.0, 0.0, 300.0)
    f.box("kiosk_roof", M["navy"], lx, ly, 330.0, 420.0, 560.0, 30.0)
    f.box("kiosk_counter", M["stone"], lx - 170.0, ly, 118.0, 60.0, 380.0, 12.0)
    f.box("kiosk_window", M["dglass"], lx - 165.0, ly, 220.0, 8.0, 340.0, 120.0)
    f.box("kiosk_menu", M["screen"], lx - 180.0, ly, 280.0, 4.0, 260.0, 60.0)
    f.box("kiosk_stool", M["cushion"], lx - 380.0, ly - 120.0, 55.0, 40.0, 40.0, 10.0)
    f.cyl("kiosk_stool_leg", M["steel"], lx - 380.0, ly - 120.0, 0.0, 50.0, 4.0)
    f.box("kiosk_awning", M[("coral", "sea")[0 if ly > 0 else 1]], lx - 200.0, ly, 300.0, 140.0, 420.0, 12.0,
          pitch=12.0)
    f.text("kiosk_name", name, lx - 182.0, ly, 240.0, 180.0, 38.0, WARM_TEXT)


def build_grounds(f, M):
    """Lawn planting, hedges, walk lights and the site's back path."""
    for lyy in (-25000.0, 25000.0):
        hedge(f, M, 42000.0, 55000.0, lyy)
    for lx in range(5):
        for s in (-1.0, 1.0):
            palm(f, M, 46000.0 + lx * 2200.0, s * 22000.0, h=850.0, lean=90.0)
    for k in range(8):
        shrub(f, M, 45000.0 + k * 1300.0, -15500.0 + 31000.0 * (k % 2), r=110.0)
    # benches and lamps on the lawns either side of the service block
    for k in range(5):
        bench(f, M, 46000.0 + k * 1400.0, 20000.0, yaw=0.0)
        bench(f, M, 46000.0 + k * 1400.0, -20000.0, yaw=180.0)
    lamp_post(f, M, 47000.0, 25000.0, yaw=180.0)
    lamp_post(f, M, 52000.0, -25000.0, yaw=0.0)
    lamp_post(f, M, 70000.0, 25000.0, yaw=180.0)


# ------------------------------------------------------------------ doors, berth, board
def door_leaf(idx, x, y, z, yaw, w=160.0, h=260.0):
    a = ea.spawn_actor_from_object(unreal.load_asset(CUBE), unreal.Vector(x, y, z + h / 2.0),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"door_{idx}")
    a.set_actor_scale3d(unreal.Vector(0.10, w / 100.0, h / 100.0))
    a.set_folder_path(FOLDER + "/Doors")
    try:
        a.static_mesh_component.set_material(0, M["glass"])
    except Exception as e:  # noqa: BLE001
        log(f"  note: door material not set: {e}")
    set_tags(a, ["WurkDoor", "door:slide"])
    count("doors")


def build_doors(f, M):
    """Sliding entrance leaves in the hall front, plus frames and the boarding gallery doors."""
    X0 = 34000.0
    idx = 0
    for k in range(4):
        ly = -1350.0 + k * 900.0
        bx, by = f.w(X0, ly)
        door_leaf(idx, bx, by, LAY["quay"], f.yaw)
        idx += 1
    for ly in (-1800.0, -900.0, 0.0, 900.0, 1800.0):
        f.box("door_jamb", M["steel"], X0, ly, 1300.0, 30.0, 12.0, 2600.0)
    f.box("door_head", M["steel"], X0, 0.0, 270.0, 30.0, 3600.0, 40.0)


def build_berth(f, M):
    """The berth marker actor for WurkitVoyage, at the voyage's terminal point."""
    bx, by, bz = LAY["b"]
    bare_actor("berth_1", bx, by, bz, ["WurkShipBerth", "name:Wurk Ocean Terminal"], folder="/Berth")
    # a lit berth number sign on the quay at the berth midpoint
    lx, ly = 4400.0, LAY["ly_b0"]
    f.box("berth_sign_frame", M["black"], lx, ly, 260.0, 30.0, 260.0, 520.0)
    f.box("berth_sign_face", M["glowcool"], lx - 18.0, ly, 260.0, 6.0, 220.0, 470.0)
    f.text("berth_num", "1", lx - 22.0, ly, 300.0, 180.0, 170.0, COOL_TEXT)
    f.text("berth_name", "WURK OCEAN TERMINAL", lx - 22.0, ly, 140.0, 180.0, 30.0, COOL_TEXT)
    count("berth")
    log(f"berth marker at ({bx:.0f}, {by:.0f}, {bz:.0f}) tagged WurkShipBerth (450 m berth along the quay)")


def board_actor(x, y, z, yaw):
    """The departures board's text actor, tagged WurkShipBoard: WurkitVoyage fills its lines."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", "WURK VOYAGES\nBoarding soon")
    except Exception:  # noqa: BLE001
        c.set_text("WURK VOYAGES\nBoarding soon")
    c.set_editor_property("world_size", 46.0)
    c.set_editor_property("text_render_color", unreal.Color(r=190, g=235, b=255, a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_LEFT)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  board alignment not set: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "shipboard")
    a.set_folder_path(FOLDER + "/Signs")
    set_tags(a, ["WurkShipBoard"])
    count("boards")
    return a


# ------------------------------------------------------------------ texts and lights
def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color, tags in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            if tags:
                set_tags(a, tags)
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2900.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label + f"_{n:02d}")
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ run
def clear_own():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    global WORLD, CLEAR, SEA
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    M.update(build_materials())
    n_old = clear_own()
    log(f"destroyed {n_old} {P}* actors from an earlier run")
    rect, z0, new_ground, way = read_site()
    plan(rect, z0, new_ground, way)
    CLEAR = CC.Clearance(own_prefix=P, log=log)
    SEA = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    f = Frame(b, LAY["fw_x"], LAY["ymid"], LAY["quay"], LAY["yaw"])

    base = (WZ - 900.0) if LAY["over_water"] else min(LAY["z0"], LAY["quay"]) - 300.0
    ok_platform = zone(f, 4000.0, 74000.0, -28000.0, 28000.0, base, LAY["quay"] + 2400.0,
                       "cruise terminal platform", clr=SEA)
    pier_mid = LAY["ly_pier"]
    ok_berth = zone(f, LAY["pier_x0"] - 1000.0, 4000.0, pier_mid - 1600.0, pier_mid + 1600.0,
                    WZ - 1600.0, LAY["deck5"] + 400.0, "berth pier and gangway", clr=SEA)

    if ok_platform:
        build_platform(f, M)
        build_quay_edge(f, M, max(-27400.0, LAY["ly_b0"] - 22500.0), min(27400.0, LAY["ly_b0"] + 22500.0))
        build_gallery(f, M)
        build_hall(f, M)
        build_lounge(f, M)
        build_service(f, M)
        build_dropoff(f, M)
        build_plaza(f, M)
        build_grounds(f, M)
        build_doors(f, M)
        build_berth(f, M)
        board_actor(*f.w(43785.0, 0.0), LAY["quay"] + 1280.0, f.yaw + 180.0)
        claim(f, 4000.0, 74000.0, -28000.0, 28000.0, base, LAY["quay"] + 2400.0)
        log("terminal built")
    else:
        log("terminal platform blocked: nothing built on the site")

    if ok_berth:
        berth_pier(f, M)
        build_gangway(f, M)
        claim(f, LAY["pier_x0"] - 1000.0, 4000.0, pier_mid - 1600.0, pier_mid + 1600.0,
              WZ - 1600.0, LAY["deck5"] + 400.0, clr=SEA)
        log("berth pier and gangway built")
    else:
        log("berth pier blocked: no pier, gangway or berth marker")

    b.flush()
    spawn_texts()
    spawn_lights()
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(os.path.abspath(__file__))[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "cruise_terminal")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[crtx] ERROR\n" + traceback.format_exc())
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
