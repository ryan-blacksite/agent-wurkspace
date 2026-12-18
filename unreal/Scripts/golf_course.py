"""golf_course: 18-hole golf course on the `golf` attraction site (job 1182).

SWARM.md row 1182, word for word:
"| 1182 | `golf_course` | Golf course (invented name) on the `golf` site: 18 holes, par 72, real
lengths (140-560 m): shaped ground built as meshes over the land (no landscape edits), tees, fairways,
rough, bunkers, greens with cups and flags, water hazards and an island green, cart paths and yardage
markers, every surface tagged for the golf system (WurkFairway, WurkRough, WurkSand, WurkGreen,
WurkWater; WurkGolfTee with `hole:<n>` and `par:<p>`; WurkGolfCup with `hole:<n>`). | `glfx_` |
`City/Attractions/Golf/Course` | 1162 | open |"

What it builds (label prefix glfx_, folder City/Attractions/Golf/Course):
- The AZURE PALMS GOLF CLUB on the `golf` rectangle from unreal/Scripts/attractions_sites.json
  (job 1162; falls back to its first golf candidate when the json is missing): a new-ground platform
  over open water (base slab + skirt walls, no landscape edits), 18 holes in parallel corridors
  running the 700 m way, alternating direction, par 72 with real tee-to-cup lengths 150-540 m.
- Per hole: a tee box (own actor tagged WurkGolfTee + hole:<n> + par:<p>), a kinked fairway routed
  around the lakes (WurkFairway), a green with collar (WurkGreen), 2-4 sand bunkers with stone rims
  (WurkSand), a cup disc (own actor tagged WurkGolfCup + hole:<n>) with a flagstick and pennant,
  a yardage sign (hole/par/metres), 100/150/200 m marker posts, a bench, a cart path with bridges
  over crossed water, and flanking rough mounds (WurkRough).
- Water hazards (WurkWater): two lakes forcing carries on holes 3/4 and 7/8, a pond guarding the
  10th green, and an island green on the par-3 17th. Stone rims ring every water rect.
- Rough base slab over the whole site (WurkRough), tree lines between corridors (palms/shrubs),
  rocks round the lakes, and a staging pad with carts and the club gate sign by the 1st tee.
- The golf plugin (WurkitGolf) reads the tags: E at a tee starts the hole, the ball rolls per lie,
  water drops, cups capture, par comes from the tee tags. Nothing here animates; the plugin does.
- Add-only: at the start only glfx_ actors are destroyed. The site rect is checked clear first
  (atsx_ site markers are ignored); anything else in the way stops the run.

Run in the live editor (PC session only):
    py "Scripts/golf_course.py"
Log: golf_course.txt next to this script. Safe to re-run: it destroys every glfx_ actor first
(after all assets load and the layout validates, so a missing asset stops nothing built) and
rebuilds the same course. Units are cm, z is up.

Model: Muse Spark 1.3
"""

import json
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

P = "glfx_"
FOLDER = "City/Attractions/Golf/Course"
ASSETS = "/Game/City/Attractions/Golf/Course"
COURSE_NAME = "AZURE PALMS GOLF CLUB"

WATER_Z = -3750.0
FALLBACK_RECT = (-280000.0, -150000.0, -100000.0, -30000.0)
SITE_JSON = os.path.join(HERE, "attractions_sites.json")

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
WATER_MAT = "/Game/City/Plazas/M_PLZ_Water"
PALM_MESH = "/Game/Exterior/Props/SM_ext_palm"
SHRUB_MESH = "/Game/Exterior/Props/SM_ext_shrub"
ROCK1 = "/Game/Bay/TerrainDetail/SM_Terrx_Rock1"
ROCK2 = "/Game/Bay/TerrainDetail/SM_Terrx_Rock2"

# (hole, par, tee-to-cup metres-ish in cm). Out 37 + in 35 = 72.
HOLES = [(1, 4, 32000), (2, 3, 16500), (3, 5, 48000), (4, 4, 35000),
         (5, 5, 47000), (6, 3, 18500), (7, 5, 51000), (8, 4, 38000),
         (9, 4, 33000), (10, 4, 34000), (11, 3, 15000), (12, 5, 49500),
         (13, 4, 36500), (14, 4, 30000), (15, 3, 17500), (16, 4, 41000),
         (17, 3, 16000), (18, 5, 54000)]
# Dogleg lateral offset at the 55% kink, cm (+ east). Par 3s play straight.
OFFS = {1: 800, 2: 0, 3: -1200, 4: 1000, 5: 1200, 6: 0, 7: -1000, 8: 900,
        9: -800, 10: 900, 11: 0, 12: -1100, 13: 1000, 14: -900, 15: 0,
        16: 1100, 17: 0, 18: -1200}

MX = 6000.0            # side margin inside the site rect per corridor band
FAIR_W = 2400.0        # fairway width
PATH_OFF = 2650.0      # cart path centre east of the corridor centre
GREEN_R = 1200.0       # green radius
COLLAR_R = 1600.0      # collar radius (fairway lie fringe round the green)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

LOG = []
COUNT = {}
M = {}


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def set_tags(a, tags):
    """Actor tags the golf plugin reads (WurkFairway, WurkGolfTee + hole:/par:, ...)."""
    names = [unreal.Name(t) for t in tags]
    try:
        a.set_editor_property("tags", names)
        return
    except Exception:  # noqa: BLE001
        pass
    try:
        a.tags = names
    except Exception as e:  # noqa: BLE001
        log("tags %s not set on %s: %s" % (tags, a.get_actor_label(), e))


def make_mat(name, rgb, rough=0.9, metal=0.0, emit=None):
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
        log("note: %s ISM flag not set (%s)" % (name, e))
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
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit,
                                                            rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    mats = {
        "rough": make_mat("M_Glfx_Rough", (0.105, 0.290, 0.085), 0.95),
        "fairway": make_mat("M_Glfx_Fairway", (0.155, 0.415, 0.115), 0.95),
        "green": make_mat("M_Glfx_Green", (0.195, 0.490, 0.135), 0.90),
        "sand": make_mat("M_Glfx_Sand", (0.810, 0.730, 0.545), 0.90),
        "path": make_mat("M_Glfx_Path", (0.610, 0.600, 0.570), 0.90),
        "stone": make_mat("M_Glfx_Stone", (0.440, 0.430, 0.410), 0.85),
        "white": make_mat("M_Glfx_White", (0.880, 0.880, 0.860), 0.70),
        "dark": make_mat("M_Glfx_Dark", (0.050, 0.050, 0.055), 0.60),
        "pole": make_mat("M_Glfx_Pole", (0.900, 0.900, 0.900), 0.50),
        "flag": make_mat("M_Glfx_Flag", (0.820, 0.090, 0.090), 0.80),
        "mark100": make_mat("M_Glfx_Mark100", (0.880, 0.880, 0.860), 0.70),
        "mark150": make_mat("M_Glfx_Mark150", (0.100, 0.250, 0.650), 0.70),
        "mark200": make_mat("M_Glfx_Mark200", (0.800, 0.100, 0.100), 0.70),
        "cart": make_mat("M_Glfx_Cart", (0.850, 0.850, 0.840), 0.50, 0.1),
        "cartblue": make_mat("M_Glfx_CartBlue", (0.080, 0.220, 0.420), 0.60),
        "trunk": make_mat("M_Glfx_Trunk", (0.280, 0.200, 0.130), 0.95),
        "leaf": make_mat("M_Glfx_Leaf", (0.090, 0.250, 0.085), 0.95),
    }
    w = unreal.load_asset(WATER_MAT)
    if w is None:
        raise RuntimeError("existing material missing: %s" % WATER_MAT)
    mats["water"] = w
    for key, path in (("palm", PALM_MESH), ("shrub", SHRUB_MESH),
                      ("rock1", ROCK1), ("rock2", ROCK2)):
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError("required mesh missing: %s %s" % (key, path))
    log("materials: %d made in %s + city water; 4 meshes ok" % (len(mats) - 1, ASSETS))
    return mats


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, tags=None):
    """One actor carrying every instance of one mesh+material, tagged when given."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log("mesh %s did not load: %s skipped" % (mesh, label))
        return None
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
    if mat is not None:
        comp.set_material(0, mat)
    try:
        comp.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    except Exception as e:  # noqa: BLE001
        log("collision not set on %s (%s); default collision applies" % (label, e))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            try:
                base = m_.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base,
                                                unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("note: ISM usage not flagged on %s (%s)" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    if tags:
        set_tags(a, tags)
    return a


class Batch:
    """Queues instances by (tags, part label, mesh, material); one ISM actor per queue."""

    def __init__(self):
        self.q = {}

    def _put(self, tags, label, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError("material key %r is not made" % mk)
        self.q.setdefault((tags, label, mesh, mk), []).append(t)

    def box(self, label, mk, tags, x, y, top, sx, sy, sz, yaw=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(tags, label, CUBE, mk,
                  xform(x, y, top - sz / 2.0, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, tags, x, y, top, h, r, yaw=0.0, ry=None, pitch=0.0):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or h < 0.3:
            return
        self._put(tags, label, CYL, mk,
                  xform(x, y, top - h / 2.0, yaw, r / 50.0, ry / 50.0, h / 100.0,
                        pitch=pitch))

    def ell(self, label, mk, tags, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(tags, label, SPHERE, mk,
                  xform(x, y, zc, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh_path, mk, tags, x, y, z, yaw, s):
        self._put(tags, label, mesh_path, mk, xform(x, y, z, yaw, s, s, s))

    def mesh3(self, label, mesh_path, mk, tags, x, y, z, yaw, sx, sy, sz):
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(tags, label, mesh_path, mk, xform(x, y, z, yaw, sx, sy, sz))

    def flush(self):
        n = 0
        for (tags, label, mesh, mk), ts in sorted(self.q.items(),
                                                 key=lambda kv: (str(kv[0][0]), kv[0][1],
                                                                 kv[0][2], kv[0][3] or "")):
            tagpart = "notag" if not tags else "tag" + "".join(sorted(tags))
            tagpart = tagpart.replace(":", "").replace("Wurk", "")
            ism_actor("%s_%s_%s_%s" % (label, mesh.rsplit("/", 1)[-1], mk or "mesh",
                                      tagpart),
                      mesh, M[mk] if mk else None, ts,
                      tuple(tags) if tags else None)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}


def spawn_solid(label, mesh_path, mat, cx, cy, top, sx, sy, sz, yaw=0.0,
                tags=None, folder=None):
    """One StaticMeshActor (tees, cups): default collision on, own tags."""
    mesh = unreal.load_asset(mesh_path)
    if mesh is None:
        raise RuntimeError("mesh missing: %s" % mesh_path)
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(cx, cy, top - sz / 2.0),
                                    unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_actor_scale3d(unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0))
    a.set_folder_path(folder or FOLDER)
    if mat is not None:
        try:
            a.static_mesh_component.set_material(0, mat)
        except Exception as e:  # noqa: BLE001
            log("material not set on %s (%s)" % (label, e))
    if tags:
        set_tags(a, tags)
    return a


_text_mat = [None, False]


def text_now(label, text, x, y, z, yaw, size, rgb=(255, 240, 210)):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw % 360.0))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color",
                           unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("text alignment not set for %s (%s)" % (label, e))
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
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
    bump("signs")


# ------------------------------------------------------------------ geometry
def seg_rect_t(ax, ay, bx, by, r):
    """(t0, t1) of segment A->B inside rect (x0,x1,y0,y1), Liang-Barsky, else None."""
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - r[0]), (dx, r[1] - ax), (-dy, ay - r[2]), (dy, r[3] - ay)):
        if abs(p) < 1e-9:
            if q < 0:
                return None
        elif p < 0:
            rr = q / p
            if rr > t1:
                return None
            if rr > t0:
                t0 = rr
        else:
            rr = q / p
            if rr < t0:
                return None
            if rr < t1:
                t1 = rr
    if t0 > t1:
        return None
    return (t0, t1)


def dry_intervals(ax, ay, bx, by, rects):
    """Parameter intervals of A->B outside every rect (butt joints, no overlap)."""
    ivs = [(0.0, 1.0)]
    for r in rects:
        hit = seg_rect_t(ax, ay, bx, by, r)
        if hit is None:
            continue
        h0, h1 = hit
        out = []
        for s0, s1 in ivs:
            if h1 <= s0 or h0 >= s1:
                out.append((s0, s1))
                continue
            if h0 > s0:
                out.append((s0, min(h0, s1)))
            if h1 < s1:
                out.append((max(h1, s0), s1))
        ivs = out
    return [(s0, s1) for s0, s1 in ivs if s1 - s0 > 1e-6]


def in_rect(x, y, r, pad=0.0):
    return r[0] - pad <= x <= r[1] + pad and r[2] - pad <= y <= r[3] + pad


def lerp_pt(ax, ay, bx, by, t):
    return ax + (bx - ax) * t, ay + (by - ay) * t


FW = ("WurkFairway",)
RG = ("WurkRough",)
SD = ("WurkSand",)
GR = ("WurkGreen",)
WA = ("WurkWater",)


# ------------------------------------------------------------------ site + layout
def load_site():
    rect = FALLBACK_RECT
    gz = WATER_Z + 1500.0
    note = "fallback GOLF_CANDS[0]"
    try:
        with open(SITE_JSON, encoding="utf-8") as fh:
            doc = json.load(fh)
        g = doc["sites"]["golf"]
        rect = (float(g["x0"]), float(g["x1"]), float(g["y0"]), float(g["y1"]))
        z = float(g["z"])
        ng = bool(g.get("new_ground", True))
        gz = z + 1500.0 if (ng or z <= WATER_Z + 100.0) else z + 200.0
        note = "sites json z %.0f new_ground=%s" % (z, ng)
    except Exception as e:  # noqa: BLE001
        log("site json not read (%s); using %s" % (e, note))
        gz = WATER_Z + 1500.0
    log("golf site x %.0f..%.0f y %.0f..%.0f platform top %.0f (%s)"
        % (rect[0], rect[1], rect[2], rect[3], gz, note))
    return rect, gz


def layout(rect):
    x0, x1, y0, y1 = rect
    pitch = (x1 - x0 - 2.0 * MX) / 18.0
    holes = []
    for n, par, length in HOLES:
        cx = x0 + MX + pitch * (n - 0.5)
        south = (n % 2 == 1)
        d = 1.0 if south else -1.0
        ty = y0 + 7000.0 if south else y1 - 7000.0
        off = OFFS[n]
        kink = (cx + off, ty + d * length * 0.55)
        cup = (cx + off * 0.3, ty + d * length)
        holes.append({"n": n, "par": par, "length": length, "cx": cx, "dir": d,
                      "tee": (cx, ty), "kink": kink, "cup": cup,
                      "p0": (cx, ty + d * 2500.0),
                      "p2": (cup[0], cup[1] - d * 1400.0),
                      "pathx": cx + PATH_OFF})

    def cxof(k):
        return x0 + MX + pitch * (k - 0.5)

    lakes = [
        (cxof(7) - 2800.0, cxof(8) + 2800.0, y0 + 36000.0, y0 + 42000.0),
        (cxof(3) - 2800.0, cxof(4) + 2800.0, y0 + 30000.0, y0 + 35200.0),
        (cxof(17) - 3400.0, cxof(17) + 3400.0, y0 + 18800.0, y0 + 27200.0),
    ]
    h10 = holes[9]
    lakes.append((h10["cx"] + 2950.0, h10["cx"] + 5100.0,
                  h10["cup"][1] - 2600.0, h10["cup"][1] + 2600.0))
    return holes, lakes, pitch


def validate(rect, holes, lakes):
    if sum(h["par"] for h in holes) != 72:
        raise RuntimeError("par sums to %d, not 72" % sum(h["par"] for h in holes))
    for h in holes:
        n = h["n"]
        d = math.hypot(h["cup"][0] - h["tee"][0], h["cup"][1] - h["tee"][1])
        if not 14000.0 <= d <= 56000.0:
            raise RuntimeError("hole %d tee-to-cup %.0f cm outside 140-560 m" % (n, d))
        for what, pt in (("tee", h["tee"]), ("cup", h["cup"])):
            if not in_rect(pt[0], pt[1], rect, 4000.0):
                raise RuntimeError("hole %d %s outside the site" % (n, what))
            for i, lake in enumerate(lakes):
                if in_rect(pt[0], pt[1], lake):
                    if what == "cup" and n == 17 and i == 2:
                        continue  # the island green: supposed to be ringed by water
                    raise RuntimeError("hole %d %s inside lake %d" % (n, what, i))
        h["len_m"] = d / 100.0
    log("layout: 18 holes par 72, lengths %s"
        % ", ".join("%d" % h["len_m"] for h in holes))


MOUNDS = []


def walk_pt(p0, kink, p2, frac):
    l1 = math.hypot(kink[0] - p0[0], kink[1] - p0[1])
    l2 = math.hypot(p2[0] - kink[0], p2[1] - kink[1])
    s = frac * (l1 + l2)
    if s <= l1:
        t = s / l1 if l1 > 0.0 else 0.0
        return lerp_pt(p0[0], p0[1], kink[0], kink[1], t)
    t = (s - l1) / l2 if l2 > 0.0 else 0.0
    return lerp_pt(kink[0], kink[1], p2[0], p2[1], t)


def fairway_leg(b, top, ax, ay, bx, by, lakes):
    dx, dy = bx - ax, by - ay
    if math.hypot(dx, dy) < 300.0:
        return
    yaw = math.degrees(math.atan2(dy, dx))
    for s0, s1 in dry_intervals(ax, ay, bx, by, lakes):
        x0, y0 = lerp_pt(ax, ay, bx, by, s0)
        x1, y1 = lerp_pt(ax, ay, bx, by, s1)
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 300.0:
            continue
        b.box("fairway", "fairway", FW, (x0 + x1) / 2.0, (y0 + y1) / 2.0,
              top, seg, FAIR_W, 60.0, yaw)
        bump("fairway boxes")


def bunker(b, gz, cx, cy, yawdeg, hw, hh):
    b.box("sand", "sand", SD, cx, cy, gz + 20.0, hw * 2.0, hh * 2.0, 60.0, yawdeg)
    w = 120.0
    r = math.radians(yawdeg)
    c, s = math.cos(r), math.sin(r)

    def put(lx, ly, ln, wd, yw):
        b.box("bunkerim", "stone", None, cx + c * lx - s * ly, cy + s * lx + c * ly,
              gz + 48.0, ln, wd, 150.0, yw)

    put(0.0, hh + w / 2.0, 2.0 * hw + 2.0 * w, w, yawdeg)
    put(0.0, -hh - w / 2.0, 2.0 * hw + 2.0 * w, w, yawdeg)
    put(-hw - w / 2.0, 0.0, 2.0 * hh, w, yawdeg + 90.0)
    put(hw + w / 2.0, 0.0, 2.0 * hh, w, yawdeg + 90.0)
    bump("bunkers")


def try_bunker(b, gz, h, lakes, rect, bx, by, yawdeg, hw, hh):
    ux, uy = h["cup"]
    tx, ty = h["tee"]
    if not in_rect(bx, by, rect, 1500.0):
        return
    if any(in_rect(bx, by, lake, 300.0) for lake in lakes):
        return
    if abs(bx - h["pathx"]) < 800.0:
        return
    if math.hypot(bx - ux, by - uy) < 2000.0:
        return
    if math.hypot(bx - tx, by - ty) < 3000.0:
        return
    bunker(b, gz, bx, by, yawdeg, hw, hh)


def cart_path(b, gz, h, lakes):
    px = h["pathx"]
    ya, yb = sorted((h["tee"][1], h["cup"][1]))
    blocks = [(ya, yb)]
    for lake in lakes:
        if not lake[0] <= px <= lake[1]:
            continue
        lo, hi = lake[2], lake[3]
        b.box("bridge", "path", None, px, (lo + hi) / 2.0, gz + 70.0, 340.0,
              hi - lo + 1200.0, 50.0)
        for sx in (px - 150.0, px + 150.0):
            b.box("bridgerail", "dark", None, sx, (lo + hi) / 2.0, gz + 150.0, 20.0,
                  hi - lo + 1200.0, 40.0)
            for py in (lo - 500.0, hi + 500.0):
                b.cyl("bridgepost", "stone", None, sx, py, gz + 170.0, 180.0, 18.0)
        bump("bridges")
        out = []
        for s0, s1 in blocks:
            if hi <= s0 or lo >= s1:
                out.append((s0, s1))
                continue
            if lo > s0:
                out.append((s0, lo))
            if hi < s1:
                out.append((hi, s1))
        blocks = out
    for s0, s1 in blocks:
        if s1 - s0 < 200.0:
            continue
        b.box("cartpath", "path", None, px, (s0 + s1) / 2.0, gz + 12.0, 300.0,
              s1 - s0, 40.0)
        bump("path boxes")


def build_platform(b, rect, gz):
    x0, x1, y0, y1 = rect
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for qx0, qx1, qy0, qy1 in ((x0, mx, y0, my), (mx, x1, y0, my),
                               (x0, mx, my, y1), (mx, x1, my, y1)):
        b.box("base", "rough", RG, (qx0 + qx1) / 2.0, (qy0 + qy1) / 2.0, gz,
              qx1 - qx0, qy1 - qy0, 500.0)
    bump("base slabs", 4)
    sk = 300.0
    b.box("skirt", "stone", None, (x0 + x1) / 2.0, y1 - sk / 2.0, gz - 100.0,
          x1 - x0, sk, 1700.0)
    b.box("skirt", "stone", None, (x0 + x1) / 2.0, y0 + sk / 2.0, gz - 100.0,
          x1 - x0, sk, 1700.0)
    b.box("skirt", "stone", None, x1 - sk / 2.0, (y0 + y1) / 2.0, gz - 100.0,
          sk, y1 - y0 - 2.0 * sk, 1700.0)
    b.box("skirt", "stone", None, x0 + sk / 2.0, (y0 + y1) / 2.0, gz - 100.0,
          sk, y1 - y0 - 2.0 * sk, 1700.0)
    bump("skirts", 4)


def build_water(b, gz, lakes):
    for lake in lakes:
        x0l, x1l, y0l, y1l = lake
        b.box("water", "water", WA, (x0l + x1l) / 2.0, (y0l + y1l) / 2.0, gz + 10.0,
              x1l - x0l - 200.0, y1l - y0l - 200.0, 40.0)
        w = 200.0
        b.box("lakerim", "stone", None, (x0l + x1l) / 2.0, y1l, gz + 55.0,
              x1l - x0l + 2.0 * w, w, 200.0)
        b.box("lakerim", "stone", None, (x0l + x1l) / 2.0, y0l, gz + 55.0,
              x1l - x0l + 2.0 * w, w, 200.0)
        b.box("lakerim", "stone", None, x0l, (y0l + y1l) / 2.0, gz + 55.0,
              w, y1l - y0l - 2.0 * w, 200.0)
        b.box("lakerim", "stone", None, x1l, (y0l + y1l) / 2.0, gz + 55.0,
              w, y1l - y0l - 2.0 * w, 200.0)
        bump("lakes")


def build_hole(b, h, lakes, rect, gz, rng):
    n, par = h["n"], h["par"]
    tx, ty = h["tee"]
    d = h["dir"]
    ux, uy = h["cup"]
    length = math.hypot(ux - tx, uy - ty)
    hv = math.degrees(math.atan2(uy - ty, ux - tx))
    p0, kink, p2 = h["p0"], h["kink"], h["p2"]
    # tee box (own actor: the plugin starts the hole here)
    spawn_solid("tee_%02d" % n, CUBE, M["fairway"], tx, ty, gz + 25.0, 1200.0,
                800.0, 80.0, hv, ("WurkGolfTee", "hole:%d" % n, "par:%d" % par))
    bump("tees")
    # tee markers: two white balls at the front corners
    r = math.radians(hv)
    c, s = math.cos(r), math.sin(r)
    for lx, ly in ((500.0, 350.0), (500.0, -350.0)):
        b.ell("teemark", "white", None, tx + c * lx - s * ly, ty + s * lx + c * ly,
              gz + 45.0, 25.0, 25.0, 25.0)
    bump("tee markers", 2)
    # bench behind the tee
    bx, by = tx + 1500.0, ty - d * 2000.0
    b.box("bench", "stone", None, bx, by, gz + 60.0, 180.0, 45.0, 12.0, hv)
    for lx in (-60.0, 60.0):
        b.box("benchleg", "stone", None, bx + c * lx, by + s * lx, gz + 54.0,
              40.0, 40.0, 54.0, hv)
    bump("benches")
    # yardage sign behind the tee, facing it
    sx, sy = tx, ty - d * 1100.0
    for lx in (-250.0, 250.0):
        b.box("signpost", "white", None, sx + c * lx, sy + s * lx, gz + 280.0,
              40.0, 40.0, 280.0, hv)
    text_now("hole_%02d_sign" % n, "HOLE %d  PAR %d  %d M" % (n, par, h["len_m"]),
             sx, sy, gz + 300.0, math.degrees(math.atan2(ty - sy, tx - sx)), 110)
    # fairway in two legs, clipped round the lakes
    fairway_leg(b, gz + 15.0, p0[0], p0[1], kink[0], kink[1], lakes)
    fairway_leg(b, gz + 16.0, kink[0], kink[1], p2[0], p2[1], lakes)
    if not any(in_rect(kink[0], kink[1], lake) for lake in lakes):
        b.cyl("kink", "fairway", FW, kink[0], kink[1], gz + 17.0, 60.0, 1500.0)
        bump("kinks")
    # collar, green, cup, flagstick
    b.cyl("collar", "fairway", FW, ux, uy, gz + 22.0, 80.0, COLLAR_R)
    bump("collars")
    b.cyl("green", "green", GR, ux, uy, gz + 30.0, 120.0, GREEN_R)
    bump("greens")
    spawn_solid("cup_%02d" % n, CYL, M["dark"], ux, uy, gz + 29.0, 22.0, 22.0,
                24.0, 0.0, ("WurkGolfCup", "hole:%d" % n))
    bump("cups")
    b.cyl("cupring", "white", None, ux, uy, gz + 31.0, 8.0, 25.0)
    b.cyl("flagpole", "pole", None, ux, uy, gz + 260.0, 230.0, 2.0)
    fr = math.radians(hv + 90.0)
    b.box("flag", "flag", None, ux + math.cos(fr) * 27.0, uy + math.sin(fr) * 27.0,
          gz + 245.0, 50.0, 4.0, 34.0, hv)
    bump("flags")
    # bunkers: two greenside, one or two on the fairway
    for ang in (50.0, -50.0):
        a = math.radians(hv + ang)
        try_bunker(b, gz, h, lakes, rect, ux + math.cos(a) * 2500.0,
                   uy + math.sin(a) * 2500.0, hv + 90.0, 800.0, 500.0)
    fracs = (0.55,) if length < 35000.0 else (0.45, 0.65)
    for frac in fracs:
        qx, qy = walk_pt(p0, kink, p2, frac)
        try_bunker(b, gz, h, lakes, rect, qx - 2500.0, qy, hv, 900.0, 500.0)
    # cart path with bridges, yardage markers, mounds
    cart_path(b, gz, h, lakes)
    ux_v = ((ux - tx) / length, (uy - ty) / length)
    pv = (-ux_v[1], ux_v[0])
    for dist, mk in ((10000.0, "mark100"), (15000.0, "mark150"),
                     (20000.0, "mark200")):
        if h["length"] < dist + 4000.0:
            continue
        t = dist / length
        mx = tx + (ux - tx) * t - 1800.0
        my = ty + (uy - ty) * t
        if not in_rect(mx, my, rect, 1500.0):
            continue
        if any(in_rect(mx, my, lake, 300.0) for lake in lakes):
            continue
        b.box("yardpost", "white", None, mx, my, gz + 150.0, 40.0, 40.0, 150.0)
        b.box("yardcap", mk, None, mx, my, gz + 175.0, 70.0, 70.0, 25.0)
        bump("yardage")
    for k, frac in enumerate((0.20, 0.35, 0.50, 0.65, 0.80)):
        qx, qy = walk_pt(p0, kink, p2, frac)
        side = 1.0 if (k + n) % 2 == 0 else -1.0
        lat = side * rng.uniform(2800.0, 3300.0)
        mx, my = qx + pv[0] * lat, qy + pv[1] * lat
        if not in_rect(mx, my, rect, 1500.0):
            bump("skipped mounds")
            continue
        if any(in_rect(mx, my, lake, 500.0) for lake in lakes):
            bump("skipped mounds")
            continue
        if abs(mx - h["pathx"]) < 700.0:
            bump("skipped mounds")
            continue
        if math.hypot(mx - ux, my - uy) < 2500.0:
            bump("skipped mounds")
            continue
        if math.hypot(mx - tx, my - ty) < 2500.0:
            bump("skipped mounds")
            continue
        rx = rng.uniform(900.0, 1400.0)
        rz = rng.uniform(220.0, 340.0)
        b.ell("mound", "rough", RG, mx, my, gz - 50.0 + rz, rx, rx * 0.85, rz)
        MOUNDS.append((mx, my, rx))
        bump("mounds")


def build_trees(b, rect, gz, holes, lakes, pitch, rng, clear):
    x0, x1, y0, y1 = rect
    tees = [h["tee"] for h in holes]
    cups = [h["cup"] for h in holes]

    def ok(x, y, pad_lake, dmin):
        if not in_rect(x, y, rect, 1500.0):
            return False
        if any(in_rect(x, y, lake, pad_lake) for lake in lakes):
            return False
        if any(math.hypot(x - px, y - py) < dmin for px, py in tees + cups):
            return False
        if any(math.hypot(x - mx, y - my) < mr + 400.0 for mx, my, mr in MOUNDS):
            return False
        for h in holes:
            ylo, yhi = sorted((h["tee"][1], h["cup"][1]))
            if abs(x - h["pathx"]) < 500.0 and ylo - 1000.0 <= y <= yhi + 1000.0:
                return False
        if clear.blocked_by(x - 200.0, x + 200.0, y - 200.0, y + 200.0, gz,
                            gz + 1500.0, margin=0.0):
            return False
        return True

    for i in range(19):
        bx = x0 + MX + pitch * i
        y = y0 + 6000.0
        while y < y1 - 5000.0:
            jx = bx + rng.uniform(-1200.0, 1200.0)
            jy = y + rng.uniform(-2500.0, 2500.0)
            if ok(jx, jy, 600.0, 2500.0):
                b.mesh("palm", PALM_MESH, None, None, jx, jy, gz,
                       rng.uniform(0.0, 360.0), rng.uniform(1.0, 1.4))
                bump("palms")
                if rng.random() < 0.5:
                    b.mesh("shrub", SHRUB_MESH, None, None,
                           jx + rng.uniform(-400.0, 400.0),
                           jy + rng.uniform(-400.0, 400.0), gz,
                           rng.uniform(0.0, 360.0), rng.uniform(0.8, 1.2))
                    bump("shrubs")
            else:
                bump("skipped trees")
            y += 8000.0
    for h in holes:
        tx, ty = h["tee"]
        d = h["dir"]
        for sx in (-1500.0, 1500.0):
            jx, jy = tx + sx, ty - d * 800.0
            if ok(jx, jy, 300.0, 1200.0):
                b.mesh("palm", PALM_MESH, None, None, jx, jy, gz,
                       rng.uniform(0.0, 360.0), 1.1)
                bump("palms")
    log("mounds kept clear of trees via %d recorded mounds" % len(MOUNDS))


def rim_rocks(b, gz, lake, rng, rect):
    x0l, x1l, y0l, y1l = lake
    w, h = x1l - x0l, y1l - y0l
    total = 2.0 * (w + h)
    n = max(4, int(total / 1600.0))
    for k in range(n):
        d = (k + 0.5) * total / n
        if d < w:
            x, y = x0l + d, y1l + 400.0
        elif d < w + h:
            x, y = x1l + 400.0, y1l - (d - w)
        elif d < 2.0 * w + h:
            x, y = x1l - (d - w - h), y0l - 400.0
        else:
            x, y = x0l - 400.0, y0l + (d - 2.0 * w - h)
        if not in_rect(x, y, rect, 500.0):
            continue
        s = rng.uniform(1.2, 2.5)
        mesh = ROCK1 if k % 2 == 0 else ROCK2
        b.mesh3("rimrock", mesh, "stone", None, x, y, gz + s * 20.0,
                rng.uniform(0.0, 180.0), s * 2.0, s * 2.0, s)
        bump("rim rocks")


def cart(b, padtop, bx, by, yaw):
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    b.box("cartbody", "cart", None, bx, by, padtop + 110.0, 230.0, 130.0, 70.0, yaw)
    for dx, dy in ((-80.0, -55.0), (80.0, -55.0), (-80.0, 55.0), (80.0, 55.0)):
        b.cyl("cartwheel", "dark", None, bx + c * dx - s * dy, by + s * dx + c * dy,
              padtop + 42.0, 24.0, 30.0, pitch=90.0)
    for dx, dy in ((-90.0, -55.0), (90.0, -55.0), (-90.0, 55.0), (90.0, 55.0)):
        b.box("cartpost", "dark", None, bx + c * dx - s * dy, by + s * dx + c * dy,
              padtop + 264.0, 15.0, 15.0, 154.0, yaw)
    b.box("carttop", "cartblue", None, bx, by, padtop + 276.0, 210.0, 120.0, 12.0, yaw)
    bump("carts")


def build_staging(b, gz, holes, rect):
    h1 = holes[0]
    px, py = h1["cx"] - 7000.0, rect[2] + 3600.0
    b.box("stagepad", "path", None, px, py, gz + 14.0, 3200.0, 2200.0, 40.0)
    bump("staging pads")
    for ri in range(2):
        for ci in range(3):
            cart(b, gz + 14.0, px - 900.0 + ci * 900.0, py - 450.0 + ri * 900.0, 0.0)
    for sx in (-900.0, 900.0):
        b.box("gatepost", "white", None, px + sx, py + 1500.0, gz + 400.0,
              60.0, 60.0, 400.0)
    text_now("gate_name", COURSE_NAME, px, py + 1500.0, gz + 460.0, 270.0, 200)
    text_now("gate_sub", "CHAMPIONSHIP COURSE - PAR 72", px, py + 1500.0, gz + 280.0,
             270.0, 90)
    log("staging pad with 6 carts and the club gate by the 1st tee")


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    M.update(build_materials())
    rect, gz = load_site()
    holes, lakes, pitch = layout(rect)
    validate(rect, holes, lakes)
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed %d old %s actors" % (len(gone), P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    x0, x1, y0, y1 = rect
    why = clear.blocked_by(x0 + 800.0, x1 - 800.0, y0 + 800.0, y1 - 800.0,
                           gz - 500.0, gz + 3000.0, margin=0.0)
    if why and not why.startswith("atsx_"):
        raise RuntimeError("golf site blocked by %s" % why)
    log("site clear (atsx_ site markers ignored)")
    clear.claim(x0, x1, y0, y1, gz - 500.0, gz + 3000.0)
    rng = random.Random(1182)
    b = Batch()
    build_platform(b, rect, gz)
    build_water(b, gz, lakes)
    for h in holes:
        build_hole(b, h, lakes, rect, gz, rng)
    build_trees(b, rect, gz, holes, lakes, pitch, rng, clear)
    build_staging(b, gz, holes, rect)
    for lake in lakes:
        rim_rocks(b, gz, lake, rng, rect)
    b.flush()
    log("holes: " + "; ".join("H%d par %d %dm" % (h["n"], h["par"], h["len_m"])
                              for h in holes))
    log("placed: " + (", ".join("%s %d" % kv for kv in sorted(COUNT.items()))
                      or "nothing"))
    log("clearance skips: %d" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w",
              encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
