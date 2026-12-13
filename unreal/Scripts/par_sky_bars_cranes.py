"""par_sky_bars_cranes: a sky bar on a tower crane over the harbor (job 744).

SWARM.md job table, row 744, word for word:
"| 744 | `par_sky_bars_cranes` | Sky bars on cranes: a platform bar lifted on a tower crane over the
harbor, with seats around the rail and a lift up | `pskcx_` | `City/Paradise/SkyCraneBars` |  | open |"

Governing text (SWARM.md, "Passes on 662-711 and paradise layer 6 (717-758, Dec 13)", the part that
governs this job): "739-758 are add-only hangouts for every family, with the same rules as 697-716: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and
log where that finds nothing, invented names, no people, no real brands, no browns on furniture, never
Ryan's tower, clear of every earlier job's pieces. ... Anything in the bay stays clear of every boat
lane. Every RULES.md pass holds. No final pass."

What it builds (label prefix pskcx_, folder City/Paradise/SkyCraneBars; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- ONE tower-crane sky bar on the harbor quay: a white lattice mast (four chords, ring beams and X
  braces every ~2.9 m) on a concrete ballast plinth, a slewing deck with an operator cab, a triangular
  lattice jib reaching east over the water with a trolley, tie bars from a tower head with a red
  aviation beacon, and a counter-jib with a machinery house and hanging ballast slabs.
- A bar platform (12 x 9 m) hanging from the jib on four steel cables at 25.5 m over the quay: stone
  deck pavers on a dark steel slab, glass balustrade all round (open at the west docking gap), a
  central bar counter with four stools, a footrail and a lit back bar with bottles facing the arrival
  bridge, a slatted canopy over the bar on east posts with triangulated struts, pendant lights and
  festoon strings, sofas and armchairs facing inward around the rail with coffee and side tables,
  planters with shrubs at the corners, and an invented lit name ("THE SKYCRANE BAR").
- A lift up: a glazed lift shaft clamped to the west face of the mast from the quay to deck level,
  glass skin over a dark core with white floor bands, corner mullions, a visible lift car at the top,
  a ground entry with doors under a canopy, and a short glass docking bridge at deck level from the
  mast to the platform's west edge.
- Ground works on the quay: a stone entrance plaza west of the mast, a safety fence with a gate gap
  round the ballast plinth, a lit sign totem, bollard path lights, planters, palms and benches.
  Warm point lights cast no shadows and are capped; the rest of the night glow is emissive (LED
  strips, back-bar glow, beacons). No people, no real brands, no browns anywhere.
- Where (found at run time, nothing guessed in advance): candidate mast bases on dry quay land near
  the bay shore, south-east and north-east of Ryan's tower (never in the y -2500..2500 corridor its
  east windows look down, and Clearance's protected areas reject the tower itself). A candidate
  passes only with: dry traced ground at all base and plaza samples with spread at most 3 m, the
  platform centre over bay water (so the bar hangs over the harbor, within 13 m of the shore it
  stands on and clear of every mid-bay boat lane), outside the River Walk keep-out at its corners,
  centre and jib tip, and one clear `city_clear.Clearance` box over the whole crane (plaza to jib
  tip, ground to beacon) which also keeps it out of every other job's footprint. The first site
  that passes wins; every rejection is logged. If no site passes, nothing is built and the log
  says so. Clearance is made with allow_water=True because the platform and jib hang over the
  harbor by design (the job's own words); the mast base itself is still verified dry land by the
  ground samples above, so nothing stands in the water at ground level.

Run in the live editor (PC session only):
    py "Scripts/par_sky_bars_cranes.py"
Log: par_sky_bars_cranes.txt next to this script. Safe to re-run: it destroys every pskcx_ actor
first (after every reused asset path has been loaded, so a missing asset stops the run before
anything is destroyed) and then rebuilds the same crane on the same site.
Model: Muse Ember 1.1 (opencode-go)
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pskcx_"
FOLDER = "City/Paradise/SkyCraneBars"

WATER_Z = CP.WATER_Z
G = CP.G                                     # street/quay level, -3800
MAX_LIGHTS = 8

BAR_NAME = "THE SKYCRANE BAR"
TOTEM_NAME = "SKYCRANE"
TOTEM_SUB = "HARBOUR SKY BAR · LIFT"

# Crane dimensions (cm). Local frame: origin at the mast centre on the plinth top, +x east over the
# harbor (the jib and platform hang toward +x), +y north, z up. Yaw is 0 for every candidate site.
MAST_HALF = 95.0                             # chord centres at +-95 (section 190 + 16 cm chords)
MAST_TOP = 4000.0                            # plinth top to jib underside
SECTION = 4000.0 / 14.0                      # mast lattice section height (14 sections)
JIB_TIP = 2600.0                             # jib tip, local +x from the mast centre
JIB_BOT_Z = MAST_TOP + 40.0                  # bottom chord height over the plinth
JIB_TOP_Z = MAST_TOP + 230.0                 # top chord height
APEX_Z = MAST_TOP + 690.0                    # tower head top (beacon)
PLAT_CX = 1300.0                             # platform centre, local +x
PLAT_DX, PLAT_DY = 1200.0, 900.0             # platform 12 x 9 m
DECK_Z = 2550.0                              # platform deck top over the plinth (25.5 m up)
TROLLEY_X = (-325.0, 325.0)                  # trolley offsets from the platform centre, along the jib

PD = "/Game/Bay/ParkDetail/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. All paths verified under unreal/Content/.
MATS = {
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonedark": [PLZ + "M_PLZ_StoneDark"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "white": [PLZ + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "litwarm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "navred": [LX + "M_Lifex_AwningRed"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_teal": [LX + "M_Lifex_AwningTeal"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pskcx_ actor to clean up
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root,
                                                            new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "nav", "glass", "wire", "led")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def rodw(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (cables, braces, ties)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, r, yaw, pitch, 0.0)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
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
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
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
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def rodw(self, label, mk, alx, aly, az, blx, bly, bz, r):
        """A world-space rod between two points given in this frame (local z above oz)."""
        ax, ay = self.world(alx, aly)
        bx, by = self.world(blx, bly)
        self.b.rodw(label, mk, ax, ay, self.oz + az, bx, by, self.oz + bz, r)


# ------------------------------------------------------------------ small parts (from the proven paradise kits)
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 2.0, 18.0, 18.0)
    f.cyl("boll_pole", "black", lx, ly, z0, z0 + 66.0, 5.5)
    f.cyl("boll_band", "brass", lx, ly, z0 + 62.0, z0 + 68.0, 6.5)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 67.5, z0 + 84.0, 5.0)
    f.cyl("boll_cap", "black", lx, ly, z0 + 83.5, z0 + 90.0, 7.0)
    bump("bollard lights")


def palm_at(f, lx, ly, z0, variant=0):
    """A palm in a low round stone planter ring, with a shrub at its foot."""
    s = 0.95 + 0.08 * (variant % 3)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, variant * 71.0, s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, variant * 37.0, 0.65)
    bump("palms")


def planter_bed(f, lx, ly, z0, sx, sy, variant=0):
    """A low stone planter with soil and a row of leafy shrubs (no two surfaces coplanar)."""
    f.box("plant_wall", "planter", lx, ly, z0, z0 + 42.0, sx, sy)
    f.box("plant_soil", "soil", lx, ly, z0 + 42.0, z0 + 48.0, sx - 24.0, sy - 24.0)
    if sx >= sy:
        n = max(1, int(sx / 220.0))
        for i in range(n):
            px = lx - sx / 2.0 + (i + 0.5) * (sx / n)
            f.ell("plant_bush", "leaf" if (i + variant) % 2 else "leaf2", px, ly, z0 + 92.0, 62.0, 55.0, 48.0)
    else:
        n = max(1, int(sy / 220.0))
        for i in range(n):
            py = ly - sy / 2.0 + (i + 0.5) * (sy / n)
            f.ell("plant_bush", "leaf" if (i + variant) % 2 else "leaf2", lx, py, z0 + 92.0, 55.0, 62.0, 48.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw=0.0):
    """A stone bench: pale slats on steel end frames, backrest on the -ly side,
    so it faces local +ly of its own frame."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-24.0, 0.0, 24.0):
        bf.box("bench_seat", "concrete", 0.0, sy, 44.0, 49.0, 220.0, 18.0)
    for bz0, bz1 in ((68.0, 76.0), (92.0, 100.0)):
        bf.box("bench_back", "concrete", 0.0, -36.0, bz0, bz1, 220.0, 6.0)
    for sx in (-98.0, 98.0):
        bf.box("bench_leg", "darkmetal", sx, 0.0, -2.0, 44.0, 8.0, 62.0)
        bf.box("bench_backpost", "darkmetal", sx, -36.0, 44.0, 100.0, 6.0, 6.0)
    bump("benches")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushion, navy and cream pillows (no browns).
    Faces local +ly of its own frame."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 0.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    sf.box("sofa_cushion", "fabric_cream", 0.0, 4.0, 45.0, 63.0, 200.0, 72.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_cream", 52.0, -12.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "white", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "fabric_cream", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    bump("coffee tables")


def side_table(f, lx, ly, z0):
    f.cyl("stab_top", "white", lx, ly, z0 + 52.0, z0 + 57.0, 30.0)
    f.cyl("stab_post", "darkmetal", lx, ly, z0, z0 + 52.0, 4.0)
    f.cyl("stab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 19.0)
    bump("side tables")


def bar_stool(f, lx, ly, z0, yaw):
    """A counter stool facing local +ly (toward the bar): steel disc base and stem, padded seat."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("stool_base", "darkmetal", 0.0, 0.0, 0.0, 7.0, 24.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, 7.0, 68.0, 4.5)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, 24.0, 28.0, 18.0)
    sf.cyl("stool_seat", "fabric_navy", 0.0, 0.0, 68.0, 78.0, 22.0)
    bump("bar stools")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=60.0, step=260.0):
    """A sagging wire with warm bulbs between two world points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


# ------------------------------------------------------------------ the crane mast and jib
def build_mast(f):
    """The lattice mast: four white chords, ring beams and X braces at every section, a dark
    base frame and the slewing deck. Frame origin is the plinth top at the mast centre."""
    h = MAST_HALF
    for sx in (-h, h):
        for sy in (-h, h):
            f.box("mast_chord", "white", sx, sy, 0.0, MAST_TOP, 16.0, 16.0)
    f.box("mast_base", "darkmetal", 0.0, 0.0, 0.0, 46.0, 300.0, 300.0)
    f.cyl("slew_ring", "darkmetal", 0.0, 0.0, MAST_TOP + 6.0, MAST_TOP + 52.0, 150.0)
    f.box("slew_deck", "concrete", 0.0, 0.0, MAST_TOP + 52.0, MAST_TOP + 68.0, 360.0, 360.0)
    for k in range(14):
        z0, z1 = k * SECTION, (k + 1) * SECTION
        zm = (z0 + z1) / 2.0
        # ring beams at the section top, on all four faces
        for sy in (-h, h):
            f.box("mast_ring_x", "steel", 0.0, sy, z1 - 7.0, z1 + 7.0, 206.0, 8.0)
        for sx in (-h, h):
            f.box("mast_ring_y", "steel", sx, 0.0, z1 - 7.0, z1 + 7.0, 8.0, 182.0)
        # X braces on each face of this section (rods between the chord corners)
        for sy in (-h, h):   # north and south faces: rods in the x-z plane at y = +-h
            f.rodw("mast_brace", "steel", -h, sy, z0 + 8.0, h, sy, z1 - 8.0, 4.5)
            f.rodw("mast_brace", "steel", h, sy, z0 + 8.0, -h, sy, z1 - 8.0, 4.5)
        for sx in (-h, h):   # east and west faces
            f.rodw("mast_brace", "steel", sx, -h, z0 + 8.0, sx, h, z1 - 8.0, 4.5)
            f.rodw("mast_brace", "steel", sx, h, z0 + 8.0, sx, -h, z1 - 8.0, 4.5)
        # mid-height horizontal on the long faces keeps the lattice fine at this scale
        for sy in (-h, h):
            f.boxc("mast_mid_x", "steel", 0.0, sy, zm, 206.0, 7.0, 7.0)
    # operator cab hanging off the east face under the jib root, glass looking east over the harbor
    f.box("cab_body", "white", 265.0, 120.0, MAST_TOP - 300.0, MAST_TOP - 60.0, 150.0, 170.0)
    f.box("cab_glass", "glass", 343.0, 120.0, MAST_TOP - 270.0, MAST_TOP - 110.0, 6.0, 140.0)
    f.box("cab_glass_s", "glass", 265.0, 208.0, MAST_TOP - 270.0, MAST_TOP - 110.0, 120.0, 6.0)
    f.box("cab_roof", "darkmetal", 265.0, 120.0, MAST_TOP - 62.0, MAST_TOP - 52.0, 166.0, 186.0)
    f.rodw("cab_strut", "darkmetal", 110.0, 120.0, MAST_TOP - 330.0, 320.0, 120.0, MAST_TOP - 200.0, 5.0)
    bump("mast sections", 14)


def build_jib(f):
    """The triangular lattice jib east over the harbor, the counter-jib west with machinery house
    and ballast, the tower head with tie bars and the red beacon. Frame origin as build_mast."""
    zb, zt = JIB_BOT_Z, JIB_TOP_Z
    # bottom chords (pair) and top chord (single), continuous boxes
    for sy in (-75.0, 75.0):
        f.box("jib_bot", "white", (180.0 + JIB_TIP) / 2.0, sy, zb - 7.0, zb + 7.0, JIB_TIP - 180.0, 13.0)
    f.box("jib_top_chord", "white", (180.0 + JIB_TIP) / 2.0, 0.0, zt - 7.0, zt + 7.0, JIB_TIP - 180.0, 13.0)
    xs = [180.0 + 202.0 * i for i in range(13)]           # bay nodes to x 2604 ~ tip
    for x in xs:
        if x > JIB_TIP + 20.0:
            break
        for sy in (-75.0, 75.0):                          # verticals from each bottom chord to the top chord
            f.rodw("jib_vert", "steel", x, sy, zb + 5.0, x, 0.0, zt - 5.0, 4.5)
        f.rodw("jib_cross", "steel", x, -75.0, zb, x, 75.0, zb, 4.0)          # bottom cross tie
        if x + 202.0 <= JIB_TIP + 20.0:                                       # side diagonals to the next node
            for sy in (-75.0, 75.0):
                f.rodw("jib_diag", "steel", x, sy, zb + 5.0, x + 202.0, 0.0, zt - 5.0, 4.0)
                f.rodw("jib_diag", "steel", x, 0.0, zt - 5.0, x + 202.0, sy, zb + 5.0, 4.0)
            f.rodw("jib_bdiag", "steel", x, -75.0, zb, x + 202.0, 75.0, zb, 3.5)
            f.rodw("jib_bdiag", "steel", x, 75.0, zb, x + 202.0, -75.0, zb, 3.5)
    # trolley blocks under the bottom chords at the platform cable points
    for tx in TROLLEY_X:
        wx = PLAT_CX + tx
        f.box("trolley", "darkmetal", wx, 0.0, zb - 34.0, zb - 4.0, 90.0, 190.0)
        for sy in (-75.0, 75.0):
            f.rod("trolley_axle", "steel", wx, sy, zb - 16.0, 60.0, 6.0, roll=90.0)
    # counter-jib: a framed box west, machinery house, hanging ballast slabs
    cz0, cz1 = MAST_TOP - 40.0, MAST_TOP + 190.0
    for sy in (-70.0, 70.0):
        f.box("cjib_chord", "white", -720.0, sy, cz0, cz0 + 12.0, 1080.0, 12.0)
        f.box("cjib_top", "white", -720.0, sy, cz1 - 12.0, cz1, 1080.0, 12.0)
    for x in (-180.0, -540.0, -900.0, -1240.0):
        for sy in (-70.0, 70.0):
            f.rodw("cjib_post", "steel", x, sy, cz0, x, sy, cz1, 4.5)
        f.rodw("cjib_cross", "steel", x, -70.0, cz1, x, 70.0, cz1, 4.0)
        f.rodw("cjib_diag", "steel", x, -70.0, cz0, x, -70.0, cz1, 3.5)
    f.box("mach_house", "concrete", -640.0, 0.0, cz0 + 12.0, cz1 - 12.0, 430.0, 150.0)
    for i in range(5):                                    # dark louvre slats proud of both long faces
        for sy in (-78.0, 78.0):
            f.boxc("mach_louvre", "darkmetal", -640.0, sy, cz0 + 60.0 + i * 32.0, 380.0, 5.0, 16.0)
    f.box("mach_roof", "darkmetal", -640.0, 0.0, cz1 - 10.0, cz1 - 2.0, 460.0, 170.0)
    for i in range(5):                                    # ballast slabs hanging at the counter-jib end
        f.box("ballast", "stonedark", -1180.0, 0.0, cz0 - 230.0 + i * 46.0, cz0 - 186.0 + i * 46.0, 170.0, 190.0)
    for sy in (-80.0, 80.0):
        f.rodw("ballast_rod", "darkmetal", -1180.0, sy, cz0, -1180.0, sy, cz0 - 230.0, 5.0)
    # tower head: four legs from the mast top corners converging to the apex frame
    for sx in (-h_top(), h_top()):
        for sy in (-h_top(), h_top()):
            f.rodw("head_leg", "white", sx, sy, MAST_TOP + 40.0, sx * 0.32, sy * 0.32, APEX_Z - 60.0, 7.0)
    f.box("apex_beam_x", "white", 0.0, 0.0, APEX_Z - 66.0, APEX_Z - 50.0, 130.0, 16.0)
    f.box("apex_beam_y", "white", 0.0, 0.0, APEX_Z - 68.0, APEX_Z - 52.0, 16.0, 130.0)
    f.boxc("apex_beacon_base", "darkmetal", 0.0, 0.0, APEX_Z - 44.0, 20.0, 20.0, 12.0)
    f.ell("nav_beacon", "navred", 0.0, 0.0, APEX_Z - 26.0, 13.0, 13.0, 15.0)
    # tie bars: apex to jib mid and tip, apex to counter-jib end (two-segment ties read as real crane ties)
    f.rodw("tie_jib", "darkmetal", 0.0, 0.0, APEX_Z - 58.0, 1500.0, 0.0, JIB_TOP_Z + 10.0, 3.5)
    f.rodw("tie_jib", "darkmetal", 1500.0, 0.0, JIB_TOP_Z + 10.0, JIB_TIP - 120.0, 0.0, JIB_TOP_Z + 10.0, 3.5)
    f.rodw("tie_cjib", "darkmetal", 0.0, 0.0, APEX_Z - 58.0, -1240.0, 0.0, cz1 + 6.0, 3.5)
    # small red beacon at the jib tip too
    f.boxc("tip_beacon_base", "darkmetal", JIB_TIP - 6.0, 0.0, JIB_TOP_Z + 20.0, 18.0, 18.0, 14.0)
    f.ell("nav_tip_jib", "navred", JIB_TIP - 6.0, 0.0, JIB_TOP_Z + 34.0, 10.0, 10.0, 12.0)
    bump("jibs built")


def h_top():
    return MAST_HALF + 8.0


# ------------------------------------------------------------------ the lift shaft
def build_lift(f):
    """Glazed lift shaft on the mast's west face, ground entry with canopy, the car at deck level
    and the docking bridge to the platform. Frame origin is the plinth top at the mast centre."""
    top = DECK_Z + 260.0
    # dark back panel on the east face only (so the car shows through the other three glass faces),
    # glass skin proud of it on all four faces, white floor bands and corner mullions
    f.box("lift_back", "black", -165.0, 0.0, 0.0, top, 30.0, 270.0)
    for sz in (700.0, 1500.0, 2300.0):       # struts tying the shaft to the mast west chords
        f.box("lift_strut", "white", -125.0, 0.0, sz, sz + 24.0, 44.0, 120.0)
    f.box("lift_glass_w", "glass", -403.0, 0.0, 20.0, top - 10.0, 6.0, 268.0)
    f.box("lift_glass_e", "glass", -147.0, 0.0, 20.0, top - 10.0, 6.0, 268.0)
    f.box("lift_glass_n", "glass", -275.0, 138.0, 20.0, top - 10.0, 250.0, 6.0)
    f.box("lift_glass_s", "glass", -275.0, -138.0, 20.0, top - 10.0, 250.0, 6.0)
    x0w, x1w = -406.0, -144.0
    for sx in (x0w, x1w):
        for sy in (-141.0, 141.0):
            f.box("lift_mullion", "white", sx, sy, 0.0, top, 14.0, 14.0)
    z = 300.0
    while z < DECK_Z:
        f.box("lift_band", "white", -275.0, 141.5, z, z + 22.0, 262.0, 5.0)
        f.box("lift_band", "white", -275.0, -141.5, z, z + 22.0, 262.0, 5.0)
        f.box("lift_band", "white", -406.5, 0.0, z, z + 22.0, 5.0, 278.0)
        f.box("lift_band_glow", "litwarm", -275.0, 141.5, z - 6.0, z - 2.0, 262.0, 5.0)
        z += 300.0
    f.box("lift_cap", "white", -275.0, 0.0, top, top + 18.0, 280.0, 300.0)
    # lift car visible at the top landing: dark frame, glass front, warm interior glow panel
    f.box("lift_car", "darkmetal", -275.0, 0.0, DECK_Z - 210.0, DECK_Z + 120.0, 210.0, 230.0)
    f.box("lift_car_glass", "glass", -275.0, 118.0, DECK_Z - 180.0, DECK_Z + 90.0, 190.0, 5.0)
    f.box("lift_car_glow", "litwarm", -275.0, -112.0, DECK_Z - 170.0, DECK_Z + 80.0, 180.0, 4.0)
    f.cyl("lift_cable", "darkmetal", -275.0, 0.0, DECK_Z + 120.0, top, 3.0)
    # ground entry on the west face: dark glass doors proud of the glass skin, canopy on two posts
    f.box("lift_door", "darkmetal", -409.0, 0.0, 4.0, 232.0, 4.0, 150.0)
    f.box("lift_door_glass", "glass", -411.5, 0.0, 30.0, 210.0, 3.0, 128.0)
    f.box("lift_door_split", "steel", -413.5, 0.0, 30.0, 210.0, 3.0, 4.0)
    f.box("lift_canopy", "white", -520.0, 0.0, 262.0, 276.0, 240.0, 360.0)
    f.box("lift_canopy_led", "bulb_warm", -520.0, 0.0, 256.0, 262.0, 220.0, 330.0)
    for sy in (-150.0, 150.0):
        f.cyl("lift_canopy_post", "darkmetal", -615.0, sy, -20.0, 262.0, 6.0)
    f.text("lift_sign", BAR_NAME, -408.0, 0.0, 322.0, 26.0, (255, 236, 205), yaw=180.0)
    f.box("lift_sign_panel", "black", -404.0, 0.0, 292.0, 348.0, 6.0, 300.0)
    # top landing slab wrapping the mast east face at deck level, and the docking bridge to the platform
    f.box("dock_landing", "stonedark", 30.0, 0.0, DECK_Z - 16.0, DECK_Z, 340.0, 300.0)
    bx0, bx1 = 95.0, PLAT_CX - PLAT_DX / 2.0       # bridge from the mast east chords to the platform west edge
    blen = bx1 - bx0
    f.box("bridge_deck", "stone", (bx0 + bx1) / 2.0, 0.0, DECK_Z - 13.0, DECK_Z - 1.0, blen, 190.0)
    for sy in (-88.0, 88.0):
        f.box("bridge_beam", "darkmetal", (bx0 + bx1) / 2.0, sy, DECK_Z - 52.0, DECK_Z - 14.0, blen, 12.0)
        f.box("bridge_glass", "glass", (bx0 + bx1) / 2.0, sy, DECK_Z + 12.0, DECK_Z + 205.0, blen - 10.0, 3.0)
        f.box("bridge_rail", "steel", (bx0 + bx1) / 2.0, sy, DECK_Z + 205.0, DECK_Z + 213.0, blen, 8.0)
        f.box("bridge_shoe", "darkmetal", (bx0 + bx1) / 2.0, sy, DECK_Z + 2.0, DECK_Z + 12.0, blen, 8.0)
    for bx in (bx0 + 40.0, (bx0 + bx1) / 2.0, bx1 - 40.0):
        for sy in (-88.0, 88.0):
            f.box("bridge_post", "steel", bx, sy, DECK_Z + 12.0, DECK_Z + 248.0, 10.0, 10.0)
    f.box("bridge_roof", "white", (bx0 + bx1) / 2.0, 0.0, DECK_Z + 248.0, DECK_Z + 258.0, blen + 16.0, 210.0)
    f.box("bridge_led", "bulb_warm", (bx0 + bx1) / 2.0, 0.0, DECK_Z + 240.0, DECK_Z + 248.0, blen - 30.0, 24.0)
    # under-bridge truss diagonals and a stay rod from the landing up to the mast
    nx = max(2, int(blen / 190.0))
    for i in range(nx):
        xa = bx0 + 30.0 + i * (blen - 60.0) / nx
        xb = bx0 + 30.0 + (i + 1) * (blen - 60.0) / nx
        for sy in (-88.0, 88.0):
            f.rodw("bridge_diag", "steel", xa, sy, DECK_Z - 48.0, xb, sy, DECK_Z - 14.0, 3.5)
    f.rodw("bridge_stay", "darkmetal", bx1 - 30.0, 0.0, DECK_Z + 250.0, 95.0, 0.0, DECK_Z + 520.0, 3.5)
    f.rodw("bridge_strut", "darkmetal", (bx0 + bx1) / 2.0, 0.0, DECK_Z - 48.0, 100.0, 0.0, DECK_Z - 420.0, 4.5)
    bump("lift shafts built")


# ------------------------------------------------------------------ the hanging bar platform
def build_platform(f):
    """The suspended bar platform: deck structure, glass rail with the west docking gap, the bar,
    canopy, perimeter seating, planters, festoon and the four suspension cables to the jib trolley.
    Frame origin is the deck top at the platform centre."""
    hx, hy = PLAT_DX / 2.0, PLAT_DY / 2.0
    # deck: stone top (z 0 is the walking surface), dark sub-slab, steel fascia, black underside
    f.box("deck_top", "stone", 0.0, 0.0, -14.0, 0.0, PLAT_DX, PLAT_DY)
    for jx in (-450.0, -150.0, 150.0, 450.0):              # dark paver joints, 8 mm proud of the stone
        f.boxc("deck_joint", "stonedark", jx, 0.0, 0.4, 4.0, PLAT_DY - 20.0, 0.8)
    for jy in (-225.0, 225.0):
        f.boxc("deck_joint", "stonedark", 0.0, jy, 0.4, PLAT_DX - 20.0, 4.0, 0.8)
    f.box("deck_sub", "darkmetal", 0.0, 0.0, -30.0, -15.0, PLAT_DX - 48.0, PLAT_DY - 48.0)
    f.box("deck_under", "black", 0.0, 0.0, -38.0, -31.0, PLAT_DX - 120.0, PLAT_DY - 120.0)
    for sy in (-hy + 7.0, hy - 7.0):
        f.boxc("deck_fascia", "darkmetal", 0.0, sy, -22.0, PLAT_DX - 28.0, 14.0, 16.0)
    for sx in (-hx + 7.0, hx - 7.0):
        f.boxc("deck_fascia", "darkmetal", sx, 0.0, -22.0, 14.0, PLAT_DY, 16.0)
    # warm strip under the deck edge (the floating-deck glow seen from the quay)
    f.box("deck_led", "bulb_warm", 0.0, hy - 16.0, -33.0, -29.0, PLAT_DX - 60.0, 4.0)
    f.box("deck_led", "bulb_warm", 0.0, -hy + 16.0, -33.0, -29.0, PLAT_DX - 60.0, 4.0)
    # corner lug posts: from under the deck to 230 over it, where the cables land
    for sx in (-hx + 40.0, hx - 40.0):
        for sy in (-hy + 40.0, hy - 40.0):
            f.box("lug_post", "darkmetal", sx, sy, -34.0, 232.0, 18.0, 18.0)
            f.box("lug_plate", "steel", sx, sy, 232.0, 246.0, 34.0, 34.0)
            f.cyl("lug_pin", "steel", sx, sy, 200.0, 232.0, 5.0)
    # gantry bars joining the lug tops along both long edges (over the rail line)
    for sy in (-hy + 40.0, hy - 40.0):
        f.rodw("gantry_bar", "darkmetal", -hx + 40.0, sy, 238.0, hx - 40.0, sy, 238.0, 5.0)
    # glass balustrade 110 high round the edge, inset 35, open at the west docking gap |y| < 110
    rail_runs = [
        (-hx + 35.0, hy - 35.0, hx - 35.0, hy - 35.0),      # north
        (-hx + 35.0, -hy + 35.0, hx - 35.0, -hy + 35.0),    # south
        (hx - 35.0, -hy + 35.0, hx - 35.0, hy - 35.0),      # east
        (-hx + 35.0, -110.0, -hx + 35.0, -hy + 35.0),       # west, south of the gap
        (-hx + 35.0, 110.0, -hx + 35.0, hy - 35.0),         # west, north of the gap
    ]
    seen_posts = set()
    for (x0, y0, x1, y1) in rail_runs:
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(ln / 150.0)))
        for i in range(n + 1):                              # posts, corners shared between runs get one here
            t = i / float(n)
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            key = (round(px), round(py))
            if key in seen_posts:
                continue
            seen_posts.add(key)
            f.box("rail_post", "steel", px, py, 0.0, 110.0, 5.0, 5.0)
        if abs(y1 - y0) < 1.0:                              # run along x
            for i in range(n):
                ax, bx = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                f.boxc("rail_glass", "glass", (ax + bx) / 2.0, y0, 56.0, abs(bx - ax) - 10.0, 3.0, 92.0)
            f.boxc("rail_shoe", "darkmetal", (x0 + x1) / 2.0, y0, 4.0, ln, 7.0, 8.0)
            f.boxc("rail_top", "steel", (x0 + x1) / 2.0, y0, 107.0, ln, 7.0, 6.0)
        else:                                               # run along y
            for i in range(n):
                ay, by = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
                f.boxc("rail_glass", "glass", x0, (ay + by) / 2.0, 56.0, 3.0, abs(by - ay) - 10.0, 92.0)
            f.boxc("rail_shoe", "darkmetal", x0, (y0 + y1) / 2.0, 4.0, 7.0, ln, 8.0)
            f.boxc("rail_top", "steel", x0, (y0 + y1) / 2.0, 107.0, 7.0, ln, 6.0)
    # ---- the bar: counter along y at x +60, stools on its west face, back bar east of it
    f.box("bar_body", "darkmetal", 60.0, 0.0, 0.0, 104.0, 110.0, 560.0)
    f.box("bar_kick", "black", 60.0, 0.0, 0.0, 8.0, 96.0, 540.0)
    f.box("bar_top", "stone", 60.0, 0.0, 104.0, 112.0, 150.0, 600.0)
    for i in range(12):                                   # vertical steel fins proud of the counter front
        f.box("bar_fin", "steel", 2.0, -247.5 + i * 45.0, 12.0, 96.0, 6.0, 10.0)
    f.box("bar_led", "bulb_warm", 2.0, 0.0, 88.0, 94.0, 4.0, 540.0)
    f.rodw("bar_footrail", "brass", -18.0, -240.0, 26.0, -18.0, 240.0, 26.0, 3.0)
    for sy in (-200.0, -70.0, 70.0, 200.0):
        bar_stool(f, -55.0, sy, 0.0, yaw=90.0)
    # back bar: cabinet, three shelves of bottles, warm glow behind, lit name panel over it facing west
    f.box("bb_cab", "darkmetal", 320.0, 0.0, 0.0, 92.0, 70.0, 540.0)
    f.box("bb_top", "white", 320.0, 0.0, 89.0, 97.0, 84.0, 580.0)
    f.box("bb_glow", "litwarm", 352.0, 0.0, 60.0, 256.0, 5.0, 520.0)
    f.box("bb_frame_t", "darkmetal", 320.0, 0.0, 252.0, 262.0, 76.0, 560.0)
    for sy in (-272.0, 272.0):
        f.box("bb_frame_e", "darkmetal", 320.0, sy, 92.0, 262.0, 64.0, 10.0)
    for zi in (120.0, 172.0, 224.0):
        f.boxc("bb_shelf", "steel", 322.0, 0.0, zi, 44.0, 520.0, 4.0)
        for i in range(9):
            by = -220.0 + i * 55.0 + (14.0 if int(zi) % 2 else 0.0)
            f.cyl("bb_bottle", "bottle" if (i + int(zi)) % 3 else "glass", 330.0, by, zi + 2.0, zi + 28.0, 4.6)
    f.box("bar_sign_panel", "black", 290.0, 0.0, 200.0, 252.0, 8.0, 500.0)
    f.text("bar_name", BAR_NAME, 284.0, 0.0, 226.0, 34.0, (255, 236, 205), yaw=180.0)
    # canopy over the bar zone: east posts, cantilever beams west with diagonal struts, slats, pendants
    for sy in (-310.0, 310.0):
        f.box("canopy_post", "darkmetal", 370.0, sy, 0.0, 285.0, 16.0, 16.0)
        f.boxc("canopy_beam", "darkmetal", 115.0, sy, 288.0, 540.0, 12.0, 12.0)
        f.rodw("canopy_strut", "steel", 370.0, sy, 190.0, -130.0, sy, 282.0, 3.5)
    f.boxc("canopy_beam_w", "darkmetal", -145.0, 0.0, 288.0, 12.0, 632.0, 12.0)
    for i in range(11):
        sy = -280.0 + i * 56.0
        f.boxc("canopy_slat", "concrete", 115.0, sy, 297.0, 520.0, 26.0, 6.0)
    for sx in (-60.0, 60.0, 180.0):
        f.cyl("pend_rod", "black", sx, 0.0, 252.0, 294.0, 1.8)
        f.ell("pend_bulb", "bulb_warm", sx, 0.0, 244.0, 9.0, 9.0, 12.0)
    f.light("bar_light", 60.0, 0.0, 230.0, 60.0, 1300.0)
    # ---- seating around the rail, facing inward to talk, view over the rail behind every seat
    sofa(f, -430.0, 325.0, 0.0, 180.0)
    sofa(f, -190.0, 325.0, 0.0, 180.0)
    coffee_table(f, -310.0, 205.0, 0.0)
    sofa(f, -430.0, -325.0, 0.0, 0.0)
    sofa(f, -190.0, -325.0, 0.0, 0.0)
    coffee_table(f, -310.0, -205.0, 0.0)
    sofa(f, 480.0, 185.0, 0.0, 90.0)
    sofa(f, 480.0, -185.0, 0.0, 90.0)
    side_table(f, 480.0, 0.0, 0.0)
    # planters flanking the arrival gap and at the east corners, shrubs on top (clear of every seat)
    planter_bed(f, -505.0, 165.0, 0.0, 95.0, 95.0, variant=2)
    planter_bed(f, -505.0, -165.0, 0.0, 95.0, 95.0, variant=3)
    planter_bed(f, 505.0, 360.0, 0.0, 95.0, 95.0, variant=0)
    planter_bed(f, 505.0, -360.0, 0.0, 95.0, 95.0, variant=1)
    # festoon strings from the canopy beam ends to the east gantry corners, over the seating
    wx0, wy0 = f.world(-140.0, 310.0)
    wx1, wy1 = f.world(hx - 40.0, hy - 40.0)
    festoon(f.b, wx0, wy0, f.oz + 282.0, wx1, wy1, f.oz + 240.0)
    wx0, wy0 = f.world(-140.0, -310.0)
    wx1, wy1 = f.world(hx - 40.0, -hy + 40.0)
    festoon(f.b, wx0, wy0, f.oz + 282.0, wx1, wy1, f.oz + 240.0)
    f.light("deck_light_n", -300.0, 180.0, 240.0, 40.0, 1100.0)
    f.light("deck_light_s", -300.0, -180.0, 240.0, 40.0, 1100.0)
    bump("platforms built")


def build_cables(crane_f, plat_f):
    """Four suspension cables from the jib trolleys down to the platform corner lugs, plus two
    stabilising diagonals from the east lugs back to the trolley points. World-space rods."""
    hx, hy = PLAT_DX / 2.0, PLAT_DY / 2.0
    for (lx, ly) in ((-hx + 40.0, -hy + 40.0), (-hx + 40.0, hy - 40.0),
                     (hx - 40.0, -hy + 40.0), (hx - 40.0, hy - 40.0)):
        px, py = plat_f.world(lx, ly)
        tx = PLAT_CX + (TROLLEY_X[0] if lx < 0 else TROLLEY_X[1])
        txw, tyw = crane_f.world(tx, 0.0)
        # trolley point hangs just under the bottom chords; the cable lands on the lug plate
        crane_f.b.rodw("susp_cable", "darkmetal", txw, tyw, crane_f.oz + JIB_BOT_Z - 34.0,
                       px, py, plat_f.oz + 246.0, 3.2)
    # two diagonals from the east lugs up-back to the west trolley keep the platform from swinging
    # in the pictures: east corners stay tied to both trolleys.
    for ly in (-hy + 40.0, hy - 40.0):
        px, py = plat_f.world(hx - 40.0, ly)
        txw, tyw = crane_f.world(PLAT_CX + TROLLEY_X[0], 0.0)
        crane_f.b.rodw("susp_diag", "darkmetal", txw, tyw, crane_f.oz + JIB_BOT_Z - 34.0,
                       px, py, plat_f.oz + 246.0, 2.6)
    bump("suspension cables", 6)


# ------------------------------------------------------------------ ground works
def build_ground(b, cx, cy, foot, plaza_top, plinth_top):
    """Entrance plaza, ballast plinth, safety fence with a west gate gap, sign totem, entry
    planting, palms, benches and bollard lights. All heights are world z in this frame."""
    f = Frame(b, cx, cy, 0.0, 0.0)
    # plaza slab west of the mast, its top a step below the plinth top (never coplanar with it)
    f.box("plaza", "stone", -725.0, 0.0, foot, plaza_top, 2750.0, 1900.0)
    # one step up from the plaza onto the plinth arm at the lift door line
    f.box("entry_step", "concrete", -885.0, 0.0, plaza_top, plinth_top - 14.0, 70.0, 280.0)
    # cruciform ballast plinth under the mast
    f.box("plinth_main", "concrete", 0.0, 0.0, foot, plinth_top, 1150.0, 1150.0)
    f.box("plinth_arm_x", "concrete", 0.0, 0.0, foot, plinth_top - 14.0, 1700.0, 420.0)
    f.box("plinth_arm_y", "concrete", 0.0, 0.0, foot, plinth_top - 14.0, 420.0, 1700.0)
    f.box("plinth_cap", "stonedark", 0.0, 0.0, plinth_top - 8.0, plinth_top - 5.0, 1180.0, 1180.0)
    # safety fence round the plinth at +-480: posts every 240, two rails, west side gap |y| < 110
    fx = 480.0
    fence_runs = [(-fx, -fx, -fx, -110.0), (-fx, 110.0, -fx, fx),
                  (fx, -fx, fx, fx), (-fx, -fx, fx, -fx), (-fx, fx, fx, fx)]
    seen_fence = set()
    for (x0, y0, x1, y1) in fence_runs:
        ln = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(ln / 240.0)))
        for i in range(n + 1):
            t = i / float(n)
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            key = (round(px), round(py))
            if key in seen_fence:
                continue
            seen_fence.add(key)
            f.box("fence_post", "darkmetal", px, py, plinth_top, plinth_top + 112.0, 7.0, 7.0)
        for rz in (55.0, 108.0):
            if abs(y1 - y0) < 1.0:
                f.boxc("fence_rail", "steel", (x0 + x1) / 2.0, y0, plinth_top + rz, ln, 5.0, 5.0)
            else:
                f.boxc("fence_rail", "steel", x0, (y0 + y1) / 2.0, plinth_top + rz, 5.0, ln, 5.0)
    # gate posts at the west gap
    for gy in (-115.0, 115.0):
        f.box("gate_post", "black", -fx, gy, plinth_top, plinth_top + 120.0, 10.0, 10.0)
        f.box("gate_lamp", "bulb_warm", -fx - 8.0, gy, plinth_top + 96.0, plinth_top + 112.0, 6.0, 14.0)
    # entry path from the plaza west edge to the lift door, slightly proud of the plaza top
    f.box("entry_path", "stonedark", -1050.0, 0.0, plaza_top, plaza_top + 2.0, 1500.0, 220.0)
    # sign totem west of the path, panel facing west (-x) toward arriving guests
    f.box("totem_base", "black", -1650.0, -420.0, plaza_top, plaza_top + 8.0, 120.0, 50.0)
    f.box("totem_panel", "black", -1650.0, -420.0, plaza_top + 8.0, plaza_top + 330.0, 34.0, 210.0)
    f.text("totem_name", TOTEM_NAME, -1669.0, -420.0, plaza_top + 252.0, 42.0, (255, 236, 205), yaw=180.0)
    f.text("totem_sub", TOTEM_SUB, -1669.0, -420.0, plaza_top + 196.0, 24.0, (220, 225, 235), yaw=180.0)
    f.box("totem_led", "bulb_warm", -1669.0, -420.0, plaza_top + 150.0, plaza_top + 156.0, 4.0, 180.0)
    # planting and seating on the plaza
    planter_bed(f, -950.0, 350.0, plaza_top, 160.0, 120.0, variant=0)
    planter_bed(f, -950.0, -350.0, plaza_top, 160.0, 120.0, variant=1)
    palm_at(f, -1350.0, 720.0, plaza_top, variant=0)
    palm_at(f, -1350.0, -720.0, plaza_top, variant=1)
    bench(f, -500.0, 760.0, plaza_top, yaw=180.0)
    bench(f, -500.0, -760.0, plaza_top, yaw=0.0)
    for (px, py) in ((-1900.0, -500.0), (-1900.0, 500.0), (-1100.0, -820.0), (-1100.0, 820.0)):
        bollard(f, px, py, plaza_top)
    f.light("entry_light", -700.0, 0.0, plaza_top + 320.0, 45.0, 1200.0)
    bump("ground works built")


# ------------------------------------------------------------------ site search
def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over bay water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - WATER_Z) <= 15.0:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# whole-site box, mast centre at (cx, cy): plaza west edge to jib tip, ground to beacon
SITE_X0, SITE_X1 = -2150.0, JIB_TIP + 60.0
SITE_HY = 1050.0


def try_site(clear, cx, cy, what):
    """Ground, water, keep-out and clearance checks for a crane centred at (cx, cy).
    Returns (foot, plaza_top, plinth_top) or None; every rejection is logged."""
    if abs(cy) < 2500.0:
        log(f"skip {what}: in the y -2500..2500 corridor Ryan's tower looks down (east face view)")
        return None
    for qx, qy in ((cx + SITE_X0, cy - SITE_HY), (cx + SITE_X1, cy - SITE_HY),
                   (cx + SITE_X0, cy + SITE_HY), (cx + SITE_X1, cy + SITE_HY), (cx, cy),
                   (cx + PLAT_CX, cy)):
        if keepout(qx, qy):
            log(f"skip {what}: inside the River Walk keep-out at ({qx:.0f}, {qy:.0f})")
            return None
    base_pts = [(cx - 575.0, cy - 575.0), (cx + 575.0, cy - 575.0), (cx - 575.0, cy + 575.0),
                (cx + 575.0, cy + 575.0), (cx, cy)]
    plaza_pts = [(cx - 2100.0, cy - 950.0), (cx + 650.0, cy - 950.0),
                 (cx - 2100.0, cy + 950.0), (cx + 650.0, cy + 950.0), (cx - 725.0, cy)]
    zs = []
    for (qx, qy) in base_pts + plaza_pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {what}: no dry land at ({qx:.0f}, {qy:.0f})")
            return None
        zs.append(z)
    if max(zs) - min(zs) > 300.0:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over limit 300")
        return None
    # the platform must hang over the harbor: water directly under its centre
    wz = clear.ground(cx + PLAT_CX, cy)
    if wz is None or abs(wz - WATER_Z) > 15.0:
        log(f"skip {what}: platform centre ({cx + PLAT_CX:.0f}, {cy:.0f}) is not over harbor water "
            f"(ground {wz if wz is None else round(wz)})")
        return None
    foot = min(zs) - 120.0
    plaza_top = max(zs) + 10.0
    plinth_top = plaza_top + 30.0
    ztop = plinth_top + APEX_Z + 60.0
    if not clear.is_clear(cx + SITE_X0, cx + SITE_X1, cy - SITE_HY, cy + SITE_HY, foot, ztop, what=what):
        return None
    return foot, plaza_top, plinth_top


def candidate_sites():
    """Mast-base candidates along the harbor shore: south-east first, then north-east, each at
    a few distances from the waterline. The ground and clearance checks decide."""
    ys = [-6500.0, -8500.0, 6500.0, 8500.0, -4500.0, 4500.0, -10500.0, 10500.0,
          -12500.0, 12500.0, -14500.0, 14500.0, -16500.0, 16500.0]
    xs = [6000.0, 5600.0, 5200.0, 4800.0, 4400.0]
    out = []
    for by in ys:
        for bx in xs:
            out.append((f"harbor shore ({bx:.0f}, {by:.0f})", bx, by))
    return out


# ------------------------------------------------------------------ run
def build_crane(b, cx, cy, foot, plaza_top, plinth_top):
    """The whole crane at one site: ground works, mast, lift, jib, platform and cables."""
    build_ground(b, cx, cy, foot, plaza_top, plinth_top)
    crane_f = Frame(b, cx, cy, plinth_top, 0.0)
    build_mast(crane_f)
    build_lift(crane_f)
    build_jib(crane_f)
    plat_f = Frame(b, cx + PLAT_CX, cy, plinth_top + DECK_Z, 0.0)
    build_platform(plat_f)
    build_cables(crane_f, plat_f)
    bump("cranes built")


def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    # allow_water: the platform and jib hang over the harbor by the job's own words. The mast base
    # is still verified dry land by the ground samples in try_site, so nothing stands in water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = None

    for what, cx, cy in candidate_sites():
        got = try_site(clear, cx, cy, what)
        if got is None:
            continue
        foot, plaza_top, plinth_top = got
        local = Batch()
        snap = dict(COUNT)
        snap_text = SEQ["text"]
        snap_light = SEQ["light"]
        try:
            build_crane(local, cx, cy, foot, plaza_top, plinth_top)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            SEQ["text"], SEQ["light"] = snap_text, snap_light
            log(f"crane FAILED at {what}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
            continue
        clear.claim(cx + SITE_X0, cx + SITE_X1, cy - SITE_HY, cy + SITE_HY,
                    foot, plinth_top + APEX_Z + 60.0)
        # merge the local batch into the run batch (only one crane is ever built)
        batch.q.update(local.q)
        batch.texts += local.texts
        batch.lights += local.lights
        built = (what, cx, cy, plinth_top)
        bump("cranes built total")
        log(f"built {BAR_NAME} sky crane at {what} ({cx:.0f}, {cy:.0f}, plinth top {plinth_top:.0f}): "
            f"lattice mast, glazed lift, hanging bar platform over the harbor")
        break

    batch.flush()
    if built is None:
        log("ERROR: no harbor-shore site passed the ground, water and clearance checks; nothing was built")
    else:
        log(f"done: 1 crane at {built[0]} ({built[1]:.0f}, {built[2]:.0f}), {COUNT}")
    log(f"spots not clear: {clear.skipped}")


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
