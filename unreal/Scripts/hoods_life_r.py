"""hoods_life_r: the neighborhoods' street life, southwest district (job 91 of the office swarm, re-issued Dec 13).

SWARM.md job table, row 91, word for word:
"The neighborhoods' street life: cars in driveways, mailboxes, garden fences, hedges, pool loungers"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111", the layer that binds this job, word for word:
"2. **Streets and blocks (87-93):** street life, parks and buses on top of the buildings. Stand everything on
`clear.ground(x, y)`, stay off the asphalt except parked and moving cars, and keep kerbs and crossings clear."
"Needs here is the PC's run order, not a reason to wait: write the script now. Every job keeps the usual rules:
additions only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`, no people, no real brands,
and the bug and cleanup passes listed in the hand-in. Kori reviews and merges in layers, seams first."

SWARM.md, "Themes for 35, 37, 38 and 39", the neighborhoods theme this job dresses, word for word:
"- **39 The neighborhoods:** rows of modern townhomes with small gardens and roof terraces, and resort apartment blocks
  round a big courtyard with a "mini-beach" pool (sand edge, palms, cabanas), gyms and lounges on the ground floor.
  Quiet, gorgeous streets."

What it builds (label prefix hdl_, folder City/Outskirts/Southwest/Life; engine shapes and existing materials
only, no new assets). On the southwest district blocks (district_plan "neighborhoods": outskirts_plan "southwest",
cols E-G, rows S4-S6), over what jobs 39 (out_southwest.py) and 84 (hoods_infill.py) built, found at run time:
- Driveway cars: parked cars (street_traffic.py's SM_Traf_* body/glass/trim meshes and M_Traf_Paint_* paints)
  in drive aprons just inside the block lines, parallel to the street, pitched to the ground under them.
- Mailboxes: black posts with white boxes, red flags and lit-style number plates along the front garden lines.
- Garden fences: white picket runs with posts, rails and a gate gap on clear lawn spots inside the blocks.
- Hedges: clipped box hedges in soil beds edging the fences and garden lines, with low bollard glow caps.
- Pool loungers: extra sun loungers with side tables and beach umbrellas on the sand round the resort
  "mini-beach" lagoons and the community pools, placed at run time where jobs 39/84 left sand clear.

Rules kept:
- Additions only. Destroys only actors whose label starts with hdl_, nothing else. Hides nothing.
- Every piece is checked with one city_clear.Clearance (own prefix hdl_) before it is placed and claimed after;
  a spot that is not clear, has no ground, or is too uneven is skipped and logged.
- Everything stays inside its block (LINE_KEEP 60 cm inside the block line), stands on clear.ground(x, y),
  and never touches asphalt, kerbs or crossings (cars stand on drive aprons inside the block, never on the street).
- Repeated parts are instanced (one ISM actor per part key and material or mesh). No light actors
  (emissive lens caps only); no shadow-casting on glow/plate/lens pieces. No people, no real brands.
- Re-issue note (Dec 13): jobs 90-93 sat with no hand-in; this is a fresh script on the same brief and prefix.

Run in the live editor (PC session only), after jobs 34, 39 and 84:
    py "Scripts/hoods_life_r.py"
Log: hoods_life_r.txt next to this script.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "hdl_"
FOLDER = "City/Outskirts/Southwest/Life"
THEME = "neighborhoods"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

TR = "/Game/City/Traffic/"
SL = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
BAY = "/Game/Bay/"

LOG = []
COUNT = {}
SKIPPED = []
M = {}
G = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

LINE_KEEP = 60.0        # life props stay this far inside the block line (job 34's walks end on the line)
RIM = 60.0              # extra plan margin claimed round cars and lounger groups
STEP_MAX = 40.0         # max ground fall under one car, else the apron is too steep

EXISTING = {
    "white": PLZ + "M_PLZ_White",
    "stone": PLZ + "M_PLZ_Stone",
    "concrete": PLZ + "M_PLZ_Concrete",
    "soil": PLZ + "M_PLZ_Soil",
    "black": SL + "M_Lifex_Black",
    "steel": SL + "M_Lifex_BrushedSteel",
    "tabletop": SL + "M_Lifex_TableTop",
    "canvas": SL + "M_Lifex_UmbCream",
    "canvas_sage": SL + "M_Lifex_UmbSage",
    "flag_red": SL + "M_Lifex_AwningRed",
    "flower_white": SL + "M_Lifex_FlowerWhite",
    "planter": SL + "M_Lifex_PlanterStone",
    "bark": SL + "MI_Lifex_BarkDark",
    "box_leaf": SL + "MI_Lifex_Leaf_shrub_a",
    "lens": SL + "M_Lifex_UplightLens",
    "bulb": SL + "M_Lifex_BulbWarm",
    "sand": BAY + "M_Bay_Sand",
    "car_glass": TR + "M_Traf_Glass",
    "car_trim": TR + "M_Traf_Trim",
    "car_plate": TR + "M_Traf_Plate",
    "car_chrome": TR + "M_Traf_Chrome",
    "car_head": TR + "M_Traf_Head",
    "car_tail": TR + "M_Traf_Tail",
    "car_tyre": TR + "M_Traf_Tyre",
    "car_rim_std": TR + "M_Traf_Rim_std",
    "car_rim_lux": TR + "M_Traf_Rim_lux",
}

CAR_KINDS = {
    "sedan": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 33.0,
              "head": (213.0, 62.0, 8.0), "tail": (-214.5, 64.0, 8.0), "hy": 42.0, "lw": 30.0,
              "plate": (45.0, 48.0)},
    "hatch": {"len": 392.0, "bw": 88.0, "ax": 122.0, "tw": 22.0, "wheel": "std", "wr": 31.0,
              "head": (194.0, 62.0, 8.0), "tail": (-195.0, 64.0, 10.0), "hy": 40.0, "lw": 28.0,
              "plate": (44.0, 46.0)},
    "suv": {"len": 430.0, "bw": 90.0, "ax": 130.0, "tw": 24.0, "wheel": "std", "wr": 36.0,
            "head": (213.5, 72.0, 9.0), "tail": (-214.5, 76.0, 12.0), "hy": 42.0, "lw": 30.0,
            "plate": (50.0, 54.0)},
    "coupe": {"len": 452.0, "bw": 99.0, "ax": 138.0, "tw": 28.0, "wheel": "lux", "wr": 34.0,
              "head": (224.0, 40.0, 6.0), "tail": (-224.5, 52.0, 8.0), "hy": 60.0, "lw": 46.0,
              "plate": (None, 46.0)},
}
CAR_PAINTS = ["perla", "nero", "grigio", "argento", "notte", "white", "silver", "graphite", "champagne"]
HOUSE_NUMBERS = ["4", "7", "12", "18", "23", "31", "42", "56", "63", "77", "84", "95"]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_assets():
    """Existing assets only. Anything missing stops the run before anything is destroyed."""
    missing = []
    for key, path in EXISTING.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        M[key] = a
    meshes = {}
    for kind in CAR_KINDS:
        for part in ("Body", "Glass", "Trim"):
            meshes["car_%s_%s" % (part.lower(), kind)] = "%sSM_Traf_%s_%s" % (TR, part, kind)
    meshes["car_tyre_std"] = TR + "SM_Traf_Tyre_std"
    meshes["car_tyre_lux"] = TR + "SM_Traf_Tyre_lux"
    meshes["car_rim_std"] = TR + "SM_Traf_Rim_std"
    meshes["car_rim_lux"] = TR + "SM_Traf_Rim_lux"
    for key, path in meshes.items():
        a = unreal.load_asset(path)
        if a is None:
            missing.append(path)
        G[key] = a
    for name in CAR_PAINTS:
        M["paint_" + name] = unreal.load_asset(TR + "M_Traf_Paint_" + name)
        if M["paint_" + name] is None:
            missing.append(TR + "M_Traf_Paint_" + name)
    if missing:
        raise RuntimeError("missing assets (should be on main): " + ", ".join(missing))
    log("assets: %d materials, %d car paints, %d meshes loaded, none created"
        % (len(EXISTING), len(CAR_PAINTS), len(meshes)))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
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
    base = mat.get_base_material() if (mat is not None and hasattr(mat, "get_base_material")) else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("lens", "bulb", "plate", "head", "tail", "rim", "glow")


class Batch:
    """Instances queued by (part key, mesh, material); flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []

    def _put(self, label, mesh, mk, t):
        if mk not in M:
            raise KeyError("material key %r is not loaded" % mk)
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

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, meshkey, matkey, t, shadow=True):
        self.q.setdefault((label, "M:" + meshkey, matkey), []).append((t, shadow))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            if isinstance(mesh, str) and mesh.startswith("M:"):
                key = mesh[2:]
                plain = [(t, True) for t in ts] if ts and not isinstance(ts[0], tuple) else ts
                by_shadow = {}
                for t, sh in plain:
                    by_shadow.setdefault(sh and shadow, []).append(t)
                for sh, lst in by_shadow.items():
                    ism_actor("%s_%s_%s" % (label, key, mk), G[key], M[mk], lst, sh)
                    n += len(lst)
            else:
                ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
                n += len(ts)
        for t in self.texts:
            text_now(*t)
        log("instanced %d pieces in %d actors; %d number plates" % (n, len(self.q), len(self.texts)))
        self.q, self.texts = {}, []


def text_now(label, txt, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", txt)
    except Exception:  # noqa: BLE001
        c.set_text(txt)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("plates")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


class Frame:
    """A local frame: lx forward, ly left, z up from oz."""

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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ blocks
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return x0, x1, y0, y1


def front_yaw(block):
    """The side of the block facing the district centre (as jobs 39/84 build it)."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    mx, my = DP.DISTRICTS[THEME]["centre"]
    dx, dy = mx - cx, my - cy
    if abs(dx) < 1000.0 and abs(dy) < 1000.0:
        return 0.0
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def flat_spot(clear, cx, cy, w, d, yaw, h, what, max_step=STEP_MAX, water=None):
    """Ground z at (cx, cy) when a w x d footprint (turned yaw) is clear to height h, stays off every water
    shape, and the ground under its four corners varies by no more than max_step. Claims the box.
    Else None (logged)."""
    r = math.radians(yaw)
    hx, hy = w / 2.0, d / 2.0
    corners = [(hx, hy), (hx, -hy), (-hx, hy), (-hx, -hy), (0.0, 0.0)]
    zs = []
    for lx, ly in corners:
        wx = cx + math.cos(r) * lx - math.sin(r) * ly
        wy = cy + math.sin(r) * lx + math.cos(r) * ly
        z = clear.ground(wx, wy)
        if z is None:
            log("skip %s: no ground" % what)
            return None
        zs.append(z)
    if max(zs) - min(zs) > max_step:
        log("skip %s: ground falls %.0f cm under it" % (what, max(zs) - min(zs)))
        return None
    if water and not clear_of_water(water, cx, cy, w, d, yaw):
        log("skip %s: over water" % what)
        return None
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    z = zs[4]
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


# ------------------------------------------------------------------ the five pieces
def picket_fence(b, f, lx, ly, length, yaw=0.0, gate=True):
    """A white picket run along local x of its turn: posts, two rails, pickets, one gate gap in the middle."""
    ff = f.sub(lx, ly, yaw)
    gap = 130.0 if gate and length >= 500.0 else 0.0
    half = length / 2.0
    segs = [(-half, -gap / 2.0), (gap / 2.0, half)] if gap else [(-half, half)]
    for s0, s1 in segs:
        seglen = s1 - s0
        if seglen < 60.0:
            continue
        mid = (s0 + s1) / 2.0
        ff.box("fence_rail", "white", mid, 0.0, 34.0, 40.0, seglen, 4.0)
        ff.box("fence_rail", "white", mid, 0.0, 72.0, 78.0, seglen, 4.0)
        n = max(1, int(seglen / 14.0))
        for i in range(n + 1):
            px = s0 + seglen * i / n
            ff.box("fence_picket", "white", px, 0.0, -10.0, 96.0, 9.0, 3.0)
        npost = max(2, int(round(seglen / 180.0)) + 1)
        for i in range(npost):
            px = s0 + seglen * i / (npost - 1)
            ff.box("fence_post", "white", px, 0.0, -40.0, 108.0, 10.0, 10.0)
            ff.box("fence_cap", "white", px, 0.0, 107.0, 114.0, 14.0, 14.0)
    if gap:
        for sx in (-1.0, 1.0):
            ff.box("fence_post", "white", sx * gap / 2.0, 0.0, -40.0, 112.0, 12.0, 12.0)
            ff.box("fence_cap", "white", sx * gap / 2.0, 0.0, 111.0, 119.0, 16.0, 16.0)
    bump("fence runs")


def hedge_bed(b, f, lx, ly, length, yaw=0.0, light=True):
    """A clipped box hedge in a soil bed with a low stone edging, plus a bollard glow cap every ~4 m."""
    ff = f.sub(lx, ly, yaw)
    ff.box("hedge_edge", "stone", 0.0, 0.0, -30.0, 16.0, length, 64.0)
    ff.box("hedge_soil", "soil", 0.0, 0.0, 14.0, 20.0, length - 12.0, 52.0)
    ff.box("hedge", "box_leaf", 0.0, 0.0, 19.0, 86.0, length - 12.0, 50.0)
    ff.box("hedge_top", "box_leaf", 0.0, 0.0, 85.0, 100.0, (length - 12.0) * 0.94, 44.0)
    if light:
        n = max(1, int(round(length / 420.0)))
        for i in range(n):
            px = -length / 2.0 + length * (i + 0.5) / n
            ff.cyl("hedge_bollard", "black", px, 44.0, -30.0, 46.0, 6.0)
            ff.cyl("hedge_glow", "lens", px, 44.0, 45.0, 54.0, 6.5)
    bump("hedges")


def mailbox(b, f, lx, ly, number, yaw=0.0):
    """A black post with a white letter box, a red flag and a number plate facing the street."""
    ff = f.sub(lx, ly, yaw)
    ff.box("mail_post", "black", 0.0, 0.0, -30.0, 107.0, 8.0, 8.0)
    ff.box("mail_arm", "black", 0.0, 0.0, 99.0, 107.0, 44.0, 6.0)
    ff.box("mail_box", "white", 4.0, 0.0, 105.0, 130.0, 52.0, 24.0)
    ff.rod("mail_top", "white", 4.0, 0.0, 130.0, 52.0, 12.0, yaw=0.0, pitch=90.0)
    ff.box("mail_flag", "flag_red", 4.0, 14.0, 112.0, 142.0, 2.5, 2.0)
    ff.box("mail_flag", "flag_red", 4.0, 14.0, 138.0, 142.0, 14.0, 2.0)
    ff.box("mail_plate", "black", 31.0, 0.0, 110.0, 126.0, 1.5, 26.0)
    x, y = ff.world(32.5, 0.0)
    bump("mailboxes")
    b.text("mail_number_%d_%s" % (COUNT["mailboxes"], number), number, x, y, ff.oz + 118.0, ff.yaw, 11.0,
           (240, 240, 235))


def car_put(B, car, lx, ly, lz, part, meshkey, matkey, sx=100.0, sy=100.0, sz=100.0, pitch=0.0,
            roll=0.0, shadow=True):
    gr = math.radians(car.get("grade", 0.0))
    x, y = rel(car["x"], car["y"], car["yaw"], lx, ly)
    z = car["z"] + lz * math.cos(gr) + lx * math.sin(gr)
    B.mesh("car_%s" % part, meshkey, matkey,
           xform(x, y, z, car["yaw"], pitch + car.get("grade", 0.0), roll, sx / 100.0, sy / 100.0, sz / 100.0),
           shadow)


def build_car(B, rng, car, paint):
    kind = car["kind"]
    k = CAR_KINDS[kind]
    car_put(B, car, 0, 0, 0, "body", "car_body_" + kind, "paint_" + paint)
    car_put(B, car, 0, 0, 0, "glass", "car_glass_" + kind, "car_glass")
    car_put(B, car, 0, 0, 0, "trim", "car_trim_" + kind, "car_trim")
    w = k["wheel"]
    for s in (-1.0, 1.0):
        ly = s * (k["bw"] + 1.0 - k["tw"] / 2.0)
        for lxx in (-k["ax"], k["ax"]):
            car_put(B, car, lxx, ly, k["wr"], "tyre", "car_tyre_" + w, "car_tyre",
                    2 * k["wr"], k["tw"], 2 * k["wr"])
            car_put(B, car, lxx, ly + (1.5 if s > 0 else -1.5), k["wr"], "rim", "car_rim_" + w,
                    2 * k["wr"], k["tw"], 2 * k["wr"], shadow=False)
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    gr = math.radians(car.get("grade", 0.0))
    gd = car.get("grade", 0.0)
    # head/tail lamps as small emissive boxes in the car frame (Batch.box takes the centre). They are turned and
    # pitched with the body: at yaw 0 they stuck out sideways on north/south cars (fix 157, point 2).
    for ly in (-k["hy"], k["hy"]):
        x, y = rel(car["x"], car["y"], car["yaw"], hx, ly)
        B.box("car_head", "car_head", x, y, car["z"] + lx_adjust(hx, gr) + hz, 6.0, k["lw"], hh,
              yaw=car["yaw"], pitch=gd)
        x, y = rel(car["x"], car["y"], car["yaw"], tx, ly)
        B.box("car_tail", "car_tail", x, y, car["z"] + lx_adjust(tx, gr) + tz, 4.0, k["lw"], th,
              yaw=car["yaw"], pitch=gd)
    zf, zr = k["plate"]
    half = k["len"] / 2.0
    if zf is not None:
        x, y = rel(car["x"], car["y"], car["yaw"], half + 0.6, 0.0)
        B.box("car_plate", "car_plate", x, y, car["z"] + lx_adjust(half, gr) + zf, 1.2, 52.0, 11.0,
              yaw=car["yaw"], pitch=gd)
    x, y = rel(car["x"], car["y"], car["yaw"], -half - 0.6, 0.0)
    B.box("car_plate", "car_plate", x, y, car["z"] + lx_adjust(-half, gr) + zr, 1.2, 52.0, 11.0,
          yaw=car["yaw"], pitch=gd)
    bump("cars")


def lx_adjust(lx, gr):
    return lx * math.sin(gr)


def driveway_car(b, clear, rng, cx, cy, yaw, block, kind=None, paint=None):
    """One parked car on a drive apron at (cx, cy), nose along yaw. Flat clear spot claimed."""
    kind = kind or rng.choice(["sedan", "sedan", "hatch", "suv", "coupe"])
    paint = paint or rng.choice(CAR_PAINTS)
    k = CAR_KINDS[kind]
    r = math.radians(yaw)
    pts = []
    for dx in (k["len"] / 2.0, 0.0, -k["len"] / 2.0):
        wx = cx + math.cos(r) * dx
        wy = cy + math.sin(r) * dx
        z = clear.ground(wx, wy)
        if z is None:
            log("skip driveway car %s: no ground under its %s" % (block, ("nose", "middle", "tail")[len(pts)]))
            return False
        pts.append(z)
    if max(pts) - min(pts) > STEP_MAX:
        log("skip driveway car %s: apron falls %.0f cm under it" % (block, max(pts) - min(pts)))
        return False
    c, s = abs(math.cos(r)), abs(math.sin(r))
    hl, hw = k["len"] / 2.0 + RIM, (k["bw"] + 3.0) + RIM
    hx, hy = c * hl + s * hw, s * hl + c * hw
    g = (pts[0] + pts[2]) / 2.0
    what = "driveway car %s %s" % (block, kind)
    if not clear.is_clear(cx - hx, cx + hx, cy - hy, cy + hy, g + 4.0, g + 200.0, margin=10.0, what=what):
        return False
    car = {"x": cx, "y": cy, "yaw": yaw, "kind": kind,
           "grade": math.degrees(math.atan2(pts[0] - pts[2], k["len"])), "z": g}
    bb = Batch()
    build_car(bb, rng, car, paint)
    b.merge(bb)
    clear.claim(cx - hx, cx + hx, cy - hy, cy + hy, g, g + 200.0)
    return True


def lounger_set(b, f, lx, ly, yaw, rng, umbrella=True):
    """A sun lounger facing local +x, a side table, and every other one a beach umbrella."""
    ff = f.sub(lx, ly, yaw)
    for dx, dy in ((-80.0, -30.0), (-80.0, 30.0), (80.0, -30.0), (80.0, 30.0)):
        ff.box("lounger_leg", "steel", dx, dy, -30.0, 19.0, 4.0, 4.0)
    ff.box("lounger_frame", "white", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    mk = rng.choice(["canvas", "canvas_sage"])
    ff.box("lounger_cushion", mk, 25.0, 0.0, 29.0, 38.0, 130.0, 64.0)
    ff.box("lounger_back", mk, -62.0, 0.0, 48.0, 60.0, 60.0, 64.0, pitch=40.0)
    ff.cyl("lounger_table_top", "tabletop", 0.0, 90.0, 44.0, 48.0, 26.0)
    ff.cyl("lounger_table_stem", "steel", 0.0, 90.0, -30.0, 45.0, 2.5)
    if umbrella:
        ff.cyl("lounger_umb_base", "stone", 0.0, -95.0, -30.0, 8.0, 30.0)
        ff.cyl("lounger_umb_pole", "steel", 0.0, -95.0, 7.0, 230.0, 2.5)
        ff.cone("lounger_umb_canopy", "canvas", 0.0, -95.0, 225.0, 285.0, 150.0)
        ff.ell("lounger_umb_tip", "steel", 0.0, -95.0, 288.0, 4.0, 4.0, 6.0)
    bump("lounger sets")


# ------------------------------------------------------------------ per-block dressing
def dress_block(b, clear, block):
    x0, x1, y0, y1 = block_inner(block)
    rng = random.Random(OP.seed(block) + 9107)
    fy = front_yaw(block)
    # frame on the block centre, yaw = front (local +x faces the street the block fronts onto)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    f = Frame(b, cx, cy, 0.0, fy)
    fx0 = -((x1 - x0) / 2.0 - LINE_KEEP)
    fx1 = (x1 - x0) / 2.0 - LINE_KEEP
    fy0 = -((y1 - y0) / 2.0 - LINE_KEEP)
    fy1 = (y1 - y0) / 2.0 - LINE_KEEP
    placed = {"cars": 0, "fences": 0, "hedges": 0, "boxes": 0}

    # --- driveway cars: aprons just inside the front line, parallel to the street
    for i in range(6):
        if placed["cars"] >= 2:
            break
        side = rng.choice([-1.0, 1.0])
        along = rng.uniform(fy0 + 900.0, fy1 - 900.0)
        depth = (x1 - x0) / 2.0 - rng.uniform(700.0, 1500.0)
        lx, ly = depth, along
        wx, wy = f.world(lx, ly)
        if driveway_car(b, clear, rng, wx, wy, fy + (0.0 if side > 0 else 180.0), block):
            placed["cars"] += 1

    # --- garden fences: runs parallel to the front line on clear lawn spots
    for i in range(10):
        if placed["fences"] >= 3:
            break
        length = rng.uniform(520.0, 860.0)
        lx = (x1 - x0) / 2.0 - rng.uniform(500.0, 1400.0)
        ly = rng.uniform(fy0 + length / 2.0 + 100.0, fy1 - length / 2.0 - 100.0)
        z = flat_spot(clear, *f.world(lx, ly), length + 40.0, 120.0, fy + 90.0, 130.0,
                      "garden fence %s" % block, max_step=60.0)
        if z is None:
            continue
        ff = Frame(b, *f.world(lx, ly), z, fy + 90.0)
        picket_fence(b, ff, 0.0, 0.0, length, yaw=0.0, gate=(i % 2 == 0))
        placed["fences"] += 1

    # --- hedges: edging runs anywhere clear inside the block
    for i in range(14):
        if placed["hedges"] >= 6:
            break
        length = rng.uniform(220.0, 460.0)
        turn = rng.choice([0.0, 90.0])
        if turn == 0.0:
            lx = rng.uniform(fx0 + length / 2.0 + 200.0, fx1 - length / 2.0 - 200.0)
            ly = rng.uniform(fy0 + 200.0, fy1 - 200.0)
        else:
            lx = rng.uniform(fx0 + 200.0, fx1 - 200.0)
            ly = rng.uniform(fy0 + length / 2.0 + 200.0, fy1 - length / 2.0 - 200.0)
        w = f.world(lx, ly)
        z = flat_spot(clear, w[0], w[1], length + 40.0, 120.0, fy + turn, 130.0,
                      "hedge %s" % block, max_step=60.0)
        if z is None:
            continue
        ff = Frame(b, w[0], w[1], z, fy + turn)
        hedge_bed(b, ff, 0.0, 0.0, length, yaw=0.0, light=(i % 2 == 0))
        placed["hedges"] += 1

    # --- mailboxes: spaced along the front garden line
    front_in = (x1 - x0) / 2.0 - 260.0
    slots = max(2, int((fy1 - fy0) / 1400.0))
    for i in range(slots + 1):
        if placed["boxes"] >= 5:
            break
        ly = fy0 + 700.0 + (fy1 - fy0 - 1400.0) * i / max(1, slots)
        w = f.world(front_in, ly)
        z = flat_spot(clear, w[0], w[1], 90.0, 90.0, fy, 160.0, "mailbox %s" % block, max_step=40.0)
        if z is None:
            continue
        ff = Frame(b, w[0], w[1], z, fy)
        mailbox(b, ff, 0.0, 0.0, rng.choice(HOUSE_NUMBERS), yaw=0.0)
        placed["boxes"] += 1

    log("block %s: %d driveway cars, %d fences, %d hedges, %d mailboxes"
        % (block, placed["cars"], placed["fences"], placed["hedges"], placed["boxes"]))
    return placed


def pool_anchors():
    """World spots of the resort lagoons and community pools jobs 39/84 already built (their sand/water
    instances), de-duplicated to one anchor per pool."""
    spots = []
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not label.startswith(("oswx_", "hdix_")):
            continue
        low = label.lower()
        if "pool" not in low and "beach" not in low and "sand" not in low and "spa" not in low:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            try:
                n = c.get_instance_count()
            except Exception:  # noqa: BLE001
                continue
            for i in range(n):
                try:
                    t = c.get_instance_transform(i, True)
                except Exception:  # noqa: BLE001
                    continue
                p = t.translation
                spots.append((p.x, p.y, p.z))
    anchors = []
    for s in spots:
        if all(math.hypot(s[0] - q[0], s[1] - q[1]) > 1500.0 for q in anchors):
            anchors.append(s)
    log("pool anchors: %d instances -> %d pools" % (len(spots), len(anchors)))
    return anchors


def water_shapes():
    """Footprints of the water jobs 39/84 built (lagoon, lap pool, spa, pond), found at run time:
    (cx, cy, yaw, rx, ry, kind), kind 'ellipse' for round pieces and 'rect' for boxes.
    Clearance.ground() stands on water like any other surface, so loungers must stay off these (fix 157, point 1)."""
    shapes = []
    labels = set()
    for a in ea.get_all_level_actors():
        try:
            label = a.get_actor_label()
        except Exception:  # noqa: BLE001
            continue
        if not label.startswith(("oswx_", "hdix_")) or "water" not in label.lower():
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            kind = "ellipse" if sm is not None and "cylinder" in sm.get_name().lower() else "rect"
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    try:
                        t = c.get_instance_transform(i, True)
                    except Exception:  # noqa: BLE001
                        continue
                    p, s = t.translation, t.scale3d
                    shapes.append((p.x, p.y, (t.rotation.rotator() if hasattr(t.rotation, 'rotator') else t.rotation).yaw, abs(s.x) * 50.0, abs(s.y) * 50.0, kind))
                    labels.add(label)
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                shapes.append((o.x, o.y, 0.0, e.x, e.y, "rect"))
                labels.add(label)
    shapes = [s for s in shapes if s[3] > 1.0 and s[4] > 1.0]
    log("water shapes: %d found from %s" % (len(shapes), ", ".join(sorted(labels)) or "nothing"))
    return shapes


def footprint_points(cx, cy, w, d, yaw, step=20.0):
    """The turned footprint's centre, corners and a point every `step` cm along each edge, in world coordinates."""
    r = math.radians(yaw)
    cr, sr = math.cos(r), math.sin(r)
    hx, hy = w / 2.0, d / 2.0
    local = [(0.0, 0.0)]
    for (ax, ay), (bx, by) in (((-hx, -hy), (hx, -hy)), ((hx, -hy), (hx, hy)),
                              ((hx, hy), (-hx, hy)), ((-hx, hy), (-hx, -hy))):
        n = max(1, int(math.ceil(math.hypot(bx - ax, by - ay) / step)))
        for i in range(n + 1):
            t = i / float(n)
            local.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return [(cx + cr * lx - sr * ly, cy + sr * lx + cr * ly) for lx, ly in local]


def clear_of_water(shapes, cx, cy, w, d, yaw, step=20.0):
    """True when the turned w x d footprint lies wholly outside every water shape.

    The whole outline is tested, not just its corners and centre: an ellipse can cut across an edge while
    every corner and the centre stay outside it (fix 167: lagoon 860 x 660, footprint 480 x 420 at
    (1060, 0) yaw 90 - the edge at x 850 is inside the lagoon at y 0). So the footprint edge is sampled
    every `step` cm (the ellipse test is exact at every sampled point), and a shape centre inside the
    footprint is tested exactly too, for a shape too small to hit a sample. Boxes use the footprint's box
    in their frame, which errs on the safe side (a maybe-overlap counts as one)."""
    r = math.radians(yaw)
    hx, hy = w / 2.0, d / 2.0
    cr, sr = math.cos(r), math.sin(r)
    pts_world = footprint_points(cx, cy, w, d, yaw, step)
    for sx, sy, syaw, rx, ry, kind in shapes:
        a = math.radians(syaw)
        ca, sa = math.cos(a), math.sin(a)
        dx, dy = cx - sx, cy - sy
        pts = [(ca * (x - sx) + sa * (y - sy), -sa * (x - sx) + ca * (y - sy)) for x, y in pts_world]
        if kind == "ellipse":
            lx, ly = cr * dx + sr * dy, -sr * dx + cr * dy      # the shape centre in the footprint's frame
            if (abs(lx) <= hx and abs(ly) <= hy) or \
                    any((px / rx) ** 2 + (py / ry) ** 2 < 1.0 for px, py in pts):
                return False
        else:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            if min(xs) < rx and -rx < max(xs) and min(ys) < ry and -ry < max(ys):
                return False
    return True


def dress_pools(b, clear, anchors, rng, water=()):
    groups = 0
    for ax, ay, az in anchors:
        if groups >= 24:
            break
        gz = clear.ground(ax, ay)
        if gz is None:
            continue
        for k in range(8):
            if groups >= 24:
                break
            ang = rng.uniform(0.0, 360.0)
            rad = rng.uniform(750.0, 1500.0)
            px, py = ax + math.cos(math.radians(ang)) * rad, ay + math.sin(math.radians(ang)) * rad
            z = flat_spot(clear, px, py, 480.0, 420.0, ang + 180.0, 320.0,
                          "pool loungers", max_step=50.0, water=water)
            if z is None:
                continue
            ff = Frame(b, px, py, z, ang + 180.0)
            lounger_set(b, ff, 0.0, -70.0, 0.0, rng, umbrella=False)
            lounger_set(b, ff, 0.0, 70.0, 0.0, rng, umbrella=False)
            # one shared beach umbrella, a side table and a flower pot between the pair
            ff.cyl("pool_umb_base", "stone", -120.0, 0.0, -30.0, 8.0, 30.0)
            ff.cyl("pool_umb_pole", "steel", -120.0, 0.0, 7.0, 230.0, 2.5)
            ff.cone("pool_umb_canopy", "canvas", -120.0, 0.0, 225.0, 285.0, 120.0)
            ff.ell("pool_umb_tip", "steel", -120.0, 0.0, 288.0, 4.0, 4.0, 6.0)
            ff.cyl("pool_table_top", "tabletop", 60.0, 0.0, 44.0, 48.0, 30.0)
            ff.cyl("pool_table_stem", "steel", 60.0, 0.0, -30.0, 45.0, 2.5)
            ff.box("pool_pot", "planter", 150.0, -140.0, -30.0, 42.0, 46.0, 46.0)
            ff.box("pool_soil", "soil", 150.0, -140.0, 38.0, 43.0, 38.0, 38.0)
            ff.ell("pool_bloom", "flower_white", 150.0, -140.0, 62.0, 24.0, 24.0, 20.0)
            groups += 1
    log("pool loungers: %d pairs placed round %d pools" % (groups, len(anchors)))
    return groups


# ------------------------------------------------------------------ run
def main():
    try:
        load_assets()
    except Exception as e:  # noqa: BLE001
        log("FATAL before any destroy: %s\n%s" % (e, traceback.format_exc()))
        write_log()
        raise

    try:
        removed = 0
        for a in list(ea.get_all_level_actors()):
            try:
                if a.get_actor_label().startswith(P):
                    ea.destroy_actor(a)
                    removed += 1
            except Exception:  # noqa: BLE001
                continue
        log("removed %d %s* actors" % (removed, P))

        clear = CC.Clearance(own_prefix=P, log=log)
        b = Batch()
        totals = {"cars": 0, "fences": 0, "hedges": 0, "boxes": 0}

        blocks = DP.theme_blocks(THEME)
        log("blocks: %s" % ", ".join(blocks))
        for block in blocks:
            try:
                bb = Batch()
                got = dress_block(bb, clear, block)
                b.merge(bb)
                for k in totals:
                    totals[k] += got[k]
            except Exception as e:  # noqa: BLE001
                SKIPPED.append(block)
                log("block %s FAILED: %s\n%s" % (block, e, traceback.format_exc()))

        try:
            anchors = pool_anchors()
            water = water_shapes()
            rng = random.Random(OP.seed("neighborhoods-life") + 91)
            bb = Batch()
            groups = dress_pools(bb, clear, anchors, rng, water)
            b.merge(bb)
            totals["lounger_pairs"] = groups
        except Exception as e:  # noqa: BLE001
            log("pools FAILED: %s\n%s" % (e, traceback.format_exc()))

        b.flush()
        log("totals: %s; skipped blocks: %s" % (totals, SKIPPED or "none"))
        log("clearance skips: %d" % clear.skipped)
    except Exception as e:  # noqa: BLE001
        log("FATAL: %s\n%s" % (e, traceback.format_exc()))
        raise
    finally:
        write_log()


def write_log():
    try:
        path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write("counts: %s\n" % COUNT)
    except Exception as e:  # noqa: BLE001
        print("could not write log: %s" % e)


main()
