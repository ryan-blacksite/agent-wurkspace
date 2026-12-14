"""1048. par_dubai_fountain_plaza (label prefix pdfpx_, folder City/Paradise/FountainPlaza).

SWARM.md table row 1048, Ryan's request word for word:
    "Dubai-style fountain plaza: a big choreographed fountain lake ringed by restaurant terraces"

Governing text: RULES.md and SWARM.md "City build-out (Dec 11): jobs 24-33", plus Ryan's
Dec 13 utopia rule ("tons of places to hang out ... just add that stuff in everywhere"):
additions only, own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y), skip and log where that finds nothing usable; invented names, no people,
no real brands, no browns on furniture; never build on Ryan's tower or inside another job's
footprint. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family). No final pass.

What it builds and where (found at run time, nothing guessed in advance): one Dubai-style
show fountain plaza on a single clear, flat, dry city block (downtown roomiest blocks first,
then the Strip/south blocks, then the other outskirts districts; the Paseo, enterable,
landmark and conference-centre blocks are never tried, and the River Walk site and the tram
corridor are hard refusals). The site, about 58 x 48 m kept 15 m inside its block line, is
checked whole with Clearance before anything is placed; a block with no clear site is logged
and the next is tried; if no block passes, nothing is built.

The plaza: a big rectangular show lake (36 x 24 m still water over a black floor with a
pale mosaic border and a granite medallion) in a moulded stone basin with a pedestal
plinth, segmented coping and a low balustrade on all four sides; 50 choreographed jets
frozen mid-show (a tall centre spine, two rows of arcing jets leaning in over the water,
two bubbler rows, and outward fans at each end) with foam collars and submerged uplights
whose lenses sit just proud of the water sheet, cool point lights over the water; a
ground-following pale-stone promenade ring with banded borders and a stone skirt; restaurant
terraces ringing the two long sides (bistro sets with cream umbrellas facing the water,
low planter dividers, festoon bulb wires, and two glass restaurant pavilions at opposite
corners with lit back bars, bottle shelves, counters with stools and glowing name bands);
benches facing the water on the short ends; uplit palms in stone planters, classic lamp
posts, shrub beds with white flowers, and a south entry pylon with chase bulbs carrying the
plaza's invented name. Jets stand still; the PC choreographs/animates them later. Repeated
parts are instanced (one ISM actor per part, engine shapes plus the real kit meshes named
below); existing materials only (verified under unreal/Content/ in the finished fountain
scripts, re-checked at run time before any of this job's old actors are destroyed, so a
missing asset stops the run with the old build intact). Nothing is hidden, moved or
re-materialled; the ONLY actors ever destroyed are pdfpx_* from a previous run of this
script, and the script never saves.

Run in the live editor (PC session only):
    py "Scripts/par_dubai_fountain_plaza.py"
Log: par_dubai_fountain_plaza.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up.
Model: Muse Ember 1.1
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else None
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "pdfpx_"
FOLDER = "City/Paradise/FountainPlaza"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (every path taken from the finished fountain
# scripts, verified under unreal/Content/ there). A key with nothing loadable stops the run
# before anything is destroyed (RULES checklist item 8). No new asset is created anywhere.
MATS = {
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "paver_band": [LX + "M_Lifex_PaverBand", "/Game/Materials/Exterior/M_Ext_Pavers"],
    "paver_border": [LX + "M_Lifex_PaverBorder", LX + "M_Lifex_PaverBand"],
    "glass": [SF + "MI_SF_Glass"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "screen": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "bench_slat": ["/Game/Bay/ParkDetail/M_ParkX_BenchSlat", SF + "MI_SF_PaleStone"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "lamp_glass": ["/Game/Bay/LampsDetail/M_LampX_Lens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "leaf_a_mat": [LX + "M_Lifex_LeafA", LX + "MI_Lifex_Leaf_shrub_a"],
    "leaf_b_mat": [LX + "M_Lifex_LeafB", LX + "MI_Lifex_Leaf_shrub_c"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "leaf_b": [LX + "MI_Lifex_Leaf_shrub_c", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_c"],
    "frond": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "waterline": ["/Game/City/Plazas/M_PLZ_Black", SF + "MI_SF_BlackStone"],
}

# Real kit meshes (optional): each loaded before anything is destroyed; the built piece stays
# as the fallback when a mesh is missing, so a missing mesh never stops the run.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": LX + "SM_Lifex_RoundPlanter",
    "leaf_a": LX + "SM_Lifex_LeafA",
    "leaf_b": LX + "SM_Lifex_LeafB",
    "slat_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "slat_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
    "chair": "/Game/FurnitureHQ/bsl_floor9/SM_f9_side_chair",
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (from its bounds when it loads)

PLAZA_NAME = "AURORA PLAZA"                          # invented name on the entry pylon
PAVILION_NAMES = ("AZURE TERRACE", "LUMINA KITCHEN")  # north-east corner, south-west corner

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
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # basin walls sit this far past the water on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
SLOPE_MAX = 300.0      # max ground variation under the site (cm)

# Lake and site sizes (cm). The water's long axis runs east-west (x).
WATER_W = 3600.0       # water sheet, x
WATER_D = 2400.0       # water sheet, y
TERRACE_D = 750.0      # promenade ring depth past the basin plinth edge, every side (cm)
SITE_HX = 2900.0       # half extents of the group-checked site (basin + terraces + furniture)
SITE_HY = 2400.0

# Hard exclusion rectangles (x0, x1, y0, y1): a candidate site overlapping one is refused,
# even when Clearance sees nothing there (the tram and the River Walk may be unbuilt).
TRAM_CORRIDOR = (-5330.0, -3330.0, -72000.0, 61500.0)   # the Paseo tram guideway
RW_SITE = (-3290.0, 20000.0, -40000.0, -12400.0)        # district_plan.RW_SITE


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run
    before anything is destroyed (RULES checklist item 8)."""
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


def load_real_meshes():
    """The real kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder falls back to the built piece."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): built piece used instead")
            continue
        REAL[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in REAL else ""))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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
    if mat is not None:      # None keeps the mesh's own slot materials (the real kit meshes)
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "bulb", "uplight", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go
    with them. flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:       # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def boxc(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        self.box(label, mk, x, y, zc, sx, sy, sz, yaw, pitch, roll)

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size/pivot, scale factors about that pivot)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
    """A small point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx east, ly north, z up from oz. Parts take z0..z1 (bottom and top)."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground and spot checks
def rects_overlap(a, b):
    """True when plan rectangles (x0, x1, y0, y1) overlap."""
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def sample_ground(clear, cx, cy, w, d, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample
    has no ground (traces start at z 20000, just above any roof nearby, never from the sky)."""
    zs = []
    for i in range(n):
        for j in range(n):
            z = clear.ground(cx + (i / (n - 1.0) - 0.5) * w, cy + (j / (n - 1.0) - 0.5) * d, 20000.0)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def place_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot whose hx x hy footprint stands h tall there, else None (logged, no
    claim: the site was group-checked clear first, and fixed layout gaps keep our own pieces apart)."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy, 20000.0)
    if z is None:
        log(f"skip {what}: no ground")
        SKIPPED.append(f"{what}: no ground")
        return None
    if not clear.is_clear(wx - hx, wx + hx, wy - hy, wy + hy, z - 10.0, z + h, margin=10.0, what=what):
        SKIPPED.append(f"{what}: blocked")
        return None
    return z


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def planter_walls(f, lx, ly, z0, ow, od, wall_h, wall_t=14.0, base_h=12.0, rim_h=12.0, rim_over=12.0):
    """A hollow square stone planter: base slab, four walls and a rim lip of four bars, soil visible
    inside below the rim. z0 is the ground it stands on; returns the soil-top height above z0."""
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + base_h, ow + 16.0, od + 16.0)
    iw, idp = ow - 2 * wall_t, od - 2 * wall_t
    for sy in (-1.0, 1.0):       # long walls along x, ends sunk into the side walls' line
        f.box("planter_wall", "planter", lx, ly + sy * (od / 2.0 - wall_t / 2.0),
              z0 + base_h - 0.5, z0 + wall_h, ow, wall_t)
        f.box("planter_wall", "planter", lx + sy * (ow / 2.0 - wall_t / 2.0), ly,
              z0 + base_h - 0.5, z0 + wall_h, wall_t, idp + 4.0)
    rw, rd = ow + rim_over, od + rim_over
    for sy in (-1.0, 1.0):
        f.box("planter_lip", "planter", lx, ly + sy * (rd / 2.0 - 10.0),
              z0 + wall_h - 0.5, z0 + wall_h + rim_h, rw, 20.0)
        f.box("planter_lip", "planter", lx + sy * (rw / 2.0 - 10.0), ly,
              z0 + wall_h - 0.5, z0 + wall_h + rim_h, 20.0, rd - 36.0)
    soil_top = wall_h - 6.0
    f.box("planter_soil", "soil", lx, ly, z0 + base_h, z0 + soil_top, iw, idp)
    return soil_top


def leaf_cluster(f, lx, ly, zc, rx, ry, rz, yaw_seed=0.0):
    """A leafy clump about 2*rx wide (the SM_Lifex_LeafA/B card clusters when they load, else a
    leaf ellipsoid). zc is its centre. The A/B choice and turn come from the spot, not the rng,
    so later pieces keep the draws they had before."""
    wx, wy = f.world(lx, ly)
    key = "leaf_a" if int(abs(wx * 3.0 + wy * 7.0)) % 2 else "leaf_b"
    if key in REAL:
        yaw = (wx * 5.0 + wy * 11.0 + yaw_seed) % 360.0
        # the cluster meshes carry a default slot; override it with street_life's two-sided leaf
        # materials (leaf cards are invisible from behind with a one-sided material)
        f.mesh("leaf_cluster", MESH_PATHS[key], "leaf_a_mat" if key == "leaf_a" else "leaf_b_mat",
               lx, ly, zc, yaw=yaw, sx=rx / 50.0, sy=ry / 50.0, sz=rz / 50.0)
        bump("leaf clusters real")
    else:
        f.ell("leaf_cluster", "box_leaf" if key == "leaf_a" else "leaf_b", lx, ly, zc, rx, ry, rz)
        bump("leaf clusters fallback")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m, facing local -x of its turn: pale-grey composite slats (the real
    SM_ParkX slat and bar meshes, as out_park.py uses them) on black steel bar frames, else the
    old box slats in the same material. Seat top 46, back top 79."""
    bf = f.sub(lx, ly, yaw, z0)
    if "slat_seat" in REAL and "slat_back" in REAL and "bar" in REAL:
        for k in range(4):                       # seat slats, 9 cm wide, 1.5 cm gaps, centred z 44
            bf.mesh("bench_slat", MESH_PATHS["slat_seat"], "bench_slat",
                    -18.0 + k * 10.5, 0.0, 44.0)
        for zc in (63.0, 74.5):                  # back slats, mounted on the posts' front faces
            bf.mesh("bench_back", MESH_PATHS["slat_back"], "bench_slat", 19.5, 0.0, zc)
        bar = MESH_PATHS["bar"]                  # 100 cm chamfered steel bar, scaled per piece
        for sy in (-80.0, 80.0):
            bf.mesh("bench_frame", bar, "dark_metal", -20.0, sy, 22.0, sx=0.045, sy=0.05, sz=0.44)
            bf.mesh("bench_frame", bar, "dark_metal", 23.0, sy, 39.0, sx=0.045, sy=0.05, sz=0.78)
            bf.mesh("bench_frame", bar, "dark_metal", 1.5, sy, 42.0, sx=0.52, sy=0.045, sz=0.04)
        bf.mesh("bench_frame", bar, "dark_metal", 23.0, 0.0, 76.0, sx=0.04, sy=1.68, sz=0.04)
        bump("benches real")
    else:
        for k in range(3):
            bf.box("bench_slat", "bench_slat", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
        for k in range(2):
            bf.box("bench_back", "bench_slat", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
        for sy in (-80.0, 80.0):
            bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
            bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped cast base, a tapered pole, a warm glass lantern in a
    black cage with a collar, a cap and a brass finial."""
    f.box("lamp_plinth", "black", lx, ly, z0 - 2.0, z0 + 8.0, 34.0, 34.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 6.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 39.5, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern_base", "black", lx, ly, z0 + h - 44.5, z0 + h - 38.0, 34.0, 34.0)
    f.box("lamp_lantern", "lamp_glass", lx, ly, z0 + h - 38.5, z0 + h + 9.8, 26.0, 26.0)
    for sx in (-14.0, 14.0):
        for sy in (-14.0, 14.0):
            f.box("lamp_lantern_post", "black", lx + sx, ly + sy, z0 + h - 44.0, z0 + h + 15.5, 4.0, 4.0)
    f.box("lamp_lantern_band", "black", lx, ly, z0 + h - 16.0, z0 + h - 12.0, 30.0, 30.0)
    f.box("lamp_lantern_top", "black", lx, ly, z0 + h + 9.5, z0 + h + 16.0, 34.0, 34.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    f.ell("lamp_finial", "brass", lx, ly, z0 + h + 46.0, 4.0, 4.0, 5.0)
    bump("lamps")


def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A palm with an uplight at its foot: the real SM_ext_palm mesh scaled to h above the soil
    when it loads, else a slim ringed palm built here with a slight lean and drooping fronds.
    light is False or the unique label for its warm point light."""
    if "palm" in REAL:                 # pivot at the base; bounds height set the scale in load_real_meshes
        s = h / PALM_H[0]
        f.mesh("palm", MESH_PATHS["palm"], None, lx, ly, z0, yaw=rng.uniform(0.0, 360.0),
               sx=s, sy=s, sz=s)
        if uplight:
            f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
            if light:
                label = light if isinstance(light, str) else "palm_light"
                f.light(label, lx, ly, z0 + 120.0, 900.0, 900.0, (255, 214, 170))
        bump("palms real")
        bump("palms")
        return
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_ring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_ring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
        if light:
            label = light if isinstance(light, str) else "palm_light"
            f.light(label, lx, ly, z0 + 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def palm_planter(f, rng, lx, ly, z0, h, light=False):
    """A stone planter with a palm in it, z0 the terrace top: the lathe-turned round planter
    (SM_Lifex_RoundPlanter, r 61 at scale 1, scaled to r 100) when it loads, else hollow square
    stone walls. Either way the soil shows below the rim and the palm stands on it."""
    if "round_planter" in REAL:
        rs = 100.0 / 61.0
        f.mesh("palm_planter", MESH_PATHS["round_planter"], "planter", lx, ly, z0, sx=rs, sy=rs, sz=rs)
        f.cyl("planter_soil", "soil", lx, ly, z0 + 80.0, z0 + 83.0, 92.0)
        soil_top = 83.0
    else:
        soil_top = planter_walls(f, lx, ly, z0, 200.0, 200.0, 88.0)
    pf = f.sub(lx, ly, yaw=0.0, z=z0 + soil_top)
    palm(pf, rng, 0.0, 0.0, 0.0, h, uplight=True,
         light=(f"terrace_palm_light_{int(f.world(lx, ly)[0]):d}_{int(f.world(lx, ly)[1]):d}"
                if light else False))
    bump("planters")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low hollow stone planter (walls, visible soil) with clipped leaf shrubs and a
    white flower edge along the front."""
    wt = 14.0
    f.box("bed_base", "planter", lx, ly, z0 - 2.0, z0 + 8.0, length + 16.0, width + 16.0)
    for sy in (-1.0, 1.0):
        f.box("bed_wall", "planter", lx, ly + sy * (width / 2.0 - wt / 2.0), z0 + 7.5, z0 + 45.0, length, wt)
        f.box("bed_wall", "planter", lx + sy * (length / 2.0 - wt / 2.0), ly, z0 + 7.5, z0 + 45.0,
              wt, width - 2 * wt + 4.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 7.5, z0 + 41.0, length - 2 * wt + 2.0, width - 2 * wt + 2.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        leaf_cluster(f, x, ly + rng.uniform(-8.0, 8.0), z0 + 69.0, 38.0, width * 0.36, 30.0,
                     yaw_seed=x * 3.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.2, z0 + 46.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round stone cafe table with chairs facing it and a square cream market umbrella over it.
    What's on the table: two cups on saucers and a candle under the umbrella pole."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for dx, dy in ((15.0, -12.0), (-16.0, 11.0)):
        f.cyl("cafe_saucer", "table_top", lx + dx, ly + dy, z0 + 75.0, z0 + 76.0, 6.5)
        f.cyl("cafe_cup", "table_top", lx + dx, ly + dy, z0 + 76.0, z0 + 81.0, 4.0)
        f.cyl("cafe_coffee", "black", lx + dx, ly + dy, z0 + 80.6, z0 + 81.2, 3.2)
    f.cyl("cafe_candle", "candle", lx + 9.0, ly + 15.0, z0 + 75.0, z0 + 83.0, 3.2)
    f.ell("cafe_flame", "bulb", lx + 9.0, ly + 15.0, z0 + 84.5, 1.3, 1.3, 2.2)
    bump("cafe table dressing")
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        if "chair" in REAL:            # SM_f9_side_chair: faces +x at yaw 0, pivot at the floor
            cf.mesh("cafe_chair", MESH_PATHS["chair"], None, 0.0, 0.0, 0.0)
            bump("cafe chairs real")
        else:
            cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
            cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
            for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
                cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 170.0, 2.0, yaw=a, pitch=-14.0)
        f.cone("umb_hub", umbrella, lx, ly, z0 + 248.0, z0 + 266.0, 16.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 260.0, z0 + 272.0, 3.5)
    bump("cafe tables")


def low_balustrade(f, u0, u1, x, z, h=90.0, mk="stone_trim"):
    """A low stone balustrade along a frame's y from u0 to u1 at local x: plinth, balusters, piers, coping."""
    w = u1 - u0
    f.box("bal_base", mk, x, (u0 + u1) / 2.0, z, z + 14.0, 30.0, w)
    f.box("bal_coping", mk, x, (u0 + u1) / 2.0, z + h - 12.0, z + h, 36.0, w)
    n = int(w / 18.0)
    for i in range(n):
        y = u0 + 9.0 + (w - 18.0) * i / max(1, n - 1)
        if i % 12 == 0:
            f.box("bal_pier", mk, x, y, z + 14.0, z + h - 12.0, 30.0, 30.0)
        else:   # a turned baluster: slim shaft with a swelling belly, not a plain pole
            f.cyl("baluster", mk, x, y, z + 14.0, z + h - 12.0, 4.2)
            f.ell("baluster_belly", mk, x, y, z + h / 2.0 + 1.0, 7.0, 7.0, 15.0)
    bump("balustrade runs")


def string_span(b, f, x0, y0, z0a, x1, y1, z0b, bulbs="bulb"):
    """A catenary bulb wire between two pole tops (each end at its own pole's height): five sagging
    dark segments, warm bulbs hung on short drops from the interior wire points. A z-axis cylinder
    needs ~90 degrees of pitch to lie along the span."""
    pts = []
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(5, int(round(length / 650.0)))
    sag = min(110.0, max(40.0, length * 0.022))
    for k in range(n + 1):
        t = k / float(n)
        s = math.sin(math.pi * t) * sag
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0a + (z0b - z0a) * t - s))
    for k in range(n):
        ax, ay, az = pts[k]
        cx, cy, cz = pts[k + 1]
        mx, my, mz = (ax + cx) / 2.0, (ay + cy) / 2.0, (az + cz) / 2.0
        ln = math.sqrt((cx - ax) ** 2 + (cy - ay) ** 2 + (cz - az) ** 2)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(cy - ay, cx - ax))
        pitch = 90.0 - math.degrees(math.atan2(cz - az, math.hypot(cx - ax, cy - ay)))
        wx0, wy0 = f.world(mx, my)
        b.cyl("fest_wire", "black", wx0, wy0, f.oz + mz, ln, 1.2, yaw=f.yaw + yaw, pitch=pitch)
    for k in range(1, n):                       # interior points only: no bulb buried in a pole top
        px, py, pz = pts[k]
        wx1, wy1 = f.world(px, py)
        b.cyl("fest_hanger", "black", wx1, wy1, f.oz + pz - 3.5, 7.0, 1.0)
        b.ell("fest_bulb", bulbs, wx1, wy1, f.oz + pz - 11.0, 4.0, 4.0, 5.0)
    bump("string light spans")


# ------------------------------------------------------------------ the lake
def jet_column(f, lx, ly, h, r=4.5, pitch=0.0, roll=0.0):
    """One leaning show jet rising from the water: a dark nozzle with a collar at the waterline,
    a tapering water column in three segments (full, then narrow, then a cone breaking into a
    spray puff at the top) and a foam collar. pitch leans the top toward +x, positive roll toward
    -y; each segment is centred on the jet axis (horizontal offset sin, vertical cos) so the
    joints overlap and stay closed."""
    sp, sr = math.sin(math.radians(pitch)), math.sin(math.radians(roll))
    cz = math.cos(math.radians(pitch)) * math.cos(math.radians(roll))
    wt = 68.0                                   # water top above the lake base
    f.cyl("lake_nozzle", "dark_metal", lx, ly, 44.0, 72.0, 7.0)
    f.cyl("lake_nozzle_collar", "black", lx, ly, 62.0, 70.0, 9.5)

    def on_axis(t):
        return (*f.world(lx + sp * t, ly - sr * t), f.oz + wt + cz * t)

    x1, y1, z1 = on_axis(0.22 * h)
    x2, y2, z2 = on_axis(0.58 * h)
    x3, y3, z3 = on_axis(0.85 * h)
    xt, yt, zt = on_axis(h)
    f.b.cyl("lake_jet", "jet", x1, y1, z1, 0.48 * h, r, f.yaw, pitch, roll)
    f.b.cyl("lake_jet", "jet", x2, y2, z2, 0.36 * h, r * 0.72, f.yaw, pitch, roll)
    f.b.cone("lake_jet", "jet", x3, y3, z3, 0.36 * h, r * 1.1, f.yaw, pitch, roll)
    f.b.ell("lake_spray", "jet", xt, yt, zt, r * 2.6, r * 2.6, r * 1.5, f.yaw)
    f.ell("lake_foam", "jet", lx + sp * 30.0, ly - sr * 30.0, wt + 2.0, 30.0, 30.0, 8.0)
    bump("fountain jets")


def coping_run(lf, x, y, length, along_y, z0=46.5, z1=98.0, dz=0.0, mk="stone_trim"):
    """A moulded coping run in segments (120 cm, 0.6 cm joints): a recessed drip fillet, the main
    slab and a wider top. along_y runs it north-south at x, else east-west at y. dz drops every
    layer, so the two directions' runs never share a plane where they meet at the corners."""
    seg = 120.0
    n = max(1, int(round(length / seg)))
    sl = length / n
    for i in range(n):
        c = -length / 2.0 + sl * (i + 0.5)
        span = sl - 0.6
        cx, cy = (x, c) if along_y else (c, y)
        sx, sy = (154.0, span) if along_y else (span, 154.0)
        lf.box("lake_coping_drip", mk, cx, cy, z0 + dz, z0 + dz + 4.3, sx, sy)
        sx, sy = (162.0, span) if along_y else (span, 162.0)
        lf.box("lake_coping", mk, cx, cy, z0 + dz + 3.7, z1 + dz - 9.8, sx, sy)
        sx, sy = (170.0, span) if along_y else (span, 170.0)
        lf.box("lake_coping_top", mk, cx, cy, z1 + dz - 10.2, z1 + dz, sx, sy)
    bump("coping segments", n)


def build_lake(b, lf, lake_mn):
    """The basin on its plinth: moulded stone walls, a black floor with a pale mosaic border and a
    granite medallion, still water, a segmented moulded coping with a waterline tile band,
    balustrades on all four sides, fifty choreographed jets with foam collars and proud uplights,
    cool light over the water."""
    w, d = WATER_W + 2 * RIM, WATER_D + 2 * RIM
    base = lf.oz
    z_plinth = lake_mn - PLINTH_BELOW - base
    lf.box("lake_plinth", "plinth", 0.0, 0.0, z_plinth, -6.0, w, d)
    lf.box("lake_plinth_cap", "plinth_cap", 0.0, 0.0, -6.5, 0.5, w + 8.0, d + 8.0)
    hw, hd = (WATER_W + 2 * RIM) / 2.0, (WATER_D + 2 * RIM) / 2.0
    for sx in (-1.0, 1.0):                      # east and west basin walls
        lf.box("lake_wall", "plinth", sx * (hw - 75.0), 0.0, -5.9, 46.0, 150.0, WATER_D + 2 * RIM)
    for sy in (-1.0, 1.0):                      # north and south walls, sunk 2 cm into the side walls
        lf.box("lake_wall", "plinth", 0.0, sy * (hd - 75.0), -5.9, 46.0, WATER_W + 4.0, 150.0)
    # the wall face: a proud base band, a recessed panel and a proud top band under the coping
    for sx in (-1.0, 1.0):
        for z0, z1, t, mk in ((-6.4, 10.5, 156.0, "stone_trim"), (10.0, 34.5, 144.0, "plinth"),
                              (34.0, 46.0, 156.0, "stone_trim")):
            lf.box("lake_wall_face", mk, sx * (hw - 75.0), 0.0, z0, z1, t, WATER_D + 2 * RIM - 4.0)
    for sy in (-1.0, 1.0):
        for z0, z1, t, mk in ((-6.7, 10.2, 156.0, "stone_trim"), (9.7, 34.2, 144.0, "plinth"),
                              (33.7, 45.7, 156.0, "stone_trim")):
            lf.box("lake_wall_face", mk, 0.0, sy * (hd - 75.0), z0, z1, WATER_W + 2 * RIM - 4.0, t)
    lf.box("lake_floor", "black_marble", 0.0, 0.0, 40.0, 44.0, WATER_W + 4.0, WATER_D + 4.0)
    # a pale mosaic border just inside the walls and a granite medallion under the spine
    for sx in (-1.0, 1.0):
        lf.box("lake_floor_border", "stone_trim", sx * (WATER_W / 2.0 - 27.0), 0.0, 43.7, 44.4,
               60.0, WATER_D + 4.0)
    for sy in (-1.0, 1.0):
        lf.box("lake_floor_border", "stone_trim", 0.0, sy * (WATER_D / 2.0 - 127.0), 43.7, 44.4,
               WATER_W - 110.0, 60.0)
    lf.cyl("lake_floor_medallion", "plinth_cap", 0.0, 0.0, 43.7, 44.4, 340.0)
    lf.box("lake_water", "water", 0.0, 0.0, 66.0, 68.0, WATER_W + 4.0, WATER_D + 4.0)
    coping_run(lf, hw - 75.0, 0.0, WATER_D + 2 * RIM, True)
    coping_run(lf, -(hw - 75.0), 0.0, WATER_D + 2 * RIM, True)
    coping_run(lf, 0.0, hd - 75.0, WATER_W + 4.0, False, dz=-0.3)
    coping_run(lf, 0.0, -(hd - 75.0), WATER_W + 4.0, False, dz=-0.3)
    # waterline tile band on the long coping faces, 1.5 cm proud so it never shares a plane
    ix = hw - 75.0 - 81.0
    for sx in (-1.0, 1.0):
        lf.box("lake_waterline", "waterline", sx * ix, 0.0, 68.5, 72.5, 3.0, WATER_D + 4.0)
    wx = hw - 75.0                              # balustrade on the coping, all four sides
    low_balustrade(lf, -hd + 94.0, hd - 94.0, -wx, 97.6)
    low_balustrade(lf, -hd + 94.0, hd - 94.0, wx, 97.6)
    nl = lf.sub(0.0, 0.0, 90.0)                  # the short sides: same builder in a turned frame
    low_balustrade(nl, -hw + 94.0, hw - 94.0, hd - 75.0, 97.6)
    low_balustrade(nl, -hw + 94.0, hw - 94.0, -(hd - 75.0), 97.6)
    for sx in (-1.0, 1.0):                      # corner piers close the balustrade corners
        for sy in (-1.0, 1.0):
            lf.box("bal_corner", "stone_trim", sx * wx, sy * (hd - 75.0), 97.4, 190.0, 40.0, 40.0)
            lf.box("bal_corner_cap", "stone_trim", sx * wx, sy * (hd - 75.0), 189.5, 198.0, 46.0, 46.0)

    def lake_uplight(lx, ly):
        """A submerged uplight by a jet: dark housing below the water sheet, lens just proud of
        it so it shows (a lens under the opaque sheet never shows). The lens base sits inside
        the housing top, so no two faces share a plane."""
        lf.cyl("lake_uplight_housing", "black", lx, ly, 56.0, 67.5, 13.0)
        lf.cyl("lake_uplight_bezel", "steel", lx, ly, 66.5, 68.5, 14.0)
        lf.cyl("lake_uplight", "uplight", lx, ly, 67.9, 69.4, 11.0)
        bump("lake uplights")

    # the choreography, frozen: centre spine of tall shooters, tallest in the middle
    spine_h = [900.0, 1150.0, 1350.0, 1500.0, 1500.0, 1350.0, 1150.0, 900.0]
    for i, h in enumerate(spine_h):
        x = -1400.0 + i * 400.0
        jet_column(lf, x, 0.0, h, r=5.5)
        lake_uplight(x, 60.0)
    # arc rows: lean inward over the spine, a frozen curtain of water meeting above the middle
    arc_h = [700.0, 850.0, 950.0, 1050.0, 950.0, 850.0, 700.0]
    for i, h in enumerate(arc_h):
        x = -1500.0 + i * 500.0
        jet_column(lf, x, 750.0, h, r=4.2, roll=12.0)    # north row leans south, toward the spine
        jet_column(lf, x, -750.0, h, r=4.2, roll=-12.0)  # south row leans north
        if i % 2 == 0:
            lake_uplight(x, 690.0)
            lake_uplight(x, -690.0)
    # bubbler rows: low foam domes along the outer edges of the water
    for i in range(9):
        x = -1600.0 + i * 400.0
        h = 320.0 if i % 2 == 0 else 220.0
        jet_column(lf, x, 1050.0, h, r=6.0)
        jet_column(lf, x, -1050.0, h, r=6.0)
        if i % 3 == 0:
            lake_uplight(x, 990.0)
            lake_uplight(x, -990.0)
    # end fans: five jets at each short end leaning outward, tallest in the middle
    fan_h = [700.0, 800.0, 900.0, 800.0, 700.0]
    for k, h in enumerate(fan_h):
        y = -900.0 + k * 450.0
        jet_column(lf, 1650.0, y, h, r=4.5, pitch=12.0)
        jet_column(lf, -1650.0, y, h, r=4.5, pitch=-12.0)
    # cool light pooled on the water (no shadows)
    for i, (lx, ly) in enumerate(((-1200.0, 0.0), (1200.0, 0.0), (0.0, 600.0), (0.0, -600.0))):
        lf.light(f"water_light_{i}", lx, ly, 300.0, 1200.0, 2400.0, (215, 230, 255))
    bump("lake basins")


# ------------------------------------------------------------------ terraces, restaurants, dressing
def pave_ring(b, clear, f, hw, hd, depth=TERRACE_D, tile=300.0):
    """Pale stone paving tiles in the ring between the basin edge (hw, hd) and depth cm past it. Each
    tile is traced to the ground and skipped when the tile or its ground check finds an obstacle."""
    n = 0
    x0, x1 = -hw - depth, hw + depth
    y0, y1 = -hd - depth, hd + depth
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            if abs(lx) < hw + 20.0 and abs(ly) < hd + 20.0:
                continue                            # inside the basin: no paving
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)),
                                  ("yp", (0, ty / 2)), ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = clear.ground(wx, wy, 20000.0)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            if clear.blocked_by(wx - tx / 2.0, wx + tx / 2.0, wy - ty / 2.0, wy + ty / 2.0,
                                pts["c"] - 23.0, pts["c"] + 13.0, margin=0.0) is not None:
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            off = 0.2 * ((i % 2) + 2 * (j % 2))  # four levels: no two overlapping tiles share a top plane
            mk = "paver_border" if (i in (0, nx - 1) or j in (0, ny - 1)) else (
                "paver_band" if (i in (1, nx - 2) or j in (1, ny - 2)) else "pavers_light")
            b.box("terrace_pave", mk, wx, wy, pts["c"] - 11.0 + off, tx + 4.0, ty + 4.0, 24.0,
                  f.yaw, pitch, roll)
            n += 1
    bump("terrace paving tiles", n)
    return n


def skirt_line(b, clear, f, x0, y0, x1, y1):
    """A stone curb wall along the terrace outer edge, per 300 cm segment from under the ground to
    a lip above the paving (heights traced per segment)."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(round(length / 300.0)))
    for i in range(n):
        t = (i + 0.5) / n
        lx, ly = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy, 20000.0)
        if gz is None:
            continue
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = length / n
        off = 0.6 if i % 2 else 0.0
        why = clear.blocked_by(wx - 23.0, wx + 23.0, wy - 23.0, wy + 23.0, gz - 30.0, gz + 8.0, margin=0.0)
        if why is not None:
            SKIPPED.append(f"skirt segment {i}: blocked by {why}")
            continue
        b.box("terrace_skirt", "plinth", wx, wy, gz - 11.0 + off, seg + 2.0, 36.0, 30.0, yaw=yaw)
        b.box("terrace_skirt_cap", "stone_trim", wx, wy, gz + 2.5 + off, seg + 2.0, 44.0, 11.0, yaw=yaw)
        bump("terrace skirt segments")


def build_pavilion(b, clear, f, name, lx, ly, sy, idx):
    """One glass restaurant pavilion in a terrace corner, axis-aligned in the site frame: a stone
    pad and plinth traced to the ground, a lit back bar with bottle shelves, a counter with stools
    facing the lake, glass side walls, a roof slab with a glowing name band on the lake face, and a
    warm point light. sy is +1 on the north terrace (back bar on the north edge) or -1 on the south."""
    wx, wy = f.world(lx, ly)
    zs = [clear.ground(wx + dx, wy + dy, 20000.0) for dx in (-550.0, 550.0) for dy in (-400.0, 400.0)]
    if any(z is None for z in zs):
        log(f"skip pavilion {name}: no ground under the pad")
        SKIPPED.append(f"pavilion {name}: no ground")
        return
    base = max(zs) + Z_STEP
    pf = Frame(b, wx, wy, base, 0.0)
    w, d = 900.0 + 80.0, 700.0 + 80.0   # pad stays inside the terrace corner, clear of the basin plinth
    pf.box("pav_plinth", "plinth", 0.0, 0.0, min(zs) - PLINTH_BELOW - base, -6.0, w, d)
    pf.box("pav_plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)
    pf.box("pav_floor", "interior_floor", 0.0, 0.0, 0.5, 10.0, 900.0, 700.0)
    pf.box("pav_back", "interior_warm", 0.0, sy * 320.0, 10.0, 300.0, 900.0, 20.0)      # lit back wall
    pf.box("pav_mirror", "glass", 0.0, sy * 304.0, 100.0, 290.0, 840.0, 4.0)          # smoked mirror
    bottle_keys = ("bottle_wine", "bottle_gin", "bottle_champagne")
    for si, sz in enumerate((130.0, 210.0)):                                          # bottle shelves
        pf.box("pav_shelf", "dark_metal", 0.0, sy * 286.0, sz - 4.0, sz, 840.0, 30.0)
        pf.box("pav_shelf_strip", "soffit_glow", 0.0, sy * 278.0, sz - 7.0, sz - 4.0, 820.0, 12.0)
        for k in range(8):
            for j in range(2):
                bx = -350.0 + k * 100.0 + (15.0 if j else 0.0)
                bk = bottle_keys[(si * 8 + k + j) % 3]
                if bk in REAL:                  # a real bottle standing on the shelf
                    pf.mesh("pav_bottle", MESH_PATHS[bk], None, bx, sy * 286.0, sz)
                else:                           # fallback: body and neck in dark bottle glass
                    pf.cyl("pav_bottle", "bottle", bx, sy * 286.0, sz, sz + 21.0, 3.6)
                    pf.cyl("pav_bottle", "bottle", bx, sy * 286.0, sz + 21.0, sz + 29.0, 1.3)
                bump("pavilion bottles")
    pf.box("pav_counter_top", "table_top", 0.0, -sy * 40.0, 102.0, 110.0, 760.0, 110.0)
    pf.box("pav_counter", "black", 0.0, -sy * 40.0, 10.0, 102.0, 740.0, 90.0)
    for k in range(9):                                       # steel strips down the counter front
        pf.box("pav_counter_strip", "steel", -320.0 + k * 80.0, -sy * 88.0, 24.0, 98.0, 6.0, 4.0)
    pf.box("pav_footrail", "brass", 0.0, -sy * 106.0, 22.0, 26.0, 700.0, 6.0)
    for k in range(5):                                       # built bar stools along the counter
        sx = -300.0 + k * 150.0
        pf.cyl("pav_stool_seat", "black", sx, -sy * 150.0, 62.0, 68.0, 17.0)
        pf.cyl("pav_stool_post", "steel", sx, -sy * 150.0, 4.0, 62.0, 3.0)
        pf.cyl("pav_stool_foot", "black", sx, -sy * 150.0, 0.0, 4.0, 14.0)
    for sxx in (-1.0, 1.0):                                  # glass side walls
        pf.box("pav_glass_side", "glass", sxx * 442.0, 0.0, 10.0, 292.0, 4.0, 640.0)
    pf.box("pav_roof", "dark_metal", 0.0, 0.0, 300.0, 332.0, 980.0, 780.0)
    pf.box("pav_roof_band", "screen", 0.0, -sy * 392.0, 246.0, 292.0, 900.0, 5.0)   # glow band, lake face
    pf.box("pav_roof_strip", "soffit_glow", 0.0, -sy * 392.0, 238.0, 246.0, 900.0, 5.0)
    face_yaw = 270.0 if sy > 0 else 90.0                     # the lake side: north pavilion faces south
    pf.text(f"pav_name_{idx}", name, 0.0, -sy * 398.0, 269.0, 30.0, (255, 232, 200), yaw=face_yaw)
    pf.light(f"pav_light_{idx}", 0.0, 0.0, 240.0, 1100.0, 1100.0, (255, 214, 170))
    bump("restaurant pavilions")


def build_sign(b, clear, f, name, sx, sy):
    """The south entry pylon on the promenade axis: a stone base, a white tower with chase bulbs, a
    dark crossbeam carrying a glowing name band with the plaza name on the lake and street faces."""
    wx, wy = f.world(sx, sy)
    gz = clear.ground(wx, wy, 20000.0)
    if gz is None:
        log("skip entry sign: no ground")
        SKIPPED.append("entry sign: no ground")
        return
    if not clear.is_clear(wx - 260.0, wx + 260.0, wy - 260.0, wy + 260.0, gz - 10.0, gz + 700.0,
                          margin=10.0, what="entry sign"):
        SKIPPED.append("entry sign: blocked")
        return
    pf = Frame(b, wx, wy, gz, 0.0)
    pf.box("sign_base", "plinth", 0.0, 0.0, -102.0, -2.0, 500.0, 500.0)
    pf.box("sign_base_cap", "plinth_cap", 0.0, 0.0, -2.5, 4.0, 508.0, 508.0)
    pf.box("sign_base_step", "stone_trim", 0.0, 0.0, 3.5, 18.0, 420.0, 420.0)
    pf.box("sign_tower", "stone_trim", 0.0, 0.0, 17.5, 560.0, 120.0, 120.0)
    for fy in (60.5, -60.5):                                 # slim dark inlay up the tower faces
        pf.box("sign_tower_inlay", "dark_metal", 0.0, fy, 40.0, 440.0, 24.0, 2.0)
    pf.box("sign_beam", "dark_metal", 0.0, 0.0, 470.0, 504.0, 380.0, 100.0)
    pf.box("sign_head", "stone_trim", 0.0, 0.0, 503.5, 640.0, 380.0, 130.0)
    pf.box("sign_head_cap", "plinth_cap", 0.0, 0.0, 639.5, 648.0, 390.0, 140.0)
    for fy in (61.5, -61.5):                                 # recessed dark channel behind the chase bulbs
        pf.box("sign_chase_back", "black", 0.0, fy, 110.0, 530.0, 20.0, 4.0)
    for fy in (63.0, -63.0):
        for k in range(8):
            mk = "bulb" if k % 2 == 0 else "sign_glow"
            pf.boxc("sign_chase", mk, 0.0, fy, 120.0 + k * 52.0, 14.0, 14.0, 14.0)
    for fy in (67.25, -67.25):
        pf.box("sign_band", "screen", 0.0, fy, 514.0, 630.0, 360.0, 5.5)
    pf.text("sign_name_s", name, 0.0, -71.0, 572.0, 34.0, (230, 242, 255), yaw=270.0)
    pf.text("sign_name_n", name, 0.0, 71.0, 572.0, 34.0, (230, 242, 255), yaw=90.0)
    bump("entry signs")


def build_site(b, clear, rng, cx, cy, name):
    """Everything inside one group-checked plaza site: the basin on its levelled plinth, the
    promenade ring and skirt, restaurant terraces with dining sets and two pavilions, benches,
    lamps, palms, beds, festoon spans and the entry sign."""
    gs = sample_ground(clear, cx, cy, WATER_W + 2 * RIM, WATER_D + 2 * RIM)
    if gs is None:
        log("build_site: no ground under the basin; nothing built")
        return False
    lake_mn, lake_mx = gs
    lf = Frame(b, cx, cy, lake_mx + Z_STEP, 0.0)
    build_lake(b, lf, lake_mn)
    hw, hd = (WATER_W + 2 * RIM) / 2.0, (WATER_D + 2 * RIM) / 2.0
    f = Frame(b, cx, cy, 0.0, 0.0)
    pave_ring(b, clear, f, hw, hd)
    xw, xe = -hw - TERRACE_D, hw + TERRACE_D
    yn, ys = hd + TERRACE_D, -hd - TERRACE_D
    skirt_line(b, clear, f, xw, ys, xw, yn)
    skirt_line(b, clear, f, xe, ys, xe, yn)
    skirt_line(b, clear, f, xw + 20.0, yn, xe - 20.0, yn)
    skirt_line(b, clear, f, xw + 20.0, ys, xe - 20.0, ys)
    # restaurant dining rows on the two long terraces, every table facing the water (the south
    # centre stays clear: that is the entry axis to the sign)
    for sy in (1.0, -1.0):
        for x in (-1400.0, -700.0, 0.0, 700.0, 1400.0):
            if sy < 0 and x == 0.0:
                continue
            z = place_ok(clear, f, x, sy * 1625.0, 170.0, 170.0, 300.0, f"dining set {x:.0f} {sy:.0f}")
            if z is not None:
                bistro_set(Frame(b, *f.world(x, sy * 1625.0), z, 0.0), rng, 0.0, 0.0, 0.0)
        # low planter dividers between the dining rows and the promenade edge (south pair leaves
        # the entry axis open to the sign)
        if sy > 0:
            beds = [(0.0, 1500.0)]
        else:
            beds = [(-1150.0, 700.0), (1150.0, 700.0)]
        for bx, blen in beds:
            z = place_ok(clear, f, bx, sy * 1925.0, blen / 2.0 + 20.0, 60.0, 140.0, f"dining divider {sy:.0f}")
            if z is not None:
                planter_bed(Frame(b, *f.world(bx, sy * 1925.0), z, 0.0), rng, 0.0, 0.0, 0.0, blen, 80.0)
    # benches facing the water on the two short ends (west faces east, east faces west)
    for y in (-880.0, -440.0, 0.0, 440.0, 880.0):
        z = place_ok(clear, f, -hw - 400.0, y, 100.0, 110.0, 120.0, f"west bench {y:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(-hw - 400.0, y), z, 0.0), 0.0, 0.0, 0.0, 180.0)
        z = place_ok(clear, f, hw + 400.0, y, 100.0, 110.0, 120.0, f"east bench {y:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(hw + 400.0, y), z, 0.0), 0.0, 0.0, 0.0, 0.0)
    # two glass restaurant pavilions at opposite terrace corners (group-check covers the pads)
    build_pavilion(b, clear, f, PAVILION_NAMES[0], 2250.0, 1750.0, 1.0, 0)
    build_pavilion(b, clear, f, PAVILION_NAMES[1], -2250.0, -1750.0, -1.0, 1)
    # lamp posts: between the benches on the ends, along the dining terraces' outer edges
    lamp_spots = ([(-hw - 400.0, y) for y in (-660.0, -220.0, 220.0, 660.0)]
                  + [(hw + 400.0, y) for y in (-660.0, -220.0, 220.0, 660.0)]
                  + [(x, hd + 650.0) for x in (-900.0, 900.0)]
                  + [(x, -hd - 650.0) for x in (-900.0, 900.0)])
    for i, (lx, ly) in enumerate(lamp_spots):
        z = place_ok(clear, f, lx, ly, 40.0, 40.0, 500.0, f"terrace lamp {i}")
        if z is not None:
            lf2 = Frame(b, *f.world(lx, ly), z, 0.0)
            lamp_post(lf2, 0.0, 0.0, 0.0)
            if i % 4 == 0:
                lf2.light(f"terrace_light_{i}", 0.0, 0.0, 430.0, 900.0, 900.0, (255, 214, 170))
    # uplit palms in stone planters on the long terraces and short-end centres, clear of the
    # pavilions, dining sets, divider beds, lamps and festoon poles
    palm_spots = ([(-1350.0, hd + 650.0), (1350.0, hd + 650.0), (-1350.0, -hd - 650.0), (1350.0, -hd - 650.0)]
                  + [(-hw - 650.0, 0.0), (hw + 650.0, 0.0)])
    for i, (lx, ly) in enumerate(palm_spots):
        z = place_ok(clear, f, lx, ly, 120.0, 120.0, 1100.0, f"terrace palm {i}")
        if z is not None:
            palm_planter(Frame(b, *f.world(lx, ly), z, 0.0), rng, 0.0, 0.0, 0.0,
                         rng.uniform(700.0, 900.0), light=(i in (0, 3)))
    # low planter beds with shrubs and white flowers along the short-end outer edges
    for sx in (-1.0, 1.0):
        for y in (-950.0, 950.0):
            z = place_ok(clear, f, sx * (hw + 600.0), y, 60.0, 170.0, 140.0, f"end bed {sx:.0f} {y:.0f}")
            if z is not None:
                bedf = Frame(b, *f.world(sx * (hw + 600.0), y), z, 90.0)
                planter_bed(bedf, rng, 0.0, 0.0, 0.0, 300.0, 80.0)
    # catenary bulb wires over the restaurant terraces, pole to pole above the dining rows (the
    # south span runs inside the dining row so its wire clears the entry sign's head)
    for k, yy in ((0, hd + 500.0), (1, -hd - 50.0)):
        pz = {}
        for px in (-1650.0, 1650.0):
            z = place_ok(clear, f, px, yy, 30.0, 30.0, 620.0, f"fest pole {k}")
            if z is None:
                break
            pz[px] = z
        else:
            for px, z in pz.items():
                pole = Frame(b, *f.world(px, yy), z, 0.0)
                pole.cyl("fest_pole", "steel", 0.0, 0.0, -2.0, 558.0, 5.0)
                pole.cyl("fest_pole_base", "black", 0.0, 0.0, -2.0, 30.0, 12.0)
                pole.cyl("fest_pole_cap", "black", 0.0, 0.0, 556.0, 566.0, 7.5)
            string_span(b, f, -1650.0, yy, pz[-1650.0] + 550.0, 1650.0, yy, pz[1650.0] + 550.0)
            bump("string light poles", 2)
    # the entry sign on the south promenade axis, clear of the festoon poles and dining rows
    build_sign(b, clear, f, name, 0.0, -hd - 500.0)
    log(f"plaza '{name}' at ({cx:.0f}, {cy:.0f}): basin {WATER_W / 100:.0f}x{WATER_D / 100:.0f} m, "
        f"{COUNT.get('fountain jets', 0)} jets total, {COUNT.get('cafe tables', 0)} dining sets, "
        f"{COUNT.get('restaurant pavilions', 0)} restaurant pavilions, {COUNT.get('benches', 0)} benches, "
        f"{COUNT.get('lamps', 0)} lamps, {COUNT.get('palms', 0)} palms")
    return True


# ------------------------------------------------------------------ site search and run
# Downtown roomiest blocks first (growth pads, then midrise, then core); never the Paseo
# (A-*), enterable (B-N1/B-S1), landmark (C-N1) or conference-centre (D-S2 is downtown
# growth, kept: every candidate is still group-checked and refused when built on).
DOWNTOWN_BLOCKS = ["D-N2", "D-S3", "D-N1", "D-S1", "B-S3", "C-S3",
                  "B-N2", "B-S2", "C-N2", "C-S2", "C-S1", "D-S2"]


def candidate_ok(clear, cx, cy):
    """The site centred on (cx, cy) when the whole rectangle stands on ground varying by no more
    than SLOPE_MAX, touches neither hard exclusion, and the group check finds nothing in the way."""
    x0, x1, y0, y1 = cx - SITE_HX, cx + SITE_HX, cy - SITE_HY, cy + SITE_HY
    site = (x0, x1, y0, y1)
    if rects_overlap(site, TRAM_CORRIDOR):
        return None, "tram corridor"
    if rects_overlap(site, RW_SITE):
        return None, "River Walk site"
    gs = sample_ground(clear, cx, cy, 2 * SITE_HX, 2 * SITE_HY)
    if gs is None:
        return None, "no ground"
    mn, mx = gs
    if mx - mn > SLOPE_MAX:
        return None, f"ground varies {mx - mn:.0f} cm"
    base = mx + Z_STEP
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + 1900.0)
    if why is not None:
        return None, f"blocked by {why}"
    return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base}, None


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_real_meshes()          # the real kit meshes (a missing one falls back, never stops the run)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = list(DOWNTOWN_BLOCKS)
    for district in ("south", "north", "west"):
        try:
            blocks += OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"district {district} unavailable ({e}); skipped")
    log(f"candidate blocks: {', '.join(blocks)}")
    b = Batch()
    site = None
    site_block = None
    for block in blocks:
        try:
            x0, x1, y0, y1 = OP.block(block)
        except Exception as e:  # noqa: BLE001
            log(f"skip {block}: not a known block ({e})")
            continue
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        # candidate centres inside the EDGE_KEEP buildable square (the site must stay inside it)
        cands = [(cx, cy), (cx, cy - 700.0), (cx, cy + 700.0), (cx - 700.0, cy), (cx + 700.0, cy)]
        for px, py in cands:
            if px - SITE_HX < x0 + OP.EDGE_KEEP or px + SITE_HX > x1 - OP.EDGE_KEEP:
                continue
            if py - SITE_HY < y0 + OP.EDGE_KEEP or py + SITE_HY > y1 - OP.EDGE_KEEP:
                continue
            cand, why = candidate_ok(clear, px, py)
            if cand is not None:
                log(f"site on {block}: centre ({px:.0f}, {py:.0f}), "
                    f"ground {cand['mn']:.0f}..{cand['mx']:.0f}, base {cand['base']:.0f}")
                site, site_block = cand, block
                break
            log(f"site candidate on {block} ({px:.0f}, {py:.0f}) refused: {why}")
            SKIPPED.append(f"candidate {block} ({px:.0f}, {py:.0f}): {why}")
        if site is not None:
            break
    if site is None:
        log("NO SITE: no candidate block had a clear site; nothing built")
        return
    rng = random.Random(OP.seed("pdfpx-" + site_block))
    if not build_site(b, clear, rng, site["cx"], site["cy"], PLAZA_NAME):
        log(f"build failed on {site_block}, nothing kept")
        return
    clear.claim(site["cx"] - SITE_HX, site["cx"] + SITE_HX, site["cy"] - SITE_HY, site["cy"] + SITE_HY,
                site["mn"] - PLINTH_BELOW, site["base"] + 1900.0)
    b.flush()
    log(f"plaza built on {site_block}: '{PLAZA_NAME}'")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
