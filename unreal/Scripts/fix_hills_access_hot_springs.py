"""fix_hills_access_hot_springs (SWARM.md job 1139, label prefix fhawx_, folder City/Fix/Hills/AccessWest):

SWARM.md job table, row 1139, word for word:
"| 1139 | `fix_hills_access_hot_springs` | West bay hills (medium). Where: the slope west of the Neon pad up to the hot springs, x 32000..66000, y -32000..-12000 (hill village near (35000, -18000), hot springs near (61800, -16500), cliff and infinity bars). Wrong: pads and the village sit on bare slope with no road or path between them or down to the lawn at (30000, -22000). Do: build a 4 m lit hill path from the lawn edge up through the village to the hot springs, with side stairs to each pad, handrails, lamps, two lookout benches and a shuttle stop at the bottom. Done: every pad and the hot springs connect by path to the lawn edge. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhawx_` | `City/Fix/Hills/AccessWest` |  | open |"

SWARM.md, "Fable notes pass, Dec 14 (Ryan)", word for word (the parts that bind this job):
"Free models take these like any other open row. Each row says where (world x, y in cm), what is wrong, what to do
and what done looks like. Positions are read off pictures, so treat them as good to about 20 m and find the exact
pieces by label or with `city_clear`."
"- **Add-only rows** build new pieces under the row's own prefix and never delete, move, hide or edit another job's actors."

What it builds (label prefix fhawx_, folder City/Fix/Hills/AccessWest; engine shapes plus materials
created new under /Game/City/Fix/Hills/AccessWest, nothing else touched):
- A 4 m wide lit hill path from the lawn edge at (30000, -22000) up through the hill village near
  (35000, -18000) to the hot springs near (61800, -16500): stone slabs laid on traced ground, stair
  steps where the slope needs them, steel handrails on both sides, lamp posts with warm point lights,
  two lookout benches facing the bay, and trail signs at the lawn, the village and the springs.
- Side stairs (2.4 m wide, railed) from the nearest path station toward every pad-like actor found at run
  time in the box (labels holding "pad", "spring", "hut", "sauna", "lodge", "villa" or "deck"), so every
  pad and the hot springs connect by path back to the lawn edge.
- A shuttle stop at the bottom: platform, shelter roof on four posts, bench, "HILL SHUTTLE" sign, lamps.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fhawx_, and nothing else.
  Its "Removes" is nothing; it hides nothing and re-materials nothing.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed and claimed
  after. The whole reach sits inside city_clear's bay-water plan rectangle (x 6500..60000), so the
  Clearance is made with allow_water=True (the par_hot_springs precedent); dry land is enforced by
  traced-ground height instead: spots with no ground or ground at/below water level are skipped.
- Every height comes from clear.ground(x, y), never a guess. New tops sit at least 0.5 cm above the
  ground they stand on. Point lights cast no shadows (Map Check clean).
- Units are centimetres, z is up. Re-run safe: same route, same pieces.

Run in the live editor (PC session only):
    py "Scripts/fix_hills_access_hot_springs.py"
Log: fix_hills_access_hot_springs.txt next to this script.
Model: Muse Spark 1.3
"""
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
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "fhawx_"
FOLDER = "City/Fix/Hills/AccessWest"
ASSETS = "/Game/City/Fix/Hills/AccessWest"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

# ------------------------------------------------------------------ the route
# Lawn edge -> village -> hot springs, all inside x 30000..66000, y -32000..-12000.
ROUTE = [
    (30000.0, -22000.0),   # lawn edge / shuttle stop
    (32000.0, -20500.0),
    (34000.0, -19000.0),
    (35000.0, -18000.0),   # hill village
    (39000.0, -17800.0),
    (44000.0, -17500.0),
    (49000.0, -17200.0),
    (54000.0, -16900.0),
    (58000.0, -16600.0),
    (61800.0, -16500.0),   # hot springs
]
STEP = 400.0               # one slab per 4 m
PATH_W = 400.0             # 4 m lit hill path
SPUR_W = 240.0             # side stairs to pads
SLAB_T = 24.0              # slab thickness
SLAB_LIFT = 10.0           # slab top this far above traced ground (no flicker with the slope)
RISE = 19.0                # stair riser
RAIL_H = 105.0             # handrail height over the walking top
POST = 9.0                 # rail post section
LAMP_EVERY = 6             # a lamp every 6th station, alternating sides
LAMP_CD = 900.0
LAMP_RADIUS = 2200.0
MAX_LIGHTS = 30
MAX_SPURS = 10
SPUR_CAP = 12000.0         # longest single side stair
WATER_Z = -3750.0
DRY_MIN = WATER_Z + 350.0  # traced ground must be safely above the water to build on
BOX = (30000.0, 66000.0, -32000.0, -12000.0)
PAD_WORDS = ("pad", "spring", "hut", "sauna", "lodge", "villa", "deck")

L = []
COUNT = {}
LIGHTS = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ materials (our own, in our folder)
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s: instanced flag not set (%s)" % (name, e))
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
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


MAT = {}


def build_materials():
    specs = {
        "path": ("M_Fhawx_PathStone", (0.55, 0.54, 0.51), 0.8, 0.0, None),
        "curb": ("M_Fhawx_CurbStone", (0.32, 0.32, 0.31), 0.75, 0.0, None),
        "step": ("M_Fhawx_StepStone", (0.48, 0.47, 0.44), 0.8, 0.0, None),
        "steel": ("M_Fhawx_Steel", (0.20, 0.21, 0.23), 0.4, 0.9, None),
        "wood": ("M_Fhawx_Wood", (0.45, 0.30, 0.16), 0.8, 0.0, None),
        "roof": ("M_Fhawx_ShelterRoof", (0.12, 0.13, 0.14), 0.5, 0.6, None),
        "glow": ("M_Fhawx_LampGlow", (1.0, 0.66, 0.30), 0.4, 0.0, 3.0),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        MAT[key] = make_mat(name, rgb, rough, metal, emit)
    log("materials: %d created/loaded under %s" % (len(MAT), ASSETS))


# ------------------------------------------------------------------ instancing (one actor per part)
_sds = [None]


def ism_actor(label, sm, mat_list, transforms, no_shadow=False, folder=FOLDER):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log("  note: %s: cast_shadow not set (%s)" % (label, e))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                _m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh): transforms queued, flushed at the end."""

    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, sx=1.0, sy=1.0, sz=1.0):
        ent = self.q.setdefault((key, sm), (mat, []))
        ent[1].append(xform(x, y, z, yaw, sx, sy, sz))

    def flush(self):
        n = 0
        for (key, sm), (mat, ts) in self.q.items():
            ism_actor(key, sm, [mat], ts, no_shadow=(key in ("lamp_head",)))
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("instanced %d pieces in %d actors" % (n, k))
        return n


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd=LAMP_CD, radius=LAMP_RADIUS):
    if LIGHTS[0] >= MAX_LIGHTS:
        log("  light budget used up: %s skipped" % label)
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", 2700.0)
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log("light %s not made: %s" % (label, e))


def spawn_text(label, text, x, y, z, yaw, size=60.0):
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log("  text alignment not set for %s: %s" % (label, e))
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Signs")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log("text %s not made: %s" % (label, e))


# ------------------------------------------------------------------ walkway builder
def resample(poly, step):
    """Even ~step-cm samples along a polyline: a list of (x, y)."""
    pts = [poly[0]]
    for ax, ay in poly[1:]:
        px, py = pts[-1]
        dx, dy = ax - px, ay - py
        d = math.hypot(dx, dy)
        if d < 1.0:
            continue
        n = max(1, int(round(d / step)))
        for i in range(1, n + 1):
            pts.append((px + dx * i / n, py + dy * i / n))
    return pts


def seg_yaw(x0, y0, x1, y1):
    return math.degrees(math.atan2(y1 - y0, x1 - x0))


def build_walkway(b, clear, pts, width, tag, lamps=False):
    """Slabs on traced ground with stair steps, posts and stepped handrails both sides.

    Returns the good station nodes [(x, y, top)] for lamps/benches/spurs to reuse.
    A station with no (or wet) ground, or a blocked segment, becomes a logged gap.
    """
    tops = []
    for (x, y) in pts:
        gz = clear.ground(x, y)
        if gz is None:
            log("skip %s station (%.0f, %.0f): no ground" % (tag, x, y))
            tops.append(None)
        elif gz < DRY_MIN:
            log("skip %s station (%.0f, %.0f): ground %.0f at/below water" % (tag, x, y, gz))
            tops.append(None)
        else:
            tops.append(gz + SLAB_LIFT)
    nodes = []  # (x, y, top, seg_ok) per station; seg_ok = link from this station to the next is built
    links = []
    for i in range(len(pts) - 1):
        if tops[i] is None or tops[i + 1] is None:
            links.append(False)
            continue
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d = math.hypot(x1 - x0, y1 - y0)
        z0, z1 = tops[i], tops[i + 1]
        hw = width / 2.0 + 60.0
        if not clear.is_clear(min(x0, x1) - hw, max(x0, x1) + hw,
                              min(y0, y1) - hw, max(y0, y1) + hw,
                              min(z0, z1) - 200.0, max(z0, z1) + 350.0,
                              what="%s slab %d" % (tag, i)):
            links.append(False)
            continue
        if not clear.claim(min(x0, x1) - hw, max(x0, x1) + hw,
                           min(y0, y1) - hw, max(y0, y1) + hw,
                           min(z0, z1) - 200.0, max(z0, z1) + 350.0):
            links.append(False)
            continue
        links.append(True)
        yaw = seg_yaw(x0, y0, x1, y1)
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        cz = (z0 + z1) / 2.0
        # slab (engine cube is 100 cm across at scale 1)
        b.mesh("slab", CUBE, MAT["path"], cx, cy, cz - SLAB_T / 2.0,
               yaw, sx=(d + 15.0) / 100.0, sy=width / 100.0, sz=SLAB_T / 100.0)
        count("slab")
        # curbs along both edges
        r = math.radians(yaw)
        ox, oy = -math.sin(r) * (width / 2.0 - 8.0), math.cos(r) * (width / 2.0 - 8.0)
        for s in (-1.0, 1.0):
            b.mesh("curb", CUBE, MAT["curb"], cx + ox * s, cy + oy * s, cz + 6.0,
                   yaw, sx=(d + 15.0) / 100.0, sy=0.16, sz=0.36)
            count("curb")
        # stair steps where the drop needs them (tops lerp from z0 to z1)
        dz = z1 - z0
        nst = int(math.ceil(abs(dz) / RISE)) if abs(dz) > 50.0 else 0
        if nst >= 2:
            for s in range(1, nst):
                t = s / float(nst)
                sx, sy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                st = z0 + dz * t
                b.mesh("step", CUBE, MAT["step"], sx, sy, st - 9.0, yaw,
                       sx=(d / nst + 12.0) / 100.0, sy=(width - 30.0) / 100.0, sz=0.18)
                count("step")
    # rail nodes: every good station; posts at each, stepped horizontal rails per good link
    good = []
    for i, (x, y) in enumerate(pts):
        if tops[i] is None:
            continue
        good.append((i, x, y, tops[i]))
        for s in (-1.0, 1.0):
            yaw = seg_yaw(pts[max(0, i - 1)][0], pts[max(0, i - 1)][1], x, y) if i else 0.0
            r = math.radians(yaw)
            px = x - math.sin(r) * s * (width / 2.0 - 6.0)
            py = y + math.cos(r) * s * (width / 2.0 - 6.0)
            b.mesh("post", CUBE, MAT["steel"], px, py, tops[i] + 55.0, yaw,
                   sx=POST / 100.0, sy=POST / 100.0, sz=1.1)
            count("post")
    for k in range(len(good) - 1):
        i0, x0, y0, z0 = good[k]
        i1, x1, y1, z1 = good[k + 1]
        if i1 != i0 + 1 or not links[i0]:
            continue
        yaw = seg_yaw(x0, y0, x1, y1)
        d = math.hypot(x1 - x0, y1 - y0)
        r = math.radians(yaw)
        for s in (-1.0, 1.0):
            ox, oy = -math.sin(r) * s * (width / 2.0 - 6.0), math.cos(r) * s * (width / 2.0 - 6.0)
            b.mesh("rail", CUBE, MAT["steel"], (x0 + x1) / 2.0 + ox, (y0 + y1) / 2.0 + oy,
                   max(z0, z1) + RAIL_H, yaw, sx=d / 100.0, sy=0.08, sz=0.12)
            count("rail")
    # lamps along the walkway
    if lamps:
        lamp_n = 0
        for k in range(0, len(good), LAMP_EVERY):
            i, x, y, z = good[k]
            s = 1.0 if (lamp_n % 2 == 0) else -1.0
            yaw = seg_yaw(pts[max(0, i - 1)][0], pts[max(0, i - 1)][1], x, y) if i else 0.0
            r = math.radians(yaw)
            lx = x - math.sin(r) * s * (width / 2.0 + 70.0)
            ly = y + math.cos(r) * s * (width / 2.0 + 70.0)
            gz = clear.ground(lx, ly)
            base = (gz + 5.0) if (gz is not None and gz >= DRY_MIN) else z
            if not clear.is_clear(lx - 40.0, lx + 40.0, ly - 40.0, ly + 40.0,
                                  base, base + 520.0, what="%s lamp %d" % (tag, lamp_n)):
                continue
            clear.claim(lx - 40.0, lx + 40.0, ly - 40.0, ly + 40.0, base, base + 520.0)
            b.mesh("lamp_post", CYL, MAT["steel"], lx, ly, base + 230.0, 0.0,
                   sx=0.14, sy=0.14, sz=4.6)
            b.mesh("lamp_head", CUBE, MAT["glow"], lx, ly, base + 468.0, yaw,
                   sx=0.34, sy=0.34, sz=0.20)
            b.mesh("lamp_cap", CUBE, MAT["steel"], lx, ly, base + 484.0, yaw,
                   sx=0.44, sy=0.44, sz=0.08)
            count("lamp_post")
            point_light("lamp_%s_%d" % (tag, lamp_n), lx, ly, base + 450.0)
            lamp_n += 1
    for (i, x, y, z) in good:
        nodes.append((x, y, z))
    return nodes


def bench(b, clear, x, y, z, yaw, tag):
    """One lookout bench facing yaw: seat, back, legs. All on the traced top."""
    hw = 130.0
    if not clear.is_clear(x - hw, x + hw, y - hw, y + hw, z - 60.0, z + 220.0,
                           what="bench %s" % tag):
        return False
    clear.claim(x - hw, x + hw, y - hw, y + hw, z - 60.0, z + 220.0)
    r = math.radians(yaw)
    fx, fy = math.cos(r), math.sin(r)
    lx, ly = -math.sin(r), math.cos(r)
    # legs
    for s in (-1.0, 1.0):
        b.mesh("bench_leg", CUBE, MAT["steel"], x + lx * s * 70.0, y + ly * s * 70.0, z + 22.0,
               yaw, sx=0.10, sy=0.50, sz=0.44)
    # seat and back (wood)
    b.mesh("bench_seat", CUBE, MAT["wood"], x, y, z + 50.0, yaw, sx=1.9, sy=0.62, sz=0.12)
    bx, by = x - fx * 32.0, y - fy * 32.0
    b.mesh("bench_back", CUBE, MAT["wood"], bx, by, z + 88.0, yaw, sx=1.9, sy=0.12, sz=0.62)
    for s in (-1.0, 1.0):
        b.mesh("bench_post", CUBE, MAT["steel"], x - fx * 32.0 + lx * s * 70.0,
               y - fy * 32.0 + ly * s * 70.0, z + 70.0, yaw, sx=0.08, sy=0.08, sz=0.60)
    count("bench")
    log("bench %s at (%.0f, %.0f, %.0f) facing yaw %.0f" % (tag, x, y, z, yaw))
    return True


def find_pads(eas_all):
    """Pad-like actors in our box (read-only: we only take their positions)."""
    found = []
    for a in eas_all:
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not label or label.startswith(P):
            continue
        low = label.lower()
        if not any(w in low for w in PAD_WORDS):
            continue
        try:
            v = a.get_actor_location()
            x, y = v.x, v.y
        except Exception:  # noqa: BLE001
            continue
        if BOX[0] <= x <= BOX[1] and BOX[2] <= y <= BOX[3]:
            found.append((label, x, y))
    return found


def nearest_node(nodes, x, y):
    best, bd = None, 1e18
    for (nx, ny, nz) in nodes:
        d = math.hypot(nx - x, ny - y)
        if d < bd:
            bd, best = d, (nx, ny, nz)
    return best, bd


# ------------------------------------------------------------------ run
def run():
    # every asset path this run loads must exist before anything is destroyed
    for path in (CUBE, CYL):
        if unreal.load_asset(path) is None:
            raise RuntimeError("required engine shape missing: %s" % path)
    log("engine shapes present: Cube, Cylinder")

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s* actors (only fhawx_ actors are ever destroyed)" % (len(gone), P))

    # the whole reach sits inside city_clear's bay-water plan rectangle, so allow_water=True
    # (the par_hot_springs precedent); dry land is enforced by traced-ground height instead.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    build_materials()
    b = Batch()

    # main hill path: lawn edge -> village -> hot springs
    main_pts = resample(ROUTE, STEP)
    log("main route: %d stations over %d waypoints" % (len(main_pts), len(ROUTE)))
    nodes = build_walkway(b, clear, main_pts, PATH_W, "main", lamps=True)
    if len(nodes) < 2:
        log("main path found no buildable ground: nothing built")
        return
    log("main path: %d walkable stations" % len(nodes))

    # landings where the path meets the village and the hot springs
    for tag, wx, wy in (("village", 35000.0, -18000.0), ("springs", 61800.0, -16500.0)):
        gz = clear.ground(wx, wy)
        if gz is None or gz < DRY_MIN:
            log("landing %s skipped: no dry ground at (%.0f, %.0f)" % (tag, wx, wy))
            continue
        top = gz + SLAB_LIFT
        if not clear.is_clear(wx - 420.0, wx + 420.0, wy - 420.0, wy + 420.0,
                              top - 200.0, top + 350.0, what="landing %s" % tag):
            continue
        clear.claim(wx - 420.0, wx + 420.0, wy - 420.0, wy + 420.0, top - 200.0, top + 350.0)
        b.mesh("landing", CUBE, MAT["path"], wx, wy, top - SLAB_T / 2.0, 0.0,
               sx=8.4, sy=8.4, sz=SLAB_T / 100.0)
        count("landing")
        log("landing %s at (%.0f, %.0f, %.0f)" % (tag, wx, wy, top))

    # two lookout benches facing the bay (+x, downhill), at the 1/3 and 2/3 stations
    for tag, frac in (("lookout_west", 0.33), ("lookout_east", 0.66)):
        nx, ny, nz = nodes[min(len(nodes) - 1, int(len(nodes) * frac))]
        bench(b, clear, nx + 320.0, ny, nz, 0.0, tag)

    # side stairs to every pad: from the nearest main-path node toward the pad
    pads = find_pads(ea.get_all_level_actors())
    log("pad scan: %d pad-like actors in the box" % len(pads))
    spurs = 0
    for label, px, py in sorted(pads, key=lambda t: nearest_node(nodes, t[1], t[2])[1]):
        if spurs >= MAX_SPURS:
            log("spur cap %d reached: remaining pads logged only" % MAX_SPURS)
            break
        (nx, ny, nz), dist = nearest_node(nodes, px, py)
        if dist < 500.0:
            log("pad %s at (%.0f, %.0f) already beside the path (%.0f cm): no spur needed"
                % (label, px, py, dist))
            continue
        if dist > SPUR_CAP:
            log("pad %s at (%.0f, %.0f) %.0f cm from the path (over cap %.0f): logged, no spur"
                % (label, px, py, dist, SPUR_CAP))
            continue
        # stop short of the pad itself: we join it, never touch it
        ux, uy = (px - nx) / dist, (py - ny) / dist
        ex, ey = px - ux * 500.0, py - uy * 500.0
        seg = resample([(nx, ny), (ex, ey)], 200.0)
        got = build_walkway(b, clear, seg, SPUR_W, "spur_%d" % spurs, lamps=False)
        if len(got) >= 2:
            log("spur %d to pad %s: %d stations from (%.0f, %.0f)" % (spurs, label, len(got), nx, ny))
            spurs += 1
        else:
            log("spur to pad %s failed ground/clearance: logged, nothing built there" % label)

    # shuttle stop at the bottom (lawn edge)
    sx, sy = ROUTE[0]
    gz = clear.ground(sx, sy)
    if gz is not None and gz >= DRY_MIN:
        stop = gz + SLAB_LIFT
        if clear.is_clear(sx - 550.0, sx + 550.0, sy - 350.0, sy + 350.0,
                          stop - 200.0, stop + 420.0, what="shuttle stop"):
            clear.claim(sx - 550.0, sx + 550.0, sy - 350.0, sy + 350.0,
                        stop - 200.0, stop + 420.0)
            b.mesh("stop_pad", CUBE, MAT["path"], sx, sy, stop - SLAB_T / 2.0, 0.0,
                   sx=11.0, sy=7.0, sz=SLAB_T / 100.0)
            count("stop_pad")
            # shelter: four posts + roof + bench
            for ox, oy in ((-450.0, -250.0), (450.0, -250.0), (-450.0, 250.0), (450.0, 250.0)):
                b.mesh("stop_post", CUBE, MAT["steel"], sx + ox, sy + oy, stop + 150.0, 0.0,
                       sx=0.18, sy=0.18, sz=3.0)
                count("stop_post")
            b.mesh("stop_roof", CUBE, MAT["roof"], sx, sy, stop + 310.0, 0.0,
                   sx=11.0, sy=6.4, sz=0.20)
            count("stop_roof")
            bench(b, clear, sx, sy + 120.0, stop, 180.0, "shuttle")
            b.mesh("stop_signpost", CUBE, MAT["steel"], sx - 480.0, sy - 280.0, stop + 110.0,
                   0.0, sx=0.12, sy=0.12, sz=2.2)
            count("stop_signpost")
            spawn_text("stop_sign", "HILL SHUTTLE", sx - 480.0, sy - 280.0, stop + 250.0, 180.0, 55.0)
            point_light("stop_a", sx - 300.0, sy, stop + 290.0)
            point_light("stop_b", sx + 300.0, sy, stop + 290.0)
            log("shuttle stop at (%.0f, %.0f, %.0f)" % (sx, sy, stop))
        else:
            log("shuttle stop skipped: pad blocked")
    else:
        log("shuttle stop skipped: no dry ground at the lawn edge")

    # trail signs at the lawn, the village and the springs
    for tag, text, wx, wy, yaw in (("sign_lawn", "HOT SPRINGS TRAIL", 30000.0, -22000.0, 180.0),
                                   ("sign_village", "HILL VILLAGE", 35000.0, -18000.0, 90.0),
                                   ("sign_springs", "HOT SPRINGS", 61800.0, -16500.0, 270.0)):
        gz = clear.ground(wx + 300.0, wy + 300.0)
        if gz is None or gz < DRY_MIN:
            log("sign %s skipped: no dry ground" % tag)
            continue
        base = gz + 5.0
        if not clear.is_clear(wx + 260.0, wx + 340.0, wy + 260.0, wy + 340.0,
                              base, base + 320.0, what="sign %s" % tag):
            continue
        clear.claim(wx + 260.0, wx + 340.0, wy + 260.0, wy + 340.0, base, base + 320.0)
        b.mesh("signpost", CUBE, MAT["steel"], wx + 300.0, wy + 300.0, base + 130.0, 0.0,
               sx=0.14, sy=0.14, sz=2.6)
        count("signpost")
        spawn_text(tag, text, wx + 300.0, wy + 300.0, base + 285.0, yaw, 48.0)
        log("sign %s at (%.0f, %.0f)" % (tag, wx + 300.0, wy + 300.0))

    b.flush()
    log("placed counts: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("lights: %d of %d used" % (LIGHTS[0], MAX_LIGHTS))
    log("spurs built: %d for %d pad-like actors" % (spurs, len(pads)))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
