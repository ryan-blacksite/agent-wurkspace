"""out_parks_r (SWARM.md job 92, re-issued Dec 13): one landmark park per outskirts district.

SWARM.md job table, row 92, word for word:
"One landmark park per outskirts district (sculpture garden, lake park, fountain plaza, playground park)"

SWARM.md, "Wave 2 (Ryan, Dec 12 night)", layer 2, word for word (the part that binds this job):
"Streets and blocks (87-93): street life, parks and buses on top of the buildings."

SWARM.md, "Dec 13: fix jobs first, then ring 2", word for word (why this is `_r`):
"Re-issued jobs (90-93, 100-102, 104-108). Their Dec 12 claim branches sat for hours with no hand-in ...
Claim `swarm/<id>_r` ..., but write or edit the script under its old name
(`unreal/Scripts/northwest_life.py`, or the script a pass job names)."

So this script is `unreal/Scripts/out_parks_r.py` (the old name would be `out_parks.py`; there is
no draft on main, this run starts fresh). The rest of the Dec 12 wave rules still bind it: additions
only, every spot checked with `Scripts/city_clear.py`, scripts only, no big files, the look of the
good side (whites, greys, glass, brushed and dark metal, no browns, no wood, real proportions,
invented names, no real brands, no people). Needs: jobs 35-39 (the five outskirts districts).

What it builds (label prefix oprk_, folder City/Outskirts/Parks, engine shapes and existing
materials only, no new assets). One landmark park per district, each on its own block, kept
EDGE_KEEP (15 m) inside the block line like the district jobs:
- north (Uptown): a sculpture garden (white stone plaza, eight abstract sculptures on plinths with
  plaques and uplights, lawn beds with hedges and ornamental trees, benches, lamps).
- south (the Strip): a fountain plaza (black-granite ring basin, a tall stacked centrepiece with
  jet rings, lit water, palm allee, benches, flower beds, a lit name sign).
- west (the Arts District): a formal water garden (a long reflecting pool with two footbridges,
  an island glass pavilion, reeds, boulders, lawns with lime trees, benches).
- northwest: a playground park (fenced playground with swings, a slide tower, a climbing dome and
  spring riders, a shade sail, a splash pad, picnic tables, lawns, benches).
- southwest (the neighborhoods): a naturalistic lake (two overlapping round pools with stone rims,
  fountain jets, a stone deck with a pergola and picnic tables, boulders, reeds, lawns, palms).

Every park stands on a stone plinth from under the lowest ground to a level base, with steps down
on all four sides and paved walks running out to the four streets to meet job 34's sidewalks.
Nothing is hidden or destroyed except the script's own oprk_ actors at the start (Removes: nothing).

Run in the live editor (PC session only, after jobs 34-39 and the infill jobs 80-84):
    py "Scripts/out_parks_r.py"
Log: out_parks_r.txt next to this script. Safe to re-run: it destroys every oprk_ actor first.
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

P = "oprk_"
FOLDER = "City/Outskirts/Parks"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). Every path below was checked on this branch.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "marble": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackMetal"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "play_pad": [LX + "M_Lifex_PaverBorder", "/Game/City/Plazas/M_PLZ_Concrete"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Panel_restaurant"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_upper"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite", LX + "M_Lifex_BulbWarm"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
}

# One landmark park per outskirts district (DP theme -> park kind, sign name).
PARKS = [
    ("uptown", "sculpture", "AUBREL GARDEN"),
    ("strip", "fountain", "THE LUMEN FOUNTAINS"),
    ("arts", "lake", "MERROW WATER GARDEN"),
    ("northwest", "play", "KITE YARD"),
    ("neighborhoods", "mere", "THE REEDMERE"),
]

LOG = []
COUNT = {}
SKIPPED = []

M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
INNER = 6000.0         # the park square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
WS0 = 3200.0           # outer walks start here: past the plinth rim claim (3150 + a gap)
PAVE_KEEP = 3.0
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # walks run on to meet job 34's sidewalk
PARK_H = 1600.0        # nothing in a park rises more than 16 m over its base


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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A park builds into its own Batch, merged only if it succeeds."""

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
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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


# ------------------------------------------------------------------ ground, lots, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def pick_block(clear, theme, kind, blks):
    """The first block of a district (nearest its centre first) whose park square is clear: ground everywhere,
    no more than 300 cm of fall (600 on the fallback pass), and nothing standing in the way up to PARK_H.
    The 10 cm margin keeps job 34's railing posts (15 cm past the block line) out of the check while real
    buildings, a district park, or trees still block. Returns (block, site) or (None, None)."""
    order = sorted(blks, key=lambda bl: math.hypot(block_inner(bl)[0] - DP.DISTRICTS[theme]["centre"][0],
                                                   block_inner(bl)[1] - DP.DISTRICTS[theme]["centre"][1]))
    fallbacks = []
    for bl in order:
        cx, cy = block_inner(bl)
        gs = sample_ground(clear, cx, cy, INNER + 2 * RIM, INNER + 2 * RIM)
        if gs is None:
            log(f"skip {kind} park on {bl}: no ground under the square")
            continue
        if gs[1] - gs[0] > OP.SLOPE_BUILD:
            log(f"skip {kind} park on {bl}: ground varies {gs[1] - gs[0]:.0f} cm (steeper than SLOPE_BUILD)")
            continue
        if gs[1] - gs[0] > 300.0:
            fallbacks.append((bl, cx, cy, gs))
            log(f"skip {kind} park on {bl} at 300 cm: ground varies {gs[1] - gs[0]:.0f} cm (fallback candidate)")
            continue
        mn, mx = gs
        base = mx + Z_STEP
        x0, x1, y0, y1 = rect_bounds(cx, cy, INNER + 2 * RIM, INNER + 2 * RIM, 0.0)
        why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + PARK_H, margin=10.0)
        if why is None:
            return bl, {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base,
                        "w": INNER, "d": INNER, "h": PARK_H, "yaw": 0.0}
        log(f"skip {kind} park on {bl}: blocked by {why}")
    for bl, cx, cy, gs in fallbacks:
        mn, mx = gs
        base = mx + Z_STEP
        x0, x1, y0, y1 = rect_bounds(cx, cy, INNER + 2 * RIM, INNER + 2 * RIM, 0.0)
        why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + PARK_H, margin=10.0)
        if why is None:
            log(f"{kind} park on {bl}: steep block (varies {mx - mn:.0f} cm), a taller plinth carries it")
            return bl, {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base,
                        "w": INNER, "d": INNER, "h": PARK_H, "yaw": 0.0}
        log(f"skip {kind} park on {bl} (fallback): blocked by {why}")
    return None, None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = clear.ground(x, y)
    if gz is None:
        return 0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front; steps capped at 24")
        n = 24
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "plinth_cap", lx, ly, gz - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, gz - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 30.0, s["base"])
    bump("step flights")
    return n


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block, centre):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    dx, dy = centre[0] - cx, centre[1] - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


# ------------------------------------------------------------------ ground-following paving and spots
def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0, lift=1.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed.
    lift is how far the tile top sits over the sampled ground (1 cm on fresh ground; 6 cm where the walk
    crosses the district's own forecourt paving, so the two tops never share a height)."""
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
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + lift + 5.0, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))      # pitch up: local x rises
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))     # roll up: local y falls, so negate
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] + lift - 12.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def ring(f, label, mk, r, w, zc, thick, n, cx=0.0, cy=0.0):
    """A flat ring of butt-jointed boxes round (cx, cy): each segment is sized to the inner-edge butt length
    2*(r-w/2)*tan(pi/n), so neighbours meet edge to edge with no overlap and no shared faces. The long
    side runs tangential (local y after the yaw), the w side radial."""
    seg = 2.0 * (r - w / 2.0) * math.tan(math.pi / n)
    for k in range(n):
        a = k * 360.0 / n
        x, y = rel(cx, cy, a, r, 0.0)
        f.boxc(label, mk, x, y, zc, w, seg, thick, yaw=a)


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A street or park tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for _ in range(9):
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


def palm(f, rng, lx, ly, z0, h, light=True):
    """A tall palm: a slim leaning trunk and a crown of drooping fronds, with an uplight at its foot."""
    lean = rng.uniform(-3.0, 3.0)
    la = rng.uniform(0.0, 360.0)
    segs = 6
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 22.0 - k * 1.6
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "bark", x, y, top + 20.0, 30.0, 30.0, 48.0)
    n = 12
    for k in range(n):                        # each frond droops: pitch negative tips the far end down
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(300.0, 380.0)
        p = -rng.uniform(12.0, 34.0) if k % 3 else rng.uniform(2.0, 18.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * ln / 2.0, 0.0)
        f.boxc("palm_frond", "leaf" if k % 2 else "leaf2", cx, cy,
               top + 40.0 + math.sin(math.radians(p)) * ln / 2.0, ln, 60.0, 4.0, yaw=a, pitch=p)
    for k in range(3):                        # three upright spear leaves in the heart
        a = k * 120.0 + rng.uniform(-10.0, 10.0)
        cx, cy = rel(x, y, a, 60.0, 0.0)
        f.boxc("palm_frond", "leaf2", cx, cy, top + 120.0, 220.0, 44.0, 4.0, yaw=a, pitch=38.0)
    f.cyl("palm_uplight", "dark_metal", lx, ly, -1.0, 5.0, 17.0)
    if light:
        f.light("palm_light", lx, ly, 130.0, 700.0, 800.0, (255, 214, 170))
    bump("palms")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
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
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three steel slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0,
               pitch=0.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a pole, a warm glass lantern and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def litter_bin(f, lx, ly, z0):
    """A round black litter bin with a rim and a dome lid."""
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 68.0, 28.0)
    f.cyl("bin_rim", "dark_metal", lx, ly, z0 + 64.0, z0 + 72.0, 30.0)
    f.ell("bin_lid", "dark_metal", lx, ly, z0 + 78.0, 30.0, 30.0, 12.0)
    bump("bins")


def reeds(f, rng, lx, ly, z0, r=90.0):
    """A cluster of reeds: thin green stalks of mixed heights with pale seed tips."""
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.0, r)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        h = rng.uniform(100.0, 175.0)
        f.cyl("reed", "box_leaf", lx + dx, ly + dy, z0 - 4.0, z0 + h, 2.4)
        f.ell("reed_tip", "flower_white", lx + dx, ly + dy, z0 + h + 4.0, 4.5, 4.5, 9.0)
    bump("reed clusters")


def boulder(f, rng, lx, ly, z0, s=90.0):
    """A half-sunk grey boulder: an ellipsoid sunk two-fifths under the surface, turned at random."""
    f.ell("boulder", "concrete", lx, ly, z0 + s * 0.28, s * rng.uniform(0.9, 1.25),
          s * rng.uniform(0.75, 1.0), s * rng.uniform(0.55, 0.7), yaw=rng.uniform(0.0, 180.0))
    bump("boulders")


def playground(b, f, lx, ly, z0):
    """A fenced playground on a soft pad: a swing frame with two seats, a slide tower, a climbing dome and
    two spring riders. z0 is the platform top it stands on (the core was already checked clear, so no new
    clearance check is needed inside it)."""
    pf = Frame(b, *f.world(lx, ly), f.oz + z0, f.yaw)
    pf.box("play_pad", "play_pad", 0.0, 0.0, -12.0, 4.0, 1120.0, 920.0)
    for sx in (-1.0, 1.0):                       # a low railing round the pad, with a gate gap on the +x side
        pf.box("play_rail", "black", sx * 560.0, 0.0, 4.0, 90.0, 5.0, 920.0)
        if sx < 0:
            pf.box("play_rail", "black", 0.0, sx * 460.0, 4.0, 90.0, 1120.0, 5.0)
        else:
            for gx in (-1.0, 1.0):
                pf.box("play_rail", "black", gx * 330.0, sx * 460.0, 4.0, 90.0, 460.0, 5.0)
    for sy in (-1.0, 1.0):                       # swing A-frames and top bar
        for lean in (-1.0, 1.0):
            pf.rod("swing_leg", "black", -330.0 + lean * 45.0, sy * 230.0, 125.0, 260.0, 4.5, pitch=lean * 20.0)
    pf.rod("swing_bar", "black", -330.0, 0.0, 250.0, 480.0, 5.0, roll=90.0)
    for sy in (-105.0, 105.0):
        for cy in (-22.0, 22.0):
            pf.box("swing_chain", "steel", -330.0, sy + cy, 50.0, 248.0, 1.5, 1.5)
        pf.box("swing_seat", "black", -330.0, sy, 46.0, 52.0, 24.0, 50.0)
    pf.box("slide_deck", "steel", 180.0, -180.0, 150.0, 158.0, 140.0, 140.0)
    for dx in (-65.0, 65.0):
        for dy in (-65.0, 65.0):
            pf.box("slide_post", "black", 180.0 + dx, -180.0 + dy, 4.0, 250.0, 9.0, 9.0)
    pf.box("slide_roof", "awning_cream", 180.0, -180.0, 250.0, 256.0, 160.0, 160.0)
    for k in range(5):                           # ladder rungs, set into the deck posts
        pf.box("slide_rung", "steel", 110.0, -180.0, 25.0 + k * 28.0, 29.0 + k * 28.0, 4.0, 60.0)
    sl = math.hypot(260.0, 150.0)
    pf.boxc("slide_chute", "steel", 180.0, -180.0 + 70.0 + 130.0, 80.0, 60.0, sl, 4.0,
            roll=math.degrees(math.atan2(150.0, 260.0)))
    for k in range(8):                           # the climbing dome: eight struts from a ground ring (r 180)
        a = k * 45.0                            # up to the hub. Positive pitch tips the rod top away from its yaw,
        dx, dy = rel(0.0, 0.0, a, 90.0, 0.0)    # so the tops meet over the centre and the feet land on the ring.
        pf.rod("dome_strut", "steel", 180.0 + dx, 260.0 + dy, 114.0, 284.0, 3.5, yaw=a, pitch=39.0)
    pf.ell("dome_hub", "steel", 180.0, 260.0, 232.0, 14.0, 14.0, 14.0)
    for gx, gy in ((-60.0, -320.0), (60.0, -320.0)):    # two spring riders: a post, a seat and a handle
        pf.cyl("rider_post", "black", 380.0 + gx, 120.0 + gy, 4.0, 60.0, 5.0)
        pf.box("rider_seat", "chair", 380.0 + gx, 120.0 + gy, 60.0, 66.0, 44.0, 24.0)
        pf.rod("rider_handle", "steel", 380.0 + gx + 18.0, 120.0 + gy, 81.0, 30.0, 2.0, roll=90.0)
    bump("playgrounds")


def picnic(f, lx, ly, z0, yaw=0.0):
    """A stone picnic table: a slab top on two panel legs, with a bench each side."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("picnic_top", "table_top", 0.0, 0.0, 72.0, 80.0, 190.0, 100.0)
    for sx in (-70.0, 70.0):
        cf.box("picnic_leg", "concrete", sx, 0.0, 0.0, 72.0, 12.0, 80.0)
    for sy in (-95.0, 95.0):
        cf.box("picnic_bench", "table_top", 0.0, sy, 44.0, 50.0, 170.0, 34.0)
        for sx in (-60.0, 60.0):
            cf.box("picnic_foot", "concrete", sx, sy, 0.0, 44.0, 10.0, 30.0)
    bump("picnic tables")


def pergola(f, lx, ly, z0, yaw, w=1500.0, d=700.0):
    """A white open pergola: six columns, two main beams and rafters, no roof (the sky stays open)."""
    cf = f.sub(lx, ly, yaw, z0)
    for sx in (-w / 2.0, 0.0, w / 2.0):
        for sy in (-d / 2.0, d / 2.0):
            cf.box("pergola_base", "concrete", sx, sy, -2.0, 14.0, 40.0, 40.0)
            cf.cyl("pergola_col", "stone_white", sx, sy, 14.0, 300.0, 15.0)
            cf.box("pergola_cap", "stone_white", sx, sy, 300.0, 314.0, 44.0, 44.0)
    for sy in (-d / 2.0, d / 2.0):
        cf.box("pergola_beam", "stone_white", 0.0, sy, 314.0, 344.0, w + 120.0, 24.0)
    n = max(3, int(w / 220.0))
    for i in range(n):
        x = -w / 2.0 - 40.0 + (w + 80.0) * i / max(1, n - 1)
        cf.box("pergola_rafter", "stone_white", x, 0.0, 344.0, 360.0, 16.0, d + 80.0)
    bump("pergolas")


def shade_sail(f, lx, ly, z0, yaw, w=900.0, d=700.0):
    """Two overlapping cream shade sails on leaning steel poles over the playground."""
    cf = f.sub(lx, ly, yaw, z0)
    for sx, sy, lean in ((-1.0, -1.0, 6.0), (1.0, -1.0, -6.0), (-1.0, 1.0, -6.0), (1.0, 1.0, 6.0)):
        cf.rod("sail_pole", "steel", sx * w / 2.0, sy * d / 2.0, 210.0, 430.0, 6.0, pitch=lean)
    cf.boxc("sail_cloth", "awning_cream", -w * 0.1, 0.0, 400.0, w * 0.92, d * 0.92, 3.0, pitch=9.0)
    cf.boxc("sail_cloth", "awning_cream", w * 0.1, 0.0, 355.0, w * 0.92, d * 0.92, 3.0, pitch=-7.0)
    bump("shade sails")


def sign_park(f, lx, ly, z0, yaw, text):
    """The park's entrance sign beside the front walk: a stone base, a black panel with a glowing name
    facing out toward the street, a cap and two uplights."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sign_base", "stone_white", 0.0, 0.0, -2.0, 90.0, 64.0, 700.0)
    sf.box("sign_panel", "black", 18.0, 0.0, 100.0, 168.0, 8.0, 620.0)
    sf.box("sign_glowband", "sign_glow", 18.0, 0.0, 90.0, 100.0, 12.0, 628.0)
    sf.text(f"sign_{text[:12]}", text, 23.0, 0.0, 134.0, 30, (255, 244, 224), yaw=0.0)
    sf.box("sign_cap", "stone_white", 0.0, 0.0, 168.0, 180.0, 80.0, 720.0)
    for sy in (-280.0, 280.0):
        sf.cyl("sign_uplight", "dark_metal", 70.0, sy, -1.0, 5.0, 13.0)
    bump("park signs")


# ------------------------------------------------------------------ water basins
def round_basin(f, rng, lx, ly, z0, r, rim="stone_white", jets=0, jet_h=300.0, lights=0):
    """A round pool: a concrete floor, a water sheet, a segmented stone rim with a cap, and optional
    vertical jets and underwater lights. Stands on the frame's surface (z0 is that surface's top)."""
    f.cyl("basin_floor", "concrete", lx, ly, z0, z0 + 8.0, r - 4.0)
    f.cyl("basin_water", "water", lx, ly, z0 + 8.0, z0 + 46.0, r - 10.0)
    n = max(24, int(2 * math.pi * r / 220.0))
    seg = 2.0 * (r - 30.0) * math.tan(math.pi / n)
    for k in range(n):
        a = k * 360.0 / n
        x, y = rel(lx, ly, a, r, 0.0)
        rf = f.sub(x, y, a, z0)
        rf.box("basin_rim", rim, 0.0, 0.0, 0.0, 62.0, 60.0, seg)
        rf.box("basin_rimcap", rim, 0.0, 0.0, 62.0, 68.0, 72.0, seg + 4.0)
    for k in range(jets):
        a = k * 360.0 / jets + 360.0 / jets / 2.0
        jx, jy = rel(lx, ly, a, r * 0.55, 0.0)
        f.cyl("basin_jet", "jet", jx, jy, z0 + 46.0, z0 + 46.0 + jet_h * rng.uniform(0.8, 1.2), 3.5)
    for k in range(lights):
        a = k * 360.0 / max(1, lights)
        qx, qy = rel(lx, ly, a, r * 0.35, 0.0)
        f.light("basin_light", qx, qy, z0 + 60.0, 350.0, 1100.0, (200, 230, 255))
    bump("basins")


def rect_pool(f, lx, ly, z0, w, d, rim="stone_white"):
    """A rectangular reflecting pool: a floor, a water sheet and four rim walls with caps."""
    f.box("basin_floor", "concrete", lx, ly, z0, z0 + 8.0, w - 8.0, d - 8.0)
    f.box("basin_water", "water", lx, ly, z0 + 8.0, z0 + 50.0, w - 20.0, d - 20.0)
    for sx in (-1.0, 1.0):                        # the long walls (along x)
        f.box("basin_rim", rim, lx, ly + sx * (d / 2.0 - 15.0), z0, z0 + 80.0, w + 100.0, 60.0)
        f.box("basin_rimcap", rim, lx, ly + sx * (d / 2.0 - 15.0), z0 + 80.0, z0 + 86.0, w + 116.0, 76.0)
    for sy in (-1.0, 1.0):                        # the short walls butt between the long ones (no overlap,
        f.box("basin_rim", rim, lx + sy * (w / 2.0 + 20.0), ly, z0, z0 + 80.0, 60.0, d - 90.0)   # so no shared faces)
        f.box("basin_rimcap", rim, lx + sy * (w / 2.0 + 20.0), ly, z0 + 80.0, z0 + 86.0, 76.0, d - 106.0)
    bump("basins")


# ------------------------------------------------------------------ sculptures (north: the sculpture garden)
SCULPTURES = [
    ("Hollow Choir", "S. Prill"), ("Nine Turns", "R. Vexley"), ("Salt Column", "A. Hobryn"),
    ("Glass Tide", "T. Callish"), ("Iron Bloom", "E. Undrell"), ("Quiet Engine", "J. Fennick"),
    ("Paper Sea", "C. Brax"), ("Tide Bell", "M. Sollow"),
]


def sculpture(f, rng, lx, ly, z0, kind, title, artist):
    """One abstract sculpture on a stone plinth with a brass plaque, a title sign and an uplight."""
    sf = f.sub(lx, ly, 0.0, z0)
    sf.box("sculpt_plinth", "stone_white", 0.0, 0.0, 0.0, 90.0, 280.0, 280.0)
    sf.box("sculpt_step", "black_marble", 0.0, 0.0, 90.0, 98.0, 240.0, 240.0)
    t = 98.0
    if kind == 0:                                 # a twisting stack of shrinking slabs
        w = 210.0
        for k in range(5):
            sf.boxc("sculpt_twist", "marble", 0.0, 0.0, t + 45.0, w, w * 0.72, 90.0, yaw=k * 18.0)
            t += 90.0
            w *= 0.82
        sf.ell("sculpt_tip", "brass", 0.0, 0.0, t + 14.0, 16.0, 16.0, 16.0)
    elif kind == 1:                               # a standing steel ring in the x-z plane
        n = 14
        rr = 165.0
        seg = 2.0 * rr * math.tan(math.pi / n)
        for k in range(n):                      # each segment is pitched tangent to the circle (positive pitch
            a = k * 360.0 / n                   # takes local +x toward +z, so pitch 90 + a follows the tangent)
            x = math.cos(math.radians(a)) * rr
            z = t + rr + math.sin(math.radians(a)) * rr
            sf.boxc("sculpt_ring", "steel", x, 0.0, z, seg, 34.0, 44.0, pitch=90.0 + a)
        for sx in (-110.0, 110.0):
            sf.box("sculpt_foot", "black_marble", sx, 0.0, t - 4.0, t + 40.0, 40.0, 90.0)
    elif kind == 2:                               # a stone arch: two piers and a lintel
        for sx in (-150.0, 150.0):
            sf.box("sculpt_pier", "stone_cream", sx, 0.0, t, t + 420.0, 90.0, 90.0)
            sf.box("sculpt_piercap", "stone_cream", sx, 0.0, t + 420.0, t + 436.0, 110.0, 110.0)
        sf.box("sculpt_lintel", "stone_cream", 0.0, 0.0, t + 436.0, t + 526.0, 480.0, 96.0)
        sf.ell("sculpt_boss", "brass", 0.0, 0.0, t + 544.0, 18.0, 18.0, 18.0)
    elif kind == 3:                               # a black orb on a drum, with a brass equator
        sf.cyl("sculpt_drum", "black_marble", 0.0, 0.0, t, t + 120.0, 90.0)
        sf.ell("sculpt_orb", "black_marble", 0.0, 0.0, t + 120.0 + 150.0, 150.0, 150.0, 150.0)
        sf.cyl("sculpt_band", "brass", 0.0, 0.0, t + 262.0, t + 278.0, 152.0)
    elif kind == 4:                               # three glass sails fanned in a steel foot
        for k, a in enumerate((-18.0, 0.0, 18.0)):
            vf = sf.sub(0.0, 0.0, a, t)
            vf.box("sculpt_sail", "glass", 0.0, 0.0, 30.0, 450.0, 12.0, 300.0, pitch=-12.0)
            vf.box("sculpt_sailfoot", "steel", 0.0, 0.0, 0.0, 30.0, 60.0, 60.0)
    elif kind == 5:                               # alternating stone and black cubes, offset
        y = 0.0
        s = 150.0
        for k in range(6):
            mk = "marble" if k % 2 == 0 else "black_marble"
            sf.boxc("sculpt_cube", mk, 0.0, y, t + s / 2.0, s, s, s)
            t += s
            y = 40.0 if y == 0.0 else 0.0
            s *= 0.88
    elif kind == 6:                               # a wave of white fins, rising then falling
        for k in range(7):
            h = 200.0 + 220.0 * math.sin(math.pi * k / 6.0)
            sf.box("sculpt_fin", "stone_white", -240.0 + k * 80.0, 0.0, t, t + h, 40.0, 64.0)
        sf.box("sculpt_finbase", "black_marble", 0.0, 0.0, t - 4.0, t + 20.0, 560.0, 110.0)
    else:                                         # three leaning discs on steel rods
        for k, (dx, h, tilt) in enumerate(((-90.0, 300.0, -16.0), (0.0, 390.0, 0.0), (90.0, 320.0, 14.0))):
            sf.rod("sculpt_rod", "steel", dx, 0.0, t + h / 2.0, h, 7.0, pitch=tilt)
            df = sf.sub(dx + math.sin(math.radians(-tilt)) * h / 2.0, 0.0, 0.0, t + h)
            df.boxc("sculpt_disc", "marble" if k != 1 else "black_marble", 0.0, 0.0, 0.0,
                    210.0, 210.0, 26.0, pitch=tilt + 62.0)
    sf.box("sculpt_plaque", "brass", 0.0, -141.5, 18.0, 48.0, 120.0, 3.0)
    sf.text(f"sculpt_{title[:8]}", f"{title}  \u00b7  {artist}", 0.0, -146.0, 118.0, 22, (238, 238, 240),
            yaw=-90.0)
    sf.cyl("sculpt_uplight", "dark_metal", 0.0, -230.0, -1.0, 5.0, 14.0)
    sf.light("sculpt_light", 0.0, -230.0, 60.0, 260.0, 750.0, (255, 224, 186))
    bump("sculptures")


def build_sculpture(b, clear, rng, s, block):
    """North (Uptown): AUBREL GARDEN, a classical sculpture garden on a stone plaza."""
    f = site_frame(b, s)
    plinth(f, s)
    f.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, INNER + 2 * RIM, INNER + 2 * RIM)
    for ly in (-700.0, 700.0):                    # two dark inlay bands along the axis, embedded in the paving
        f.box("plaza_inlay", "black_marble", 0.0, ly, 0.5, 2.5, 5800.0, 60.0)
    ring(f, "plaza_ring", "black_marble", 2500.0, 46.0, 1.5, 2.0, 48)
    xs = (-2100.0, -700.0, 700.0, 2100.0)
    for i, lx in enumerate(xs):
        for j, ly in enumerate((-1400.0, 1400.0)):
            title, artist = SCULPTURES[(i * 2 + j) % len(SCULPTURES)]
            sculpture(f, rng, lx, ly, 2.0, (i * 2 + j) % 8, title, artist)
    for qx in (-1.0, 1.0):                        # four lawn beds with hedges and an ornamental tree each
        for qy in (-1.0, 1.0):
            bx, by = qx * 1400.0, qy * 2250.0
            f.box("lawn_soil", "soil", bx, by, 2.0, 30.0, 2000.0, 900.0)
            f.box("lawn_grass", "lawn", bx, by, 30.0, 34.0, 1960.0, 860.0)
            for ex, ey, ew, eh in ((bx, by - 420.0, 2000.0, 60.0), (bx, by + 420.0, 2000.0, 60.0),
                                   (bx - 970.0, by, 60.0, 900.0), (bx + 970.0, by, 60.0, 900.0)):
                f.box("lawn_hedge", "box_leaf", ex, ey, 30.0, 118.0, ew, eh)
            tree(Frame(b, s["cx"] + bx + qx * 500.0, s["cy"] + by, s["base"] + 34.0, 0.0), rng, 0.0, 0.0, 0.0,
                 750.0, leaf="leaf2", grate=False)
    for lx in (-2400.0, -800.0, 800.0, 2400.0):   # lamps along the axis, benches facing the rows
        lamp_post(f, lx, 0.0, 2.0)
    for lx in (-1400.0, 0.0, 1400.0):
        bench(f, lx, -850.0, 2.0, 90.0)
        bench(f, lx, 850.0, 2.0, -90.0)
    for lx, ly in ((-2550.0, -2550.0), (2550.0, -2550.0), (-2550.0, 2550.0), (2550.0, 2550.0)):
        topiary(f, lx, ly, 2.0, kind=0, size=1.3)
        litter_bin(f, -lx * 0.82, ly * 0.82, 2.0)
    bump("parks")


def build_fountain(b, clear, rng, s, block):
    """South (the Strip): THE LUMEN FOUNTAINS, a night-glam fountain plaza with a palm allee."""
    f = site_frame(b, s)
    plinth(f, s)
    f.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, INNER + 2 * RIM, INNER + 2 * RIM)
    ring(f, "plaza_ring", "black_marble", 1560.0, 40.0, 1.5, 2.0, 44)
    ring(f, "plaza_ring", "black_marble", 2260.0, 40.0, 1.5, 2.0, 56)
    round_basin(f, rng, 0.0, 0.0, 2.0, 1100.0, rim="black_marble", jets=0)
    cf = f.sub(0.0, 0.0, 0.0, 2.0)                # the centrepiece: stepped black base, a stacked obelisk,
    cf.box("fountain_base", "black_marble", 0.0, 0.0, 8.0, 130.0, 420.0, 420.0)   # a glass crown and jet rings
    cf.box("fountain_step", "black_marble", 0.0, 0.0, 130.0, 210.0, 330.0, 330.0)
    w = 170.0
    z = 210.0
    for k in range(3):
        cf.boxc("fountain_shaft", "black_marble", 0.0, 0.0, z + 85.0, w, w, 170.0)
        z += 170.0
        w *= 0.78
    cf.boxc("fountain_crown", "glass", 0.0, 0.0, z + 60.0, 120.0, 120.0, 120.0)
    cf.boxc("fountain_collar", "brass", 0.0, 0.0, z + 126.0, 140.0, 140.0, 12.0)
    cf.cone("fountain_tip", "brass", 0.0, 0.0, z + 132.0, z + 220.0, 42.0)
    cf.cyl("fountain_jet", "jet", 0.0, 0.0, z + 220.0, z + 480.0, 5.0)
    for k in range(8):
        a = k * 45.0
        jx, jy = rel(0.0, 0.0, a, 800.0, 0.0)
        cf.cyl("fountain_jet", "jet", jx, jy, 48.0, 48.0 + 260.0 * (1.0 if k % 2 else 1.35), 4.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        jx, jy = rel(0.0, 0.0, a, 420.0, 0.0)
        cf.cyl("fountain_jet", "jet", jx, jy, 48.0, 500.0, 3.5)
    for k in range(4):
        a = k * 90.0
        cf.light("fountain_light", *rel(0.0, 0.0, a, 620.0, 0.0), 60.0, 450.0, 1300.0, (190, 220, 255))
    for lx, ly in ((-2000.0, -2000.0), (2000.0, -2000.0), (-2000.0, 2000.0), (2000.0, 2000.0),
                   (-2620.0, -620.0), (-2620.0, 620.0), (2620.0, -620.0), (2620.0, 620.0)):
        palm(Frame(b, s["cx"] + lx, s["cy"] + ly, s["base"] + 2.0, 0.0), rng, 0.0, 0.0, 0.0, 900.0)
    for k in range(8):                            # benches round the basin facing the water, lamps between them
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 1560.0, 0.0)
        bench(f, x, y, 2.0, a)
        x, y = rel(0.0, 0.0, a + 22.5, 1920.0, 0.0)
        lamp_post(f, x, y, 2.0)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            planter_bed(f, rng, qx * 2450.0, qy * 2450.0, 2.0, 1100.0, 260.0,
                        flowers="flower_red" if qx * qy > 0 else "flower_white")
            litter_bin(f, qx * 2150.0, qy * 2150.0, 2.0)
    bump("parks")


def build_lake(b, clear, rng, s, block):
    """West (the Arts District): MERROW WATER GARDEN, a formal reflecting pool with bridges and an island pavilion."""
    f = site_frame(b, s)
    plinth(f, s)
    f.box("plaza_pave", "pavers_light", 0.0, 0.0, 0.0, 2.0, INNER + 2 * RIM, INNER + 2 * RIM)
    rect_pool(f, 0.0, 0.0, 2.0, 4000.0, 2200.0)
    for bx in (-1000.0, 1000.0):                  # two flat bridges over the pool, glass rails both sides
        bf = f.sub(bx, 0.0, 0.0, 2.0)
        bf.box("bridge_deck", "stone_white", 0.0, 0.0, 73.0, 95.0, 300.0, 2900.0)
        for sx in (-140.0, 140.0):
            bf.box("bridge_rail", "rail_glass", sx, 0.0, 95.0, 205.0, 10.0, 2900.0)
            bf.box("bridge_railcap", "steel", sx, 0.0, 205.0, 217.0, 22.0, 2920.0)
        for sy in (-900.0, 900.0):
            bf.box("bridge_pier", "concrete", 0.0, sy, 8.0, 73.0, 200.0, 120.0)
        for sy in (-1350.0, 1350.0):              # end piers carry the landing over the paving
            bf.box("bridge_pier", "concrete", 0.0, sy, 2.0, 73.0, 200.0, 120.0)
        for sy, steps in ((-1.0, 3), (1.0, 3)):   # three steps down each end to the paving
            for k in range(steps):
                bf.box("bridge_step", "plinth_cap", 0.0, sy * (1450.0 + 34.0 * k + 17.0),
                       95.0 - 31.0 * (k + 1), 95.0 - 31.0 * k, 300.0, 34.0)
    isl = f.sub(0.0, 0.0, 0.0, 2.0)               # the island: a stone floor and a glass pavilion
    isl.box("island_floor", "stone_white", 0.0, 0.0, 40.0, 95.0, 800.0, 800.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            isl.box("pavilion_post", "steel", sx * 330.0, sy * 330.0, 95.0, 355.0, 22.0, 22.0)
    for a, ln in ((0.0, 660.0), (90.0, 640.0), (180.0, 660.0), (270.0, 640.0)):
        vf = isl.sub(0.0, 0.0, a, 0.0)            # walls at local x 330, running along local y; the cross walls butt
        vf.box("pavilion_glass", "glass", 330.0, 0.0, 95.0, 355.0, 10.0, ln)
    isl.box("pavilion_roof", "stone_white", 0.0, 0.0, 355.0, 379.0, 780.0, 780.0)
    isl.box("pavilion_fascia", "brass", 0.0, 0.0, 343.0, 355.0, 784.0, 784.0)
    bench(isl, 0.0, -160.0, 95.0, 90.0)
    bench(isl, 0.0, 160.0, 95.0, -90.0)
    isl.rod("pavilion_pendant", "dark_metal", 0.0, 0.0, 342.0, 26.0, 2.0)
    isl.box("pavilion_lantern", "lantern", 0.0, 0.0, 303.0, 329.0, 26.0, 26.0)
    isl.light("pavilion_light", 0.0, 0.0, 316.0, 500.0, 1200.0, (255, 214, 170))
    for cx, cy in ((-2150.0, -1250.0), (2150.0, -1250.0), (-2150.0, 1250.0), (2150.0, 1250.0)):
        reeds(f, rng, cx, cy, 2.0)
        boulder(f, rng, cx * 0.94, cy * 0.94, 2.0, 80.0)
    for qy in (-1.0, 1.0):                        # lawn beds north and south of the pool, lime trees in hedges
        f.box("lawn_soil", "soil", 0.0, qy * 2050.0, 2.0, 30.0, 4800.0, 1100.0)
        f.box("lawn_grass", "lawn", 0.0, qy * 2050.0, 30.0, 34.0, 4760.0, 1060.0)
        for ex in (-2000.0, -1000.0, 0.0, 1000.0, 2000.0):
            f.box("lawn_hedge", "box_leaf", ex, qy * 2050.0 - qy * 490.0, 30.0, 118.0, 640.0, 60.0)
            f.box("lawn_hedge", "box_leaf", ex, qy * 2050.0 + qy * 510.0, 30.0, 118.0, 640.0, 60.0)
        for ex in (-1800.0, 0.0, 1800.0):
            tree(Frame(b, s["cx"] + ex, s["cy"] + qy * 2050.0, s["base"] + 34.0, 0.0), rng, 0.0, 0.0, 0.0,
                 950.0, leaf="leaf2", grate=False)
    for bx in (-1600.0, 0.0, 1600.0):
        bench(f, bx, -1420.0, 2.0, -90.0)
        bench(f, bx, 1420.0, 2.0, 90.0)
    for lx, ly in ((-2620.0, -2620.0), (2620.0, -2620.0), (-2620.0, 2620.0), (2620.0, 2620.0)):
        lamp_post(f, lx, ly, 2.0)
        litter_bin(f, lx * 0.9, ly * 0.9 + (120.0 if ly > 0 else -120.0), 2.0)
    bump("parks")


def build_play(b, clear, rng, s, block):
    """Northwest: KITE YARD, a playground park with a splash pad, a shade sail and picnic tables."""
    f = site_frame(b, s)
    plinth(f, s)
    f.box("lawn_base", "lawn", 0.0, 0.0, 0.0, 24.0, 5800.0, 5800.0)
    for ex, ey, ew, eh in ((0.0, -2920.0, 5840.0, 40.0), (0.0, 2920.0, 5840.0, 40.0),
                           (-2920.0, 0.0, 40.0, 5840.0), (2920.0, 0.0, 40.0, 5840.0)):
        f.box("lawn_edge", "stone_white", ex, ey, 0.0, 26.0, ew, eh)
    playground(b, f, -900.0, 0.0, 24.0)
    shade_sail(f, -650.0, 50.0, 24.0, 15.0)      # over the slide and dome (its poles land clear of the swings)
    splash = f.sub(1500.0, -1300.0, 0.0, 24.0)   # the splash pad: a wet dark disc with five mini jets
    splash.cyl("splash_pad", "play_pad", 0.0, 0.0, 0.0, 6.0, 380.0)
    ring(splash, "splash_ring", "stone_white", 380.0, 40.0, 3.0, 8.0, 28)
    for k in range(5):
        a = k * 72.0
        jx, jy = rel(0.0, 0.0, a, 170.0, 0.0)
        splash.cyl("splash_jet", "jet", jx, jy, 6.0, 130.0, 2.5)
    splash.cyl("splash_jet", "jet", 0.0, 0.0, 6.0, 190.0, 3.0)
    splash.light("splash_light", 0.0, 0.0, 60.0, 300.0, 900.0, (190, 220, 255))
    for px, py in ((1500.0, 1200.0), (2250.0, 300.0)):
        picnic(f, px, py, 24.0, yaw=10.0 if px > 2000 else -12.0)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            tree(Frame(b, s["cx"] + qx * 2400.0, s["cy"] + qy * 2400.0, s["base"] + 24.0, 0.0), rng,
                 0.0, 0.0, 0.0, rng.uniform(950.0, 1200.0), grate=False)
    for bx, by, yaw in ((300.0, -700.0, 0.0), (300.0, 0.0, 0.0), (300.0, 700.0, 0.0),
                        (900.0, 1900.0, 46.0), (2100.0, -600.0, -11.0)):
        bench(f, bx, by, 24.0, yaw)
    for lx, ly in ((-2620.0, 2200.0), (2620.0, 2200.0), (-2620.0, -2200.0), (600.0, -2400.0), (600.0, 2400.0)):
        lamp_post(f, lx, ly, 24.0)
    for lx, ly in ((500.0, -1500.0), (500.0, 1500.0), (1900.0, 500.0)):
        litter_bin(f, lx, ly, 24.0)
    bump("parks")


def build_mere(b, clear, rng, s, block):
    """Southwest (the neighborhoods): THE REEDMERE, a naturalistic two-lobed lake with a deck and pergola."""
    f = site_frame(b, s)
    plinth(f, s)
    f.box("lawn_base", "lawn", 0.0, 0.0, 0.0, 24.0, 5800.0, 5800.0)
    round_basin(f, rng, -400.0, -200.0, 24.0, 1500.0, jets=3, jet_h=380.0, lights=2)
    small = f.sub(1100.0, 500.0, 0.0, 24.0)      # the second lobe: a lower sheet, so the two tops never coincide
    small.cyl("basin_floor", "concrete", 0.0, 0.0, 0.0, 4.0, 996.0)
    small.cyl("basin_water", "water", 0.0, 0.0, 4.0, 22.0, 990.0)
    n = 36
    seg = 2.0 * (1000.0 - 30.0) * math.tan(math.pi / n)
    for k in range(n):
        a = k * 360.0 / n
        x, y = rel(0.0, 0.0, a, 1000.0, 0.0)
        rf = small.sub(x, y, a, 0.0)
        rf.box("basin_rim", "stone_white", 0.0, 0.0, 0.0, 70.0, 60.0, seg)
        rf.box("basin_rimcap", "stone_white", 0.0, 0.0, 70.0, 76.0, 72.0, seg + 4.0)
    small.cyl("basin_jet", "jet", 0.0, 0.0, 22.0, 270.0, 3.0)
    for k in range(8):                            # boulders piled round the big rim's outer foot
        a = k * 45.0 + 15.0
        bx, by = rel(-400.0, -200.0, a, 1590.0, 0.0)
        boulder(f, rng, bx, by, 24.0, rng.uniform(60.0, 110.0))
    for k in range(4):                            # and round the small rim's
        a = k * 90.0 + 30.0
        bx, by = rel(1100.0, 500.0, a, 1090.0, 0.0)
        boulder(f, rng, bx, by, 24.0, rng.uniform(50.0, 90.0))
    for a in (200.0, 250.0, 320.0, 30.0):         # reeds in the lawn just outside the big rim
        cx, cy = rel(-400.0, -200.0, a, 1700.0, 0.0)
        reeds(f, rng, cx, cy, 24.0)
    for a in (100.0, 280.0):                      # and outside the small rim
        cx, cy = rel(1100.0, 500.0, a, 1200.0, 0.0)
        reeds(f, rng, cx, cy, 24.0)
    deck = f.sub(100.0, 2150.0, 0.0, 24.0)       # the deck: stone slabs, a pergola, picnic tables, benches
    deck.box("deck_slab", "pavers_light", 0.0, 0.0, 0.0, 14.0, 1500.0, 700.0)
    pergola(deck, 0.0, 0.0, 14.0, 0.0)
    picnic(deck, -400.0, 0.0, 14.0)
    picnic(deck, 400.0, 0.0, 14.0)
    deck.rod("deck_pendant", "dark_metal", 0.0, 0.0, 346.0, 32.0, 2.5)
    deck.box("deck_lantern", "lantern", 0.0, 0.0, 304.0, 330.0, 26.0, 26.0)
    deck.light("deck_light", 0.0, 0.0, 317.0, 500.0, 1300.0, (255, 214, 170))
    for bx, by, yaw in ((-1500.0, 900.0, 135.0), (-1900.0, -1200.0, -146.0), (1900.0, 1400.0, 48.0),
                        (2300.0, -700.0, -10.0)):
        bench(f, bx, by, 24.0, yaw)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            tree(Frame(b, s["cx"] + qx * 2350.0, s["cy"] + qy * 2350.0, s["base"] + 24.0, 0.0), rng,
                 0.0, 0.0, 0.0, rng.uniform(950.0, 1250.0), leaf="leaf2" if qx * qy > 0 else "leaf",
                 grate=False)
    for lx, ly in ((-2400.0, -2400.0), (2400.0, 2400.0)):
        palm(Frame(b, s["cx"] + lx, s["cy"] + ly, s["base"] + 24.0, 0.0), rng, 0.0, 0.0, 0.0, 850.0)
    for lx, ly in ((-2400.0, 2400.0), (2400.0, -2400.0), (0.0, -2500.0)):
        lamp_post(f, lx, ly, 24.0)
    litter_bin(f, 700.0, 2150.0, 38.0)
    bump("parks")


BUILDERS = {
    "sculpture": build_sculpture,
    "fountain": build_fountain,
    "lake": build_lake,
    "play": build_play,
    "mere": build_mere,
}


# ------------------------------------------------------------------ the ground round the park
def grounds(b, clear, rng, cx, cy, fy, name, block):
    """Four paved walks from the plinth out to the four streets (lifted 6 cm so they never share a height
    with the district's own forecourt paving), edge trees, topiary gates, and the park's entrance sign
    on the walk facing the district centre."""
    for a in (0.0, 90.0, 180.0, 270.0):
        wf = Frame(b, cx, cy, 0.0, a)
        pave_strip(b, clear, wf, WS0, PAVE_LINE, -280.0, 280.0, mk="pavers_light", tile=300.0, lift=6.0)
        u = 950.0                               # street trees along the block edge, between the walks
        while u < 3300.0:
            for sgn in (-1.0, 1.0):
                z = spot_ok(clear, wf, 4250.0, sgn * u, 110.0, 110.0, 1100.0, f"edge tree {block}")
                if z is not None:
                    tree(Frame(b, *wf.world(4250.0, sgn * u), z, a), rng, 0.0, 0.0, 0.0,
                         rng.uniform(900.0, 1100.0), grate=False)
            u += 900.0
        for sgn in (-1.0, 1.0):                 # the gate: a pair of tall clipped cones
            z = spot_ok(clear, wf, 4150.0, sgn * 400.0, 60.0, 60.0, 280.0, f"gate topiary {block}")
            if z is not None:
                topiary(Frame(b, *wf.world(4150.0, sgn * 400.0), z, a), 0.0, 0.0, 0.0, kind=1, size=1.1)
    ff = Frame(b, cx, cy, 0.0, fy)              # the entrance sign beside the front walk, facing the street
    z = spot_ok(clear, ff, 3600.0, 520.0, 370.0, 70.0, 220.0, f"entrance sign {block}")
    if z is not None:
        sign_park(Frame(b, *ff.world(3600.0, 520.0), z, fy), 0.0, 0.0, 0.0, 0.0, name)
    else:
        SKIPPED.append(f"entrance sign {block} (no clear spot)")


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for theme, kind, name in PARKS:
        rng = random.Random(OP.seed(f"{P}{theme}"))
        blks = DP.theme_blocks(theme)
        block, s = pick_block(clear, theme, kind, blks)
        if block is None:
            SKIPPED.append(f"{kind} park ({theme}): no clear block")
            log(f"SKIP {name} ({theme}): every block built, steep or unclear")
            continue
        local = Batch()
        try:
            BUILDERS[kind](local, clear, rng, s, block)
            claim_site(clear, s)
            cx, cy = s["cx"], s["cy"]
            for k in range(4):                  # steps down from the plinth on all four sides
                steps_down(Frame(local, cx, cy, s["base"], k * 90.0), clear, s, -1.0, 500.0,
                           what=f"park steps {block}")
            grounds(local, clear, rng, cx, cy, front_yaw(block, DP.DISTRICTS[theme]["centre"]), name, block)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({kind} park), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} park {block} (error)")
            continue
        batch.merge(local)
        bump(f"{kind}_parks")
        log(f"{kind} park on {block} ({theme}): {name}")
    batch.flush()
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
