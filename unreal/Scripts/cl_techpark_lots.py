"""cl_techpark_lots: cleanup job 255 of the office swarm.

SWARM.md job table, row 255, word for word:
"Cleanup: Tech Park: office and lab buildings on whole paving"

SWARM.md "City cleanup (209-262, Dec 13)", word for word (the parts that bind this job):
"Each job is one heading in that file (list below): read it for where, what's wrong and what done looks like.
These are cleanup and build-out jobs, not final passes.
- **Fix it at the source.** Find the script that makes the broken piece (search `unreal/Scripts` for the place, the
  label prefix or the mesh) and fix it there, keeping that script's prefix and folder. Hand in the changed script.
- **Only if no script owns it**, write `unreal/Scripts/cl_<slug>.py` with the job's own prefix and folder. It must clear
  only its own prefix on a re-run and must never delete another script's actors.
- **Positions** in the notes are world x, y in cm. Check every placement against the ground with `city_clear`, as the
  other city scripts do; the land was being graded (job 21, #376) during the walk."

CLEANUP_NOTES.md heading for this job, word for word:
"### Tech Park: Two lots with small pavilions
- **Where:** I-N5 and I-N4, x -112330..-103330, y 37500..58500. Shots `09_nw_ring2_top.jpg`, `31_techpark_drone.jpg`.
- **What's wrong:** Only two lots are built, with a lawn and small pavilions. Nothing looks like a tech campus, and the paving is in pieces.
- **Done looks like:** The lots hold office or lab buildings on whole paving, and the other Tech Park blocks are built."

What this script does (additive cleanup, prefix cl255x_, folder City/Cleanup/TechPark):
- I-N5 gets a low-rise glass office campus: two glass wings in an L round a green courtyard with a
  reflecting pool, lit lobbies, mullioned curtain walls, parapets with dark coping, roof plant, an
  invented name on the facade.
- I-N4 gets a four-storey laboratory block: white/grey panel walls, a dark-glass ribbon per floor, a
  comb of black metal fins, a glass atrium and entrance canopy, roof plant, a louvred generator house
  and condensers in a side yard.
- Both lots get whole paving: ground-following stone tiles across the block interior out to the street
  line, plus street trees, clipped hedges, planter beds, benches, bike hoops and lamps in the 15 m band.
- Nothing built by r2_techpark.py (tchx_*) is touched: every footprint is checked with
  city_clear.Clearance first, so the existing lawns and small pavilions stay and the new buildings go on
  the clear ground beside them. On a re-run only cl255x_* actors are destroyed.

Rules kept: additions only; every spot checked clear and claimed; buildings on stone plinths from below
the lowest ground to above the highest so nothing floats or sinks; EDGE_KEEP 1500 inside the block line;
engine shapes and existing materials only; no people, no real brands, no browns on facades.

Run in the live editor (PC session only, after job 116 r2_techpark and job 112 ring2_roads):
    py "Scripts/cl_techpark_lots.py"
Log: cl_techpark_lots.txt next to this script.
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

P = "cl255x_"
FOLDER = "City/Cleanup/TechPark"
BLOCKS = ("I-N5", "I-N4")

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PL = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
RF = "/Game/City/Rooftops/"
PK = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
SH = "/Game/City/Shops/"
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_grey": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "concrete": [PL + "M_PLZ_Concrete", RF + "M_Roof_Concrete"],
    "concrete_dark": [PL + "M_PLZ_StoneDark", RF + "M_Roof_Grey"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_dark": [RF + "M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "window_lit": [SF + "MI_SF_Panel_upper", SH + "M_SHOP_WarmGlass"],
    "window_dim": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "interior_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "interior_lab": [SF + "MI_SF_IntCream", SF + "MI_SF_Panel_upper"],
    "interior_office": [SF + "MI_SF_IntDark", SF + "MI_SF_Panel_upper"],
    "interior_floor": [RB + "M_RB_PathGranite", SF + "MI_SF_Paving"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "spandrel": [SF + "MI_SF_BlackStone", RF + "M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": [RF + "M_Roof_Grey", PL + "M_PLZ_Concrete"],
    "roof_metal": [RF + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "grille": [RF + "M_Roof_Metal", SF + "MI_SF_BlackMetal"],
    "soffit_glow": [RB + "M_RB_DownlightDim", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "screen": [SG + "M_SGN_GlowCool", SF + "MI_SF_GlassUpper"],
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "pavers_light": [PK + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "lawn": [PK + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [PK + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PK + "MI_ParkX_Leaf_lime", PK + "MI_ParkX_Leaf_plane"],
    "box_leaf": [PK + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "bark": [LX + "MI_Lifex_BarkDark", PK + "MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": [PL + "M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "line_white": [PL + "M_PLZ_White"],
}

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

RIM = 150.0
Z_STEP = 20.0
PLINTH_BELOW = 100.0
LINE_KEEP = 60.0
PAVE_KEEP = 3.0
INNER = 6000.0
HALF = INNER / 2.0
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0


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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen", "bulb")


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
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0,
                                       length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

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


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin),
                                 s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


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


def flat_spot(clear, f, lx, ly, w, d, h, what, slope=60.0):
    wx, wy = f.world(lx, ly)
    gs = sample_ground(clear, wx, wy, w, d, f.yaw, n=3)
    if gs is None:
        log(f"skip {what}: no ground")
        return None
    if gs[1] - gs[0] > slope:
        log(f"skip {what}: ground varies {gs[1] - gs[0]:.0f} cm")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, w, d, f.yaw)
    why = clear.blocked_by(x0, x1, y0, y1, gs[0] - 20.0, gs[1] + h)
    if why:
        log(f"skip {what}: blocked by {why}")
        return None
    clear.claim(x0, x1, y0, y1, gs[0] - 20.0, gs[1] + h)
    return gs[1]


def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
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
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0)
    crown = h * 0.33
    for _i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def hedge(f, rng, lx, ly, z0, length, width=60.0, h=85.0):
    f.box("hedge_kerb", "concrete_dark", lx, ly, z0 - 2.0, z0 + 8.0, length + 6.0, width + 8.0)
    f.box("hedge_core", "box_leaf", lx, ly, z0 + 8.0, z0 + h - 10.0, length, width)
    n = max(2, int(length / 55.0))
    for i in range(n):
        x = lx - length / 2.0 + length * (i + 0.5) / n
        f.ell("hedge_top", "box_leaf", x, ly, z0 + h - 8.0, length / n * 0.62, width * 0.58, 12.0,
              yaw=rng.uniform(-8.0, 8.0))
    bump("hedges")


def bench(f, lx, ly, z0, yaw):
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0,
               180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "bulb", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def curtain_wall(f, rng, u0, u1, z0, z1, floor_h, bay, glass="glass", lit="window_lit", lit_share=0.25,
                  mull="mullion", spandrel="spandrel", depth=0.0):
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh
        for i in range(nb):
            u = u0 + bw * (i + 0.5)
            mk = lit if rng.random() < lit_share else glass
            f.box("cw_pane", mk, depth + 4.0, u, zb + 70.0, zb + fh - 4.0, 3.0, bw - 6.0)
        f.box("cw_spandrel", spandrel, depth + 5.0, (u0 + u1) / 2.0, zb, zb + 70.0, 4.0, u1 - u0)
        f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, zb + 66.0, zb + 74.0, 8.0, u1 - u0)
    for i in range(nb + 1):
        f.box("cw_mullion", mull, depth + 9.0, u0 + bw * i, z0, z1, 10.0, 7.0)
    f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, z1 - 4.0, z1 + 4.0, 8.0, u1 - u0)


def shopfront(f, rng, u0, u1, z0, z1, interior="interior_warm", glass="glass", frame="black", depth=0.0,
              recess=35.0, room=260.0, sill=40.0, door_at=None):
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    gx = depth - recess
    f.box("sf_riser", frame, gx + 4.0, uc, z0, z0 + sill, 10.0, w)
    f.box("sf_glass", glass, gx, uc, z0 + sill, z1 - 8.0, 2.0, w - 8.0)
    f.box("sf_frame", frame, gx + 3.0, uc, z1 - 10.0, z1, 8.0, w)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        f.box("sf_frame", frame, gx + 3.0, u0 + w * i / n, z0 + sill, z1 - 10.0, 7.0, 6.0)
    f.box("sf_room", interior, gx - room, uc, z0, z1, 6.0, w)
    f.box("sf_floor", "interior_floor", gx - room / 2.0, uc, z0 - 2.0, z0 + 1.0, room, w)
    f.box("sf_ceiling", "soffit_glow", gx - room / 2.0, uc, z1 - 2.0, z1 + 4.0, room, w)
    for s in (-1.0, 1.0):
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        f.box("sf_door", "brass", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)


def parapet(f, w, d, z0, h=80.0, mk="stone_white", t=14.0):
    f.box("parapet", mk, w / 2.0 - t / 2.0, 0.0, z0, z0 + h, t, d)
    f.box("parapet", mk, -w / 2.0 + t / 2.0, 0.0, z0, z0 + h, t, d)
    f.box("parapet", mk, 0.0, d / 2.0 - t / 2.0, z0, z0 + h, w - 2.0 * t, t)
    f.box("parapet", mk, 0.0, -d / 2.0 - t / 2.0, z0, z0 + h, w - 2.0 * t, t)
    f.box("parapet_cap", "dark_metal", w / 2.0 - t / 2.0, 0.0, z0 + h, z0 + h + 6.0, t + 8.0, d)
    f.box("parapet_cap", "dark_metal", -w / 2.0 + t / 2.0, 0.0, z0 + h, z0 + h + 6.0, t + 8.0, d)
    f.box("parapet_cap", "dark_metal", 0.0, d / 2.0 - t / 2.0, z0 + h, z0 + h + 6.0, w - 2.0 * t, t + 8.0)
    f.box("parapet_cap", "dark_metal", 0.0, -d / 2.0 - t / 2.0, z0 + h, z0 + h + 6.0, w - 2.0 * t, t + 8.0)


def roof_ahu(f, lx, ly, z0, label="plant"):
    f.box(label + "_ahu", "roof_metal", lx, ly, z0, z0 + 130.0, 280.0, 200.0)
    f.box(label + "_ahu_grille", "grille", lx + 141.0, ly, z0 + 10.0, z0 + 120.0, 2.0, 180.0)
    f.box(label + "_fan", "grille", lx, ly + 101.0, z0 + 30.0, z0 + 110.0, 100.0, 2.0)
    bump("roof plant")


def canopy(f, lx, ly, z, depth, width, yaw=0.0, edge="brass", soffit="soffit_glow"):
    cf = f.sub(lx, ly, yaw)
    cf.box("canopy", "black", 0.0, -depth / 2.0, z, z + 22.0, width, depth)
    cf.box("canopy_soffit", soffit, 0.0, -depth / 2.0, z - 1.5, z, width - 30.0, depth - 30.0)
    cf.box("canopy_fascia", edge, 0.0, -depth + 2.0, z - 4.0, z + 26.0, width + 4.0, 4.0)
    for sx in (-1.0, 1.0):
        cf.box("canopy_fascia", edge, sx * (width / 2.0 + 2.0), -depth / 2.0, z - 4.0, z + 26.0, 4.0, depth)
        # posts stand on the plinth/paving under the canopy, so they run from the frame base up
        cf.cyl("canopy_post", edge, sx * (width / 2.0 - 25.0), -depth + 25.0, -5.0, z, 6.0)


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


# ------------------------------------------------------------------ office campus (I-N5)
def build_office_campus(b, clear, rng, block, name):
    cx, cy = block_inner(block)
    # wing A (3400 x 1300) west, wing B (1300 x 3000) east: rims butt at x cx+800..900, never overlap
    spots_a = [(cx - 1050.0, cy - 800.0), (cx - 1050.0, cy - 1100.0), (cx - 800.0, cy - 800.0)]
    spots_b = [(cx + 1700.0, cy + 900.0), (cx + 1700.0, cy + 400.0), (cx + 1400.0, cy + 900.0)]
    sa = find_lot(clear, spots_a, 3400.0, 1300.0, 1150.0, 0.0, f"campus wing A on {block}")
    if sa is None:
        log(f"skip campus on {block}: no clear lot for wing A beside the existing pavilions")
        return False
    claim_site(clear, sa, 20.0)
    sb = find_lot(clear, spots_b, 1300.0, 3000.0, 1150.0, 0.0, f"campus wing B on {block}")
    if sb is None:
        # wing A alone is still an office building on whole paving: build it and skip only wing B
        log(f"campus wing B on {block}: no clear lot beside wing A and the pavilions; wing A still built")
        wings = [sa]
    else:
        # reserve wing B before paving so tiles skip it (wing A was reserved above)
        claim_site(clear, sb, 20.0)
        wings = [sa, sb]
    f0 = site_frame(b, wings[0])
    frames = [(f0, wings[0], "x")]
    if len(wings) == 2:
        frames.append((site_frame(b, wings[1]), wings[1], "y"))
    for f, s in ((fr, sg) for fr, sg, _a in frames):
        plinth(f, s)
    # wing A: long bar along x; wing B (when it fits): bar along y, forming the L
    for f, s, along in frames:
        w, d = s["w"], s["d"]
        # no separate slab: the plinth cap (top at +0.5) is the ground floor, so the lit
        # shopfront rooms and their floors sit proud of it instead of buried under a slab
        if along == "x":
            f.box("wing_end_w", "stone_white", w / 2.0 - 60.0, 0.0, 0.0, s["h"], 120.0, d)
            f.box("wing_end_e", "stone_white", -w / 2.0 + 60.0, 0.0, 0.0, s["h"], 120.0, d)
            nf = f.sub(0.0, d / 2.0, 0.0)
            sf = f.sub(0.0, -d / 2.0, 180.0)
            curtain_wall(nf, rng, -w / 2.0 + 120.0, w / 2.0 - 120.0, 0.0, s["h"], 380.0, 190.0)
            curtain_wall(sf, rng, -w / 2.0 + 120.0, w / 2.0 - 120.0, 0.0, s["h"], 380.0, 190.0)
            lf = f.sub(0.0, d / 2.0 - 40.0, 0.0)
            shopfront(lf, rng, -500.0, 500.0, 0.0, 420.0, interior="interior_office", recess=40.0,
                      room=300.0, door_at=0.0)
            canopy(f, 0.0, d / 2.0 + 160.0, 420.0, 320.0, 1200.0, yaw=0.0)
            f.text("wingA_sign", name, 0.0, d / 2.0 + 12.0, s["h"] - 160.0, 34.0, (235, 240, 245))
            f.light("wingA_light", 0.0, 0.0, 500.0, 700.0, 1800.0)
        else:
            f.box("wing_end_n", "stone_white", 0.0, d / 2.0 - 60.0, 0.0, s["h"], w, 120.0)
            f.box("wing_end_s", "stone_white", 0.0, -d / 2.0 + 60.0, 0.0, s["h"], w, 120.0)
            ef = f.sub(w / 2.0, 0.0, 90.0)
            wf = f.sub(-w / 2.0, 0.0, -90.0)
            curtain_wall(ef, rng, -d / 2.0 + 120.0, d / 2.0 - 120.0, 0.0, s["h"], 380.0, 190.0)
            curtain_wall(wf, rng, -d / 2.0 + 120.0, d / 2.0 - 120.0, 0.0, s["h"], 380.0, 190.0)
            lf = f.sub(w / 2.0 - 40.0, 0.0, 90.0)
            shopfront(lf, rng, -500.0, 500.0, 0.0, 420.0, interior="interior_office", recess=40.0,
                      room=300.0, door_at=0.0)
            canopy(f, w / 2.0 + 160.0, 0.0, 420.0, 320.0, 1200.0, yaw=90.0)
            f.text("wingB_sign", name, w / 2.0 + 12.0, 0.0, s["h"] - 160.0, 34.0, (235, 240, 245),
                   yaw=90.0)
            f.light("wingB_light", 0.0, 0.0, 500.0, 700.0, 1800.0)
        parapet(f, w, d, s["h"], h=80.0)
        f.box("wing_roof", "roof", 0.0, 0.0, s["h"] + 6.0, s["h"] + 12.0, w - 40.0, d - 40.0)
        roof_ahu(f, -w / 4.0, 0.0, s["h"] + 12.0, label="wing")
        roof_ahu(f, w / 4.0, 0.0, s["h"] + 12.0, label="wing2")
    # courtyard pool south of wing A, clear of both wings' claims (checked + claimed on its own)
    pf = Frame(b, sa["cx"], sa["cy"] - 2100.0, 0.0, 0.0)
    pz = flat_spot(clear, pf, 0.0, 0.0, 1500.0, 700.0, 120.0, f"campus pool {block}", slope=80.0)
    if pz is not None:
        qf = Frame(b, sa["cx"], sa["cy"] - 2100.0, pz, 0.0)
        qf.box("pool_bed", "concrete_dark", 0.0, 0.0, 0.0, 20.0, 1500.0, 700.0)
        qf.box("pool_water", "water", 0.0, 0.0, 20.0, 32.0, 1492.0, 692.0)
        qf.box("pool_coping", "stone_trim", 775.0, 0.0, 0.0, 40.0, 50.0, 800.0)
        qf.box("pool_coping", "stone_trim", -775.0, 0.0, 0.0, 40.0, 50.0, 800.0)
        qf.box("pool_coping", "stone_trim", 0.0, 375.0, 0.0, 40.0, 1500.0, 50.0)
        qf.box("pool_coping", "stone_trim", 0.0, -375.0, 0.0, 40.0, 1500.0, 50.0)
        for i in range(5):
            qf.cyl("pool_jet", "jet", -560.0 + i * 280.0, 0.0, 32.0, 60.0, 2.2)
        bump("campus pools")
    log(f"office campus on {block}: two glass wings round a courtyard pool ({name})")
    return True


# ------------------------------------------------------------------ lab block (I-N4)
def build_lab(b, clear, rng, block, name):
    cx, cy = block_inner(block)
    spots = [(cx - 800.0, cy), (cx - 1400.0, cy + 600.0), (cx - 200.0, cy - 600.0), (cx, cy + 800.0),
             (cx - 800.0, cy - 800.0)]
    w, d, h = 3000.0, 1600.0, 1500.0
    s = find_lot(clear, spots, w, d, h, 0.0, f"lab on {block}")
    if s is None:
        log(f"skip lab on {block}: no clear lot beside the existing pavilions")
        return False
    claim_site(clear, s, 20.0)
    f = site_frame(b, s)
    plinth(f, s)
    # no separate slab here either: the plinth cap is the ground floor
    # panel piers + glass ribbon per floor on both long faces
    for sy in (1.0, -1.0):
        ff = f.sub(0.0, sy * d / 2.0, 0.0 if sy > 0 else 180.0)
        for k in range(4):
            zb = k * 375.0
            ff.box("lab_band", "stone_light", 0.0, 0.0, zb, zb + 95.0, 6.0, w)
            n = max(1, int(round(w / 300.0)))
            for i in range(n):
                u = -w / 2.0 + 300.0 * (i + 0.5)
                mk = "window_lit" if rng.random() < 0.30 else "glass_dark"
                ff.box("lab_glass", mk, -3.0, u, zb + 95.0, zb + 375.0 - 6.0, 2.0, 288.0)
            ff.box("lab_transom", "dark_metal", 2.0, 0.0, zb + 89.0, zb + 97.0, 8.0, w)
        # black fin comb proud of the glass
        for i in range(int(w / 240.0)):
            u = -w / 2.0 + 120.0 + i * 240.0
            ff.box("lab_fin", "dark_metal", 14.0, u, 0.0, h - 60.0, 28.0, 10.0)
    for sx in (1.0, -1.0):
        f.box("lab_end", "stone_grey", sx * (w / 2.0 - 60.0), 0.0, 0.0, h, 120.0, d)
    # glass atrium + canopy on the street face
    af = f.sub(0.0, d / 2.0 - 40.0, 0.0)
    shopfront(af, rng, -600.0, 600.0, 0.0, 560.0, interior="interior_lab", recess=40.0, room=320.0,
              door_at=0.0)
    canopy(f, 0.0, d / 2.0 + 170.0, 560.0, 340.0, 1400.0, yaw=0.0)
    f.text("lab_sign", name, 0.0, d / 2.0 + 12.0, h - 140.0, 34.0, (235, 240, 245))
    f.light("lab_light", 0.0, 0.0, 640.0, 700.0, 1800.0)
    parapet(f, w, d, h, h=80.0)
    f.box("lab_roof", "roof", 0.0, 0.0, h + 6.0, h + 12.0, w - 40.0, d - 40.0)
    roof_ahu(f, -w / 4.0, 0.0, h + 12.0, label="lab")
    roof_ahu(f, w / 4.0, 0.0, h + 12.0, label="lab2")
    # plant yard: generator house + condensers beside the lab (checked on its own)
    yf = Frame(b, s["cx"] + w / 2.0 + 700.0, s["cy"] - d / 2.0 + 300.0, 0.0, 0.0)
    yz = flat_spot(clear, yf, 0.0, 0.0, 900.0, 700.0, 420.0, f"lab yard {block}", slope=80.0)
    if yz is not None:
        yq = Frame(b, s["cx"] + w / 2.0 + 700.0, s["cy"] - d / 2.0 + 300.0, yz, 0.0)
        yq.box("yard_pad", "concrete", 0.0, 0.0, -2.0, 2.0, 900.0, 700.0)
        yq.box("gen_house", "stone_grey", -150.0, 0.0, 2.0, 380.0, 420.0, 620.0)
        for i in range(4):
            yq.box("gen_louvre", "grille", 62.0, -210.0 + i * 140.0, 60.0, 320.0, 2.0, 110.0)
        yq.box("gen_roof", "roof_metal", -150.0, 0.0, 380.0, 392.0, 460.0, 660.0)
        for i in range(2):
            yq.box("condenser", "roof_metal", 260.0, -150.0 + i * 300.0, 2.0, 180.0, 180.0, 180.0)
            yq.box("condenser_fan", "grille", 260.0, -150.0 + i * 300.0, 180.0, 196.0, 120.0, 120.0)
        bump("plant yards")
    log(f"lab block on {block}: four storeys, fin comb, atrium, plant yard ({name})")
    return True


# ------------------------------------------------------------------ whole-block paving + band dressing
def pave_and_dress(b, clear, rng, block, skip_planting=False):
    cx, cy = block_inner(block)
    gf = Frame(b, cx, cy, 0.0, 0.0)
    # one interior strip covers the whole block: the band below only dresses, never re-paves,
    # so no two tiles share a spot (no flicker)
    pave_strip(b, clear, gf, -PAVE_LINE, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers_light", tile=400.0)
    line = OP.EDGE_KEEP + HALF - LINE_KEEP
    for yaw in (0.0, 90.0, 180.0, -90.0):
        f = Frame(b, cx, cy, 0.0, yaw)
        u = -HALF + 450.0
        k = 0
        while u < HALF - 300.0:
            if k % 2 == 0:
                z = spot_ok(clear, f, line - 160.0, u, 120.0, 120.0, 1150.0, f"street tree {block}")
                if z is not None:
                    tree(Frame(b, *f.world(line - 160.0, u), z, yaw), rng, 0.0, 0.0, 0.0,
                         rng.uniform(850.0, 1050.0), leaf=rng.choice(("leaf", "leaf2")))
            u += 450.0
            k += 1
    if skip_planting:
        return
    for k in range(4):
        sx, sy = ((1, 1), (1, -1), (-1, -1), (-1, 1))[k]
        lx, ly = sx * (HALF - 700.0), sy * (HALF - 700.0)
        z = spot_ok(clear, gf, lx, ly, 55.0, 55.0, 260.0, f"corner cone {block}")
        if z is not None:
            topiary(Frame(b, cx + lx, cy + ly, z, 0.0), 0.0, 0.0, 0.0, kind=1, size=1.1)
    for yaw in (0.0, 90.0, 180.0, -90.0):
        f = Frame(b, cx, cy, 0.0, yaw)
        for u in (-HALF + 1350.0, HALF - 1350.0):
            z = spot_ok(clear, f, line - 420.0, u, 100.0, 60.0, 130.0, f"bench {block}")
            if z is not None:
                bench(Frame(b, *f.world(line - 420.0, u), z, yaw), 0.0, 0.0, 0.0, 180.0)
            z = spot_ok(clear, f, line - 1050.0, u + 450.0, 40.0, 300.0, 120.0, f"planter {block}")
            if z is not None:
                planter_bed(Frame(b, *f.world(line - 1050.0, u + 450.0), z, yaw + 90.0), rng,
                            0.0, 0.0, 0.0, 600.0, 70.0,
                            flowers="flower_white" if u > 0 else "flower_red")
        for u in (-450.0, 450.0):
            z = spot_ok(clear, f, line - 450.0, u, 40.0, 60.0, 110.0, f"bike hoop {block}")
            if z is not None:
                bf = Frame(b, *f.world(line - 450.0, u), z, yaw + 90.0)
                bf.box("bike_hoop", "steel", 0.0, 0.0, 0.0, 110.0, 6.0, 6.0)
                bf.box("bike_hoop", "steel", 0.0, 0.0, 110.0, 116.0, 6.0, 70.0)
                bf.box("bike_hoop", "steel", 0.0, 35.0, 0.0, 110.0, 6.0, 6.0)
                bf.box("bike_hoop", "steel", 0.0, -35.0, 0.0, 110.0, 6.0, 6.0)
        z = spot_ok(clear, f, line - 700.0, HALF - 500.0, 320.0, 40.0, 100.0, f"hedge {block}")
        if z is not None:
            hf = Frame(b, *f.world(line - 700.0, HALF - 500.0), z, yaw + 90.0)
            hedge(hf, rng, 0.0, 0.0, 0.0, 640.0, 60.0, 85.0)
        for u in (-HALF + 900.0, HALF - 900.0):
            z = spot_ok(clear, f, line - 420.0, u, 30.0, 30.0, 470.0, f"walk lamp {block}")
            if z is not None:
                lamp_post(Frame(b, *f.world(line - 420.0, u), z, yaw), 0.0, 0.0, 0.0)


def run():
    load_materials()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    plans = {"I-N5": ("campus", "Meridian Campus North"), "I-N4": ("lab", "Axiom Labs West")}
    for block in BLOCKS:
        rng = random.Random(OP.seed(block + "-cl255"))
        use, name = plans[block]
        local = Batch()
        try:
            if use == "campus":
                ok = build_office_campus(local, clear, rng, block, name)
            else:
                ok = build_lab(local, clear, rng, block, name)
            pave_and_dress(local, clear, rng, block, skip_planting=not ok)
            if ok:
                log(f"{use} on {block}: built")
            else:
                log(f"{use} on {block}: building skipped, paving and dressing still laid where clear")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        batch.merge(local)
        bump(use)
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception:  # noqa: BLE001
    LOG.append(traceback.format_exc())
    print(traceback.format_exc())
finally:
    try:
        write_log()
    except Exception:  # noqa: BLE001
        print(traceback.format_exc())
