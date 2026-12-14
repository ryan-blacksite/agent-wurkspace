"""par_walk_of_fame: Walk of fame boulevard (job 1106).

SWARM.md job table, row 1106, word for word:
"| 1106 | `par_walk_of_fame` | Walk of fame boulevard: a star-paved boulevard with red-carpet cafes and a photo plaza | `pwofx_` | `City/Paradise/WalkOfFame` |  | open |"

What it builds (label prefix pwofx_, folder City/Paradise/WalkOfFame; engine shapes and existing
materials only, no new assets). On the Cinema Quarter blocks (district_plan.theme_blocks("cinema"):
A-D x S9-S10, the same ground r3_cinema_life dresses), every kit stands on probed ground inside its
block (12 m inside the block line, so streets, sidewalks, kerbs and crossings are never touched);
a kit with no ground, steep ground or anything in the way is tried at fallback spots, then skipped
and logged:
  star boulevard segment (up to 4): a ground-following paved strip with a red-carpet runner down
      its centre, five brass star medallions on dark stone discs set into the carpet (each with a
      name plaque), brass stanchions with red rope swags along both carpet edges, four red-carpet
      cafe sets (table, two chairs, umbrella on a carpet mat) facing the walk, end planters, lamp
      posts at the corners and lit poster pylons flanking the entry, where room allows.
  photo plaza (up to 2): a paved square with a red-carpet mat and one large star medallion at its
      centre, a step-and-repeat photo wall (black wall, brass trim, glowing tile grid and the lit
      WALK OF FAME title) along one edge, two lit poster pylons, benches facing the wall, corner
      lamps and a row of warm bulbs along the wall top.
  star cafe fallback (per block the long segment did not fit): a small paved pad with a carpet mat,
      one star medallion, one cafe set and a standing name sign, so every block still gets a piece
      of the walk where a small spot is clear.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pwofx_, and nothing
  else. It never moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material).
- No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only, after job 197 r3_cinema):
    py "Scripts/par_walk_of_fame.py"
Log: par_walk_of_fame.txt next to this script.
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

P = "pwofx_"
FOLDER = "City/Paradise/WalkOfFame"
THEME = "cinema"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SHOP = "/Game/City/Shops/"
SG = "/Game/City/Signage/"
EXT = "/Game/Materials/Exterior/"
PD = "/Game/Bay/ParkDetail/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed. All paths verified under unreal/Content/ on main (same palette as r3_cinema_life.py);
# no shared material is ever edited, and no new asset is created.
MATS = {
    "stone": [SF + "M_SF_Stone", PLZ + "M_PLZ_Stone"],
    "stone_light": [SF + "M_SF_StoneLight", RB + "M_RBT_Limestone"],
    "dark_stone": [RB + "M_RB_DarkStone", SF + "M_SF_BlackStone"],
    "plinth": [PLZ + "M_PLZ_Stone", SF + "M_SF_Stone"],
    "warm_glass": [SHOP + "M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "soffit_glow": [EXT + "M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "dark_metal": [SF + "M_SF_BlackMetal", SHOP + "M_SHOP_DarkMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "awning_red": [SF + "M_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_cream": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_Stone"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "shrub": [PLZ + "M_PLZ_Shrub", PD + "MI_ParkX_Leaf_shrub_a"],
    "rope_red": [LX + "M_Lifex_FlowerRed", SF + "M_SF_AwningRed"],
    "carpet": [SF + "M_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "M_SF_StoneLight"],
    "marquee_face": [SG + "M_SGN_Panel", SF + "M_SF_StoneLight"],
}

CAFE_NAMES = ["CAFE ETOILE", "CAFE VELOURS", "CAFE LUMIERE", "CAFE ROSALBA"]
STAR_NAMES = ["AVA LUMINA", "MILO VANCE", "NADIA ROSE", "THEO HARLOW",
              "IRIS VALENTINE", "JUNE CARRAWAY", "ELIAS CROWE", "MAYA SOLENNE"]
POSTER_TITLES = ["WALK OF FAME", "STARLIGHT PARADE", "THE SILVER REEL", "MIDNIGHT REEL"]
POSTER_SUBS = ["EST. MMXXVI", "NOW SHOWING", "ONE NIGHT ONLY", "GRAND PREMIERE"]

# ================================================================== shared kit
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

INSET = 1200.0      # kits stay 12 m inside the block line: streets and sidewalks untouched
MAX_SEGMENTS = 4
MAX_PLAZAS = 2
STAR_SEQ = [0]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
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


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "lit", "bulb", "neon", "wire", "sign", "screen", "rope")


class Batch:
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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ball(self, label, mk, x, y, z, r):
        if r < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, r / 50.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, x0, y0, z0, x1, y1, z1, r):
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        seg = math.hypot(dx, dy, dz)
        if seg < 0.5 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        horiz = math.hypot(dx, dy)
        pitch = 90.0 - math.degrees(math.atan2(dz, horiz)) if horiz > 1e-6 else (90.0 if dz <= 0 else -90.0)
        self.cyl(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, seg, r, yaw, pitch, 0.0)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def relabel(self, tag):
        self.texts = [(tag + t[0],) + t[1:] for t in self.texts]
        self.lights = [(tag + li[0],) + li[1:] for li in self.lights]

    def count(self):
        return sum(len(ts) for ts in self.q.values())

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


def text_now(label, text, x, y, z, yaw, size, rgb):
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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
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

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ball(self, label, mk, lx, ly, zc, r):
        x, y = self.world(lx, ly)
        self.b.ball(label, mk, x, y, self.oz + zc, r)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def seg(self, label, mk, lx0, ly0, zc0, lx1, ly1, zc1, r):
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        self.b.seg(label, mk, x0, y0, self.oz + zc0, x1, y1, self.oz + zc1, r)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        # NOTE: order is size, rgb, yaw (Batch.text takes yaw, size, rgb instead).
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, spots, paving
def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_spot(clear, cx, cy, w, d, h, yaw, what, slope=200.0, margin=50.0, claim=True):
    """A clear kit spot: flat probed ground and a clear box. Claims it (unless claim=False, in
    which case the caller claims after building) and returns (x, y, z, yaw)."""
    gs = sample_ground(clear, cx, cy, w, d, yaw)
    if gs is None:
        log(f"skip {what}: no ground")
        return None
    if gs[1] - gs[0] > slope:
        log(f"skip {what}: ground varies more than {slope:.0f} cm")
        return None
    gz = (gs[0] + gs[1]) / 2.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, gz + h, margin=margin, what=what):
        return None
    if claim:
        clear.claim(x0, x1, y0, y1, gz - 30.0, gz + h)
    return (cx, cy, gz, yaw)


def pave_tiles(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                                  ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = clear.ground(wx, wy)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            bx0, bx1, by0, by1 = rect_bounds(wx, wy, tx, ty, f.yaw)
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            zj = ((i * 7 + j * 13) % 5) * 0.12
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def carpet_strip(b, clear, f, x0, x1, ymid, width, nseg):
    """Ground-following red carpet segments along local x centred on ymid. Tops sit ~5.5 cm over
    each segment's probed ground, clear of the paving tiles below (tops ~ground+1.5)."""
    segw = (x1 - x0) / float(nseg)
    n = 0
    for i in range(nseg):
        lx = x0 + segw * (i + 0.5)
        wx, wy = f.world(lx, ymid)
        gp = clear.ground(wx, wy)
        if gp is None:
            continue
        f.box("carpet", "carpet", lx, ymid, gp - f.oz + 2.0, gp - f.oz + 5.5, segw, width)
        n += 1
    bump("carpet segments", n)
    return n


# ------------------------------------------------------------------ small parts
def cafe_set(f, rng, lx, ly, z0, umbrella="umbrella"):
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-10.0, 10.0)
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        cf = f.sub(cx, cy, a + 180.0, z0)
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(lx, ly, a, 72.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 152.0, 212.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 38.0, z0 + h - 40.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 42.0, z0 + h - 34.0, 8.0)
    f.box("lamp_head", "glow_warm", lx, ly, z0 + h - 34.0, z0 + h + 18.0, 30.0, 30.0)
    f.box("lamp_cap", "black", lx, ly, z0 + h + 18.0, z0 + h + 28.0, 34.0, 34.0)
    bump("lamps")


def poster_pylon(f, lx, ly, z0, title, sub):
    """A freestanding double-sided lit poster case on a stone base."""
    f.box("poster_base", "stone", lx, ly, z0 - 2.0, z0 + 38.0, 220.0, 90.0)
    f.box("poster_trim", "brass", lx, ly, z0 + 38.0, z0 + 44.0, 224.0, 94.0)
    for sx in (-1.0, 1.0):
        f.box("poster_post", "dark_metal", lx + sx * 95.0, ly, z0 + 44.0, z0 + 250.0, 10.0, 76.0)
    f.box("poster_core", "black", lx, ly, z0 + 44.0, z0 + 250.0, 180.0, 10.0)
    for sy in (-1.0, 1.0):
        f.box("poster_glow", "warm_glass", lx, ly + sy * 7.0, z0 + 60.0, z0 + 234.0, 170.0, 3.0)
        f.text("poster_title", title, lx, ly + sy * 10.0, z0 + 150.0, 34.0, (255, 240, 210), -90.0 if sy < 0 else 90.0)
        f.text("poster_sub", sub, lx, ly + sy * 10.0, z0 + 108.0, 22.0, (255, 214, 150), -90.0 if sy < 0 else 90.0)
    for k in range(3):
        u = lx - 56.0 + k * 56.0
        f.box("poster_mull", "dark_metal", u, ly, z0 + 60.0, z0 + 234.0, 4.0, 16.0)
    f.box("poster_cap", "dark_metal", lx, ly, z0 + 250.0, z0 + 262.0, 220.0, 96.0)
    f.box("poster_light", "soffit_glow", lx, ly, z0 + 238.0, z0 + 250.0, 190.0, 70.0)
    bump("poster pylons")


def stanchion_row(f, clear, block, lx0, lx1, ly, step=300.0):
    """Brass stanchions with red rope swags along local x from lx0 to lx1 at fixed ly. Each post
    stands on its own probed ground so the row follows the terrain instead of floating."""
    n = max(2, int(abs(lx1 - lx0) / step) + 1)
    tops = []
    for i in range(n):
        lx = lx0 + (lx1 - lx0) * i / (n - 1.0)
        wx, wy = f.world(lx, ly)
        gp = clear.ground(wx, wy)
        if gp is None:
            continue
        if not clear.is_clear(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gp - 10.0, gp + 130.0,
                              margin=10.0, what=f"{block} stanchion"):
            continue
        clear.claim(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gp - 10.0, gp + 130.0)
        lz = gp - f.oz
        f.cyl("stanch_base", "brass", lx, ly, lz - 2.0, lz + 4.0, 18.0)
        f.cyl("stanch_post", "brass", lx, ly, lz + 4.0, lz + 92.0, 3.5)
        f.ball("stanch_ball", "brass", lx, ly, lz + 96.0, 6.5)
        tops.append((lx, lz + 80.0))
        bump("stanchions")
    for i in range(len(tops) - 1):
        x0, za = tops[i]
        x1, zb = tops[i + 1]
        segs = 7
        px, py, pz = None, None, None
        for k in range(segs + 1):
            t = k / segs
            wx, wy = f.world(x0 + (x1 - x0) * t, ly)
            wz = f.oz + (za + (zb - za) * t) - 16.0 * 4.0 * t * (1.0 - t)
            if px is not None:
                f.b.seg("rope", "rope_red", px, py, pz, wx, wy, wz, 3.0)
            px, py, pz = wx, wy, wz


def bench(f, lx, ly, z0):
    """A stone bench facing local +x (toward the photo wall): dark metal frame, stone seat and
    slatted back, a warm strip under the seat's front edge."""
    for dx in (-18.0, 18.0):
        for dy in (-70.0, 70.0):
            f.box("bench_leg", "dark_metal", lx + dx, ly + dy, z0, z0 + 44.0, 5.0, 5.0)
    f.box("bench_seat", "stone_light", lx, ly, z0 + 44.0, z0 + 49.0, 48.0, 190.0)
    f.box("bench_led", "glow_warm", lx + 25.0, ly, z0 + 41.0, z0 + 44.0, 3.0, 170.0)
    for dy in (-75.0, 75.0):
        f.box("bench_stile", "dark_metal", lx - 22.0, ly + dy, z0 + 44.0, z0 + 86.0, 4.0, 5.0, pitch=-8.0)
    f.box("bench_back_low", "stone_light", lx - 24.0, ly, z0 + 60.0, z0 + 68.0, 3.0, 180.0, pitch=-8.0)
    f.box("bench_back_high", "stone_light", lx - 27.0, ly, z0 + 76.0, z0 + 84.0, 3.0, 180.0, pitch=-8.0)
    bump("benches")


def planter_box(f, lx, ly, z0, mk="flower_red"):
    f.box("planter", "planter", lx, ly, z0 - 2.0, z0 + 48.0, 150.0, 70.0)
    f.ell("planter_shrub", "shrub", lx, ly, z0 + 78.0, 55.0, 28.0, 32.0)
    f.ell("planter_bloom", mk, lx, ly, z0 + 100.0, 40.0, 16.0, 14.0)
    bump("planters")


def star_medallion(f, lx, ly, z0, r, name):
    """A brass star set into a dark stone disc, with a name plaque on the +ly side facing the walk.
    z0 is the frame-relative top of the surface the disc sits on (carpet or paving); the disc base
    is embedded 0.5 cm so no surface shares a height with the one below."""
    f.cyl("star_disc", "dark_stone", lx, ly, z0 - 0.5, z0 + 3.5, r)
    for k in range(5):
        a = math.radians(k * 72.0 - 90.0)
        cx = lx + math.cos(a) * r * 0.52
        cy = ly + math.sin(a) * r * 0.52
        f.boxc("star_arm", "brass", cx, cy, z0 + 4.75, r * 1.05, r * 0.24, 2.5, yaw=math.degrees(a))
        f.ball("star_tip", "brass", lx + math.cos(a) * r * 0.97, ly + math.sin(a) * r * 0.97, z0 + 6.0, r * 0.08)
    f.cyl("star_boss", "brass", lx, ly, z0 + 3.5, z0 + 8.0, r * 0.22)
    pw = 60.0 + len(name) * 12.0
    py = ly + r + 42.0
    f.box("star_plaque", "dark_metal", lx, py, z0, z0 + 52.0, pw, 24.0)
    f.box("star_plaque_trim", "brass", lx, py, z0 + 50.0, z0 + 53.0, pw + 4.0, 28.0)
    f.text("star_name", name, lx, py - 14.0, z0 + 27.0, 20.0, (255, 240, 210), -90.0)
    bump("star medallions")


# ------------------------------------------------------------------ kits
def build_boulevard(b, clear, rng, block, seg_idx):
    """A star boulevard segment: paving, red-carpet runner, five star medallions, stanchion ropes,
    red-carpet cafe sets down both sides, planters, lamps and entry poster pylons."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d, h = 2600.0, 900.0, 650.0
    yaw = rng.choice((0.0, 90.0))
    ew, ed = (w, d) if yaw == 0.0 else (d, w)
    tries = [(cx, cy), (cx - 1500.0, cy), (cx + 1500.0, cy), (cx, cy - 1500.0), (cx, cy + 1500.0)]
    spot = None
    for tx, ty in tries:
        if not (x0 + INSET + ew / 2.0 <= tx <= x1 - INSET - ew / 2.0 and
                y0 + INSET + ed / 2.0 <= ty <= y1 - INSET - ed / 2.0):
            continue
        spot = find_spot(clear, tx, ty, w, d, h, yaw, f"{block} star boulevard", slope=100.0,
                         claim=False)
        if spot is not None:
            break
    if spot is None:
        log(f"  {block}: no clear boulevard run, skipped")
        return False
    sx, sy, gz, syaw = spot
    f = Frame(b, sx, sy, gz, syaw)
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -d / 2.0, d / 2.0)
    carpet_strip(b, clear, f, -1200.0, 1200.0, 0.0, 300.0, 10)
    for k, lx in enumerate((-1000.0, -500.0, 0.0, 500.0, 1000.0)):
        sz = spot_ok(clear, f, lx, 0.0, 150.0, 150.0, 60.0, f"{block} star medallion")
        if sz is not None:
            name = STAR_NAMES[STAR_SEQ[0] % len(STAR_NAMES)]
            STAR_SEQ[0] += 1
            star_medallion(f, lx, 0.0, sz - f.oz + 5.0, 110.0, name)
    stanchion_row(f, clear, block, -1200.0, 1200.0, -185.0)
    stanchion_row(f, clear, block, -1200.0, 1200.0, 185.0)
    for lx, ly in ((-700.0, -320.0), (700.0, -320.0), (-700.0, 320.0), (700.0, 320.0)):
        mz = spot_ok(clear, f, lx, ly, 150.0, 150.0, 300.0, f"{block} boulevard cafe")
        if mz is not None:
            f.box("cafe_mat", "carpet", lx, ly, mz - f.oz + 1.0, mz - f.oz + 4.0, 280.0, 280.0)
            cafe_set(f, rng, lx, ly, mz - f.oz + 4.0)
    for lx, ly in ((-1200.0, -330.0), (1200.0, 330.0)):
        pz = spot_ok(clear, f, lx, ly, 90.0, 90.0, 160.0, f"{block} boulevard planter")
        if pz is not None:
            planter_box(f, lx, ly, pz - f.oz,
                        "flower_red" if lx < 0 else "flower_white")
    for lx, ly in ((-1150.0, -380.0), (1150.0, -380.0), (-1150.0, 380.0), (1150.0, 380.0)):
        lz = spot_ok(clear, f, lx, ly, 60.0, 60.0, 480.0, f"{block} boulevard lamp")
        if lz is not None:
            lamp_post(f, lx, ly, lz - f.oz)
    for i, py in enumerate((-330.0, 330.0)):
        pz = spot_ok(clear, f, -1200.0, py, 130.0, 70.0, 300.0, f"{block} boulevard poster")
        if pz is not None:
            ti = (seg_idx + i) % len(POSTER_TITLES)
            poster_pylon(f, -1200.0, py, pz - f.oz, POSTER_TITLES[ti], POSTER_SUBS[ti])
    f.light("boul_light", 0.0, 320.0, 380.0, 700.0, 2200.0)
    x0c, x1c, y0c, y1c = rect_bounds(sx, sy, w, d, syaw)
    clear.claim(x0c, x1c, y0c, y1c, gz - 30.0, gz + h)
    bump("boulevard segments")
    log(f"  {block}: star boulevard segment")
    return True


def build_photo_plaza(b, clear, rng, block):
    """A photo plaza: paved square, carpet mat with one large star, step-and-repeat photo wall,
    poster pylons, benches facing the wall, corner lamps and a bulb row on the wall trim."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w = d = 1700.0
    h = 700.0
    yaw = rng.choice((0.0, 90.0))
    tries = [(cx + 1800.0, cy + 1800.0), (cx - 1800.0, cy - 1800.0), (cx - 1800.0, cy + 1800.0),
             (cx + 1800.0, cy - 1800.0), (cx, cy)]
    spot = None
    for tx, ty in tries:
        if not (x0 + INSET + w / 2.0 <= tx <= x1 - INSET - w / 2.0 and
                y0 + INSET + d / 2.0 <= ty <= y1 - INSET - d / 2.0):
            continue
        spot = find_spot(clear, tx, ty, w, d, h, yaw, f"{block} photo plaza", slope=100.0,
                         claim=False)
        if spot is not None:
            break
    if spot is None:
        log(f"  {block}: no clear photo plaza, skipped")
        return False
    sx, sy, gz, syaw = spot
    f = Frame(b, sx, sy, gz, syaw)
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -d / 2.0, d / 2.0)
    carpet_strip(b, clear, f, -380.0, 380.0, 0.0, 760.0, 4)
    sz = spot_ok(clear, f, 0.0, 0.0, 220.0, 220.0, 80.0, f"{block} plaza star")
    if sz is not None:
        star_medallion(f, 0.0, 0.0, sz - f.oz + 5.0, 170.0, "PARADISE WALK")
    # Step-and-repeat photo wall along the +x edge, base buried so it never floats.
    f.box("photo_wall", "black", 700.0, 0.0, -120.0, 320.0, 60.0, 1100.0)
    f.box("photo_trim", "brass", 665.0, 0.0, 300.0, 320.0, 4.0, 1100.0)
    f.text("photo_title", "WALK OF FAME", 660.0, 0.0, 200.0, 58.0, (255, 240, 210), 180.0)
    for r_i in range(2):
        for c_i in range(5):
            f.box("photo_tile", "glow_warm", 663.0, -400.0 + c_i * 200.0, 70.0 + r_i * 85.0, 124.0,
                  60.0, 3.0)
    for i in range(11):
        f.ball("photo_bulb", "bulb_warm", 663.0, -500.0 + i * 100.0, 335.0, 5.0)
    bump("photo walls")
    for i, py in enumerate((-550.0, 550.0)):
        pz = spot_ok(clear, f, -650.0, py, 130.0, 70.0, 300.0, f"{block} plaza poster")
        if pz is not None:
            ti = (len(block) + i) % len(POSTER_TITLES)
            poster_pylon(f, -650.0, py, pz - f.oz, POSTER_TITLES[ti], POSTER_SUBS[ti])
    for lx, ly in ((150.0, -450.0), (150.0, 450.0), (-250.0, 0.0)):
        bz = spot_ok(clear, f, lx, ly, 110.0, 110.0, 120.0, f"{block} plaza bench")
        if bz is not None:
            bench(f, lx, ly, bz - f.oz + 1.0)
    for lx, ly in ((-700.0, -700.0), (-700.0, 700.0)):
        lz = spot_ok(clear, f, lx, ly, 60.0, 60.0, 480.0, f"{block} plaza lamp")
        if lz is not None:
            lamp_post(f, lx, ly, lz - f.oz)
    f.light("plaza_light", 0.0, 0.0, 380.0, 700.0, 2200.0)
    x0c, x1c, y0c, y1c = rect_bounds(sx, sy, w, d, syaw)
    clear.claim(x0c, x1c, y0c, y1c, gz - 30.0, gz + h)
    bump("photo plazas")
    log(f"  {block}: photo plaza")
    return True


def build_star_cafe(b, clear, rng, block, name):
    """Fallback where the long boulevard did not fit: a small paved pad with a carpet mat, one
    star medallion, one red-carpet cafe set and a standing name sign on its own probed ground."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w = d = 900.0
    h = 450.0
    tries = [(cx, cy), (cx + 1800.0, cy), (cx - 1800.0, cy), (cx, cy + 1800.0), (cx, cy - 1800.0)]
    spot = None
    for tx, ty in tries:
        if not (x0 + INSET + w / 2.0 <= tx <= x1 - INSET - w / 2.0 and
                y0 + INSET + d / 2.0 <= ty <= y1 - INSET - d / 2.0):
            continue
        spot = find_spot(clear, tx, ty, w, d, h, 0.0, f"{block} star cafe", slope=100.0,
                         claim=False)
        if spot is not None:
            break
    if spot is None:
        log(f"  {block}: star cafe spot not clear, skipped")
        return False
    sx, sy, gz, _ = spot
    f = Frame(b, sx, sy, gz, rng.choice((0.0, 90.0)))
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -d / 2.0, d / 2.0)
    carpet_strip(b, clear, f, -360.0, 360.0, 0.0, 700.0, 3)
    sz = spot_ok(clear, f, -180.0, 0.0, 160.0, 160.0, 70.0, f"{block} fallback star")
    if sz is not None:
        sname = STAR_NAMES[STAR_SEQ[0] % len(STAR_NAMES)]
        STAR_SEQ[0] += 1
        star_medallion(f, -180.0, 0.0, sz - f.oz + 5.0, 120.0, sname)
    mz = spot_ok(clear, f, 230.0, 0.0, 160.0, 160.0, 300.0, f"{block} fallback cafe")
    if mz is not None:
        cafe_set(f, rng, 230.0, 0.0, mz - f.oz + 5.5)
    pz = spot_ok(clear, f, 230.0, 330.0, 90.0, 90.0, 160.0, f"{block} fallback planter")
    if pz is not None:
        planter_box(f, 230.0, 330.0, pz - f.oz, "flower_white")
    # Standing name sign on its own probed ground, clear of the pad furniture.
    swx, swy = f.world(0.0, -380.0)
    sgz = clear.ground(swx, swy)
    if (sgz is not None and clear.is_clear(swx - 230.0, swx + 230.0, swy - 40.0, swy + 40.0,
                                           sgz - 10.0, sgz + 350.0, margin=10.0,
                                           what=f"{block} star cafe sign")):
        clear.claim(swx - 230.0, swx + 230.0, swy - 40.0, swy + 40.0, sgz - 10.0, sgz + 350.0)
        sf = f.sub(0.0, -380.0, z=sgz - f.oz)
        for px in (-180.0, 180.0):
            sf.box("star_sign_post", "dark_metal", px, 0.0, -30.0, 340.0, 10.0, 10.0)
        sf.box("star_sign_bg", "dark_metal", 0.0, 0.0, 260.0, 340.0, 420.0, 6.0)
        sf.text("star_sign", name, 0.0, -6.0, 300.0, 44.0, (255, 240, 210), -90.0)
    f.light("star_light", 0.0, 0.0, 360.0, 600.0, 1800.0)
    x0c, x1c, y0c, y1c = rect_bounds(sx, sy, w, d, 0.0)
    clear.claim(x0c, x1c, y0c, y1c, gz - 30.0, gz + h)
    bump("star cafes")
    log(f"  {block}: star cafe {name}")
    return True


# ================================================================== main
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in ea.get_all_level_actors():
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {removed} old {P}* actors")

    master = Batch()
    blocks = DP.theme_blocks(THEME)
    log(f"cinema blocks for the walk of fame: {', '.join(sorted(blocks))}")
    rng = random.Random(1106)
    segments = 0
    plazas = 0

    for bname in sorted(blocks):
        bb = Batch()
        try:
            x0, x1, y0, y1 = OP.block(bname)
            gs = sample_ground(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0,
                               (x1 - x0) - 2 * INSET, (y1 - y0) - 2 * INSET)
            if gs is None:
                log(f"skip {bname}: no ground in block interior")
                SKIPPED.append(bname)
                continue
            if gs[1] - gs[0] > OP.SLOPE_BUILD:
                log(f"skip {bname}: ground varies more than {OP.SLOPE_BUILD:.0f} cm")
                SKIPPED.append(bname)
                continue
            built = False
            if segments < MAX_SEGMENTS:
                if build_boulevard(bb, clear, rng, bname, segments):
                    segments += 1
                    built = True
            if plazas < MAX_PLAZAS:
                if build_photo_plaza(bb, clear, rng, bname):
                    plazas += 1
                    built = True
            if not built:
                build_star_cafe(bb, clear, rng, bname, CAFE_NAMES[len(bname) % len(CAFE_NAMES)])
        except Exception as e:  # noqa: BLE001
            log(f"ERROR building {bname}: {e}\n{traceback.format_exc()}")
            SKIPPED.append(f"{bname}: {e}")
            continue
        if bb.count() or bb.texts or bb.lights:
            bb.relabel(bname + "_")
            master.merge(bb)
        else:
            log(f"  {bname}: nothing built (skipped)")
    master.flush()
    log(f"done. counts: {COUNT}; skipped: {SKIPPED or 'none'}")


try:
    main()
except Exception:  # noqa: BLE001
    log("FATAL:\n" + traceback.format_exc())
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
