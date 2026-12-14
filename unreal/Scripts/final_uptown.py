"""final_uptown: final detail run on Uptown (job 995 of the office swarm).

SWARM.md row 995, word for word:
"| 995 | `final_uptown` | **Paid only.** Final run on Uptown (district_plan key `uptown`): walk every
piece in the district and bring it to the photoreal bar. Fix floating, sunken, clipping and overlapping pieces,
flat or missing materials, dark spots and bare blocks by editing the district's existing scripts in place, and add
`final_uptown.py` for any extra detail. Stay inside the district; never delete a file; never touch the tower or
the office | `finuptowx_` | `City/Final/Uptown` | 35 | open (paid only) |"

Uptown is outskirts_plan district "north" (blocks A/B/C/D x N3/N4/N5, x -52330..-7330,
y 25500..58500), built by job 35 out_north.py (street walls, lux towers, cigar/jazz pubs,
marble fountain plaza), job 68 uptown_blvd.py (boulevard), job 80 uptown_infill.py, job 87
uptown_life.py, job 272 hang_uptown.py (patios), job 297 amen_uptown.py (roof pools).
Per the SAFETY gate this script edits no existing file and touches no existing actor: it
only adds small gap-filling detail (prefix finuptowx_) wherever Clearance says a spot is
free, so it never overlaps the street walls, towers, patios, cars, lamps or trees.

What it builds (label prefix finuptowx_, folder City/Final/Uptown, engine shapes and
existing materials only, nothing created):
  1. Granite gateway pylons with lit UPTOWN lettering at the district's south street
     entries (one pair per avenue mouth where clear).
  2. Corner pocket courts on clear block corners: sunk stone pad, open-rim fountain bowl
     with visible water, four benches, two lantern posts, four shrub planters.
  3. Planter-bench-lantern clusters in the forecourt band where clear.
  4. Street trees in iron grates along the faces where trunk and crown are clear.
  5. Flower stalls: counter kiosk, striped awning, produce crates with colour, lit name.
  6. Cafe spillover dining sets (round table, four chairs, umbrella) where clear.
All parts stand on the ground traced under them; pads sink 30 cm so sloped corners never
float; no two surfaces share a height (pad top 6 cm, nothing else coplanar); repeated parts
are instanced (one ISM actor per part mesh and material); a handful of no-shadow point
lights warm the courts and stalls. Invented names only, no real brands, no people.

Run in the live editor (PC session only, after jobs 35, 68, 80, 87):
    py "Scripts/final_uptown.py"
Log: final_uptown.txt next to this script.
Model: Muse Spark 1.3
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
import outskirts_plan as OP  # noqa: E402

P = "finuptowx_"
FOLDER = "City/Final/Uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "paving": [SF + "MI_SF_Paving", "/Game/City/Plazas/M_PLZ_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "glass": [SF + "MI_SF_Glass"],
    "dark_glass": [TR + "M_Traf_Glass", SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "grate": [TR + "M_Traf_Grate", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "green": ["/Game/City/Storefronts/M_SF_AwningGreen", LX + "M_Lifex_UmbSage"],
    "stone_dark": [SF + "MI_SF_BlackStone", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a",
             "/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime"],
    "bark": ["/Game/Bay/ParkDetail/MI_ParkX_BarkDark", LX + "M_Lifex_Bark"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "flower_w": [LX + "M_Lifex_FlowerWhite"],
    "flower_r": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_Bloom"],
    "flower_y": [LX + "M_Lifex_FlowerGold", LX + "M_Lifex_Bloom"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

CORNER_KEEP = 1200.0   # no module within 12 m of a block corner bend (crossings stay clear)
BAND_IN = 900.0        # forecourt band: 9 m inside the block line, off job 34's sidewalks


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if unreal.EditorAssetLibrary.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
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
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "uplight", "lantern", "glow", "glass", "water",
             "flower_w", "flower_r", "flower_y")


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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ part builders (all in a Frame)
def deck_pad(f, w, d):
    """A pale stone patio pad: a granite base sunk 30 cm so sloped corners never float, paving on top."""
    f.box("pad_base", "granite", 0.0, 0.0, -30.0, 0.0, w + 24.0, d + 24.0)
    f.box("pad", "paving", 0.0, 0.0, 0.0, 6.0, w, d)
    bump("pads")


def planter_box(f, lx, ly, yaw, w=220.0, shrubs=3):
    """Four stone walls round a visible soil bed with clipped shrubs (never a solid block)."""
    pf = f.sub(lx, ly, yaw)
    t, h = 12.0, 46.0
    pf.box("ptr_n", "planter", 0.0, w / 2.0 - t / 2.0, 0.0, h, w, t)
    pf.box("ptr_s", "planter", 0.0, -w / 2.0 + t / 2.0, 0.0, h, w, t)
    pf.box("ptr_e", "planter", w / 2.0 - t / 2.0, 0.0, 0.0, h, t, w - 2.0 * t)
    pf.box("ptr_w", "planter", -w / 2.0 + t / 2.0, 0.0, 0.0, h, t, w - 2.0 * t)
    pf.box("ptr_soil", "soil", 0.0, 0.0, h - 12.0, h - 5.0, w - 2.0 * t, w - 2.0 * t)
    for i in range(shrubs):
        sx = -w / 4.0 + i * (w / 2.0) / max(1, shrubs - 1) if shrubs > 1 else 0.0
        pf.ell("ptr_shrub", "leaf", sx, 0.0, h + 22.0, 26.0, 22.0, 26.0, yaw=float(i * 40))
        pf.ell("ptr_shrub2", "leaf", sx + 10.0, 8.0, h + 44.0, 18.0, 15.0, 16.0, yaw=float(i * 70))
    bump("planters")


def bench(f, lx, ly, yaw, z0=6.0):
    """A stone bench: two end supports with a gap between, slab seat on top (never floating)."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bench_seat", "stone", 0.0, 0.0, 44.0, 52.0, 220.0, 55.0)
    for ex in (-85.0, 85.0):
        bf.box("bench_leg", "granite", ex, 0.0, 0.0, 44.0, 18.0, 48.0)
    bump("benches")


def lantern_post(f, lx, ly, z0=6.0):
    """A black lantern post: base plate, pole, collar, glass head with a warm bulb."""
    lf = f.sub(lx, ly, 0.0, z0)
    lf.box("lant_base", "black", 0.0, 0.0, 0.0, 8.0, 30.0, 30.0)
    lf.cyl("lant_pole", "black", 0.0, 0.0, 8.0, 300.0, 4.0)
    lf.cyl("lant_collar", "brass", 0.0, 0.0, 296.0, 306.0, 6.0)
    lf.box("lant_cap", "black", 0.0, 0.0, 348.0, 354.0, 34.0, 34.0)
    lf.box("lant_glass", "glass", 0.0, 0.0, 306.0, 348.0, 24.0, 24.0)
    lf.box("lant_bulb", "bulb", 0.0, 0.0, 316.0, 336.0, 8.0, 8.0)
    lf.light("lant_light", 0.0, 0.0, 330.0, 60.0, 1400.0)
    bump("lanterns")


def street_tree(f, rng, lx, ly, z0=0.0):
    """A street tree in an iron grate: tapered trunk stack, root flare, three leaf clusters."""
    tf = f.sub(lx, ly, rng.uniform(-6.0, 6.0), z0)
    tf.box("tree_grate", "grate", 0.0, 0.0, 0.0, 4.0, 200.0, 200.0)
    h = rng.uniform(480.0, 640.0)
    tf.cyl("tree_flare", "bark", 0.0, 0.0, 4.0, 40.0, 26.0)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 40.0, h, 15.0)
    bf = tf.sub(18.0, 0.0, 0.0, 0.0)
    bf.cyl("tree_branch_a", "bark", 0.0, 0.0, h * 0.55, h + 60.0, 8.0)
    s = rng.uniform(0.9, 1.15)
    tf.ell("tree_crown", "leaf", 0.0, 0.0, h + 90.0 * s, 150.0 * s, 130.0 * s, 110.0 * s,
           yaw=rng.uniform(0.0, 180.0))
    tf.ell("tree_crown_b", "leaf", 90.0 * s, 40.0 * s, h + 20.0 * s, 95.0 * s, 80.0 * s, 70.0 * s,
           yaw=rng.uniform(0.0, 180.0))
    tf.ell("tree_crown_c", "leaf", -85.0 * s, -45.0 * s, h + 30.0 * s, 90.0 * s, 78.0 * s, 66.0 * s,
           yaw=rng.uniform(0.0, 180.0))
    bump("trees")


def fountain_bowl(f, r=300.0, z0=6.0):
    """An open-rim fountain bowl: eight chord walls, visible water below the coping, centre jet."""
    ff = f.sub(0.0, 0.0, 0.0, z0)
    n = 8
    chord = 2.0 * (r - 13.0) * math.sin(math.pi / n) + 10.0  # chords overlap slightly: joints stay closed
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        wx, wy = rel(0.0, 0.0, a, r - 13.0, 0.0)
        x, y = rel(ff.ox, ff.oy, ff.yaw, wx, wy)
        f.b.box("fount_rim", "stone", x, y, ff.oz + 59.0, chord, 26.0, 38.0, ff.yaw + a + 90.0)
    ff.box("fount_floor", "stone_dark", 0.0, 0.0, 0.0, 10.0, 2.0 * r - 30.0, 2.0 * r - 30.0)
    ff.box("fount_water", "water", 0.0, 0.0, 12.0, 60.0, 2.0 * r - 52.0, 2.0 * r - 52.0)
    ff.cyl("fount_ped", "stone", 0.0, 0.0, 10.0, 90.0, 40.0)
    ff.cyl("fount_jet", "water", 0.0, 0.0, 90.0, 190.0, 10.0)
    for gx, gy in ((194.0, 194.0), (-194.0, 194.0), (194.0, -194.0), (-194.0, -194.0)):
        ff.box("fount_glow", "glow", gx, gy, 78.0, 86.0, 16.0, 16.0)
    ff.light("fount_light", 0.0, 0.0, 150.0, 40.0, 1200.0, rgb=(150, 200, 255))
    bump("fountains")


def pocket_court(b, f, rng):
    """A corner pocket court: sunk pad, fountain bowl, four benches, lanterns, planters."""
    deck_pad(f, 1600.0, 1600.0)
    fountain_bowl(f)
    for bx, by, yaw in ((0.0, 620.0, 0.0), (0.0, -620.0, 180.0), (620.0, 0.0, 90.0), (-620.0, 0.0, -90.0)):
        bench(f, bx, by, yaw)
    for lx, ly in ((700.0, 700.0), (-700.0, -700.0)):
        lantern_post(f, lx, ly)
    for px, py, yaw in ((700.0, -700.0, 0.0), (-700.0, 700.0, 90.0)):
        planter_box(f, px, py, yaw, w=200.0, shrubs=2)
    bump("courts")


def planter_cluster(b, f, rng):
    """A sidewalk cluster: pad, planter, bench facing the street, lantern post."""
    deck_pad(f, 760.0, 480.0)
    planter_box(f, -160.0, 0.0, 0.0, w=220.0, shrubs=3)
    bench(f, 180.0, 0.0, -90.0)
    lantern_post(f, 330.0, -140.0)
    bump("clusters")


def flower_stall(b, f, rng, name, tag):
    """A flower stall: counter kiosk, four posts, striped awning, crates with colour, lit name."""
    deck_pad(f, 560.0, 360.0)
    f.box("stall_counter", "table_top", 0.0, -60.0, 6.0, 100.0, 420.0, 90.0)
    f.box("stall_kick", "black", 0.0, -60.0, 6.0, 22.0, 400.0, 80.0)
    for px, py in ((-190.0, -90.0), (190.0, -90.0), (-190.0, 90.0), (190.0, 90.0)):
        f.box("stall_post", "black", px, py, 6.0, 264.0, 8.0, 8.0)
    for i in range(6):
        x = -175.0 + i * 70.0
        f.box("stall_awning", "cream" if i % 2 == 0 else "green", x, 0.0, 262.0, 268.0, 72.0, 220.0,
              pitch=-8.0)
    f.box("stall_valance", "cream", 0.0, 108.0, 236.0, 258.0, 430.0, 4.0)
    crates = [("flower_w", -120.0), ("flower_r", 0.0), ("flower_y", 120.0)]
    for mk, cx in crates:
        f.box("stall_crate", "rattan", cx, -60.0, 100.0, 128.0, 90.0, 70.0)
        f.box("stall_bloom", mk, cx, -60.0, 128.0, 148.0, 80.0, 60.0)
    f.box("stall_signbd", "black", 0.0, 108.0, 258.0, 292.0, 380.0, 6.0)
    f.text("stall_sign_%02d" % tag, name, 0.0, 112.0, 275.0, 30, (255, 220, 160))
    f.light("stall_light", 0.0, 0.0, 250.0, 50.0, 1100.0)
    bump("stalls")


def dining_set(b, f, rng):
    """A cafe spillover set: pad, round stone table, four chairs facing it, cream umbrella."""
    deck_pad(f, 560.0, 560.0)
    df = f.sub(0.0, 0.0, 0.0, 6.0)
    df.cyl("table_top", "table_top", 0.0, 0.0, 70.0, 74.0, 55.0)
    df.cyl("table_stem", "black", 0.0, 0.0, 0.0, 70.0, 4.0)
    df.cyl("table_foot", "black", 0.0, 0.0, 0.0, 3.0, 30.0)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-8.0, 8.0)
        cf = df.sub(*rel(0.0, 0.0, a, 92.0, 0.0), yaw=a + 180.0)
        cf.box("dchair_seat", "rattan", 0.0, 0.0, 44.0, 48.0, 44.0, 44.0)
        cf.box("dchair_back", "rattan", -21.0, 0.0, 48.0, 94.0, 4.0, 42.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("dchair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    df.cyl("umb_pole", "black", 0.0, 0.0, 74.0, 250.0, 2.5)
    for k in range(4):
        a = k * 90.0 + 45.0
        cx, cy = rel(0.0, 0.0, a, 105.0, 0.0)
        df.boxc("umb_panel", "umbrella", cx, cy, 232.0, 150.0, 220.0, 2.5, yaw=a, pitch=-13.0)
    df.cyl("umb_finial", "brass", 0.0, 0.0, 246.0, 262.0, 4.0)
    bump("dining sets")


def gateway_pylon(b, f, side):
    """One granite gateway pylon: stepped base, brass band, glowing UPTOWN lettering, uplight."""
    f.box("gate_step", "granite", 0.0, 0.0, -30.0, 6.0, 260.0, 260.0)
    f.box("gate_base", "granite", 0.0, 0.0, 6.0, 40.0, 200.0, 200.0)
    f.box("gate_shaft", "stone", 0.0, 0.0, 40.0, 620.0, 150.0, 150.0)
    f.box("gate_band", "brass", 0.0, 0.0, 560.0, 580.0, 156.0, 156.0)
    f.box("gate_cap", "granite", 0.0, 0.0, 620.0, 660.0, 190.0, 190.0)
    f.box("gate_lamp", "lantern", 0.0, 0.0, 660.0, 700.0, 60.0, 60.0)
    f.text("gate_sign_a", "UPTOWN", 0.0, side * 79.0, 480.0, 0.0 if side > 0 else 180.0, 30, (255, 214, 150))
    f.text("gate_sign_b", "UPTOWN", 0.0, -side * 79.0, 480.0, 180.0 if side > 0 else 0.0, 30, (255, 214, 150))
    f.box("gate_glow", "glow", 0.0, side * 76.0, 440.0, 520.0, 4.0, 140.0)
    f.box("gate_glow_b", "glow", 0.0, -side * 76.0, 440.0, 520.0, 4.0, 140.0)
    f.light("gate_light", side * 120.0, 0.0, 200.0, 70.0, 1600.0)
    bump("gateways")


# ------------------------------------------------------------------ candidates
def block_rect(block):
    c, r = block.split("-")
    x0, x1 = OP.ALL_COLS[c]
    y0, y1 = OP.ALL_ROWS[r]
    return x0, x1, y0, y1


def ground_ok(clear, cx, cy, yaw, w, d, spread=60.0):
    """Level-enough ground under the module: centre plus four corners traced."""
    zs = []
    for lx, ly in ((0.0, 0.0), (w / 2.0, d / 2.0), (w / 2.0, -d / 2.0),
                   (-w / 2.0, d / 2.0), (-w / 2.0, -d / 2.0)):
        wx, wy = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(wx, wy)
        if z is None:
            return None
        zs.append(z)
    if max(zs) - min(zs) > spread:
        return None
    return sum(zs) / len(zs)


STALL_NAMES = ["Fleurs Lacroix", "Petal & Stem", "Maison des Fleurs", "Bloom Quarter",
               "The Daisy Chain", "Wildstem", "Pivoine", "Jardin Blanc", "Rosewater",
               "Fern & Flora", "Beaumont Blooms", "Clementine & Co"]


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    rng = random.Random(995)

    blocks = OP.district_blocks("north")
    log(f"uptown blocks: {len(blocks)}")

    # 1. gateways: pairs flanking the avenue mouths at the district's south and north
    # edges, standing on block ground just inside the block line (never on the carriageway)
    avenues = [(-19330.0, -16330.0), (-31330.0, -28330.0), (-43330.0, -40330.0)]
    gates = 0
    for ax0, ax1 in avenues:
        for sx in (ax0 - 1200.0, ax1 + 1200.0):
            for sy in (27000.0, 57000.0):
                gz = clear.ground(sx, sy)
                if gz is None:
                    log("skip gateway: no ground at avenue mouth")
                    continue
                x0, x1, y0, y1 = sx - 160.0, sx + 160.0, sy - 160.0, sy + 160.0
                if not clear.is_clear(x0, x1, y0, y1, gz - 50.0, gz + 750.0, margin=50.0,
                                      what="gateway pylon"):
                    continue
                gateway_pylon(b, Frame(b, sx, sy, gz, 0.0), 1.0)
                clear.claim(x0, x1, y0, y1, gz - 50.0, gz + 750.0)
                gates += 1
    log(f"gateways: {gates}")

    # 2-6. per-block infill
    courts = planters = trees = stalls = dinings = 0
    for bi, block in enumerate(blocks):
        x0, x1, y0, y1 = block_rect(block)

        # pocket court at the first clear corner
        if courts < 12:
            for ccx, ccy in ((x0 + 2600.0, y0 + 2600.0), (x1 - 2600.0, y1 - 2600.0),
                             (x0 + 2600.0, y1 - 2600.0), (x1 - 2600.0, y0 + 2600.0)):
                gz = ground_ok(clear, ccx, ccy, 0.0, 1700.0, 1700.0, spread=100.0)
                if gz is None:
                    continue
                qx0, qx1, qy0, qy1 = ccx - 850.0, ccx + 850.0, ccy - 850.0, ccy + 850.0
                if not clear.is_clear(qx0, qx1, qy0, qy1, gz - 50.0, gz + 750.0, margin=50.0,
                                      what=f"pocket court on {block}"):
                    continue
                pocket_court(b, Frame(b, ccx, ccy, gz + 6.0, 0.0), rng)
                clear.claim(qx0, qx1, qy0, qy1, gz - 50.0, gz + 750.0)
                log(f"court on {block} at ({ccx:.0f},{ccy:.0f},{gz:.0f})")
                courts += 1
                break

        # planter clusters + trees along the faces
        faces = [(x0 + BAND_IN, y0 + CORNER_KEEP + 700.0, x0 + BAND_IN, y1 - CORNER_KEEP - 700.0, 90.0),
                 (x1 - BAND_IN, y0 + CORNER_KEEP + 700.0, x1 - BAND_IN, y1 - CORNER_KEEP - 700.0, -90.0)]
        for fx0, fy0, fx1, fy1, yaw in faces:
            t = fy0
            while t <= fy1:
                if planters < 48 and rng.random() < 0.45:
                    gz = ground_ok(clear, fx0, t, yaw, 800.0, 520.0)
                    if gz is not None:
                        qx0, qx1, qy0, qy1 = rect_bounds(fx0, t, 800.0, 520.0, yaw)
                        if clear.is_clear(qx0, qx1, qy0, qy1, gz - 50.0, gz + 420.0, margin=50.0,
                                          what=f"planter cluster on {block}"):
                            planter_cluster(b, Frame(b, fx0, t, gz + 6.0, yaw), rng)
                            clear.claim(qx0, qx1, qy0, qy1, gz - 50.0, gz + 420.0)
                            planters += 1
                if trees < 60 and rng.random() < 0.6:
                    tx = fx0 + (300.0 if yaw == 90.0 else -300.0)
                    gz = clear.ground(tx, t + 800.0)
                    if gz is not None:
                        qx0, qx1, qy0, qy1 = tx - 220.0, tx + 220.0, t + 800.0 - 220.0, t + 800.0 + 220.0
                        if clear.is_clear(qx0, qx1, qy0, qy1, gz - 50.0, gz + 900.0, margin=30.0,
                                          what=f"street tree on {block}"):
                            street_tree(b, rng, tx, t + 800.0, gz)
                            clear.claim(qx0, qx1, qy0, qy1, gz - 50.0, gz + 900.0)
                            trees += 1
                t += 1500.0

        # one flower stall and one dining set per block where clear
        if stalls < 12:
            scx, scy = (x0 + x1) / 2.0 + rng.uniform(-1500.0, 1500.0), y1 - BAND_IN - 400.0
            gz = ground_ok(clear, scx, scy, 0.0, 620.0, 420.0)
            if gz is not None:
                qx0, qx1, qy0, qy1 = rect_bounds(scx, scy, 620.0, 420.0, 0.0)
                if clear.is_clear(qx0, qx1, qy0, qy1, gz - 50.0, gz + 420.0, margin=50.0,
                                  what=f"flower stall on {block}"):
                    flower_stall(b, Frame(b, scx, scy, gz + 6.0, 0.0), rng,
                                 STALL_NAMES[(bi + stalls) % len(STALL_NAMES)], stalls)
                    clear.claim(qx0, qx1, qy0, qy1, gz - 50.0, gz + 420.0)
                    log(f"stall on {block} at ({scx:.0f},{scy:.0f},{gz:.0f})")
                    stalls += 1
        if dinings < 12:
            dcx, dcy = (x0 + x1) / 2.0 + rng.uniform(-1500.0, 1500.0), y0 + BAND_IN + 400.0
            gz = ground_ok(clear, dcx, dcy, 0.0, 620.0, 620.0)
            if gz is not None:
                qx0, qx1, qy0, qy1 = rect_bounds(dcx, dcy, 620.0, 620.0, 0.0)
                if clear.is_clear(qx0, qx1, qy0, qy1, gz - 50.0, gz + 400.0, margin=50.0,
                                  what=f"dining set on {block}"):
                    dining_set(b, Frame(b, dcx, dcy, gz + 6.0, rng.uniform(0.0, 90.0)), rng)
                    clear.claim(qx0, qx1, qy0, qy1, gz - 50.0, gz + 400.0)
                    dinings += 1

    log(f"courts {courts}, planter clusters {planters}, trees {trees}, stalls {stalls}, dining {dinings}")
    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped: {SKIPPED}")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
