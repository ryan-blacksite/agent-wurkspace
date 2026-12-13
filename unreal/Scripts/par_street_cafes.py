"""par_street_cafes: Paris-style street cafes along the boulevards (job 584).

SWARM.md table row 584, word for word:
"| 584 | `par_street_cafes` | Paris-style street cafes along the boulevards: awnings, small round
tables and woven chairs facing the street, planters, heaters, menus on stands | `pscfx_` |
`City/Paradise/StreetCafes` |  | open |"

Governing rules (RULES.md "City build-out rules" and SWARM.md Wave 2 / utopia notes): additions only,
never move, hide or delete anything already built; the only actors destroyed are this job's own
`pscfx_` prefix at the start of the run; check every spot with `city_clear.Clearance` before placing
and claim it after; stand pieces on traced ground (`clear.ground(x, y)`), never a guessed height;
stay inside this job's places; no people, no real brands; every RULES.md review pass holds; no final pass.

Which boulevards, and why not the other named ones: this job dresses the Axis boulevard
(`city_plan.AXIS`, the 30 m boulevard on the tower's axis) and the north-south avenues of the plan
(the four downtown avenues of `city_plan.AVENUES` carried out through
`outskirts_plan.NEW_AVENUES` / `RING2_AVENUES` / `RING3_AVENUES`, merged at run time by centre line).
The Paseo promenade already has its cafes from jobs 18-19 (`street_life.py`) and Halcyon Boulevard
in Uptown already has job 68's cafe terraces, so neither is touched. The tram loop roads
(`district_plan.TRAM_LOOP`: the Paseo median, the south and north edge roads and the outer edge
avenue) are skipped for the same reason job 555 skipped them. No piece is ever placed on a road:
a cafe is built only where a short downward trace (`Site.tops`, job 68's recipe) finds every sample
point standing on a job-34 / ring-road sidewalk slab (`*_walk_*`, `*_base_course`, corner/fillet
pads), and the whole terrace footprint (pad, awning, heaters) passes `city_clear` first - a pitched
sidewalk slab topping out within 25 cm of the terrace foot is the surface it stands on, not an
obstacle (job 68/87's street-slab exception, as in job 555); anything else in the box blocks and
the spot is skipped and logged. Terraces stay on the block-side strip of the 5 m sidewalk
(2.3 m deep against the block line, 2.1 m of clear walk left at the kerb), stop 6.5 m short of
every junction, and never enter the River Walk keep-out or Ryan's protected tower plot.

What it builds (label prefix pscfx_, folder City/Paradise/StreetCafes, existing materials and
engine shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to 22 Parisian cafe terraces (at most two per pavement side), round-robin across the
  boulevards so they spread along every one instead of filling the first street; each side is
  scanned from its downtown end outward, where the shopfronts already stand. Each terrace:
  - a pale paved pad with stone border strips, sunk into the sidewalk grade so a pitched
    pavement never leaves a gap under it;
  - a striped awning (cream and deep green / red / teal / navy stripes, cycling) on four black
    posts with brass collars: side and front beams under the fabric, a valance on the street
    edge with the cafe's invented name lit on it, and a row of warm festoon bulbs under the
    front beam;
  - three small round marble tables, each with two woven rattan bistro chairs pulled up on the
    block side and facing the street (the classic Paris row: chair behind its table, both
    turned to the boulevard), an espresso cup and saucer and a tiny vase on every table;
  - two stone flower planters along the street edge between the tables (soil, clipped green
    shrubs, white and gold flowers);
  - two mushroom patio heaters at the back corners (black pole and reflector, warm glow disc);
  - an A-frame menu stand at the front corner facing the street (cream panel, dark menu lines);
  - one warm shadowless point light under the awning.
Every footprint is checked with `city_clear.Clearance` before anything is built there and claimed
after. Blocked, steep or ungrounded spots are skipped and logged. Repeated parts are instanced
(one ISM actor per part, mesh and material); lights cast no shadows.

Run in the live editor (PC session only, after the street jobs 15/20/32/34 and the ring roads):
    py "Scripts/par_street_cafes.py"
Log: par_street_cafes.txt next to this script. Safe to re-run: it destroys every pscfx_ actor first
(after the existing-material check passes, so a missing material stops the run before anything
is lost) and then rebuilds the same cafes.
"""
import math
import os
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

P = "pscfx_"
FOLDER = "City/Paradise/StreetCafes"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

SF = "/Game/City/Storefronts/"
SFM = SF + "MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "paving": [SFM + "MI_SF_Paving", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone": [SFM + "MI_SF_PaleStone", LX + "M_Lifex_TableTop"],
    "table_top": [LX + "M_Lifex_TableTop", SFM + "MI_SF_PaleStone"],
    "black": [SFM + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", SFM + "MI_SF_BlackMetal"],
    "brass": [SFM + "MI_SF_BrassGold"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "cream": [SFM + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awn_red": [LX + "M_Lifex_AwningRed", LX + "M_Lifex_UmbNavy"],
    "awn_teal": [LX + "M_Lifex_AwningTeal", LX + "M_Lifex_UmbSage"],
    "awn_green": [SF + "M_SF_AwningGreen", LX + "M_Lifex_UmbSage"],
    "awn_navy": [LX + "M_Lifex_UmbNavy", SFM + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SFM + "MI_SF_PaleStone"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA", LX + "M_Lifex_Leaf"],
    "flower_w": [LX + "M_Lifex_FlowerWhite"],
    "flower_g": [LX + "M_Lifex_FlowerGold"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "cup": [LX + "M_Lifex_UmbCream", LX + "M_Lifex_TableTop"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# Invented cafe names (flowers, birds and plain French words; no real brands). At most 22 cafes are
# ever built, one name each.
CAFE_NAMES = ["CAFE OPALINE", "CAFE LILAS", "CAFE AURELE", "CAFE BRUME", "CAFE EGLANTINE",
              "CAFE GLYCINE", "CAFE HORTENSE", "CAFE IRIS", "CAFE JACINTHE", "CAFE KERMESSE",
              "CAFE LOTUS", "CAFE MARGOT", "CAFE NERINE", "CAFE ONDINE", "CAFE PIVOINE",
              "CAFE ROSALBA", "CAFE SOLENE", "CAFE TILLEUL", "CAFE VIOLETTE", "CAFE ZEPHYR",
              "CAFE FAUVETTE", "CAFE DELPHINE"]
AWNING_COLOURS = ["awn_green", "awn_red", "awn_teal", "awn_navy"]   # stripe colour cycles per cafe

# The shared street section (city_grid / out_roads / ring roads): a 30 m street reservation,
# carriageway half width 1000 from the centre line, sidewalk concrete 1025..1470, block line 1500.
DIST_C = 1355.0           # terrace centre, distance from the street centre line
DIST0, DIST1 = 1225.0, 1485.0   # checked/claimed strip (pad 1240..1470, awning fabric to 1230..1480)
TERRACE_LEN = 800.0       # length along the street
SPREAD = 40.0             # max sidewalk height spread under a terrace (its pad skirt reaches below the low side)
TRIM = 650.0              # terraces stop this far short of every junction carriageway
MAX_CAFES = 22
MAX_PER_SIDE = 2
MAX_LIGHTS = 22           # one warm point light per cafe at most; the rest of the glow is emissive
STEP_TRY = 450.0          # how far along the street to the next try after a rejected spot
STEP_PLACED = 1300.0      # next try centre after a cafe (800 terrace + 500 clear pavement)
TRIES_PER_TURN = 50
MAX_ATTEMPTS = 4000
PAD_T = 7.0               # pad top, cm over the highest ground sample (the frame datum)

# Sidewalk / street-slab actor label prefixes (jobs 15, 34, ring2_roads, ring3_roads_r). A terrace
# sample must stand on one of the walk prefixes; the surface prefixes also cover the street-slab
# exception in the clearance check (a pitched slab is the surface, not an obstacle).
WALK_LABELS = ("gridx_walk", "oroadx_walk", "r2rdx_walk", "r3rdx_walk",
               "gridx_base_course", "oroadx_base_course", "r2rdx_base_course", "r3rdx_base_course",
               "gridx_corner_pad", "oroadx_corner_pad", "r2rdx_corner_pad", "r3rdx_corner_pad",
               "gridx_fillet_pad", "oroadx_fillet_pad", "r2rdx_fillet_pad", "r3rdx_fillet_pad")
SURF_LABELS = WALK_LABELS + ("gridx_asph", "oroadx_asph", "r2rdx_asph", "r3rdx_asph")
SURF_TOL = 25.0           # a street slab topping out within this of a piece's foot is its surface

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
_text_mat = [None]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should always exist): {path}")
    log(f"materials: {len(M)} existing assets loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            base = _m.get_base_material() if hasattr(_m, "get_base_material") else None
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("bulb", "glow", "glass", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key). Sizes in cm. Texts and point lights
    ride along and merge."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]))):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            suffix = (mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name())
            ism_actor(f"{label}_{mk}_{suffix}" if mk else f"{label}_{suffix}",
                      mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} point lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if _text_mat[0] is None:
        _text_mat[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_PLAIN)
        if _text_mat[0] is None:
            log("  text materials missing: signs use the default text material")
    if _text_mat[0] is not None:
        c.set_editor_property("text_material", _text_mat[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("point lights", 0) >= MAX_LIGHTS:
        log(f"  point light cap reached ({MAX_LIGHTS}): {label} is emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("point lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward/outward, ly left/along) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx toward the street, ly along it, z up from oz (the highest traced sidewalk
    sample under the terrace; the pad top is at PAD_T over it)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ street reading and clearance
class Site:
    """Reads the boulevards' sidewalks (the actor a downward trace stands on) and wraps city_clear
    for this run."""

    def __init__(self, clear):
        self.C = clear
        self._surf = {}
        self._ign = None
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    def under(self, x, y, top):
        """Label of the actor whose top face is the surface at (x, y, top), or None. Short trace
        through that surface (job 68's recipe): city_clear's obstacle index leaves out every box
        under SURFACE_H, so sidewalk slabs are read from the trace instead."""
        if self._ign is None:
            self._ign = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
        ignore = list(self._ign)
        for _ in range(6):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, top + 20.0),
                                                       unreal.Vector(x, y, top - 20.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            a = t[9] if len(t) > 9 else None
            if a is None:
                return None
            lab = a.get_actor_label()
            if "HLOD" in lab or a.get_class().get_name().startswith("Landscape"):
                ignore.append(a)
                continue
            return lab
        return None

    def surface(self, x, y):
        """(top z, actor label) at (x, y) on a 25 cm cache grid, or (None, None)."""
        k = (int(round(x / 25.0)) * 25.0, int(round(y / 25.0)) * 25.0)
        if k not in self._surf:
            g = self.C.ground(k[0], k[1])
            lab = self.under(k[0], k[1], g) if g is not None else None
            self._surf[k] = (g, lab)
        return self._surf[k]

    def tops(self, pts):
        """Traced tops at pts if every point stands on a sidewalk slab, else None."""
        zs = []
        for (x, y) in pts:
            g, lab = self.surface(x, y)
            if g is None or lab is None or not lab.startswith(WALK_LABELS):
                return None
            zs.append(g)
        return zs

    def street_clear(self, x0, x1, y0, y1, z0, z1, what):
        """city_clear gate for a piece standing on a boulevard sidewalk: `Clearance.blocked_by`
        (margin 10), with job 68/87's street-slab exception - a sidewalk or carriageway slab whose
        box tops out within SURF_TOL of the piece's foot is the surface it stands on (on a grade
        its pitched instance box stands taller than SURFACE_H and would otherwise block its own
        furniture). Anything else in the box blocks. False spots are skipped and logged."""
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        why = self.C.blocked_by(q[0], q[1], q[2], q[3], q[4], q[5], margin=10.0)
        if why is None:
            return True
        if not str(why).startswith(SURF_LABELS):
            self.C.skipped += 1
            log(f"skip {what}: blocked by {why}")
            return False
        for i in self.C._hits(q, 10.0):
            b, who = self.C.boxes[i]
            if b is not None and str(who).startswith(SURF_LABELS) and b[5] <= q[4] + SURF_TOL:
                continue
            self.C.skipped += 1
            log(f"skip {what}: blocked by {who} (street surface left out of the check)")
            return False
        return True

    def claim(self, x0, x1, y0, y1, z0, z1):
        self.C.claim(x0, x1, y0, y1, z0, z1)


def build_module(B, fn, what):
    """Build one cafe into a sub-batch and merge it only if it queued cleanly; a builder error loses
    that cafe (logged), never the run. Returns True when merged."""
    sub = Batch()
    snap = dict(COUNT)
    try:
        fn(sub)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"FAILED {what}: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    B.merge(sub)
    return True


# ------------------------------------------------------------------ parts (all in a Frame, z from the frame)
def bistro_chair(f, lx, ly):
    """One woven rattan bistro chair facing the street (+lx): seat, three back slats on two stiles,
    four black legs. f is the cafe frame; the chair stands on the pad top."""
    cf = f.sub(lx, ly, dz=PAD_T)
    for dx in (-17.0, 17.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 42.0, 3.0, 3.0)
    cf.box("chair_seat", "rattan", 0.0, 0.0, 42.0, 46.0, 42.0, 44.0)
    cf.box("chair_seat_edge", "rattan", 0.0, 0.0, 46.0, 48.5, 44.0, 46.0)
    for dy in (-19.0, 19.0):
        cf.box("chair_stile", "rattan", -20.0, dy, 48.5, 88.0, 4.0, 3.5)
    for z0 in (56.0, 68.0, 80.0):
        cf.box("chair_slat", "rattan", -20.0, 0.0, z0, z0 + 8.0, 4.0, 42.0)
    cf.box("chair_toprail", "rattan", -20.0, 0.0, 85.0, 91.0, 5.0, 45.0)
    bump("chairs")


def bistro_table(f, lx, ly):
    """One small round marble cafe table with a pedestal, on the pad top: espresso cup and saucer,
    a tiny vase with a leaf."""
    tf = f.sub(lx, ly, dz=PAD_T)
    tf.cyl("table_foot", "black", 0.0, 0.0, 0.0, 3.0, 22.0)
    tf.cyl("table_stem", "black", 0.0, 0.0, 3.0, 68.0, 3.0)
    tf.cyl("table_collar", "brass", 0.0, 0.0, 60.0, 66.0, 5.0)
    tf.cyl("table_top", "table_top", 0.0, 0.0, 68.0, 72.0, 36.0)
    tf.cyl("table_rim", "brass", 0.0, 0.0, 67.0, 68.5, 36.5)
    tf.cyl("saucer", "cup", -10.0, -12.0, 72.0, 73.0, 6.5)
    tf.cyl("cup", "cup", -10.0, -12.0, 73.0, 78.0, 3.8)
    tf.cyl("coffee", "black", -10.0, -12.0, 77.5, 78.4, 3.0)
    tf.cyl("vase", "awn_teal", 12.0, 14.0, 72.0, 79.0, 2.2)
    tf.ell("vase_leaf", "leaf", 12.0, 14.0, 82.0, 4.0, 4.0, 5.0)
    bump("tables")


def flower_planter(f, lx, ly):
    """A stone flower trough on the pad top: four walls and a rim round a soil bed (soil top 5 cm
    below the wall top), clipped shrubs and white/gold flowers on it."""
    pf = f.sub(lx, ly, dz=PAD_T)
    for dx in (-13.0, 13.0):
        pf.box("trough_wall", "planter", dx, 0.0, 2.0, 44.0, 6.0, 170.0)
        pf.box("trough_rim", "planter", dx, 0.0, 44.0, 50.0, 10.0, 178.0)
    for dy in (-82.0, 82.0):
        pf.box("trough_wall", "planter", 0.0, dy, 2.0, 44.0, 20.0, 6.0)
        pf.box("trough_rim", "planter", 0.0, dy, 44.0, 50.0, 10.0, 24.0)
    pf.box("trough_plinth", "planter", 0.0, 0.0, 0.0, 3.0, 36.0, 182.0)
    pf.box("trough_soil", "soil", 0.0, 0.0, 38.0, 45.0, 20.0, 158.0)
    for dy in (-52.0, 0.0, 52.0):
        pf.ell("trough_shrub", "leaf", 0.0, dy, 56.0, 14.0, 27.0, 18.0)
    for i, dy in enumerate((-64.0, -26.0, 26.0, 64.0)):
        pf.ell("trough_flower", "flower_w" if i % 2 == 0 else "flower_g",
               -6.0 if i % 2 == 0 else 6.0, dy, 62.0, 6.0, 6.0, 5.0)
    bump("planters")


def patio_heater(f, lx, ly):
    """A mushroom patio heater on the pad top: weighted base, black pole, steel burner, dark
    reflector cap and a warm glow disc under it."""
    hf = f.sub(lx, ly, dz=PAD_T)
    hf.cyl("heater_base", "black", 0.0, 0.0, 0.0, 4.0, 16.0)
    hf.cyl("heater_pole", "black", 0.0, 0.0, 4.0, 150.0, 2.2)
    hf.cyl("heater_burner", "steel", 0.0, 0.0, 142.0, 158.0, 7.0)
    hf.cyl("heater_glow", "glow", 0.0, 0.0, 158.0, 161.0, 15.0)
    hf.ell("heater_cap", "black", 0.0, 0.0, 168.0, 28.0, 28.0, 9.0)
    hf.cyl("heater_finial", "brass", 0.0, 0.0, 174.0, 180.0, 3.5)
    bump("heaters")


def menu_stand(f, lx, ly):
    """An A-frame menu stand facing the street (+lx): two board panels meeting at a hinge bar, a
    cream panel on the street face with dark menu lines pitched flush with the board."""
    mf = f.sub(lx, ly, dz=PAD_T)
    mf.boxc("menu_board_front", "black", 12.0, 0.0, 43.0, 3.0, 58.0, 88.0, pitch=12.0)
    mf.boxc("menu_board_back", "black", -12.0, 0.0, 43.0, 3.0, 58.0, 88.0, pitch=-12.0)
    mf.boxc("menu_hinge", "brass", 0.0, 0.0, 85.0, 5.0, 62.0, 5.0)
    # cream panel proud of the front board's face (board centre (12,43), face dir (cos12, sin12) in (lx,z))
    pcx, pcz = 12.0 + 2.2 * math.cos(math.radians(12.0)), 43.0 + 2.2 * math.sin(math.radians(12.0))
    mf.boxc("menu_panel", "cream", pcx, 0.0, pcz, 1.2, 50.0, 74.0, pitch=12.0)
    for h in (-24.0, -8.0, 8.0, 24.0):
        lx2 = pcx + 1.1 * math.cos(math.radians(12.0)) - h * math.sin(math.radians(12.0))
        lz2 = pcz + 1.1 * math.sin(math.radians(12.0)) + h * math.cos(math.radians(12.0))
        mf.boxc("menu_line", "black", lx2, 0.0, lz2, 0.8, 38.0, 2.2, pitch=12.0)
    bump("menu stands")


def cafe_terrace(f, name, colour_mk, skirt):
    """One Parisian cafe terrace in frame f (lx toward the street, ly along it, z from the highest
    sidewalk sample). skirt is how far the pad reaches below that datum (the lowest sample)."""
    # paved pad: top at PAD_T over the datum, skirted down past the lowest ground sample
    f.box("cafe_pad", "paving", 0.0, 0.0, skirt, PAD_T, 230.0, TERRACE_LEN)
    for lx in (-108.0, 108.0):
        f.box("pad_border", "stone", lx, 0.0, PAD_T, PAD_T + 1.2, 14.0, TERRACE_LEN - 20.0)
    # awning posts on the pad (front pair shorter: the fabric slopes down toward the street)
    for lx, top in ((104.0, 256.0), (-104.0, 290.0)):
        for ly in (-368.0, 368.0):
            f.cyl("awn_base", "black", lx, ly, PAD_T, PAD_T + 3.0, 9.0)
            f.cyl("awn_post", "black", lx, ly, PAD_T, top, 2.5)
    for ly in (-368.0, 368.0):
        f.cyl("awn_collar", "brass", 104.0, ly, 196.0, 200.0, 4.0)
    # beams under the fabric edges
    f.box("awn_beam_front", "black", 112.0, 0.0, 256.0, 262.0, 6.0, TERRACE_LEN - 20.0)
    f.box("awn_beam_back", "black", -112.0, 0.0, 290.0, 296.0, 6.0, TERRACE_LEN - 20.0)
    for ly in (-380.0, 380.0):
        f.boxc("awn_beam_side", "black", 0.0, ly, 276.0, 250.0, 6.0, 6.0, pitch=-8.2)
    # striped fabric: eight 100 cm stripes across the 800 cm length, sloping down to the street
    for i in range(8):
        mk = "cream" if i % 2 == 0 else colour_mk
        f.boxc("awning", mk, 0.0, -350.0 + 100.0 * i, 280.0, 252.0, 100.0, 3.0, pitch=-8.2)
    # valance on the street edge with the lit name 1.5 cm proud of its face
    f.box("awning_valance", colour_mk, 124.0, 0.0, 234.0, 262.0, 3.0, TERRACE_LEN)
    f.box("valance_trim", "cream", 124.0, 0.0, 231.0, 234.0, 4.0, TERRACE_LEN)
    f.text("cafe_sign", name, 127.0, 0.0, 248.0, 23.0, (255, 214, 160))
    # festoon bulbs under the front beam
    for i in range(9):
        ly = -350.0 + 87.5 * i
        f.cyl("festoon_drop", "black", 112.0, ly, 248.0, 256.0, 0.6)
        f.ell("festoon_bulb", "bulb", 112.0, ly, 245.0, 2.4, 2.4, 3.2)
    # three bistro sets: two woven chairs on the block side facing the street, table in front
    for ly in (-260.0, 0.0, 260.0):
        bistro_table(f, 18.0, ly)
        bistro_chair(f, -55.0, ly - 27.0)
        bistro_chair(f, -55.0, ly + 27.0)
    # planters along the street edge, heaters at the back corners, menu stand at the front corner
    flower_planter(f, 96.0, -180.0)
    flower_planter(f, 96.0, 180.0)
    patio_heater(f, -78.0, -375.0)
    patio_heater(f, -78.0, 375.0)
    menu_stand(f, 62.0, 330.0)
    f.light("cafe", 0.0, 0.0, 238.0, 350.0, 700.0)
    bump("cafes")
    bump("awnings")


# ------------------------------------------------------------------ which boulevards, and their runs
def merge_spans(spans):
    """Merge overlapping or touching (a, b) spans."""
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1] + 1.0:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def subtract_runs(lo, hi, forbids):
    """[lo, hi] minus the forbidden spans, keeping runs long enough for one terrace (800 + margin)."""
    runs = []
    s = lo
    for f0, f1 in merge_spans([(max(a, lo), min(b, hi)) for a, b in forbids if b > lo and a < hi]):
        if f0 > s + 1.0:
            runs.append((s, f0))
        s = max(s, f1)
    if s < hi - 1.0:
        runs.append((s, hi))
    return [(a, b) for a, b in runs if b - a >= TERRACE_LEN + 20.0]


def boulevards():
    """The streets this job dresses: the Axis boulevard (east-west) and every north-south avenue
    of the plan (downtown avenues carried out through the rings, merged by centre line), tram-loop
    roads skipped. Returns [(kind, centre, runs, label)] with kind 'ns' (avenue along y, centre x)
    or 'ew' (Axis along x, centre y), runs split at every junction and trimmed TRIM short of it."""
    tram_xs = {p[0] for p in DP.TRAM_LOOP}
    tram_ys = {p[1] for p in DP.TRAM_LOOP}
    ns_rects = list(CP.AVENUES) + list(OP.NEW_AVENUES) + list(OP.RING2_AVENUES) + list(OP.RING3_AVENUES)
    ew_rects = (list(CP.CROSS_STREETS) + list(OP.NEW_CROSS_STREETS) +
                list(OP.RING2_CROSS_STREETS) + list(OP.RING3_CROSS_STREETS))
    by_centre = {}
    for r in ns_rects:
        if r[1] - r[0] >= r[3] - r[2]:
            continue
        by_centre.setdefault((r[0] + r[1]) / 2.0, []).append((r[2], r[3]))
    streets = []
    # the Axis boulevard first (it is the named boulevard of the downtown plan)
    ax = CP.AXIS
    acy = (ax[2] + ax[3]) / 2.0
    if acy not in tram_ys:
        forb = []
        for r in ns_rects + [CP.PASEO_ROAD]:
            if r[2] - 1.0 <= acy <= r[3] + 1.0:
                forb.append((r[0] - TRIM, r[1] + TRIM))
        runs = subtract_runs(ax[0], ax[1], forb)
        if runs:
            streets.append(("ew", acy, runs, "Axis boulevard"))
    for cx in sorted(by_centre, reverse=True):     # downtown avenues first, then outward west
        if cx in tram_xs:
            log(f"avenue x {cx:.0f}: on the tram loop, skipped")
            continue
        forb = []
        for r in ew_rects:
            if r[0] - 1.0 <= cx <= r[1] + 1.0:
                forb.append((r[2] - TRIM, r[3] + TRIM))
        runs = []
        for lo, hi in merge_spans(by_centre[cx]):
            runs += subtract_runs(lo, hi, forb)
        if runs:
            streets.append(("ns", cx, runs, f"avenue x {cx:.0f}"))
    log("boulevards: " + "; ".join(f"{lab} ({len(runs)} runs)" for _, _, runs, lab in streets))
    return streets


def in_riverwalk(x0, x1, y0, y1):
    """True when the box meets the River Walk keep-out (district_plan.RW_SITE)."""
    r = DP.RW_SITE
    return x0 < r[1] and r[0] < x1 and y0 < r[3] and r[2] < y1


# ------------------------------------------------------------------ dressing one pavement side
class Side:
    """Scan state for one pavement side of one street: which run, where the next try centre is,
    how many cafes it has taken."""

    def __init__(self, kind, centre, runs, sg, label):
        self.kind, self.centre, self.runs, self.sg, self.label = kind, centre, runs, sg, label
        # start scanning at the city-centre end of the street (downtown first, where the
        # shopfronts a cafe terrace belongs to already stand) and work outward along it
        target = 0.0 if kind == "ns" else -29000.0
        self.run_i, self.t, best = 0, runs[0][0] + TERRACE_LEN / 2.0, None
        for i, (lo, hi) in enumerate(runs):
            t = min(max(target, lo + TERRACE_LEN / 2.0), hi - TERRACE_LEN / 2.0)
            if best is None or abs(t - target) < best:
                self.run_i, self.t, best = i, t, abs(t - target)
        self.placed = 0
        self.done = False
        self.tried = 0
        self.no_ground = 0

    def advance(self, step):
        self.t += step
        while self.run_i < len(self.runs) and self.t + TERRACE_LEN / 2.0 > self.runs[self.run_i][1]:
            self.run_i += 1
            if self.run_i < len(self.runs):
                self.t = self.runs[self.run_i][0] + TERRACE_LEN / 2.0
        if self.run_i >= len(self.runs):
            self.done = True

    def spots(self):
        """(frame origin, yaw, clearance box) for a terrace centred at the current try point."""
        t, sg, c = self.t, self.sg, self.centre
        if self.kind == "ns":
            yaw = 180.0 if sg > 0 else 0.0
            ox, oy = c + sg * DIST_C, t
            bx = sorted((c + sg * DIST0, c + sg * DIST1))
            by = (t - TERRACE_LEN / 2.0 - 5.0, t + TERRACE_LEN / 2.0 + 5.0)
            pts = [(c + sg * d, t + a) for d in (1270.0, DIST_C, 1440.0)
                   for a in (-360.0, -120.0, 120.0, 360.0)]
        else:
            yaw = -90.0 if sg > 0 else 90.0
            ox, oy = t, c + sg * DIST_C
            by = sorted((c + sg * DIST0, c + sg * DIST1))
            bx = (t - TERRACE_LEN / 2.0 - 5.0, t + TERRACE_LEN / 2.0 + 5.0)
            pts = [(t + a, c + sg * d) for d in (1270.0, DIST_C, 1440.0)
                   for a in (-360.0, -120.0, 120.0, 360.0)]
        return (ox, oy, yaw), pts, (bx[0], bx[1], by[0], by[1])


def try_place(S, B, side, name, colour_mk):
    """One try at the side's current point. True when a cafe was built and claimed there."""
    side.tried += 1
    (ox, oy, yaw), pts, (x0, x1, y0, y1) = side.spots()
    if in_riverwalk(x0, x1, y0, y1):
        return False
    zs = S.tops(pts)
    if zs is None or max(zs) - min(zs) > SPREAD:
        side.no_ground += 1
        return False
    oz = max(zs)
    skirt = (min(zs) - oz) - 10.0
    if side.kind == "ns":
        side_name = "east" if side.sg > 0 else "west"
    else:
        side_name = "north" if side.sg > 0 else "south"
    what = f"cafe {name} ({side.label}, {side_name} pavement, centre {side.t:.0f})"
    if not S.street_clear(x0, x1, y0, y1, oz + 2.0, oz + 330.0, what):
        return False
    if build_module(B, lambda sub, oxv=ox, oyv=oy, ozv=oz, yw=yaw, nm=name, cm=colour_mk, sk=skirt:
                    cafe_terrace(Frame(sub, oxv, oyv, ozv, yw), nm, cm, sk), what):
        S.claim(x0, x1, y0, y1, oz + 2.0, oz + 330.0)
        log(f"cafe {name} on the {side.label} at ({ox:.0f}, {oy:.0f})")
        return True
    return False


# ------------------------------------------------------------------ run
def run():
    load_materials()  # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    streets = boulevards()
    if not streets:
        log("no boulevard runs found in the plan files; nothing built")
        return
    clear = CC.Clearance(own_prefix=P, log=log)
    S = Site(clear)
    B = Batch()
    sides = []
    for kind, centre, runs, lab in streets:
        for sg in (-1.0, 1.0):
            sides.append(Side(kind, centre, runs, sg, lab))
    cafes = [0]
    attempts = [0]
    for _pass in range(3):
        if cafes[0] >= MAX_CAFES:
            break
        for side in sides:
            if cafes[0] >= MAX_CAFES or attempts[0] >= MAX_ATTEMPTS:
                break
            tries = 0
            while (not side.done and side.placed < MAX_PER_SIDE and tries < TRIES_PER_TURN
                   and cafes[0] < MAX_CAFES and attempts[0] < MAX_ATTEMPTS):
                name = CAFE_NAMES[cafes[0] % len(CAFE_NAMES)]
                colour_mk = AWNING_COLOURS[cafes[0] % len(AWNING_COLOURS)]
                attempts[0] += 1
                tries += 1
                if try_place(S, B, side, name, colour_mk):
                    side.placed += 1
                    cafes[0] += 1
                    side.advance(STEP_PLACED)
                    break
                side.advance(STEP_TRY)
        if all(s.done or s.placed >= MAX_PER_SIDE for s in sides):
            break
    for side in sides:
        if side.tried:
            log(f"  {side.label} ({'sg%+.0f' % side.sg}): {side.placed} cafes from {side.tried} tries "
                f"({side.no_ground} with no flat sidewalk under them)")
    if attempts[0] >= MAX_ATTEMPTS:
        log(f"stopped at the attempt cap ({MAX_ATTEMPTS})")

    B.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"clearance rejected {clear.skipped} candidate spot(s); "
        "spots with no flat sidewalk under them moved along quietly")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
