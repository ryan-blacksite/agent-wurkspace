"""par_canal_side_galleries: canal-side galleries with cafes (SWARM.md job 830).

Job (unreal/Jobs/SWARM.md table row 830, word for word): "Canal-side galleries with cafes:
white gallery fronts on the canals with sculpture terraces and coffee bars |
pccgx_ | City/Paradise/CanalGalleries | | open"

Governing text read in full: RULES.md (incl. the City build-out rules: additions only,
every spot checked with city_clear.Clearance, never save, destroy only your own prefix),
the SWARM.md intro ("the city is a utopia ... tons of places to hang out", Dec 13), the
"City build-out" (jobs 24-33) and "Outside cleanup" (jobs 42-53) sections, the Wave 2
rules, and "Passes on 752-789 and paradise layer 8 (797-837)": 818-837 are add-only
hangouts -- own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier
job's pieces. No final pass. There is no dedicated section for this row, so the canal
is the one built canal: the east-pad canal corridor of job 42 (bayx_east_blocks.json,
read at run time: pad x 24000..40000, corridor y -2000..2000, water band y -1000..1000,
10 m promenades on both banks, sidewalk top from the json). Job 71 owns the water and
banks, job 43 the block podiums behind the promenades, job 44/554 the promenade life:
this job builds only in the searched gaps on the promenades' back strip and never
touches a street, the water, a bridge span or another job's piece.

Where: candidate sites 27 m wide along the canal on the back 5.5 m of each promenade
(north strip y 1450..2000, south strip y -2000..-1450), stepped at y 1400..1450, so
at least 4 m of promenade walking lane stays clear at the water's edge. Sites are
searched centre-out from a lattice inside job 42's promenade rectangles (x-shifts
0, +-550, +-1100, +-1650 cm), kept clear of the road-bridge span (the promenade
rectangles already split there), at least 45 m apart on the same bank. Footbridge
spans are crossed in plan only: their decks and landings stay at y 1250 and toward
the water, behind our strip's front step at y 1400, and Clearance checks the built
bridges piece by piece. Every try must pass city_clear.Clearance
(own_prefix="pccgx_") over the whole site box and trace flat promenade ground
(clear.ground at four points, spread at most 20 cm, within 50 cm of the json sidewalk
top); a passing site is claimed whole before the next is searched. Up to four
galleries are built (north bank first at each x); a bank with no clear site is logged
and left empty. The promenades stand whether or not job 71 has cut the canal yet, so
the galleries build on the traced promenade level either way.

What each gallery builds (every piece instanced, one ISM actor per part/material/mesh;
existing materials and meshes only, no new assets, nothing hidden, nothing removed
except its own pccgx_ actors):
- A white gallery pavilion (17 x 5.5 m) at one end of the site: pale stone floor on a
  low plinth, white back and side walls with panel joints, a tall glass front between
  white piers with black mullions, transom and double glass doors with steel pulls, a
  white fascia band carrying a dark sign panel with the gallery's lit invented name,
  a roof slab on overhangs with a dark membrane, a glazed skylight and a capped vent.
  Inside, seen through the glass: three framed canvases on the back wall, a stone
  bench with catalogues facing them, a track-light bar on rods, two display plinths
  with small sculptures, and a coffee bar along the back wall -- finned dark counter
  with a granite top and brass foot rail, back shelves with bottles, an espresso
  machine, a glass pastry case with cakes, cup stacks, three stools and a menu board.
- A sculpture terrace (9.2 x 5.5 m) beside it, decked in stone with a dark border:
  three sculptures on stone plinths with dark caps, uplight lenses and title plaques
  (a segmented steel ring on a stem, three twisted white slabs, a black orb on a drum
  with a steel equator band, rotating by site); two cafe tables with cups and chairs
  facing their tables under a cream umbrella; a festoon span with warm bulbs between
  two poles at the front corners; a shrub planter along the back edge.
- A low shrub planter in the 80 cm gap between pavilion and terrace, and one warm
  shadowless point light inside and one over the terrace per gallery (8 total,
  capped, the rest emissive). No people, no real brands, no browns (white stone,
  pale stone, granite, black and brushed steel, brass trim, cream canvas).

Run in the live editor (PC session only, after jobs 42 and 43):
    py "Scripts/par_canal_side_galleries.py"
Log: par_canal_side_galleries.txt next to this script. Never saves. Safe to re-run:
every reused asset path is loaded first (a missing one stops the run before anything
is destroyed), then every pccgx_* actor is destroyed and the galleries rebuilt.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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
eal = unreal.EditorAssetLibrary

P = "pccgx_"
FOLDER = "City/Paradise/CanalGalleries"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

NAMES = ["CANAL ATELIER", "THE LONG GALLERY", "VESSEL GALLERY", "HALCYON GALLERY"]
MAX_GALLERIES = 4
MAX_LIGHTS = 8
MIN_SEP = 4500.0          # same-bank galleries at least this far apart (centre to centre)
SITE_W = 2700.0           # site width along the canal
SITE_LY_BACK = -275.0     # site strip (building strip) half-depths, ly toward the water
SITE_LY_FRONT = 275.0
STEP_LY_FRONT = 325.0     # front step slab reaches this far toward the water
FLOOR_H = 16.0            # pavilion floor / terrace deck top over the promenade
ROOF_TOP = 680.0          # clearance height over the promenade (vent cap is the tallest)
SHIFTS = (0.0, 550.0, -550.0, 1100.0, -1100.0, 1650.0, -1650.0)
ART_KEYS = ("art_blue", "art_teal", "art_gold", "art_grey")

# Existing materials only (every path checked under unreal/Content/ on this branch).
MATS = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "pale": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "darkmetal": "/Game/City/Furniture/M_Furn_DarkMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "cream": "/Game/City/StreetLife/M_Lifex_UmbCream",
    "slate": "/Game/City/RiverWalk/Life/M_Rwx_CushionCharcoal",
    "canvas": "/Game/City/RiverWalk/Life/M_Rwx_CanvasWhite",
    "art_blue": "/Game/City/Storefronts/MI/MI_SF_Panel_boutique",
    "art_teal": "/Game/City/Storefronts/MI/MI_SF_Panel_jewel",
    "art_gold": "/Game/City/Storefronts/MI/MI_SF_Panel_cafe",
    "art_grey": "/Game/City/Storefronts/MI/MI_SF_Panel_upper",
    "bloom_red": "/Game/City/StreetLife/M_Lifex_FlowerRed",
    "bloom_gold": "/Game/City/StreetLife/M_Lifex_FlowerGold",
    "bloom_white": "/Game/City/StreetLife/M_Lifex_FlowerWhite",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "tabletop": "/Game/City/StreetLife/M_Lifex_TableTop",
    "panel": "/Game/City/Signage/M_SGN_Panel",
    "bottle": "/Game/City/Storefronts/M_SF_Bottle",
}
MESHES = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",   # ~1 m at scale 1, pivot at the soil
}
TEXT_MATS = ("/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text")
NO_SHADOW = ("glow", "glass", "bulb", "wire", "lens")

PLAN = {"walk_z": -3719.5, "bridges": [], "promenades": []}
L = []
CNT = {}
M = {}
_sds = [None]
_flagged = set()
_text_mat = [None, False]


def log(msg):
    L.append(str(msg))
    print("[pccgx] " + str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


# ------------------------------------------------------------------ plan (job 42's json)
def _num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def load_plan():
    """Promenade rectangles, bridge spans and the sidewalk level from
    bayx_east_blocks.json. A missing file falls back to job 42's nominal constants
    (logged); a malformed one stops the run before anything is destroyed."""
    fallback_prom = [[24038.5, 31300.0, -2000.0, -1000.0], [32300.0, 39961.5, -2000.0, -1000.0],
                     [24038.5, 31300.0, 1000.0, 2000.0], [32300.0, 39961.5, 1000.0, 2000.0]]
    fallback_bridges = [(30800.0, 32800.0), (24038.5, 24600.0), (39400.0, 39961.5),
                        (27400.0, 28000.0), (35800.0, 36400.0)]
    if not os.path.exists(BLOCKS_JSON):
        log(f"WARNING: {BLOCKS_JSON} missing: using job 42's nominal promenade constants")
        PLAN["promenades"] = fallback_prom
        PLAN["bridges"] = fallback_bridges
        return
    with open(BLOCKS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    levels = data.get("levels") or {}
    wz = _num(levels.get("sidewalk_top"))
    if wz is not None:
        PLAN["walk_z"] = float(wz)
    canal = data.get("canal")
    if not isinstance(canal, dict):
        raise RuntimeError("bayx_east_blocks.json has no canal section: job 42's plan changed?")
    prom = []
    for r in canal.get("promenades") or []:
        if isinstance(r, list) and len(r) == 4 and all(_num(v) is not None for v in r):
            prom.append([float(v) for v in r])
    if not prom:
        raise RuntimeError("bayx_east_blocks.json lists no canal promenades: job 42's plan changed?")
    PLAN["promenades"] = prom
    bridges = []
    for b in canal.get("bridges") or []:
        if isinstance(b, dict) and _num(b.get("x0")) is not None and _num(b.get("x1")) is not None:
            bridges.append((float(b["x0"]), float(b["x1"])))
    PLAN["bridges"] = bridges or fallback_bridges
    log(f"plan from bayx_east_blocks.json: sidewalk top z {PLAN['walk_z']:.1f}, "
        f"{len(prom)} promenade rects, bridge spans {PLAN['bridges']}")


def load_materials():
    """Every reused material/mesh must exist on main; a missing one stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"reused material missing on main: {key} {path}")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"reused material did not load: {key} {path}")
        M[key] = mat
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"reused mesh missing on main: {key} {path}")
    if not any(eal.does_asset_exist(p) and unreal.load_asset(p) is not None for p in TEXT_MATS):
        raise RuntimeError(f"no text material found (tried {', '.join(TEXT_MATS)})")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


# ------------------------------------------------------------------ instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def ism_actor(label, mesh, mk, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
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
    if mk is not None:
        comp.set_material(0, M[mk])
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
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
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key). box() takes a centre and
    full sizes; boxr() takes an x/y/z range; cyl() is vertical between two heights."""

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
            log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{zc:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def boxr(self, label, mk, x0, x1, y0, y1, z0, z1):
        """An axis-aligned box from ranges (either order given)."""
        lo_x, hi_x = min(x0, x1), max(x0, x1)
        lo_y, hi_y = min(y0, y1), max(y0, y1)
        lo_z, hi_z = min(z0, z1), max(z0, z1)
        self.box(label, mk, (lo_x + hi_x) / 2.0, (lo_y + hi_y) / 2.0, (lo_z + hi_z) / 2.0,
                 hi_x - lo_x, hi_y - lo_y, hi_z - lo_z)

    def cyl(self, label, mk, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            log(f"WARNING: degenerate cylinder {label} at ({x:.0f},{y:.0f}) h{h:.1f} r{r:.1f}")
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            log(f"WARNING: degenerate ellipsoid {label} at ({x:.0f},{y:.0f},{z:.0f})")
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.3:
            log(f"WARNING: degenerate cone {label} at ({x:.0f},{y:.0f}) h{h:.1f} r{r:.1f}")
            return
        self._put(label, CONE, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def seg(self, label, mk, p0, p1, r):
        """A thin cylinder stretched between two world points (rails, wires, bands)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def mesh(self, label, mk, path, x, y, z, yaw, sx, sy, sz):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, sx, sy, sz))

    def text(self, label, words, x, y, z, yaw, size, rgb=(255, 214, 160)):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, cd, radius):
        self.lights.append((label, x, y, z, cd, radius))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: str(kv[0])):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            short = mesh.rsplit("/", 1)[-1].replace("SM_", "").replace("SM_ext_", "")
            ism_actor(f"{label}_{mk or 'mesh'}_{short}".lower(), mesh, mk, ts, shadow)
            n += len(ts)
        count("instances", n)
        count("ism_actors", len(self.q))
        log(f"instanced {n} pieces in {len(self.q)} actors")
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, words, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces
    (0 faces +x, -90 faces -y, +90 faces +y)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
        c = a.text_render
        try:
            c.set_editor_property("text", words)
        except Exception:  # noqa: BLE001
            c.set_text(words)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color",
                              unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        if not _text_mat[1]:
            _text_mat[1] = True
            for p in TEXT_MATS:
                if eal.does_asset_exist(p):
                    _text_mat[0] = unreal.load_asset(p)
                    break
        if _text_mat[0] is not None:
            try:
                c.set_editor_property("text_material", _text_mat[0])
            except Exception:  # noqa: BLE001
                pass
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        count("signs")
    except Exception:  # noqa: BLE001
        log(f"  sign {label} failed:\n{traceback.format_exc()}")


def light_now(label, x, y, z, cd, radius):
    """A small warm point light, no shadows (Map Check). Capped at MAX_LIGHTS."""
    if CNT.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=255, g=205, b=150, a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        count("lights")
    except Exception:  # noqa: BLE001
        log(f"  light {label} failed:\n{traceback.format_exc()}")


# ------------------------------------------------------------------ site frame
class Site:
    """One gallery site: centre (cx, cy) on its bank. Local lx runs east along the
    canal, ly runs toward the water, heights are absolute z. Bank +1 is the north
    bank (water to -y), bank -1 the south bank (water to +y)."""

    def __init__(self, cx, bank, gz, idx, name):
        self.cx = float(cx)
        self.bank = 1 if bank > 0 else -1
        self.cy = self.bank * 1725.0        # centre of the promenade back strip (y 1450..2000)
        self.gz = float(gz)
        self.idx = idx
        self.name = name
        self.pav_sgn = 1 if idx % 2 == 0 else -1     # pavilion at the east (+lx) end on even sites
        self.pcx = self.pav_sgn * 500.0              # pavilion centre, lx from the site centre
        self.tcx = -self.pav_sgn * 890.0             # terrace centre, lx from the site centre

    def w(self, lx, ly):
        return self.cx + lx, self.cy - self.bank * ly

    def box(self, b, label, mk, lx0, lx1, ly0, ly1, z0, z1):
        x_a, y_a = self.w(lx0, ly0)
        x_b, y_b = self.w(lx1, ly1)
        b.boxr(label, mk, x_a, x_b, y_a, y_b, z0, z1)
        count(label)

    def cyl(self, b, label, mk, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        b.cyl(label, mk, x, y, z0, z1, r)
        count(label)

    def ell(self, b, label, mk, lx, ly, z, rx, ry, rz):
        x, y = self.w(lx, ly)
        b.ell(label, mk, x, y, z, rx, ry, rz)
        count(label)

    def seg(self, b, label, mk, l0, l1, r):
        """A cylinder between two local points ((lx, ly, z) each)."""
        a = self.w(l0[0], l0[1]) + (l0[2],)
        c = self.w(l1[0], l1[1]) + (l1[2],)
        b.seg(label, mk, a, c, r)
        count(label)


# ------------------------------------------------------------------ pieces
def shrub(b, s, lx, ly, z, sx, sy, sz, yaw):
    x, y = s.w(lx, ly)
    b.mesh("shrub", None, MESHES["shrub"], x, y, z, yaw, sx, sy, sz)
    count("shrub")


def chair(b, s, clx, cly, face, gz):
    """One terrace cafe chair facing +x (face=+1) or -x (face=-1) toward its table.
    Seat top at gz+49, back at the rear (-face side)."""
    fl = float(gz)
    s.box(b, "chair_leg", "black", clx - 20, clx + 20, cly - 21, cly - 17, fl, fl + 44)
    s.box(b, "chair_leg", "black", clx - 20, clx + 20, cly + 17, cly + 21, fl, fl + 44)
    s.box(b, "chair_seat", "black", clx - 22, clx + 22, cly - 21, cly + 21, fl + 44, fl + 49)
    s.box(b, "chair_cushion", "canvas", clx - 19, clx + 19, cly - 18, cly + 18, fl + 49, fl + 53)
    bx0, bx1 = (clx - 24, clx - 19) if face > 0 else (clx + 19, clx + 24)
    s.box(b, "chair_back", "black", bx0, bx1, cly - 21, cly + 21, fl + 44, fl + 108)
    px0, px1 = (clx - 19, clx - 15) if face > 0 else (clx + 15, clx + 19)
    s.box(b, "chair_backpad", "canvas", px0, px1, cly - 18, cly + 18, fl + 62, fl + 100)


def cafe_table(b, s, clx, cly, gz):
    """A round cafe table with two cups, standing on the terrace deck (gz = deck top)."""
    s.cyl(b, "table_foot", "steel", clx, cly, gz - 1.0, gz + 5.0, 27.0)
    s.cyl(b, "table_stem", "steel", clx, cly, gz + 5.0, gz + 72.0, 4.0)
    s.cyl(b, "table_top", "tabletop", clx, cly, gz + 72.0, gz + 76.0, 46.0)
    s.cyl(b, "cup", "canvas", clx + 16.0, cly + 14.0, gz + 76.0, gz + 84.0, 4.2)
    s.cyl(b, "cup", "canvas", clx - 14.0, cly - 16.0, gz + 76.0, gz + 84.0, 4.2)


def sculpture(b, s, plx, ply, kind, gz):
    """One sculpture on its plinth on the terrace (deck top gz)."""
    s.box(b, "plinth", "white", plx - 46, plx + 46, ply - 46, ply + 46, gz, gz + 92)
    s.box(b, "plinth_cap", "stone_dark", plx - 52, plx + 52, ply - 52, ply + 52, gz + 92, gz + 99)
    # uplight lens on the cap corner, title plaque on the front face
    s.cyl(b, "uplight", "glow", plx + 38.0, ply + 38.0, gz + 99.0, gz + 103.0, 7.0)
    s.box(b, "plaque", "darkmetal", plx - 25, plx + 25, ply + 46, ply + 52, gz + 52, gz + 78)
    top = gz + 99.0
    if kind == 0:
        # segmented steel ring on a stem, ring plane along the canal (x-z)
        s.cyl(b, "sculpt_stem", "steel", plx, ply, top - 4.0, top + 76.0, 6.0)
        cz = top + 76.0 + 52.0
        rad = 58.0
        wx, wy = s.w(plx, ply)
        for i in range(12):
            a = math.radians(i * 30.0)
            px = wx + rad * math.cos(a)
            pz = cz + rad * math.sin(a)
            b.box("sculpt_ring", "steel", px, wy, pz, 36.0, 16.0, 16.0, pitch=math.degrees(a) + 90.0)
            count("sculpt_ring")
    elif kind == 1:
        # three twisted white slabs stacked on the cap
        for k, yaw in enumerate((0.0, 28.0, 56.0)):
            wx, wy = s.w(plx, ply)
            b.box("sculpt_slab", "white", wx, wy, top + 29.0 + 58.0 * k, 120.0, 20.0, 58.0, yaw=yaw)
            count("sculpt_slab")
        s.ell(b, "sculpt_top", "steel", plx, ply, top + 174.0 + 14.0, 14.0, 14.0, 14.0)
    else:
        # black orb on a drum, steel equator band of chords
        s.cyl(b, "sculpt_drum", "stone_dark", plx, ply, top - 2.0, top + 60.0, 40.0)
        s.cyl(b, "sculpt_stem", "steel", plx, ply, top + 58.0, top + 82.0, 10.0)
        cz = top + 82.0 + 44.0
        s.ell(b, "sculpt_orb", "black", plx, ply, cz, 44.0, 44.0, 44.0)
        pts = []
        for i in range(14):
            a = 2.0 * math.pi * i / 14.0
            pts.append((plx + 46.0 * math.cos(a), ply + 46.0 * math.sin(a), cz))
        for p0, p1 in zip(pts, pts[1:] + pts[:1]):
            s.seg(b, "sculpt_band", "steel", p0, p1, 3.2)


def build_pavilion(b, s):
    gz = s.gz
    fl = gz + FLOOR_H                       # interior floor top
    pcx = s.pcx
    # floor slab, and the front step slab queued once here across the full site width
    s.box(b, "pav_floor", "pale", pcx - 850, pcx + 850, SITE_LY_BACK, SITE_LY_FRONT, gz - 4.0, fl)
    s.box(b, "step", "stone", -1350, 1350, SITE_LY_FRONT, STEP_LY_FRONT, gz - 4.0, gz + 8.0)
    # dark mat strip just inside the glass front
    s.box(b, "pav_mat", "stone_dark", pcx - 790, pcx + 790, 196, 240, fl, fl + 3.0)
    # back wall (the art wall) and panel joints on its inner face; walls meet the roof slab (gz+530)
    s.box(b, "pav_backwall", "pale", pcx - 850, pcx + 850, -275, -235, fl, gz + 530)
    for jx in (-510.0, -170.0, 170.0, 510.0):
        s.box(b, "pav_joint", "darkmetal", pcx + jx - 2, pcx + jx + 2, -235, -232, fl + 30, gz + 470)
    # side walls
    s.box(b, "pav_sidewall", "white", pcx - 850, pcx - 810, -275, 275, fl, gz + 530)
    s.box(b, "pav_sidewall", "white", pcx + 810, pcx + 850, -275, 275, fl, gz + 530)
    # window on the terrace-facing side wall (outer face, glass proud 4 cm, black frame)
    face_x = pcx - s.pav_sgn * 850.0
    out = -float(s.pav_sgn)
    wx0, wx1 = face_x, face_x + out * 4.0
    s.box(b, "pav_sideglass", "glass", wx0, wx1, -80, 180, fl + 80, fl + 330)
    fx0, fx1 = face_x, face_x + out * 10.0
    s.box(b, "pav_sideframe", "black", fx0, fx1, -88, -78, fl + 74, fl + 336)
    s.box(b, "pav_sideframe", "black", fx0, fx1, 178, 188, fl + 74, fl + 336)
    s.box(b, "pav_sideframe", "black", fx0, fx1, -80, 180, fl + 74, fl + 82)
    s.box(b, "pav_sideframe", "black", fx0, fx1, -80, 180, fl + 328, fl + 336)
    # panel joints on both side walls' outer faces, so the end walls are not blank slabs
    for sx_face, sx_out in ((pcx - 850.0, pcx - 854.0), (pcx + 850.0, pcx + 854.0)):
        for jy in (-190.0, 232.0):
            s.box(b, "pav_sidejoint", "darkmetal", sx_face, sx_out, jy - 2, jy + 2, fl + 30, gz + 470)
    # front piers: intermediates dividing three bays (end corners are the side walls)
    for px in (-283.0, 283.0):
        s.box(b, "pav_pier", "white", pcx + px - 28, pcx + px + 28, 235, 275, fl, gz + 410)
        s.box(b, "pav_pierbase", "stone_dark", pcx + px - 28, pcx + px + 28, 235, 275, fl, fl + 24)
    # glass bays; the centre bay is the double door (glass to the floor, steel threshold),
    # the outer bays sit on low pale sill walls between the dark pier bases
    bays = [(-810.0, -311.0), (-255.0, 255.0), (311.0, 810.0)]
    for bi, (bay0, bay1) in enumerate(bays):
        if bi == 1:
            s.box(b, "pav_glass", "glass", pcx + bay0, pcx + bay1, 247, 251, fl + 2, gz + 410)
            s.box(b, "pav_threshold", "steel", pcx + bay0, pcx + bay1, 243, 259, fl, fl + 8)
        else:
            s.box(b, "pav_sill", "pale", pcx + bay0, pcx + bay1, 240, 260, fl, fl + 24)
            s.box(b, "pav_glass", "glass", pcx + bay0, pcx + bay1, 247, 251, fl + 24, gz + 410)
            s.box(b, "pav_bottomrail", "black", pcx + bay0, pcx + bay1, 251, 259, fl + 24, fl + 32)
    # mullions on the outer bays and a transom bar across the whole front
    for bay0, bay1 in (bays[0], bays[2]):
        mid = (bay0 + bay1) / 2.0
        s.box(b, "pav_mullion", "black", pcx + mid - 3, pcx + mid + 3, 251, 259, fl + 32, gz + 410)
    s.box(b, "pav_transom", "black", pcx - 810, pcx + 810, 251, 259, gz + 300, gz + 308)
    # door frame bars and pulls (centre bay)
    for dx in (-255.0, -4.0, 4.0, 247.0):
        s.box(b, "door_stile", "black", pcx + dx, pcx + dx + 8, 251, 259, fl + 8, gz + 410)
    for hx in (-18.0, 18.0):
        s.cyl(b, "door_pull", "steel", pcx + hx, 254.5, fl + 95, fl + 195, 2.5)
        s.box(b, "door_pullmount", "steel", pcx + hx - 3, pcx + hx + 3, 251, 256, fl + 180, fl + 190)
        s.box(b, "door_pullmount", "steel", pcx + hx - 3, pcx + hx + 3, 251, 256, fl + 100, fl + 110)
    # fascia band, sign panel and lit name (text 2 cm in front of the panel face)
    s.box(b, "pav_fascia", "white", pcx - 850, pcx + 850, 235, 275, gz + 410, gz + 530)
    s.box(b, "sign_panel", "black", pcx - 460, pcx + 460, 275, 281, gz + 442, gz + 498)
    tx, ty = s.w(pcx, 283.0)
    text_yaw = -90.0 if s.bank > 0 else 90.0    # faces the water
    b.text(f"sign_{s.idx}", s.name, tx, ty, gz + 470.0, text_yaw, 38.0)
    # warm wash-light strip under the fascia lip over the glass front, and a dark shadow gap
    # between the fascia top and the roof slab
    s.box(b, "fascia_light", "glow", pcx - 700, pcx + 700, 275, 283, gz + 402, gz + 408)
    s.box(b, "roof_shadowgap", "darkmetal", pcx - 850, pcx + 850, 275, 279, gz + 522, gz + 530)
    # roof slab, membrane, skylight and vent
    s.box(b, "pav_roof", "white", pcx - 880, pcx + 880, -300, 300, gz + 530, gz + 565)
    s.box(b, "roof_memb", "stone_dark", pcx - 810, pcx + 810, -230, 230, gz + 565, gz + 573)
    s.box(b, "skylight_frame", "darkmetal", pcx - 360, pcx + 360, -110, 110, gz + 573, gz + 600)
    s.box(b, "skylight_glass", "glass", pcx - 330, pcx + 330, -80, 80, gz + 600, gz + 612)
    s.box(b, "skylight_bar", "black", pcx - 330, pcx + 330, -4, 4, gz + 612, gz + 616)
    s.box(b, "skylight_bar", "black", pcx - 4, pcx + 4, -80, 80, gz + 612, gz + 616)
    s.cyl(b, "roof_vent", "steel", pcx - 700, -180, gz + 565, gz + 650, 16.0)
    s.cyl(b, "roof_ventcap", "black", pcx - 700, -180, gz + 650, gz + 660, 24.0)
    # ---- interior: canvases on the back wall (frame proud of the wall, canvas on the frame)
    for k, cxoff in enumerate((-560.0, -60.0, 300.0)):
        art = ART_KEYS[(s.idx + k) % len(ART_KEYS)]
        s.box(b, "canvas_frame", "black", pcx + cxoff - 108, pcx + cxoff + 108, -232, -226, fl + 84, fl + 356)
        s.box(b, "canvas_art", art, pcx + cxoff - 98, pcx + cxoff + 98, -226, -220, fl + 94, fl + 346)
    # bench facing the back-wall art, with a catalogue stack
    s.box(b, "bench_leg", "black", pcx - 424, pcx - 416, -118, -62, fl, fl + 42)
    s.box(b, "bench_leg", "black", pcx - 144, pcx - 136, -118, -62, fl, fl + 42)
    s.box(b, "bench_seat", "white", pcx - 430, pcx - 130, -120, -60, fl + 42, fl + 52)
    s.box(b, "bench_pad", "slate", pcx - 408, pcx - 152, -108, -72, fl + 52, fl + 60)
    wx, wy = s.w(pcx - 330.0, -90.0)
    for k, yy in enumerate((0.0, 22.0, 44.0)):
        b.box("catalogue", "canvas" if k < 2 else "panel", wx, wy, fl + 60.0 + 1.5 + 3.0 * k,
              52.0, 38.0, 3.0, yaw=6.0 * k)
        count("catalogue")
    # track lights on rods under the roof slab
    s.box(b, "track_bar", "black", pcx - 600, pcx + 600, -154, -146, gz + 470, gz + 478)
    for hx in (-500.0, 500.0):
        s.cyl(b, "track_rod", "black", pcx + hx, -150, gz + 478, gz + 530, 2.0)
    for hx in (-450.0, -150.0, 150.0, 450.0):
        s.box(b, "track_head", "black", pcx + hx - 11, pcx + hx + 11, -161, -139, gz + 442, gz + 470)
        s.cyl(b, "track_lens", "glow", pcx + hx, -150, gz + 436, gz + 442, 7.0)
    # display plinths inside near the glass
    for k, pxoff in enumerate((-650.0, 140.0)):
        s.box(b, "disp_plinth", "white", pcx + pxoff - 35, pcx + pxoff + 35, 85, 155, fl, fl + 95)
        s.box(b, "disp_cap", "stone_dark", pcx + pxoff - 40, pcx + pxoff + 40, 80, 160, fl + 95, fl + 102)
        if k == 0:
            for j, yy in enumerate((0.0, 30.0, 60.0)):
                wx2, wy2 = s.w(pcx + pxoff, 120.0)
                b.box("disp_sculpt", "pale", wx2, wy2, fl + 102.0 + 20.0 + 40.0 * j, 62.0, 14.0, 40.0, yaw=yy)
                count("disp_sculpt")
        else:
            s.cyl(b, "disp_stem", "steel", pcx + pxoff, 120, fl + 102, fl + 128, 5.0)
            s.ell(b, "disp_orb", "steel", pcx + pxoff, 120, fl + 152, 24.0, 24.0, 24.0)
    # ---- coffee bar along the back wall, east end of the pavilion (65 cm bartender strip behind it)
    bar0 = pcx + 500.0
    s.box(b, "bar_body", "slate", bar0, pcx + 790, -170, -90, fl, fl + 102)
    for fx in range(520, 780, 36):
        s.box(b, "bar_fin", "pale", pcx + fx - 3, pcx + fx + 3, -90, -84, fl + 12, fl + 94)
    s.box(b, "bar_top", "granite", bar0 - 12, pcx + 802, -182, -78, fl + 102, fl + 110)
    s.seg(b, "bar_footrail", "brass", (bar0 + 6, -72, fl + 28), (pcx + 784, -72, fl + 28), 3.0)
    for bxoff in (540.0, 660.0, 760.0):
        s.seg(b, "bar_bracket", "steel", (pcx + bxoff, -84, fl + 28), (pcx + bxoff, -72, fl + 28), 2.2)
    # back shelves with bottles and brackets (brackets butt the back wall, east of the third canvas)
    for shz in (150.0, 212.0):
        s.box(b, "bar_shelf", "pale", pcx + 510, pcx + 790, -232, -204, fl + shz, fl + shz + 8)
        for bxoff in (530.0, 770.0):
            s.box(b, "bar_shelfbracket", "black", pcx + bxoff - 4, pcx + bxoff + 4, -235, -220, fl + shz - 14, fl + shz)
    bottle_mats = ("bottle", "art_teal", "bloom_gold", "art_blue")
    for i in range(12):
        bxoff = 532.0 + i * 22.0
        shelf_top = fl + (158.0 if i % 2 == 0 else 220.0)
        bh = 26.0 + (i * 7 % 14)
        s.cyl(b, "bar_bottle", bottle_mats[i % len(bottle_mats)], pcx + bxoff, -218, shelf_top, shelf_top + bh, 6.0)
    # espresso machine on the counter (west end), drip tray, group heads, steam wand
    s.box(b, "espresso", "steel", pcx + 515, pcx + 615, -165, -115, fl + 110, fl + 165)
    s.box(b, "espresso_top", "black", pcx + 515, pcx + 615, -165, -115, fl + 165, fl + 172)
    s.box(b, "espresso_tray", "darkmetal", pcx + 525, pcx + 605, -112, -98, fl + 110, fl + 118)
    for gxoff in (545.0, 585.0):
        s.box(b, "espresso_head", "black", pcx + gxoff - 12, pcx + gxoff + 12, -115, -106, fl + 128, fl + 146)
    s.seg(b, "espresso_wand", "steel", (pcx + 612, -120, fl + 140), (pcx + 632, -98, fl + 116), 1.8)
    # pastry case on the counter (east end): steel base, glass hood resting on the base, cakes inside
    s.box(b, "pastry_base", "steel", pcx + 680, pcx + 785, -160, -100, fl + 110, fl + 122)
    s.box(b, "pastry_shelf", "canvas", pcx + 690, pcx + 775, -150, -110, fl + 122, fl + 127)
    s.box(b, "pastry_glass", "glass", pcx + 685, pcx + 780, -155, -105, fl + 122, fl + 162)
    cake_mats = ("bloom_white", "bloom_gold", "bloom_red")
    for i in range(4):
        s.box(b, "pastry_cake", cake_mats[(i + s.idx) % 3], pcx + 698 + i * 20.0, pcx + 712 + i * 20.0,
              -145, -115, fl + 127, fl + 140)
    # cup stacks on the counter
    for cxoff in (630.0, 660.0):
        s.cyl(b, "cup_stack", "canvas", pcx + cxoff, -130, fl + 110, fl + 122, 7.0)
    # stools in front of the counter, facing the back bar
    for sxoff in (560.0, 650.0, 740.0):
        s.cyl(b, "stool_base", "black", pcx + sxoff, -45, fl, fl + 4, 16.0)
        s.cyl(b, "stool_stem", "steel", pcx + sxoff, -45, fl + 4, fl + 62, 3.5)
        s.cyl(b, "stool_seat", "slate", pcx + sxoff, -45, fl + 62, fl + 70, 21.0)
    # menu board on the east side wall's inner face, above the bar
    s.box(b, "menu_board", "black", pcx + 804, pcx + 810, -170, -30, fl + 165, fl + 295)
    for k in range(4):
        s.box(b, "menu_line", "canvas", pcx + 798, pcx + 804, -155, -70, fl + 185 + 28.0 * k, fl + 191 + 28.0 * k)
    # interior light
    lx_, ly_ = s.w(pcx, -30.0)
    b.light(f"gal_{s.idx}_in", lx_, ly_, gz + 420.0, 50.0, 850.0)


def build_terrace(b, s):
    gz = s.gz
    fl = gz + FLOOR_H                       # deck top
    tcx = s.tcx
    s.box(b, "ter_deck", "stone", tcx - 460, tcx + 460, SITE_LY_BACK, SITE_LY_FRONT, gz - 4.0, fl)
    # dark border strips on the deck (front and sides; the back edge carries the planter)
    s.box(b, "ter_border", "stone_dark", tcx - 448, tcx + 448, 228, 252, fl, fl + 5.0)
    s.box(b, "ter_border", "stone_dark", tcx - 448, tcx - 424, -228, 228, fl, fl + 5.0)
    s.box(b, "ter_border", "stone_dark", tcx + 424, tcx + 448, -228, 228, fl, fl + 5.0)
    # sculptures along the back row, kinds rotate by site
    for k, off in enumerate((-290.0, 0.0, 290.0)):
        sculpture(b, s, tcx + off, -120.0, (s.idx + k) % 3, fl)
    # cafe tables with facing chairs, front row, both under the umbrella cone (r165)
    for toff in (-150.0, 150.0):
        cafe_table(b, s, tcx + toff, 130.0, fl)
        chair(b, s, tcx + toff - 105.0, 130.0, +1, fl)
        chair(b, s, tcx + toff + 105.0, 130.0, -1, fl)
    # umbrella between the tables
    s.cyl(b, "umb_pole", "steel", tcx, 130, fl + 4, fl + 232, 2.4)
    s.cyl(b, "umb_base", "steel", tcx, 130, fl - 1.0, fl + 5, 22.0)
    ux, uy = s.w(tcx, 130.0)
    b.cone("umbrella", "cream", ux, uy, fl + 228.0, fl + 280.0, 165.0)
    count("umbrella")
    s.ell(b, "umb_tip", "steel", tcx, 130.0, fl + 284.0, 4.0, 4.0, 6.0)
    # festoon span between two poles at the front corners
    tops = []
    for poff in (-430.0, 430.0):
        s.cyl(b, "fest_base", "black", tcx + poff, 235, fl + 5, fl + 11, 14.0)
        s.cyl(b, "fest_pole", "black", tcx + poff, 235, fl + 5, fl + 300, 3.5)
        s.ell(b, "fest_cap", "glow", tcx + poff, 235.0, fl + 304.0, 5.0, 5.0, 5.0)
        tops.append(s.w(tcx + poff, 235.0) + (fl + 300.0,))
    prev = None
    nseg = 8
    for i in range(nseg + 1):
        t = i / float(nseg)
        sag = 42.0 * math.sin(math.pi * t)
        pt = (tops[0][0] + (tops[1][0] - tops[0][0]) * t,
              tops[0][1] + (tops[1][1] - tops[0][1]) * t,
              tops[0][2] - sag)
        if prev is not None:
            b.seg("fest_wire", "wire", prev, pt, 1.2)
            count("fest_wire")
        if 0 < i < nseg:
            bx, by, bz = pt
            b.ell("fest_bulb", "bulb", bx, by, bz - 7.0, 3.2, 3.2, 3.2)
            count("fest_bulb")
            b.seg("fest_drop", "black", (bx, by, bz), (bx, by, bz - 4.0), 0.8)
            count("fest_drop")
        prev = pt
    # back-edge planter with a shrub row
    s.box(b, "planter_back", "planter", tcx - 430, tcx + 430, -252, -206, fl - 2.0, fl + 42)
    s.box(b, "planter_soil", "soil", tcx - 422, tcx + 422, -244, -214, fl + 42, fl + 46)
    for k, off in enumerate((-320.0, -160.0, 0.0, 160.0, 320.0)):
        shrub(b, s, tcx + off, -229.0, fl + 44.0, 1.05, 0.55, 0.6, (k * 67.0) % 360.0)
    # terrace light over the festoon span
    lx_, ly_ = s.w(tcx, 235.0)
    b.light(f"ter_{s.idx}", lx_, ly_, fl + 285.0, 35.0, 750.0)


def build_gallery(b, s):
    build_pavilion(b, s)
    build_terrace(b, s)
    # shrub planter in the gap between pavilion and terrace
    gap_x = -s.pav_sgn * 390.0
    s.box(b, "planter_gap", "planter", gap_x - 40, gap_x + 40, -260, 260, s.gz - 2.0, s.gz + FLOOR_H + 38)
    s.box(b, "planter_soil", "soil", gap_x - 32, gap_x + 32, -252, 252, s.gz + FLOOR_H + 38, s.gz + FLOOR_H + 42)
    for k, ly in enumerate((-180.0, -60.0, 60.0, 180.0)):
        shrub(b, s, gap_x, ly, s.gz + FLOOR_H + 40.0, 0.55, 0.95, 0.62, (k * 83.0) % 360.0)


# ------------------------------------------------------------------ search and run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    count("destroyed", n)


def candidates():
    """Candidate site centres from job 42's promenade rectangles (both banks),
    west to east, north bank first at each x."""
    out = []
    for (x0, x1, y0, y1) in PLAN["promenades"]:
        bank = 1 if (y0 + y1) / 2.0 > 0 else -1
        x = x0 + 1450.0
        while x <= x1 - 1450.0 + 1.0:
            out.append((x, bank, x0, x1))
            x += 600.0
    out.sort(key=lambda c: (c[0], 0 if c[1] > 0 else 1))
    return out


def ground_at(clear, cx, bank):
    """Median traced promenade height at a candidate centre, or None when the four
    samples are missing, spread over 20 cm, or off the json sidewalk level."""
    cy = bank * 1725.0
    pts = [(cx - 1100.0, cy), (cx + 1100.0, cy),
           (cx, cy - bank * 180.0), (cx, cy + bank * 180.0)]
    zs = []
    for (x, y) in pts:
        z = clear.ground(x, y)
        if z is None:
            return None
        zs.append(z)
    if max(zs) - min(zs) > 20.0:
        return None
    zs.sort()
    gz = zs[len(zs) // 2]
    if abs(gz - PLAN["walk_z"]) > 50.0:
        return None
    return gz


def run():
    load_plan()
    load_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log)
    gbatch = Batch()
    built = []           # (bank, cx, name)
    tried = 0
    flushed = [False]

    def flush_all():
        if not flushed[0]:
            gbatch.flush()
            flushed[0] = True

    try:
        for (cand_x, bank, rx0, rx1) in candidates():
            if len(built) >= MAX_GALLERIES:
                break
            placed = False
            for shift in SHIFTS:
                cx = cand_x + shift
                if cx - SITE_W / 2.0 < rx0 or cx + SITE_W / 2.0 > rx1:
                    continue
                if any(bank == bb and abs(cx - bcx) < MIN_SEP for (bb, bcx, _n) in built):
                    continue
                # hard-exclude only the road bridge (wide span); footbridge spans run over the
                # water behind our strip (landings end at y 1250, our step starts at y 1400),
                # and Clearance rejects any spot touching their built pieces
                if any(b1 - b0 > 1200.0 and cx - SITE_W / 2.0 - 100.0 < b1 and b0 < cx + SITE_W / 2.0 + 100.0
                       for (b0, b1) in PLAN["bridges"]):
                    continue
                gz = ground_at(clear, cx, bank)
                if gz is None:
                    continue
                idx = len(built)
                name = NAMES[idx % len(NAMES)]
                x0, x1 = cx - SITE_W / 2.0, cx + SITE_W / 2.0
                y_front = bank * 1400.0
                y_back = bank * 2050.0        # covers the roof overhang past the block line
                y0, y1 = min(y_front, y_back), max(y_front, y_back)
                tried += 1
                what = f"gallery {idx + 1} ({name}) at x {cx:.0f}, {'north' if bank > 0 else 'south'} bank"
                if not clear.is_clear(x0, x1, y0, y1, gz - 2.0, gz + ROOF_TOP, margin=20.0, what=what):
                    continue
                site = Site(cx, bank, gz, idx, name)
                scratch = Batch()
                try:
                    build_gallery(scratch, site)
                except Exception:  # noqa: BLE001
                    log(f"  {what} failed while building (nothing queued for it):\n{traceback.format_exc()}")
                    count("failed_sites")
                    continue
                gbatch.merge(scratch)
                clear.claim(x0, x1, y0, y1, gz - 2.0, gz + ROOF_TOP)
                built.append((bank, cx, name))
                count("galleries")
                log(f"  built {what}: ground z {gz:.1f}, pavilion "
                    f"{'east' if site.pav_sgn > 0 else 'west'} end of the site")
                placed = True
                break
            if not placed:
                log(f"  candidate at x {cand_x:.0f}, {'north' if bank > 0 else 'south'} bank: "
                    f"no clear flat site at its centre or shifted spots")
        flush_all()
    finally:
        if not flushed[0] and (gbatch.q or gbatch.texts or gbatch.lights):
            try:
                flush_all()
            except Exception:  # noqa: BLE001
                log("flush after error failed:\n" + traceback.format_exc())
    for (bank, cx, name) in built:
        log(f"gallery: {name} at x {cx:.0f}, {'north' if bank > 0 else 'south'} bank")
    log(f"done: {CNT.get('galleries', 0)} galleries built of {MAX_GALLERIES} planned "
        f"({tried} clear site checks), {CNT.get('instances', 0)} instanced pieces in "
        f"{CNT.get('ism_actors', 0)} actors, {CNT.get('signs', 0)} signs, {CNT.get('lights', 0)} lights; "
        f"clearance skipped {clear.skipped} spot(s); destroyed {CNT.get('destroyed', 0)} own actors at start")
    if not built:
        log("no clear canal-side site found on either promenade: nothing built (logged candidates above)")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
