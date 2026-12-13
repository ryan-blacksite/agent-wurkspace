"""par_parisian_squares: Parisian-style squares in Uptown (job 709 of the office swarm).

SWARM.md job table, row 709, word for word:
"| 709 | `par_parisian_squares` | Parisian-style squares in Uptown: a central fountain, clipped
plane trees, cafe chairs, kiosks, iron lamp posts, a carousel spot left open | `pprsx_` |
`City/Paradise/ParisianSquares` |  | open |"

Governing text (SWARM.md / RULES.md Dec 11-13, the parts that bind this job):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide
  or delete anything already built... The only actors you destroy are your own prefix's, at the
  start of your run." "Check every spot first. Import `unreal/Scripts/city_clear.py`, make one
  `Clearance(own_prefix=P, log=log)` at the start, and call `is_clear(...)` before you place each
  piece (or each group). If it isn't clear, skip it and log what was in the way. After you place
  something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed
  height." "Stay in your job's places (the "Where" line in `SWARM.md`)." "Scripts only, one shared
  checkout... build from engine shapes and the existing materials."
- SWARM.md top (Dec 13, utopia): tons of places to hang out, just add that stuff everywhere; never
  tear out a built building for it. "Apartments have to be awesome" add-only rule likewise.
- SWARM.md, "Outside cleanup" (jobs 42-53) look: "whites, greys, glass, brushed and dark metal, no
  browns, real proportions, invented names." Downtown streets/layout copied from `city_plan.py`.
- SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111": additions only, never save, destroy only
  your own prefix, `Clearance(own_prefix=...)`, no people, no real brands, bug and cleanup passes.
- SWARM.md, "Passes on 630-661 and paradise layer 5 (670-716, Dec 13)" (this job's layer, word for
  word): "697-716 are add-only hangouts for every family, with the same rules as 650-669: own prefix
  and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
  where that finds nothing, invented names, no people, no real brands, no browns on furniture,
  never Ryan's tower, clear of every earlier job's pieces... Every RULES.md pass holds. No final
  pass."
- Uptown itself (SWARM.md 35, built by out_north.py, prefix onorx_): "luxury residential towers
  (slim, tall, glass and white stone...) over a base of lounges, a cigar lounge, a jazz club and
  fine pubs... a marble fountain plaza with cherub statues in Uptown's park block", street wall of
  white/cream classical stone buildings with striped awnings, sidewalk cafe seating, topiary in
  stone planters. This job matches that look: pale stone paving, gravel, clipped green planting,
  dark iron, brass, cream/white stone, warm lamp light. Copper dome is out_north's one exception;
  this job uses no browns at all.

What it builds (label prefix pprsx_, folder City/Paradise/ParisianSquares; engine shapes and
existing materials only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three Parisian squares in Uptown (district_plan.theme_blocks("uptown"): the twelve north
  district blocks A-D x N3-N5), tried nearest the district centre first (that is where out_north
  puts its park and dome blocks, so the squares land on the square-like blocks when they are clear).
  Each square is one clear, flat, dry 24 m x 24 m site inside its block (at least 2 m inside the
  block line, off every street and sidewalk; job 35's street wall, towers and garages are avoided
  by the clearance check, never moved). Candidates per block are tried in a fixed order (centre,
  then quadrant and edge offsets); a blocked, steep or wet spot is skipped and logged and the next
  candidate tried. A square that cannot be built whole is skipped whole, never half.
- Each square: a stone-slab pad with individual paving flags and stone border strips, four lawn
  quarters with soil beds and clipped hedges, a gravel promenade disc and cross paths to the four
  streets, an octagonal central fountain (segmented basin wall with coping so the water shows,
  pedestal, two bowls, finial, jet nozzles), seven clipped pollarded plane trees in stone grates
  (the eighth lawn corner gives the open carousel circle its room),
  eight stone benches facing the fountain, six bistro cafe sets (round marble tables, woven chairs
  facing the table, cups and vases; two with umbrellas) along the north and south edges, two
  freestanding kiosks facing the fountain (a flower kiosk and a cafe kiosk: cream panels, dark
  green metal corners, stone counter, lit fascia sign with an invented name, bottles or flower
  crates), eight iron lamp posts round the promenade, and a lit square-name sign at the south
  entrance. The carousel spot is left open by design: a paved stone circle with a trim ring,
  centre medallion and four bollards in the south-east lawn quarter, with no carousel built on it.
  Repeated parts are instanced (one ISM actor per part, mesh and material); real point lights are
  capped at two per square and cast no shadows, the rest of the night glow is emissive. No people,
  no real brands, no browns.

Run in the live editor (PC session only, after job 35 out_north):
    py "Scripts/par_parisian_squares.py"
Log: par_parisian_squares.txt next to this script. Safe to re-run: it destroys every pprsx_ actor
first (after every reused asset path has been loaded, so a missing asset stops the run before
anything is destroyed) and then rebuilds the same squares on the same blocks.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pprsx_"
FOLDER = "City/Paradise/ParisianSquares"
THEME = "uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PL = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. All paths verified under unreal/Content/ on this
# branch. A key with nothing loadable stops the run before anything is destroyed (RULES item 8).
MATS = {
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_trim": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "gravel": ["/Game/Bay/M_Bay_Sand", LX + "M_Lifex_PaverField"],
    "grass": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "soil": [PL + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "kerb": [PD + "MI_ParkX_Kerb", PL + "M_PLZ_Stone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "darkmetal": [SF + "MI_SF_BlackMetal", PL + "M_PLZ_DarkMetal"],
    "greenmetal": [SF + "MI_SF_PaintGreen", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", PL + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream"],
    "cloth_navy": [LX + "M_Lifex_UmbNavy", SF + "MI_SF_AwningCream"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_PaleStone"],
    "bark": [PD + "MI_ParkX_BarkPale", PL + "M_PLZ_Trunk"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "shrub": [PD + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "shrub_dark": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_a"],
    "water": [PL + "M_PLZ_Water"],
    "jet": [PL + "M_PLZ_Jet"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "bottle": [SF + "MI_SF_Bottle", SF + "MI_SF_Glass"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
TEXT_MATS = ["/Game/City/Storefronts/M_SF_TextNeon", "/Game/City/Storefronts/M_SF_Text"]

SQUARE_NAMES = ["ALBION SQUARE", "TILLEUL SQUARE", "VERLAINE PLACE"]
# West kiosk is the flower kiosk, east kiosk the cafe kiosk (invented names only).
KIOSK_NAMES = [("MAISON DES FLEURS", "KIOSQUE VERT"),
               ("JARDIN FLEURI", "LE PETIT KIOSQUE"),
               ("FLEURS DU PARC", "KIOSQUE ALBION")]
SITE = 2400.0            # one square's pad, 24 m x 24 m
FLAT_TOL = 250.0         # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_SQUARES = 3
MAX_LIGHTS = 6           # two real lights per square at most; lamp glow is emissive
TREE_TOP = 1300.0        # clearance box height over the pad top (covers the plane trees)

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is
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
    for path in (CUBE, CYL, SPHERE, CONE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should always exist): {path}")
    if not any(eal.does_asset_exist(p) for p in TEXT_MATS):
        raise RuntimeError(f"no text material (tried {', '.join(TEXT_MATS)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "water", "jet", "flower", "gravel")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A square builds into its own Batch, merged only
    when the whole square succeeds.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights. They must not be mixed up.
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

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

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
        for p in TEXT_MATS:
            if eal.does_asset_exist(p):
                _text_mat[0] = unreal.load_asset(p)
                break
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
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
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


# ------------------------------------------------------------------ small parts (in a Frame)
def bollard(f, lx, ly):
    """A slim cast-iron bollard on the frame's support: stepped base, pole, brass band, warm head."""
    f.cyl("boll_base", "black", lx, ly, -1.0, 3.0, 11.0)
    f.cyl("boll_pole", "black", lx, ly, 2.0, 52.0, 5.0)
    f.cyl("boll_band", "brass", lx, ly, 48.0, 54.0, 6.0)
    f.cyl("boll_head", "bulb_warm", lx, ly, 53.0, 66.0, 4.5)
    f.cyl("boll_cap", "black", lx, ly, 65.0, 70.0, 6.0)
    bump("bollard lights")


def iron_lamp(f, lx, ly):
    """A Parisian iron lamp post standing on the frame's support: stepped base, fluted pole with
    brass collars, a glazed lantern in a corner frame, conical cap and finial."""
    f.cyl("lamp_base", "black", lx, ly, -2.0, 10.0, 20.0)
    f.cyl("lamp_plinth", "black", lx, ly, 10.0, 34.0, 13.0)
    f.cyl("lamp_sleeve", "black", lx, ly, 34.0, 74.0, 8.0)
    f.cyl("lamp_pole", "black", lx, ly, 74.0, 330.0, 5.0)
    f.cyl("lamp_collar", "brass", lx, ly, 150.0, 158.0, 7.5)
    f.cyl("lamp_collar", "brass", lx, ly, 300.0, 308.0, 7.5)
    f.cyl("lamp_collar", "black", lx, ly, 324.0, 334.0, 9.0)
    f.box("lamp_glass", "bulb_warm", lx, ly, 336.0, 392.0, 28.0, 28.0)
    f.box("lamp_frame_b", "black", lx, ly, 332.0, 338.0, 34.0, 34.0)
    f.box("lamp_frame_t", "black", lx, ly, 390.0, 396.0, 34.0, 34.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_upright", "black", lx + sx * 15.0, ly + sy * 15.0, 334.0, 394.0, 3.5, 3.5)
    f.cone("lamp_cap", "black", lx, ly, 396.0, 436.0, 30.0)
    f.ell("lamp_finial", "brass", lx, ly, 444.0, 5.0, 5.0, 6.0)
    bump("iron lamp posts")


def plane_tree(rng, f, lx, ly):
    """One clipped pollarded plane tree standing on the frame's support (a lawn soil bed): stone
    grate, soil, a pale trunk with root flare and pollard knobs, five limbs, and a crown of leaf
    clusters in three clipped layers (flattened, gappy, never a ball)."""
    s = rng.uniform(1.12, 1.38)
    f.cyl("tree_grate", "darkmetal", lx, ly, -2.0, 6.0, 80.0)
    f.cyl("tree_soil", "soil", lx, ly, 5.0, 10.0, 68.0)
    f.cyl("tree_flare", "bark", lx, ly, 9.0, 42.0, 23.0 * s)
    f.cyl("tree_trunk", "bark", lx, ly, 38.0, 185.0 * s, 15.0 * s)
    for a in (20.0, 110.0, 200.0, 290.0):
        kx, ky = rel(lx, ly, a, 17.0 * s, 0.0)
        f.ell("tree_knob", "bark", kx, ky, 185.0 * s, 11.0 * s, 11.0 * s, 14.0 * s)
    top = 185.0 * s
    for k in range(5):
        a = k * 72.0 + rng.uniform(-12.0, 12.0)
        bx, by = rel(lx, ly, a, 48.0 * s, 0.0)
        wx, wy = f.world(bx, by)
        f.b.box("tree_limb", "bark", wx, wy, f.oz + top + 42.0 * s,
                8.0 * s, 8.0 * s, 130.0 * s, yaw=a + f.yaw, pitch=34.0)
    # clipped crown: three flattened layers of leaf clusters over a dark core crop
    for (zc, rr, rad, rz, n) in ((top + 78.0 * s, 118.0 * s, 62.0 * s, 34.0 * s, 6),
                                 (top + 138.0 * s, 92.0 * s, 56.0 * s, 30.0 * s, 6),
                                 (top + 192.0 * s, 52.0 * s, 48.0 * s, 26.0 * s, 4)):
        for k in range(n):
            a = k * 360.0 / n + rng.uniform(-14.0, 14.0) + zc
            cx, cy = rel(lx, ly, a, rr * rng.uniform(0.75, 1.05), rng.uniform(-12.0, 12.0))
            mk = "leaf2" if k % 3 == 0 else "leaf"
            f.ell("tree_crown", mk, cx, cy, zc + rng.uniform(-6.0, 6.0),
                  rad * rng.uniform(0.85, 1.15), rad * rng.uniform(0.8, 1.1), rz,
                  yaw=rng.uniform(0.0, 180.0))
        f.ell("tree_crown_core", "leaf", lx, ly, zc, rr * 0.62, rr * 0.62, rz * 0.9)
    bump("plane trees")


def hedge(f, lx, ly, yaw, length):
    """A clipped hedge along local x on the frame's support (a lawn top): stone kerb, soil bed,
    dark core and a row of leaf puffs. Bottoms are buried 0.5-1 cm, tops step up so nothing is
    coplanar."""
    hf = f.sub(lx, ly, yaw)
    hf.box("hedge_kerb", "kerb", 0.0, 0.0, -0.5, 10.0, length, 70.0)
    hf.box("hedge_soil", "soil", 0.0, 0.0, 9.5, 14.0, length - 16.0, 52.0)
    hf.box("hedge_core", "shrub_dark", 0.0, 0.0, 13.0, 44.0, length - 8.0, 46.0)
    n = max(2, int(length / 72.0))
    rng = random.Random(int((lx + 3000.0) * 3 + (ly + 3000.0) * 17 + length))
    for i in range(n):
        u = -length / 2.0 + (i + 0.5) * (length / n)
        hf.ell("hedge_puff", "leaf" if i % 2 == 0 else "shrub", u, rng.uniform(-4.0, 4.0),
               50.0, 38.0, 24.0, 19.0, yaw=rng.uniform(0.0, 180.0))
    bump("hedges")


def bench(f, lx, ly, yaw):
    """A stone-and-iron bench facing local +x of its own frame (its back stands at -x): pale seat
    slats, two back slats, dark iron end frames."""
    bf = f.sub(lx, ly, yaw)
    for dx in (-19.0, 0.0, 19.0):
        bf.box("bench_seat", "stone_trim", dx, 0.0, 42.0, 47.0, 16.0, 220.0)
    for z0 in (64.0, 88.0):
        bf.box("bench_back", "stone_trim", -30.0, 0.0, z0, z0 + 9.0, 6.0, 220.0)
    for sy in (-96.0, 96.0):
        bf.box("bench_leg", "darkmetal", 0.0, sy, -1.0, 42.0, 58.0, 9.0)
        bf.box("bench_backpost", "darkmetal", -30.0, sy, 42.0, 97.0, 7.0, 7.0)
    bump("benches")


def bistro_chair(cf):
    """One woven bistro chair facing +x of frame cf (support = pad top): black legs, rattan seat
    and slatted back that runs into the seat."""
    for dx in (-17.0, 17.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, -0.5, 42.0, 3.0, 3.0)
    cf.box("chair_seat", "rattan", 0.0, 0.0, 42.0, 46.0, 42.0, 44.0)
    cf.box("chair_seat_edge", "rattan", 0.0, 0.0, 46.0, 48.5, 44.0, 46.0)
    for dy in (-19.0, 19.0):
        cf.box("chair_stile", "rattan", -20.0, dy, 48.0, 88.0, 4.0, 3.5)
    for z0 in (56.0, 68.0, 80.0):
        cf.box("chair_slat", "rattan", -20.0, 0.0, z0, z0 + 8.0, 4.0, 42.0)
    cf.box("chair_toprail", "rattan", -20.0, 0.0, 85.0, 91.0, 5.0, 45.0)


def bistro_table(tf, umbrella=False):
    """One small round marble cafe table on the pad top: pedestal, brass collar and rim (tops step
    so nothing is coplanar), an espresso cup and saucer and a tiny vase. Its foot is buried 0.5 cm
    in the paving top so it never floats a hair off it."""
    tf.cyl("table_foot", "black", 0.0, 0.0, -0.5, 3.0, 22.0)
    tf.cyl("table_stem", "black", 0.0, 0.0, 3.0, 68.0, 3.0)
    tf.cyl("table_collar", "brass", 0.0, 0.0, 60.0, 66.0, 5.0)
    tf.cyl("table_rim", "brass", 0.0, 0.0, 67.5, 69.5, 37.0)
    tf.cyl("table_top", "table_top", 0.0, 0.0, 69.0, 72.5, 36.0)
    tf.cyl("saucer", "cream", -10.0, -12.0, 72.0, 73.0, 6.5)
    tf.cyl("cup", "cream", -10.0, -12.0, 72.5, 78.0, 3.8)
    tf.cyl("coffee", "black", -10.0, -12.0, 77.5, 78.4, 3.0)
    tf.cyl("vase", "greenmetal", 12.0, 14.0, 72.0, 79.0, 2.2)
    tf.ell("vase_leaf", "leaf", 12.0, 14.0, 82.0, 4.0, 4.0, 5.0)
    if umbrella:
        tf.cyl("umb_pole", "darkmetal", 0.0, 0.0, 72.0, 248.0, 2.2)  # foot buried 0.5 in the top
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(0.0, 0.0, a, 68.0, 0.0)
            tf.boxc("umb_panel", "cloth_navy", cx, cy, 238.0, 150.0, 205.0, 2.0, yaw=a, pitch=-14.0)
        tf.cyl("umb_finial", "darkmetal", 0.0, 0.0, 250.0, 264.0, 3.5)
    bump("cafe tables")


def cafe_set(f, lx, ly, table_yaw, chairs_yaw, umbrella=False):
    """A bistro set on the pad: a round table at (lx, ly) and two woven chairs pulled up on the
    side the chairs_yaw faces from. Table and chair frames share the pad-top support."""
    bistro_table(f.sub(lx, ly, table_yaw), umbrella)
    for s in (-1.0, 1.0):
        # chairs sit 78 cm from the table centre, offset sideways, facing the table
        cx, cy = rel(lx, ly, chairs_yaw, -78.0, s * 30.0)
        bistro_chair(f.sub(cx, cy, chairs_yaw))
        bump("cafe chairs")


def kiosk(f, lx, ly, yaw, name, kind, tag):
    """One freestanding square kiosk facing +x of its own frame (the fountain side): stone plinth,
    dark green corner posts, cream back and side panels, a stone-topped counter, a flower-crate or
    bottle-and-cup dressing, a corniced cone roof with a brass finial and a lit name fascia proud
    of the roof front. f is the square frame (support = pad top)."""
    kf = f.sub(lx, ly, yaw)
    kf.box("kiosk_plinth", "stone", 0.0, 0.0, -1.0, 16.0, 300.0, 380.0)
    for sx in (-125.0, 125.0):
        for sy in (-165.0, 165.0):
            kf.cyl("kiosk_post", "greenmetal", sx, sy, 14.0, 238.0, 6.5)
            kf.cyl("kiosk_foot", "black", sx, sy, 14.0, 20.0, 10.0)
    kf.box("kiosk_back", "cream", -122.0, 0.0, 16.0, 214.0, 7.0, 330.0)
    for sy in (-166.0, 166.0):     # side half-panels: the serving hatch stays open at the front
        kf.box("kiosk_side", "cream", -52.0, sy, 16.0, 118.0, 150.0, 6.0)
    kf.box("kiosk_counter", "darkmetal", 122.0, 0.0, 16.0, 104.0, 22.0, 340.0)
    kf.box("kiosk_counter_top", "stone_trim", 124.0, 0.0, 104.0, 112.0, 34.0, 356.0)
    kf.box("kiosk_shelf", "darkmetal", -102.0, 0.0, 148.0, 154.0, 18.0, 300.0)
    if kind == "flowers":
        for i, sy in enumerate((-110.0, 0.0, 110.0)):
            kf.box("kiosk_crate", "planter", 124.0, sy, 111.5, 134.0, 30.0, 84.0)
            mk = ("flower_red", "flower_white", "flower_gold")[i]
            for j, dy in enumerate((-24.0, 0.0, 24.0)):
                kf.ell("kiosk_bloom", mk, 124.0, sy + dy, 142.0, 13.0, 13.0, 10.0)
                kf.ell("kiosk_leaf", "leaf", 118.0, sy + dy, 138.0, 16.0, 16.0, 9.0)
        for sy in (-150.0, 150.0):   # flower buckets on the paving by the counter front corners
            kf.cyl("kiosk_bucket", "darkmetal", 175.0, sy, -0.5, 30.0, 17.0)
            kf.ell("kiosk_bucket_top", "flower_white", 175.0, sy, 38.0, 20.0, 20.0, 13.0)
    else:                          # cafe kiosk: bottles on the shelf, cups and a pot on the counter
        for i, sy in enumerate(range(-120, 121, 40)):
            kf.cyl("kiosk_bottle", "bottle", -102.0, float(sy), 153.5, 184.0, 4.5)
        for sy in (-90.0, -30.0, 30.0, 90.0):
            kf.cyl("kiosk_cup", "cream", 124.0, sy, 111.5, 120.0, 5.0)
        kf.cyl("kiosk_pot", "steel", 124.0, 0.0, 111.5, 128.0, 9.0)
        kf.ell("kiosk_pot_lid", "darkmetal", 124.0, 0.0, 131.0, 7.0, 7.0, 4.0)
    # round cornice drum, cone roof (posts run 2 cm into its underside), finial, lit fascia on the
    # front under the eaves (fascia face 3 cm proud of the counter front)
    kf.cyl("kiosk_cornice", "greenmetal", 0.0, 0.0, 236.0, 248.0, 232.0)
    kf.cone("kiosk_roof", "greenmetal", 0.0, 0.0, 248.0, 338.0, 252.0)
    kf.ell("kiosk_finial", "brass", 0.0, 0.0, 348.0, 11.0, 11.0, 13.0)
    kf.box("kiosk_fascia", "black", 158.0, 0.0, 198.0, 234.0, 6.0, 272.0)
    kf.box("kiosk_fascia_edge", "brass", 158.0, 0.0, 198.0, 206.0, 8.0, 272.0)
    kf.text(f"kiosk_sign_{tag}", name, 163.0, 0.0, 216.0, 17.0, (255, 226, 186), yaw=0.0)
    kf.box("kiosk_glow", "glow_warm", 158.0, 0.0, 188.0, 194.0, 6.0, 300.0)  # lit strip under the fascia
    bump("kiosks")


def fountain(f):
    """The central fountain in frame f (support at its oz = gravel top): an octagonal basin whose
    eight wall segments butt edge to edge so the water shows, coping on the wall, water below the
    rim, a pedestal with two bowls, a finial and eight jet nozzles."""
    R = 330.0
    seg_len = 2.0 * R * math.sin(math.pi / 8.0) - 2.0
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, R, 0.0)
        bf = f.sub(x, y, a + 180.0)
        bf.box("fount_wall", "stone", 0.0, 0.0, -0.5, 58.0, 22.0, seg_len)
        bf.box("fount_coping", "stone_trim", 0.0, 0.0, 57.5, 66.0, 36.0, seg_len + 2.0)
    f.cyl("fount_water", "water", 0.0, 0.0, 40.0, 44.0, R - 6.0)   # edge buried 6 cm in the wall
    f.cyl("fount_ped", "stone", 0.0, 0.0, 38.0, 118.0, 44.0)
    f.cyl("fount_ped_cap", "stone_trim", 0.0, 0.0, 118.0, 130.0, 60.0)
    f.cyl("fount_bowl", "stone_trim", 0.0, 0.0, 128.0, 144.0, 152.0)
    f.cyl("fount_bowl_water", "water", 0.0, 0.0, 142.0, 145.0, 134.0)  # sits on the bowl top, rim showing
    f.cyl("fount_spire", "stone", 0.0, 0.0, 148.0, 202.0, 14.0)
    f.cyl("fount_bowl2", "stone_trim", 0.0, 0.0, 200.0, 216.0, 78.0)
    f.ell("fount_finial", "brass", 0.0, 0.0, 224.0, 15.0, 15.0, 11.0)  # buried 3 cm in the upper bowl
    f.cyl("fount_jet", "jet", 0.0, 0.0, 232.0, 300.0, 4.5)
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 150.0, 0.0)
        f.ell("fount_jet", "jet", x, y, 156.0, 7.0, 7.0, 24.0)
    bump("fountains")


def carousel_spot(f, cx, cy):
    """The carousel spot, left open: a paved stone circle in the south-east lawn quarter (support =
    lawn grass top, frame f at the grass) with a segmented trim ring proud of the disc, a centre
    medallion and four bollards at the diagonals. No carousel is built: the circle stays clear for
    one later. The disc (r 205) and every bollard stay inside the 450 cm lawn."""
    cf = f.sub(cx, cy)
    seg = 2.0 * math.pi * 205.0 / 16.0 + 3.0
    for k in range(16):
        a = k * 22.5
        x, y = rel(0.0, 0.0, a, 205.0, 0.0)
        cf.boxc("car_ring", "stone_trim", x, y, 2.0, 52.0, seg, 5.0, yaw=a)
    cf.cyl("car_disc", "pave", 0.0, 0.0, -0.5, 3.0, 208.0)
    cf.cyl("car_medallion", "stone_trim", 0.0, 0.0, 2.5, 4.5, 56.0)
    cf.boxc("car_medallion_in", "darkmetal", 0.0, 0.0, 5.0, 44.0, 44.0, 1.5, yaw=45.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        x, y = rel(0.0, 0.0, a, 275.0, 0.0)
        bollard(cf, x, y)
    # a small reservation sign on the south edge of the circle, facing south out of the square
    for sx in (-60.0, 60.0):
        cf.cyl("car_sign_post", "darkmetal", sx, -210.0, -2.0, 96.0, 4.0)
    cf.box("car_sign", "black", 0.0, -215.0, 78.0, 112.0, 180.0, 5.0)
    cf.text("car_sign_text", "CAROUSEL", 0.0, -219.0, 95.0, 15.0, (255, 226, 186), yaw=-90.0)
    bump("carousel spots (left open)")


def entrance_sign(f, name):
    """The lit square-name sign at the south entrance: two iron posts (fronts buried in the board's
    back), a black board with a brass lower edge, and the invented square name 1.5 cm proud of its
    south face. f is the square frame (support = pad top); the board faces -y (south, out to the
    street)."""
    for sx in (-140.0, 140.0):
        f.cyl("gate_post", "darkmetal", sx, -1074.0, -2.0, 228.0, 5.0)
        f.cyl("gate_foot", "black", sx, -1074.0, -3.0, 4.0, 10.0)
    f.box("gate_board", "black", 0.0, -1080.0, 186.0, 232.0, 360.0, 5.0)
    f.box("gate_edge", "brass", 0.0, -1080.0, 186.0, 194.0, 360.0, 7.0)
    # board south face at ly -1082.5; text 1.5 cm proud of it, facing -y
    f.text("gate_name", name, 0.0, -1084.0, 209.0, 21.0, (255, 226, 186), yaw=-90.0)
    bump("entrance signs")


def laid_flags(f, w, d, mk="pave", flag=100.0, joint=2.0):
    """Individual paving flags over the structural slab, in frame f (oz at the flag top). Each flag
    overlaps the slab 0.5 cm, so no two tops share a height with the slab (no flicker); the visible
    2 cm joint shows the slab beneath. Flags butt edge to edge in plan."""
    nx = max(1, int(round(w / flag)))
    ny = max(1, int(round(d / flag)))
    fx, fy = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx = -w / 2.0 + fx * (i + 0.5)
            ly = -d / 2.0 + fy * (j + 0.5)
            f.box("flag", mk, lx, ly, -4.0, 0.0, fx - joint, fy - joint)
    bump("paving flags", nx * ny)


# ------------------------------------------------------------------ one square
def build_square(b, cx, cy, gz, foot, rng, name, kiosk_pair, tag):
    """The whole square on its pad: flags, gravel promenade and paths, lawn quarters with hedges,
    the fountain, plane trees, benches, cafe sets, kiosks, lamps, the open carousel spot and the
    entrance sign. f's oz is the flag top (gz + 8); grass tops are +6 over it, soil +9."""
    half = SITE / 2.0
    pt = gz + 8.0
    f = Frame(b, cx, cy, pt, 0.0)
    # structural slab reaching past the lowest ground sample, then individual flags on it
    f.box("deck_slab", "stone", 0.0, 0.0, (foot - pt) - 20.0, -3.5, SITE, SITE)
    laid_flags(f, SITE, SITE)
    # stone border strips just inside the pad edge (tops 1.5 over the flags: no flicker)
    for (lx, ly, sx, sy) in ((0.0, half - 22.0, SITE - 40.0, 44.0), (0.0, -half + 22.0, SITE - 40.0, 44.0),
                             (half - 22.0, 0.0, 44.0, SITE - 40.0), (-half + 22.0, 0.0, 44.0, SITE - 40.0)):
        f.box("pad_border", "stone_trim", lx, ly, -0.5, 1.5, sx, sy)
    # gravel promenade disc and the four cross paths to the streets (tops step over the flags)
    f.cyl("promenade", "gravel", 0.0, 0.0, -0.5, 2.5, 640.0)
    for (lx, ly, sx, sy) in ((0.0, 920.0, 170.0, 560.0), (0.0, -920.0, 170.0, 560.0),
                             (920.0, 0.0, 560.0, 170.0), (-920.0, 0.0, 560.0, 170.0)):
        f.box("cross_path", "gravel", lx, ly, -0.5, 2.0, sx, sy)
    # four lawn quarters: grass on the flags, soil bed on the grass (tops +6, +9). The south-east
    # quarter carries the open carousel circle instead of a soil bed, so its grass stays bare for
    # the disc and bollards to stand on.
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lawn", "grass", sx * 925.0, sy * 925.0, -0.5, 6.0, 450.0, 450.0)
            if not (sx > 0 and sy < 0):
                f.box("lawn_soil", "soil", sx * 925.0, sy * 925.0, 5.5, 9.0, 390.0, 390.0)
    # clipped hedges round the inner edges of the lawns (support = grass top, +6)
    gf = f.sub(0.0, 0.0, 0.0, 6.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            hedge(gf, sx * 735.0, sy * 925.0, 90.0, 450.0)    # runs along y, lawn's inner x edge
            hedge(gf, sx * 925.0, sy * 735.0, 0.0, 450.0)     # runs along x, lawn's inner y edge
    # the fountain on the gravel (support = gravel top, +2.5)
    fountain(f.sub(0.0, 0.0, 0.0, 2.5))
    f.light("fountain_light", 0.0, 0.0, 320.0, 260.0, 1100.0, (205, 228, 255))
    f.light("square_light", 0.0, 0.0, 360.0, 120.0, 1300.0, (255, 206, 150))
    # clipped plane trees: quarter centres and pad corners (support = soil top, +9), except the
    # south-east quarter centre, where the open carousel circle stands; its corner tree stands on
    # the grass top (+6) since that quarter has no soil bed.
    sf = f.sub(0.0, 0.0, 0.0, 9.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            if sx > 0 and sy < 0:
                plane_tree(rng, gf, sx * 1060.0, sy * 1060.0)
                continue
            plane_tree(rng, sf, sx * 925.0, sy * 925.0)
            plane_tree(rng, sf, sx * 1060.0, sy * 1060.0)
    # eight benches facing the fountain on the gravel (support +2.5; bench faces local +x, so the
    # sub yaw points it at the centre)
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 500.0, 0.0)
        bench(f.sub(x, y, a + 180.0, 2.5), 0.0, 0.0, 0.0)
    # eight iron lamp posts at r 700 round the promenade (support = pad top; the cardinal pair
    # stands on the gravel disc edge clear of the kiosk plinths at +-920)
    for k in range(8):
        a = k * 45.0
        x, y = rel(0.0, 0.0, a, 700.0, 0.0)
        iron_lamp(f, x, y)
    # two kiosks facing the fountain (west flower, east cafe), on the pad top
    kiosk(f, -920.0, 0.0, 0.0, kiosk_pair[0], "flowers", tag)
    kiosk(f, 920.0, 0.0, 180.0, kiosk_pair[1], "cafe", tag)
    # six bistro cafe sets along the north and south edges, chairs facing their tables
    for i, tx in enumerate((-750.0, -250.0, 250.0, 750.0)):
        cafe_set(f, tx, 985.0, 0.0, 90.0, umbrella=(i in (1, 2)))
    for tx in (-750.0, 750.0):
        cafe_set(f, tx, -985.0, 0.0, -90.0)
    # the carousel spot, left open, in the south-east lawn (support = grass top, +6; that quarter
    # has no soil bed, see above)
    carousel_spot(gf, 925.0, -925.0)
    # the lit name sign at the south entrance
    entrance_sign(f, name)
    bump("squares", 1)
    return f


def try_block(b, clear, block, cx, cy, rng, name, kiosk_pair, tag):
    """Try (cx, cy) as a square site on this block. Returns True when built and claimed."""
    x0, x1, y0, y1 = OP.block(block)
    half = SITE / 2.0
    if cx - half < x0 + 200.0 or cx + half > x1 - 200.0 or cy - half < y0 + 200.0 or cy + half > y1 - 200.0:
        return False
    for qx, qy in ((cx - half, cy - half), (cx + half, cy - half), (cx - half, cy + half),
                   (cx + half, cy + half), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: candidate ({cx:.0f}, {cy:.0f}) inside the River Walk keep-out")
            return False
    pts = [(cx - half + 60.0, cy - half + 60.0), (cx + half - 60.0, cy - half + 60.0),
           (cx - half + 60.0, cy + half - 60.0), (cx + half - 60.0, cy + half - 60.0),
           (cx, cy), (cx, cy - half + 60.0), (cx, cy + half - 60.0),
           (cx - half + 60.0, cy), (cx + half - 60.0, cy)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block}: candidate ({cx:.0f}, {cy:.0f}) has no land (water or nothing under it)")
            return False
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block}: candidate ({cx:.0f}, {cy:.0f}) ground varies {max(zs) - min(zs):.0f} cm "
            f"over limit {FLAT_TOL:.0f}")
        return False
    gz, foot = max(zs), min(zs) - 100.0
    top = gz + 8.0 + TREE_TOP
    if not clear.is_clear(cx - half, cx + half, cy - half, cy + half, foot, top,
                            what=f"parisian square {block} ({name})"):
        return False
    local = Batch()
    snap = dict(COUNT)
    try:
        build_square(local, cx, cy, gz, foot, rng, name, kiosk_pair, tag)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"square FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        SKIPPED.append(f"square {block} (build error)")
        return False
    clear.claim(cx - half, cx + half, cy - half, cy + half, foot, top)
    b.merge(local)
    log(f"built {name} on {block} at ({cx:.0f}, {cy:.0f}, pad {gz + 8.0:.0f})")
    return True


# Candidate offsets from a block centre, in the order tried (centre first, then the quarters and
# edge midpoints, all keeping the 24 m pad at least 2 m inside the block line).
CANDIDATES = [(0.0, 0.0), (1500.0, 1500.0), (-1500.0, 1500.0), (1500.0, -1500.0),
              (-1500.0, -1500.0), (2100.0, 0.0), (-2100.0, 0.0), (0.0, 2100.0), (0.0, -2100.0)]


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (block, cx, cy)

    try:
        centre = DP.DISTRICTS[THEME]["centre"]
    except Exception:  # noqa: BLE001
        centre = (-30000.0, 42000.0)
    try:
        blocks = DP.theme_blocks(THEME)
    except Exception as e:  # noqa: BLE001
        log(f"skip uptown blocks: {e}")
        blocks = []

    def _dist(block):
        x0, x1, y0, y1 = OP.block(block)
        return math.hypot((x0 + x1) / 2.0 - centre[0], (y0 + y1) / 2.0 - centre[1])

    # nearest the district centre first: that is where out_north puts its park and dome blocks
    for block in sorted(blocks, key=_dist):
        if len(built) >= MAX_SQUARES:
            break
        rng = random.Random(OP.seed("pprsx-" + block))
        idx = len(built)
        x0, x1, y0, y1 = OP.block(block)
        bcx, bcy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        for (ox, oy) in CANDIDATES:
            at = try_block(batch, clear, block, bcx + ox, bcy + oy, rng,
                           SQUARE_NAMES[idx], KIOSK_NAMES[idx], idx + 1)
            if at:
                built.append((block, bcx + ox, bcy + oy))
                log(f"uptown: square placed on {block} ({len(built)}/{MAX_SQUARES})")
                break
        else:
            log(f"uptown: no clear square site on {block}")

    batch.flush()
    log(f"squares built: {len(built)}/{MAX_SQUARES} " +
        (", ".join(f"{SQUARE_NAMES[i]} ({blk})" for i, (blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if not built:
        log("ERROR: no square built at all (every uptown block was blocked, steep or water)")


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
