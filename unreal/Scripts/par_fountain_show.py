"""399. par_fountain_show (label prefix pfsx_, folder City/Paradise/FountainShow).

SWARM.md table row 399, Ryan's request word for word:
    "A dancing-fountain lake in front of The Strip (`out_south.py`): rows of jets and underwater
    lights, a viewing promenade with seating and two bars (jets stand still; PC animates later)"

Governing section "Water and Vegas touches (396-405, Dec 13): add-only", in substance: still Ryan's
utopia rule, in new places only; additions only, own prefix and folder; city_clear.Clearance before
every piece, stand on clear.ground(x, y), and where that finds nothing usable skip the spot and log
it; invented names, no people, no real brands, no browns on furniture; never build on Ryan's tower or
inside another job's footprint, skip and log instead; 399 sits in open ground in front of The Strip's
hotels and leaves their doors and drives clear. Every RULES.md pass holds (bug pass, cleanup pass,
photoreal bar, cross-check by another AI family).

What it builds and where (runtime-checked, nothing guessed in advance): one Bellagio-style
dancing-fountain show lake on the boulevard axis in the open gateway east of The Strip (site centre
found at run time, preferred (1500, -48000): east of the Paseo/tram corridor, west of the bay water,
south of the River Walk site). A raised black-floor basin (46 x 114 m water) with a stone coping ring
and balustrade, 54 nozzles in five rows (a tall centre spine, two leaning arc rows, two bubbler rows,
an outward fan at each end) with foam collars and submerged uplights, cool point lights over the
water; a pale-stone viewing terrace wrapping the basin with a ground-following skirt, benches facing
the water, bistro sets with cream umbrellas, uplit palms in stone planters, lamp posts, catenary bulb
wires, two entry pylons with chase bulbs and the show name; two glass bar pavilions ("THE BLUE HOUR"
north, "LUMEN BAR" south) with lit back bars, counters, stools and warm light. Jets stand still; the
PC animates later. All pieces are instanced (engine shapes, plus the real kit meshes named in the
pass note below) with existing materials only (verified under unreal/Content/ on this branch,
re-checked at run time before any of this job's old actors are destroyed, so a missing asset
leaves the old build intact).

Safety: the ONLY actors ever destroyed are pfsx_* from a previous run of this script; nothing
existing is moved, hidden, re-materialled or deleted, and nothing is hidden.

Dec 13 photoreal pass (job 433 `pass_par_fountain_show`, same prefix `pfsx_`, same folder, this
script edited in place): real meshes instead of engine cubes, real thickness and materials, lit
glass, no browns, no people. Everything stays where it was, with four logged exceptions where the
old piece was plainly wrong: (1) the festoon wires used a near-vertical cylinder pitch, so they
stood up like poles instead of spanning pole to pole - the pitch is now 90 degrees minus the span
elevation, and bulbs hang from the interior wire points; (2) the entry-pylon screens were 340 cm
panels floating on 120 cm towers - they now sit on a stone sign head carried by a dark crossbeam
through the tower, screens and text a few cm further out on the head faces; (3) west festoon poles
were planted through palm planters and a pylon base, and the north/south festoon poles sat 90 cm
from palm centres - the west row moves 4100 -> 3850 (4300 at the pylon-end spans, clear of the
pylon bases) and the north/south spans move to the midpoints between the palms (four spans a side);
(4) the underwater uplights sat under the opaque water sheet and never showed - their lenses now
sit just proud of the water, and the lake coping is widened so its faces do not share a plane with
the basin walls. What changed for the look: palms are the real SM_ext_palm mesh (the box-frond
palm is the fallback), palm planters are the lathe-turned SM_Lifex_RoundPlanter or hollow stone
walls with visible soil, topiary and planter beds are leaf-cluster meshes (SM_Lifex_LeafA/B) over
hollow planters, benches are SM_ParkX slats on bar frames, cafe chairs and bar stools are the real
SM_f9 kit meshes, bar shelves carry real CEO bottle meshes with glasses on the counter, jets taper
in three segments to a spray head, lamp lanterns are framed glass, and cafe tables carry cups and
a candle. Every real mesh is loaded before anything is destroyed and falls back to the old built
piece when missing, so a missing asset never loses the old build. Nothing was hidden or removed,
and only `pfsx_` actors are touched.

Run in the live editor (PC session only):
    py "Scripts/par_fountain_show.py"
Log: par_fountain_show.txt next to this script. Never saves. Safe to re-run. Units are cm, z is up.
Model: Muse Spark 1.3 (job 399); photoreal pass Muse Ember 1.1 Free (job 433)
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

P = "pfsx_"
FOLDER = "City/Paradise/FountainShow"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path below exists under unreal/Content/.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "glass": [SF + "MI_SF_Glass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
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
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/City/Plazas/M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "bench_slat": ["/Game/Bay/ParkDetail/M_ParkX_BenchSlat", SF + "MI_SF_PaleStone"],
    "bottle": [SF + "MI_SF_Bottle", LX + "M_Lifex_Black"],
    "candle": [LX + "M_Lifex_Candle", LX + "M_Lifex_BulbWarm"],
    "leaf_b": [LX + "MI_Lifex_Leaf_shrub_c", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_c"],
    "leaf_a_mat": [LX + "M_Lifex_LeafA", LX + "MI_Lifex_Leaf_shrub_a"],
    "leaf_b_mat": [LX + "M_Lifex_LeafB", LX + "MI_Lifex_Leaf_shrub_c"],
}

# Real kit meshes for the photoreal pass (each loaded before anything is destroyed; the old built
# piece stays as the fallback when a mesh is missing). Paths verified under unreal/Content/.
MESH_PATHS = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "round_planter": LX + "SM_Lifex_RoundPlanter",
    "leaf_a": LX + "SM_Lifex_LeafA",
    "leaf_b": LX + "SM_Lifex_LeafB",
    "slat_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",
    "slat_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",
    "bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",
    "chair": "/Game/FurnitureHQ/bsl_floor9/SM_f9_side_chair",
    "stool": "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back",
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
    "glass_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_wine",
    "glass_rocks": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_glass_rocks",
}
REAL = {}          # mesh key -> loaded StaticMesh (only the ones that exist)
PALM_H = [950.0]   # SM_ext_palm height at scale 1 (from its bounds when it loads)

SHOW_NAME = "AQUA LUMIERE"
BAR_NAMES = ("THE BLUE HOUR", "LUMEN BAR")   # north bar, south bar on the west terrace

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

RIM = 150.0            # the lake plinth runs this far past the basin walls on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)

# Hard exclusion rectangles (x0, x1, y0, y1): a candidate site overlapping one is refused, even when
# Clearance sees nothing there (the tram and the River Walk may not be built yet at run time).
TRAM_CORRIDOR = (-5330.0, -3330.0, -72000.0, 61500.0)   # the Paseo tram guideway, stations and columns
RW_SITE = (-3290.0, 20000.0, -40000.0, -12400.0)        # district_plan.RW_SITE


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    """The photoreal kit meshes that exist (loaded before anything is destroyed, like the
    materials). A missing mesh is logged once here and its builder falls back to the old piece."""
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
    inside below the rim. z0 is the ground it stands on; returns the soil-top height above z0.
    (The old solid stacked slabs buried the soil inside the lip.)"""
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + base_h, ow + 16.0, od + 16.0)
    iw, idp = ow - 2 * wall_t, od - 2 * wall_t
    for sy in (-1.0, 1.0):       # long walls along x, ends sunk into the side walls' line
        f.box("planter_wall", "planter", lx, ly + sy * (od / 2.0 - wall_t / 2.0),
              z0 + base_h, z0 + wall_h, ow, wall_t)
        f.box("planter_wall", "planter", lx + sy * (ow / 2.0 - wall_t / 2.0), ly,
              z0 + base_h, z0 + wall_h, wall_t, idp)
    rw, rd = ow + rim_over, od + rim_over
    for sy in (-1.0, 1.0):
        f.box("planter_lip", "planter", lx, ly + sy * (rd / 2.0 - 10.0),
              z0 + wall_h, z0 + wall_h + rim_h, rw, 20.0)
        f.box("planter_lip", "planter", lx + sy * (rw / 2.0 - 10.0), ly,
              z0 + wall_h, z0 + wall_h + rim_h, 20.0, rd - 40.0)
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
    """A park bench, 1.8 m, facing local -x: pale-grey composite slats (the real SM_ParkX slat and
    bar meshes, as in out_park.py) on black steel bar frames, else the old box slats in the same
    material. Seat top 46, back top 79, as before."""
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
            bf.box("bench_back", "bench_slat", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0,
                   68.0 + k * 16.0, 3.0, 180.0)
        for sy in (-80.0, 80.0):
            bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
            bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a pole, a framed warm lantern (glass core in
    corner posts and top/bottom frames) and a cone cap with a finial."""
    f.box("lamp_plinth", "black", lx, ly, z0 - 2.0, z0 + 8.0, 34.0, 34.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 6.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern_base", "black", lx, ly, z0 + h - 44.0, z0 + h - 38.0, 34.0, 34.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 38.0, z0 + h + 10.0, 26.0, 26.0)
    for sx in (-14.0, 14.0):
        for sy in (-14.0, 14.0):
            f.box("lamp_lantern_post", "black", lx + sx, ly + sy, z0 + h - 44.0, z0 + h + 16.0, 4.0, 4.0)
    f.box("lamp_lantern_top", "black", lx, ly, z0 + h + 10.0, z0 + h + 16.0, 34.0, 34.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    f.ell("lamp_finial", "black", lx, ly, z0 + h + 46.0, 4.0, 4.0, 5.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round stone cafe table with chairs facing it and a square cream market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    # what sits on a cafe table: two cups on saucers and a candle under the umbrella pole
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
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 34.0, 2.5,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 22.0, 2.5,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
        if light:
            label = light if isinstance(light, str) else "palm_light"
            f.light(label, lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def palm_planter(tf, rng, lx, ly, z0, h, light=False):
    """A stone planter with a palm in it, z0 the terrace top: the lathe-turned round planter
    (SM_Lifex_RoundPlanter, r 61 at scale 1, scaled to r 100) when it loads, else hollow square
    stone walls. Either way the soil shows below the rim and the palm stands on it."""
    if "round_planter" in REAL:
        rs = 100.0 / 61.0
        tf.mesh("palm_planter", MESH_PATHS["round_planter"], "planter", lx, ly, z0, sx=rs, sy=rs, sz=rs)
        tf.cyl("planter_soil", "soil", lx, ly, z0 + 80.0, z0 + 83.0, 92.0)
        soil_top = 83.0
    else:
        soil_top = planter_walls(tf, lx, ly, z0, 200.0, 200.0, 88.0)
    pf = tf.sub(lx, ly, yaw=0.0, z=z0 + soil_top)
    palm(pf, rng, 0.0, 0.0, 0.0, h, uplight=True,
         light=(f"terrace_palm_light_{lx:.0f}_{ly:.0f}" if light else False))
    bump("planters")


def topiary(f, lx, ly, z0, kind=0):
    """A hollow stone planter with a clipped leaf topiary on visible soil: a ball, a stacked cone
    of shrinking leaf clusters, or a two-ball stack (leaf clusters when they load)."""
    soil_top = z0 + planter_walls(f, lx, ly, z0, 80.0, 80.0, 72.0, wall_t=10.0, rim_h=10.0)
    if kind == 0:
        leaf_cluster(f, lx, ly, soil_top + 46.0, 50.0, 50.0, 50.0, yaw_seed=lx + ly)
    elif kind == 1:
        for zoff, r in ((28.0, 42.0), (78.0, 30.0), (122.0, 19.0)):
            leaf_cluster(f, lx, ly, soil_top + zoff, r, r, r * 0.85, yaw_seed=lx - ly + zoff)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, soil_top - 4.0, soil_top + 66.0, 3.0)
        leaf_cluster(f, lx, ly, soil_top + 38.0, 34.0, 34.0, 34.0, yaw_seed=lx)
        leaf_cluster(f, lx, ly, soil_top + 108.0, 26.0, 26.0, 26.0, yaw_seed=ly)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low hollow stone planter (walls, visible soil) with clipped leaf shrubs and a
    white flower edge along the front."""
    wt = 14.0
    f.box("bed_base", "planter", lx, ly, z0 - 2.0, z0 + 8.0, length + 16.0, width + 16.0)
    for sy in (-1.0, 1.0):
        f.box("bed_wall", "planter", lx, ly + sy * (width / 2.0 - wt / 2.0), z0 + 8.0, z0 + 45.0, length, wt)
        f.box("bed_wall", "planter", lx + sy * (length / 2.0 - wt / 2.0), ly, z0 + 8.0, z0 + 45.0,
              wt, width - 2 * wt)
    f.box("bed_soil", "soil", lx, ly, z0 + 8.0, z0 + 41.0, length - 2 * wt, width - 2 * wt)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        leaf_cluster(f, x, ly + rng.uniform(-8.0, 8.0), z0 + 69.0, 38.0, width * 0.36, 30.0,
                     yaw_seed=x * 3.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.175, z0 + 46.0, 14.0, 12.0, 8.0)
    bump("planter beds")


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


# ------------------------------------------------------------------ the show lake
WATER_W = 4600.0     # water sheet, x (the lake's long axis runs north-south, facing the Strip)
WATER_D = 11400.0    # water sheet, y
LAKE_W = WATER_W + 300.0    # basin outer walls (rim walls 150 each side)
LAKE_D = WATER_D + 300.0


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


def build_lake(b, lf, lake_mn):
    """The basin on its plinth: stone walls, a black floor, still water, a coping ring, a balustrade,
    five rows of jets with foam collars and submerged uplights, cool light over the water."""
    w, d = LAKE_W + 2 * RIM, LAKE_D + 2 * RIM
    base = lf.oz
    z_plinth = lake_mn - PLINTH_BELOW - base
    lf.box("lake_plinth", "plinth", 0.0, 0.0, z_plinth, -6.0, w, d)
    lf.box("lake_plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)
    hw, hd = LAKE_W / 2.0, LAKE_D / 2.0
    for sx in (-1.0, 1.0):                      # basin outer walls, east and west
        lf.box("lake_wall", "stone_trim", sx * (hw - 75.0), 0.0, -6.0, 46.0, 150.0, LAKE_D)
    for sy in (-1.0, 1.0):                      # north and south walls, sunk 2 cm into the side walls
        lf.box("lake_wall", "stone_trim", 0.0, sy * (hd - 75.0), -6.0, 46.0, LAKE_W - 300.0 + 4.0, 150.0)
    lf.box("lake_floor", "black_marble", 0.0, 0.0, 40.0, 44.0, WATER_W + 4.0, WATER_D + 4.0)
    lf.box("lake_water", "water", 0.0, 0.0, 66.0, 68.0, WATER_W + 4.0, WATER_D + 4.0)
    for sx in (-1.0, 1.0):                      # coping ring on the walls: 162 wide, sitting on the wall
        lf.box("lake_coping", "stone_trim", sx * (hw - 75.0), 0.0, 46.0, 98.0, 162.0, LAKE_D)   # tops (no shared plane with the wall faces, 6 cm overhang)
    for sy in (-1.0, 1.0):                      # north/south coping butts the east/west coping inner faces
        lf.box("lake_coping", "stone_trim", 0.0, sy * (hd - 75.0), 46.0, 98.0, LAKE_W - 312.0, 162.0)
    wx = hw - 75.0                              # balustrade on the coping: runs butt the corner piers
    low_balustrade(lf, -hd + 95.0, hd - 95.0, -wx, 98.0)
    low_balustrade(lf, -hd + 95.0, hd - 95.0, wx, 98.0)
    nlf = lf.sub(0.0, 0.0, 90.0)                # short sides run along x: same builder, turned frame
    low_balustrade(nlf, -hw + 95.0, hw - 95.0, hd - 75.0, 98.0)
    low_balustrade(nlf, -hw + 95.0, hw - 95.0, -(hd - 75.0), 98.0)
    for sx in (-1.0, 1.0):                      # corner piers close the balustrade corners
        for sy in (-1.0, 1.0):
            lf.box("bal_corner", "stone_trim", sx * wx, sy * (hd - 75.0), 98.0, 190.0, 40.0, 40.0)
            lf.box("bal_corner_cap", "stone_trim", sx * wx, sy * (hd - 75.0), 190.0, 198.0, 46.0, 46.0)
    bump("lake basins")
    def lake_uplight(lx, ly):
        """A submerged uplight by a jet: dark housing up to the water sheet, lens just proud of it
        (the old lens sat at z 44-46, under the opaque sheet at 66-68, and never showed)."""
        lf.cyl("lake_uplight_housing", "black", lx, ly, 58.0, 68.0, 13.0)
        lf.cyl("lake_uplight", "uplight", lx, ly, 68.0, 69.5, 11.0)

    # centre spine: tall vertical shooters, tallest in the middle
    spine_h = [900.0, 1100.0, 1300.0, 1450.0, 1450.0, 1300.0, 1100.0, 900.0]
    for i, h in enumerate(spine_h):
        y = -4900.0 + i * 1400.0
        jet_column(lf, 0.0, y, h, r=5.5)
        lake_uplight(60.0, y)
    # arc rows: lean outward, a frozen curtain of water
    arc_h = [700.0, 800.0, 900.0, 1000.0, 1000.0, 900.0, 800.0, 700.0]
    for i, h in enumerate(arc_h):
        y = -4900.0 + i * 1400.0
        jet_column(lf, 1200.0, y, h, r=4.0, pitch=14.0)
        jet_column(lf, -1200.0, y, h, r=4.0, pitch=-14.0)
        if i % 2 == 0:
            lake_uplight(1260.0, y)
            lake_uplight(-1260.0, y)
    # bubbler rows: low foam domes along the outer edges
    for i in range(10):
        y = -4950.0 + i * 1100.0
        h = 380.0 if i % 2 == 0 else 260.0
        jet_column(lf, 1900.0, y, h, r=6.0)
        jet_column(lf, -1900.0, y, h, r=6.0)
        if i % 3 == 0:
            lake_uplight(1960.0, y)
            lake_uplight(-1960.0, y)
    # end fans: five jets at each short end leaning outward, edges highest
    for sy in (1.0, -1.0):
        for k in range(5):
            x = -1600.0 + k * 800.0
            jet_column(lf, x, sy * 5200.0, 600.0 + 100.0 * abs(k - 2), r=4.5, roll=-sy * (10.0 + 5.0 * abs(k - 2)))
    # cool light pooled on the water (no shadows)
    for i in range(6):
        lf.light(f"water_light_{i}", 0.0, -4500.0 + i * 1800.0, 300.0, 1200.0, 2400.0, (215, 230, 255))


# ------------------------------------------------------------------ terrace, bars, dressing
TERRACE_W = 1600.0   # west terrace depth (holds the bars and the main viewing line)
TERRACE_E = 1000.0   # east terrace depth
TERRACE_NS = 1000.0  # north/south terrace depth
SITE_HX = 4400.0     # half extents of the checked site rectangle (lake, terraces, bars, pylons)
SITE_HY = 7200.0


def pave_terrace(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Pale stone paving tiles over a site-frame rectangle, each tilted to the ground under it and
    sunk to stay closed (check-only per tile: the site was group-checked clear first)."""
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
                pts[key] = clear.ground(wx, wy, 20000.0)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            if clear.blocked_by(wx - tx / 2.0, wx + tx / 2.0, wy - ty / 2.0, wy + ty / 2.0,
                                pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0) is not None:
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            # neighbours overlap 4 cm to close the joints; alternate tops by 0.6 cm so the overlap
            # strips never share a plane (flat ground would flicker otherwise)
            off = 0.6 if (i + j) % 2 else 0.0
            b.box("terrace_pave", mk, wx, wy, pts["c"] - 11.0 + off, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("terrace paving tiles", n)
    return n


def skirt_line(b, clear, f, x0, y0, x1, y1):
    """A stone curb wall along the terrace outer edge, per 300 cm segment from under the ground to a
    lip above the paving (inside the group-checked site, heights traced per segment)."""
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
        off = 0.6 if i % 2 else 0.0    # segments overlap 2 cm; alternate tops so flat runs never flicker
        b.box("terrace_skirt", "plinth", wx, wy, gz - 11.0 + off, seg + 2.0, 40.0, 38.0, yaw=yaw)
        bump("terrace skirt segments")


def string_span(b, f, x0, y0, z0a, x1, y1, z0b, bulbs="bulb"):
    """A catenary bulb wire between two pole tops (each end at its own pole's height): five sagging
    dark segments, warm bulbs hung on short drops from the interior wire points. A z-axis cylinder
    needs ~90 degrees of pitch to lie along the span (as park_r3_cinema.py notes); the old
    near-zero pitch stood every wire segment up like a pole."""
    pts = []
    for k in range(6):
        t = k / 5.0
        sag = math.sin(math.pi * t) * 45.0
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0a + (z0b - z0a) * t - sag))
    for k in range(5):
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
    for k in range(1, 5):                       # interior points only: no bulb buried in a pole top
        px, py, pz = pts[k]
        wx1, wy1 = f.world(px, py)
        b.cyl("fest_hanger", "black", wx1, wy1, f.oz + pz - 3.0, 6.0, 1.0)
        b.ell("fest_bulb", bulbs, wx1, wy1, f.oz + pz - 11.0, 4.0, 4.0, 5.0)
    bump("string light spans")


def build_bar(b, clear, f, rng, name, side, idx):
    """One glass bar pavilion on the west terrace: a stone pad and plinth, a lit back bar with bottle
    shelves, a counter with stools, glass side walls, a roof slab with a glowing name band, warm light."""
    lx, ly = -3400.0, side * 5400.0
    wx, wy = f.world(lx, ly)
    zs = [clear.ground(wx + dx, wy + dy, 20000.0) for dx in (-700.0, 700.0) for dy in (-450.0, 450.0)]
    if any(z is None for z in zs):
        log(f"skip bar {name}: no ground under the pad")
        SKIPPED.append(f"bar {name}: no ground")
        return
    base = max(zs) + Z_STEP
    bf = Frame(b, wx, wy, base, f.yaw)
    w, d = 1400.0 + 2 * RIM, 900.0 + 2 * RIM
    bf.box("bar_plinth", "plinth", 0.0, 0.0, min(zs) - PLINTH_BELOW - base, -6.0, w, d)
    bf.box("bar_plinth_cap", "plinth_cap", 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)
    bf.box("bar_floor", "interior_floor", 0.0, 0.0, 0.5, 10.0, 1400.0, 900.0)
    bf.box("bar_back", "interior_warm", -640.0, 0.0, 10.0, 300.0, 20.0, 900.0)   # lit back wall
    bf.box("bar_mirror", "glass", -628.0, 0.0, 100.0, 290.0, 4.0, 860.0)         # smoked mirror behind the bottles
    bottle_keys = ("bottle_wine", "bottle_gin", "bottle_champagne")
    for si, sz in enumerate((110.0, 180.0, 250.0)):                             # bottle shelves
        bf.box("bar_shelf", "dark_metal", -610.0, 0.0, sz - 4.0, sz, 30.0, 860.0)
        bf.box("bar_shelf_strip", "soffit_glow", -606.0, 0.0, sz - 7.0, sz - 4.0, 12.0, 840.0)
        for k in range(8):
            for j in range(2):
                by = -350.0 + k * 100.0 + (15.0 if j else 0.0)
                bk = bottle_keys[(si * 8 + k + j) % 3]
                if bk in REAL:                  # a real CEO bottle standing on the shelf
                    bf.mesh("bar_bottle", MESH_PATHS[bk], None, -610.0, by, sz)
                else:                           # fallback: body and neck in dark bottle glass
                    bf.cyl("bar_bottle", "bottle", -610.0, by, sz, sz + 21.0, 3.6)
                    bf.cyl("bar_bottle", "bottle", -610.0, by, sz + 21.0, sz + 29.0, 1.3)
                bump("bar bottles")
    bf.box("bar_counter_top", "table_top", -300.0, 0.0, 102.0, 110.0, 120.0, 760.0)
    bf.box("bar_counter", "black", -300.0, 0.0, 10.0, 102.0, 100.0, 740.0)
    for k in range(9):                                       # steel strips down the counter front
        bf.box("bar_counter_strip", "steel", -248.0, -320.0 + k * 80.0, 24.0, 98.0, 4.0, 6.0)
    bf.box("bar_footrail", "brass", -230.0, 0.0, 22.0, 26.0, 6.0, 700.0)
    for fy in (-250.0, 0.0, 250.0):                            # footrail brackets back to the counter
        bf.box("bar_footrail_bracket", "brass", -240.0, fy, 23.0, 25.0, 22.0, 4.0)
    for k, gy in enumerate((-220.0, 0.0, 220.0)):              # glasses set out on the counter top
        gk = "glass_wine" if k % 2 else "glass_rocks"
        if gk in REAL:
            bf.mesh("bar_glass", MESH_PATHS[gk], None, -272.0, gy, 110.0)
        else:
            bf.cyl("bar_glass", "glass", -272.0, gy, 110.0, 119.0, 3.4)
        bump("bar glasses")
    for k in range(5):                                                          # stools face the counter (west)
        sy = -280.0 + k * 140.0
        if "stool" in REAL:             # SM_f9_stool_back: faces +x at yaw 0, pivot at the floor
            bf.mesh("bar_stool", MESH_PATHS["stool"], None, -120.0, sy, 10.0, yaw=180.0)
            bump("bar stools real")
        else:
            bf.cyl("bar_stool_seat", "chair", -120.0, sy, 70.0, 78.0, 22.0)
            bf.cyl("bar_stool_stem", "black", -120.0, sy, 10.0, 70.0, 3.0)
            bf.cyl("bar_stool_foot", "black", -120.0, sy, 10.0, 14.0, 18.0)
    for sy in (-450.0, 450.0):                                                  # glass side walls in dark frames
        bf.box("bar_sill", "black", 0.0, sy, 10.0, 24.0, 1320.0, 14.0)
        bf.box("bar_glass", "shop_glass", 0.0, sy, 24.0, 292.0, 1300.0, 8.0)
        for k in range(7):
            bf.box("bar_mullion", "black", -600.0 + k * 200.0, sy, 24.0, 292.0, 10.0, 10.0)
        bf.box("bar_beam", "black", 0.0, sy, 292.0, 308.0, 1340.0, 16.0)
    bf.box("bar_roof", "concrete", 0.0, 0.0, 320.0, 345.0, 1500.0, 1000.0)
    for sy in (-502.0, 502.0):                                                  # dark roof edge trim, north/south
        bf.box("bar_roof_trim", "dark_metal", 0.0, sy, 336.0, 345.0, 1504.0, 4.0)
    bf.box("bar_roof_trim", "dark_metal", -752.0, 0.0, 336.0, 345.0, 4.0, 1000.0)
    bf.box("bar_skylight", "glass", 0.0, 0.0, 345.0, 349.0, 800.0, 500.0)        # glass roof light
    for gy in (-125.0, 0.0, 125.0):                                             # skylight glazing bars
        bf.box("bar_skylight_bar", "black", 0.0, gy, 349.0, 351.0, 800.0, 8.0)
    for gx in (-200.0, 0.0, 200.0):        # cross bars sit 1.5 cm proud at the crossings (no shared tops)
        bf.box("bar_skylight_bar", "black", gx, 0.0, 350.5, 352.5, 8.0, 500.0)
    for sy in (-260.0, 260.0):
        bf.box("bar_skylight_curb", "black", 0.0, sy, 343.0, 353.0, 840.0, 20.0)
    for sx in (-410.0, 410.0):
        bf.box("bar_skylight_curb", "black", sx, 0.0, 343.0, 353.0, 20.0, 500.0)
    bf.box("bar_soffit", "soffit_glow", 0.0, 0.0, 310.0, 318.0, 1300.0, 800.0)   # warm ceiling under the roof
    bf.box("bar_fascia", "sign_glow", 752.0, 0.0, 300.0, 320.0, 4.0, 960.0)      # glowing band, faces the lake
    bf.box("bar_sign", "black", 700.0, 0.0, 236.0, 322.0, 30.0, 900.0)          # hanging name panel under the roof
    bf.text(f"bar_name_{idx}", name, 718.0, 0.0, 278.0, 55.0, (255, 246, 230), yaw=0.0)
    bf.box("bar_menu", "screen", -100.0, 460.0, 120.0, 200.0, 200.0, 6.0)        # menu board, mounted off the glass
    bf.box("bar_menu_frame", "black", -100.0, 457.0, 112.0, 208.0, 214.0, 4.0)
    bf.text(f"bar_menu_text_{idx}_a", "COCKTAILS", -100.0, 464.0, 178.0, 16.0, (255, 246, 230), yaw=90.0)
    bf.text(f"bar_menu_text_{idx}_b", "OPEN LATE", -100.0, 464.0, 150.0, 13.0, (255, 246, 230), yaw=90.0)
    bf.light(f"bar_light_{idx}_a", -300.0, -200.0, 280.0, 800.0, 900.0, (255, 214, 170))
    bf.light(f"bar_light_{idx}_b", -300.0, 200.0, 280.0, 800.0, 900.0, (255, 214, 170))
    bump("bars")


def build_pylon(b, clear, f, side, idx):
    """One show entry pylon at a west terrace corner: a white tower with chase-bulb strips, a glowing
    screen and the show name on both faces, topiary flanking it."""
    lx, ly = -3900.0, side * 6500.0
    wx, wy = f.world(lx, ly)
    gz = clear.ground(wx, wy, 20000.0)
    if gz is None:
        log(f"skip entry pylon {idx}: no ground")
        SKIPPED.append(f"entry pylon {idx}: no ground")
        return None
    pf = Frame(b, wx, wy, gz, f.yaw)
    pf.box("pylon_base", "plinth", 0.0, 0.0, -102.0, -2.0, 500.0, 500.0)
    pf.box("pylon_base_cap", "plinth_cap", 0.0, 0.0, -2.0, 4.0, 508.0, 508.0)
    pf.box("pylon_tower", "stone_white", 0.0, 0.0, 4.0, 860.0, 120.0, 120.0)
    pf.box("pylon_crown", "dark_metal", 0.0, 0.0, 860.0, 900.0, 150.0, 150.0)
    # sign head: a dark crossbeam through the tower carries the wide stone head the screens sit on
    # (the old 340 cm screens floated on the 120 cm tower faces with nothing behind them)
    pf.box("pylon_beam", "dark_metal", 0.0, 0.0, 656.0, 690.0, 100.0, 360.0)
    pf.box("pylon_head", "stone_white", 0.0, 0.0, 690.0, 846.0, 130.0, 360.0)
    for face, fx in ((0.0, 62.0), (180.0, -62.0)):                              # chase-bulb strips, both faces
        for k in range(10):                                                       # stay below the beam (starts at 656)
            mk = "bulb" if (k + idx) % 2 == 0 else "sign_glow"
            pf.boxc(f"pylon_chase_{idx}", mk, fx, 0.0, 130.0 + k * 58.0, 14.0, 14.0, 14.0, yaw=face)
    for face, fx in ((0.0, 67.0), (180.0, -67.0)):                              # screen + name, both faces of the head
        pf.box(f"pylon_screen_{idx}", "screen", fx, 0.0, 700.0, 830.0, 4.0, 340.0, yaw=face)
        pf.box(f"pylon_screen_trim_{idx}", "black", fx, 0.0, 694.0, 700.0, 6.0, 344.0, yaw=face)
        pf.box(f"pylon_screen_trim_{idx}", "black", fx, 0.0, 830.0, 836.0, 6.0, 344.0, yaw=face)
    for side, fy in ((90.0, 61.0), (-90.0, -61.0)):                              # lit slots on the side faces
        pf.box(f"pylon_slot_{idx}", "window_lit", 0.0, fy, 180.0, 640.0, 60.0, 4.0, yaw=side)
    pf.text(f"pylon_name_{idx}_e", SHOW_NAME, 71.0, 0.0, 765.0, 45.0, (230, 242, 255), yaw=0.0)
    pf.text(f"pylon_name_{idx}_w", SHOW_NAME, -71.0, 0.0, 765.0, 45.0, (230, 242, 255), yaw=180.0)
    bump("entry pylons")
    return gz


def build_site(b, clear, rng, f, site):
    """Everything inside the group-checked site rectangle. Lake on its levelled plinth; terraces,
    skirt, bars, pylons and dressing traced to the ground per piece."""
    cx, cy = site["cx"], site["cy"]
    # lake base from the ground under the basin footprint alone
    gs = sample_ground(clear, cx, cy, LAKE_W + 2 * RIM, LAKE_D + 2 * RIM)
    if gs is None:
        log("build_site: no ground under the basin; nothing built")
        return False
    lake_mn, lake_mx = gs
    lf = Frame(b, cx, cy, lake_mx + Z_STEP, 0.0)
    build_lake(b, lf, lake_mn)
    hw, hd = LAKE_W / 2.0, LAKE_D / 2.0
    # viewing terraces round the basin (west deep enough for the bars; no two rects share ground)
    pave_terrace(b, clear, f, -hw - RIM - TERRACE_W, -hw - RIM, -hd - RIM - TERRACE_NS, hd + RIM + TERRACE_NS)
    pave_terrace(b, clear, f, hw + RIM, hw + RIM + TERRACE_E, -hd - RIM - TERRACE_NS, hd + RIM + TERRACE_NS)
    pave_terrace(b, clear, f, -hw - RIM, hw + RIM, hd + RIM, hd + RIM + TERRACE_NS, mk="pavers_light")
    pave_terrace(b, clear, f, -hw - RIM, hw + RIM, -hd - RIM - TERRACE_NS, -hd - RIM, mk="pavers_light")
    # ground-following skirt round the terrace outer edge
    xw, xe = -hw - RIM - TERRACE_W, hw + RIM + TERRACE_E
    yn, ys = hd + RIM + TERRACE_NS, -hd - RIM - TERRACE_NS
    skirt_line(b, clear, f, xw, ys, xw, yn)
    skirt_line(b, clear, f, xe, ys, xe, yn)
    skirt_line(b, clear, f, xw + 20.0, yn, xe - 20.0, yn)
    skirt_line(b, clear, f, xw + 20.0, ys, xe - 20.0, ys)
    # two bars on the west terrace
    for idx, (name, side) in enumerate(zip(BAR_NAMES, (1.0, -1.0))):
        build_bar(b, clear, f, rng, name, side, idx)
    # entry pylons at the west corners, topiary flanking them
    for idx, side in enumerate((1.0, -1.0)):
        gz = build_pylon(b, clear, f, side, idx)
        if gz is not None:
            for dy in (-260.0, 260.0):
                z = place_ok(clear, f, -3520.0, side * 6500.0 + dy, 60.0, 60.0, 260.0,
                             f"pylon topiary {idx}")
                if z is not None:
                    topiary(Frame(b, *f.world(-3520.0, side * 6500.0 + dy), z, 0.0), 0.0, 0.0, 0.0,
                            kind=idx % 3)
    # benches facing the water (west faces east, east faces west, north faces south, south faces north)
    for y in (-6000.0, -4800.0, -3600.0, -2400.0, -1200.0, 0.0, 1200.0, 2400.0, 3600.0, 4800.0, 6000.0):
        if abs(abs(y) - 5400.0) < 1000.0:
            continue                                    # keep the bar fronts clear
        z = place_ok(clear, f, -3050.0, y, 100.0, 110.0, 120.0, f"west bench {y:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(-3050.0, y), z, 0.0), 0.0, 0.0, 0.0, 180.0)
        z = place_ok(clear, f, 3050.0, y, 100.0, 110.0, 120.0, f"east bench {y:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(3050.0, y), z, 0.0), 0.0, 0.0, 0.0, 0.0)
    for x in (-3300.0, -2000.0, -700.0, 700.0, 2000.0, 3300.0):
        z = place_ok(clear, f, x, 6480.0, 110.0, 100.0, 120.0, f"north bench {x:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(x, 6480.0), z, 0.0), 0.0, 0.0, 0.0, 90.0)
        z = place_ok(clear, f, x, -6480.0, 110.0, 100.0, 120.0, f"south bench {x:.0f}")
        if z is not None:
            bench(Frame(b, *f.world(x, -6480.0), z, 0.0), 0.0, 0.0, 0.0, -90.0)
    # bistro sets with cream umbrellas: a quiet row on the east terrace, two by each bar
    for y in (-4200.0, -1800.0, 1800.0, 4200.0):
        z = place_ok(clear, f, 3100.0, y, 160.0, 160.0, 300.0, f"east bistro {y:.0f}")
        if z is not None:
            bistro_set(Frame(b, *f.world(3100.0, y), z, 0.0), rng, 0.0, 0.0, 0.0)
    for side in (1.0, -1.0):
        for y in (side * 4400.0, side * 6400.0):
            z = place_ok(clear, f, -3400.0, y, 160.0, 160.0, 300.0, f"bar bistro {y:.0f}")
            if z is not None:
                bistro_set(Frame(b, *f.world(-3400.0, y), z, 0.0), rng, 0.0, 0.0, 0.0)
    # uplit palms in stone planters along the terrace outer edge
    palm_spots = ([(-4000.0, y) for y in (-2700.0, -900.0, 900.0, 2700.0)]
                  + [(3100.0, y) for y in (-2700.0, -900.0, 900.0, 2700.0)]
                  + [(x, 6780.0) for x in (-3400.0, -1700.0, 0.0, 1700.0, 3400.0)]
                  + [(x, -6780.0) for x in (-3400.0, -1700.0, 0.0, 1700.0, 3400.0)])
    for i, (lx, ly) in enumerate(palm_spots):
        z = place_ok(clear, f, lx, ly, 120.0, 120.0, 1100.0, f"terrace palm {i}")
        if z is not None:
            palm_planter(Frame(b, *f.world(lx, ly), z, 0.0), rng, 0.0, 0.0, 0.0,
                         rng.uniform(700.0, 900.0), light=(i % 3 == 0))
    # lamp posts between the palms; every third carries a warm light
    lamp_spots = ([(-4000.0, y) for y in (-3600.0, -1800.0, 0.0, 1800.0, 3600.0)]
                  + [(2800.0, y) for y in (-3600.0, -1800.0, 0.0, 1800.0, 3600.0)])
    for i, (lx, ly) in enumerate(lamp_spots):
        z = place_ok(clear, f, lx, ly, 40.0, 40.0, 500.0, f"terrace lamp {i}")
        if z is not None:
            lf2 = Frame(b, *f.world(lx, ly), z, 0.0)
            lamp_post(lf2, 0.0, 0.0, 0.0)
            if i % 3 == 0:
                lf2.light(f"terrace_light_{i}", 0.0, 0.0, 430.0, 900.0, 900.0, (255, 214, 170))
    # planter beds beside each bar
    for side in (1.0, -1.0):
        for y in (side * 4730.0, side * 6070.0):
            z = place_ok(clear, f, -3400.0, y, 170.0, 60.0, 140.0, f"bar bed {y:.0f}")
            if z is not None:
                planter_bed(Frame(b, *f.world(-3400.0, y), z, 0.0), rng, 0.0, 0.0, 0.0, 300.0, 80.0)
    # catenary bulb wires over the west promenade and the north/south terraces. Logged moves from
    # job 399: the west pole row was at x -4100, planted through the palm planters at x -4000 (same
    # ys) and through the pylon bases at y +-6300; it now stands at x -3850 (clear of the planters'
    # east faces), and at x -4300 on the two pylon-end spans (clear of the pylon bases). The
    # north/south spans were at the palm xs (a pole 90 cm from a palm centre); they now stand at
    # the midpoints between the palms, four spans a side.
    for k, y in enumerate((-6300.0, -4500.0, -2700.0, -900.0, 900.0, 2700.0, 4500.0, 6300.0)):
        wx0 = -4300.0 if abs(y) > 6000.0 else -3850.0
        pz = {}
        for px in (wx0, -2700.0):
            z = place_ok(clear, f, px, y, 30.0, 30.0, 620.0, f"fest pole west {k}")
            if z is None:
                break
            pz[px] = z
        else:
            for px, z in pz.items():
                pole = Frame(b, *f.world(px, y), z, 0.0)
                pole.cyl("fest_pole", "steel", 0.0, 0.0, -2.0, 558.0, 5.0)
                pole.cyl("fest_pole_base", "black", 0.0, 0.0, -2.0, 30.0, 12.0)
                pole.cyl("fest_pole_cap", "black", 0.0, 0.0, 556.0, 566.0, 7.5)
            string_span(b, f, wx0, y, pz[wx0] + 550.0, -2700.0, y, pz[-2700.0] + 550.0)
            bump("string light poles", 2)
    for side, yy in ((1.0, 6480.0), (-1.0, -6480.0)):
        for k, x in enumerate((-2550.0, -850.0, 850.0, 2550.0)):
            pz = {}
            for py in (yy - 390.0, yy + 390.0):
                z = place_ok(clear, f, x, py, 30.0, 30.0, 620.0, f"fest pole {k}")
                if z is None:
                    break
                pz[py] = z
            else:
                for py, z in pz.items():
                    pole = Frame(b, *f.world(x, py), z, 0.0)
                    pole.cyl("fest_pole", "steel", 0.0, 0.0, -2.0, 558.0, 5.0)
                    pole.cyl("fest_pole_base", "black", 0.0, 0.0, -2.0, 30.0, 12.0)
                    pole.cyl("fest_pole_cap", "black", 0.0, 0.0, 556.0, 566.0, 7.5)
                string_span(b, f, x, yy - 390.0, pz[yy - 390.0] + 550.0, x, yy + 390.0, pz[yy + 390.0] + 550.0)
                bump("string light poles", 2)
    log(f"show lake built: basin {LAKE_W / 100:.0f}x{LAKE_D / 100:.0f} m, "
        f"{COUNT.get('fountain jets', 0)} jets, {COUNT.get('benches', 0)} benches, "
        f"{COUNT.get('cafe tables', 0)} bistro sets, {COUNT.get('palms', 0)} palms, "
        f"{COUNT.get('bars', 0)} bars, {COUNT.get('entry pylons', 0)} pylons; "
        f"hotel doors and drives untouched (site sits {abs(cx - -7330.0) / 100:.0f} m east of the Strip blocks)")
    return True


# ------------------------------------------------------------------ site search and run
CANDIDATES = [(1500.0, -48000.0), (1500.0, -56000.0), (1500.0, -61000.0)]


def candidate_ok(clear, cx, cy):
    """The first candidate whose whole site rectangle is clear of everything (group check), stands on
    ground varying by no more than OP.SLOPE_BUILD, and touches none of the hard exclusions."""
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
    if mx - mn > OP.SLOPE_BUILD:
        return None, f"ground varies {mx - mn:.0f} cm"
    base = mx + Z_STEP
    why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + 1700.0)
    if why is not None:
        return None, f"blocked by {why}"
    return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base}, None


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_real_meshes()          # likewise resolved up front; a missing mesh falls back to the built piece
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(OP.seed("par_fountain_show"))
    site = None
    for cx, cy in CANDIDATES:
        site, why = candidate_ok(clear, cx, cy)
        if site is not None:
            log(f"site: centre ({cx:.0f}, {cy:.0f}), ground {site['mn']:.0f}..{site['mx']:.0f}, base {site['base']:.0f}")
            break
        log(f"site candidate ({cx:.0f}, {cy:.0f}) refused: {why}; next")
        SKIPPED.append(f"candidate ({cx:.0f}, {cy:.0f}): {why}")
    if site is None:
        log("NO SITE: no candidate passed every check; nothing built")
        return
    b = Batch()
    f = Frame(b, site["cx"], site["cy"], 0.0, 0.0)
    if not build_site(b, clear, rng, f, site):
        log("build_site failed; nothing kept")
        return
    clear.claim(site["cx"] - SITE_HX, site["cx"] + SITE_HX, site["cy"] - SITE_HY, site["cy"] + SITE_HY,
                site["mn"] - PLINTH_BELOW, site["base"] + 1700.0)
    b.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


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
