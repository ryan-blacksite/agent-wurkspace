"""city_outskirts: residential blocks on the flat downtown growth pads (job 30 of the office swarm).

SWARM.md job 30, word for word:
"Residential blocks for the outskirts: 4-8 storey apartment buildings in white render and glass with balconies, a row or
two of modern townhouses, internal courtyards with trees, a small corner shop. Exteriors only (not enterable). **Where:**
the flat `growth` blocks (`D-N2`, and `D-S3` only if it isn't `needs_grading` in `city_grid_terrain.json`; `D-S2` is job
63's since Dec 12), the front two thirds (job 24 may take the back third). Keep the growth sign where it stands and 10 m
clear around it."

SWARM.md, the Dec 12 note the Status column points to ("build to the Dec 12 text"), word for word:
"**Claimed before the Dec 12 rewrite:** workers on 30, 35, 36 and 37 read the job text again before building. Job 30 skips
`D-S2` (job 63's)."

SWARM.md, city build-out (jobs 24-33), word for word: "The look for all of them: a modern Dubai-style downtown. Whites, light
and mid greys, glass, brushed and dark metal, dark greys and blacks. **No browns** (no wood, terracotta, tan or bronze-brown
on anything new). Real-looking, real proportions, nothing cartoonish."

Ryan (Dec 11): "It doesn't replace the good stuff we recently did, right? I want it to start building out empty areas."

What it builds (prefix resx_, folder City/Outskirts, new assets only in /Game/City/Outskirts):
- Additions only. At the start it destroys only its own resx_ actors. Removes: nothing.
- On each growth block it may use (city_plan.ZONE "growth", minus district_plan.CONF_CENTER_BLOCK, minus any block
  city_grid_terrain.json marks needs_grading), on the front (east, downtown-facing) two thirds only; the back (west)
  third stays free for job 24's garage, the same split job 63 uses on D-S2:
  - A 5-7 storey apartment block round a gated garden courtyard: white render with deep window reveals, dark metal
    mullions and transoms, precast sills, cantilevered balconies with glass balustrades and lit soffits, a dark granite
    plinth, two lit glass lobbies under canopies with the building's invented name, parapets with metal copings, and
    roof plant behind louvre screens, lift overruns and solar rows. The courtyard has lawns, paver paths, layered beds,
    benches, light bollards and real trees.
  - A row of five modern three-storey townhouses facing the street: integral garages with ribbed doors, front doors under
    lit canopies with house numbers, framed two-storey glazing with Juliet glass, roof terraces with a stair pavilion,
    planters and pergolas; front gardens with concrete driveways edged in granite kerbs, paver paths, clipped hedges,
    lawns, small trees, letterboxes, path lights and parked cars; rear gardens with patios, lawns and slatted fences.
  - A corner shop with an invented name: see-through glazing on both street faces, a lit interior with shelves, chillers
    and a counter, a flat metal canopy, a paved forecourt with a bench, a bike rack and planters.
  - Street trees and planting in the front zones between the apartment block and the streets, and a lit footpath
    between the townhouse gardens and the courtyard block.
- Windows are lit at random (warm, soft, behind blinds or dark), so the block reads lived-in at night.
- The pads are flat but every piece still follows the ground: ground pieces are solid from below the lowest ground
  sample up to their top, buildings stand on a granite plinth from the lowest sample, and a footprint that varies by
  more than outskirts_plan.SLOPE_BUILD (or has no ground) is skipped and logged.
- Every footprint is checked with city_clear.Clearance (and kept 10 m clear of any growth sign it finds) and claimed
  after. Real tree and car meshes come from street_traffic's assets (/Game/City/Traffic); ground materials reuse
  city_grid's world-aligned concrete, granite, pavers, soil and hedge. Everything else is instanced.

Run in the live editor (PC session only):
    py "Scripts/city_outskirts.py"
Log: city_outskirts.txt next to this script.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "resx_"
FOLDER = "City/Outskirts"
ASSETS = "/Game/City/Outskirts"
GRID = "/Game/City/Grid"
TRAF = "/Game/City/Traffic"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TERRAIN_JSON = os.path.join(HERE, "city_grid_terrain.json")   # written by city_grid.py next to itself
GRADING_Z = -3700.0        # city_grid.py's threshold: a block whose ground is above this needs grading
SIGN_KEEP = 1000.0         # 10 m clear round the growth sign
BACK_THIRD = 1.0 / 3.0     # the west third of each block is job 24's
GROUND_VAR = 40.0          # a ground piece (lawn, drive, path) only where its samples are within this (cm)

# ------------------------------------------------------------------ architecture (cm)
REC = 20.0                 # window reveal: wall bodies sit this far behind the facade line
PWE = 50.0                 # end pier width
PW = 40.0                  # pier width between bays
BAY = 300.0                # apartment bay pitch
GF_H = 420.0               # apartment ground storey
FH = 315.0                 # apartment upper storeys (3.15 m residential floor to floor)
PARAPET = 110.0
TH_W, TH_D = 760.0, 1100.0           # townhouse width and depth
TH_GF, TH_FH = 320.0, 300.0          # townhouse ground storey and the two upper storeys
SHOP_H = 450.0

# Block plan, in metres-times-100 from the front area's south-west corner (u east, v north); the same on every block.
APT = (300.0, 5100.0, 3200.0, 8300.0)         # the U-shaped apartment block's outer rectangle
COURT = (1600.0, 3800.0, 3200.0, 7000.0)      # its courtyard (open to the south through a gate)
GATE = (2550.0, 2850.0)
TH_ROW_U0 = 300.0                              # first townhouse's west party line
TH_N = 5
TH_FRONT_V = 650.0                             # townhouse front facade line
GARDEN_EDGE_V = 60.0                           # front garden boundary (the lot edge is v 0)
REAR_V = 2900.0                                # back fence line
SHOP = (4350.0, 5850.0, 350.0, 1650.0)
FOOTPATH = (2900.0, 3200.0)                    # lit path between the townhouse gardens and the courtyard block
AREA_U, AREA_V = 6000.0, 9000.0

NAMES = {"D-N2": ("LINDEN COURT", "LARCH LANE PANTRY"), "D-S3": ("ASHGROVE COURT", "WREN STREET GROCER")}
NAME_FALLBACK = ("ALDER COURT", "CORNER PANTRY")

L = []
placed = {}
TEXT_Q = []


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(k, n=1):
    placed[k] = placed.get(k, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


# ------------------------------------------------------------------ instancing
_sds = [None]
_mesh_cache = {}


def _mesh(m):
    if not isinstance(m, str):
        return m
    if m not in _mesh_cache:
        _mesh_cache[m] = unreal.load_asset(m)
    return _mesh_cache[m]


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    comp.set_static_mesh(_mesh(mesh))
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts the attach
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Instances queued by (part key, mesh, material): one actor per entry, labelled resx_<key> (a second material
    under the same key gets _2, _3 ...)."""

    def __init__(self):
        self.q = {}
        self.keep = []          # (x0, x1, y0, y1) keep-outs round growth signs: nothing lands inside them
        self.dropped = 0

    def add(self, key, mesh, mat, t, shadow=True):
        p = t.translation
        for k in self.keep:
            if k[0] <= p.x <= k[1] and k[2] <= p.y <= k[3]:
                self.dropped += 1
                return
        mp = mesh if isinstance(mesh, str) else mesh.get_path_name()
        k = (key, mp, mat.get_path_name() if mat is not None else "")
        e = self.q.get(k)
        if e is None:
            e = self.q[k] = [mesh, mat, [], shadow]
        e[2].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return                                   # never a zero-size piece
        self.add(key, CUBE, mat, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch), shadow)

    def rect(self, key, mat, x0, x1, y0, y1, z0, z1, shadow=True):
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, abs(x1 - x0), abs(y1 - y0),
                 abs(z1 - z0), 0.0, 0.0, shadow)

    def cyl(self, key, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.1:
            return
        self.add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        self.add(key, SPHERE, mat, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, key, mesh, mat, p0, p1, r):
        """A z-up, 100 cm tall, 50 cm radius mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-3:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(key, mesh, mat, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                       yaw, r / 50.0, r / 50.0, ln / 100.0, pitch))

    def flush(self):
        seen = {}
        n = 0
        for k in sorted(self.q):
            mesh, mat, ts, shadow = self.q[k]
            i = seen.get(k[0], 0) + 1
            seen[k[0]] = i
            ism_actor(k[0] if i == 1 else f"{k[0]}_{i}", mesh, mat, ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors" +
            (f"; left out {self.dropped} small pieces inside a growth sign's keep-out" if self.dropped else ""))
        self.q = {}
        return n


class Wall:
    """A facade line from (ax, ay) along the unit tangent (tx, ty), L long. The outward normal is the tangent's right
    hand (ty, -tx), so a footprint walked counter-clockwise has every normal pointing out. u runs along, n out."""

    def __init__(self, ax, ay, bx, by):
        self.ax, self.ay = ax, ay
        self.L = math.hypot(bx - ax, by - ay)
        self.tx, self.ty = (bx - ax) / self.L, (by - ay) / self.L
        self.nx, self.ny = self.ty, -self.tx
        self.yaw = math.degrees(math.atan2(self.ty, self.tx))
        self.nyaw = math.degrees(math.atan2(self.ny, self.nx))

    def pt(self, u, n):
        return self.ax + self.tx * u + self.nx * n, self.ay + self.ty * u + self.ny * n

    def box(self, B, key, mat, u0, u1, n0, n1, z0, z1, shadow=True):
        x, y = self.pt((u0 + u1) / 2.0, (n0 + n1) / 2.0)
        B.box(key, mat, x, y, (z0 + z1) / 2.0, abs(u1 - u0), abs(n1 - n0), abs(z1 - z0), self.yaw, 0.0, shadow)


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path)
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


def glass_mat(name, rgb, lo, hi):
    """See-through glazing (city_shops' recipe): two-sided translucent, clearer face-on, more opaque at grazing angles."""
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) or tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("used_with_instanced_static_meshes", True),
                      ("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {name}: {prop} not set ({e})")
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((0.02, MP.MP_ROUGHNESS, 200), (0.30, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -450, y)
        k.set_editor_property("r", val)
        mel.connect_material_property(k, "", prop)
    mel.recompile_material(m)
    return m


def surface_mic(name, kind, tile, tint, rough_lo, rough_hi, macro, nstr, fallback):
    """A world-aligned instance of city_grid's M_Grid_Surface (micro texture x macro variation, so nothing visibly
    repeats on a big wall), with its own tile, tint and roughness. Falls back to a flat material if the grid assets
    aren't in the project."""
    parent = unreal.load_asset(f"{GRID}/M_Grid_Surface")
    tex = {"Micro": unreal.load_asset(f"{GRID}/T_Grid_{kind}"), "Normal": unreal.load_asset(f"{GRID}/T_Grid_{kind}_N"),
           "Macro": unreal.load_asset(f"{GRID}/T_Grid_Macro")}
    if parent is None or any(v is None for v in tex.values()):
        log(f"  {name}: city_grid surface assets missing; flat fallback")
        return make_mat("M_Resx_" + name[len("MI_Resx_"):], *fallback)
    mi = unreal.load_asset(f"{ASSETS}/{name}") or tools.create_asset(name, ASSETS, unreal.MaterialInstanceConstant,
                                                                    unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    for k, v in {"TileU": tile, "TileV": tile, "RoughLo": rough_lo, "RoughHi": rough_hi, "MacroStrength": macro,
                 "NormalStrength": nstr}.items():
        mel.set_material_instance_scalar_parameter_value(mi, k, float(v))
    mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(tint[0], tint[1], tint[2], 1.0))
    for k, v in tex.items():
        mel.set_material_instance_texture_parameter_value(mi, k, v)
    mel.update_material_instance(mi)
    return mi


def reuse(path, fallback_name, rgb, rough, metal=0.0):
    m = unreal.load_asset(path)
    if m is None:
        log(f"  {path} not found; flat fallback {fallback_name}")
        return make_mat(fallback_name, rgb, rough, metal)
    return m


def build_materials():
    M = {
        # facades: world-aligned render (fine concrete grain, faint macro variation), white and pale grey
        "render": surface_mic("MI_Resx_RenderWhite", "Concrete", 240.0, (1.62, 1.62, 1.58), 0.72, 0.86, 0.07, 0.30,
                              ((0.80, 0.80, 0.78), 0.8)),
        "render_grey": surface_mic("MI_Resx_RenderGrey", "Concrete", 240.0, (1.18, 1.19, 1.20), 0.70, 0.84, 0.08,
                                   0.30, ((0.56, 0.57, 0.58), 0.8)),
        "precast": surface_mic("MI_Resx_Precast", "Granite", 120.0, (1.45, 1.45, 1.45), 0.42, 0.60, 0.05, 0.35,
                               ((0.74, 0.74, 0.73), 0.55)),
        "lawn": surface_mic("MI_Resx_Lawn", "Leaf", 22.0, (0.82, 0.98, 0.72), 0.80, 0.95, 0.35, 0.8,
                            ((0.09, 0.20, 0.07), 0.9)),
        # city_grid's own ground materials (world aligned): reused, not copied
        "granite_dark": reuse(f"{GRID}/MI_Grid_BaseCourse", "M_Resx_GraniteDark", (0.10, 0.10, 0.11), 0.4),
        "kerb": reuse(f"{GRID}/MI_Grid_Granite", "M_Resx_Kerb", (0.55, 0.55, 0.56), 0.5),
        "walk_x": reuse(f"{GRID}/MI_Grid_WalkX", "M_Resx_WalkX", (0.60, 0.60, 0.59), 0.75),
        "walk_y": reuse(f"{GRID}/MI_Grid_WalkY", "M_Resx_WalkY", (0.60, 0.60, 0.59), 0.75),
        "pavers": reuse(f"{GRID}/MI_Grid_Pavers", "M_Resx_Pavers", (0.50, 0.50, 0.50), 0.7),
        "soil": reuse(f"{GRID}/MI_Grid_Soil", "M_Resx_Soil", (0.03, 0.03, 0.032), 0.95),
        "hedge": reuse(f"{GRID}/MI_Grid_Shrub", "M_Resx_Hedge", (0.05, 0.14, 0.05), 0.75),
        # glass and metal
        "glass": make_mat("M_Resx_Glass", (0.035, 0.050, 0.056), 0.04, 0.70),
        "glass_clear": glass_mat("M_Resx_GlassClear", (0.045, 0.060, 0.065), 0.20, 0.85),
        "glass_bal": glass_mat("M_Resx_GlassBalustrade", (0.10, 0.14, 0.14), 0.12, 0.70),
        "metal_dark": make_mat("M_Resx_MetalDark", (0.035, 0.037, 0.040), 0.35, 0.90),
        "metal_light": make_mat("M_Resx_MetalLight", (0.62, 0.63, 0.65), 0.30, 1.00),
        "black": make_mat("M_Resx_Black", (0.014, 0.014, 0.016), 0.45, 0.20),
        "garage": make_mat("M_Resx_GarageDoor", (0.10, 0.105, 0.11), 0.42, 0.65),
        "membrane": make_mat("M_Resx_RoofMembrane", (0.15, 0.155, 0.16), 0.92, 0.0),
        "pv": make_mat("M_Resx_Solar", (0.018, 0.026, 0.045), 0.12, 0.55),
        "awning": make_mat("M_Resx_Canopy", (0.055, 0.058, 0.062), 0.55, 0.70),
        "white_int": make_mat("M_Resx_InteriorWhite", (0.82, 0.82, 0.80), 0.55, 0.0),
        "leaf_dark": make_mat("M_Resx_LeafDark", (0.035, 0.085, 0.035), 0.78, 0.0),
        "leaf_silver": make_mat("M_Resx_LeafSilver", (0.17, 0.21, 0.17), 0.80, 0.0),
        "flower_white": make_mat("M_Resx_FlowerWhite", (0.80, 0.80, 0.78), 0.70, 0.0),
        "produce_g": make_mat("M_Resx_ProduceGreen", (0.12, 0.32, 0.06), 0.6, 0.0),
        "produce_r": make_mat("M_Resx_ProduceRed", (0.55, 0.05, 0.04), 0.5, 0.0),
        "produce_y": make_mat("M_Resx_ProduceYellow", (0.75, 0.62, 0.08), 0.5, 0.0),
        # light: lit windows, blinds, lobbies, downlights, bollard lenses, chillers
        "lit_warm": make_mat("M_Resx_LitWarm", (1.00, 0.80, 0.56), 0.6, 0.0, emit=3.4),
        "lit_soft": make_mat("M_Resx_LitSoft", (0.95, 0.83, 0.64), 0.6, 0.0, emit=1.3),
        "blind": make_mat("M_Resx_Blind", (0.80, 0.79, 0.76), 0.90, 0.0),
        "blind_lit": make_mat("M_Resx_BlindLit", (0.92, 0.84, 0.70), 0.90, 0.0, emit=1.1),
        "lobby": make_mat("M_Resx_Lobby", (1.00, 0.91, 0.76), 0.5, 0.0, emit=4.5),
        "downlight": make_mat("M_Resx_Downlight", (1.00, 0.93, 0.82), 0.5, 0.0, emit=12.0),
        "lens": make_mat("M_Resx_Lens", (1.00, 0.90, 0.72), 0.4, 0.0, emit=7.0),
        "chiller": make_mat("M_Resx_Chiller", (0.86, 0.92, 1.00), 0.4, 0.0, emit=3.0),
    }
    return M


def pick_glass(rng, lit=0.30, soft=0.12):
    r = rng.random()
    return "lit_warm" if r < lit else ("lit_soft" if r < lit + soft else "glass")


# ------------------------------------------------------------------ real trees and cars (street_traffic's meshes)
RHO_T, RHO_L = 0.80, 0.62        # taper ratios baked into SM_Traf_Trunk and SM_Traf_Limb
SP_STREET = dict(crown=0.36, rz=0.28, fork=250.0, scaf=(4, 5), n=90)
SP_COLUMN = dict(crown=0.22, rz=0.34, fork=230.0, scaf=(4, 5), n=78)
SP_COURT = dict(crown=0.33, rz=0.32, fork=210.0, scaf=(3, 5), n=72)
SP_SMALL = dict(crown=0.38, rz=0.36, fork=125.0, scaf=(3, 4), n=44)


def tree_kit():
    names = {"flare": "Flare", "trunk": "Trunk", "limb": "Limb", "leafA": "LeafA", "leafB": "LeafB"}
    k = {key: unreal.load_asset(f"{TRAF}/SM_Traf_{n}") for key, n in names.items()}
    k["bark"] = unreal.load_asset(f"{TRAF}/MI_Traf_BarkDark")
    for s in ("s0", "s1", "s2", "s3"):
        k["leaf_" + s] = unreal.load_asset(f"{TRAF}/MI_Traf_Leaf_{s}")
    missing = sorted(key for key, v in k.items() if v is None)
    if missing:
        log(f"street_traffic tree assets missing ({', '.join(missing)}): simple trees instead")
        return None
    return k


def _add3(p, v, k=1.0):
    return (p[0] + v[0] * k, p[1] + v[1] * k, p[2] + v[2] * k)


def _lerp3(p, q, t):
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)


def _chain(B, key, mesh, mat, pts, r0, rho):
    r = r0
    for i in range(len(pts) - 1):
        B.seg(key, mesh, mat, pts[i], _lerp3(pts[i], pts[i + 1], 1.03), r)    # 3 % past the end: closed joints
        r *= rho


def tree(B, K, M, rng, x, y, g, H, sp):
    """A real tree with its foot at (x, y, g): root flare, leaning trunk, scaffold limbs with sub-limbs and twigs,
    and leaf clusters through the crown (street_traffic's build_tree_core, trimmed). Returns the crown radius."""
    R = H * sp["crown"] * rng.uniform(0.92, 1.08)
    if K is None:                                   # fallback: engine shapes, still layered, never a single ball
        B.cyl("tree_trunk_simple", M["metal_dark"], x, y, g - 5.0, g + H * 0.6, max(6.0, H * 0.018))
        for i in range(9):
            a = rng.uniform(0.0, 2.0 * math.pi)
            d = rng.uniform(0.0, R * 0.6)
            B.ell("tree_crown_simple", M["leaf_dark"], x + math.cos(a) * d, y + math.sin(a) * d,
                  g + H * rng.uniform(0.62, 0.9), R * 0.45, R * 0.45, R * 0.35)
        return R
    Rz = H * sp["rz"]
    zc = g + H - Rz
    az = rng.uniform(0.0, 2.0 * math.pi)
    fork_h = sp["fork"] * rng.uniform(0.92, 1.15)
    lean = fork_h * math.tan(math.radians(rng.uniform(0.8, 3.0)))
    F = (x + math.cos(az) * lean, y + math.sin(az) * lean, g + fork_h)
    cx, cy = F[0], F[1]
    rb = max(4.0, H * 0.0215 * rng.uniform(0.86, 1.14))
    bark = K["bark"]
    B.seg("tree_flare", K["flare"], bark, (x, y, g - 10.0), (x, y, g + 60.0), rb * 0.98)
    mid = (x + (F[0] - x) * 0.5, y + (F[1] - y) * 0.5, g + fork_h * 0.5)
    _chain(B, "tree_trunk", K["trunk"], bark, [(x, y, g + 55.0), mid, F], rb, RHO_T)
    r_fork = rb * RHO_T ** 2
    clusters = []

    def clamp_in(p):
        q = ((p[0] - cx) / R, (p[1] - cy) / R, (p[2] - zc) / Rz)
        d = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2])
        if d <= 0.95:
            return p
        f = 0.95 / d
        return (cx + q[0] * f * R, cy + q[1] * f * R, zc + q[2] * f * Rz)

    ns = rng.randint(*sp["scaf"])
    a0 = rng.uniform(0.0, 2.0 * math.pi)
    for i in range(ns):
        a = a0 + 2.0 * math.pi * i / ns + rng.uniform(-0.4, 0.4)
        h = rng.uniform(0.55, 0.9)
        tz = zc + Rz * rng.uniform(0.0, 0.85) * math.sqrt(max(0.05, 1.0 - h * h))
        tip = (cx + math.cos(a) * R * h, cy + math.sin(a) * R * h, tz)
        ln = math.sqrt((tip[0] - F[0]) ** 2 + (tip[1] - F[1]) ** 2 + (tip[2] - F[2]) ** 2)
        p1 = _add3(_lerp3(F, tip, 0.38), (rng.uniform(-1, 1) * ln * 0.07, rng.uniform(-1, 1) * ln * 0.07, ln * 0.06))
        p2 = _add3(_lerp3(F, tip, 0.72), (rng.uniform(-1, 1) * ln * 0.06, rng.uniform(-1, 1) * ln * 0.06, ln * 0.02))
        pts = [F, p1, p2, tip]
        rs = max(r_fork * rng.uniform(0.62, 0.78), 3.0)
        _chain(B, "tree_limb", K["limb"], bark, pts, rs, RHO_L)
        clusters.append((tip[0], tip[1], tip[2] + 10.0, rng.uniform(1.0, 1.3)))
        for _s in range(rng.randint(2, 3)):
            t = rng.uniform(0.45, 0.85)
            si = min(2, int(t * 3.0))
            st = _lerp3(pts[si], pts[si + 1], t * 3.0 - si)
            out = (st[0] - cx, st[1] - cy)
            ol = math.hypot(out[0], out[1]) or 1.0
            rd = (rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) * 0.7)
            rl = math.sqrt(rd[0] ** 2 + rd[1] ** 2 + rd[2] ** 2) or 1.0
            ln2 = rng.uniform(0.22, 0.4) * R
            d = (out[0] / ol * 0.6 + rd[0] / rl * 0.8, out[1] / ol * 0.6 + rd[1] / rl * 0.8, rd[2] / rl * 0.8 + 0.1)
            dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2) or 1.0
            end = clamp_in(_add3(st, d, ln2 / dl))
            rr = max(rs * (RHO_L ** (si + 1)) * 0.6, 2.4)
            _chain(B, "tree_limb", K["limb"], bark, [st, end], rr, RHO_L)
            clusters.append((end[0], end[1], end[2] + 8.0, rng.uniform(0.85, 1.2)))
    guard = 0
    while len(clusters) < sp["n"] and guard < 4000:
        guard += 1
        d = (rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))
        dl = math.sqrt(d[0] ** 2 + d[1] ** 2 + d[2] ** 2)
        if dl < 1e-3:
            continue
        rf = rng.uniform(0.62, 1.0) ** 0.35
        p = (cx + d[0] / dl * R * rf, cy + d[1] / dl * R * rf, zc + d[2] / dl * Rz * rf)
        if p[2] < zc - Rz * 0.55 and rng.random() < 0.8:
            continue
        clusters.append((p[0], p[1], p[2], rng.uniform(1.0, 1.5)))
    sz = math.sqrt(H / 900.0)
    lk = rng.choice(("s0", "s1", "s2", "s3"))
    for (px, py, pz, s) in clusters:
        s *= sz
        tag = "A" if rng.random() < 0.5 else "B"
        B.add(f"tree_leaf_{lk}_{tag}", K["leaf" + tag], K["leaf_" + lk],
              xform(px, py, pz, rng.uniform(0.0, 360.0), s, s * rng.uniform(0.9, 1.1), s * rng.uniform(0.62, 0.86),
                    pitch=rng.uniform(-22.0, 22.0), roll=rng.uniform(-22.0, 22.0)))
    count("tree")
    return R


CAR = {   # street_traffic.KINDS (the standard cars): length, half body width, half wheelbase, tyre width, wheel radius
    "sedan": dict(len=430.0, bw=90.0, ax=130.0, tw=24.0, wr=33.0, head=(213.0, 62.0, 8.0), tail=(-214.5, 64.0, 8.0),
                  hy=42.0, lw=30.0, plate=(45.0, 48.0)),
    "hatch": dict(len=392.0, bw=88.0, ax=122.0, tw=22.0, wr=31.0, head=(194.0, 62.0, 8.0), tail=(-195.0, 64.0, 10.0),
                  hy=40.0, lw=28.0, plate=(44.0, 46.0)),
    "suv": dict(len=430.0, bw=90.0, ax=130.0, tw=24.0, wr=36.0, head=(213.5, 72.0, 9.0), tail=(-214.5, 76.0, 12.0),
                hy=42.0, lw=30.0, plate=(50.0, 54.0)),
}
PAINTS = ("white", "silver", "graphite", "black", "grey", "perla")


def car_kit():
    k = {}
    for kind in CAR:
        for part, nm in (("body", "Body"), ("glass", "Glass"), ("trim", "Trim")):
            k[f"{part}_{kind}"] = unreal.load_asset(f"{TRAF}/SM_Traf_{nm}_{kind}")
    k["tyre"] = unreal.load_asset(f"{TRAF}/SM_Traf_Tyre_std")
    k["rim"] = unreal.load_asset(f"{TRAF}/SM_Traf_Rim_std")
    for p in PAINTS:
        k["paint_" + p] = unreal.load_asset(f"{TRAF}/M_Traf_Paint_{p}")
    for m in ("Glass", "Trim", "Tyre", "Rim_std", "Head", "Tail", "Plate"):
        k["m_" + m.lower()] = unreal.load_asset(f"{TRAF}/M_Traf_{m}")
    missing = sorted(key for key, v in k.items() if v is None)
    if missing:
        log(f"street_traffic car assets missing ({', '.join(missing)}): no parked cars")
        return None
    return k


def parked_car(B, CK, rng, x, y, g, yaw):
    """One parked car, nose along yaw, wheels on z g (street_traffic's car parts, no badges)."""
    kind = rng.choice(("sedan", "hatch", "suv", "suv"))
    k = CAR[kind]
    paint = CK["paint_" + rng.choice(PAINTS)]
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def T(lx, ly, lz, sx=1.0, sy=1.0, sz=1.0):
        return xform(x + c * lx - s * ly, y + s * lx + c * ly, g + lz, yaw, sx, sy, sz)

    B.add("car_body_" + kind, CK["body_" + kind], paint, T(0.0, 0.0, 0.0))
    B.add("car_glass_" + kind, CK["glass_" + kind], CK["m_glass"], T(0.0, 0.0, 0.0))
    B.add("car_trim_" + kind, CK["trim_" + kind], CK["m_trim"], T(0.0, 0.0, 0.0))
    wr, tw = k["wr"], k["tw"]
    for sd in (-1.0, 1.0):
        ly = sd * (k["bw"] + 1.0 - tw / 2.0)
        for lx in (-k["ax"], k["ax"]):
            B.add("car_tyre", CK["tyre"], CK["m_tyre"], T(lx, ly, wr, 2 * wr / 100.0, tw / 100.0, 2 * wr / 100.0))
            B.add("car_rim", CK["rim"], CK["m_rim_std"], T(lx, ly, wr, 2 * wr / 100.0, tw / 100.0, 2 * wr / 100.0))
    hx, hz, hh = k["head"]
    tx, tz, th = k["tail"]
    for ly in (-k["hy"], k["hy"]):
        B.add("car_head", CUBE, CK["m_head"], T(hx, ly, hz, 0.06, k["lw"] / 100.0, hh / 100.0), False)
        B.add("car_tail", CUBE, CK["m_tail"], T(tx, ly, tz, 0.04, k["lw"] / 100.0, th / 100.0), False)
    zf, zr = k["plate"]
    half = k["len"] / 2.0
    B.add("car_plate", CUBE, CK["m_plate"], T(half + 0.6, 0.0, zf, 0.012, 0.52, 0.11), False)
    B.add("car_plate", CUBE, CK["m_plate"], T(-half - 0.6, 0.0, zr, 0.012, 0.52, 0.11), False)
    count("car")


# ------------------------------------------------------------------ text
def text(label, s, x, y, z, yaw, size, rgb=(244, 236, 220)):
    TEXT_Q.append((label, s, x, y, z, yaw, size, rgb))


def flush_texts():
    n = 0
    for label, s, x, y, z, yaw, size, rgb in TEXT_Q:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        for prop, val in (("text", s), ("world_size", float(size)),
                          ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                          ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                          ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
            try:
                c.set_editor_property(prop, val)
            except Exception:  # noqa: BLE001
                if prop == "text":
                    try:
                        c.set_text(s)
                    except Exception:  # noqa: BLE001
                        pass
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        n += 1
    log(f"spawned {n} text actors")


# ------------------------------------------------------------------ ground and clearance
class Site:
    """One growth block's front two thirds: the clearance check, the growth-sign keep-out, ground sampling."""

    def __init__(self, name, clear, signs):
        self.name = name
        x0, x1, y0, y1 = CP.block(name)
        self.x0 = x0 + (x1 - x0) * BACK_THIRD           # front area west edge (the back third is job 24's)
        self.x1, self.y0, self.y1 = x1, y0, y1
        self.clear = clear
        self.keep = [(b[0] - SIGN_KEEP, b[1] + SIGN_KEEP, b[2] - SIGN_KEEP, b[3] + SIGN_KEEP, lab) for b, lab in signs]

    def w(self, u, v):
        return self.x0 + u, self.y0 + v

    def kept(self, x0, x1, y0, y1):
        for k in self.keep:
            if x0 < k[1] and k[0] < x1 and y0 < k[3] and k[2] < y1:
                return k[4]
        return None

    def fits(self, x0, x1, y0, y1, z0, z1, what, margin=50.0):
        k = self.kept(x0, x1, y0, y1)
        if k:
            log(f"skip {what}: inside the 10 m keep-out round the growth sign {k}")
            self.clear.skipped += 1
            return False
        return self.clear.is_clear(x0, x1, y0, y1, z0, z1, margin=margin, what=f"{self.name} {what}")

    def samples(self, x0, x1, y0, y1, n=5):
        hs = []
        for i in range(n):
            for j in range(n):
                z = self.clear.ground(x0 + (x1 - x0) * i / (n - 1.0), y0 + (y1 - y0) * j / (n - 1.0))
                if z is None:
                    return None
                hs.append(z)
        return min(hs), max(hs)

    def ground_free(self, x0, x1, y0, y1, zlo, zhi, what):
        """Clearance for a piece on the ground: the volume from 3 m under the lowest ground sample to its own height
        over the highest, margin 0. Reaching down means a "ground" that is really a roof or a deck (whose box hangs
        below it) blocks, and so does anything standing on the spot. Pieces butt my own buildings' claims edge to
        edge (touching boxes don't overlap)."""
        return self.fits(x0, x1, y0, y1, zlo - 300.0, zhi, what, margin=0.0)

    def spot(self, x0, x1, y0, y1, h, what):
        """Ground z for a small piece of furniture (bench, bollard, letterbox, wall) h cm tall, or None when there is
        no ground or the spot isn't clear (logged)."""
        g = self.clear.ground((x0 + x1) / 2.0, (y0 + y1) / 2.0)
        if g is None:
            log(f"skip {self.name} {what}: no ground")
            return None
        return g if self.ground_free(x0, x1, y0, y1, g, g + h, what) else None

    def gpiece(self, B, key, mat, x0, x1, y0, y1, top, what):
        """A ground piece (lawn, path, drive, bed): solid from 20 cm under its lowest sample to `top` cm over its
        highest, so it never floats. Checked against Clearance (ground_free, 1.5 m of headroom) before it is queued.
        Returns its top z, or None (skipped: no ground, too uneven or not clear, logged)."""
        k = self.kept(x0, x1, y0, y1)
        if k:
            log(f"skip {self.name} {what}: inside the 10 m keep-out round the growth sign {k}")
            return None
        hs = self.samples(x0, x1, y0, y1, 3)
        if hs is None:
            log(f"skip {self.name} {what}: no ground")
            return None
        if hs[1] - hs[0] > GROUND_VAR:
            log(f"skip {self.name} {what}: ground varies {hs[1] - hs[0]:.0f} cm")
            return None
        if not self.ground_free(x0, x1, y0, y1, hs[0], hs[1] + 150.0, what):
            return None
        zt = hs[1] + top
        B.rect(key, mat, x0, x1, y0, y1, hs[0] - 20.0, zt)
        return zt


def find_signs(name):
    """The growth sign(s) on a block: any actor in the block whose label says growth, or sign together with plot,
    available, coming or lot. Returns [((x0, x1, y0, y1), label)]."""
    bx0, bx1, by0, by1 = CP.block(name)
    out = []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P):
            continue
        t = lab.lower()
        if not ("growth" in t or ("sign" in t and any(w in t for w in ("plot", "avail", "coming", "lot", "grow")))):
            continue
        try:
            o, e = a.get_actor_bounds(False)[:2]
        except Exception:  # noqa: BLE001
            continue
        if e.x > 4000.0 or e.y > 4000.0:
            continue                                         # a pad or a folder-sized thing, not a sign
        if bx0 <= o.x <= bx1 and by0 <= o.y <= by1:
            out.append(((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y), lab))
    return out


def needs_grading(name, clear):
    """city_grid's verdict from city_grid_terrain.json; if the file isn't there, measure the block the same way
    (9 points, highest ground above GRADING_Z)."""
    try:
        with open(TERRAIN_JSON, encoding="utf-8") as f:
            data = json.load(f)
        b = data.get("blocks", {}).get(name)
        if b is not None:
            return bool(b.get("needs_grading")), "city_grid_terrain.json"
    except Exception as e:  # noqa: BLE001
        log(f"{TERRAIN_JSON} not read ({e}); measuring {name} here")
    x0, x1, y0, y1 = CP.block(name)
    xm, ym = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    zs = [clear.ground(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (xm, ym), (xm, y0), (xm, y1),
                                          (x0, ym), (x1, ym))]
    got = [z for z in zs if z is not None]
    if not got:
        return True, "own traces (no ground at all)"
    return max(got) > GRADING_Z, f"own traces (highest ground {max(got):.0f})"


# ------------------------------------------------------------------ openings
def window(B, M, rng, w, u0, u1, z_sill, z_head, kind="win", lit=0.30, sill=True):
    """One opening between u0..u1 behind a REC reveal: glass (lit at random, sometimes a blind drawn part way),
    dark metal mullion and transom, and (sill=True, a window above floor level) a precast sill proud of the facade."""
    n_glass = (-REC, -REC + 4.0)
    n_frame = (-REC + 4.0, -REC + 9.0)
    wd = u1 - u0
    if kind == "garage":
        w.box(B, "garage_door", M["garage"], u0, u1, -REC, -REC + 4.0, z_sill, z_head)
        z = z_sill + 46.0
        while z < z_head - 20.0:
            w.box(B, "garage_rib", M["metal_dark"], u0 + 2.0, u1 - 2.0, -REC + 4.0, -REC + 5.0, z - 1.0, z + 1.0, False)
            z += 46.0
        return
    if kind == "door":
        w.box(B, "door_leaf", M["black"], u0, u1, -REC, -REC + 5.0, z_sill, z_head)
        w.box(B, "door_vision", M[pick_glass(rng, 0.55, 0.25)], u0 + 14.0, u0 + 26.0, -REC + 5.0, -REC + 5.6,
              z_sill + 40.0, z_head - 30.0, False)
        w.box(B, "door_handle", M["metal_light"], u1 - 16.0, u1 - 12.0, -REC + 5.0, -REC + 10.0, z_sill + 70.0,
              z_sill + 170.0, False)
        return
    g = pick_glass(rng, lit, 0.12)
    if kind == "lobby":
        g = "lobby"
    if kind in ("win", "slide") and rng.random() < 0.22:
        zb = z_head - (z_head - z_sill - 1.0) * rng.uniform(0.25, 0.55)
        w.box(B, "win_glass", M[g], u0, u1, *n_glass, z_sill + 1.0, zb)
        w.box(B, "win_blind", M["blind_lit" if g != "glass" else "blind"], u0, u1, *n_glass, zb, z_head)
    else:
        w.box(B, "win_glass", M[g], u0, u1, *n_glass, z_sill + 1.0, z_head)
    if kind == "slide" or kind == "lobby":
        n = max(1, int(round(wd / 220.0)))
        for i in range(1, n):
            um = u0 + wd * i / n
            w.box(B, "mullion", M["metal_dark"], um - 3.0, um + 3.0, *n_frame, z_sill + 1.0, z_head)
    elif wd > 170.0:
        um = (u0 + u1) / 2.0
        w.box(B, "mullion", M["metal_dark"], um - 3.0, um + 3.0, *n_frame, z_sill + 1.0, z_head)
    if kind == "win" and z_head - z_sill > 140.0:
        zt = z_head - 46.0
        w.box(B, "transom", M["metal_dark"], u0, u1, *n_frame, zt - 3.0, zt + 3.0)
    if kind == "win" and sill:
        w.box(B, "sill", M["precast"], u0 - 4.0, u1 + 4.0, -REC + 4.0, 5.0, z_sill - 5.0, z_sill + 1.0)
    count("window")


def storey(B, M, rng, w, mat, zf, h, u0, u1, opens, lit=0.30):
    """One storey of wall between u0..u1: render infill (n -REC..0) round the openings.
    opens: (a0, a1, sill, head, kind) with sill and head relative to zf."""
    cur = u0
    for (a0, a1, s, t, kind) in sorted(opens):
        if a0 > cur:
            w.box(B, "wall", mat, cur, a0, -REC, 0.0, zf, zf + h)
        if s > 0.0:
            w.box(B, "wall", mat, a0, a1, -REC, 0.0, zf, zf + s)
        if t < h:
            w.box(B, "wall", mat, a0, a1, -REC, 0.0, zf + t, zf + h)
        window(B, M, rng, w, a0, a1, zf + s, zf + t, kind, lit, s > 0.0)
        cur = a1
    if cur < u1:
        w.box(B, "wall", mat, cur, u1, -REC, 0.0, zf, zf + h)


# ------------------------------------------------------------------ the apartment block
def apt_face(B, M, rng, w, ends, z0, gfn, floors, bal, lobby, name):
    """One facade of the courtyard block: piers between bays (full height), spandrels, windows or balcony doors,
    a dark granite base band, a top band to the parapet with a metal coping, and optional balconies and a lit lobby
    with a canopy. ends: ("convex"|"concave", same) at the start and end; at a convex corner the face that ends
    there covers the corner, the face that starts there begins REC in."""
    Lw = w.L
    s_cv, e_cv = ends[0] == "convex", ends[1] == "convex"
    us = REC if s_cv else 0.0
    ztop = z0 + GF_H + (floors - 1) * FH
    zpar = ztop + PARAPET
    zhead_top = ztop - 50.0

    def span(proud):
        return (REC if s_cv else proud), Lw + (proud if e_cv else 0.0)

    nb = max(1, int(round((Lw - 2 * PWE + PW) / BAY)))
    bw = (Lw - 2 * PWE - (nb - 1) * PW) / nb
    while nb > 1 and bw < 140.0:
        nb -= 1
        bw = (Lw - 2 * PWE - (nb - 1) * PW) / nb
    bays = [(PWE + i * (bw + PW), PWE + i * (bw + PW) + bw) for i in range(nb)]
    # piers up to the top band
    w.box(B, "apt_pier", M["render"], us, PWE, -REC, 0.0, z0, zhead_top)
    w.box(B, "apt_pier", M["render"], Lw - PWE, Lw, -REC, 0.0, z0, zhead_top)
    for i in range(nb - 1):
        w.box(B, "apt_pier", M["render"], bays[i][1], bays[i + 1][0], -REC, 0.0, z0, zhead_top)
    # top band to the parapet, coping
    w.box(B, "apt_band", M["render"], us, Lw, -REC, 0.0, zhead_top, zpar)
    c0, c1 = span(4.0)
    w.box(B, "apt_coping", M["metal_light"], c0, c1, -REC, 4.0, zpar, zpar + 6.0)
    # granite base band, broken at the lobby
    b0, b1 = span(3.0)
    segs = [(b0, b1)]
    if lobby:
        la, lb = bays[lobby[0]][0] - PW / 2.0, bays[lobby[1]][1] + PW / 2.0
        segs = [(b0, la), (lb, b1)]
    for a, b in segs:
        if b - a > 1.0:
            w.box(B, "apt_base", M["granite_dark"], a, b, -REC, 3.0, z0, z0 + 55.0)
    gh_head = z0 + GF_H - 50.0
    for k in range(floors):
        zf = z0 if k == 0 else z0 + GF_H + (k - 1) * FH
        for i, (u0, u1) in enumerate(bays):
            if k == 0:
                if lobby and lobby[0] <= i <= lobby[1]:
                    window(B, M, rng, w, u0, u1, z0, gh_head, "lobby")
                    continue
                sill = z0 + 95.0
                w.box(B, "apt_spandrel", M["render"], u0, u1, -REC, 0.0, z0, sill)
                window(B, M, rng, w, u0, u1, sill, gh_head, "win")
                continue
            door = bal and i % bal == 1 and not (k == 1 and lobby and lobby[0] - 1 <= i <= lobby[1] + 1)
            prev_head = gh_head if k == 1 else zf - 50.0
            sill = zf + (12.0 if door else 88.0)
            head = zf + FH - 50.0
            w.box(B, "apt_spandrel", M["render"], u0, u1, -REC, 0.0, prev_head, sill)
            window(B, M, rng, w, u0, u1, sill, head, "slide" if door else "win", 0.32)
            if door:
                balcony(B, M, w, u0, u1, zf)
        # the head band over the top floor's windows is the top band
    if lobby:
        lu0, lu1 = bays[lobby[0]][0], bays[lobby[1]][1]
        lobby_front(B, M, w, lu0, lu1, z0, gfn, name)
    return ztop


def balcony(B, M, w, u0, u1, zf):
    a, b = u0 - 15.0, u1 + 15.0
    w.box(B, "bal_slab", M["precast"], a, b, 0.0, 150.0, zf - 16.0, zf + 4.0)
    w.box(B, "bal_glass", M["glass_bal"], a + 3.0, b - 3.0, 146.0, 149.0, zf + 4.0, zf + 106.0)
    for e0, e1 in ((a, a + 3.0), (b - 3.0, b)):
        w.box(B, "bal_glass", M["glass_bal"], e0, e1, 0.0, 146.0, zf + 4.0, zf + 106.0)
        w.box(B, "bal_rail", M["metal_light"], e0 - 1.0, e1 + 1.0, 0.0, 151.0, zf + 106.0, zf + 110.0)
    w.box(B, "bal_rail", M["metal_light"], a + 2.0, b - 2.0, 145.0, 151.0, zf + 106.0, zf + 110.0)
    w.box(B, "bal_soffit_light", M["downlight"], a + 20.0, b - 20.0, 128.0, 138.0, zf - 17.0, zf - 16.0, False)
    count("balcony")


def lobby_front(B, M, w, u0, u1, z0, gfn, name):
    """Door frame, canopy with downlights on two slim posts, the building's name on the fascia and a number plaque."""
    um = (u0 + u1) / 2.0
    zh = z0 + GF_H - 50.0
    for a in (um - 92.0, um - 2.0, um + 88.0):
        w.box(B, "lobby_doorframe", M["metal_dark"], a, a + 4.0, -REC + 4.0, -REC + 10.0, z0, z0 + 250.0)
    w.box(B, "lobby_doorframe", M["metal_dark"], um - 92.0, um + 92.0, -REC + 4.0, -REC + 10.0, z0 + 250.0, z0 + 256.0)
    for a in (um - 40.0, um + 36.0):
        w.box(B, "door_handle", M["metal_light"], a, a + 4.0, -REC + 10.0, -REC + 16.0, z0 + 80.0, z0 + 190.0, False)
    ca, cb = u0 - 60.0, u1 + 60.0
    zc0, zc1 = zh + 8.0, zh + 30.0
    w.box(B, "lobby_canopy", M["awning"], ca, cb, 0.0, 280.0, zc0, zc1)
    for k in range(4):
        a = ca + 40.0 + (cb - ca - 80.0) * k / 3.0
        w.box(B, "lobby_downlight", M["downlight"], a - 15.0, a + 15.0, 140.0, 170.0, zc0 - 1.0, zc0, False)
    for a in (ca + 20.0, cb - 20.0):
        x, y = w.pt(a, 262.0)
        g = gfn(x, y)
        if g is None:
            log(f"  lobby canopy post at ({x:.0f}, {y:.0f}): no ground, post left out")
            continue
        B.cyl("lobby_post", M["metal_dark"], x, y, g - 10.0, zc0, 5.0)
    x, y = w.pt(um, 281.0)
    text(f"name_{name.replace(' ', '_')}_{len(TEXT_Q)}", name, x, y, (zc0 + zc1) / 2.0, w.nyaw, 15.0)
    w.box(B, "lobby_plaque", M["metal_light"], u1 + 10.0, u1 + 34.0, 0.0, 1.5, z0 + 150.0, z0 + 180.0, False)
    count("lobby")


def build_apartments(S, B, M, K, rng, name):
    ax0, ax1, ay0, ay1 = APT
    cx0, cx1, cy0, cy1 = COURT
    X = lambda u: S.x0 + u         # noqa: E731
    Y = lambda v: S.y0 + v         # noqa: E731
    floors = rng.randint(5, 7)
    hs = S.samples(X(ax0), X(ax1), Y(ay0), Y(ay1), 7)
    if hs is None:
        log(f"skip {S.name} apartments: no ground under the footprint")
        return False
    gmin, gmax = hs
    if gmax - gmin > OP.SLOPE_BUILD:
        log(f"skip {S.name} apartments: ground varies {gmax - gmin:.0f} cm (> {OP.SLOPE_BUILD:.0f})")
        return False
    z0 = gmax + 15.0
    ztop_est = z0 + GF_H + (floors - 1) * FH + PARAPET + 320.0
    if not S.fits(X(ax0) - 300.0, X(ax1) + 300.0, Y(ay0) - 160.0, Y(ay1) + 300.0, gmin - 30.0, ztop_est,
                  "apartment block"):
        return False
    # plinth (10 cm lip on every face), bodies (inset REC behind every facade), roof membrane
    plinths = ((ax0 - 10, cx0 + 10, ay0 - 10, cy1 - 10), (cx1 - 10, ax1 + 10, ay0 - 10, cy1 - 10),
               (ax0 - 10, ax1 + 10, cy1 - 10, ay1 + 10))
    for (a, b, c, d) in plinths:
        B.rect("apt_plinth", M["granite_dark"], X(a), X(b), Y(c), Y(d), gmin - 30.0, z0)
    ztop = z0 + GF_H + (floors - 1) * FH
    bodies = ((ax0 + REC, cx0 - REC, ay0 + REC, cy1 + REC), (cx1 + REC, ax1 - REC, ay0 + REC, cy1 + REC),
              (ax0 + REC, ax1 - REC, cy1 + REC, ay1 - REC))
    for (a, b, c, d) in bodies:
        B.rect("apt_body", M["render"], X(a), X(b), Y(c), Y(d), z0, ztop)
        B.rect("apt_roof", M["membrane"], X(a), X(b), Y(c), Y(d), ztop, ztop + 3.0)
    # the two concave courtyard corners (between the facade zones of the meeting faces)
    for (a, b) in ((cx0 - REC, cx0), (cx1, cx1 + REC)):
        B.rect("apt_pier", M["render"], X(a), X(b), Y(cy1), Y(cy1 + REC), z0, ztop + PARAPET)
        B.rect("apt_coping", M["metal_light"], X(a) - 4.0, X(b) + 4.0, Y(cy1) - 4.0, Y(cy1 + REC),
               ztop + PARAPET, ztop + PARAPET + 6.0)
    # facades, walked counter-clockwise round the U
    pts = [(ax0, ay0), (cx0, ay0), (cx0, cy1), (cx1, cy1), (cx1, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1)]
    kinds = ["convex", "convex", "concave", "concave", "convex", "convex", "convex", "convex"]   # corner at each point
    bal = [0, 2, 2, 2, 0, 3, 3, 3]
    lob = [False, False, False, False, False, True, True, False]
    walls = []
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        w = Wall(X(p[0]), Y(p[1]), X(q[0]), Y(q[1]))
        nb = max(1, int(round((w.L - 2 * PWE + PW) / BAY)))
        lobby = (nb // 2 - 1, nb // 2) if lob[i] and nb >= 4 else None
        apt_face(B, M, rng, w, (kinds[i], kinds[(i + 1) % len(pts)]), z0, S.clear.ground, floors, bal[i], lobby,
                 name)
        walls.append((w, lobby, nb))
    count("apartment block")
    # claims: the plinths, full height; balconies and lobby canopies only above the ground floor, so the paths and
    # beds laid against the plinth (edge to edge) still pass their own clearance check
    for (a, b, c, d) in plinths:
        S.clear.claim(X(a), X(b), Y(c), Y(d), gmin - 30.0, ztop + PARAPET + 320.0)
    for (a, b, c, d) in bodies:
        # balconies reach 165 cm out; the lobby canopies (east and north faces) 280
        S.clear.claim(X(a) - 170.0, X(b) + 300.0, Y(c) - 170.0, Y(d) + 300.0, z0 + GF_H - 60.0,
                      ztop + PARAPET + 320.0)
    roof(B, M, rng, S, ztop)
    courtyard(S, B, M, K, rng, gmin)
    log(f"{S.name}: apartment block {name}, {floors} storeys, roof {ztop - z0 + PARAPET:.0f} cm over its plinth "
        f"(ground {gmin:.0f}..{gmax:.0f})")
    return walls


def roof(B, M, rng, S, ztop):
    X = lambda u: S.x0 + u         # noqa: E731
    Y = lambda v: S.y0 + v         # noqa: E731
    zr = ztop + 3.0
    # lift overruns over the two lobbies (east wing, north wing), with copings
    overruns = ((4300.0, 4580.0, 5700.0, 5960.0), (2550.0, 2830.0, 7700.0, 7960.0))
    for (a, b, c, d) in overruns:
        B.rect("roof_overrun", M["render"], X(a), X(b), Y(c), Y(d), zr, zr + 300.0)
        B.rect("roof_overrun_cap", M["metal_light"], X(a) - 4.0, X(b) + 4.0, Y(c) - 4.0, Y(d) + 4.0, zr + 300.0,
               zr + 306.0)
    # plant behind a louvre screen on the north wing, east of the overrun
    px0, px1, py0, py1 = X(3150.0), X(4750.0), Y(7450.0), Y(8000.0)
    for i in range(3):
        cx = px0 + 260.0 + i * 520.0
        B.rect("roof_plant", M["metal_light"], cx - 120.0, cx + 120.0, py0 + 120.0, py0 + 280.0, zr, zr + 140.0)
        B.cyl("roof_fan", M["metal_dark"], cx, py0 + 200.0, zr + 140.0, zr + 150.0, 45.0)
        B.rect("roof_duct", M["metal_light"], cx - 25.0, cx + 25.0, py0 + 280.0, py1 - 80.0, zr + 20.0, zr + 70.0)
    for (a, b, c, d) in ((px0, px1, py0, py0 + 6.0), (px0, px1, py1 - 6.0, py1), (px0, px0 + 6.0, py0, py1),
                         (px1 - 6.0, px1, py0, py1)):
        B.rect("roof_screen_frame", M["metal_dark"], a, b, c, d, zr + 176.0, zr + 182.0)
    xs = px0
    while xs <= px1:
        for yy in (py0 + 3.0, py1 - 3.0):
            B.rect("roof_louvre", M["metal_dark"], xs - 2.0, xs + 2.0, yy - 6.0, yy + 6.0, zr, zr + 176.0)
        xs += 25.0
    ys = py0 + 25.0
    while ys < py1 - 10.0:
        for xx in (px0 + 3.0, px1 - 3.0):
            B.rect("roof_louvre", M["metal_dark"], xx - 6.0, xx + 6.0, ys - 2.0, ys + 2.0, zr, zr + 176.0)
        ys += 25.0
    # solar rows on the two side wings, clear of the overruns
    for (u0, u1) in ((520.0, 1380.0), (4020.0, 4880.0)):
        v = 3700.0
        while v < 6700.0:
            u = u0
            while u + 100.0 <= u1:
                if any(u < b + 60.0 and a - 60.0 < u + 100.0 and v - 85.0 < d + 60.0 and c - 60.0 < v + 85.0
                       for (a, b, c, d) in overruns):
                    u += 110.0
                    continue
                B.box("roof_pv", M["pv"], X(u + 50.0), Y(v), zr + 30.0, 100.0, 170.0, 4.0, 0.0, 12.0)
                B.rect("roof_pv_leg", M["metal_light"], X(u + 45.0), X(u + 55.0), Y(v) - 70.0, Y(v) - 62.0, zr,
                       zr + 26.0)
                u += 110.0
            v += 240.0
    # roof hatch
    B.rect("roof_hatch", M["metal_light"], X(800.0), X(920.0), Y(7600.0), Y(7720.0), zr, zr + 45.0)


def courtyard(S, B, M, K, rng, gmin):
    """Gated garden: a low wall and gate on the open side, planting beds along the wings, a perimeter path, two lawns
    either side of a central path, four trees, benches and light bollards."""
    cx0, cx1, cy0, cy1 = COURT
    X = lambda u: S.x0 + u         # noqa: E731
    Y = lambda v: S.y0 + v         # noqa: E731
    lip = 10.0
    # wall and gate on the open (south) side
    g_wall = S.clear.ground(X((cx0 + cx1) / 2.0), Y(cy0 + 10.0))
    if g_wall is None:
        log(f"skip {S.name} courtyard: no ground")
        return
    for (a, b) in ((cx0 + lip, GATE[0]), (GATE[1], cx1 - lip)):
        B.rect("court_wall", M["render"], X(a), X(b), Y(cy0), Y(cy0 + 22.0), g_wall - 20.0, g_wall + 95.0)
        B.rect("court_wall_cap", M["precast"], X(a) - 2.0, X(b) + 2.0, Y(cy0) - 2.0, Y(cy0 + 24.0), g_wall + 95.0,
               g_wall + 101.0)
    for a in (GATE[0], GATE[1] - 6.0):
        B.rect("court_gate_post", M["metal_dark"], X(a), X(a + 6.0), Y(cy0 + 5.0), Y(cy0 + 17.0), g_wall - 10.0,
               g_wall + 140.0)
    gx = GATE[0] + 6.0
    while gx < GATE[1] - 6.0:
        B.rect("court_gate_bar", M["metal_dark"], X(gx + 4.0), X(gx + 6.0), Y(cy0 + 10.0), Y(cy0 + 12.0),
               g_wall + 4.0, g_wall + 130.0)
        gx += 12.0
    for z in (g_wall + 8.0, g_wall + 126.0):
        B.rect("court_gate_bar", M["metal_dark"], X(GATE[0] + 6.0), X(GATE[1] - 6.0), Y(cy0 + 9.0), Y(cy0 + 13.0),
               z - 2.0, z + 2.0)
    # beds along the three wings, then the perimeter path, then lawns either side of the central path
    bed, path = 70.0, 180.0
    ix0, ix1, iy0, iy1 = cx0 + lip, cx1 - lip, cy0 + 22.0, cy1 - lip
    beds = [(ix0, ix0 + bed, iy0, iy1), (ix1 - bed, ix1, iy0, iy1), (ix0 + bed, ix1 - bed, iy1 - bed, iy1)]
    for (a, b, c, d) in beds:
        zt = S.gpiece(B, "court_bed", M["soil"], X(a), X(b), Y(c), Y(d), 1.5, "courtyard bed")
        if zt is None:
            continue
        shrub_row(B, M, rng, X(a), X(b), Y(c), Y(d), zt)
    px0, px1, py1 = ix0 + bed, ix1 - bed, iy1 - bed
    for (a, b, c, d) in ((px0, px0 + path, iy0, py1 - path), (px1 - path, px1, iy0, py1 - path),
                         (px0, px1, py1 - path, py1), (GATE[0], GATE[1], iy0, py1 - path)):
        S.gpiece(B, "court_path", M["pavers"], X(a), X(b), Y(c), Y(d), 4.0, "courtyard path")
    # a bed of low planting across the front, behind the wall
    for (a, b) in ((px0 + path, GATE[0]), (GATE[1], px1 - path)):
        zt = S.gpiece(B, "court_bed", M["soil"], X(a), X(b), Y(iy0), Y(iy0 + 230.0), 1.5, "courtyard front bed")
        if zt is not None:
            shrub_row(B, M, rng, X(a), X(b), Y(iy0), Y(iy0 + 230.0), zt, tall=True)
    lawns = [(px0 + path, GATE[0], iy0 + 230.0, py1 - path), (GATE[1], px1 - path, iy0 + 230.0, py1 - path)]
    for (a, b, c, d) in lawns:
        zt = S.gpiece(B, "court_lawn", M["lawn"], X(a), X(b), Y(c), Y(d), 2.0, "courtyard lawn")
        if zt is None:
            continue
        for frac in (0.30, 0.72):
            tx, ty = X((a + b) / 2.0 + rng.uniform(-60.0, 60.0)), Y(c + (d - c) * frac)
            g = S.clear.ground(tx, ty)
            if g is None or not S.fits(tx - 40.0, tx + 40.0, ty - 40.0, ty + 40.0, g, g + 300.0, "courtyard tree"):
                continue
            B.cyl("tree_mulch", M["soil"], tx, ty, g - 5.0, g + 3.5, 90.0)
            tree(B, K, M, rng, tx, ty, g, rng.uniform(700.0, 880.0), SP_COURT)
            S.clear.claim(tx - 40.0, tx + 40.0, ty - 40.0, ty + 40.0, g, g + 300.0)
        # benches facing the central path, bollards along it
        side = 1.0 if b <= GATE[0] + 1.0 else -1.0
        bxu = (b - 70.0) if side > 0 else (a + 70.0)
        for frac in (0.18, 0.5, 0.82):
            by = Y(c + (d - c) * frac)
            g = S.spot(X(bxu) - 30.0, X(bxu) + 30.0, by - 90.0, by + 90.0, 95.0, "courtyard bench")
            if g is not None:
                bench(B, M, X(bxu), by, g, 0.0 if side > 0 else 180.0)
    for v in (iy0 + 400.0, (iy0 + py1) / 2.0, py1 - path - 300.0):
        for u in (GATE[0] - 30.0, GATE[1] + 30.0):
            g = S.spot(X(u) - 9.0, X(u) + 9.0, Y(v) - 9.0, Y(v) + 9.0, 82.0, "courtyard bollard")
            if g is not None:
                bollard(B, M, X(u), Y(v), g)
    count("courtyard")


def shrub_row(B, M, rng, x0, x1, y0, y1, zt, tall=False):
    """Layered planting on a bed: a back row of taller shrubs and a front of low mounds, mixed greens, a few white
    flowers."""
    alongx = (x1 - x0) >= (y1 - y0)
    length = (x1 - x0) if alongx else (y1 - y0)
    depth = (y1 - y0) if alongx else (x1 - x0)
    n = max(1, int(length / 55.0))
    for i in range(n):
        t = (i + 0.5) / n
        for row, (fr, rs, hs) in enumerate(((0.32, (24.0, 36.0), (28.0, 48.0)), (0.72, (14.0, 24.0), (12.0, 22.0)))):
            if depth < 90.0 and row == 1:
                continue
            a = (x0 + (x1 - x0) * t) if alongx else (x0 + depth * fr)
            b = (y0 + depth * fr) if alongx else (y0 + (y1 - y0) * t)
            r = rng.uniform(*rs) * (1.3 if tall and row == 0 else 1.0)
            h = rng.uniform(*hs) * (1.4 if tall and row == 0 else 1.0)
            mat = M["hedge"] if row == 0 else (M["leaf_silver"] if rng.random() < 0.5 else M["leaf_dark"])
            B.ell("shrub", mat, a + rng.uniform(-8.0, 8.0), b + rng.uniform(-8.0, 8.0), zt + h * 0.45, r, r, h * 0.6)
            if row == 1 and rng.random() < 0.18:
                B.ell("shrub_flower", M["flower_white"], a, b, zt + h * 0.95, r * 0.5, r * 0.5, 5.0)


def bench(B, M, x, y, g, yaw):
    """A precast bench with a dark metal slatted seat and back; faces along yaw."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def at(lx, ly):
        return x + c * lx - s * ly, y + s * lx + c * ly
    for ly in (-75.0, 75.0):
        px, py = at(0.0, ly)
        B.box("bench_end", M["precast"], px, py, g + 21.0, 46.0, 10.0, 44.0, yaw)
    for k in range(4):
        px, py = at(-18.0 + k * 11.0, 0.0)
        B.box("bench_slat", M["metal_dark"], px, py, g + 45.0, 8.0, 170.0, 3.0, yaw)
    for k in range(3):
        px, py = at(-24.0, 0.0)
        B.box("bench_back", M["metal_dark"], px, py, g + 60.0 + k * 11.0, 3.0, 170.0, 7.0, yaw)
    count("bench")


def bollard(B, M, x, y, g):
    B.cyl("bollard", M["metal_dark"], x, y, g - 5.0, g + 75.0, 8.0)
    B.cyl("bollard_lens", M["lens"], x, y, g + 64.0, g + 72.0, 8.5, False)
    B.cyl("bollard", M["metal_dark"], x, y, g + 72.0, g + 82.0, 9.0)


# ------------------------------------------------------------------ townhouses
def build_townhouses(S, B, M, K, CK, rng):
    u_row0 = TH_ROW_U0
    u_row1 = u_row0 + TH_N * TH_W
    X = lambda u: S.x0 + u         # noqa: E731
    Y = lambda v: S.y0 + v         # noqa: E731
    yf, yb = Y(TH_FRONT_V), Y(TH_FRONT_V + TH_D)
    hs = S.samples(X(u_row0 - 20.0), X(u_row1 + 20.0), Y(GARDEN_EDGE_V), Y(REAR_V), 7)
    if hs is None:
        log(f"skip {S.name} townhouses: no ground")
        return 0
    gmin, gmax = hs
    if gmax - gmin > OP.SLOPE_BUILD:
        log(f"skip {S.name} townhouses: ground varies {gmax - gmin:.0f} cm")
        return 0
    z0 = gmax + 15.0
    built = []
    for i in range(TH_N):
        hx0 = X(u_row0 + i * TH_W)
        if not S.fits(hx0, hx0 + TH_W, Y(GARDEN_EDGE_V), Y(REAR_V), gmin - 30.0, z0 + TH_GF + 2 * TH_FH + 400.0,
                      f"townhouse {i + 1}"):
            continue
        built.append(i)
    for i in built:
        hx0 = X(u_row0 + i * TH_W)
        left_end = (i - 1) not in built
        right_end = (i + 1) not in built
        look = {"render": M["render"] if i % 2 == 0 else M["render_grey"],
                "frame": M["metal_dark"] if (i + rng.randint(0, 1)) % 2 == 0 else M["metal_light"]}
        townhouse(B, M, rng, hx0, yf, z0, gmin, look, left_end, right_end, 2 + 2 * i, i)
        front_garden(S, B, M, K, CK, rng, hx0, Y(GARDEN_EDGE_V), yf, i, left_end)
        rear_garden(S, B, M, K, rng, hx0, yb, Y(REAR_V), i, left_end)
        S.clear.claim(hx0, hx0 + TH_W, yf - 10.0, yb + 10.0, gmin - 30.0, z0 + TH_GF + 2 * TH_FH + 400.0)
    # one back fence per run of neighbouring houses, never across a plot that was skipped
    runs = []
    for i in built:
        if runs and runs[-1][1] == i - 1:
            runs[-1][1] = i
        else:
            runs.append([i, i])
    for a, b in runs:
        fence(B, M, S, X(u_row0 + a * TH_W) - 5.0, X(u_row0 + (b + 1) * TH_W) + 5.0, Y(REAR_V) - 12.0,
              Y(REAR_V) - 6.0)
    log(f"{S.name}: {len(built)} townhouses (ground {gmin:.0f}..{gmax:.0f})")
    return len(built)


def townhouse(B, M, rng, hx0, yf, z0, gmin, look, left_end, right_end, number, idx):
    W, D = TH_W, TH_D
    yb = yf + D
    R = look["render"]
    ztop = z0 + TH_GF + 2 * TH_FH
    zpar = ztop + PARAPET
    # plinth and body (inset REC behind the front, the back and any exposed end wall)
    B.rect("th_plinth", M["granite_dark"], hx0 - (10.0 if left_end else 0.0), hx0 + W + (10.0 if right_end else 0.0),
           yf - 10.0, yb + 10.0, gmin - 30.0, z0)
    bx0 = hx0 + (REC if left_end else 0.0)
    bx1 = hx0 + W - (REC if right_end else 0.0)
    B.rect("th_body", R, bx0, bx1, yf + REC, yb - REC, z0, ztop)
    B.rect("th_roof", M["membrane"], bx0, bx1, yf + REC, yb - REC, ztop, ztop + 3.0)
    # ---- front (faces the street, -y)
    fw = Wall(hx0, yf, hx0 + W, yf)
    for (a, b) in ((0.0, 30.0), (W - 30.0, W)):
        fw.box(B, "th_pier", R, a, b, -REC, 0.0, z0, ztop)
    storey(B, M, rng, fw, R, z0, TH_GF, 30.0, W - 30.0,
           [(70.0, 340.0, 0.0, 230.0, "garage"), (395.0, 500.0, 0.0, 240.0, "door"),
            (500.0, 540.0, 0.0, 240.0, "slide"), (580.0, 710.0, 80.0, 245.0, "win")])
    fw.box(B, "th_canopy", M["awning"], 370.0, 560.0, 0.0, 95.0, z0 + 262.0, z0 + 272.0)
    fw.box(B, "th_downlight", M["downlight"], 440.0, 470.0, 40.0, 60.0, z0 + 261.0, z0 + 262.0, False)
    fw.box(B, "th_walllight", M["lens"], 554.0, 570.0, 0.0, 6.0, z0 + 205.0, z0 + 225.0, False)
    x, y = fw.pt(562.0, 1.0)
    text(f"no_{number}_{len(TEXT_Q)}", str(number), x, y, z0 + 170.0, fw.nyaw, 13.0)
    # upper floors: render side strips, a proud picture frame round two storeys of glazing
    zu0, zu1 = z0 + TH_GF, ztop
    for (a, b) in ((30.0, 60.0), (700.0, 730.0)):
        fw.box(B, "wall", R, a, b, -REC, 0.0, zu0, zu1)
    F = look["frame"]
    fw.box(B, "th_frame", F, 60.0, 82.0, -REC, 35.0, zu0, zu1)
    fw.box(B, "th_frame", F, 678.0, 700.0, -REC, 35.0, zu0, zu1)
    fw.box(B, "th_frame", F, 82.0, 678.0, -REC, 35.0, zu0, zu0 + 22.0)
    fw.box(B, "th_frame", F, 82.0, 678.0, -REC, 35.0, zu1 - 22.0, zu1)
    zm = zu0 + TH_FH
    fw.box(B, "th_slabedge", M["metal_dark"], 82.0, 678.0, -REC, 10.0, zm - 14.0, zm + 14.0)
    for (za, zb, mulls) in ((zu0 + 22.0, zm - 14.0, (280.0, 480.0)), (zm + 14.0, zu1 - 22.0, (380.0,))):
        edges = [82.0] + list(mulls) + [678.0]
        for a, b in zip(edges[:-1], edges[1:]):
            g = pick_glass(rng, 0.30, 0.14)
            fw.box(B, "win_glass", M[g], a, b, -REC, -REC + 4.0, za, zb)
        for m_ in mulls:
            fw.box(B, "mullion", M["metal_dark"], m_ - 3.0, m_ + 3.0, -REC + 4.0, -REC + 9.0, za, zb)
        count("window", len(edges) - 1)
    zt = zu1 - 22.0 - 46.0
    fw.box(B, "transom", M["metal_dark"], 82.0, 678.0, -REC + 4.0, -REC + 9.0, zt - 3.0, zt + 3.0)
    # Juliet glass on the first floor
    fw.box(B, "bal_glass", M["glass_bal"], 90.0, 670.0, 20.0, 22.0, zu0 + 22.0, zu0 + 127.0)
    fw.box(B, "bal_rail", M["metal_light"], 88.0, 672.0, 18.0, 24.0, zu0 + 127.0, zu0 + 131.0)
    # parapet band and coping (the end houses turn the coping round the corner)
    fw.box(B, "wall", R, 0.0, W, -REC, 0.0, ztop, zpar)
    fw.box(B, "th_coping", M["metal_light"], -4.0 if left_end else 0.0, W + (4.0 if right_end else 0.0),
           -REC, 4.0, zpar, zpar + 5.0)
    if not left_end:                                 # party parapet on the shared line with the house to the west
        B.rect("th_party_parapet", R, hx0 - 10.0, hx0 + 10.0, yf + REC, yb - REC, ztop, zpar)
        B.rect("th_coping", M["metal_light"], hx0 - 12.0, hx0 + 12.0, yf + REC, yb - REC, zpar, zpar + 5.0)
    # ---- back (faces the rear garden, +y)
    bw = Wall(hx0 + W, yb, hx0, yb)
    for (a, b) in ((0.0, 30.0), (W - 30.0, W)):
        bw.box(B, "th_pier", R, a, b, -REC, 0.0, z0, ztop)
    storey(B, M, rng, bw, R, z0, TH_GF, 30.0, W - 30.0, [(60.0, 700.0, 0.0, 250.0, "slide")], 0.4)
    for k in range(2):
        zf = z0 + TH_GF + k * TH_FH
        storey(B, M, rng, bw, R, zf, TH_FH, 30.0, W - 30.0,
               [(90.0, 330.0, 85.0, 250.0, "win"), (430.0, 670.0, 85.0, 250.0, "win")])
    bw.box(B, "wall", R, 0.0, W, -REC, 0.0, ztop, zpar)
    bw.box(B, "th_coping", M["metal_light"], -4.0 if right_end else 0.0, W + (4.0 if left_end else 0.0),
           -REC, 4.0, zpar, zpar + 5.0)
    # ---- exposed end walls: two small windows a floor; the front and back piers cover the corners
    for end, sw in ((left_end, Wall(hx0, yb, hx0, yf)), (right_end, Wall(hx0 + W, yf, hx0 + W, yb))):
        if not end:
            continue
        storey(B, M, rng, sw, R, z0, TH_GF, REC, D - REC, [(420.0, 520.0, 90.0, 245.0, "win")])
        for k in range(2):
            zf = z0 + TH_GF + k * TH_FH
            storey(B, M, rng, sw, R, zf, TH_FH, REC, D - REC,
                   [(250.0, 350.0, 90.0, 250.0, "win"), (700.0, 800.0, 90.0, 250.0, "win")])
        sw.box(B, "wall", R, REC, D - REC, -REC, 0.0, ztop, zpar)
        sw.box(B, "th_coping", M["metal_light"], REC, D - REC, -REC, 4.0, zpar, zpar + 5.0)
    # ---- roof terrace: pavers, stair pavilion, planters, a pergola on every other house
    zr = ztop + 3.0
    B.rect("th_terrace", M["precast"], bx0, bx1, yf + REC, yf + 460.0, zr, zr + 4.0)
    px0, px1, py0, py1 = hx0 + 50.0, hx0 + 350.0, yb - REC - 320.0, yb - REC
    B.rect("th_pavilion", R, px0, px1, py0, py1, zr, zr + 265.0)
    B.rect("th_pavilion_cap", M["metal_light"], px0 - 4.0, px1 + 4.0, py0 - 4.0, py1, zr + 265.0, zr + 270.0)
    B.rect("win_glass", M[pick_glass(rng, 0.45, 0.2)], px0 + 60.0, px0 + 160.0, py0 - 3.0, py0, zr + 4.0, zr + 230.0)
    B.rect("mullion", M["metal_dark"], px0 + 56.0, px0 + 164.0, py0 - 4.0, py0, zr + 230.0, zr + 236.0)
    for k in range(2):
        a = hx0 + 420.0 + k * 150.0
        B.rect("th_planter", R, a, a + 120.0, yf + REC + 30.0, yf + REC + 80.0, zr + 4.0, zr + 59.0)
        for j in range(3):
            B.ell("shrub", M["hedge"], a + 20.0 + j * 40.0, yf + REC + 55.0, zr + 75.0, 24.0, 22.0, 26.0)
    tcx, tcy = hx0 + 250.0, yf + 260.0
    B.cyl("th_table", M["metal_dark"], tcx, tcy, zr + 4.0, zr + 72.0, 4.0)
    B.cyl("th_table_top", M["precast"], tcx, tcy, zr + 72.0, zr + 75.0, 40.0)
    for dx in (-75.0, 75.0):
        B.rect("th_chair_seat", M["white_int"], tcx + dx - 22.0, tcx + dx + 22.0, tcy - 22.0, tcy + 22.0, zr + 42.0,
               zr + 46.0)
        B.rect("th_chair_back", M["white_int"], tcx + dx + (20.0 if dx > 0 else -24.0),
               tcx + dx + (24.0 if dx > 0 else -20.0), tcy - 22.0, tcy + 22.0, zr + 46.0, zr + 84.0)
        for ex, ey in ((-18.0, -18.0), (18.0, -18.0), (-18.0, 18.0), (18.0, 18.0)):
            B.rect("th_chair_leg", M["metal_dark"], tcx + dx + ex - 1.5, tcx + dx + ex + 1.5, tcy + ey - 1.5,
                   tcy + ey + 1.5, zr + 4.0, zr + 42.0)
    if idx % 2 == 0:
        ga, gb, gc, gd = hx0 + 80.0, hx0 + 680.0, yf + REC + 120.0, yf + 440.0
        for ex, ey in ((ga, gc), (gb, gc), (ga, gd), (gb, gd)):
            B.rect("th_pergola_post", M["metal_dark"], ex - 5.0, ex + 5.0, ey - 5.0, ey + 5.0, zr + 4.0, zr + 250.0)
        for ey in (gc, gd):
            B.rect("th_pergola_beam", M["metal_dark"], ga - 5.0, gb + 5.0, ey - 5.0, ey + 5.0, zr + 250.0, zr + 262.0)
        x = ga + 30.0
        while x < gb - 20.0:
            B.rect("th_pergola_blade", M["metal_dark"], x - 2.0, x + 2.0, gc - 5.0, gd + 5.0, zr + 262.0, zr + 278.0)
            x += 30.0
    count("townhouse")


def front_garden(S, B, M, K, CK, rng, hx0, y_edge, yf, idx, left_end):
    """Concrete drive with granite kerb edging, a paver path to the door, a lawn behind a clipped hedge, a planted
    bed along the house, render boundary walls, a letterbox, a path light, a small tree, and sometimes a car."""
    X = lambda u: hx0 + u          # noqa: E731
    y_in = yf - 10.0               # the house plinth's lip
    d0, d1 = 60.0, 355.0
    zd = S.gpiece(B, "drive", M["walk_y"], X(d0), X(d1), y_edge, y_in, 3.0, "driveway")
    if zd is not None:
        for (a, b) in ((d0 - 12.0, d0), (d1, d1 + 12.0)):
            S.gpiece(B, "kerb_edge", M["kerb"], X(a), X(b), y_edge, y_in, 12.0, "drive kerb")
        if rng.random() < 0.5 and CK is not None:
            parked_car(B, CK, rng, X((d0 + d1) / 2.0), (y_edge + y_in) / 2.0 + rng.uniform(-20.0, 20.0), zd, 90.0)
    S.gpiece(B, "path", M["pavers"], X(367.0), X(545.0), y_edge, y_in, 4.0, "front path")
    zl = S.gpiece(B, "lawn", M["lawn"], X(545.0), X(740.0), y_edge + 70.0, y_in - 70.0, 2.0, "front lawn")
    zh = S.gpiece(B, "bed", M["soil"], X(545.0), X(740.0), y_edge, y_edge + 70.0, 1.5, "hedge bed")
    if zh is not None:
        B.rect("hedge_clipped", M["hedge"], X(552.0), X(733.0), y_edge + 10.0, y_edge + 62.0, zh, zh + 82.0)
        for k in range(5):
            B.ell("hedge_top", M["hedge"], X(570.0 + k * 40.0), y_edge + 36.0, zh + 82.0, 24.0, 28.0, 7.0)
    zb = S.gpiece(B, "bed", M["soil"], X(545.0), X(740.0), y_in - 70.0, y_in, 1.5, "house bed")
    if zb is not None:
        shrub_row(B, M, rng, X(545.0), X(740.0), y_in - 70.0, y_in, zb)
    walls = [(740.0, 780.0)] + ([(-20.0, 20.0)] if left_end else [])
    for (a, b) in walls:
        g = S.spot(X(a) - 2.0, X(b) + 2.0, y_edge - 2.0, y_in, 65.0, "garden wall")
        if g is None:
            continue
        B.rect("garden_wall", M["render_grey"], X(a), X(b), y_edge, y_in, g - 20.0, g + 60.0)
        B.rect("garden_wall_cap", M["precast"], X(a) - 2.0, X(b) + 2.0, y_edge - 2.0, y_in, g + 60.0, g + 65.0)
    g = S.spot(X(545.0), X(575.0), y_edge + 110.0, y_edge + 130.0, 135.0, "letterbox") if zl is not None else None
    if g is not None:
        B.rect("letterbox_post", M["metal_dark"], X(553.0), X(559.0), y_edge + 117.0, y_edge + 123.0, g, g + 100.0)
        B.rect("letterbox", M["metal_dark"], X(545.0), X(575.0), y_edge + 110.0, y_edge + 130.0, g + 100.0, g + 135.0)
        gb = S.spot(X(551.0), X(569.0), y_in - 119.0, y_in - 101.0, 82.0, "garden path light")
        if gb is not None:
            bollard(B, M, X(560.0), y_in - 110.0, gb)
    if idx % 2 == 0 and zl is not None:
        tx, ty = X(660.0), (y_edge + y_in) / 2.0
        if S.fits(tx - 30.0, tx + 30.0, ty - 30.0, ty + 30.0, zl, zl + 250.0, "front garden tree"):
            tree(B, K, M, rng, tx, ty, zl, rng.uniform(430.0, 540.0), SP_SMALL)
            S.clear.claim(tx - 30.0, tx + 30.0, ty - 30.0, ty + 30.0, zl, zl + 250.0)


def rear_garden(S, B, M, K, rng, hx0, yb, y_back, idx, left_end):
    X = lambda u: hx0 + u          # noqa: E731
    y0 = yb + 10.0
    S.gpiece(B, "patio", M["pavers"], X(30.0), X(730.0), y0, y0 + 300.0, 4.0, "patio")
    zl = S.gpiece(B, "lawn", M["lawn"], X(30.0), X(730.0), y0 + 300.0, y_back - 70.0, 2.0, "rear lawn")
    zb = S.gpiece(B, "bed", M["soil"], X(30.0), X(730.0), y_back - 70.0, y_back - 12.0, 1.5, "rear bed")
    if zb is not None:
        shrub_row(B, M, rng, X(30.0), X(730.0), y_back - 70.0, y_back - 12.0, zb, tall=True)
    xs = [X(TH_W) - 5.0] + ([X(0.0) - 5.0] if left_end else [])
    for x in xs:
        fence(B, M, S, x, x + 10.0, y0, y_back - 12.0, along_y=True)
    if idx % 2 == 1 and zl is not None:
        tx, ty = X(560.0), y0 + 300.0 + (y_back - 70.0 - y0 - 300.0) * 0.55
        if S.fits(tx - 30.0, tx + 30.0, ty - 30.0, ty + 30.0, zl, zl + 250.0, "rear garden tree"):
            tree(B, K, M, rng, tx, ty, zl, rng.uniform(520.0, 680.0), SP_SMALL)
            S.clear.claim(tx - 30.0, tx + 30.0, ty - 30.0, ty + 30.0, zl, zl + 250.0)
    g = S.spot(X(205.0), X(295.0), y0 + 105.0, y0 + 195.0, 75.0, "garden table") if idx % 2 == 0 else None
    if g is not None:
        B.cyl("th_table", M["metal_dark"], X(250.0), y0 + 150.0, g + 4.0, g + 72.0, 4.0)
        B.cyl("th_table_top", M["precast"], X(250.0), y0 + 150.0, g + 72.0, g + 75.0, 45.0)


def fence(B, M, S, x0, x1, y0, y1, along_y=False):
    """A dark metal slatted fence, 1.8 m: posts every 1.8 m and six horizontal slats, on the ground at each post.
    The whole footprint is checked against Clearance first; a fence that isn't clear is skipped (logged)."""
    hs = S.samples(x0, x1, y0, y1, 3)
    if hs is None or not S.ground_free(x0, x1, y0, y1, hs[0], hs[1] + 185.0, "fence"):
        if hs is None:
            log(f"skip {S.name} fence at ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}): no ground")
        return
    length = (y1 - y0) if along_y else (x1 - x0)
    n = max(1, int(math.ceil(length / 180.0)))
    gs = []
    for i in range(n + 1):
        t = i / n
        px = (x0 + x1) / 2.0 if along_y else x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t if along_y else (y0 + y1) / 2.0
        g = S.clear.ground(px, py)
        if g is None:
            continue
        gs.append(g)
        B.rect("fence_post", M["metal_dark"], px - 4.0, px + 4.0, py - 4.0, py + 4.0, g - 20.0, g + 182.0)
    if not gs:
        return
    gb = min(gs)
    for k in range(6):
        z = gb + 22.0 + k * 27.0
        if along_y:
            B.rect("fence_slat", M["metal_dark"], (x0 + x1) / 2.0 - 1.5, (x0 + x1) / 2.0 + 1.5, y0, y1, z, z + 18.0)
        else:
            B.rect("fence_slat", M["metal_dark"], x0, x1, (y0 + y1) / 2.0 - 1.5, (y0 + y1) / 2.0 + 1.5, z, z + 18.0)


# ------------------------------------------------------------------ the corner shop
def build_shop(S, B, M, rng, name):
    sx0, sx1, sy0, sy1 = S.x0 + SHOP[0], S.x0 + SHOP[1], S.y0 + SHOP[2], S.y0 + SHOP[3]
    hs = S.samples(sx0, sx1, sy0, sy1, 5)
    if hs is None:
        log(f"skip {S.name} shop: no ground")
        return False
    gmin, gmax = hs
    if gmax - gmin > OP.SLOPE_BUILD:
        log(f"skip {S.name} shop: ground varies {gmax - gmin:.0f} cm")
        return False
    z0 = gmax + 15.0
    zt = z0 + SHOP_H
    if not S.fits(sx0 - 150.0, sx1 + 100.0, sy0 - 200.0, sy1 + 10.0, gmin - 30.0, zt + 30.0, "corner shop"):
        return False
    B.rect("shop_plinth", M["granite_dark"], sx0 - 10.0, sx1 + 10.0, sy0 - 10.0, sy1 + 10.0, gmin - 30.0, z0)
    t = 25.0
    # solid walls: back (north) and west, render; a floor, a ceiling with light panels, the roof
    B.rect("shop_wall", M["render"], sx0, sx1, sy1 - t, sy1, z0, zt)
    B.rect("shop_wall", M["render"], sx0, sx0 + t, sy0, sy1 - t, z0, zt)
    B.rect("shop_floor", M["precast"], sx0 + t, sx1, sy0, sy1 - t, z0, z0 + 2.0)
    B.rect("shop_ceiling", M["white_int"], sx0 + t, sx1 - t, sy0 + t, sy1 - t, z0 + 330.0, z0 + 340.0)
    for i in range(3):
        for j in range(2):
            cx = sx0 + 260.0 + i * 480.0
            cy = sy0 + 380.0 + j * 520.0
            B.rect("shop_light", M["downlight"], cx - 60.0, cx + 60.0, cy - 15.0, cy + 15.0, z0 + 329.0, z0 + 330.0,
                   False)
    B.rect("shop_roof", M["membrane"], sx0, sx1, sy0, sy1, zt, zt + 20.0)
    for (a, b, c, d) in ((sx0, sx1, sy0, sy0 + 6.0), (sx0, sx1, sy1 - 6.0, sy1), (sx0, sx0 + 6.0, sy0 + 6.0, sy1 - 6.0),
                         (sx1 - 6.0, sx1, sy0 + 6.0, sy1 - 6.0)):
        B.rect("shop_coping", M["metal_light"], a, b, c, d, zt + 20.0, zt + 26.0)
    # storefront: corner post, fascia on both street faces, see-through glass on a kick plate, mullions, transom
    B.rect("shop_frame", M["metal_dark"], sx1 - t, sx1, sy0, sy0 + t, z0, z0 + 340.0)
    B.rect("shop_fascia", M["metal_dark"], sx0 + t, sx1, sy0, sy0 + t, z0 + 340.0, zt)
    B.rect("shop_fascia", M["metal_dark"], sx1 - t, sx1, sy0 + t, sy1 - t, z0 + 340.0, zt)
    B.rect("shop_kick", M["metal_dark"], sx0 + t, sx1 - t, sy0 + 8.0, sy0 + 16.0, z0, z0 + 30.0)
    B.rect("shop_kick", M["metal_dark"], sx1 - 16.0, sx1 - 8.0, sy0 + t, sy1 - t, z0, z0 + 30.0)
    door0, door1 = (sx0 + sx1) / 2.0 - 90.0, (sx0 + sx1) / 2.0 + 90.0
    B.rect("shop_glass", M["glass_clear"], sx0 + t, door0, sy0 + 10.0, sy0 + 14.0, z0 + 30.0, z0 + 340.0)
    B.rect("shop_glass", M["glass_clear"], door1, sx1 - t, sy0 + 10.0, sy0 + 14.0, z0 + 30.0, z0 + 340.0)
    B.rect("shop_glass", M["glass_clear"], door0, door1, sy0 + 10.0, sy0 + 14.0, z0 + 2.0, z0 + 260.0)
    B.rect("shop_glass", M["glass_clear"], door0, door1, sy0 + 10.0, sy0 + 14.0, z0 + 266.0, z0 + 340.0)
    B.rect("shop_glass", M["glass_clear"], sx1 - 14.0, sx1 - 10.0, sy0 + t, sy1 - t, z0 + 30.0, z0 + 340.0)
    x = sx0 + t + 150.0
    while x < sx1 - t - 60.0:
        if not (door0 - 20.0 < x < door1 + 20.0):
            B.rect("shop_mullion", M["metal_dark"], x - 3.0, x + 3.0, sy0 + 6.0, sy0 + 18.0, z0 + 30.0, z0 + 340.0)
        x += 150.0
    for a in (door0, (door0 + door1) / 2.0 - 3.0, door1 - 6.0):
        B.rect("shop_doorframe", M["metal_dark"], a, a + 6.0, sy0 + 5.0, sy0 + 19.0, z0 + 2.0, z0 + 266.0)
    B.rect("shop_doorframe", M["metal_dark"], door0, door1, sy0 + 5.0, sy0 + 19.0, z0 + 260.0, z0 + 266.0)
    for a in ((door0 + door1) / 2.0 - 22.0, (door0 + door1) / 2.0 + 18.0):
        B.rect("door_handle", M["metal_light"], a, a + 4.0, sy0 - 2.0, sy0 + 5.0, z0 + 80.0, z0 + 190.0, False)
    y = sy0 + t + 150.0
    while y < sy1 - t - 60.0:
        B.rect("shop_mullion", M["metal_dark"], sx1 - 18.0, sx1 - 6.0, y - 3.0, y + 3.0, z0 + 30.0, z0 + 340.0)
        y += 150.0
    B.rect("shop_transom", M["metal_dark"], sx0 + t, door0, sy0 + 6.0, sy0 + 18.0, z0 + 268.0, z0 + 274.0)
    B.rect("shop_transom", M["metal_dark"], door1, sx1 - t, sy0 + 6.0, sy0 + 18.0, z0 + 268.0, z0 + 274.0)
    B.rect("shop_transom", M["metal_dark"], sx1 - 18.0, sx1 - 6.0, sy0 + t, sy1 - t, z0 + 268.0, z0 + 274.0)
    # inside: chillers along the back wall, three shelf runs with goods, a counter by the door
    B.rect("shop_chiller", M["metal_light"], sx0 + 100.0, sx1 - 140.0, sy1 - t - 75.0, sy1 - t, z0 + 2.0, z0 + 215.0)
    B.rect("shop_chiller_glass", M["chiller"], sx0 + 110.0, sx1 - 150.0, sy1 - t - 77.0, sy1 - t - 75.0, z0 + 20.0,
           z0 + 205.0, False)
    for i in range(3):
        cx = sx0 + 330.0 + i * 340.0
        B.rect("shop_shelf", M["white_int"], cx - 30.0, cx + 30.0, sy0 + 420.0, sy1 - t - 180.0, z0 + 2.0, z0 + 155.0)
        for k in range(4):
            zz = z0 + 30.0 + k * 34.0
            for side in (-1.0, 1.0):
                mat = M[("produce_g", "produce_r", "produce_y", "white_int")[(i + k) % 4]]
                B.rect("shop_goods", mat, cx + side * 30.0, cx + side * 42.0, sy0 + 430.0, sy1 - t - 190.0, zz,
                       zz + 22.0)
    B.rect("shop_counter", M["white_int"], sx1 - 420.0, sx1 - 160.0, sy0 + 140.0, sy0 + 210.0, z0 + 2.0, z0 + 100.0)
    B.rect("shop_counter_top", M["black"], sx1 - 425.0, sx1 - 155.0, sy0 + 135.0, sy0 + 215.0, z0 + 100.0, z0 + 104.0)
    B.rect("shop_backwall_light", M["lit_soft"], sx0 + t + 1.0, sx0 + t + 2.0, sy0 + 200.0, sy1 - 200.0, z0 + 230.0,
           z0 + 300.0, False)
    # flat metal canopy over the front, downlights; the name on both fascias
    B.rect("shop_canopy", M["awning"], sx0 + 60.0, sx1 - 20.0, sy0 - 170.0, sy0, z0 + 300.0, z0 + 312.0)
    for k in range(5):
        cx = sx0 + 160.0 + k * (sx1 - sx0 - 300.0) / 4.0
        B.rect("lobby_downlight", M["downlight"], cx - 15.0, cx + 15.0, sy0 - 100.0, sy0 - 70.0, z0 + 299.0,
               z0 + 300.0, False)
    text(f"shop_{len(TEXT_Q)}", name, (sx0 + sx1) / 2.0, sy0 - 1.0, z0 + 395.0, 270.0, 34.0)
    text(f"shop_{len(TEXT_Q)}", name, sx1 + 1.0, (sy0 + sy1) / 2.0, z0 + 395.0, 0.0, 34.0)
    S.clear.claim(sx0 - 10.0, sx1 + 10.0, sy0 - 10.0, sy1 + 10.0, gmin - 30.0, zt + 30.0)     # the shop itself
    S.clear.claim(sx0 + 60.0, sx1 - 20.0, sy0 - 170.0, sy0 - 10.0, z0 + 290.0, z0 + 320.0)    # its canopy
    count("shop")
    log(f"{S.name}: corner shop {name} at ({sx0:.0f}..{sx1:.0f}, {sy0:.0f}..{sy1:.0f}), floor {z0:.0f}")
    return True


# ------------------------------------------------------------------ the open ground round the buildings
def surrounds(S, B, M, K, rng, walls, have_shop, have_row):
    X = lambda u: S.x0 + u         # noqa: E731
    Y = lambda v: S.y0 + v         # noqa: E731
    edge = AREA_U - 40.0
    # shop forecourt, the strip down its east side, the side path from the street to the footpath
    if have_shop:
        S.gpiece(B, "forecourt", M["pavers"], X(SHOP[0]), X(edge), Y(GARDEN_EDGE_V), Y(SHOP[2] - 10.0), 4.0,
                 "shop forecourt")
        S.gpiece(B, "forecourt", M["pavers"], X(SHOP[1] + 10.0), X(edge), Y(SHOP[2] - 10.0), Y(SHOP[3] + 10.0), 4.0,
                 "shop side")
        g = S.spot(X(SHOP[0] + 100.0), X(SHOP[1] + 10.0), Y(140.0), Y(250.0), 95.0, "shop forecourt furniture")
        if g is not None:
            bench(B, M, X(SHOP[0] + 200.0), Y(200.0), g + 4.0, 270.0)
            for k in range(3):                       # bike hoops, clear of the door (shop centre +-90)
                hx = X(SHOP[0] + 420.0 + k * 70.0)
                B.cyl("bike_hoop", M["metal_light"], hx - 30.0, Y(200.0), g, g + 80.0, 3.0)
                B.cyl("bike_hoop", M["metal_light"], hx + 30.0, Y(200.0), g, g + 80.0, 3.0)
                B.rect("bike_hoop_top", M["metal_light"], hx - 33.0, hx + 33.0, Y(197.0), Y(203.0), g + 80.0, g + 86.0)
            for px in (SHOP[1] - 160.0, SHOP[1] - 40.0):
                B.rect("planter", M["render_grey"], X(px) - 45.0, X(px) + 45.0, Y(150.0), Y(240.0), g + 4.0, g + 70.0)
                B.ell("shrub", M["hedge"], X(px), Y(195.0), g + 85.0, 40.0, 40.0, 32.0)
        zl = S.gpiece(B, "lawn", M["lawn"], X(SHOP[0]), X(edge), Y(SHOP[3] + 10.0), Y(FOOTPATH[0]), 2.0,
                      "lawn behind the shop")
        if zl is not None:
            tx, ty = X((SHOP[0] + edge) / 2.0), Y((SHOP[3] + FOOTPATH[0]) / 2.0)
            if S.fits(tx - 40.0, tx + 40.0, ty - 40.0, ty + 40.0, zl, zl + 300.0, "tree behind the shop"):
                tree(B, K, M, rng, tx, ty, zl, rng.uniform(650.0, 800.0), SP_STREET)
                S.clear.claim(tx - 40.0, tx + 40.0, ty - 40.0, ty + 40.0, zl, zl + 300.0)
    if have_row:
        u_end = TH_ROW_U0 + TH_N * TH_W
        S.gpiece(B, "side_path", M["walk_y"], X(u_end + 20.0), X(SHOP[0] - 10.0), Y(GARDEN_EDGE_V), Y(FOOTPATH[0]),
                 3.0, "side path")
    if not walls:
        return                  # no apartment block here (skipped): no footpath to its gate, no grounds round it
    # the lit footpath between the gardens and the courtyard block, out to the east street
    zf = S.gpiece(B, "footpath", M["walk_x"], X(TH_ROW_U0), X(edge), Y(FOOTPATH[0]), Y(FOOTPATH[1] - 10.0), 3.0,
                  "footpath")
    u = TH_ROW_U0 + 400.0
    while zf is not None and u < edge - 200.0:
        if not (GATE[0] - 100.0 < u < GATE[1] + 100.0):
            bollard(B, M, X(u), Y(FOOTPATH[0] + 40.0), zf)   # on the footpath, inside its checked volume
        u += 800.0
    ax0, ax1, ay0, ay1 = APT
    # forecourts at the two lobbies (walls 5 and 6)
    fore = []                                         # (side, x0, x1, y0, y1)
    for idx in (5, 6):
        w, lobby, nb = walls[idx]
        if not lobby:
            continue
        bw = (w.L - 2 * PWE - (nb - 1) * PW) / nb
        lu0 = PWE + lobby[0] * (bw + PW) - 60.0
        lu1 = PWE + lobby[1] * (bw + PW) + bw + 60.0
        if idx == 5:
            fore.append(("east", X(ax1 + 10.0), X(edge), Y(ay0) + lu0, Y(ay0) + lu1))
        else:
            fore.append(("north", X(ax1) - lu1, X(ax1) - lu0, Y(ay1 + 10.0), Y(AREA_V - 40.0)))
    for (_side, a, b, c, d) in fore:
        S.gpiece(B, "forecourt", M["pavers"], a, b, c, d, 4.0, "lobby forecourt")
    # east front zone: foundation bed, lawn, street trees; north front zone: the same with columnar trees
    zones = [("east", (ax1 + 10.0, edge, FOOTPATH[1], ay1 + 10.0)), ("north", (ax0 - 10.0, edge, ay1 + 10.0,
                                                                              AREA_V - 40.0))]
    for zname, (u0, u1, v0, v1) in zones:
        # the zone's ground in pieces round its lobby forecourt (cut along y on the east, along x on the north)
        cuts = sorted((c, d) if zname == "east" else (a, b) for (side, a, b, c, d) in fore if side == zname)
        if zname == "east":
            pieces, cur = [], Y(v0)
            for c, d in cuts:
                if c > cur:
                    pieces.append((X(u0), X(u1), cur, c))
                cur = max(cur, d)
            if cur < Y(v1):
                pieces.append((X(u0), X(u1), cur, Y(v1)))
        else:
            pieces, cur = [], X(u0)
            for a, b in cuts:
                if a > cur:
                    pieces.append((cur, a, Y(v0), Y(v1)))
                cur = max(cur, b)
            if cur < X(u1):
                pieces.append((cur, X(u1), Y(v0), Y(v1)))
        for (a, b, c, d) in pieces:
            if zname == "east":
                bed = (a, a + 110.0, c, d)
                lawn = (a + 110.0, b, c, d)
            else:
                bed = (a, b, c, c + 110.0)
                lawn = (a, b, c + 110.0, d)
            zb = S.gpiece(B, "bed", M["soil"], *bed, 1.5, f"{zname} foundation bed")
            if zb is not None:
                shrub_row(B, M, rng, *bed, zb, tall=True)
            zl = S.gpiece(B, "lawn", M["lawn"], *lawn, 2.0, f"{zname} lawn")
            if zl is None:
                continue
            if zname == "east":
                y = c + 450.0
                while y < d - 300.0:
                    tx = X(edge - 380.0)
                    if S.fits(tx - 40.0, tx + 40.0, y - 40.0, y + 40.0, zl, zl + 300.0, "east street tree"):
                        tree(B, K, M, rng, tx, y, zl, rng.uniform(760.0, 900.0), SP_STREET)
                        S.clear.claim(tx - 40.0, tx + 40.0, y - 40.0, y + 40.0, zl, zl + 300.0)
                    y += 900.0
            else:
                x = a + 450.0
                while x < b - 300.0:
                    ty = Y(AREA_V - 300.0)
                    if S.fits(x - 40.0, x + 40.0, ty - 40.0, ty + 40.0, zl, zl + 300.0, "north street tree"):
                        tree(B, K, M, rng, x, ty, zl, rng.uniform(720.0, 860.0), SP_COLUMN)
                        S.clear.claim(x - 40.0, x + 40.0, ty - 40.0, ty + 40.0, zl, zl + 300.0)
                    x += 800.0
    # west strip, next to job 24's third: a tall clipped hedge screen on a bed, lawn up to the facade lip
    zb = S.gpiece(B, "bed", M["soil"], X(40.0), X(160.0), Y(FOOTPATH[1]), Y(AREA_V - 40.0), 1.5, "west hedge bed")
    if zb is not None:
        B.rect("hedge_clipped", M["hedge"], X(50.0), X(150.0), Y(FOOTPATH[1]) + 10.0, Y(AREA_V - 50.0), zb, zb + 180.0)
    S.gpiece(B, "lawn", M["lawn"], X(160.0), X(ax0 - 10.0), Y(FOOTPATH[1]), Y(AREA_V - 40.0), 2.0, "west lawn")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")
    clear = CC.Clearance(own_prefix=P, log=log)
    growth = [b for b in CP.blocks() if CP.ZONE.get(b) == "growth"]
    blocks = []
    for b in growth:
        if b == DP.CONF_CENTER_BLOCK:
            log(f"{b}: skipped, job 63's conference center block (district_plan.CONF_CENTER_BLOCK) since Dec 12")
            continue
        ng, how = needs_grading(b, clear)
        if ng:
            log(f"{b}: skipped, needs grading ({how})")
            continue
        log(f"{b}: flat ({how}); building on its front two thirds")
        blocks.append(b)
    M = build_materials()
    K = tree_kit()
    CK = car_kit()
    B = Batch()
    for name in blocks:
        signs = find_signs(name)
        log(f"{name}: growth sign(s) kept 10 m clear: " + (", ".join(lab for _, lab in signs) or
                                                           "none found (nothing to keep clear; the PC checks)"))
        S = Site(name, clear, signs)
        B.keep.extend(k[:4] for k in S.keep)
        rng = random.Random(OP.seed(name) + 3030)
        apt_name, shop_name = NAMES.get(name, NAME_FALLBACK)
        walls = None
        for what, fn in (("apartments", lambda: build_apartments(S, B, M, K, rng, apt_name)),
                         ("townhouses", lambda: build_townhouses(S, B, M, K, CK, rng)),
                         ("shop", lambda: build_shop(S, B, M, rng, shop_name))):
            try:
                r = fn()
                if what == "apartments":
                    walls = r or None
                elif what == "townhouses":
                    have_row = bool(r)
                else:
                    have_shop = bool(r)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED {name} {what}: {e}\n{traceback.format_exc()[-1500:]}")
                if what == "townhouses":
                    have_row = False
                elif what == "shop":
                    have_shop = False
        try:
            surrounds(S, B, M, K, rng, walls, have_shop, have_row)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {name} surrounds: {e}\n{traceback.format_exc()[-1500:]}")
    B.flush()
    flush_texts()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
