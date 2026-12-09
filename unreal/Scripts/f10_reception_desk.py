"""Three-quarter-circle reception booth on floor 10 (job f10_reception_desk).

Ryan: "Can we remove the current receptionist desk and replace it with a 3 quarter circle desk/booth with the chair in the middle. And have it placed in the middle of where the two walkways come together. Then remove the FLY logo and the black wall/partition it is on. This will leave that little area a waiting area."

What it builds (level Floor1, floor top z 3, units are cm, z is up), centred on (-892, -437)
where the front hall (x -1060..-725, along y) meets the main walk from +x (y -685..-190):
- A 270-degree booth, opening facing west (-x, toward the waiting-area room), outer radius 105.
  Every ring layer is ONE smooth static mesh (GeometryScript: a 270-degree annulus-sector outline,
  129 points per arc, extruded and saved under /Game/Reception/), not straight segments:
    SM_Recp_Plinth  dark recessed kick plinth, 8 cm high, set back 5 cm from the front face
    SM_Recp_Reveal  thin brushed-brass reveal line between the plinth and the wood front
    SM_Recp_Front   walnut body / front panel, floor+8 up to the underside of the top
    SM_Recp_Top     polished light stone counter top, 4 cm slab, top 110 cm above the floor,
                    3.5 cm overhang on the outer edge, the inner edge and both ends. Its section is
                    revolved (not extruded) so the long edges are eased: 1.4 cm radius on the
                    upper outer edge. Falls back to the plain extruded slab if the revolve fails.
    SM_Recp_EndN/S  stone waterfall end panels: the top's stone turned down to the floor at both
                    open ends of the ring, flush with the top on three sides, so no cut face shows
    SM_Recp_Work    lower work surface inside the booth, top 75 cm above the floor
    SM_Recp_LED     thin warm emissive strip under the outer top lip (no light actor)
- Final pass (Dec 9), the materials are procedural, from world position, so nothing stretches or
  smears round the curve and the pattern runs on from one piece to the next:
    M_Recp_Wood     quarter-sawn walnut veneer: tight straight vertical grain lines (0.4 to 3 cm
                    apart), two close tones, a gentle tone drift, faint leaf seams every 60 cm,
                    satin (roughness about 0.6)
    M_Recp_Stone    warm white polished stone with faint soft grey veining, roughness 0.12
- The task-chair mesh (read from furn_263, or from recp_chair on a re-run) at the centre facing
  east; the monitor mesh (from furn_264 / recp_monitor) on the east stretch of the work surface,
  turned so the screen is square to the chair and placed from its real vertices: base fully on the
  work surface, nothing through the counter top. A slim keyboard (base and key field) in front of
  it on the chair's centre line and a mouse to its right. A small lamp on the counter top near
  the north end (LAMP = False leaves it out).
- Removes: furn_262_counter, furn_263_kt.furn.chair.task, furn_264_kt.furn.monitor.office,
  brand_FLY_0_panel, brand_FLY_0_logo, fly_lobby_spot.
Labels start with recp_, folder Floor1/Reception. Materials are /Game/Reception/M_Recp_*.
Safe to re-run: destroys every recp_* actor first, overwrites the SM_Recp_* / M_Recp_* assets.

Run in the live editor (Bridget runs it; this script never saves):
    py "Scripts/f10_reception_desk.py"
"""

import math
import os

import unreal

P = "recp_"
FOLDER = "Floor1/Reception"
MATS = "/Game/Reception"
CUBE = "/Engine/BasicShapes/Cube"

CX, CY = -892.0, -437.0     # booth centre, middle of where the walkways meet
FZ = 3.0                    # hall floor top
ARC0, SWEEP = 225.0, 270.0  # arc runs 225 -> 495 (= 135); the 90-degree gap faces west
NARC = 128                  # steps per arc (129 points, 2.1 degrees each)

R_OUT = 105.0               # outer edge of the counter top
OVERHANG = 3.5              # top past the body, outside, inside and at both ends
R_BODY_OUT = R_OUT - OVERHANG   # 101.5 wood front face
R_BODY_IN = 76.0                # inside face of the body
R_TOP_IN = R_BODY_IN - OVERHANG  # 72.5
R_WORK_IN = 38.0            # inner edge of the lower work surface (chair sits inside this)
PLINTH_H = 8.0
TOP_Z = FZ + 110.0          # counter top surface
TOP_T = 4.0                 # quartz slab thickness
WORK_Z = FZ + 75.0          # work surface top
WORK_T = 4.0

# ---- look, all in one place so it can be tuned without reading the rest.
# The hall lighting is hot: a base colour of 0.33 rendered as pale peach, so these are kept low.
WOOD_DARK = (0.078, 0.037, 0.017)    # walnut, the darker grain lines (close to the light tone: low contrast)
WOOD_LIGHT = (0.128, 0.061, 0.029)   # walnut, the lighter grain lines
WOOD_ROUGH = (0.56, 0.64)            # satin: light lines .. dark lines
GRAIN_Z = 0.010                      # z squeeze of the grain noise: lines about 100x longer than wide
GRAIN_WARP = 0.25                    # cm the lines wander sideways (0 = ruler straight)
GRAIN_LINES = ((2.4, 0.7), (1.0, 1.5), (0.33, 1.0))   # (noise scale ~ 1 / spacing in cm, weight)
WOOD_DRIFT = 0.45                    # weight of the slow large-scale tone drift
WOOD_LEAVES = 8                      # veneer leaves round the arc (8 = about 60 cm each on the front face)
WOOD_LEAF_STEP = 0.10                # tone step from leaf to leaf
WOOD_SEAM, WOOD_SEAM_CM = 0.5, 0.45  # seam darkness (0 = none) and half width in cm
STONE_LO = (0.62, 0.60, 0.57)        # warm white stone, cloudy between these two
STONE_HI = (0.74, 0.725, 0.69)
STONE_ROUGH = 0.12
# vein layers: noise scale, sharpness k, power p, strength, colour. Low strength = faint.
STONE_VEINS = ((0.005, 7.0, 2.0, 0.28, (0.46, 0.46, 0.455)),      # broad soft grey drifts
               (0.011, 40.0, 3.0, 0.42, (0.36, 0.36, 0.355)),     # a few thin soft veins
               (0.030, 90.0, 3.0, 0.16, (0.44, 0.44, 0.435)))     # faint hairlines
REVEAL = "brass"                     # "brass", "black" or "" (no reveal line)
LAMP = True                          # small lamp on the counter top
LAMP_ANGLE = 117.0                   # where on the ring (0 = east, 90 = north; the ends are at 135 / 225)
MON_FLIP = False                     # True turns the monitor half a turn if its back faces the chair
KB_DEPTH, KB_WIDTH = 11.5, 40.0

REMOVES = ("furn_262_counter", "furn_263_kt.furn.chair.task", "furn_264_kt.furn.monitor.office",
           "brand_FLY_0_panel", "brand_FLY_0_logo", "fly_lobby_spot")

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
GSP = unreal.GeometryScript_Primitives
GSQ = unreal.GeometryScript_MeshQueries
L = []
touched = []


# ------------------------------------------------------------------ materials
def material(name):
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(
        name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    return m


def node(m, cls, x, y, **props):
    n = mel.create_material_expression(m, cls, x, y)
    for k, v in props.items():
        n.set_editor_property(k, v)
    return n


def const(m, v, x, y):
    return node(m, unreal.MaterialExpressionConstant, x, y, r=v)


def vec(m, rgb, x, y):
    return node(m, unreal.MaterialExpressionConstant3Vector, x, y,
                constant=unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))


def op(m, cls, a, b, x, y, pa="A", pb="B"):
    n = node(m, cls, x, y)
    mel.connect_material_expressions(a, "", n, pa)
    mel.connect_material_expressions(b, "", n, pb)
    return n


def one(m, cls, src, x, y):
    n = node(m, cls, x, y)
    mel.connect_material_expressions(src, "", n, "")
    return n


def lerp(m, a, b, alpha, x, y):
    n = node(m, unreal.MaterialExpressionLinearInterpolate, x, y)
    for src, pin in ((a, "A"), (b, "B"), (alpha, "Alpha")):
        mel.connect_material_expressions(src, "", n, pin)
    return n


def noise(m, x, y, scale, levels, lo, hi, turb, pos):
    n = node(m, unreal.MaterialExpressionNoise, x, y, scale=scale, levels=levels, output_min=lo, output_max=hi,
             turbulence=turb, quality=2, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_ALU)
    # the pin is named "World Position"; "Position" connects nothing and fails silently
    if not mel.connect_material_expressions(pos, "", n, "World Position"):
        raise RuntimeError("f10_reception_desk: noise position input not connected")
    return n


def ridge(m, src, k, p, x, y):
    """1 - |n| * k, clamped, to the power p: a line where the noise crosses zero (small k = wide and soft)."""
    mul = op(m, unreal.MaterialExpressionMultiply, one(m, unreal.MaterialExpressionAbs, src, x, y),
             const(m, k, x, y + 80), x + 120, y)
    sat = one(m, unreal.MaterialExpressionSaturate, one(m, unreal.MaterialExpressionOneMinus, mul, x + 240, y),
              x + 360, y)
    return op(m, unreal.MaterialExpressionPower, sat, const(m, p, x + 360, y + 80), x + 480, y, "Base", "Exp")


def wood_material(name):
    """Quarter-sawn walnut veneer from world position. Nothing depends on UVs, so nothing stretches.

    The grain noise is sampled at (x, y, z * GRAIN_Z): tight, straight vertical lines at three spacings
    (about 0.4, 1 and 3 cm), barely warped. A slow drift and a small step per veneer leaf shift the tone
    a little; a faint dark seam separates the leaves, WOOD_LEAVES of them round the 270-degree arc.
    All of it picks between two close tones, so the contrast stays low. Satin, no metal."""
    m = material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -3000, 0)
    warp = op(m, unreal.MaterialExpressionMultiply, noise(m, -2800, 300, 0.02, 1, -1.0, 1.0, False, wp),
              const(m, GRAIN_WARP, -2800, 480), -2550, 300)
    pos = op(m, unreal.MaterialExpressionAdd,
             op(m, unreal.MaterialExpressionMultiply, wp, vec(m, (1.0, 1.0, GRAIN_Z), -2800, 120), -2550, 0),
             warp, -2350, 100)
    # alpha = 0.5 + sum((layer - 0.5) * weight)
    total, bias, y = None, 0.5, -700
    layers = [(noise(m, -2100, y + 260 * i, sc, 1, 0.0, 1.0, False, pos), w) for i, (sc, w) in enumerate(GRAIN_LINES)]
    drift_pos = op(m, unreal.MaterialExpressionMultiply, wp, vec(m, (1.0, 1.0, 0.3), -2800, 700), -2550, 700)
    layers.append((noise(m, -2100, 300, 0.018, 2, 0.0, 1.0, False, drift_pos), WOOD_DRIFT))   # about 55 cm

    # veneer leaves: angle round the booth centre -> leaf number and place across the leaf (0..1)
    seam = None
    try:
        xy = node(m, unreal.MaterialExpressionComponentMask, -2800, 950, r=True, g=True, b=False, a=False)
        mel.connect_material_expressions(wp, "", xy, "")
        rel = op(m, unreal.MaterialExpressionSubtract, xy,
                 node(m, unreal.MaterialExpressionConstant2Vector, -2800, 1080, r=CX, g=CY), -2600, 950)
        cx_, cy_ = (node(m, unreal.MaterialExpressionComponentMask, -2450, 950 + 110 * i, r=i == 0, g=i == 1,
                         b=False, a=False) for i in range(2))
        for c in (cx_, cy_):
            mel.connect_material_expressions(rel, "", c, "")
        ang = node(m, unreal.MaterialExpressionArctangent2Fast, -2300, 980)
        if not (mel.connect_material_expressions(cy_, "", ang, "Y")
                and mel.connect_material_expressions(cx_, "", ang, "X")):
            raise RuntimeError("angle inputs not connected")
        leaf_rad = math.radians(SWEEP / WOOD_LEAVES)
        # t = (angle - arc start) / leaf angle; the jump of atan2 at 180 degrees is in the open gap
        t = op(m, unreal.MaterialExpressionAdd,
               op(m, unreal.MaterialExpressionMultiply, ang, const(m, 1.0 / leaf_rad, -2300, 1100), -2150, 980),
               const(m, -math.radians(ARC0 - 360.0) / leaf_rad, -2150, 1100), -2000, 980)
        f = one(m, unreal.MaterialExpressionFrac, t, -1850, 920)
        # per-leaf tone step: a different fixed fraction for each leaf number
        step = one(m, unreal.MaterialExpressionFrac,
                   op(m, unreal.MaterialExpressionMultiply, one(m, unreal.MaterialExpressionFloor, t, -1850, 1060),
                      const(m, 0.6180339, -1850, 1160), -1700, 1060), -1550, 1060)
        layers.append((step, WOOD_LEAF_STEP))
        # seam: 1 at the joint, falling to 0 over WOOD_SEAM_CM either side (measured on the front face)
        edge = op(m, unreal.MaterialExpressionMin, f, one(m, unreal.MaterialExpressionOneMinus, f, -1700, 860),
                  -1550, 900)
        k = (R_BODY_OUT * leaf_rad) / WOOD_SEAM_CM
        seam = one(m, unreal.MaterialExpressionSaturate,
                   one(m, unreal.MaterialExpressionOneMinus,
                       op(m, unreal.MaterialExpressionMultiply, edge, const(m, k, -1550, 1000), -1400, 900),
                       -1250, 900), -1100, 900)
        L.append(f"M_Recp_Wood: {WOOD_LEAVES} veneer leaves, {R_BODY_OUT * leaf_rad:.1f} cm each on the front face")
    except Exception as e:  # noqa: BLE001
        seam = None
        L.append(f"M_Recp_Wood: veneer leaf seams left out ({e}) -- CHECK")

    for src, w in layers:
        term = op(m, unreal.MaterialExpressionMultiply, src, const(m, w, -1500, y + 90), -1350, y)
        total = term if total is None else op(m, unreal.MaterialExpressionAdd, total, term, -1150, y)
        bias -= 0.5 * w
        y += 200
    alpha = one(m, unreal.MaterialExpressionSaturate,
                op(m, unreal.MaterialExpressionAdd, total, const(m, bias, -1000, 150), -900, 0), -750, 0)
    col = lerp(m, vec(m, WOOD_DARK, -750, -300), vec(m, WOOD_LIGHT, -750, -180), alpha, -550, -200)
    if seam is not None:
        col = lerp(m, col, vec(m, tuple(c * 0.45 for c in WOOD_DARK), -550, -400),
                   op(m, unreal.MaterialExpressionMultiply, seam, const(m, WOOD_SEAM, -550, 1000), -400, 900),
                   -300, -200)
    rgh = lerp(m, const(m, WOOD_ROUGH[1], -750, 250), const(m, WOOD_ROUGH[0], -750, 330), alpha, -550, 250)
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(rgh, "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0, -550, 450), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def stone_material(name):
    """Polished warm-white stone from world position: a cloudy base between STONE_LO and STONE_HI, then the
    STONE_VEINS layers on a sheared, slowly warped position, so the few veins drift on a diagonal and fade in
    and out. Grey only, low strength, no metal."""
    m = material(name)
    wp = node(m, unreal.MaterialExpressionWorldPosition, -3000, 0)
    mx, my, mz = (node(m, unreal.MaterialExpressionComponentMask, -2800, 120 * i, r=i == 0, g=i == 1, b=i == 2)
                  for i in range(3))
    for c in (mx, my, mz):
        mel.connect_material_expressions(wp, "", c, "")
    u = op(m, unreal.MaterialExpressionAdd,
           op(m, unreal.MaterialExpressionMultiply, mx, const(m, 1.0, -2700, 0), -2600, 0),
           op(m, unreal.MaterialExpressionMultiply, op(m, unreal.MaterialExpressionAdd, my, mz, -2700, 200),
              const(m, 0.6, -2700, 300), -2600, 200), -2450, 0)
    v = op(m, unreal.MaterialExpressionSubtract, op(m, unreal.MaterialExpressionAdd, mz, my, -2700, 400),
           op(m, unreal.MaterialExpressionMultiply, mx, const(m, 0.3, -2700, 500), -2600, 500), -2450, 400)
    pos = op(m, unreal.MaterialExpressionAppendVector,
             op(m, unreal.MaterialExpressionAppendVector, u, v, -2300, 100), mz, -2150, 150)
    warp = noise(m, -2000, 400, 0.004, 3, -1.0, 1.0, False, pos)
    pos_w = op(m, unreal.MaterialExpressionAdd, pos,
               op(m, unreal.MaterialExpressionMultiply, warp, const(m, 45.0, -1900, 520), -1800, 450), -1650, 150)
    cloud = noise(m, -1500, -600, 0.008, 3, 0.0, 1.0, False, pos_w)
    col = lerp(m, vec(m, STONE_LO, -1300, -700), vec(m, STONE_HI, -1300, -640), cloud, -1100, -600)
    y = -300
    for scale, k, p, strength, rgb in STONE_VEINS:
        r = ridge(m, noise(m, -1500, y, scale, 3, -1.0, 1.0, False, pos_w), k, p, -1350, y)
        fade = noise(m, -1500, y + 120, scale * 0.35, 2, 0.1, 1.2, False, pos)      # veins come and go
        al = one(m, unreal.MaterialExpressionSaturate,
                 op(m, unreal.MaterialExpressionMultiply,
                    op(m, unreal.MaterialExpressionMultiply, r, const(m, strength, -800, y + 80), -700, y),
                    fade, -600, y), -450, y)
        col = lerp(m, col, vec(m, rgb, -450, y + 60), al, -300, y)
        y += 320
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    mel.connect_material_property(const(m, STONE_ROUGH, -300, 900), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(const(m, 0.0, -300, 1000), "", MP.MP_METALLIC)
    mel.recompile_material(m)
    return m


def find_wood_textures():
    """Log any wood texture already in the project (asset registry only, nothing is loaded)."""
    try:
        reg = unreal.AssetRegistryHelpers.get_asset_registry()
        hits = []
        for d in reg.get_assets_by_path("/Game", recursive=True):
            name = str(d.asset_name)
            if any(k in name.lower() for k in ("wood", "walnut", "oak")) \
                    and str(d.asset_class_path.asset_name) == "Texture2D":
                hits.append(f"{d.package_name}")
        L.append(f"wood textures in /Game: {len(hits)}" + (": " + ", ".join(sorted(hits)[:12]) if hits else "")
                 + ". Not used: the walnut is procedural from world position, so it cannot stretch on the curve")
    except Exception as e:  # noqa: BLE001
        L.append(f"wood texture search skipped ({e})")


def flat(name, rgb, rough, metal=0.0, emissive=0.0):
    """A plain material in /Game/Reception, rebuilt on every run."""
    m = unreal.load_asset(f"{MATS}/{name}") or tools.create_asset(
        name, MATS, unreal.Material, unreal.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    for v, prop, y in ((rough, MP.MP_ROUGHNESS, 150), (metal, MP.MP_METALLIC, 250)):
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, y)
        k.set_editor_property("r", v)
        mel.connect_material_property(k, "", prop)
    if emissive:
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 400)
        k.set_editor_property("r", emissive)
        mul = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -200, 350)
        mel.connect_material_expressions(c, "", mul, "A")
        mel.connect_material_expressions(k, "", mul, "B")
        mel.connect_material_property(mul, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def sector(r0, r1, ext_cm=0.0, span=None, n=NARC):
    """Outline of the 270-degree annulus sector r0..r1 around (0, 0): outer arc, then inner arc reversed.

    ext_cm lengthens (+) or shortens (-) both ends, measured along the mid radius.
    span=(a0, a1) in degrees gives another piece of the ring instead (the end panels)."""
    ext = math.degrees(ext_cm / ((r0 + r1) / 2.0))
    a0, a1 = span if span else (ARC0 - ext, ARC0 + SWEEP + ext)
    angs = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return ([(r1 * math.cos(t), r1 * math.sin(t)) for t in angs]
            + [(r0 * math.cos(t), r0 * math.sin(t)) for t in reversed(angs)])


def orientation(dm):
    """+1 / -1 from the signed volume (the area is always positive, so any negative value is the volume)."""
    res = unreal.GeometryScript_MeshQueries.get_mesh_volume_area(dm)
    vals = [float(v) for v in (res if isinstance(res, (tuple, list)) else (res,))]
    return -1 if min(vals) < 0 else 1


def extrude(pts, height):
    dm = unreal.DynamicMesh()
    GSP.append_simple_extrude_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(),
                                      [unreal.Vector2D(x, y) for x, y in pts], height, 0, True)
    return dm


_ref = [None]


def facing_out(dm):
    """True when dm is wound the same way as an engine box (faces outward); None when it can't be checked."""
    try:
        if _ref[0] is None:
            box = unreal.DynamicMesh()
            GSP.append_box(box, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform())
            _ref[0] = orientation(box)
        return orientation(dm) == _ref[0]
    except Exception as e:  # noqa: BLE001
        L.append(f"winding not checked ({e})")
        return None


def split_normals(dm):
    """Smooth along the curve, hard at the edges. Returns True when the mesh carries its own normals."""
    lib = getattr(unreal, "GeometryScript_Normals", None)
    if lib is None or not hasattr(lib, "compute_split_normals"):
        return False
    try:
        so = unreal.GeometryScriptSplitNormalsOptions()
        so.set_editor_property("split_by_opening_angle", True)
        so.set_editor_property("opening_angle_deg", 30.0)
        so.set_editor_property("split_by_face_group", False)
        lib.compute_split_normals(dm, so, unreal.GeometryScriptCalculateNormalsOptions())
        return True
    except Exception as e:  # noqa: BLE001
        L.append(f"compute_split_normals failed, asset build recomputes normals ({e})")
        return False


def setp(obj, name, value):
    try:
        obj.set_editor_property(name, value)
    except Exception:  # noqa: BLE001
        pass


def save_mesh(dm, name, own_normals):
    """Write dm to /Game/Reception/<name>: overwrite in place when it exists, else create. Never saves."""
    path = f"{MATS}/{name}"
    eal = unreal.EditorAssetLibrary
    if eal.does_asset_exist(path):
        sm = unreal.load_asset(path)
        try:
            co = unreal.GeometryScriptCopyMeshToAssetOptions()
            setp(co, "enable_recompute_normals", not own_normals)
            setp(co, "enable_recompute_tangents", True)
            setp(co, "replace_materials", False)
            setp(co, "emit_transaction", False)
            res = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(
                dm, sm, co, unreal.GeometryScriptMeshWriteLOD())
            if isinstance(sm, unreal.StaticMesh) and "SUCCESS" in str(res).upper():
                return sm, "overwritten"
            L.append(f"{name}: overwrite gave {res}, deleting and making it again")
        except Exception as e:  # noqa: BLE001
            L.append(f"{name}: overwrite failed ({e}), deleting and making it again")
        sm = None
        if not eal.delete_asset(path):
            raise RuntimeError(f"f10_reception_desk: could not replace existing asset {path}")
    opts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    setp(opts, "enable_collision", True)
    setp(opts, "collision_mode", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    setp(opts, "enable_recompute_normals", not own_normals)
    setp(opts, "enable_recompute_tangents", True)
    res = unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, path, opts)
    sm = res[0] if isinstance(res, (tuple, list)) else res
    if not isinstance(sm, unreal.StaticMesh):
        raise RuntimeError(f"f10_reception_desk: mesh {path} not made: {res}")
    return sm, "created"


def corner(cx, cy, r, d0, d1, n=6):
    return [(cx + r * math.cos(math.radians(d0 + (d1 - d0) * i / n)),
             cy + r * math.sin(math.radians(d0 + (d1 - d0) * i / n))) for i in range(n + 1)]


def eased_top(r0, r1, thick, ext_cm):
    """The counter top as a revolved section (x = radius, y = height) with eased long edges, or None.

    The result is checked against the box the 270-degree slab must fill, so a wrong sweep direction or
    radius convention can never get through: anything that does not match falls back to the extrude."""
    mid = (r0 + r1) / 2.0
    ext = math.degrees(ext_cm / mid)
    a0, sweep = ARC0 - ext, SWEEP + 2.0 * ext
    rt, rb, ri = 1.4, 0.6, 0.6      # upper outer edge, lower outer edge, both inner edges
    prof = (corner(r0 + ri, ri, ri, 180.0, 270.0, 3) + corner(r1 - rb, rb, rb, 270.0, 360.0, 3)
            + corner(r1 - rt, thick - rt, rt, 0.0, 90.0, 6) + corner(r0 + ri, thick - ri, ri, 90.0, 180.0, 3))
    want = (r1 * math.cos(math.radians(a0)), r1, -r1, r1, 0.0, thick)   # x0 x1 y0 y1 z0 z1
    tries = 0
    for rel in (True, False):                 # section given relative to Radius, or absolute with Radius 0
        base = [((x - mid) if rel else x, y) for x, y in prof]
        for off in (a0, a0 + sweep, -a0, -(a0 + sweep)):
            for rev in (False, True):
                for poly in (base, base[::-1]):
                    tries += 1
                    dm = unreal.DynamicMesh()
                    ro = unreal.GeometryScriptRevolveOptions()
                    ro.set_editor_property("revolve_degrees", sweep)
                    ro.set_editor_property("degree_offset", off)
                    ro.set_editor_property("reverse_direction", rev)
                    GSP.append_revolve_polygon(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(),
                                               [unreal.Vector2D(x, y) for x, y in poly], ro,
                                               mid if rel else 0.0, NARC)
                    b = GSQ.get_mesh_bounding_box(dm)
                    got = (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z)
                    if max(abs(g - w) for g, w in zip(got, want)) > 0.5:
                        break                 # wrong place: the reversed section would be no better
                    if facing_out(dm) is False:
                        continue              # right place, inside out: try the reversed section
                    L.append(f"top: revolved section with eased edges (upper outer radius {rt}), try {tries}: "
                             f"{'relative' if rel else 'absolute'} section, offset {off:.2f}, reversed {rev}")
                    return dm
    L.append(f"top: no revolve matched the slab's box in {tries} tries, plain extruded slab used "
             f"-- CHECK: square top edges")
    return None


def ring(label, name, mat, r0, r1, z0, z1, ext_cm=0.0, span=None, n=NARC, dm=None):
    """One smooth ring layer: one static mesh asset, one actor at the booth centre.

    dm: a mesh already built for this layer (the revolved top); otherwise the sector is extruded."""
    pts = sector(r0, r1, ext_cm, span, n)
    if dm is not None:
        ok = facing_out(dm)
    else:
        dm = extrude(pts, z1 - z0)
        ok = facing_out(dm)
        if ok is False:             # wound the wrong way round: the faces would point inward
            dm = extrude(pts[::-1], z1 - z0)
            ok = facing_out(dm)
    own = split_normals(dm)
    sm, how = save_mesh(dm, name, own)
    a = eas.spawn_actor_from_object(sm, unreal.Vector(CX, CY, z0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    a.static_mesh_component.set_material(0, mat)
    touched.append(a)
    L.append(f"{P + label}: {name} {how}, {len(pts)} outline points, r {r0}..{r1}, z {z0}..{z1}, "
             f"normals {'split 30deg' if own else 'recomputed by the asset build'}, faces out: {ok}")
    return a


def bounds(a):
    origin, extent = a.get_actor_bounds(False)[:2]
    return origin, extent


def ground(a, bottom_z):
    """Drop an actor so its bounds bottom sits at bottom_z (mesh origins vary)."""
    try:
        origin, extent = a.get_actor_bounds(False)[:2]
        loc = a.get_actor_location()
        a.set_actor_location(unreal.Vector(loc.x, loc.y, loc.z + (bottom_z - (origin.z - extent.z))),
                             False, False)
    except Exception:  # noqa: BLE001
        L.append(f"{a.get_actor_label()}: could not ground, left at spawn height")


def mesh_of(actor):
    comp = None
    try:
        comp = actor.get_component_by_class(unreal.StaticMeshComponent)
    except Exception:  # noqa: BLE001
        comp = None
    if comp is None:
        comp = getattr(actor, "static_mesh_component", None)
    if comp is None:
        return None
    try:
        return comp.get_static_mesh()
    except Exception:  # noqa: BLE001
        pass
    return getattr(comp, "static_mesh", None)


def prim(label, mesh, x, y, z, scale, mat, yaw=0.0):
    """A small piece from an engine shape or one of our meshes, centre at (x, y, z)."""
    a = eas.spawn_actor_from_object(mesh, unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_scale3d(unreal.Vector(scale[0], scale[1], scale[2]))
    a.static_mesh_component.set_material(0, mat)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    touched.append(a)
    return a


def mesh_points(sm):
    """Every vertex of a static mesh in its own space, or [] when it can't be read."""
    try:
        dm = unreal.DynamicMesh()
        au = unreal.GeometryScript_AssetUtils
        args = (sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
        try:
            au.copy_mesh_from_static_mesh(*args)
        except Exception:  # noqa: BLE001
            au.copy_mesh_from_static_mesh_v2(*args)
        out = []
        for i in range(int(GSQ.get_vertex_count(dm))):
            res = GSQ.get_vertex_position(dm, i)
            v = res[0] if isinstance(res, (tuple, list)) else res
            out.append((float(v.x), float(v.y), float(v.z)))
        return out
    except Exception as e:  # noqa: BLE001
        L.append(f"monitor vertices not read ({e})")
        return []


def place_monitor(mon, sm, top_under):
    """Turn the monitor square to the chair and slide it east along the chair's centre line as far as it
    goes with every vertex clear of the counter. Returns the radius of the front edge of its base.

    Limits: anything at or above the underside of the counter top stays inside the top's inner edge;
    lower parts (the base) stay inside the body's inner face; the base stays on the work surface."""
    o, e = bounds(mon)
    yaw = (90.0 if e.x > e.y + 0.5 else 0.0) + (180.0 if MON_FLIP else 0.0)   # long side across the chair
    mon.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), False)
    o, e = bounds(mon)
    loc = mon.get_actor_location()
    sc = mon.get_actor_scale3d()
    cs, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    zb = o.z - e.z                                   # bottom of the base
    pts = []                                         # (east, north, height) from the box centre / base bottom
    for vx, vy, vz in mesh_points(sm):
        vx, vy, vz = vx * sc.x, vy * sc.y, vz * sc.z
        pts.append((loc.x + cs * vx - sn * vy - o.x, loc.y + sn * vx + cs * vy - o.y, loc.z + vz - zb))
    src = f"{len(pts)} mesh vertices"
    if pts:
        ex = max(max(abs(p[0]) for p in pts) - e.x, max(abs(p[1]) for p in pts) - e.y, max(p[2] for p in pts) - 2 * e.z)
        if ex > 1.0 or min(p[2] for p in pts) < -1.0:    # vertices do not sit in the actor's box: don't trust them
            L.append(f"monitor vertices are {ex:.1f} outside the actor bounds, bounds used instead")
            pts = []
    if not pts and abs(e.y - 31.0) < 2.0 and abs(e.x - 10.0) < 2.0 and abs(e.z - 26.0) < 2.0:
        # kt.furn.monitor.office as modelled: base 30 x 20, screen 62 x 2 from 16 to 52 above the base
        pts = ([(sx * 10.0, sy * 15.0, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 2.0)]
               + [(sx * 1.0, sy * 31.0, z) for sx in (-1, 1) for sy in (-1, 1) for z in (16.0, 52.0)])
        src = "the catalogue shape of kt.furn.monitor.office"
    if not pts:
        pts = [(sx * e.x, sy * e.y, z) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, 2.0 * e.z)]
        src = "its bounding box (worst case)"
    high_z = top_under - 1.0 - WORK_Z                # heights from here up could touch the counter top
    lim_hi, lim_lo = R_TOP_IN - 1.0, R_BODY_IN - 1.0
    d_max = min(math.sqrt(max((lim_hi if z >= high_z else lim_lo) ** 2 - y * y, 0.0)) - x for x, y, z in pts)
    low = [p for p in pts if p[2] <= 3.0] or pts
    base_front, base_back = min(p[0] for p in low), max(p[0] for p in low)
    base_half = max(abs(p[1]) for p in low)
    d_min = R_WORK_IN + 1.0 - base_front
    d = d_max - 0.5 if d_max - 0.5 >= d_min else min(d_max, d_min)
    mon.set_actor_location(unreal.Vector(loc.x + (CX + d - o.x), loc.y + (CY - o.y), loc.z), False, False)
    ground(mon, WORK_Z)
    far_hi = max(math.hypot(d + x, y) for x, y, z in pts if z >= high_z) if any(p[2] >= high_z for p in pts) else 0.0
    notes = []
    if d + base_front < R_WORK_IN:
        notes.append("CHECK: base hangs past the inner edge of the work surface")
    if d > d_max + 0.01:
        notes.append("CHECK: monitor does not fit, it touches the counter")
    L.append(f"{P}monitor: yaw {yaw:.0f} (bounds half size at yaw 0 decided it), placed from {src}; box centre "
             f"{d:.1f} east of the booth centre (room {d_min:.1f}..{d_max:.1f}); base r {d + base_front:.1f}.."
             f"{d + base_back:.1f}, half width {base_half:.1f}, on the work surface r {R_WORK_IN}..{R_BODY_IN}; "
             f"screen-height parts reach r {far_hi:.1f} (counter top starts at {R_TOP_IN}); "
             f"half size now {e.x:.1f} x {e.y:.1f} x {e.z:.1f}" + "".join(" -- " + n for n in notes))
    return d + base_front


def run():
    acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
    rerun = any(k.startswith(P) for k in acts)
    L.append(f"first run: {not rerun}")

    # ---- read the chair / monitor meshes before anything is destroyed
    chair_src = acts.get("furn_263_kt.furn.chair.task") or acts.get(P + "chair")
    mon_src = acts.get("furn_264_kt.furn.monitor.office") or acts.get(P + "monitor")
    chair_mesh = mesh_of(chair_src) if chair_src is not None else None
    mon_mesh = mesh_of(mon_src) if mon_src is not None else None
    if chair_mesh is None:
        raise RuntimeError("f10_reception_desk: chair mesh unreadable "
                           f"(from {'recp_chair' if rerun else 'furn_263_kt.furn.chair.task'})")
    L.append(f"chair mesh: {chair_mesh.get_path_name()}; monitor mesh: "
             f"{mon_mesh.get_path_name() if mon_mesh is not None else 'MISSING, boxes used'}")

    # ---- removes: missing on the first run is an error, on a re-run they are already gone
    missing = [m for m in REMOVES if m not in acts]
    if missing and not rerun:
        raise RuntimeError(f"f10_reception_desk: expected actors missing: {sorted(missing)}")
    if missing:
        L.append(f"already gone: {sorted(missing)}")

    # ---- clear our own pieces, then the removes
    n_old = 0
    for label, a in list(acts.items()):
        if label.startswith(P):
            eas.destroy_actor(a)
            n_old += 1
    L.append(f"cleared {n_old} {P}* actors")
    n_rm = 0
    for m in REMOVES:
        if m in acts:
            try:
                eas.destroy_actor(acts[m])
                n_rm += 1
            except Exception:  # noqa: BLE001
                L.append(f"could not destroy {m}")
    L.append(f"removed {n_rm} old actors ({', '.join(m for m in REMOVES if m not in missing)})")

    # ---- materials, rebuilt on every run: procedural walnut and stone, the rest plain
    find_wood_textures()
    stone = stone_material("M_Recp_Stone")                            # polished warm-white stone, faint veins
    wood = wood_material("M_Recp_Wood")                               # walnut, vertical grain
    L.append(f"M_Recp_Wood: procedural walnut veneer {WOOD_DARK} .. {WOOD_LIGHT}, roughness {WOOD_ROUGH}, "
             f"grain lines {GRAIN_LINES}; "
             f"M_Recp_Stone: procedural stone {STONE_LO} .. {STONE_HI}, {len(STONE_VEINS)} vein layers, "
             f"roughness {STONE_ROUGH}")
    plinth_m = flat("M_Recp_Plinth", (0.015, 0.015, 0.016), 0.6)      # dark recessed kick
    work_m = flat("M_Recp_Work", (0.66, 0.655, 0.64), 0.4)            # matte light work surface
    led_m = flat("M_Recp_LED", (1.0, 0.72, 0.42), 0.5, emissive=3.0)  # warm strip, low glow
    dark = flat("M_Recp_Dark", (0.02, 0.02, 0.02), 0.5)               # keyboard base, mouse, lamp
    keys_m = flat("M_Recp_Keys", (0.07, 0.07, 0.075), 0.65)           # key field
    brass = flat("M_Recp_Brass", (0.60, 0.42, 0.17), 0.32, metal=1.0)  # brushed brass
    black_metal = flat("M_Recp_BlackMetal", (0.03, 0.03, 0.032), 0.38, metal=1.0)
    cube = unreal.load_asset(CUBE)
    cyl = unreal.load_asset("/Engine/BasicShapes/Cylinder")
    sphere = unreal.load_asset("/Engine/BasicShapes/Sphere")

    # ---- ring layers, one smooth mesh each. Pieces that touch are pushed into each other or butt edge to
    # edge, so no two visible faces share a plane.
    top_under = TOP_Z - TOP_T
    ring("plinth", "SM_Recp_Plinth", plinth_m, R_BODY_IN + 2.0, R_BODY_OUT - 5.0,
         FZ, FZ + PLINTH_H + 0.5, ext_cm=-4.0)
    ring("front", "SM_Recp_Front", wood, R_BODY_IN, R_BODY_OUT, FZ + PLINTH_H, top_under + 0.5)
    top_dm = None
    try:
        top_dm = eased_top(R_TOP_IN, R_OUT, TOP_T, OVERHANG)
    except Exception as e:  # noqa: BLE001
        L.append(f"top: revolve failed ({e}), plain extruded slab used -- CHECK: square top edges")
    ring("top", "SM_Recp_Top", stone, R_TOP_IN, R_OUT, top_under, TOP_Z, ext_cm=OVERHANG, dm=top_dm)
    ring("work", "SM_Recp_Work", work_m, R_WORK_IN, R_BODY_IN + 0.5, WORK_Z - WORK_T, WORK_Z)
    ring("led", "SM_Recp_LED", led_m, R_BODY_OUT - 0.5, R_BODY_OUT + 1.5,
         top_under - 1.2, top_under + 0.3, ext_cm=-1.0)
    if REVEAL:
        # a hair proud of the wood (0.3 cm), covering the joint between the plinth and the front
        ring("reveal", "SM_Recp_Reveal", brass if REVEAL == "brass" else black_metal,
             R_BODY_OUT - 2.0, R_BODY_OUT + 0.3, FZ + PLINTH_H - 0.4, FZ + PLINTH_H + 1.0)

    # ---- waterfall end panels: the top's stone carried down to the floor at both open ends. Each one fills
    # exactly the top's end overhang (same radii, same end plane), and runs 0.4 degrees into the body so
    # the cut ends of the wood, the work surface and the reveal are buried in it.
    ext = math.degrees(OVERHANG / ((R_TOP_IN + R_OUT) / 2.0))
    for label, name, span in (("end_s", "SM_Recp_EndS", (ARC0 - ext, ARC0 + 0.4)),
                              ("end_n", "SM_Recp_EndN", (ARC0 + SWEEP - 0.4, ARC0 + SWEEP + ext))):
        ring(label, name, stone, R_TOP_IN, R_OUT, FZ, top_under, span=span, n=4)
    L.append(f"end panels: stone, r {R_TOP_IN}..{R_OUT}, floor to the underside of the top, "
             f"{OVERHANG} cm thick at the mid radius, flush with the top's ends")

    # ---- chair at the centre facing east (+x, toward the main walk)
    chair = eas.spawn_actor_from_object(chair_mesh, unreal.Vector(CX, CY, FZ),
                                        unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
    chair.set_actor_label(P + "chair")
    chair.set_folder_path(FOLDER)
    touched.append(chair)
    ground(chair, FZ)
    try:
        o, e = bounds(chair)
        reach = max(abs(o.x - CX) + e.x, abs(o.y - CY) + e.y)
        L.append(f"{P}chair at ({CX}, {CY}) facing +x; reaches {reach:.1f} from the centre, top z {o.z + e.z:.1f} "
                 f"(work surface starts at r {R_WORK_IN}, underside z {WORK_Z - WORK_T})"
                 + ("" if reach <= R_WORK_IN - 1.0 or o.z + e.z <= WORK_Z - WORK_T
                    else " -- CHECK: chair box overlaps the work surface ring in plan"))
    except Exception:  # noqa: BLE001
        L.append(f"{P}chair at ({CX}, {CY}) facing +x (bounds unreadable)")

    # ---- monitor on the east stretch of the work surface, square to the chair, as far back as it goes
    # with its base on the work surface and nothing through the counter top.
    kb_r0 = R_WORK_IN + 1.5                    # keyboard front edge (chair side)
    base_front = kb_r0 + KB_DEPTH + 1.0        # where the monitor base starts, if nothing better is known
    if mon_mesh is not None:
        mon = eas.spawn_actor_from_object(mon_mesh, unreal.Vector(CX + 56.0, CY, WORK_Z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0))
        mon.set_actor_label(P + "monitor")
        mon.set_folder_path(FOLDER)
        touched.append(mon)
        try:
            base_front = place_monitor(mon, mon_mesh, top_under)
        except Exception as e:  # noqa: BLE001
            L.append(f"{P}monitor left at spawn point ({e}) -- CHECK")
            ground(mon, WORK_Z)
    else:
        prim("monitor", cube, CX + 62.0, CY, WORK_Z + 22.0, (0.02, 0.56, 0.34), dark)
        prim("monitor_base", cube, CX + 62.0, CY, WORK_Z + 2.5, (0.16, 0.24, 0.05), dark)
        base_front = 54.0
        L.append(f"{P}monitor: plain boxes (no monitor mesh)")

    # ---- keyboard on the chair's centre line, long side across the chair, between the work surface edge
    # and the monitor base; mouse to its right (+y is right when facing +x).
    kb_d = KB_DEPTH
    if kb_r0 + kb_d > base_front - 0.8:
        kb_d = max(9.0, base_front - 0.8 - kb_r0)
    kx = kb_r0 + kb_d / 2.0
    prim("keyboard", cube, CX + kx, CY, WORK_Z + 0.6, (kb_d / 100.0, KB_WIDTH / 100.0, 0.012), dark)
    prim("keyboard_keys", cube, CX + kx, CY, WORK_Z + 1.25, ((kb_d - 1.6) / 100.0, (KB_WIDTH - 1.6) / 100.0, 0.005),
         keys_m)
    prim("mouse", sphere, CX + kx + 0.5, CY + KB_WIDTH / 2.0 + 9.0, WORK_Z + 0.4, (0.105, 0.062, 0.036), dark)
    L.append(f"{P}keyboard {kb_d:.1f} x {KB_WIDTH} at r {kb_r0:.1f}..{kb_r0 + kb_d:.1f} on the chair's centre line "
             f"(monitor base starts at r {base_front:.1f}); mouse {KB_WIDTH / 2.0 + 9.0:.0f} to the right"
             + ("" if kb_r0 + kb_d <= base_front - 0.3 else " -- CHECK: keyboard runs under the monitor base"))

    # ---- small lamp on the counter top near the north end: disc base, slim brass stem, tapered black
    # shade with a warm glowing disc under it (emissive only, no light actor).
    if LAMP:
        lr = (R_TOP_IN + R_OUT) / 2.0
        lx = CX + lr * math.cos(math.radians(LAMP_ANGLE))
        ly = CY + lr * math.sin(math.radians(LAMP_ANGLE))
        prim("lamp_base", cyl, lx, ly, TOP_Z + 0.6, (0.13, 0.13, 0.012), black_metal)
        prim("lamp_stem", cyl, lx, ly, TOP_Z + 1.0 + 12.5, (0.012, 0.012, 0.25), brass)
        shade_z = TOP_Z + 25.0                 # underside of the shade
        shade = None
        try:
            dm = unreal.DynamicMesh()
            GSP.append_cone(dm, unreal.GeometryScriptPrimitiveOptions(), unreal.Transform(), 9.0, 4.5, 7.0, 48, 1, True)
            b = GSQ.get_mesh_bounding_box(dm)
            if abs(b.min.z) > 0.1 or abs(b.max.z - 7.0) > 0.1:
                raise RuntimeError(f"cone is not base-origin (z {b.min.z:.1f}..{b.max.z:.1f})")
            shade, how = save_mesh(dm, "SM_Recp_LampShade", split_normals(dm))
            prim("lamp_shade", shade, lx, ly, shade_z, (1.0, 1.0, 1.0), black_metal)
            L.append(f"lamp shade: SM_Recp_LampShade {how} (cone 9 -> 4.5, 7 high)")
        except Exception as e:  # noqa: BLE001
            L.append(f"lamp shade: cone not made ({e}), plain cylinder used")
            if shade is None:
                prim("lamp_shade", cyl, lx, ly, shade_z + 3.0, (0.16, 0.16, 0.06), black_metal)
        prim("lamp_glow", cyl, lx, ly, shade_z - 0.1, (0.15, 0.15, 0.006), led_m)
        L.append(f"lamp on the counter top at {LAMP_ANGLE} degrees, r {lr:.1f}: ({lx:.1f}, {ly:.1f}), "
                 f"top z {shade_z + 7.0:.1f}")
    L.append(f"made {len(touched)} {P}* actors")

try:
    run()
except Exception:
    import traceback
    L.append("ERROR: " + traceback.format_exc())

with open(os.path.splitext(__file__)[0] + ".txt", "w") as f:
    f.write("\n".join(L) + "\n")
unreal.log("f10_reception_desk: " + " | ".join(L))
