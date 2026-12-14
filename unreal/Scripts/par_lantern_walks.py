"""585. par_lantern_walks (prefix plwx_, folder City/Paradise/LanternWalks).

Job (unreal/Jobs/SWARM.md table row 585, word for word): "Lantern walks along the canals and the River Walk:
paper and glass lanterns strung between posts, small bridges, benches, a tea stall | plwx_ |
City/Paradise/LanternWalks | | open".

Governing text read in full: RULES.md (incl. the City build-out rules), the "City build-out" and
"Outside cleanup" sections of SWARM.md (additions only, every spot checked with city_clear.Clearance,
real proportions, whites/greys/glass/dark metal, no browns, invented names, no people) and the Wave 2
intro (additions only, destroy only your own prefix). The Dec 13 utopia rule applies: this job only ADDS
places to hang out (lantern-lit walks, benches facing the water, a tea stall) on top of what is built.

Where (nothing here invents its own water; every coordinate comes from a plan on main):
- The River Walk loop (district_plan.py: LOOP_C, LOOP_A/B, CHANNEL_W, WALK_W, RW_WALK_Z): lantern posts
  on both river-level walkways at the water-edge strip, 1050 cm off the centreline (water edge 900, wall
  line 1500), strings along the walkway from post to post, benches midway between posts facing the water.
  Keep-outs round the stairs (STAIRS_OUTER / STAIRS_ISLAND), the footbridges (BRIDGES) and the falls
  (90 degrees), in cm along the ring, as rw_life.py does. Walkway top is RW_WALK_Z + 2 (rw_banks.py).
- The Neon District canal promenades on the east pad (job 42's bayx_east_blocks.json, read at run time:
  canal.walks kind=canal_promenade, canal.bridges, levels.sidewalk_top; nominal constants from the same
  json only as a logged fallback if the file is missing): posts on the block-side strip of each 10 m
  promenade, strings along the promenade, benches facing the canal, all bridge spans kept clear.
- Small bridges: the two planned mid-block footbridges over the Neon canal (the foot spans in the json
  that are neither the Lumen Avenue road bridge nor the pad-mouth walks). A bridge is built only where
  open water is traced under the whole span (job 71's canal water at WATER_Z, as par_canal_gondolas.py
  gates its bridges) and the span is clear, so a bridge job 71 or 554 already built is never duplicated.
  No new bridge is put over the River Walk loop: job 55 owns its bridges and the tour boats need the loop.
- One tea stall, tried at five spots on the canal promenades in a fixed order; the first spot whose
  ground traces flat at promenade level and whose whole footprint (stall, tables, planters) is clear
  gets it, and at most one stall is built.

What it builds (every spot checked with city_clear.Clearance(own_prefix="plwx_", allow_water=True)
first -- the River Walk's east half and the whole east pad sit inside city_clear's coarse bay-water
rectangles, so allow_water is on and the plan rectangles above are the guard that keeps every piece
inside this job's area -- then claimed, skipped and logged when blocked; nothing is hidden, moved or
edited that is not plwx_*, and vegetation clearing is never used, so no other job's tree is touched):
- Lantern posts (real 4.5 m promenade posts: bolted flange plate, stepped cast base, tapered shaft,
  steel and brass collars, capped finial) in a continuous walk along each bank: both River Walk
  walkways and all four canal promenades.
- Sagging cable spans post to post (only between neighbouring planned posts that both built), hung with
  alternating paper lanterns (ribbed barrel bodies, warm/amber emissive, black caps, drop rods and
  tassels) and glass lanterns (braced black cages with four glass panes and a lit core inside), the
  lowest lantern body about 2.8 m over the walkway. A warm shadowless point light hangs at the middle
  of every third span; the rest is emissive only. Spans are checked as one box over the whole cable
  before anything is queued.
- Chamfered stone-slab benches with black steel blade legs, four back slats and armrests, facing the
  water, midway between the posts, so the walking lane behind them stays over 2.5 m clear on every
  walkway.
- The mid-block canal bridges (stepped stone deck, corbelled arch slabs, glass balustrade with steel
  posts and top rails, globe lanterns on the crown, a lit name plate on each side) where gated in.
- The tea stall: a glass-roofed kiosk (stone plinth, stone counter with steel slat front, back shelf
  with two steel tea urns and glass jars, cup rows, the real pastry-case mesh, crates and bottles, a
  hanging name board and menu board, three paper lanterns under the sign board), two cafe tables with
  stools and cups in front of it and planters flanking it, one warm point light inside.

Rules kept: additions only; destroys only plwx_* actors at the start (existing materials are loaded
first, so a missing material stops the run before anything is destroyed); hides/moves/edits nothing
else; no people, no real brands (the stall is "THE LANTERN TEA STALL", invented), no browns (stone,
white, black and brushed steel, brass only as small fittings, warm/amber light); point lights cast no
shadows; repeated parts are instanced, one actor per part/material/mesh; existing materials, meshes and
engine shapes only, no new assets.

Photoreal pass (job 622, Dec 13; edits this script in place, same plwx_ prefix and folder; every
placement kept unless listed here, and every move is logged at run time too):
- bug fixes: Frame.ell gave the batch its frame-local coordinates instead of world ones, so every
  ellipsoid built through a frame (planter leaf clumps, the stall's hanging lanterns and tassels, the
  bridge globe lamps) landed near the world origin instead of on its object; it now converts like every
  other Frame part. Both bridge name plates read inward (toward the deck); they now face out. The glass
  lantern's corner posts ran 0.5 cm short of the top plate and 0.5 cm into the bottom one; the cage is
  now closed plate to plate. The menu board cut through the counter's steel slats; it now sits proud.
- the paper lantern is a ribbed barrel, not one smooth globe: a nine-point lathe profile (8 stacked
  segments) with a wire rib ring over every joint, black top and bottom caps, the drop rod, a knot at
  the cable and a tassel.
- the glass lantern is a braced cage: corner posts, top and bottom frames, four glass panes, a lit
  glow core with brass bands inside, and a brass ring and finial above.
- the lantern post gets a bolted flange plate, a stepped cast base, a tapered five-part shaft, steel
  and brass collars, a hanger collar under the cable point and a capped brass finial.
- the bench gets a chamfered stone seat over a steel edge, four back slats, cast feet and armrests.
- the bridge treads get a steel edge fascia under each balustrade shoe, and the crown lamps a brass
  collar and finial.
- the tea stall: the pastry case is the real SM_f9_pastry_case kit mesh (own materials) and the
  planter shrubs are the real SM_ext_shrub (pivot at its soil) with two leaf clumps; the counter gets a
  lit under-strip, the cups saucers, the near table a teapot, the shelf glass jars; the floor is a
  granite border round a stone field with a front step.
- move (logged): planned River Walk posts are spaced by equal arc length round the loop instead of by
  angle steps, which left an uneven seam span at the 360-degree seam (859 cm on the outer bank, 321 cm
  on the island). Same post line, pitch, keep-outs and clearance checks; the plan gives 53 outer-bank
  and 41 island posts.

Run in the live editor (PC session only, after jobs 54-59 and 42 are in the level):
    py "Scripts/par_lantern_walks.py"
Log: par_lantern_walks.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up. Model: SubQ Savant 1.4 Free (photoreal pass job 622; original by Muse Ember 1.1 Free).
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
eal = unreal.EditorAssetLibrary

P = "plwx_"
FOLDER = "City/Paradise/LanternWalks"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
SHRUB_MESH = "/Game/Exterior/Props/SM_ext_shrub"                    # ~1 m strap-leaf shrub, pivot at the soil
PASTRY_MESH = "/Game/FurnitureHQ/bsl_floor9/SM_f9_pastry_case"      # countertop pastry case kit mesh

# Existing materials only (RULES.md item 8). Every path was checked under unreal/Content/ on this branch.
MATS = {
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stone_white": "/Game/City/Plazas/M_PLZ_White",
    "granite": "/Game/City/Grid/MI_Grid_Granite",
    "black": "/Game/City/StreetLife/M_Lifex_Black",
    "dark_metal": "/Game/City/Storefronts/MI/MI_SF_BlackMetal",
    "steel": "/Game/City/StreetLife/M_Lifex_BrushedSteel",
    "brass": "/Game/City/Storefronts/MI/MI_SF_BrassGold",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "bulb_warm": "/Game/City/StreetLife/M_Lifex_BulbWarm",
    "bulb_amber": "/Game/City/StreetLife/M_Lifex_BulbAmber",
    "wire": "/Game/City/StreetLife/M_Lifex_Wire",
    "fabric_teal": "/Game/City/StreetLife/M_Lifex_AwningTeal",
    "shrub": "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a",
    "planter": "/Game/City/StreetLife/M_Lifex_PlanterStone",
    "soil": "/Game/City/StreetLife/M_Lifex_Soil",
    "marble": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "lamp_glow": "/Game/City/StreetLife/M_Lifex_LampGlow",
    "counter_glow": "/Game/City/StreetLife/M_Lifex_CounterGlow",
}
NO_SHADOW = ("glow", "bulb", "glass", "wire")

# River Walk plan heights (district_plan / rw_banks).
WALK_TOP = DP.RW_WALK_Z + 2.0          # -4258: river-level walkway paving top
WATER_Z = DP.WATER_Z                   # -3750: bay / canal water surface
POST_OFF = 1050.0                      # post line: 150 cm landward of the water edge (900), 450 off the wall line (1500)
BENCH_OFF = 1180.0                     # bench centre line (back 30 cm off the wall side of the strip, lane behind clear)
POST_PITCH = 1150.0                    # planned spacing along the ring
POST_TOP = 415.0                       # cable attach height over the walkway
STAIR_KEEP, BRIDGE_KEEP, FALLS_KEEP_OUT, FALLS_KEEP_IN = 950.0, 700.0, 1500.0, 1200.0

# Neon canal promenades: nominal values from bayx_east_blocks.json on main, used only if the file is
# missing at run time (logged). The json, when present, is the authority.
NOM_PROMENADES = [(24038.5, 31300.0, -2000.0, -1000.0), (32300.0, 39961.5, -2000.0, -1000.0),
                  (24038.5, 31300.0, 1000.0, 2000.0), (32300.0, 39961.5, 1000.0, 2000.0)]
NOM_BRIDGES = [(30800.0, 32800.0), (24038.5, 24600.0), (39400.0, 39961.5), (27400.0, 28000.0), (35800.0, 36400.0)]
NOM_SIDEWALK_Z = -3719.5
NEON_POST_IN = 220.0                   # post line inset from the block line of a promenade rect
NEON_BENCH_IN = 350.0                  # bench centre inset from the block line
NEON_PITCH = 1200.0
BRIDGE_KEEP_X = 350.0                  # keep posts/benches this far off every bridge span (along x): with the
                                       # 600 cm mid-block spans that leaves a post 360+ cm clear of a deck edge
                                       # and its landing, without emptying whole promenade rects

# Tea stall candidates on the canal promenades: (centre x, centre y, frame yaw). South-bank stalls face
# +y (the water), north-bank stalls face -y; the frame's +ly is the front/water side either way.
# Each centre is midway between two planned lantern posts (post xs are rect x0+400 then every 1200: west
# 24438/25638/26838/28038/29238/30438, east 32700/33900/35100/36300/37500/38700), so the stall's 900 cm
# footprint (planters included) fits the 1200 cm post pitch without swallowing a post. Each point is
# validated against the loaded promenade rects and the bridge keep-outs before it is tried.
TEA_CANDIDATES = [(29838.0, -1620.0, 0.0), (33300.0, 1620.0, 180.0), (25038.0, 1620.0, 180.0),
                  (38100.0, -1620.0, 0.0), (26238.0, -1620.0, 0.0)]

MAX_LIGHTS = 48

L = []
CNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
SPAN_IDX = [0]
PROMENADE_RECTS = list(NOM_PROMENADES)
BRIDGE_SPANS = list(NOM_BRIDGES)
SIDEWALK_Z = [NOM_SIDEWALK_Z]          # in a list so load_plan can set it without a global statement


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A missing one stops the run BEFORE anything is destroyed (item 8)."""
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"material path missing on main: {path} (key {key})")
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError(f"material did not load: {path} (key {key})")
        M[key] = mat
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ plan (job 42's json)
def _rect4(v):
    if not isinstance(v, (list, tuple)) or len(v) != 4:
        return None
    try:
        r = [float(x) for x in v]
    except (TypeError, ValueError):
        return None
    return (min(r[0], r[1]), max(r[0], r[1]), min(r[2], r[3]), max(r[2], r[3]))


def load_plan():
    """Promenade rects, bridge spans and the sidewalk level from bayx_east_blocks.json (job 42).
    Falls back to the nominal constants above (from the same json on main) with a loud log line."""
    global PROMENADE_RECTS, BRIDGE_SPANS
    if not os.path.exists(BLOCKS_JSON):
        log(f"WARNING: {BLOCKS_JSON} missing: using the nominal promenade/bridge constants from the json on main")
        return
    with open(BLOCKS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    rects = []
    for w in data.get("walks") or []:
        if w.get("kind") == "canal_promenade":
            r = _rect4(w.get("rect"))
            if r is not None:
                rects.append(r)
    if not rects:
        canal = data.get("canal") or {}
        rects = [r for r in (_rect4(p) for p in (canal.get("promenades") or [])) if r is not None]
    if len(rects) != 4:
        raise RuntimeError(f"bayx_east_blocks.json: expected 4 canal promenades, got {len(rects)}: {rects}")
    for r in rects:                                   # every rect must sit in the canal corridor of the pad
        if not (24000.0 <= r[0] and r[1] <= 40000.0 and -2000.0 <= r[2] and r[3] <= 2000.0):
            raise RuntimeError(f"bayx_east_blocks.json: promenade rect outside the canal corridor: {r}")
        if r[2] < 0.0 < r[3]:
            raise RuntimeError(f"bayx_east_blocks.json: promenade rect crosses the water band: {r}")
    PROMENADE_RECTS = rects
    spans = []
    for b in (data.get("canal") or {}).get("bridges") or []:
        if b.get("x0") is not None and b.get("x1") is not None:
            spans.append((float(b["x0"]), float(b["x1"])))
    if spans:
        BRIDGE_SPANS = spans
    levels = data.get("levels") or {}
    if levels.get("sidewalk_top") is not None:
        SIDEWALK_Z[0] = float(levels["sidewalk_top"])
    log(f"plan from bayx_east_blocks.json: {len(PROMENADE_RECTS)} canal promenades {PROMENADE_RECTS}, "
        f"sidewalk top z {SIDEWALK_Z[0]:.1f}, bridge spans {BRIDGE_SPANS}")


def mid_bridge_spans():
    """The planned mid-block footbridge spans: foot spans inside the pad that are not the mouth walks
    (job 71's) and not the Lumen Avenue road bridge. From the loaded spans, nominal as fallback."""
    out = []
    for (a, b) in BRIDGE_SPANS:
        if 400.0 <= b - a <= 1000.0 and a > 25000.0 and b < 39000.0:
            out.append((a, b))
    return out


def near_bridge_x(x, extra=BRIDGE_KEEP_X):
    return any(a - extra <= x <= b + extra for (a, b) in BRIDGE_SPANS)


# ------------------------------------------------------------------ instancing
def _xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh (and material, when given): an
    InstancedStaticMeshComponent. mat None keeps the mesh's own materials (kit meshes)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    to_flag = [mat]
    if mat is None:                       # a kit mesh keeps its own materials: flag theirs for ISM use
        try:
            to_flag = [s.material_interface for s in sm.static_materials]
        except Exception as e:  # noqa: BLE001
            log(f"  note: could not read the materials of {label}: {e}")
            to_flag = []
    for mm in to_flag:
        base = mm.get_base_material() if mm is not None and hasattr(mm, "get_base_material") else None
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


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per queue, then the signs and lights. All pieces are queued only
    after their clearance check passed, so flushing what is queued after an error is safe."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            log(f"WARNING: degenerate box {label} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}")
            return
        self._put(label, CUBE, mk, _xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh instance at (x, y, z) (its own pivot), yaw/pitch/roll and scale about it.
        mk None keeps the mesh's own materials."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._put(label, mesh, mk, _xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder by centre height z and length (the convention par_night_markets.py uses)."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            log(f"WARNING: degenerate cylinder {label} at ({x:.0f},{y:.0f},{z:.0f}) len {length:.1f} r {r:.1f}")
            return
        self._put(label, CYL, mk, _xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cylb(self, label, mk, x, y, z0, z1, r, ry=None):
        """A vertical cylinder from height z0 to z1 (world), for posts, rods and caps."""
        self.cyl(label, mk, x, y, (z0 + z1) / 2.0, abs(z1 - z0), r, 0.0, 0.0, 0.0, ry)

    def sph(self, label, mk, x, y, z, r, ry=None, rz=None, yaw=0.0):
        self.ell(label, mk, x, y, z, r, r if ry is None else ry, r if rz is None else rz, yaw)

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            log(f"WARNING: degenerate ellipsoid {label} at ({x:.0f},{y:.0f},{z:.0f})")
            return
        self._put(label, SPHERE, mk, _xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, name, mk, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (cables, rails). Symmetric, so the
        axis direction from acos is fine either way round (par_canal_gondolas.py's convention)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r <= 0.3:
            return
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(name, CYL, mk, _xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for key in sorted(self.q, key=lambda k: (k[0], k[1], str(k[2]))):
            label, mesh, mk = key
            ts = self.q[key]
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'kit'}_{mesh.rsplit('/', 1)[-1]}", mesh, None if mk is None else M[mk],
                      ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights queued")
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []
        return n


B = Batch()


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if CNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    """A local frame: lx along, ly across, z up from oz (the ground at the frame origin).
    Parts take z0..z1 heights above the frame unless *c (a centre height). yaws are absolute:
    the frame yaw plus each part's own yaw offset."""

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

    def sph(self, label, mk, lx, ly, zc, r, ry=None, rz=None, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.sph(label, mk, x, y, self.oz + zc, r, ry, rz, self.yaw + yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh in this frame at local height zc (its pivot datum), turned with the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, 0.0, 0.0, sx, sy, sz)

    def seg(self, label, mk, a, b, r, shadow=False):
        """A cylinder between two frame-local points ((lx, ly, z) each, z above the frame)."""
        pa = self.world(a[0], a[1]) + (self.oz + a[2],)
        pb = self.world(b[0], b[1]) + (self.oz + b[2],)
        self.b.seg(label, mk, pa, pb, r, shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rot_aabb(cx, cy, yaw, hx, hy):
    """Axis-aligned box (x0, x1, y0, y1) covering a hx-by-hy half-size rect at (cx, cy) turned yaw."""
    xs, ys = [], []
    for lx in (-hx, hx):
        for ly in (-hy, hy):
            x, y = rel(cx, cy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


def trace_z(x, y, z_from, z_to):
    """Top of the first visible thing between z_from and z_to at x, y (short trace, own/HLOD/landscape
    skipped); None on no hit. Used only for the canal-water gate under the bridges."""
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ignore = []
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def ground_at(clear, x, y, ref):
    """clear.ground at x, y within 50 cm of the expected level ref, else None (logged by the caller)."""
    z = clear.ground(x, y)
    if z is None or abs(z - ref) > 50.0:
        return None
    return z


# ------------------------------------------------------------------ River Walk ring helpers
def cm_per_deg(th, off):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def rw_keepout(theta, side, off):
    """True near a stair, a footbridge or the falls on this bank (side +1 outer, -1 island)."""
    ks = [(b, BRIDGE_KEEP) for b in DP.BRIDGES]
    stairs = DP.STAIRS_OUTER if side > 0 else DP.STAIRS_ISLAND
    ks += [(s, STAIR_KEEP) for s in stairs]
    ks.append((90.0, FALLS_KEEP_OUT if side > 0 else FALLS_KEEP_IN))
    return any(abs(angdiff(theta, k)) * cm_per_deg(theta, off) < keep for k, keep in ks)


def rw_arc_table(side, step=0.25):
    """Cumulative arc length (cm) round the loop at this bank's post line, every step degrees."""
    off = side * POST_OFF
    ths = [i * step for i in range(int(round(360.0 / step)) + 1)]
    acc = [0.0]
    for a, b in zip(ths, ths[1:]):
        acc.append(acc[-1] + cm_per_deg((a + b) / 2.0, off) * (b - a))
    return ths, acc


def rw_posts(side):
    """Planned post thetas round the loop at the post pitch on this bank's post line, spaced by equal
    arc length (a fixed angle step left a short crowded span at the 360-degree seam).
    Returns [(theta, x, y, normal_yaw), ...] in loop order."""
    ths, acc = rw_arc_table(side)
    per = acc[-1]
    n = max(8, int(round(per / POST_PITCH)))
    out = []
    j = 0
    for k in range(n):
        target = per * k / n
        while j + 2 < len(acc) and acc[j + 1] < target:
            j += 1
        seg = acc[j + 1] - acc[j]
        t = ths[j] + (ths[j + 1] - ths[j]) * ((target - acc[j]) / seg if seg > 1e-9 else 0.0)
        x, y, nyaw = DP.at(t % 360.0, side * POST_OFF)
        out.append((t % 360.0, x, y, nyaw))
    return out


# ------------------------------------------------------------------ lanterns
def lantern_post(x, y, gz, tangent_yaw, bank):
    """One lantern post at (x, y) standing on gz: bolted flange plate, stepped cast base, tapered
    five-part shaft, steel and brass collars, a hanger collar under the cable point, capped finial.
    Returns the cable attach point (x, y, gz + POST_TOP)."""
    B.box("post_flange", "dark_metal", x, y, gz + 1.0, 52.0, 52.0, 6.0, yaw=tangent_yaw)
    for sx in (-16.0, 16.0):
        for sy in (-16.0, 16.0):
            bx, by = rel(x, y, tangent_yaw, sx, sy)
            B.cylb("post_bolt", "steel", bx, by, gz + 4.0, gz + 5.5, 2.2)
    B.cylb("post_plinth", "black", x, y, gz + 4.0, gz + 9.0, 21.0)
    B.cylb("post_plinth", "black", x, y, gz + 9.0, gz + 17.0, 18.0)
    B.cylb("post_plinth", "black", x, y, gz + 17.0, gz + 23.0, 15.5)
    for z0, z1, r in ((22.0, 100.0, 5.4), (100.0, 180.0, 5.2), (180.0, 260.0, 4.9), (260.0, 340.0, 4.6),
                     (340.0, POST_TOP + 14.0, 4.4)):
        B.cylb("post_shaft", "black", x, y, gz + z0, gz + z1, r)
    B.cylb("post_collar", "steel", x, y, gz + 120.0, gz + 128.0, 6.6)
    B.cylb("post_collar", "brass", x, y, gz + 372.0, gz + 379.0, 6.4)
    B.cylb("post_collar", "steel", x, y, gz + 404.0, gz + 411.0, 6.4)
    B.cylb("post_cap", "black", x, y, gz + POST_TOP + 14.0, gz + POST_TOP + 20.0, 6.0)
    B.cylb("post_cap", "black", x, y, gz + POST_TOP + 20.0, gz + POST_TOP + 25.0, 4.0)
    B.cylb("post_finial", "brass", x, y, gz + POST_TOP + 25.0, gz + POST_TOP + 40.0, 1.6)
    B.sph("post_finial", "brass", x, y, gz + POST_TOP + 29.0, 4.6)
    bump("posts_" + bank)
    return (x, y, gz + POST_TOP)


PAPER_PROFILE = [(-13.0, 5.0), (-10.5, 8.8), (-7.0, 12.0), (-3.0, 14.1), (0.0, 14.8),
                 (3.0, 14.1), (7.0, 12.0), (10.5, 8.8), (13.0, 5.0)]


def _paper_lantern(pt, warm):
    """A ribbed paper lantern hanging from cable point pt (x, y, z): drop rod, knot, black caps,
    the barrel body in eight lathe segments with a wire rib ring at every joint, and a tassel."""
    mk = "bulb_warm" if warm else "bulb_amber"
    cx, cy = pt[0], pt[1]
    cz = pt[2] - 33.0                      # barrel centre
    B.cylb("lant_drop", "black", cx, cy, cz + 14.0, pt[2], 0.9)
    B.sph("lant_knot", "black", cx, cy, pt[2], 1.3)
    B.cylb("lant_cap", "black", cx, cy, cz + 12.5, cz + 15.0, 5.6)
    B.cylb("lant_cap", "black", cx, cy, cz - 15.0, cz - 12.5, 5.6)
    prev = None
    for (z0, r0), (z1, r1) in zip(PAPER_PROFILE, PAPER_PROFILE[1:]):
        rm = (r0 + r1) / 2.0
        B.cylb("lant_paper", mk, cx, cy, cz + z0, cz + z1, rm)
        if prev is not None:              # a rib ring over every joint, wider than both segments
            B.cylb("lant_rib", "wire", cx, cy, cz + z0 - 0.3, cz + z0 + 0.3, max(prev, rm) + 0.2)
        prev = rm
    B.cylb("lant_tassel", "black", cx, cy, cz - 17.5, cz - 15.0, 0.5)
    B.ell("lant_tassel", "black", cx, cy, cz - 19.0, 1.8, 1.8, 2.2)
    B.cylb("lant_tassel", "black", cx, cy, cz - 26.0, cz - 21.0, 1.6)
    bump("paper_lanterns")


def _glass_lantern(pt):
    """A braced glass lantern hanging from pt: drop rod, brass ring and finial, top and bottom
    frames, four corner posts, four glass panes, a lit core with brass bands inside."""
    cx, cy = pt[0], pt[1]
    zt, zb = pt[2] - 23.0, pt[2] - 49.0     # frame plate faces (top plate zt-2..zt, bottom zb..zb+2)
    B.cylb("lant_drop", "black", cx, cy, zt + 2.0, pt[2], 0.9)
    B.sph("lant_knot", "black", cx, cy, pt[2], 1.3)
    B.cylb("glass_ring", "brass", cx, cy, zt + 1.0, zt + 2.0, 2.4)
    B.cylb("glass_finial", "brass", cx, cy, zt - 3.0, zt + 1.0, 1.2)
    B.box("glass_frame", "black", cx, cy, zt - 1.0, 20.0, 20.0, 2.0)
    B.box("glass_frame", "black", cx, cy, zb + 1.0, 20.0, 20.0, 2.0)
    for sx in (-8.0, 8.0):
        for sy in (-8.0, 8.0):
            B.box("glass_post", "black", cx + sx, cy + sy, (zt + zb) / 2.0, 2.0, 2.0, zt - zb - 4.0)
    for lx, ly, sx, sy in ((8.0, 0.0, 1.0, 14.0), (-8.0, 0.0, 1.0, 14.0), (0.0, 8.0, 14.0, 1.0), (0.0, -8.0, 14.0, 1.0)):
        B.box("glass_pane", "glass", cx + lx, cy + ly, (zt + zb) / 2.0, sx, sy, zt - zb - 6.0)
    B.cylb("glass_core", "lamp_glow", cx, cy, zb + 5.0, zt - 5.0, 5.5)
    for bz in (zb + 10.0, zt - 10.0):
        B.cylb("glass_band", "brass", cx, cy, bz - 0.6, bz + 0.6, 5.8)
    bump("glass_lanterns")


def lantern_span(pa, pb):
    """A sagging cable with hung lanterns between two built post attach points. The whole span box
    is clearance-checked and claimed by the caller before this is called; this queues the pieces."""
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    dist = math.hypot(dx, dy)
    if dist < 100.0:
        return False
    sag = min(85.0, dist * 0.07)
    nseg = max(8, int(math.ceil(dist / 100.0)))
    pts = []
    for i in range(nseg + 1):
        t = i / nseg
        pts.append((pa[0] + dx * t, pa[1] + dy * t, pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for a, b in zip(pts, pts[1:]):
        B.seg("lant_wire", "wire", a, b, 1.2)
    idx = SPAN_IDX[0]
    n_lant = max(4, min(9, int(dist // 150)))
    for k in range(n_lant):
        t = (k + 1.0) / (n_lant + 1.0)
        pt = (pa[0] + dx * t, pa[1] + dy * t, pa[2] + (pb[2] - pa[2]) * t - sag * 4.0 * t * (1.0 - t))
        if (idx + k) % 3 == 2:
            _glass_lantern(pt)
        else:
            _paper_lantern(pt, warm=(idx + k) % 2 == 0)
    if idx % 3 == 0:                   # a real light every third span, hung below the lanterns
        mx, my, mz = pts[len(pts) // 2]
        B.light("span_light", mx, my, mz - 80.0, 16.0, 1000.0)
    SPAN_IDX[0] += 1
    bump("lantern_spans")
    return True


def span_box_ok(clear, pa, pb, gz_lo, margin, what):
    """Clearance + claim for one cable span's box (over head height, pa/pb are the attach points).

    The box is inset 80 cm from each post along the span: an own claim blocks later own checks in
    city_clear, so a full-length claim would make the NEXT span fail at the shared post, and a
    full-height post claim would fail this span at its own post. Posts therefore claim only up to
    gz+240 (see the post loops) and spans claim only this inset middle section, which is where
    every lantern hangs (the nearest lantern centre is at least ~120 cm from its post)."""
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    dist = math.hypot(dx, dy)
    if dist < 200.0:
        return False
    ux, uy = dx / dist, dy / dist
    qa = (pa[0] + ux * 80.0, pa[1] + uy * 80.0)
    qb = (pb[0] - ux * 80.0, pb[1] - uy * 80.0)
    x0, x1 = min(qa[0], qb[0]) - 35.0, max(qa[0], qb[0]) + 35.0
    y0, y1 = min(qa[1], qb[1]) - 35.0, max(qa[1], qb[1]) + 35.0
    z0, z1 = gz_lo + 250.0, max(pa[2], pb[2]) + 45.0
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=what):
        return False
    clear.claim(x0, x1, y0, y1, z0, z1)
    return True


# ------------------------------------------------------------------ benches
def bench(x, y, gz, facing_yaw):
    """A stone bench facing facing_yaw: cast feet, steel blade legs, a chamfered stone seat slab with
    a steel front trim, steel back slats on two uprights, armrests. Local lx = facing, ly = along."""
    f = Frame(B, x, y, gz, yaw=facing_yaw)
    for sgn in (-1, 1):
        f.box("bench_foot", "dark_metal", 0.0, sgn * 78.0, -2.0, 3.0, 52.0, 10.0)
        f.box("bench_leg", "black", 0.0, sgn * 78.0, 3.0, 40.0, 42.0, 7.0)
        f.box("bench_leg", "black", 0.0, sgn * 78.0, 40.0, 44.0, 46.0, 5.0)
        f.box("bench_upright", "black", -25.0, sgn * 84.0, 40.0, 100.0, 5.0, 5.0)
        f.box("bench_arm_post", "black", 22.0, sgn * 88.0, 47.0, 64.0, 5.0, 5.0)
        f.box("bench_arm", "steel", 2.0, sgn * 88.0, 64.0, 68.0, 52.0, 6.0)
    f.box("bench_seat", "stone", 0.0, 0.0, 44.0, 48.0, 58.0, 190.0)
    f.box("bench_seat_bevel", "stone", 0.0, 0.0, 48.0, 49.0, 54.0, 186.0)
    f.box("bench_trim", "steel", 30.0, 0.0, 44.0, 49.0, 3.0, 190.0)
    for zc in (56.0, 68.0, 80.0, 92.0):
        f.boxc("bench_back", "steel", -30.0, 0.0, zc, 4.0, 176.0, 8.0)
    bump("benches")


def bench_try(clear, x, y, ref_z, facing_yaw, what):
    """Ground + clearance + build + claim for one bench. Returns True when built."""
    gz = ground_at(clear, x, y, ref_z)
    if gz is None:
        log(f"skip {what}: no ground at promenade level traced at ({x:.0f},{y:.0f})")
        return False
    x0, x1, y0, y1 = rot_aabb(x, y, facing_yaw, 34.0, 96.0)
    if not clear.is_clear(x0, x1, y0, y1, gz - 5.0, gz + 105.0, margin=20.0, what=what):
        return False
    bench(x, y, gz, facing_yaw)
    clear.claim(x0, x1, y0, y1, gz - 5.0, gz + 105.0)
    return True


# ------------------------------------------------------------------ River Walk walks
def build_rw_side(clear, side):
    """Lantern posts, spans and benches along one River Walk bank (side +1 outer, -1 island)."""
    bank = "outer" if side > 0 else "island"
    planned = rw_posts(side)
    built = {}                        # planned index -> (attach point, gz)
    for i, (th, x, y, nyaw) in enumerate(planned):
        if not (DP.RW_SITE[0] <= x <= DP.RW_SITE[1] and DP.RW_SITE[2] <= y <= DP.RW_SITE[3]):
            log(f"skip RW {bank} post theta {th:.1f}: outside RW_SITE ({x:.0f},{y:.0f})")
            continue
        gz = ground_at(clear, x, y, WALK_TOP)
        if gz is None:
            log(f"skip RW {bank} post theta {th:.1f}: no walkway-level ground traced at ({x:.0f},{y:.0f})")
            continue
        if rw_keepout(th, side, side * POST_OFF):
            log(f"skip RW {bank} post theta {th:.1f}: inside a stair/bridge/falls keep-out")
            continue
        if not clear.is_clear(x - 32.0, x + 32.0, y - 32.0, y + 32.0, gz - 5.0, gz + POST_TOP + 40.0,
                              margin=25.0, what=f"RW {bank} post theta {th:.1f}"):
            continue
        tangent = nyaw + 90.0
        attach = lantern_post(x, y, gz, tangent, bank)
        # claim only below the span-check height (gz+250): a full-height claim would block the cable
        # spans that attach to this post (see span_box_ok). The full-height check above already ran.
        clear.claim(x - 32.0, x + 32.0, y - 32.0, y + 32.0, gz - 5.0, gz + 240.0)
        built[i] = (attach, gz)
    n = len(planned)
    for i in range(n):
        j = (i + 1) % n
        if i not in built or j not in built:
            continue
        pa, gza = built[i]
        pb, gzb = built[j]
        if math.hypot(pb[0] - pa[0], pb[1] - pa[1]) > POST_PITCH * 1.6:
            continue
        if span_box_ok(clear, pa, pb, min(gza, gzb), 15.0, f"RW {bank} span theta {planned[i][0]:.1f}"):
            lantern_span(pa, pb)
    # benches midway between planned posts, facing the water
    for i, (th, x, y, nyaw) in enumerate(planned):
        th2 = planned[(i + 1) % n][0]
        step = (th2 - th) % 360.0
        thm = th + step / 2.0
        if rw_keepout(thm, side, side * BENCH_OFF):
            continue
        bx, by, bnyaw = DP.at(thm, side * BENCH_OFF)
        facing = bnyaw + 180.0 if side > 0 else bnyaw     # outer faces in to the water, island faces out to it
        bench_try(clear, bx, by, WALK_TOP, facing, f"RW {bank} bench theta {thm:.1f}")
    log(f"RW {bank}: {len(built)} of {len(planned)} planned posts built "
        f"({POST_PITCH:.0f} cm pitch, spaced by equal arc length round the loop)")


# ------------------------------------------------------------------ Neon canal promenades
def neon_post_xs(rect):
    x0, x1 = rect[0], rect[1]
    xs = []
    x = x0 + 400.0
    while x <= x1 - 350.0:
        xs.append(x)
        x += NEON_PITCH
    return xs


def build_neon_promenade(clear, rect):
    """Posts, spans and benches along one canal promenade rect (x0, x1, y0, y1)."""
    south = rect[3] <= 0.0
    post_y = rect[2] + NEON_POST_IN if south else rect[3] - NEON_POST_IN
    bench_y = rect[2] + NEON_BENCH_IN if south else rect[3] - NEON_BENCH_IN
    facing = 90.0 if south else 270.0          # toward the water band
    name = f"canal {'south' if south else 'north'} {rect[0]:.0f}..{rect[1]:.0f}"
    xs = neon_post_xs(rect)
    built = {}                                 # planned index -> (attach, gz)
    for i, x in enumerate(xs):
        if near_bridge_x(x):
            log(f"skip {name} post x {x:.0f}: inside a bridge span keep-out")
            continue
        gz = ground_at(clear, x, post_y, SIDEWALK_Z[0])
        if gz is None:
            log(f"skip {name} post x {x:.0f}: no promenade-level ground traced at y {post_y:.0f}")
            continue
        if not clear.is_clear(x - 32.0, x + 32.0, post_y - 32.0, post_y + 32.0, gz - 5.0, gz + POST_TOP + 40.0,
                              margin=25.0, what=f"{name} post x {x:.0f}"):
            continue
        attach = lantern_post(x, post_y, gz, 0.0, "neon")
        clear.claim(x - 32.0, x + 32.0, post_y - 32.0, post_y + 32.0, gz - 5.0, gz + 240.0)   # below span-check height, as on the River Walk
        built[i] = (attach, gz)
    for i in range(len(xs) - 1):
        if i not in built or i + 1 not in built:
            continue
        pa, gza = built[i]
        pb, gzb = built[i + 1]
        if pb[0] - pa[0] > NEON_PITCH * 1.6:
            continue
        if span_box_ok(clear, pa, pb, min(gza, gzb), 15.0, f"{name} span x {xs[i]:.0f}"):
            lantern_span(pa, pb)
    for i in range(len(xs) - 1):
        bx = (xs[i] + xs[i + 1]) / 2.0
        if near_bridge_x(bx):
            continue
        bench_try(clear, bx, bench_y, SIDEWALK_Z[0], facing, f"{name} bench x {bx:.0f}")
    log(f"{name}: {len(built)} of {len(xs)} planned posts built")


# ------------------------------------------------------------------ small canal bridges
def _is_water_at(x, y):
    h = trace_z(x, y, WATER_Z + 300.0, WATER_Z - 300.0)
    return h is None or WATER_Z - 6.0 <= h <= WATER_Z + 1.0


def _deck_top_at(lx):
    a = abs(lx)
    if a <= 500.0:
        return 67.0
    if a <= 750.0:
        return 45.0
    if a <= 1000.0:
        return 23.0
    return 1.0


def build_bridge(clear, span):
    """One small footbridge over the canal at a planned mid-block span, only where open water is
    traced under it and the span is clear. Deck steps 250 cm treads, 22 cm rises, flat crown;
    glass balustrade with steel posts and rails; globe lanterns on the crown; name plates."""
    x0, x1 = span
    bx = (x0 + x1) / 2.0
    name = f"canal bridge x {bx:.0f}"
    if not all(_is_water_at(bx, yy) for yy in (-600.0, 0.0, 600.0)):
        log(f"skip {name}: no open canal water traced under the span (job 71 has not cut it yet, "
            f"or the span is already bridged)")
        return False
    pa = ground_at(clear, bx, 1150.0, SIDEWALK_Z[0])
    pb = ground_at(clear, bx, -1150.0, SIDEWALK_Z[0])
    if pa is None or pb is None or abs(pa - pb) > 20.0:
        log(f"skip {name}: promenade landing not traced level at both banks ({pa}, {pb})")
        return False
    prom = (pa + pb) / 2.0
    bx0, bx1 = bx - 310.0, bx + 310.0
    if not clear.is_clear(bx0, bx1, -1280.0, 1280.0, WATER_Z - 70.0, prom + 330.0, margin=10.0, what=name):
        return False
    f = Frame(B, bx, 0.0, prom, yaw=90.0)     # lx runs along +y (across the canal), ly along -x (the width)
    segs = [(-1125.0, 250.0, 1.0), (-875.0, 250.0, 23.0), (-625.0, 250.0, 45.0), (-375.0, 250.0, 67.0),
            (0.0, 500.0, 67.0), (375.0, 250.0, 67.0), (625.0, 250.0, 45.0), (875.0, 250.0, 23.0), (1125.0, 250.0, 1.0)]
    for sgn in (-1, 1):                       # abutment masses on both banks, top just under the promenade
        f.box("bridge_abut", "granite", sgn * 1150.0, 0.0, WATER_Z - 60.0 - prom, -2.0, 250.0, 560.0)
    for clx in (-560.0, -280.0, 0.0, 280.0, 560.0):    # corbelled arch slabs under the deck (tops overlap the deck slabs)
        top = _deck_top_at(clx) - 20.0
        if top - 18.0 < WATER_Z - prom + 30.0:
            continue
        f.box("bridge_arch", "stone", clx, 0.0, top - 18.0, top, 340.0, 520.0)
    for clx, w, top in segs:
        f.box("bridge_deck", "stone", clx, 0.0, top - 26.0, top, w, 600.0)
        for sgn in (-1, 1):                   # glass balustrade panel + steel shoe on each edge
            f.box("bridge_glass", "glass", clx, sgn * 288.0, top + 14.0, top + 86.0, w - 10.0, 3.0)   # top meets the rail (top+90, r 3.2)
            f.box("bridge_shoe", "steel", clx, sgn * 288.0, top, top + 14.0, w, 10.0)
            f.box("bridge_fascia", "steel", clx, sgn * 300.0, top - 32.0, top - 26.0, w, 6.0)
    bounds = [-1250.0, -1000.0, -750.0, -500.0, -250.0, 0.0, 250.0, 500.0, 750.0, 1000.0, 1250.0]
    for lx in bounds:                         # balustrade posts at every tread boundary, both edges
        top = _deck_top_at(lx)
        for sgn in (-1, 1):
            f.cyl("bridge_post", "steel", lx, sgn * 288.0, top, top + 88.0, 3.0)
    for sgn in (-1, 1):                       # top rails following the steps (world segs between boundary points)
        rail = [(lx, sgn * 288.0, _deck_top_at(lx) + 90.0) for lx in bounds]
        for a, b in zip(rail, rail[1:]):
            f.seg("bridge_rail", "steel", a, b, 3.2, shadow=True)
    for lx in (-240.0, 240.0):                # crown lanterns: posts on the rail corners with paper globes
        for sgn in (-1, 1):
            f.cyl("bridge_lamp_post", "black", lx, sgn * 288.0, 67.0, 67.0 + 140.0, 3.5)
            f.cyl("bridge_lamp_collar", "brass", lx, sgn * 288.0, 67.0 + 136.0, 67.0 + 142.0, 4.6)
            f.ell("bridge_lamp", "bulb_warm", lx, sgn * 288.0, 67.0 + 158.0, 13.0, 13.0, 15.0)
            f.cyl("bridge_lamp_cap", "black", lx, sgn * 288.0, 67.0 + 140.0, 67.0 + 146.0, 5.0)
            f.cyl("bridge_lamp_cap", "black", lx, sgn * 288.0, 67.0 + 238.0, 67.0 + 242.0, 3.0)
            f.sph("bridge_lamp_finial", "brass", lx, sgn * 288.0, 67.0 + 244.0, 2.6)
    for sgn in (-1, 1):                       # name plates on the crown sides, text just off each face,
        f.box("bridge_plate", "dark_metal", 0.0, sgn * 305.0, 30.0, 62.0, 240.0, 8.0)   # readable from outside
        f.text("bridge_sign", "LANTERN BRIDGE", 0.0, sgn * 311.0, 46.0, 20.0, (255, 205, 150),
               yaw=-90.0 if sgn < 0 else 90.0)
    f.light("bridge_under", 0.0, 0.0, WATER_Z + 58.0 - prom, 20.0, 650.0)
    clear.claim(bx0, bx1, -1280.0, 1280.0, WATER_Z - 70.0, prom + 330.0)
    bump("bridges")
    log(f"{name}: built, crown z {prom + 67.0:.0f} over promenade z {prom:.0f}")
    return True


# ------------------------------------------------------------------ tea stall
def _planter(f, lx, ly):
    """A stone planter with soil, the real strap-leaf shrub and two small leaf clumps, standing on
    the frame's ground (z 0)."""
    f.box("stall_planter", "planter", lx, ly, -2.0, 56.0, 130.0, 46.0)
    f.box("stall_planter_rim", "dark_metal", lx, ly, 56.0, 62.0, 140.0, 54.0)
    f.box("stall_soil", "soil", lx, ly, 60.0, 63.0, 118.0, 36.0)
    f.mesh("stall_shrub", SHRUB_MESH, None, lx, ly, 63.0)
    f.ell("stall_shrub", "shrub", lx - 40.0, ly, 80.0, 18.0, 14.0, 14.0)
    f.ell("stall_shrub", "shrub", lx + 40.0, ly, 78.0, 16.0, 13.0, 12.0)


def _cafe_table(f, lx, ly, pot=False):
    """A round cafe table with cups on saucers (and a teapot on one), and two pedestal stools
    facing it. z is above the promenade; the stall floor slab top is 17, so the table base sits
    on the floor (embedded 2 cm)."""
    f.cyl("stall_table_base", "dark_metal", lx, ly, 15.0, 21.0, 26.0)
    f.cyl("stall_table_stem", "steel", lx, ly, 19.0, 89.0, 4.0)
    f.cyl("stall_table_top", "marble", lx, ly, 89.0, 93.0, 42.0)
    for sgn in (-1, 1):
        f.cyl("stall_saucer", "stone_white", lx + sgn * 14.0, ly + 10.0, 93.0, 94.0, 5.6)
        f.cyl("stall_cup", "stone_white", lx + sgn * 14.0, ly + 10.0, 94.0, 102.0, 4.2)
    if pot:
        f.ell("stall_teapot", "stone_white", lx, ly - 18.0, 100.0, 9.0, 9.0, 7.0)
        f.cyl("stall_teapot_lid", "stone_white", lx, ly - 18.0, 106.0, 108.0, 4.0)
        f.sph("stall_teapot_knob", "brass", lx, ly - 18.0, 109.5, 2.0)
        f.seg("stall_teapot_spout", "stone_white", (lx + 6.0, ly - 18.0, 100.0), (lx + 15.0, ly - 18.0, 107.0), 1.4)
        f.seg("stall_teapot_handle", "stone_white", (lx - 6.0, ly - 18.0, 101.0), (lx - 12.0, ly - 18.0, 106.0), 1.2)
        f.seg("stall_teapot_handle", "stone_white", (lx - 12.0, ly - 18.0, 106.0), (lx - 7.0, ly - 18.0, 108.0), 1.2)
    for dx, dy in ((0.0, 68.0), (0.0, -68.0)):
        f.cyl("stall_stool_base", "dark_metal", lx + dx, ly + dy, 15.0, 20.0, 20.0)
        f.cyl("stall_stool_post", "steel", lx + dx, ly + dy, 19.0, 61.0, 3.2)
        f.cyl("stall_stool_seat", "fabric_teal", lx + dx, ly + dy, 61.0, 67.0, 20.0)


def build_tea_stall(gz, cx, cy, yaw):
    """The tea stall at (cx, cy) turned yaw (front = +ly, toward the water), standing on the traced
    ground gz the caller sampled. Ground and clearance are checked by the caller."""
    f = Frame(B, cx, cy, gz, yaw=yaw)
    # plinth and floor slab (plinth buried 30 cm so the traced spread can't leave it floating)
    f.box("stall_plinth", "granite", 0.0, 40.0, -30.0, 10.0, 605.0, 575.0)
    f.box("stall_floor_border", "granite", 0.0, 307.5, 10.0, 17.0, 605.0, 40.0)
    f.box("stall_floor_border", "granite", 0.0, -227.5, 10.0, 17.0, 605.0, 40.0)
    f.box("stall_floor_border", "granite", -282.5, 40.0, 10.0, 17.0, 40.0, 495.0)
    f.box("stall_floor_border", "granite", 282.5, 40.0, 10.0, 17.0, 40.0, 495.0)
    f.box("stall_floor", "stone", 0.0, 40.0, 10.0, 17.0, 525.0, 495.0)
    f.box("stall_step", "granite", 0.0, 340.0, 0.0, 8.5, 605.0, 25.0)
    fl = 17.0                                 # floor top: everything below stands on it
    # corner posts and beams
    for sx in (-262.0, 262.0):
        for sy in (-118.0, 118.0):
            f.box("stall_post", "black", sx, sy, fl - 2.0, 276.0, 9.0, 9.0)
    f.box("stall_beam", "black", 0.0, 118.0, 262.0, 274.0, 540.0, 9.0)
    f.box("stall_beam", "black", 0.0, -118.0, 262.0, 274.0, 540.0, 9.0)
    # back wall: stone below, glass above, steel mullions on its front face
    f.box("stall_back", "stone_white", 0.0, -122.0, fl, 122.0, 530.0, 6.0)
    f.box("stall_back_glass", "glass", 0.0, -122.0, 122.0, 238.0, 530.0, 4.0)
    for lx in (-176.0, 0.0, 176.0):
        f.box("stall_mullion", "dark_metal", lx, -118.0, fl, 238.0, 6.0, 3.0)
    f.box("stall_back_trim", "dark_metal", 0.0, -118.0, 118.0, 126.0, 530.0, 3.0)
    # side walls: stone below, glass above
    for sx in (-265.0, 265.0):
        f.box("stall_side", "stone_white", sx, -30.0, fl, 92.0, 5.0, 180.0)
        f.box("stall_side_glass", "glass", sx, -30.0, 92.0, 238.0, 4.0, 180.0)
        f.box("stall_side_trim", "dark_metal", sx, -30.0, 88.0, 96.0, 6.0, 184.0)
    # front counter: dark body, stone top, steel slats on the front face, a lit strip under the top
    f.box("stall_counter", "dark_metal", 0.0, 108.0, fl, 96.0, 525.0, 56.0)
    f.box("stall_counter_top", "stone_white", 0.0, 112.0, 96.0, 103.0, 548.0, 74.0)
    for k in range(11):
        f.box("stall_slat", "steel", -240.0 + k * 48.0, 137.5, 30.0, 92.0, 5.0, 3.0)
    f.box("stall_glow", "counter_glow", 0.0, 138.0, 93.0, 95.0, 520.0, 2.0)
    # back shelf with tea urns and jars, cup rows on the counter, the real pastry case
    f.box("stall_shelf", "steel", 0.0, -92.0, 128.0, 132.0, 480.0, 30.0)
    for lx in (-180.0, 0.0, 180.0):     # shelf brackets back to the back wall face (ly -119)
        f.box("stall_bracket", "dark_metal", lx, -108.0, 108.0, 128.0, 6.0, 22.0)
    for ux in (-150.0, 150.0):
        f.cyl("stall_urn", "steel", ux, -92.0, 132.0, 168.0, 17.0)
        f.cyl("stall_urn_lid", "dark_metal", ux, -92.0, 168.0, 176.0, 18.0)
        f.sph("stall_urn_knob", "brass", ux, -92.0, 180.0, 4.5)
        f.box("stall_urn_tap", "brass", ux, -74.0, 140.0, 148.0, 5.0, 12.0)
    for jx in (-60.0, 0.0, 60.0):
        f.cyl("stall_jar", "glass", jx, -92.0, 132.0, 156.0, 8.0)
        f.cyl("stall_jar_lid", "dark_metal", jx, -92.0, 156.0, 159.0, 8.4)
    for k in range(6):
        f.cyl("stall_cup", "stone_white", 60.0 + k * 26.0, 122.0, 103.0, 111.0, 4.6)
    f.mesh("stall_case", PASTRY_MESH, None, -170.0, 112.0, 103.0, yaw=90.0)
    # crates and bottles in the back-left corner, on the floor
    f.box("stall_crate", "dark_metal", -215.0, -70.0, fl, fl + 34.0, 84.0, 56.0)
    f.box("stall_crate", "dark_metal", -210.0, -68.0, fl + 34.0, fl + 68.0, 76.0, 50.0)
    for k in range(3):
        f.cyl("stall_bottle", "glass", -232.0 + k * 22.0, -68.0, fl + 68.0, fl + 94.0, 6.0)
    # pitched glass canopy: two sloped panels (box +x along ly via yaw 90, pitch raises +x:
    # front panel +x is the eave so pitch is negative; back panel +x is the ridge so pitch positive)
    slope = math.degrees(math.atan2(55.0, 160.0))
    f.boxc("stall_roof", "glass", 0.0, 80.0, 302.5, 169.0, 610.0, 3.0, yaw=90.0, pitch=-slope)
    f.boxc("stall_roof", "glass", 0.0, -80.0, 302.5, 169.0, 610.0, 3.0, yaw=90.0, pitch=slope)
    for lx in (-200.0, 0.0, 200.0):
        f.boxc("stall_roof_bar", "steel", lx, 80.0, 306.5, 169.0, 7.0, 3.0, yaw=90.0, pitch=-slope)
        f.boxc("stall_roof_bar", "steel", lx, -80.0, 306.5, 169.0, 7.0, 3.0, yaw=90.0, pitch=slope)
    f.box("stall_ridge", "steel", 0.0, 0.0, 328.0, 336.0, 615.0, 14.0)
    f.box("stall_eave", "steel", 0.0, 160.0, 268.0, 278.0, 615.0, 12.0)
    f.box("stall_eave", "steel", 0.0, -160.0, 268.0, 278.0, 615.0, 12.0)
    # hanging sign board under the front eave, on two short rods into the eave beam, text on its
    # front (water) face; the board's back edge (ly 147) clears the counter slats (front face 139)
    f.box("stall_sign", "black", 0.0, 152.0, 236.0, 272.0, 430.0, 10.0)
    for lx in (-150.0, 150.0):
        f.cyl("stall_sign_rod", "steel", lx, 158.0, 270.0, 277.0, 1.6)
    f.text("stall_sign", "THE LANTERN TEA STALL", 0.0, 159.0, 254.0, 28.0, (255, 220, 170), yaw=90.0)
    # menu board flat on the right section of the counter front, proud of the steel slats
    f.box("stall_menu", "black", 170.0, 141.5, 34.0, 90.0, 160.0, 4.0)
    f.text("stall_menu", "TEA - BROTH - RICE", 170.0, 144.0, 62.0, 13.0, (255, 220, 170), yaw=90.0)
    # three paper lanterns hanging from the sign board's bottom edge, clear of its lettering
    for lx in (-180.0, 0.0, 180.0):
        f.cyl("stall_drop", "black", lx, 152.0, 228.0, 237.0, 1.2)
        f.cyl("stall_cap", "black", lx, 152.0, 224.0, 228.0, 4.5)
        f.ell("stall_lantern", "bulb_warm", lx, 152.0, 212.0, 13.0, 13.0, 11.0)
        f.cyl("stall_tassel", "black", lx, 152.0, 198.0, 202.0, 0.5)
        f.ell("stall_tassel", "bulb_amber", lx, 152.0, 196.0, 1.6, 1.6, 2.0)
    # cafe tables on the floor in front, planters on the promenade flanking the stall, one light inside
    _cafe_table(f, -150.0, 245.0, pot=True)
    _cafe_table(f, 150.0, 245.0)
    _planter(f, -380.0, 60.0)
    _planter(f, 380.0, 60.0)
    f.light("stall_light", 0.0, 20.0, 210.0, 28.0, 800.0)
    bump("tea_stall")


def try_tea_stall(clear):
    """Try the five promenade candidates in order; build at most one tea stall."""
    for cx, cy, yaw in TEA_CANDIDATES:
        if not any(r[0] - 350.0 <= cx <= r[1] + 350.0 and r[2] <= cy <= r[3] for r in PROMENADE_RECTS):
            log(f"tea stall candidate ({cx:.0f},{cy:.0f}): centre not in a canal promenade rect, not tried")
            continue
        if near_bridge_x(cx):
            log(f"tea stall candidate ({cx:.0f},{cy:.0f}): inside a bridge span keep-out, not tried")
            continue
        f0 = Frame(B, cx, cy, 0.0, yaw=yaw)
        samples = []
        ok = True
        for lx, ly in ((0.0, 0.0), (-280.0, -140.0), (280.0, -140.0), (-280.0, 300.0), (280.0, 300.0), (0.0, -235.0)):
            px, py = f0.world(lx, ly)
            z = clear.ground(px, py)
            samples.append(z)
            if z is None or abs(z - SIDEWALK_Z[0]) > 50.0:
                log(f"tea stall candidate ({cx:.0f},{cy:.0f}): no flat promenade ground at ({px:.0f},{py:.0f}) ({z})")
                ok = False
        if not ok or max(samples) - min(samples) > 30.0:
            log(f"tea stall candidate ({cx:.0f},{cy:.0f}): ground spread too big ({samples}), not tried")
            continue
        gz = samples[0]
        # footprint: lx -450..450 (planters at +-380 with their 140 cm rim), ly -255..355 (plinth back edge
        # to the step in front of the tables), the whole thing from the buried plinth to the roof ridge
        corners = [Frame(B, cx, cy, gz, yaw=yaw).world(lx, ly) for lx in (-450.0, 450.0) for ly in (-255.0, 355.0)]
        x0, x1 = min(c[0] for c in corners), max(c[0] for c in corners)
        y0, y1 = min(c[1] for c in corners), max(c[1] for c in corners)
        if not clear.is_clear(x0, x1, y0, y1, gz - 35.0, gz + 360.0, margin=20.0,
                              what=f"tea stall at ({cx:.0f},{cy:.0f})"):
            continue
        build_tea_stall(gz, cx, cy, yaw)
        clear.claim(x0, x1, y0, y1, gz - 35.0, gz + 360.0)
        log(f"tea stall: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, ground z {gz:.1f}")
        return True
    log("tea stall: no candidate spot was clear and flat; no stall built this run")
    return False


# ------------------------------------------------------------------ run
def destroy_own():
    n = 0
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            n += 1
    log(f"destroyed {n} existing {P}* actors from earlier runs (own prefix only)")
    bump("destroyed", n)


def run():
    load_plan()
    load_materials()
    destroy_own()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    for span in mid_bridge_spans():
        build_bridge(clear, span)
    # the tea stall before the canal posts/benches: its candidates sit midway between planned posts,
    # so the posts still fit clear of its claim, while a bench at its centre would always block it
    try_tea_stall(clear)
    build_rw_side(clear, +1)
    build_rw_side(clear, -1)
    for rect in PROMENADE_RECTS:
        build_neon_promenade(clear, rect)
    B.flush()
    log(f"done: {CNT.get('posts_outer', 0)} outer-bank posts, {CNT.get('posts_island', 0)} island posts, "
        f"{CNT.get('posts_neon', 0)} canal posts, {CNT.get('lantern_spans', 0)} lantern spans "
        f"({CNT.get('paper_lanterns', 0)} paper, {CNT.get('glass_lanterns', 0)} glass lanterns), "
        f"{CNT.get('benches', 0)} benches, {CNT.get('bridges', 0)} bridges, {CNT.get('tea_stall', 0)} tea stall, "
        f"{CNT.get('lights', 0)} point lights, {CNT.get('signs', 0)} signs, {CNT.get('instances', 0)} instanced pieces "
        f"in {CNT.get('ism_actors', 0)} actors; clearance skipped {clear.skipped} spot(s)")


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        log("ERROR:\n" + traceback.format_exc())
    finally:
        if B.q or B.texts or B.lights:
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
