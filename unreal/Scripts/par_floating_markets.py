"""823. par_floating_markets (prefix pfmkx_, folder City/Paradise/FloatingMarkets).

Job (unreal/Jobs/SWARM.md table row 823, word for word): "Floating markets on the canals:
moored market boats with fruit, flowers and food, footbridges between them |
pfmkx_ | City/Paradise/FloatingMarkets | | open".

Governing text read in full: RULES.md (incl. the City build-out rules: additions only,
every spot checked with city_clear.Clearance, never save, destroy only your own prefix),
the SWARM.md intro ("the city is a utopia ... tons of places to hang out", Dec 13) and
the Wave 2 rules (additions only, Clearance(own_prefix=...), no people, no real brands).
No dedicated section exists for this row, so the canals below are the two built ones,
read from the plans that own them; nothing here invents its own water.

Where (both read at run time; a site that traces dry or blocked is skipped whole):
- The east-pad canal (job 42's corridor in bayx_east_blocks.json: x 24000..40000,
  water band y -1000..1000 at bay level -3750, promenades on both banks at -3719.5).
  Job 71's bridge spans from the same json are hard-excluded (boat footprint + 60 cm).
  Four planned stretches (west / mid-west / east-of-road / far-east), south bank first
  at stretches 1 and 3, north bank at 2 and 4; centres shift along the canal in 200 cm
  steps up to +-1200 cm looking for clear open water and a clear hull box (the gondolas
  of job 554, the boat bars of job 649 and job 44's canal boats stay clear through
  Clearance, which reads every prefix).
- The River Walk loop (district_plan: 18 m of water round the island, lower river at
  RW_WATER_Z -4360, walkways at -4260). Outer-bank clusters at planned thetas
  35 / 125 / 205 / 290 degrees (deliberately offset from job 649's planned 42.5 / 137.5 /
  222.5 / 317.5), swept +-18 degrees in 2-degree steps. A centre must keep clear arc
  from every bridge (0 / 180 / 270), the falls (90) and the outer stairs; boats hug the
  outer bank (centreline offset +745 cm, beam 250 cm) so the tour-boat lanes stay open.

What it builds (each cluster checked whole before anything is queued: open-water traces
under five points of every hull, Clearance.is_clear on the cluster's axis-aligned box,
gangway shore traced per boat; built into a scratch batch and merged only on success,
then claimed; skipped and logged whole when blocked):
- A cluster of one to three moored market boats end to end (trio preferred, then a pair,
  then a single boat), each 740 x 250 cm: a lofted double-ended hull built here the way
  par_canal_gondolas.py lofts its gondolas (flat working deck amidships, upswept prow and
  stern tips), gloss paint hulls (deep teal, navy, oxblood, green, charcoal), steel
  gunwale rail, rub strake at the waterline, rope fenders on both sides, mooring
  piles in the water off the lane corners roped to deck cleats.
- Specialties rotating by site: a fruit boat (six slatted slate crates heaped with
  oranges, apples, lemons, limes and grapes, a balance scale, striped canvas canopy),
  a flower boat (eight buckets of stemmed blooms, two crates of flower mounds on leaf
  beds, a watering can, cream canopy) and a hot-food boat (granite-topped counter with
  brass rail and LED line, three lidded steam pots, bowl stacks, bottle shelf, menu
  board, four stools on the lane side, teal canopy). Canopies on black steel posts with
  a lit sign board on the lane edge (the middle boat of a trio reads FLOATING MARKET,
  the others their specialty, invented words only, no brands).
- Footbridges between them: a plank (260 cm, cleated top, steel handrails on posts)
  laid over the neighbouring decks across the 120 cm gap between hull tips.
- A gangplank from each boat's bank-side edge to the traced promenade / walkway behind
  it (skipped per boat, logged, when no standable shore traces).
- Festoon string lights along each boat's lane canopy edge,
  hanging lantern globes under the canopies, and one warm shadowless point light per
  cluster. Repeated parts are instanced: one ISM actor per part / material / mesh.

Safety: the only actors destroyed are pfmkx_* from an earlier run, and only after every
reused material path has been verified (a missing one stops the run first). Nothing
existing is hidden, moved, re-materialled or deleted; no vegetation clearing is used.
New materials and the two hull meshes live in /Game/City/Paradise/FloatingMarkets;
everything else reuses bay / street-life / grid materials verified under
unreal/Content/ on this branch. No browns (gloss paints, slate crates, cream/teal canvas,
steel and black).

Run in the live editor (PC session only):
    py "Scripts/par_floating_markets.py"
Log: par_floating_markets.txt next to this script. Never saves. Safe to re-run.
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
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pfmkx_"
FOLDER = "City/Paradise/FloatingMarkets"
ASSETS = "/Game/City/Paradise/FloatingMarkets"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

WZ_BAY = DP.WATER_Z                 # -3750: east-pad canal water
WZ_RIVER = DP.RW_WATER_Z            # -4360: River Walk lower river
WALK_BAY = -3719.5                  # east canal promenade top (bayx_east_blocks.json levels)
HL = 370.0                          # hull half-length (740 cm overall)
HB = 125.0                          # hull half-beam (250 cm)
KEEL_DRAFT = 35.0                   # keel depth under the water amidships
SHEER0 = 60.0                       # flat deck height over the keel amidships
SPACING = 860.0                     # boat centre spacing end to end (120 cm tip gap)
TEXT_MAT = "/Game/City/Storefronts/M_SF_TextNeon"

L = []
STAT = {}
TEXT_Q = []                         # (label, words, x, y, z, yaw, size, colour)
LIGHT_Q = []                        # (label, x, y, z, candela, radius)


def log(msg):
    L.append(str(msg))
    print("[pfmkx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "glow", "flower", "lantern", "produce", "leaf")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][2], kv[0][1])):
            if names[key] == 1:
                label = key
            else:
                short = mesh.split("/")[-1].replace("SM_", "") if isinstance(mesh, str) else mesh.get_name()
                label = f"{key}_{mname}_{short}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +lx toward the bow, +ly to port, z up from oz (the flat deck top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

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

    def seg(self, key, mat, a, b, r):
        """A round bar between two world points a, b (each (x, y, z))."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.b._add(key, CYL, mat, xform((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                                         yaw, pitch, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, words, lx, ly, lz, normal_deg, size, colour):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, colour))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w, h=None):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w, h)


def strand(b, M, pa, pb):
    """A sagging festoon wire between two world points, with bulbs at the nodes."""
    span = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    sag = min(0.05 * span, 30.0)
    n = 10
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t,
                    pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.9)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ plan (job 42's json)
CANAL_X = (24000.0, 40000.0)
CANAL_BAND = (-1000.0, 1000.0)
CANAL_BRIDGES = [(30800.0, 32800.0), (24038.5, 24600.0), (39400.0, 39961.5),
                 (27400.0, 28000.0), (35800.0, 36400.0)]


def load_plan():
    global CANAL_BAND, CANAL_BRIDGES, WALK_BAY
    if not os.path.exists(BLOCKS_JSON):
        log(f"WARNING: {BLOCKS_JSON} missing: using nominal east-canal constants")
        return
    try:
        with open(BLOCKS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as e:  # noqa: BLE001
        log(f"WARNING: could not read {BLOCKS_JSON} ({e}): using nominal east-canal constants")
        return
    levels = data.get("levels") or {}
    if levels.get("sidewalk_top") is not None:
        WALK_BAY = float(levels["sidewalk_top"])
    canal = data.get("canal") or {}
    band = canal.get("water_band") or []
    if len(band) == 4:
        CANAL_BAND = (float(band[2]), float(band[3]))
    spans = [(float(b["x0"]), float(b["x1"])) for b in (canal.get("bridges") or [])
             if b.get("x0") is not None and b.get("x1") is not None]
    if spans:
        CANAL_BRIDGES = spans
    log(f"plan from bayx_east_blocks.json: walk z {WALK_BAY:.1f}, water band y {CANAL_BAND[0]:.0f}..{CANAL_BAND[1]:.0f}, "
        f"{len(CANAL_BRIDGES)} bridge spans {CANAL_BRIDGES}")


# ------------------------------------------------------------------ materials
REUSE_MATS = {
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "bulb": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bulb_amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "white": "/Game/Bay/M_Bay_BoatWhite",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
}
# key: (asset name, linear rgb, roughness, metallic, emissive) -- all gloss paint / canvas / produce, no browns
NEW_MATS = {
    "hull_teal": ("M_Pfmkx_HullTeal", (0.008, 0.150, 0.160), 0.18, 0.0, 0.0),
    "hull_navy": ("M_Pfmkx_HullNavy", (0.015, 0.040, 0.140), 0.18, 0.0, 0.0),
    "hull_ox": ("M_Pfmkx_HullOxblood", (0.300, 0.020, 0.030), 0.18, 0.0, 0.0),
    "hull_green": ("M_Pfmkx_HullGreen", (0.020, 0.110, 0.055), 0.20, 0.0, 0.0),
    "hull_charcoal": ("M_Pfmkx_HullCharcoal", (0.030, 0.032, 0.036), 0.22, 0.0, 0.0),
    "deckgrey": ("M_Pfmkx_DeckGrey", (0.320, 0.340, 0.360), 0.55, 0.0, 0.0),
    "canvas_cream": ("M_Pfmkx_CanvasCream", (0.780, 0.740, 0.640), 0.90, 0.0, 0.0),
    "canvas_teal": ("M_Pfmkx_CanvasTeal", (0.030, 0.220, 0.240), 0.90, 0.0, 0.0),
    "crate": ("M_Pfmkx_CrateSlate", (0.160, 0.200, 0.200), 0.60, 0.25, 0.0),
    "crate_cream": ("M_Pfmkx_CrateCream", (0.720, 0.700, 0.620), 0.70, 0.0, 0.0),
    "rope": ("M_Pfmkx_Rope", (0.560, 0.540, 0.480), 0.90, 0.0, 0.0),
    "led": ("M_Pfmkx_WarmStrip", (1.0, 0.60, 0.28), 0.50, 0.0, 10.0),
    "sign": ("M_Pfmkx_SignPanel", (0.030, 0.040, 0.060), 0.35, 0.20, 0.15),
    "orange": ("M_Pfmkx_Orange", (0.850, 0.320, 0.020), 0.35, 0.0, 0.0),
    "apple": ("M_Pfmkx_Apple", (0.550, 0.030, 0.030), 0.25, 0.0, 0.0),
    "lemon": ("M_Pfmkx_Lemon", (0.850, 0.650, 0.050), 0.35, 0.0, 0.0),
    "lime": ("M_Pfmkx_Lime", (0.250, 0.550, 0.080), 0.35, 0.0, 0.0),
    "grape": ("M_Pfmkx_Grape", (0.180, 0.050, 0.220), 0.25, 0.0, 0.0),
    "leaf": ("M_Pfmkx_Leaf", (0.050, 0.120, 0.040), 0.70, 0.0, 0.0),
    "flower_pink": ("M_Pfmkx_FlowerPink", (0.850, 0.350, 0.550), 0.60, 0.0, 0.0),
    "flower_coral": ("M_Pfmkx_FlowerCoral", (0.900, 0.350, 0.220), 0.60, 0.0, 0.0),
    "flower_yellow": ("M_Pfmkx_FlowerYellow", (0.900, 0.700, 0.100), 0.60, 0.0, 0.0),
    "flower_white": ("M_Pfmkx_FlowerWhite", (0.900, 0.900, 0.880), 0.60, 0.0, 0.0),
    "flower_magenta": ("M_Pfmkx_FlowerMagenta", (0.650, 0.100, 0.400), 0.60, 0.0, 0.0),
    "bottle": ("M_Pfmkx_Bottle", (0.060, 0.140, 0.100), 0.12, 0.0, 0.0),
    "waterdark": ("M_Pfmkx_WaterDark", (0.020, 0.050, 0.070), 0.10, 0.0, 0.0),
}
M = {}


def flat_material(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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


def make_materials():
    """Reused paths are verified FIRST (a missing one stops the run before anything is
    destroyed); the new flat paints are then made in this job's asset folder."""
    for key, path in REUSE_MATS.items():
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"reused material missing on main: {path} (key {key})")
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError(f"reused material did not load: {path} (key {key})")
        M[key] = m
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = flat_material(name, rgb, rough, metal, emit)
    log(f"materials: {len(REUSE_MATS)} reused (verified), {len(NEW_MATS)} made in {ASSETS}")


# ------------------------------------------------------------------ market-boat hull meshes (the gondola loft, retuned)
class Geo:
    """Triangle soup: skin shares vertices (smooth), cover gets its own strips. Winding is settled by the
    facing check in build_meshes(), exactly as par_canal_gondolas.py does it."""

    def __init__(self):
        self.v, self.t = [], []

    def add(self, p):
        self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return len(self.v) - 1

    def skin(self, rings):
        idx = [[self.add(p) for p in r] for r in rings]
        for i in range(len(rings) - 1):
            for j in range(len(rings[0]) - 1):
                a, b, c, d = idx[i][j], idx[i][j + 1], idx[i + 1][j], idx[i + 1][j + 1]
                self.t.extend([(a, b, c), (b, d, c)])
        return idx

    def deck(self, rings):
        """A flat cover across each ring's first/last points (the gunwales), strip by strip."""
        for i in range(len(rings) - 1):
            p0, s0 = rings[i][0], rings[i][-1]
            p1, s1 = rings[i + 1][0], rings[i + 1][-1]
            a, b, c, d = self.add(p0), self.add(s0), self.add(s1), self.add(p1)
            self.t.extend([(a, b, c), (a, c, d)])


def _sheer(x):
    """Gunwale height over the keel: flat (60) amidships and along the working deck, swept up only at
    the last 12% to each tip, so footbridge planks land on flat deck before the prow rises."""
    u = abs(x) / HL
    rise = 34.0 * max(0.0, (u - 0.88) / 0.12) ** 2 if u > 0.88 else 0.0
    return SHEER0 + rise


def _keel(x):
    """Keel height (rocker): flat amidships, rising toward the ends."""
    u = abs(x) / HL
    return 38.0 * max(0.0, (u - 0.80) / 0.20) ** 2.5 if u > 0.80 else 0.0


def _half(x):
    """Half beam at local x: full amidships, tapering to a blunt barge tip at both ends."""
    u = abs(x) / HL
    return max(14.0, HB * math.cos((u ** 2.2) * 1.35))


def boat_rings():
    xs = [-370.0, -362.0, -340.0, -300.0, -250.0, -195.0, -140.0, -85.0, -30.0,
          30.0, 85.0, 140.0, 195.0, 250.0, 300.0, 340.0, 362.0, 370.0]
    rings = []
    for x in xs:
        hb, sh, ke = _half(x), _sheer(x), _keel(x)
        mid1 = ke + 0.18 * (sh - ke)
        mid2 = ke + 0.55 * (sh - ke)
        rings.append([(x, hb, sh), (x, hb * 0.93, mid2), (x, hb * 0.60, mid1), (x, 0.0, ke),
                      (x, -hb * 0.60, mid1), (x, -hb * 0.93, mid2), (x, -hb, sh)])
    return rings


def build_mesh(name, geo, flip):
    """A static mesh asset in ASSETS from a Geo (one material slot; the component carries the real material)."""
    path = f"{ASSETS}/{name}"
    sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create " + path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(geo.v))
    d.reserve_new_vertex_instances(len(geo.v))
    d.reserve_new_triangles(len(geo.t))
    vi = []
    for x, y, z in geo.v:
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(0.0, 0.0), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "pfmkx")
    for a, b, c in geo.t:
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if flip else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(sm.get_num_sections(0), 1) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    return sm


def _facing_sign(mesh, tol):
    """Winding sign of a mesh seen from above (the gondolas' cube comparison)."""
    res = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(mesh, 0, 0)
    v, t = res[0], res[1]
    zmax = max(p.z for p in v)
    s = 0.0
    for i in range(0, len(t), 3):
        if min(v[t[i]].z, v[t[i + 1]].z, v[t[i + 2]].z) < zmax - tol:
            continue
        p, q, r = v[t[i]], v[t[i + 1]], v[t[i + 2]]
        s += (q.x - p.x) * (r.y - p.y) - (q.y - p.x) * (r.x - p.x)
    return 1 if s > 0 else -1


def build_meshes():
    rings = boat_rings()
    hull_g, deck_g = Geo(), Geo()
    hull_g.skin(rings)
    deck_g.deck(rings)
    deck_flip, hull_flip = False, True
    built = {"hull": build_mesh("SM_Pfmkx_MarketHull", hull_g, hull_flip),
             "deck": build_mesh("SM_Pfmkx_MarketDeck", deck_g, deck_flip)}
    try:
        want = _facing_sign(unreal.load_asset(CUBE), 0.01)
        got = _facing_sign(built["deck"], 40.0)
        if got != want:
            deck_flip, hull_flip = not deck_flip, not hull_flip
            built = {"hull": build_mesh("SM_Pfmkx_MarketHull", hull_g, hull_flip),
                     "deck": build_mesh("SM_Pfmkx_MarketDeck", deck_g, deck_flip)}
            log("market-boat deck faced down: rebuilt both meshes with the winding flipped")
        log(f"market-boat meshes: deck facing {'matches' if _facing_sign(built['deck'], 40.0) == want else 'DOES NOT MATCH'} "
            f"the cube (hull {len(hull_g.v)} verts/{len(hull_g.t)} tris, deck {len(deck_g.v)} verts/{len(deck_g.t)} tris)")
    except Exception:  # noqa: BLE001
        log("market-boat winding check skipped (mesh could not be read back), kept the starting flips:\n"
            + traceback.format_exc())
    for k, sm in built.items():
        log(f"made {ASSETS}/SM_Pfmkx_Market{'' if k == 'hull' else 'Deck'}: {sm.get_path_name()}")
    return built


# ------------------------------------------------------------------ traces (par_boat_bars' short-trace helpers)
def trace_z(x, y, z_top, z_bot):
    """Top hit z on a short vertical trace, or None. Own pieces are only queued (in a Batch) until the
    final flush, so the ignore list is the empty list (never None)."""
    r = unreal.SystemLibrary.line_trace_single(
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
        unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return float(t[5].z)


def is_open_water(x, y, wz):
    """Open water at x, y: no hit, or a hit at the water level. A hit over the level is a deck or slab;
    a hit well under it is the bed or dry ground (an uncut canal reads dry, as it must)."""
    h = trace_z(x, y, wz + 320.0, wz - 320.0)
    return h is None or wz - 6.0 <= h <= wz + 1.0


# ------------------------------------------------------------------ crates and produce
def build_crate(g, fill_key, second_key=None):
    """One open slatted crate in frame g (110 x 94 footprint, rim at z 30), heaped with produce:
    three nested layers of spheres sitting inside the crate, the top layer proud of the rim."""
    crate = M["crate"]
    g.box("crate_base", crate, 0.0, 0.0, 2.5, 108.0, 92.0, 5.0)
    for sx in (-50.0, 50.0):
        for sy in (-42.0, 42.0):
            g.box("crate_post", crate, sx, sy, 15.0, 7.0, 7.0, 30.0)
    for zc in (10.0, 19.0, 28.0):
        for sy in (-45.0, 45.0):
            g.box("crate_slat", crate, 0.0, sy, zc, 108.0, 4.0, 6.0)
        for sx in (-53.0, 53.0):
            g.box("crate_slat", crate, sx, 0.0, zc, 4.0, 90.0, 6.0)
    for sy in (-45.0, 45.0):
        g.box("crate_rim", M["crate_cream"], 0.0, sy, 31.5, 112.0, 6.0, 3.0)
    for sx in (-53.0, 53.0):
        g.box("crate_rim", M["crate_cream"], sx, 0.0, 31.5, 6.0, 96.0, 3.0)
    # produce: bottom layer nestled on the base (sphere centres 16 over deck of the crate),
    # then two heaped layers stepped in by half a spacing
    layers = [(16.0, 0.0, 0.0, 5, 3), (29.0, 9.0, 8.0, 4, 2), (41.0, 0.0, 0.0, 3, 2)]
    for li, (zc, ox, oy, nx, ny) in enumerate(layers):
        for ix in range(nx):
            for iy in range(ny):
                px = ox + (ix - (nx - 1) / 2.0) * 19.0
                py = oy + (iy - (ny - 1) / 2.0) * 26.0
                mk = second_key if (second_key is not None and (ix + iy + li) % 3 == 0) else fill_key
                g.ell("produce_" + mk, M[mk], px, py, zc, 10.5, 10.5, 10.5)
    count("crates")


FRUIT_FILLS = ["orange", "apple", "lemon", "lime", "grape", "orange"]


def build_fruit_boat(f, lane):
    for i, (lx, ly) in enumerate(((-190.0, -56.0), (-190.0, 56.0), (0.0, -56.0),
                                  (0.0, 56.0), (190.0, -56.0), (190.0, 56.0))):
        build_crate(f.sub(lx, ly), FRUIT_FILLS[i % len(FRUIT_FILLS)])
        # a small white price card stuck in the front slats of each crate, leaning back on them
        f.box("price_card", M["white"], lx, ly + lane * 52.0, 26.0, 34.0, 2.0, 22.0, roll=-18.0 * lane)
    # balance scale aft: post, beam, round pan and a stack of weights
    g = f.sub(-300.0, 0.0)
    g.cyl("scale_post", M["steel"], 0.0, 0.0, 0.0, 86.0, 3.0)
    g.cyl("scale_base", M["black"], 0.0, 0.0, 0.0, 4.0, 16.0)
    g.cyl("scale_pan", M["steel"], 26.0, 0.0, 84.0, 87.0, 17.0)
    g.rod("scale_beam", M["steel"], (-24.0, 0.0, 88.0), (26.0, 0.0, 88.0), 2.0)
    for k in range(3):
        g.cyl("scale_weight", M["brass"], -18.0, 0.0, 8.0 * k, 8.0 + 8.0 * k, 7.0 - k * 1.5)
    # water bucket by the scale
    f.cyl("bucket", M["crate_cream"], -300.0, lane * 70.0, 0.0, 30.0, 15.0)
    f.cyl("bucket_water", M["waterdark"], -300.0, lane * 70.0, 26.0, 28.0, 12.5)
    count("fruit_boats")


FLOWER_KEYS = ["flower_pink", "flower_coral", "flower_yellow", "flower_white", "flower_magenta"]


def build_flower_boat(f, lane):
    # eight buckets along both deck edges, each with stemmed blooms
    bi = 0
    for lx in (-240.0, -90.0, 90.0, 240.0):
        for ly in (-80.0, 80.0):
            g = f.sub(lx, ly)
            g.cyl("bucket", M["black"], 0.0, 0.0, 0.0, 34.0, 15.0)
            g.cyl("bucket_rim", M["steel"], 0.0, 0.0, 32.0, 35.0, 16.0)
            g.cyl("bucket_water", M["waterdark"], 0.0, 0.0, 30.0, 32.0, 13.0)
            heads = [(0.0, 0.0, 64.0), (-15.0, -9.0, 54.0), (14.0, -11.0, 57.0),
                     (-9.0, 13.0, 52.0), (12.0, 12.0, 59.0)]
            for hi, (hx, hy, hz) in enumerate(heads):
                g.rod("stem", M["leaf"], (0.0, 0.0, 32.0), (hx, hy, hz - 6.0), 1.4)
                g.ell("leaf_head", M["leaf"], hx * 0.5, hy * 0.5, 44.0, 8.0, 5.0, 3.0)
                g.ell("flower_head", M[FLOWER_KEYS[(bi + hi) % len(FLOWER_KEYS)]],
                      hx, hy, hz, 8.5, 8.5, 8.0)
            bi += 1
            count("buckets")
    # two centre crates: leaf bed with a mound of flower heads
    for lx in (-170.0, 170.0):
        g = f.sub(lx, 0.0)
        crate = M["crate_cream"]
        g.box("fcrate_base", crate, 0.0, 0.0, 2.5, 150.0, 100.0, 5.0)
        for sx in (-70.0, 70.0):
            for sy in (-46.0, 46.0):
                g.box("fcrate_post", crate, sx, sy, 14.0, 7.0, 7.0, 28.0)
        for zc in (9.0, 18.0, 27.0):
            for sy in (-49.0, 49.0):
                g.box("fcrate_slat", crate, 0.0, sy, zc, 150.0, 4.0, 6.0)
            for sx in (-74.0, 74.0):
                g.box("fcrate_slat", crate, sx, 0.0, zc, 4.0, 100.0, 6.0)
        # leafy bed, then flower spheres in two layers on top of it
        for ix in range(5):
            for iy in range(3):
                px = (ix - 2) * 28.0
                py = (iy - 1) * 30.0
                g.ell("leaf_bed", M["leaf"], px, py, 16.0, 15.0, 13.0, 9.0)
        for li, (zc, nx, ny, stepx, stepy) in enumerate(((27.0, 6, 3, 24.0, 28.0), (37.0, 5, 2, 26.0, 30.0))):
            for ix in range(nx):
                for iy in range(ny):
                    px = (ix - (nx - 1) / 2.0) * stepx + (4.0 if li else 0.0)
                    py = (iy - (ny - 1) / 2.0) * stepy
                    g.ell("flower_head", M[FLOWER_KEYS[(ix + iy * 2 + li) % len(FLOWER_KEYS)]],
                          px, py, zc, 9.0, 9.0, 8.5)
        count("flower_crates")
    # watering can aft on the lane side: body, spout, handle arc
    g = f.sub(-300.0, lane * 62.0)
    g.cyl("watering_can", M["steel"], 0.0, 0.0, 0.0, 24.0, 13.0)
    g.rod("watering_spout", M["steel"], (10.0, 0.0, 8.0), (34.0, 0.0, 20.0), 3.0)
    g.ell("watering_rose", M["steel"], 36.0, 0.0, 21.0, 6.0, 6.0, 4.0)
    for a, b in (((-12.0, 0.0, 20.0), (-16.0, 0.0, 30.0)), ((-16.0, 0.0, 30.0), (-4.0, 0.0, 34.0)),
                 ((-4.0, 0.0, 34.0), (8.0, 0.0, 30.0))):
        g.rod("watering_handle", M["steel"], a, b, 1.8)
    count("flower_boats")


def build_food_boat(f, lane):
    bank = -lane
    cy = bank * 15.0                     # counter centreline, nudged toward the bank
    front_ly = cy + lane * 37.0          # serving face on the lane side
    # counter: black body, granite top with overhang, brass rail and LED line on the serving face
    f.box("counter_body", M["black"], -20.0, cy, 47.5, 440.0, 74.0, 95.0)
    f.box("counter_top", M["granite"], -20.0, cy, 97.0, 460.0, 90.0, 4.0)
    f.box("counter_led", M["led"], -20.0, front_ly + lane * 1.0, 88.0, 430.0, 2.0, 2.0)
    f.rod("counter_rail", M["brass"], (-230.0, front_ly + lane * 9.0, 82.0), (190.0, front_ly + lane * 9.0, 82.0), 3.0)
    for lx in (-210.0, -20.0, 170.0):
        f.rod("counter_bracket", M["steel"], (lx, front_ly, 74.0), (lx, front_ly + lane * 9.0, 82.0), 2.0)
    # three lidded steam pots on the counter's back row, steaming bowls beside them
    for lx in (-180.0, -40.0, 100.0):
        f.cyl("steam_pot", M["steel"], lx, cy - lane * 16.0, 99.0, 121.0, 20.0)
        f.cyl("steam_pot_lid", M["steel"], lx, cy - lane * 16.0, 121.0, 125.0, 21.0)
        f.ell("steam_pot_knob", M["black"], lx, cy - lane * 16.0, 128.0, 4.5, 4.5, 4.0)
    for lx, ly in ((150.0, front_ly - lane * 10.0), (185.0, front_ly - lane * 22.0)):
        for k in range(3):
            f.cyl("bowl_stack", M["white"], lx, ly, 99.0 + k * 6.0, 104.0 + k * 6.0, 12.0)
    # bottle shelf behind the counter on the bank side
    for lx in (-200.0, 160.0):
        f.box("shelf_post", M["black"], lx, cy + bank * 52.0, 65.0, 5.0, 5.0, 130.0)
    f.box("shelf_board", M["granite"], -20.0, cy + bank * 52.0, 132.0, 380.0, 26.0, 4.0)
    for k in range(6):
        bx = -180.0 + k * 64.0
        f.cyl("bottle_body", M["bottle"], bx, cy + bank * 52.0, 134.0, 158.0, 5.0)
        f.cyl("bottle_neck", M["bottle"], bx, cy + bank * 52.0, 158.0, 168.0, 2.0)
    # prep bench on the bank side of the deck, with two stacked crates beside its end
    f.box("prep_bench", M["black"], -60.0, bank * 88.0, 42.5, 320.0, 44.0, 85.0)
    f.box("prep_top", M["steel"], -60.0, bank * 88.0, 86.5, 330.0, 50.0, 3.0)
    for k in range(2):
        f.box("prep_crate", M["crate"], 150.0, bank * 86.0, 14.0 + k * 28.0, 90.0, 56.0, 26.0)
    # four stools on the lane side, facing the counter
    for lx in (-180.0, -60.0, 60.0, 180.0):
        g = f.sub(lx, lane * 74.0)
        g.cyl("stool_base", M["black"], 0.0, 0.0, 0.0, 3.0, 19.0)
        g.cyl("stool_stem", M["steel"], 0.0, 0.0, 3.0, 60.0, 2.6)
        g.cyl("stool_seat", M["canvas_cream"], 0.0, 0.0, 60.0, 66.0, 21.0)
    # menu board on the serving face, lit text just off it
    f.box("menu_board", M["sign"], -20.0, front_ly + lane * 2.0, 52.0, 260.0, 3.0, 52.0)
    f.text("menu", "NOODLES - SOUP - TEA", -20.0, front_ly + lane * 5.0, 52.0, lane * 90.0, 13.0,
           unreal.Color(r=255, g=220, b=170, a=255))
    count("food_boats")


# ------------------------------------------------------------------ one boat
SPECIALTY_SIGN = {"fruit": "FRUIT", "flowers": "FLOWERS", "food": "HOT FOOD"}


def build_canopy(f, lane, specialty, sign_words):
    """Posts, top rails, canvas panels and the lit lane-edge sign board for one boat."""
    top = 248.0
    for px in (-270.0, 270.0):
        for py in (-84.0, 84.0):
            f.box("canopy_post", M["black"], px, py, top / 2.0 - 2.0, 7.0, 7.0, top + 4.0)
            f.cyl("canopy_foot", M["steel"], px, py, 0.0, 3.0, 9.0)
    for py in (-84.0, 84.0):
        f.box("canopy_rail", M["black"], 0.0, py, top - 4.0, 552.0, 6.0, 8.0)
    for px in (-270.0, 270.0):
        f.box("canopy_rail_end", M["black"], px, 0.0, top - 4.0, 6.0, 174.0, 8.0)
    if specialty == "fruit":
        # striped canvas: alternating cream / teal panels along the boat
        for k in range(4):
            mk = "canvas_cream" if k % 2 == 0 else "canvas_teal"
            f.box("canopy_panel", M[mk], -202.5 + k * 135.0, 0.0, top + 1.0, 135.0, 182.0, 3.0)
    elif specialty == "flowers":
        f.box("canopy_panel", M["canvas_cream"], 0.0, 0.0, top + 1.0, 548.0, 182.0, 3.0)
    else:
        f.box("canopy_panel", M["canvas_teal"], 0.0, 0.0, top + 1.0, 548.0, 182.0, 3.0)
    # sign board on the lane edge with its brass top strip, lit words just off the face
    bw = 560.0 if sign_words == "FLOATING MARKET" else 440.0
    f.box("sign_board", M["sign"], 0.0, lane * 92.0, 222.0, bw, 4.0, 36.0)
    f.box("sign_strip", M["brass"], 0.0, lane * 92.0, 242.0, bw, 6.0, 4.0)
    for lx in (-bw / 2.0 + 30.0, 0.0, bw / 2.0 - 30.0):
        f.box("sign_hanger", M["black"], lx, lane * 90.0, 243.0, 4.0, 5.0, 12.0)
    f.text("sign_" + specialty, sign_words, 0.0, lane * 96.0, 222.0, lane * 90.0,
           27.0 if sign_words == "FLOATING MARKET" else 24.0,
           unreal.Color(r=255, g=225, b=180, a=255))
    # hanging lantern globes under the canopy panel, inside the festoon line
    for lx in (-200.0, 0.0, 200.0):
        f.cyl("lantern_drop", M["black"], lx, lane * 70.0, 212.0, top - 1.0, 1.2)
        f.ell("lantern_globe", M["bulb_amber"], lx, lane * 70.0, 204.0, 10.0, 10.0, 9.0)
    count("canopies")


def build_boat(b, boat, meshes):
    """Queue one market boat into batch b. boat keys: cx, cy, yaw, wz, bs (+1 bank at +ly),
    specialty, hull mat key, sign words, shore_gz (or None). Returns its Frame."""
    wz = boat["wz"]
    keel = wz - KEEL_DRAFT
    deck = keel + SHEER0
    f = Frame(b, boat["cx"], boat["cy"], deck, boat["yaw"])
    lane = -boat["bs"]
    hull_path = meshes["hull"].get_path_name()
    deck_path = meshes["deck"].get_path_name()
    b._add("hull_" + boat["hull"], hull_path, M[boat["hull"]], xform(boat["cx"], boat["cy"], keel, boat["yaw"]))
    b._add("boat_deck", deck_path, M["deckgrey"], xform(boat["cx"], boat["cy"], keel, boat["yaw"]))
    # steel gunwale rail and rub strake following the hull line, both sides
    for sgn in (1, -1):
        rail = [(lx, sgn * (_half(lx) + 1.5), _sheer(lx) - SHEER0 + 2.5)
                for lx in (-320, -230, -140, -50, 50, 140, 230, 320)]
        for p0, p1 in zip(rail, rail[1:]):
            f.rod("gunwale_rail", M["steel"], p0, p1, 4.0)
        rub = [(lx, sgn * (_half(lx) * 0.94 + 1.5), _keel(lx) + 0.55 * (_sheer(lx) - _keel(lx)) - SHEER0)
               for lx in (-300, -180, -60, 60, 180, 300)]
        for p0, p1 in zip(rub, rub[1:]):
            f.rod("rub_strake", M["black"], p0, p1, 5.0)
    # rope fenders hanging on both sides, top at deck level, pressed to the hull surface
    for sgn in (1, -1):
        for lx in (-210.0, 210.0):
            f.cyl("fender", M["rope"], lx, sgn * (_half(lx) * 0.92 + 7.0), -34.0, 4.0, 9.0)
    # deck cleats at bow and stern
    for lx in (-330.0, 330.0):
        f.box("cleat", M["steel"], lx, 0.0, 5.0, 26.0, 10.0, 8.0)
    # painted deck centre strip so the working deck reads as planks, not one slab
    f.box("deck_strip", M["black"], 0.0, 0.0, 1.0, 640.0, 120.0, 2.0)
    build_canopy(f, lane, boat["specialty"], boat["sign"])
    if boat["specialty"] == "fruit":
        build_fruit_boat(f, lane)
    elif boat["specialty"] == "flowers":
        build_flower_boat(f, lane)
    else:
        build_food_boat(f, lane)
    # mooring piles off the lane-side corners, roped to gunwale cleats
    for end_sgn in (1, -1):
        px, py = f.w(end_sgn * 330.0, lane * 185.0)
        b.cyl("moor_pile", M["black"], px, py, wz - 190.0, wz + 170.0, 11.0)
        b.cyl("moor_pile_cap", M["steel"], px, py, wz + 170.0, wz + 178.0, 14.0)
        ex, ey = f.w(end_sgn * 310.0, lane * 105.0)
        b.seg("mooring_rope", M["rope"], (px, py, wz + 165.0), (ex, ey, deck + 26.0), 2.8)
        count("mooring_piles")
    # festoon string along the lane canopy posts
    pa = f.w(-270.0, lane * 84.0)
    pb = f.w(270.0, lane * 84.0)
    strand(b, M, (pa[0], pa[1], deck + 244.0), (pb[0], pb[1], deck + 244.0))
    count("boats")
    return f


def build_footbridge(b, fa, fb):
    """A cleated plank laid over the two neighbouring decks across the tip gap, with handrails.
    fa / fb are the boats' Frames; the plank runs between the facing deck points 300 cm out
    from each centre along the line joining the centres (flat deck there, prow still low)."""
    axis = (fb.ox - fa.ox, fb.oy - fa.oy)
    ln = math.hypot(*axis)
    if ln < 1.0:
        return
    ux, uy = axis[0] / ln, axis[1] / ln
    px_, py_ = -uy, ux                       # plank's left direction
    yaw = math.degrees(math.atan2(uy, ux))
    p0 = (fa.ox + ux * 300.0, fa.oy + uy * 300.0, fa.oz + 3.0)
    p1 = (fb.ox - ux * 300.0, fb.oy - uy * 300.0, fb.oz + 3.0)
    world_rod(b, "footbridge_plank", M["deckgrey"], p0, p1, 150.0, 6.0)
    # cleat strips across the plank top
    for t in (0.18, 0.38, 0.58, 0.78):
        cx = p0[0] + (p1[0] - p0[0]) * t
        cy = p0[1] + (p1[1] - p0[1]) * t
        b.box("footbridge_cleat", M["black"], cx, cy, p0[2] + 4.5, 12.0, 142.0, 3.0, yaw=yaw)
    # handrail posts at the four plank corners (inset 24 cm along the plank) and top rails both sides
    corners = {1: [], -1: []}
    for base, sgn in ((p0, 1.0), (p1, -1.0)):
        for side in (1, -1):
            cx = base[0] + px_ * side * 68.0 - ux * sgn * 24.0
            cy = base[1] + py_ * side * 68.0 - uy * sgn * 24.0
            b.cyl("bridge_post", M["steel"], cx, cy, base[2] - 3.0, base[2] + 88.0, 2.6)
            corners[side].append((cx, cy, base[2] + 88.0))
    for side in (1, -1):
        world_rod(b, "bridge_rail", M["steel"], corners[side][0], corners[side][1], 3.0)
    count("footbridges")


def build_gangplank(b, f, bs, shore_gz):
    """A brow gangplank from the boat's bank-side deck edge (lx 0) to the traced shore point."""
    a = f.w(0.0, bs * 118.0)
    s = f.w(0.0, bs * 360.0)
    world_rod(b, "gangplank", M["black"], (a[0], a[1], f.oz + 3.0), (s[0], s[1], shore_gz + 3.0), 115.0, 5.0)
    f.box("gang_hinge", M["steel"], 0.0, bs * 120.0, 2.0, 124.0, 10.0, 7.0)
    for side in (1, -1):
        pa = f.w(side * 52.0, bs * 118.0)
        ps = f.w(side * 52.0, bs * 352.0)
        world_rod(b, "gang_rail", M["steel"], (pa[0], pa[1], f.oz + 92.0), (ps[0], ps[1], shore_gz + 95.0), 2.6)
        b.cyl("gang_post", M["steel"], pa[0], pa[1], f.oz, f.oz + 92.0, 2.2)
        b.cyl("gang_post", M["steel"], ps[0], ps[1], shore_gz, shore_gz + 95.0, 2.2)
    count("gangplanks")


# ------------------------------------------------------------------ one cluster
HULLS = ["hull_teal", "hull_navy", "hull_ox", "hull_green", "hull_charcoal"]


def try_cluster(clear, boats, meshes, label):
    """Check and build one cluster (list of boat dicts). True when built (queued + claimed).
    Boats are built into a scratch batch and merged only on success, so a failure leaves
    no fragments; footbridges join consecutive boats; gangplanks are per-boat (a boat
    whose shore does not trace still builds, its plank is skipped and logged)."""
    if not boats:
        return False
    wz = boats[0]["wz"]
    deck = wz - KEEL_DRAFT + SHEER0
    frames = [Frame(None, bt["cx"], bt["cy"], deck, bt["yaw"]) for bt in boats]
    # open water under every hull (5 traces per boat)
    for bt, f in zip(boats, frames):
        for lx, ly in ((-250.0, -80.0), (-250.0, 80.0), (250.0, -80.0), (250.0, 80.0), (0.0, 0.0)):
            px, py = f.w(lx, ly)
            if not is_open_water(px, py, wz):
                log(f"skip {label}: no open water at ({px:.0f},{py:.0f}) (dry, deck or bed traced)")
                return False
    # gangway shores (traced now, used only if the cluster builds)
    for bt, f in zip(boats, frames):
        sx, sy = f.w(0.0, bt["bs"] * 360.0)
        gz = clear.ground(sx, sy)
        bt["shore_gz"] = gz
        bt["shore_xy"] = (sx, sy)
    # whole-cluster axis-aligned box: hulls, piles, gangplanks to the bank, canopy tops
    x0 = y0 = 1e18
    x1 = y1 = -1e18
    for bt, f in zip(boats, frames):
        ly_lo = min(-210.0, bt["bs"] * 400.0)
        ly_hi = max(210.0, bt["bs"] * 400.0)
        bx0, bx1, by0, by1 = f.aabb(-465.0, 465.0, ly_lo, ly_hi)
        x0, x1 = min(x0, bx0), max(x1, bx1)
        y0, y1 = min(y0, by0), max(y1, by1)
    z0, z1 = wz - 200.0, deck + 285.0
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=50.0, what=label):
        return False
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    built_frames = []
    try:
        for bt in boats:
            built_frames.append(build_boat(local, bt, meshes))
        for fa, fb in zip(built_frames, built_frames[1:]):
            build_footbridge(local, fa, fb)
        for bt, f in zip(boats, built_frames):
            gz = bt["shore_gz"]
            if gz is None or not (wz - 160.0 <= gz <= wz + 950.0) or abs(gz - deck) > 120.0:
                log(f"  {label}: gangplank for the {bt['specialty']} boat skipped "
                    f"({bt['shore_xy'][0]:.0f},{bt['shore_xy'][1]:.0f} ground {gz})")
            else:
                build_gangplank(local, f, bt["bs"], gz)
    except Exception:  # noqa: BLE001
        del TEXT_Q[n_text:]
        del LIGHT_Q[n_light:]
        STAT.clear()
        STAT.update(stat_snap)
        log(f"skip {label}: build failed, nothing queued:\n{traceback.format_exc()}")
        return False
    for key, (mat, ts) in local.q.items():
        B.q.setdefault(key, (mat, []))[1].extend(ts)
    # one warm light over the middle of the cluster
    mx = sum(bt["cx"] for bt in boats) / len(boats)
    my = sum(bt["cy"] for bt in boats) / len(boats)
    LIGHT_Q.append((f"cluster_{len(LIGHT_Q)}", mx, my, deck + 240.0, 300.0, 1700.0))
    clear.claim(x0, x1, y0, y1, z0, z1)
    count("clusters")
    desc = ", ".join(f"{bt['specialty']} at ({bt['cx']:.0f},{bt['cy']:.0f})" for bt in boats)
    log(f"{label}: built {desc}; deck z {deck:.0f}")
    return True


def sweep(limit, step):
    """[0, +d, -d, ...] up to limit."""
    out = [0.0]
    d = step
    while d <= limit + 0.001:
        out.append(d)
        out.append(-d)
        d += step
    return out


def specs_for(size, rot):
    base = ["fruit", "flowers", "food"]
    rot = rot % 3
    ordered = base[rot:] + base[:rot]
    return ordered[:size]


def sign_for(idx, size, specialty):
    if size == 3 and idx == 1:
        return "FLOATING MARKET"
    return SPECIALTY_SIGN[specialty]


# ------------------------------------------------------------------ east-pad canal
EAST_SITES = [
    # (planned centre x, bank world sign: -1 south bank, +1 north bank)
    (26000.0, -1),
    (29400.0, +1),
    (34300.0, -1),
    (37900.0, +1),
]


def east_boat(cx, bank_world, specialty, hull_key, sign_words):
    # south bank: boats hug y = band_lo, bow east (yaw 0).
    # north bank: boats hug y = band_hi, bow west (yaw 180).
    # Both banks end up bs=-1 (bank at -ly, lane at +ly): with yaw 180 on the north bank,
    # local +ly points south, toward the open water, exactly as yaw 0 does on the south bank.
    if bank_world < 0:
        cy = CANAL_BAND[0] + 30.0 + HB
        yaw, bs = 0.0, -1
    else:
        cy = CANAL_BAND[1] - 30.0 - HB
        yaw, bs = 180.0, -1
    return {"cx": cx, "cy": cy, "yaw": yaw, "wz": WZ_BAY, "bs": bs,
            "specialty": specialty, "hull": hull_key, "sign": sign_words}


def bridge_clear_east(cx):
    """True when a boat centred at cx (footprint + 60 cm) touches no job 71 bridge span
    and stays inside the canal corridor."""
    if cx - HL - 60.0 < CANAL_X[0] or cx + HL + 60.0 > CANAL_X[1]:
        return False
    return all(cx - HL - 60.0 >= b1 or cx + HL + 60.0 <= b0 for b0, b1 in CANAL_BRIDGES)


def search_east(clear, meshes):
    made = 0
    for si, (cx0, bank_world) in enumerate(EAST_SITES):
        bank_name = "south bank" if bank_world < 0 else "north bank"
        done = False
        for size in (3, 2, 1):
            specs = specs_for(size, si)
            for shift in sweep(1200.0, 200.0):
                cxm = cx0 + shift
                boats = []
                ok = True
                for i, spec in enumerate(specs):
                    cx = cxm + (i - (size - 1) / 2.0) * SPACING
                    if not bridge_clear_east(cx):
                        ok = False
                        break
                    boats.append(east_boat(cx, bank_world, spec,
                                           HULLS[(si * 3 + i) % len(HULLS)],
                                           sign_for(i, size, spec)))
                if not ok:
                    continue
                if try_cluster(clear, boats, meshes, f"east canal {bank_name} x {cxm:.0f}"):
                    made += 1
                    done = True
                    break
            if done:
                break
        if not done:
            log(f"east canal site {si + 1} ({bank_name}, planned x {cx0:.0f}): SKIPPED whole "
                f"(no clear open-water spot for trio, pair or single boat in +-1200 cm; "
                f"job 71 may not have cut the canal yet)")
    return made


# ------------------------------------------------------------------ River Walk loop
def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def cm_per_deg(th, off=745.0):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def arc_to(th, targets):
    return min(abs(angdiff(th, t)) * cm_per_deg(th) for t in targets)


RW_THETAS = [35.0, 125.0, 205.0, 290.0]


def search_riverwalk(clear, meshes):
    made = 0
    for si, th0 in enumerate(RW_THETAS):
        done = False
        for size in (3, 2, 1):
            specs = specs_for(size, si + 1)
            for dth in sweep(18.0, 2.0):
                thm = (th0 + dth) % 360.0
                boats = []
                ok = True
                step_deg = SPACING / cm_per_deg(thm) if cm_per_deg(thm) > 0 else 6.0
                for i, spec in enumerate(specs):
                    th = (thm + (i - (size - 1) / 2.0) * step_deg) % 360.0
                    # keep the whole boat's arc clear of bridges, the falls and the outer stairs
                    if arc_to(th, DP.BRIDGES) < 1450.0 or arc_to(th, [90.0]) < 2050.0 \
                            or arc_to(th, DP.STAIRS_OUTER) < 1150.0:
                        ok = False
                        break
                    cx, cy, nyaw = DP.at(th, 745.0)
                    boats.append({"cx": cx, "cy": cy, "yaw": nyaw + 90.0, "wz": WZ_RIVER, "bs": -1,
                                  "specialty": spec, "hull": HULLS[(si * 2 + i + 1) % len(HULLS)],
                                  "sign": sign_for(i, size, spec)})
                if not ok:
                    continue
                if try_cluster(clear, boats, meshes, f"river walk theta {thm:.0f}"):
                    made += 1
                    done = True
                    break
            if done:
                break
        if not done:
            log(f"river walk site at theta {th0:.0f}: SKIPPED whole "
                f"(no clear outer-bank spot in +-18 degrees for trio, pair or single boat)")
    return made


# ------------------------------------------------------------------ lights and text
_SEQ = {"light": 0, "text": 0}
_TEXT_MAT_CACHE = []


def point_light(label, x, y, z, cd, radius):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", 2700.0)
    except Exception:  # noqa: BLE001
        try:
            c.set_editor_property("light_color", unreal.Color(r=255, g=196, b=138, a=255))
        except Exception:  # noqa: BLE001
            pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + f"{label}_{_SEQ['light']}")
    _SEQ["light"] += 1
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")


def text_at(label, words, x, y, z, yaw, size, colour):
    """A lit TextRender (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", colour)
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if not _TEXT_MAT_CACHE:
        _TEXT_MAT_CACHE.append(unreal.load_asset(TEXT_MAT))
        if _TEXT_MAT_CACHE[0] is None:
            log(f"  note: text material {TEXT_MAT} missing, signs use the default text material")
    mat = _TEXT_MAT_CACHE[0]
    if mat is not None:
        try:
            c.set_editor_property("text_material", mat)
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{_SEQ['text']}")
    _SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    count("signs")


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    count("destroyed", n)


B = Batch()


def run():
    load_plan()
    make_materials()
    meshes = build_meshes()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    made = 0
    made += search_east(clear, meshes)
    made += search_riverwalk(clear, meshes)
    B.flush()
    for label, x, y, z, cd, radius in LIGHT_Q:
        try:
            point_light(label, x, y, z, cd, radius)
        except Exception:  # noqa: BLE001
            log(f"  light {label} failed:\n{traceback.format_exc()}")
    for label, words, x, y, z, yaw, size, colour in TEXT_Q:
        try:
            text_at(label, words, x, y, z, yaw, size, colour)
        except Exception:  # noqa: BLE001
            log(f"  sign {label} failed:\n{traceback.format_exc()}")
    log(f"done: {STAT.get('clusters', 0)} clusters ({STAT.get('boats', 0)} market boats: "
        f"{STAT.get('fruit_boats', 0)} fruit, {STAT.get('flower_boats', 0)} flower, "
        f"{STAT.get('food_boats', 0)} food), {STAT.get('footbridges', 0)} footbridges between boats, "
        f"{STAT.get('gangplanks', 0)} gangplanks, {STAT.get('crates', 0)} produce crates, "
        f"{STAT.get('buckets', 0)} flower buckets, {STAT.get('mooring_piles', 0)} mooring piles, "
        f"{STAT.get('signs', 0)} signs, {STAT.get('lights', 0)} point lights, "
        f"{STAT.get('instances', 0)} instanced pieces in {STAT.get('ism_actors', 0)} actors; "
        f"clearance skipped {clear.skipped} spot(s); planned sites built {made} of 8")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        if B.q:
            try:
                B.flush()
            except Exception:  # noqa: BLE001
                log("flush after error failed:\n" + traceback.format_exc())
        try:
            with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as f:
                f.write("\n".join(L) + "\n")
        except Exception:  # noqa: BLE001
            pass


if __name__ == "__main__":
    main()
