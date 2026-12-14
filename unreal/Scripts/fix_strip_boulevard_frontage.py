"""fix_strip_boulevard_frontage: the Strip boulevard frontage (SWARM row 1147, high priority).

SWARM.md row 1147, word for word:
"The Strip (high). Where: the Strip boulevard, y -49500..-46500, x -62000..-20000, and the lots facing it.
Wrong: the boulevard is an empty six-lane road between lawns: no marquees, casino fronts, neon or crowds,
nothing like the Bellagio end of Vegas (held job 241 re-checked Dec 14: still missing).
Do: line both sides with add-only frontage on the lawn edges: porte-cochere canopies, lit marquee towers
every 60 m, neon blade signs, palm rows with uplights, pavement cafes and two fountain forecourts, never on
the road or on a built lot. Done: from (-52000, -48440, -2780) looking +x both sides show continuous lit
frontage for 300 m. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors
or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`."

What it builds (label prefix fsbfx_, folder City/Fix/Strip/Frontage; engine shapes instanced, materials of
its own made in /Game/City/Fix/Strip/Frontage, nothing else touched). Both boulevard edges, x -62000..-20000,
on the lawn/forecourt strip just inside the block lines (north S4 line y -46500, south S5 line y -49500,
never on the carriageway, the sidewalks or a built lot: every footprint is checked with city_clear.Clearance
and skipped where something already stands):
- lit marquee towers every 60 m per side (staggered across the street): a stone plinth, a white core with
  warm glass on the road face and cool glass on the street faces, neon edge strips, a glowing top cabinet
  with chase bulbs and an invented name on the road face, uplights at the foot.
- porte-cochere canopies every 60 m: a flat roof on four slim posts at the lawn edge, lit soffit, neon
  fascia on the road edge, a red carpet strip under it.
- neon blade signs on posts at the lawn edge, one per bay, projecting toward the road but staying inside
  the block line, with a short invented name on both street faces.
- a continuous lit arcade ribbon along both frontage lines: colonnade, beam, neon strip and a warm lit
  shopfront panel behind the columns, in 14.5 m segments end to end between the avenue junctions.
- palm rows with uplights on both sides, about every 18 m, staggered side to side.
- pavement cafes between the towers and the canopies: a paved deck on the lawn edge, two umbrella bistro
  tables, planters with shrubs, and a sagging string of warm bulbs over the deck.
- two fountain forecourts (one north at x -50300, one south at x -45000, both inside the 300 m view east
  of the check camera): a paved round, an octagonal stone basin rim, still lit water, a centre jet and
  ring jets with foam, uplights, two benches facing the water.
Avenue junctions and their crossings stay clear (350 cm past every avenue edge for in-block pieces,
300 cm for palm crowns; the pieces sit behind the block line, off the carriageway and the crossings);
a spot with no ground, too steep a grade, open water or a standing building is skipped and logged, so a
hotel forecourt that is already built simply carries on as the frontage there.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fsbfx_, after its own
  materials are made, so a material failure leaves the old build standing. It never moves, hides, edits or
  removes anything else, and its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after, and
  every piece stands on clear.ground(x, y) sampled under its own footprint, never on a guessed height.
  Deck and plinth tops sit above the highest sampled ground and their bases below the lowest, so nothing
  floats or sinks, and no two surfaces share a height over the same ground.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Point
  lights are shadowless and capped well under 150 for the run. All names are invented; no people.

Run in the live editor (PC session only, after jobs 34 out_roads and 36 out_south):
    py "Scripts/fix_strip_boulevard_frontage.py"
Log: fix_strip_boulevard_frontage.txt next to this script.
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
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "fsbfx_"
FOLDER = "City/Fix/Strip/Frontage"
ASSETS = "/Game/City/Fix/Strip/Frontage"      # this job's own materials live here, nowhere else

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

# ------------------------------------------------------------------ the boulevard
BLVD_Y0, BLVD_Y1 = OP.ROWS_OUT["S5"][1], OP.ROWS_OUT["S4"][0]   # -49500..-46500
X0, X1 = -62000.0, -20000.0                                     # the row's x range
# Frontage layers, cm inside the block line (positive = into the S4/S5 block, away from the road).
# Nothing here crosses the block line toward the road: the sidewalk and carriageway stay untouched.
D_CANOPY = 480.0        # porte-cochere canopy centre (depth 850: 55..905 inside)
D_CAFE = 450.0          # cafe deck centre (880 deep: 10..890 inside)
D_TOWER = 500.0         # marquee tower centre (340 deep)
D_BLADE = 250.0         # blade sign panel centre (420 deep: 40..460, projects toward the road)
D_ARCADE = 1080.0       # lit arcade ribbon centre (110 deep), behind canopies and cafes
D_PALM = 800.0          # palm row trunk line
D_FOUNTAIN = 1950.0     # fountain forecourt centre
BAY = 6000.0            # one frontage bay per side, 60 m
AVE_KEEP = 350.0        # keep in-block pieces this far past an avenue edge (off its carriageway/sidewalks)
PALM_KEEP = 300.0
LIGHT_MAX = 110         # real point-light actors this run may queue (job cap in other rows is 150)
GRADE_TOWER = 150.0
GRADE_DECK = 100.0
GRADE_SPOT = 70.0

TOWER_NAMES = ["SOLENNE PALMS", "Velora Grand", "The Opal Crown", "Casa Miraluna", "AURELLE",
               "Nocturne Vista", "PALAZZO LUME", "Stella Marina", "The Velvet Hour", "Luna Cascada",
               "ORO BLANCO", "Marisole Club", "The Argent Palm", "VELA NOVA", "Club Solstice",
               "The Mirador", "Casa Estrella", "Velvet Marina"]
BLADE_NAMES = ["VELA", "LUME", "ORO", "NOIR", "SOLA", "ALBA", "AZUR", "CASA", "LUNA", "OPAL",
               "ROSA", "VENA", "MIRA", "SERA", "TALIA", "VEGA", "ZORA", "BELLA"]
BIO = "fsbfx strip boulevard frontage"

LOG = []
COUNT = {}
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

# This job's own materials: name -> (rgb 0..1, roughness, metallic, emissive multiplier).
MAT_DEF = {
    "stone": ("M_Fsbfx_WhiteStone", (0.86, 0.84, 0.79), 0.65, 0.0, 0.0),
    "pave": ("M_Fsbfx_PalePave", (0.66, 0.63, 0.56), 0.9, 0.0, 0.0),
    "black": ("M_Fsbfx_BlackMetal", (0.07, 0.07, 0.08), 0.45, 0.8, 0.0),
    "steel": ("M_Fsbfx_Steel", (0.55, 0.57, 0.60), 0.35, 0.9, 0.0),
    "brass": ("M_Fsbfx_Brass", (0.72, 0.53, 0.22), 0.35, 0.9, 0.05),
    "glass_warm": ("M_Fsbfx_GlassWarm", (0.92, 0.68, 0.36), 0.15, 0.1, 1.3),
    "glass_cool": ("M_Fsbfx_GlassCool", (0.55, 0.76, 0.86), 0.15, 0.1, 0.9),
    "neon_pink": ("M_Fsbfx_NeonPink", (1.0, 0.26, 0.55), 0.4, 0.0, 3.0),
    "neon_cyan": ("M_Fsbfx_NeonCyan", (0.16, 0.85, 1.0), 0.4, 0.0, 3.0),
    "neon_amber": ("M_Fsbfx_NeonAmber", (1.0, 0.62, 0.16), 0.4, 0.0, 3.0),
    "bulb": ("M_Fsbfx_BulbWarm", (1.0, 0.81, 0.52), 0.3, 0.0, 2.6),
    "cabinet": ("M_Fsbfx_CabinetGlow", (0.94, 0.92, 0.86), 0.5, 0.0, 0.7),
    "water": ("M_Fsbfx_Water", (0.10, 0.36, 0.56), 0.12, 0.0, 0.35),
    "jet": ("M_Fsbfx_Jet", (0.76, 0.90, 1.0), 0.4, 0.0, 1.2),
    "bark": ("M_Fsbfx_Bark", (0.34, 0.25, 0.17), 0.9, 0.0, 0.0),
    "bark_dark": ("M_Fsbfx_BarkDark", (0.22, 0.16, 0.11), 0.9, 0.0, 0.0),
    "leaf": ("M_Fsbfx_Leaf", (0.18, 0.43, 0.19), 0.85, 0.0, 0.0),
    "leaf_b": ("M_Fsbfx_LeafB", (0.26, 0.53, 0.23), 0.85, 0.0, 0.05),
    "cream": ("M_Fsbfx_UmbrellaCream", (0.91, 0.86, 0.73), 0.8, 0.0, 0.0),
    "carpet": ("M_Fsbfx_CarpetRed", (0.56, 0.08, 0.10), 0.9, 0.0, 0.0),
    "planter": ("M_Fsbfx_PlanterStone", (0.60, 0.58, 0.52), 0.8, 0.0, 0.0),
    "soil": ("M_Fsbfx_Soil", (0.25, 0.18, 0.12), 0.95, 0.0, 0.0),
}
NEONS = ["neon_pink", "neon_cyan", "neon_amber"]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def make_mat(key):
    """This job's own flat material in its own folder (uptown_blvd.py's recipe). An existing one from an
    earlier run of this script is reused as-is; shared materials are never edited."""
    name, rgb, rough, metal, emit = MAT_DEF[key]
    path = ASSETS + "/" + name
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is not None:
        M[key] = m
        return m
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material " + path)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: " + name + ": used_with_instanced_static_meshes not set (" + str(e) + ")")
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 260)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 370)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    M[key] = m
    return m


def load_materials():
    for key in MAT_DEF:
        make_mat(key)
    log("materials: " + str(len(M)) + " own materials in " + ASSETS)


# ------------------------------------------------------------------avenues crossing the boulevard
def avenue_bands():
    seen = []
    for a in list(CP.AVENUES) + [x for x in OP.NEW_AVENUES if x[2] < BLVD_Y1 and x[3] > BLVD_Y0]:
        band = (float(a[0]), float(a[1]))
        if band not in seen:
            seen.append(band)
    return sorted(seen)


AVES = avenue_bands()


def clear_of_avenue(cx, hw, keep, what):
    """True when a piece centred at cx with half width hw along x stays `keep` clear of every avenue
    that crosses the boulevard (junctions and their crossings stay open)."""
    for ax0, ax1 in AVES:
        if not (cx + hw < ax0 - keep or cx - hw > ax1 + keep):
            log("skip " + what + ": junction/crossing keep-clear at avenue x " + str(int(ax0)) + ".." + str(int(ax1)))
            return False
    return True


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_text_n = [0]
_light_n = [0]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError("missing mesh for " + label)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)          # first: a failure below still leaves an fsbfx_ actor to clean up
    a.set_folder_path(FOLDER)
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
    try:
        base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
        if base is not None and base.get_path_name() not in _flagged:   # Map Check: ISM use flagged on the base
            _flagged.add(base.get_path_name())
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    except Exception as e:  # noqa: BLE001
        log("  note: ISM usage not flagged on " + label + ": " + str(e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("neon", "bulb", "glass", "cabinet", "water", "jet")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MAT_DEF:
            raise KeyError("material key " + repr(mk) + " is not in MAT_DEF")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0, pitch, roll))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch, roll))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, r / 50.0, r / 50.0, length / 100.0, pitch, roll))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= LIGHT_MAX:
            return False
        self.lights.append((label, x, y, z, intensity, radius, rgb))
        return True

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            mname = mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name()
            ism_actor(label + "_" + mk + "_" + mname, mesh, M[mk], ts,
                      shadow=not any(w in mk for w in NO_SHADOW))
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced " + str(n) + " pieces in " + str(len(self.q)) + " actors; "
            + str(len(self.texts)) + " signs; " + str(len(self.lights)) + " lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor, unique label). yaw is the way the sign faces (front is local +x)."""
    _text_n[0] += 1
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
    c = a.text_render
    for prop, val in (("text", text), ("world_size", float(size)),
                      ("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255)),
                      ("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER),
                      ("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            if prop == "text":
                try:
                    c.set_text(text)
                except Exception:  # noqa: BLE001
                    pass
    a.set_actor_label(P + label + "_" + str(_text_n[0]))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need). Unique label."""
    _light_n[0] += 1
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
    a.set_actor_label(P + label + "_" + str(_light_n[0]))
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def fit_size(text, panel_w, want):
    """Largest lettering size that fits a panel panel_w cm wide (glyph advance is about 0.58 of the size)."""
    return max(18.0, min(float(want), panel_w * 0.92 / (0.58 * max(1, len(text)))))


# ------------------------------------------------------------------ ground and placement
def ground_range(clear, cx, cy, hw, hd):
    """(lowest, highest, centre) ground over the centre and corners of a hw x hd box, or None."""
    pts = [(cx, cy), (cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd)]
    zs = []
    for px, py in pts:
        z = clear.ground(px, py)
        if z is None:
            return None
        zs.append(z)
    return min(zs), max(zs), zs[0]


def site(clear, cx, cy, hw, hd, h, grade, what, margin=30.0):
    """Check and claim a footprint box; return (mn, mx, cz) ground under it, or None (logged)."""
    gr = ground_range(clear, cx, cy, hw, hd)
    if gr is None:
        log("skip " + what + ": no ground under part of it")
        return None
    mn, mx, cz = gr
    if mx - mn > grade:
        log("skip " + what + ": ground varies " + str(int(mx - mn)) + " cm across it")
        return None
    if not clear.is_clear(cx - hw, cx + hw, cy - hd, cy + hd, mn - 30.0, mx + h, margin=margin, what=what):
        return None
    clear.claim(cx - hw, cx + hw, cy - hd, cy + hd, mn - 30.0, mx + h)
    return gr


def side_line(s, dist):
    """y of a frontage layer `dist` cm inside the block line. s=+1 is the north (S4) side, road to -y;
    s=-1 is the south (S5) side, road to +y."""
    line = BLVD_Y1 if s > 0 else BLVD_Y0
    return line + s * dist


def face_yaw(s):
    """TextRender yaw facing the road from this side: north frontage faces -y, south faces +y."""
    return -90.0 if s > 0 else 90.0


# ------------------------------------------------------------------ palms
def palm(b, rng, x, y, z0, h, with_light=False):
    """A royal palm: a slim ringed trunk with a slight lean, drooping fronds, a grate and an uplight."""
    lean = rng.uniform(-3.0, 3.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    px, py = x, y
    for k in range(segs):
        r = 20.0 - k * 1.2
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        b.cyl("palm_trunk", "bark", px + dx / 2.0, py + dy / 2.0, z0 - 30.0 + k * sh + sh / 2.0, sh + 32.0, r)
        b.cyl("palm_ring", "bark_dark", px + dx, py + dy, z0 + (k + 1) * sh - 28.0, 6.0, r + 2.5)
        px, py = px + dx, py + dy
    top = z0 + h - 60.0
    b.ell("palm_head", "bark_dark", px, py, top + 20.0, 32.0, 32.0, 52.0)
    n = 13
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(300.0, 380.0)
        p = rng.uniform(-5.0, 28.0) if k % 3 == 0 else -rng.uniform(5.0, 28.0)
        p2 = p - rng.uniform(25.0, 38.0)
        l1, l2 = ln * 0.52, ln * 0.52
        cx, cy = rel(px, py, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        b.box("palm_frond", "leaf_b" if k % 2 else "leaf", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0,
              l1, 60.0, 4.0, yaw=a, pitch=p)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(px, py, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        b.box("palm_frond", "leaf", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 38.0, 4.0, yaw=a, pitch=p2)
    b.box("palm_grate", "black", x, y, z0 - 0.5, 160.0, 160.0, 3.0)
    b.cyl("palm_uplight", "bulb", x + 95.0, y, z0 + 1.0, 5.0, 14.0)
    if with_light:
        b.light("palm_light", x, y, z0 + 150.0, 650.0, 850.0, (255, 214, 170))
    bump("palms")


def try_palm(b, clear, rng, x, y, what, with_light=False):
    """Place one palm: a small full-height trunk box plus a crown box above canopy/arcade height, so a
    frond crown may overhang a canopy or the arcade below it without the trunk claiming their ground."""
    gr = ground_range(clear, x, y, 100.0, 100.0)
    if gr is None:
        log("skip " + what + ": no ground")
        return False
    mn, mx, cz = gr
    if mx - mn > GRADE_SPOT:
        log("skip " + what + ": ground varies " + str(int(mx - mn)) + " cm under the trunk")
        return False
    if not clear.is_clear(x - 45.0, x + 45.0, y - 45.0, y + 45.0, mn - 40.0, mx + 1150.0, margin=20.0, what=what):
        return False
    if not clear.is_clear(x - 450.0, x + 450.0, y - 450.0, y + 450.0, mx + 550.0, mx + 1150.0, margin=20.0, what=what):
        return False
    clear.claim(x - 45.0, x + 45.0, y - 45.0, y + 45.0, mn - 40.0, mx + 1150.0)
    clear.claim(x - 450.0, x + 450.0, y - 450.0, y + 450.0, mx + 550.0, mx + 1150.0)
    palm(b, rng, x, y, mx, rng.uniform(780.0, 940.0), with_light=with_light)
    return True


# ------------------------------------------------------------------ marquee towers
def marquee_tower(b, clear, rng, cx, s, what, name, neon):
    cy = side_line(s, D_TOWER)
    if not clear_of_avenue(cx, 170.0, AVE_KEEP, what):
        return False
    gr = site(clear, cx, cy, 175.0, 175.0, 2550.0, GRADE_TOWER, what)
    if gr is None:
        return False
    mn, mx, cz = gr
    z0 = mx + 20.0                       # plinth top (local ground for everything above)
    b.box("mq_plinth", "stone", cx, cy, (mn - 80.0 + z0) / 2.0, 340.0, 340.0, z0 - (mn - 80.0))
    b.box("mq_plinth_cap", "pave", cx, cy, z0 - 3.0, 356.0, 356.0, 6.0)
    for dx in (-110.0, 110.0):
        for dy in (-110.0, 110.0):
            b.cyl("mq_uplight", "bulb", cx + dx, cy + dy, z0 + 2.0, 5.0, 13.0)
    core_bot, core_top = z0, z0 + 1760.0
    b.box("mq_core", "stone", cx, cy, (core_bot + core_top) / 2.0, 250.0, 250.0, core_top - core_bot)
    road_y = cy - s * 128.0
    b.box("mq_glass_road", "glass_warm", cx, road_y, z0 + 880.0, 196.0, 4.0, 1240.0)
    for sx in (-1.0, 1.0):
        b.box("mq_glass_side", "glass_cool", cx + sx * 128.0, cy, z0 + 880.0, 4.0, 180.0, 1240.0)
        for sy in (-1.0, 1.0):
            b.box("mq_neon_edge", neon, cx + sx * 124.0, cy + sy * 124.0 - s * 4.0, z0 + 1050.0, 9.0, 9.0, 1700.0)
    for k in range(5):                   # stone floor bands on the road face
        b.box("mq_band", "pave", cx, road_y - s * 2.0, z0 + 320.0 + k * 300.0, 252.0, 6.0, 24.0)
    cab_bot, cab_top = z0 + 1840.0, z0 + 2380.0
    b.box("mq_cabinet", "cabinet", cx, cy, (cab_bot + cab_top) / 2.0, 310.0, 310.0, cab_top - cab_bot)
    b.box("mq_face_road", "glass_warm", cx, cy - s * 158.0, (cab_bot + cab_top) / 2.0, 270.0, 4.0, 440.0)
    for sx in (-1.0, 1.0):
        b.box("mq_face_side", "cabinet", cx + sx * 158.0, cy, (cab_bot + cab_top) / 2.0, 4.0, 260.0, 440.0)
    for zz in (cab_bot + 16.0, cab_top - 16.0):
        b.box("mq_neon_top", neon, cx, cy - s * 160.0, zz, 316.0, 5.0, 12.0)
        for sx in (-1.0, 1.0):
            b.box("mq_neon_top", neon, cx + sx * 160.0, cy, zz, 5.0, 316.0, 12.0)
    for k in range(18):                  # chase bulbs round the road face of the cabinet
        t = k / 18.0
        if t < 0.5:
            bx, bz = -140.0 + 560.0 * t, cab_top - 34.0
        else:
            bx, bz = 140.0 - 560.0 * (t - 0.5), cab_bot + 34.0
        b.ell("mq_bulb_a" if k % 2 == 0 else "mq_bulb_b", "bulb", cx + bx, cy - s * 164.0, bz, 6.5, 6.5, 6.5)
    b.ell("mq_finial", "bulb", cx, cy, cab_top + 26.0, 11.0, 11.0, 11.0)
    b.box("mq_finial_post", "steel", cx, cy, cab_top + 9.0, 10.0, 10.0, 18.0)
    b.text("mq_name", name, cx, cy - s * 166.0, (cab_bot + cab_top) / 2.0 + 8.0, face_yaw(s),
           fit_size(name, 270.0, 92.0), (52, 34, 18))
    b.light("mq_light", cx, cy - s * 260.0, z0 + 1150.0, 1300.0, 1700.0, (255, 205, 150))
    bump("marquee towers")
    log("built " + what + " (" + name + ")")
    return True


# ------------------------------------------------------------------ porte-cochere canopies
def canopy(b, clear, cx, s, what, neon):
    cy = side_line(s, D_CANOPY)
    if not clear_of_avenue(cx, 860.0, AVE_KEEP, what):
        return False
    gr = site(clear, cx, cy, 860.0, 430.0, 520.0, GRADE_DECK, what)
    if gr is None:
        return False
    mn, mx, cz = gr
    roof_z = mx + 478.0
    b.box("canopy_slab", "stone", cx, cy, roof_z, 1720.0, 850.0, 24.0)
    b.box("canopy_soffit", "glass_warm", cx, cy, roof_z - 15.0, 1560.0, 700.0, 4.0)
    b.box("canopy_fascia_road", "black", cx, cy - s * 428.0, roof_z, 1744.0, 8.0, 40.0)
    b.box("canopy_neon", neon, cx, cy - s * 434.0, roof_z + 8.0, 1720.0, 5.0, 11.0)
    for sx in (-1.0, 1.0):
        b.box("canopy_fascia_side", "black", cx + sx * 863.0, cy, roof_z, 8.0, 850.0, 40.0)
        for sy in (-1.0, 1.0):
            b.cyl("canopy_post", "steel", cx + sx * 780.0, cy + sy * 350.0, (mn - 20.0 + roof_z - 12.0) / 2.0,
                  roof_z - 12.0 - (mn - 20.0), 8.0)
            b.cyl("canopy_post_base", "black", cx + sx * 780.0, cy + sy * 350.0, mx + 8.0, 18.0, 17.0)
    b.box("canopy_carpet", "carpet", cx, cy - s * 180.0, mx + 2.0, 320.0, 780.0, 4.0)
    for k in range(7):                   # soffit downlights, two rows
        for sy in (-1.0, 1.0):
            b.ell("canopy_downlight", "bulb", cx - 648.0 + k * 216.0, cy + sy * 240.0, roof_z - 14.0, 7.0, 7.0, 4.0)
    b.light("canopy_light", cx, cy - s * 120.0, mx + 360.0, 1100.0, 1500.0, (255, 214, 170))
    bump("canopies")
    log("built " + what)
    return True


# ------------------------------------------------------------------ blade signs
def blade_sign(b, clear, cx, s, what, name, neon):
    cy = side_line(s, D_BLADE)
    if not clear_of_avenue(cx, 60.0, AVE_KEEP, what):
        return False
    gr = site(clear, cx, cy, 60.0, 200.0, 980.0, GRADE_SPOT, what, margin=20.0)
    if gr is None:
        return False
    mn, mx, cz = gr
    back_y = cy + s * 180.0
    b.box("blade_base", "stone", cx, cy, mx + 45.0, 120.0, 220.0, 110.0)
    b.box("blade_post", "steel", cx, back_y, mx + 500.0, 16.0, 16.0, 900.0)
    cab_z = mx + 620.0
    b.box("blade_cabinet", "black", cx, cy, cab_z, 38.0, 420.0, 520.0)
    for sx in (-1.0, 1.0):
        b.box("blade_face", "cabinet", cx + sx * 21.0, cy, cab_z, 4.0, 380.0, 440.0)
        b.box("blade_neon_top", neon, cx + sx * 21.0, cy, cab_z + 248.0, 5.0, 400.0, 10.0)
        b.box("blade_neon_bot", neon, cx + sx * 21.0, cy, cab_z - 248.0, 5.0, 400.0, 10.0)
        for sy in (-1.0, 1.0):
            b.box("blade_neon_end", neon, cx + sx * 21.0, cy + sy * 198.0, cab_z, 5.0, 10.0, 506.0)
        yaw = 0.0 if sx > 0 else 180.0
        b.text("blade_name", name, cx + sx * 25.0, cy, cab_z, yaw, fit_size(name, 380.0, 110.0), (52, 34, 18))
    for sx in (-1.0, 1.0):
        b.cyl("blade_uplight", "bulb", cx + sx * 70.0, back_y, mx + 102.0, 5.0, 13.0)
    b.light("blade_light", cx, cy - s * 150.0, cab_z, 700.0, 1100.0, (255, 205, 150))
    bump("blade signs")
    log("built " + what + " (" + name + ")")
    return True


# ------------------------------------------------------------------ lit arcade ribbon
def arcade_segment(b, clear, cx, s, what, neon):
    cy = side_line(s, D_ARCADE)
    hw = 725.0
    if not clear_of_avenue(cx, hw, AVE_KEEP, what):
        return False
    gr = site(clear, cx, cy, hw, 60.0, 390.0, 130.0, what, margin=20.0)
    if gr is None:
        return False
    mn, mx, cz = gr
    base_z = mn - 50.0
    top_z = mx + 340.0
    b.box("arc_base", "stone", cx, cy, (base_z + mx + 18.0) / 2.0, hw * 2.0, 110.0, mx + 18.0 - base_z)
    b.box("arc_glow", "glass_warm", cx, cy + s * 42.0, (mx + 18.0 + top_z - 40.0) / 2.0,
          hw * 2.0 - 80.0, 4.0, top_z - 40.0 - (mx + 18.0))
    b.box("arc_beam", "stone", cx, cy - s * 10.0, top_z - 22.0, hw * 2.0, 100.0, 44.0)
    b.box("arc_neon", neon, cx, cy - s * 62.0, top_z - 52.0, hw * 2.0 - 30.0, 5.0, 11.0)
    n = 5
    for i in range(n):
        lx = -hw + 90.0 + (hw * 2.0 - 180.0) * i / (n - 1)
        b.box("arc_column", "brass", cx + lx, cy - s * 38.0, (mx + 18.0 + top_z - 44.0) / 2.0,
              17.0, 17.0, top_z - 44.0 - (mx + 18.0))
        b.box("arc_column_cap", "stone", cx + lx, cy - s * 38.0, top_z - 50.0, 26.0, 26.0, 12.0)
    bump("arcade segments")
    return True


# ------------------------------------------------------------------ pavement cafes
def bistro_set(b, x, y, z0, rug=False):
    b.cyl("cafe_top", "stone", x, y, z0 + 73.0, 5.0, 37.0)
    b.cyl("cafe_stem", "black", x, y, z0 + 36.0, 72.0, 3.2)
    b.cyl("cafe_foot", "black", x, y, z0 + 2.0, 4.0, 24.0)
    for a_deg in (35.0, 215.0):
        a = math.radians(a_deg)
        px, py = x + 68.0 * math.cos(a), y + 68.0 * math.sin(a)
        b.box("cafe_chair_seat", "black", px, py, z0 + 45.0, 42.0, 42.0, 5.0, yaw=a_deg + 180.0)
        bx, by = rel(px, py, a_deg, -21.0, 0.0)
        b.box("cafe_chair_back", "black", bx, by, z0 + 68.0, 4.0, 42.0, 46.0, yaw=a_deg + 180.0)
        for ox in (-16.0, 16.0):
            for oy in (-16.0, 16.0):
                lx, ly = rel(px, py, a_deg, ox, oy)
                b.box("cafe_chair_leg", "steel", lx, ly, z0 + 22.0, 3.5, 3.5, 44.0)
    b.cyl("cafe_umb_pole", "black", x, y, z0 + 165.0, 220.0, 2.6)
    b.cone("cafe_umbrella", "cream", x, y, z0 + 262.0, 42.0, 155.0)
    b.cyl("cafe_umb_tip", "brass", x, y, z0 + 288.0, 12.0, 4.0)
    bump("cafe tables")


def cafe(b, clear, rng, cx, s, what):
    cy = side_line(s, D_CAFE)
    if not clear_of_avenue(cx, 1010.0, AVE_KEEP, what):
        return False
    gr = site(clear, cx, cy, 1010.0, 450.0, 360.0, GRADE_DECK, what)
    if gr is None:
        return False
    mn, mx, cz = gr
    deck_bot, deck_top = mn - 18.0, mx + 14.0
    b.box("cafe_deck", "pave", cx, cy, (deck_bot + deck_top) / 2.0, 2020.0, 880.0, deck_top - deck_bot)
    b.box("cafe_deck_trim", "stone", cx, cy - s * 432.0, deck_top + 3.0, 2020.0, 16.0, 6.0)
    for sx in (-1.0, 1.0):
        px = cx + sx * 500.0
        bistro_set(b, px, cy, deck_top)
        b.box("cafe_planter", "planter", cx + sx * 880.0, cy, deck_top + 30.0, 170.0, 520.0, 60.0)
        b.box("cafe_planter_soil", "soil", cx + sx * 880.0, cy, deck_top + 61.0, 150.0, 500.0, 4.0)
        b.ell("cafe_shrub", "leaf", cx + sx * 880.0, cy - 120.0, deck_top + 100.0, 62.0, 110.0, 42.0)
        b.ell("cafe_shrub", "leaf_b", cx + sx * 880.0, cy + 130.0, deck_top + 96.0, 58.0, 100.0, 38.0)
    # string lights on two posts over the deck, along the road edge
    py = cy - s * 360.0
    tops = []
    for sx in (-1.0, 1.0):
        b.cyl("cafe_string_post", "steel", cx + sx * 900.0, py, deck_top + 150.0, 300.0, 4.0)
        b.ell("cafe_post_cap", "bulb", cx + sx * 900.0, py, deck_top + 304.0, 6.0, 6.0, 6.0)
        tops.append((cx + sx * 900.0, py, deck_top + 298.0))
    (x0, y0, z0top), (x1, y1, z1top) = tops
    pts = [(x0, y0, z0top)]
    for i in range(1, 10):
        t = i / 10.0
        sag = math.sin(math.pi * t) * 42.0
        pts.append((x0 + (x1 - x0) * t, y0, z0top - sag))
    pts.append((x1, y1, z1top))
    for i in range(len(pts) - 1):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        seg = math.hypot(bx - ax, bz - az)
        b.box("cafe_string_wire", "black", (ax + bx) / 2.0, ay, (az + bz) / 2.0, seg + 2.0, 1.6, 1.6,
              pitch=math.degrees(math.atan2(bz - az, bx - ax)))
    for px, py2, pz in pts[1:-1]:
        b.ell("cafe_string_bulb", "bulb", px, py2, pz - 3.0, 4.5, 4.5, 5.5)
    b.light("cafe_light", cx, cy - s * 120.0, deck_top + 240.0, 900.0, 1400.0, (255, 214, 170))
    bump("cafes")
    log("built " + what)
    return True


# ------------------------------------------------------------------ fountain forecourts
def fountain(b, clear, rng, cx, s, what):
    cy = side_line(s, D_FOUNTAIN)
    if not clear_of_avenue(cx, 960.0, AVE_KEEP, what):
        return False
    gr = site(clear, cx, cy, 960.0, 960.0, 720.0, GRADE_DECK, what)
    if gr is None:
        return False
    mn, mx, cz = gr
    pave_top = mx + 14.0
    b.cyl("fountain_pave", "pave", cx, cy, (mn - 20.0 + pave_top) / 2.0, pave_top - (mn - 20.0), 830.0)
    b.cyl("fountain_pave_ring", "stone", cx, cy, pave_top + 2.0, 4.0, 640.0)
    rim_r = 480.0
    rim_bot = pave_top - 6.0
    for k in range(12):
        a = k * 360.0 / 12.0 + rng.uniform(-1.5, 1.5)
        bx, by = rel(cx, cy, a, rim_r, 0.0)
        b.box("fountain_rim", "stone", bx, by, rim_bot + 42.0, 262.0, 44.0, 96.0, yaw=a + 90.0)
        b.box("fountain_rim_cap", "pave", bx, by, rim_bot + 94.0, 270.0, 54.0, 8.0, yaw=a + 90.0)
    basin_floor = pave_top + 8.0
    b.cyl("fountain_floor", "black", cx, cy, basin_floor, 6.0, rim_r - 16.0)
    water_top = pave_top + 58.0
    b.cyl("fountain_water", "water", cx, cy, water_top - 2.0, 4.0, rim_r - 20.0)
    b.cyl("fountain_nozzle_c", "steel", cx, cy, basin_floor + 10.0, 22.0, 14.0)
    b.cyl("fountain_jet_c", "jet", cx, cy, water_top + 190.0, 380.0, 7.0)
    b.cyl("fountain_jet_c2", "jet", cx, cy, water_top + 430.0, 120.0, 13.0)
    b.ell("fountain_foam_c", "jet", cx, cy, water_top + 4.0, 46.0, 46.0, 10.0)
    b.ell("fountain_mist", "jet", cx, cy, water_top + 470.0, 58.0, 58.0, 22.0)
    for k in range(8):
        a = k * 45.0 + 20.0
        jx, jy = rel(cx, cy, a, 330.0, 0.0)
        h = rng.uniform(130.0, 210.0)
        b.cyl("fountain_nozzle", "steel", jx, jy, basin_floor + 9.0, 18.0, 9.0)
        b.cyl("fountain_jet", "jet", jx, jy, water_top + h / 2.0, h, 4.5)
        b.ell("fountain_foam", "jet", jx, jy, water_top + 3.0, 24.0, 24.0, 7.0)
        ux, uy = rel(cx, cy, a + 22.0, 415.0, 0.0)
        b.cyl("fountain_uplight", "bulb", ux, uy, basin_floor + 5.0, 5.0, 12.0)
    for dx in (-700.0, 700.0):       # benches on the round, facing the water
        b.box("fountain_bench_seat", "stone", cx + dx, cy, pave_top + 42.0, 190.0, 52.0, 8.0)
        b.box("fountain_bench_back", "stone", cx + dx + (30.0 if dx > 0 else -30.0), cy, pave_top + 74.0,
              8.0, 52.0, 64.0)
        for dy in (-18.0, 18.0):
            b.box("fountain_bench_leg", "black", cx + dx, cy + dy, pave_top + 22.0, 170.0, 8.0, 44.0)
    b.light("fountain_light", cx, cy, water_top + 260.0, 1200.0, 1800.0, (195, 228, 255))
    bump("fountain forecourts")
    log("built " + what)
    return True


# ------------------------------------------------------------------ the run
def run():
    load_materials()      # before anything is destroyed: a material failure leaves the old build standing
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed " + str(len(gone)) + " old " + P + "* actors (no other actor touched)")
    log("boulevard y " + str(int(BLVD_Y0)) + ".." + str(int(BLVD_Y1)) + ", x " + str(int(X0)) + ".." + str(int(X1))
        + "; avenues crossing it: " + ", ".join(str(int(a0)) + ".." + str(int(a1)) for a0, a1 in AVES))
    rng = random.Random(1147088)
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()

    # Two fountain forecourts first (they claim their ground), one per side inside the check view.
    fountain(b, clear, rng, -50300.0, 1, "north fountain forecourt at x -50300")
    fountain(b, clear, rng, -45000.0, -1, "south fountain forecourt at x -45000")

    # Per-side bays: tower at +700, cafe at +2000, canopy at +4200, blade at +5450 in each 60 m bay.
    # The south side is offset half a bay so towers and canopies stagger across the street.
    for s, bay0 in ((1, -61500.0), (-1, -58500.0)):
        side_name = "north (S4)" if s > 0 else "south (S5)"
        bay = bay0
        k = 0
        while bay < X1:
            tag = side_name + " bay at x " + str(int(bay))
            marquee_tower(b, clear, rng, bay + 700.0, s, tag + " marquee tower",
                          TOWER_NAMES[(k + (0 if s > 0 else 7)) % len(TOWER_NAMES)], NEONS[k % len(NEONS)])
            cafe(b, clear, rng, bay + 2000.0, s, tag + " pavement cafe")
            canopy(b, clear, bay + 4200.0, s, tag + " porte-cochere canopy", NEONS[(k + 1) % len(NEONS)])
            blade_sign(b, clear, bay + 5450.0, s, tag + " blade sign",
                       BLADE_NAMES[(k + (0 if s > 0 else 9)) % len(BLADE_NAMES)], NEONS[(k + 2) % len(NEONS)])
            bay += BAY
            k += 1

    # Continuous lit arcade ribbon along both frontage lines, 14.5 m segments end to end
    # (short segments, so a junction only takes out the couple that straddle its corner).
    for s in (1, -1):
        side_name = "north (S4)" if s > 0 else "south (S5)"
        seg = -60750.0
        j = 0
        while seg < X1:
            arcade_segment(b, clear, seg, s, side_name + " arcade segment at x " + str(int(seg)),
                           NEONS[(j + (0 if s > 0 else 1)) % len(NEONS)])
            seg += 1500.0
            j += 1

    # Palm rows with uplights, about every 18 m, staggered between the sides (corner palms of the
    # fountain forecourts are part of those claims already, so these go round them).
    placed = 0
    for s, x_start in ((1, -61000.0), (-1, -60100.0)):
        side_name = "north (S4)" if s > 0 else "south (S5)"
        x = x_start
        while x < X1:
            if clear_of_avenue(x, 450.0, PALM_KEEP, side_name + " palm at x " + str(int(x))):
                if try_palm(b, clear, rng, x, side_line(s, D_PALM),
                            side_name + " palm at x " + str(int(x)), with_light=(placed % 5 == 0)):
                    placed += 1
            x += 1800.0
    log("palms placed: " + str(placed))

    n_lights = len(b.lights)
    b.flush()
    log("point lights placed by this run: " + str(n_lights) + " (cap " + str(LIGHT_MAX) + ")")
    log("clearance blocks hit: " + str(clear.skipped))
    log("placed: " + ", ".join(key + " " + str(COUNT[key]) for key in sorted(COUNT)))


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: " + str(e) + "\n" + traceback.format_exc()[-2000:])
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
