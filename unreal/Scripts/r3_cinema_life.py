"""r3_cinema_life: ring 3 life (job 355; needs 197).

SWARM.md job table, row 355, word for word:
"| 355 | `r3_cinema_life` | Cinema Quarter street life: premiere carpets and rope lines, popcorn kiosks, lit poster cases, cafe terraces | `cinl_` | `City/Ring3/Cinema/Life` | 197 | open |"

SWARM.md, "### Ring 3 life (349-359, Dec 13): add-only", word for word (the parts that bind this job):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the buildings
190-198 put up, loaded with places to hang out (Ryan's utopia rule). Read that district's script first
(`r3_lakeside.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and
dress around them, never through them. Stand everything on `clear.ground(x, y)`, and where that finds
nothing or only water, skip the spot and log it (ring 3's landscape is unchecked). Stay off asphalt except
parked and moving cars (357); keep kerbs, crossings and building doors clear. Stay inside your district's
blocks from `outskirts_plan.DISTRICTS_RING3` (357-359 cover all of ring 3). Invented names only, no real
brands, no people, no browns on furniture."

What it builds (label prefix cinl_, folder City/Ring3/Cinema/Life; engine shapes and existing materials
only, no new assets). Read `r3_cinema.py` first and matches its look (stone, warm glass, brass, dark metal,
bulb-marquee glow). On the Cinema Quarter blocks (district_plan.theme_blocks("cinema"): A-D x S9-S10),
dressing the streets and forecourts around whatever the district script put up (every footprint is checked
clear at run time, so nothing lands through a building):
  premiere carpet (up to 4 blocks): a red-carpet runner on forecourt paving, brass stanchions with red
      rope swags down both sides, a step-and-repeat photo wall with the premiere title in lit letters at
      one end, lit poster pylons flanking the carpet.
  popcorn kiosk (1 per block where room): a striped-canopy cart with a lit glass case, popcorn bins,
      a POPCORN sign band, a menu board and a litter bin.
  lit poster cases (a row of 3 per block where room): freestanding double-sided pylons with warm glowing
      faces carrying invented film titles, on stone bases with brass trim.
  cafe terrace (1 per block where room): two or three cafe tables with chairs and market umbrellas,
      planter boxes with clipped shrubs, festoon poles with string lights, an A-frame menu board.
Every kit stands on probed ground inside its block (12 m inside the block line, so streets, sidewalks,
kerbs and crossings are never touched); a kit with no ground, steep ground or anything in the way is
tried at fallback spots, then skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with cinl_, and nothing else.
  It never moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material).
- No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only, after job 197 r3_cinema):
    py "Scripts/r3_cinema_life.py"
Log: r3_cinema_life.txt next to this script.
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

P = "cinl_"
FOLDER = "City/Ring3/Cinema/Life"
THEME = "cinema"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed. All paths verified under unreal/Content/ (same palette as r3_cinema.py).
MATS = {
    "stone": [SF + "M_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_light": [SF + "M_SF_StoneLight", "/Game/City/RealBuildings/M_RBT_Limestone"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", SF + "M_SF_StoneLight"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render", SF + "M_SF_StoneLight"],
    "dark_stone": ["/Game/City/RealBuildings/M_RB_DarkStone", SF + "M_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone", SF + "M_SF_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_White"],
    "glass": ["/Game/City/RealBuildings/M_RB_Glass", SF + "M_SF_Glass"],
    "shop_glass": [SF + "M_SF_Glass", "/Game/City/Shops/M_SHOP_Glass"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "window_lit": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "M_SF_DimBlinds"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "neon": [SF + "M_SF_TextNeon", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/RealBuildings/M_RB_Lantern"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "marquee_face": ["/Game/City/Signage/M_SGN_Panel", SF + "M_SF_StoneLight"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "dark_metal": [SF + "M_SF_BlackMetal", "/Game/City/Shops/M_SHOP_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_DarkMetal", "/Game/City/Rooftops/M_Roof_Black"],
    "awning_red": [SF + "M_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_cream": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "shop_stone": ["/Game/City/Shops/M_SHOP_Stone", SF + "M_SF_Stone"],
    "bark": [LX + "M_Lifex_Bark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_Stone"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "popcorn": [LX + "M_Lifex_FlowerGold"],
    "bench_wood": [LX + "M_Lifex_BenchWood"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "M_SF_StoneLight"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "rope_red": [LX + "M_Lifex_FlowerRed", SF + "M_SF_AwningRed"],
    "carpet": [SF + "M_SF_AwningRed", LX + "M_Lifex_AwningRed"],
}

PREMIERE_TITLES = ["MIDNIGHT REEL", "THE SILVER REEL", "STARLIGHT PARADE", "GILDED PREMIERE"]
FILM_TITLES = ["MIDNIGHT REEL", "NEON HARBOUR", "THE LAST MARQUEE", "STARLIGHT",
               "GOLDEN HOUR", "THE PROJECTIONIST", "VELVET SCREEN", "CITY OF REELS"]
KCAFE_NAMES = ["CAFFE LUMIERE", "TAKE FIVE CAFE", "REEL & RYE"]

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
MAX_PREMIERES = 4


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

    def rod(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        self.cyl(label, mk, x, y, z, length, r, yaw, pitch, roll)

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

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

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


def stanchion_row(f, clear, block, lx0, lx1, ly, z0, step=300.0):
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


def festoon(f, x0, y0, z0, x1, y1, z1, sag=60.0, step=150.0):
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    ln = math.hypot(dx, dy, dz)
    n = max(2, int(ln / step) + 1)
    px, py, pz = None, None, None
    for i in range(n):
        t = i / (n - 1.0)
        x = x0 + dx * t
        y = y0 + dy * t
        z = z0 + dz * t - sag * 4.0 * t * (1.0 - t)
        f.ball("fest_bulb", "bulb_warm", x - f.ox, y - f.oy, z - f.oz, 4.0)
        if px is not None:
            mx, my, mz = (px + x) / 2.0, (py + y) / 2.0, (pz + z) / 2.0
            seg = math.hypot(x - px, y - py, z - pz)
            yaw = math.degrees(math.atan2(y - py, x - px))
            pitch = 90.0 - math.degrees(math.atan2(z - pz, math.hypot(x - px, y - py)))
            f.b.cyl("fest_wire", "black", mx, my, mz, seg, 1.2, yaw, pitch, 0.0)
        px, py, pz = x, y, z
    bump("festoon bulbs", n)


# ================================================================== kits
def build_premiere(b, clear, rng, block, title, premium):
    """A premiere forecourt: paving, red carpet, stanchions and ropes, photo wall, poster pylons."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d, h = 3400.0, 2200.0, 700.0
    yaw = rng.choice((0.0, 90.0))
    tries = [(cx, cy), (cx - 1500.0, cy), (cx + 1500.0, cy), (cx, cy - 1500.0), (cx, cy + 1500.0)]
    spot = None
    for tx, ty in tries:
        if not (x0 + INSET + w / 2.0 <= tx <= x1 - INSET - w / 2.0 and
                y0 + INSET + d / 2.0 <= ty <= y1 - INSET - d / 2.0):
            continue
        spot = find_spot(clear, tx, ty, w, d, h, yaw, f"{block} premiere {title}", slope=100.0,
                         claim=False)
        if spot is not None:
            break
    if spot is None:
        log(f"  {block}: no clear premiere run, skipped")
        return False
    sx, sy, gz, syaw = spot
    f = Frame(b, sx, sy, gz, syaw)
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -d / 2.0, d / 2.0)
    # Red carpet runner along local x, laid in ground-following segments (tile tops reach ~gz+1.5
    # with jitter, so each segment clears its own ground).
    nseg = 8
    segw = 2200.0 / nseg
    ncarpet = 0
    for i in range(nseg):
        lx = -200.0 - 1100.0 + segw * (i + 0.5)
        wx, wy = f.world(lx, 0.0)
        gp = clear.ground(wx, wy)
        if gp is None:
            continue
        f.box("carpet", "carpet", lx, 0.0, gp - f.oz + 2.0, gp - f.oz + 5.5, segw, 400.0)
        ncarpet += 1
    bump("carpet segments", ncarpet)
    # Stanchions and rope swags down both carpet edges, each post on its own ground.
    stanchion_row(f, clear, block, -1250.0, 850.0, -300.0, 5.5)
    stanchion_row(f, clear, block, -1250.0, 850.0, 300.0, 5.5)
    # Step-and-repeat photo wall at the carpet's far end (base buried so it never floats).
    f.box("photo_wall", "black", 1150.0, 0.0, -30.0, 320.0, 60.0, 900.0)
    f.box("photo_trim", "brass", 1150.0 - 35.0, 0.0, 300.0, 320.0, 4.0, 900.0)
    f.text("photo_title", title, 1150.0 - 36.0, 0.0, 200.0, 64.0, (255, 240, 210), 180.0)
    for r in range(2):
        for c in range(5):
            f.box("photo_tile", "glow_warm", 1150.0 - 33.0, -320.0 + c * 160.0, 60.0 + r * 80.0, 108.0,
                  60.0, 3.0)
    # Lit poster pylons flanking the carpet's near end.
    for i, py in enumerate((-650.0, 650.0)):
        pz = spot_ok(clear, f, -1250.0, py, 130.0, 70.0, 300.0, f"{block} premiere poster")
        if pz is not None:
            poster_pylon(f, -1250.0, py, pz - f.oz, FILM_TITLES[(len(block) + i) % len(FILM_TITLES)],
                         "NOW SHOWING")
    if premium:
        for py in (-650.0, 650.0):
            lz = spot_ok(clear, f, 200.0, py, 60.0, 60.0, 480.0, f"{block} premiere lamp")
            if lz is not None:
                lamp_post(f, 200.0, py, lz - f.oz)
    # Claim the whole run now that every overlapping piece has been checked (the run's own claim
    # must not reject its own posters and lamps, so it goes last).
    x0c, x1c, y0c, y1c = rect_bounds(sx, sy, w, d, syaw)
    clear.claim(x0c, x1c, y0c, y1c, gz - 30.0, gz + h)
    bump("premieres")
    log(f"  {block}: premiere {title}")
    return True


def build_kiosk(b, clear, rng, block):
    """A popcorn cart: striped canopy, lit case with popcorn bins, sign, menu board, bin."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d, h = 800.0, 800.0, 520.0
    tries = [(cx + 2000.0, cy + 1500.0), (cx - 2000.0, cy - 1500.0), (cx - 2000.0, cy + 1500.0),
             (cx + 2000.0, cy - 1500.0), (cx, cy + 2000.0), (cx, cy - 2000.0)]
    for tx, ty in tries:
        if not (x0 + INSET + w / 2.0 <= tx <= x1 - INSET - w / 2.0 and
                y0 + INSET + d / 2.0 <= ty <= y1 - INSET - d / 2.0):
            continue
        spot = find_spot(clear, tx, ty, w, d, h, 0.0, f"{block} popcorn kiosk", slope=100.0,
                         claim=False)
        if spot is None:
            continue
        sx, sy, gz, _ = spot
        f = Frame(b, sx, sy, gz, rng.choice((0.0, 90.0, 180.0, 270.0)))
        # Stone plinth under the cart grounds it where the ground dips (kit slope is 100 cm).
        f.box("kiosk_plinth", "plinth", 0.0, 0.0, -40.0, 60.0, 340.0, 250.0)
        f.box("kiosk_body", "awning_cream", 0.0, 0.0, 60.0, 170.0, 280.0, 190.0)
        f.box("kiosk_stripe", "awning_red", 0.0, 0.0, 120.0, 170.0, 284.0, 194.0)
        f.box("kiosk_counter", "table_top", 0.0, 0.0, 170.6, 178.6, 300.0, 210.0)
        f.box("kiosk_case", "shop_glass", 0.0, 0.0, 179.2, 300.0, 240.0, 170.0)
        for i, u in enumerate((-70.0, 0.0, 70.0)):
            f.box("kiosk_pop", "popcorn", u, 0.0, 182.0, 250.0, 55.0, 150.0)
            if i == 1:
                f.box("kiosk_pop_top", "popcorn", u, 0.0, 250.0, 268.0, 55.0, 150.0)
        f.box("kiosk_case_top", "dark_metal", 0.0, 0.0, 300.0, 312.0, 260.0, 190.0)
        f.box("kiosk_case_glow", "soffit_glow", 0.0, 0.0, 290.0, 298.0, 230.0, 160.0)
        for px in (-130.0, 130.0):
            for py in (-85.0, 85.0):
                f.cyl("kiosk_post", "dark_metal", px, py, -40.0, 420.0, 4.0)
        for i in range(6):
            u = -140.0 + i * 56.0
            mk = "awning_red" if i % 2 == 0 else "awning_cream"
            f.box("kiosk_canopy", mk, u, 0.0, 420.0, 428.0, 56.0, 260.0)
        f.box("kiosk_valance", "awning_red", 0.0, -131.0, 388.0, 420.0, 320.0, 3.0)
        f.box("kiosk_sign_bg", "dark_metal", 0.0, -86.0, 300.0, 360.0, 280.0, 4.0)
        f.text("kiosk_sign", "POPCORN", 0.0, -89.5, 330.0, 40.0, (255, 240, 210), -90.0)
        f.light("kiosk_light", 0.0, 0.0, 360.0, 500.0, 1400.0)
        # Menu board and litter bin stand on their own probed ground, clear of the cart.
        mz = spot_ok(clear, f, 260.0, 120.0, 80.0, 80.0, 140.0, f"{block} kiosk menu")
        if mz is not None:
            mb = f.sub(260.0, 120.0, 25.0, mz - f.oz)
            mb.boxc("menu_a", "dark_metal", 0.0, 0.0, 60.0, 90.0, 6.0, 120.0, roll=12.0)
            mb.boxc("menu_b", "dark_metal", 14.0, 0.0, 60.0, 90.0, 6.0, 120.0, roll=-12.0)
            mb.boxc("menu_face", "marquee_face", -6.0, 0.0, 72.0, 70.0, 2.0, 90.0, roll=12.0)
        bz = spot_ok(clear, f, -230.0, 140.0, 50.0, 50.0, 110.0, f"{block} kiosk bin")
        if bz is not None:
            f.cyl("kiosk_bin", "dark_metal", -230.0, 140.0, bz - f.oz, bz - f.oz + 90.0, 28.0)
            f.cyl("kiosk_bin_rim", "brass", -230.0, 140.0, bz - f.oz + 90.0, bz - f.oz + 96.0, 29.0)
        x0c, x1c, y0c, y1c = rect_bounds(sx, sy, w, d, 0.0)
        clear.claim(x0c, x1c, y0c, y1c, gz - 30.0, gz + h)
        bump("popcorn kiosks")
        log(f"  {block}: popcorn kiosk")
        return True
    log(f"  {block}: kiosk spot not clear, skipped")
    return False


def build_posters(b, clear, rng, block):
    """A row of three lit poster pylons along a clear walkway line."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    yaw = rng.choice((0.0, 90.0))
    tries = [(cx, cy - 2200.0), (cx, cy + 2200.0), (cx - 2200.0, cy), (cx + 2200.0, cy), (cx, cy)]
    for tx, ty in tries:
        pts = [(tx + (k - 1) * 700.0, ty) if yaw == 0.0 else (tx, ty + (k - 1) * 700.0) for k in range(3)]
        if not all(x0 + INSET + 150.0 <= px <= x1 - INSET - 150.0 and
                   y0 + INSET + 150.0 <= py <= y1 - INSET - 150.0 for px, py in pts):
            continue
        spots = []
        ok = True
        for px, py in pts:
            gz = clear.ground(px, py)
            if gz is None:
                ok = False
                break
            if not clear.is_clear(px - 150.0, px + 150.0, py - 150.0, py + 150.0, gz - 10.0, gz + 320.0,
                                  margin=10.0, what=f"{block} poster row"):
                ok = False
                break
            spots.append((px, py, gz))
        if not ok:
            continue
        for px, py, gz in spots:
            clear.claim(px - 150.0, px + 150.0, py - 150.0, py + 150.0, gz - 10.0, gz + 320.0)
        for (px, py, gz), k in zip(spots, range(3)):
            f = Frame(b, px, py, gz, yaw)
            poster_pylon(f, 0.0, 0.0, 0.0, FILM_TITLES[(len(block) + k * 3) % len(FILM_TITLES)],
                         "NOW SHOWING" if k % 2 == 0 else "COMING SOON")
        bump("poster rows")
        log(f"  {block}: poster row")
        return True
    log(f"  {block}: poster row spot not clear, skipped")
    return False


def build_terrace(b, clear, rng, block, name):
    """A cafe terrace: tables with umbrellas, planters, festoon poles, a menu board."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d, h = 1600.0, 1600.0, 520.0
    tries = [(cx - 1800.0, cy - 1800.0), (cx + 1800.0, cy + 1800.0), (cx - 1800.0, cy + 1800.0),
             (cx + 1800.0, cy - 1800.0), (cx, cy)]
    for tx, ty in tries:
        if not (x0 + INSET + w / 2.0 <= tx <= x1 - INSET - w / 2.0 and
                y0 + INSET + d / 2.0 <= ty <= y1 - INSET - d / 2.0):
            continue
        spot = find_spot(clear, tx, ty, w, d, h, 0.0, f"{block} cafe terrace {name}", slope=120.0,
                         claim=False)
        if spot is None:
            continue
        sx, sy, gz, _ = spot
        f = Frame(b, sx, sy, gz, rng.choice((0.0, 90.0)))
        pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -d / 2.0, d / 2.0)
        for lx, ly in ((-350.0, -250.0), (350.0, 250.0), (-100.0, 400.0)):
            tz = spot_ok(clear, f, lx, ly, 140.0, 140.0, 280.0, f"{block} terrace table")
            if tz is not None:
                cafe_set(f, rng, lx, ly, tz - f.oz)
        for lx, ly in ((-650.0, -650.0), (650.0, -650.0), (-650.0, 650.0), (650.0, 650.0)):
            pz = spot_ok(clear, f, lx, ly, 90.0, 90.0, 160.0, f"{block} terrace planter")
            if pz is not None:
                f.box("ter_planter", "planter", lx, ly, pz - f.oz - 2.0, pz - f.oz + 48.0, 150.0, 70.0)
                f.ell("ter_shrub", "shrub", lx, ly, pz - f.oz + 78.0, 55.0, 28.0, 32.0)
                f.ell("ter_bloom", "flower_red" if lx < 0 else "flower_white", lx, ly, pz - f.oz + 100.0,
                      40.0, 16.0, 14.0)
        pole_tops = []
        for lx, ly in ((-700.0, 0.0), (700.0, 0.0)):
            wx, wy = f.world(lx, ly)
            gz2 = clear.ground(wx, wy)
            if gz2 is None:
                continue
            if not clear.is_clear(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz2 - 10.0, gz2 + 430.0,
                                  margin=10.0, what=f"{block} terrace festoon pole"):
                continue
            clear.claim(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz2 - 10.0, gz2 + 430.0)
            f.cyl("fest_pole", "dark_metal", lx, ly, gz2 - f.oz, gz2 - f.oz + 430.0, 6.0)
            pole_tops.append((wx, wy, gz2 + 430.0))
        if len(pole_tops) == 2:
            festoon(f, pole_tops[0][0], pole_tops[0][1], pole_tops[0][2],
                    pole_tops[1][0], pole_tops[1][1], pole_tops[1][2])
        # Entry sign on two posts, built in a sub-frame on its own probed ground so the rigid
        # panel never floats or buries.
        swx, swy = f.world(0.0, -d / 2.0 + 66.0)
        sgz = clear.ground(swx, swy)
        if (sgz is not None and clear.is_clear(swx - 230.0, swx + 230.0, swy - 40.0, swy + 40.0,
                                               sgz - 10.0, sgz + 350.0, margin=10.0,
                                               what=f"{block} terrace sign")):
            clear.claim(swx - 230.0, swx + 230.0, swy - 40.0, swy + 40.0, sgz - 10.0, sgz + 350.0)
            sf = f.sub(0.0, -d / 2.0 + 66.0, z=sgz - f.oz)
            for px in (-180.0, 180.0):
                sf.box("ter_sign_post", "dark_metal", px, 0.0, -30.0, 340.0, 10.0, 10.0)
            sf.box("ter_sign_bg", "dark_metal", 0.0, 0.0, 260.0, 340.0, 420.0, 6.0)
            sf.text("ter_sign", name, 0.0, -6.0, 300.0, 44.0, (255, 240, 210), -90.0)
        f.light("ter_light", 0.0, 0.0, 380.0, 600.0, 1800.0)
        # Menu board stands on its own probed ground, clear of the corner planter.
        mz = spot_ok(clear, f, 450.0, -620.0, 80.0, 80.0, 140.0, f"{block} terrace menu")
        if mz is not None:
            mb = f.sub(450.0, -620.0, 20.0, mz - f.oz)
            mb.boxc("menu_a", "dark_metal", 0.0, 0.0, 60.0, 90.0, 6.0, 120.0, roll=12.0)
            mb.boxc("menu_b", "dark_metal", 14.0, 0.0, 60.0, 90.0, 6.0, 120.0, roll=-12.0)
            mb.boxc("menu_face", "marquee_face", -6.0, 0.0, 72.0, 70.0, 2.0, 90.0, roll=12.0)
        x0c, x1c, y0c, y1c = rect_bounds(sx, sy, w, d, 0.0)
        clear.claim(x0c, x1c, y0c, y1c, gz - 30.0, gz + h)
        bump("cafe terraces")
        log(f"  {block}: cafe terrace {name}")
        return True
    log(f"  {block}: terrace spot not clear, skipped")
    return False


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
    log(f"cinema life blocks: {', '.join(sorted(blocks))}")
    rng = random.Random(355)
    premieres = 0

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
            if premieres < MAX_PREMIERES:
                title = PREMIERE_TITLES[premieres % len(PREMIERE_TITLES)]
                if build_premiere(bb, clear, rng, bname, title, premieres % 2 == 0):
                    premieres += 1
            build_kiosk(bb, clear, rng, bname)
            build_posters(bb, clear, rng, bname)
            build_terrace(bb, clear, rng, bname, KCAFE_NAMES[len(bname) % len(KCAFE_NAMES)])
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
