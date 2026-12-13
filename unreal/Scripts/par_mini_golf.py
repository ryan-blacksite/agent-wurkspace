"""par_mini_golf: Tropical mini-golf courses with waterfalls, rock caves, palms and a
clubhouse bar (job 384 of the office swarm).

SWARM.md job row 384, word for word:
"| 384 | `par_mini_golf` | Two or three tropical mini-golf courses with waterfalls, rock caves,
palms, and a bar at the clubhouse | `pmgx_` | `City/Paradise/MiniGolf` |  | open |"

Governing text (SWARM.md, "Ring 3 nights and more paradise (376-385, Dec 13): add-only" and
"Paradise hangouts (369-375, Dec 13): add-only"): more of Ryan's utopia rule ("Dubai + Vegas +
Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with places to hang out"), in
new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot
and log it. Invented names, no people, no real brands, no browns on furniture. Never build on
Ryan's tower or inside another job's footprint; skip and log instead. Every RULES.md pass holds
(bug pass, cleanup pass, photoreal bar, cross-check by another AI family).

What it builds (label prefix pmgx_, folder City/Paradise/MiniGolf; existing materials, engine
shapes and existing project meshes only, no new assets, nothing hidden, nothing removed except
its own prefix):
- Three tropical 18-hole mini-golf courses, one per site, on the first empty flat block centres
  found at run time in leisure districts tried in this order (gardens, resort, lakeside, wellness,
  sports, campus, southwest, west, northwest, oldtown, techpark, cinema, market, music, fashion,
  estates, hillside, north, south), at most one course per district. A site is a 60 x 42 m pad
  (plus a grass apron) centred in its 90 m block, at least 5 m inside the block line, with traced
  dry ground everywhere under it (spread at most 250 cm), clear of every existing building with
  `city_clear.Clearance`, and clear of the River Walk keep-out. A district with no fitting block
  is logged and the next is tried; a course that cannot be built is skipped whole, never half.
- Each course: 18 numbered putting lanes (six rows of three, serpentine numbering, stone edging,
  tee mats, cups with flagsticks and numbered tee signs) on a level pad with paved walking paths,
  benches, bollard path lights and planted beds (gravel, sand, boulders, shrubs, palms in stone
  planters). Obstacles cycle so every course has three rock-cave tunnels the ball putts through,
  three waterfall grottoes (stacked boulders, a falling water sheet, foam and a pond at the cup
  end), three pond hazards with stepping stones, plus boulder chicanes, island boulders, sand
  bunkers and tiki torches.
- A clubhouse along the south edge of each course: a raised stone deck, an open pavilion roof on
  black posts over the bar (counter with stools, back bar with lit bottles, brass rail, lit
  invented-name fascia sign), a pergola terrace with sofas, a rug, dining tables with parasols
  and chairs, a fire pit, string lights, a putter rack, a ball dispenser and a score lectern.
  A gated entrance with a lit name sign on the street side. Point lights cast no shadows and
  are capped; the rest of the night glow is emissive. No people, no real brands.

PHOTOREAL PASS 526 (Dec 13), kept at the top of the script per SWARM.md 507-549: same prefix
pmgx_, same folder, same course sites, lane layout and clubhouse volumes. Nothing is moved
except where the old placement was plainly wrong, and each move is listed here:
- the cave pillars stood 30 cm inside the putting lane; they now sit at the lane edge (the
  ball has a clear 160 cm tunnel);
- the fire bowl was wider than its stone ring; the bowl now nests inside the ring;
- the pergola slats floated 1 cm over their beams; they are seated on them;
- the west and east walking paths stopped at the last row's centre; each is carried 1 m on.
Everything else added sits inside the apron the script already claims.
Bugs fixed:
- the festoon wire pitch was negated, so every span tilted against its own sag; the sign is
  fixed and every bulb now hangs under its wire;
- the parasol's four overlapping panels read as a lumpy square from below; it is a ribbed cone now;
- the ISM queue could not be sorted when one label had both a mesh and a material variant;
- a failing River Walk keep-out check was swallowed; it is logged and the spot is skipped;
- the clubhouse sign count was bumped twice.
Real meshes instead of engine cubes:
- boulders, cave rocks, pond rims and rock clusters: SM_Terrx_Rock1/2 (real lumpy rocks);
- benches: SM_ParkX_SlatSeat/SlatBack/Bar on M_ParkX_BenchSlat and M_ParkX_BlackMetal;
- palm pots: the lathe-turned SM_Lifex_RoundPlanter (squashed to the old rim height, so every
  palm keeps its height and spot).
No browns: planting beds are grey stone gravel (M_PLZ_StoneDark) inside a pale stone edge,
and the terracotta accent is gone (sage, navy and cream only).
Detail added (all inside the claimed apron): parasols are ribbed fabric cones; the ponds
have liners, stone rims, lily pads and reeds; the waterfall has a wet lip, a second inner
sheet, layered foam and a rimmed pool; the caves have a dark inner ceiling, a keystone and
moss; the bunkers have raked ripples; the cups have a metal collar and the flags a hem; the
tee boxes have markers; the paths have a paver border and the beds a curb; the clubhouse
deck has an edge fascia, the pavilion has side fascias, wall battens and warm glow behind
its glass; the bar has a slatted front, a mirror, bottle necks, glassware and a tap tower;
the stools have footrests; the pergola has rafters, vines and lanterns; the gate has post
caps and two lanterns. Point lights stay under the existing cap; all new glow is emissive.

Run in the live editor (PC session only):
    py "Scripts/par_mini_golf.py"
Log: par_mini_golf.txt next to this script. Safe to re-run: it destroys every pmgx_ actor first
(after every reused asset path has been loaded, so a missing asset stops the run before anything
is destroyed) and then rebuilds the same courses on the same blocks.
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

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pmgx_"
FOLDER = "City/Paradise/MiniGolf"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first, same order as the other paradise jobs.
MATS = {
    "grass": [PD + "MI_ParkX_Grass"],
    "turf": [RB + "M_RBT_Lawn", PD + "MI_ParkX_Grass"],
    "pave": [PD + "MI_ParkX_Pave"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "gravel": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Concrete"],
    "soil": [PLZ + "M_PLZ_Soil", LX + "M_Lifex_Soil"],
    "sand": [BAY + "M_Bay_Sand"],
    "rock": [BAY + "MI_Bay_Rock"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White", RB + "M_RBT_Render"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal", SF + "M_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle", SF + "M_SF_Glass"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_LampGlow"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "water": [PLZ + "M_PLZ_Water"],
    "foam": [PLZ + "M_PLZ_White"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_navy": [LX + "M_Lifex_UmbNavy"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_metal": [PD + "M_ParkX_BlackMetal", LX + "M_Lifex_Black"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
    "leaf": "/Game/Bay/ParkDetail/SM_ParkX_LeafA",
    "rock1": "/Game/Bay/TerrainDetail/SM_Terrx_Rock1",       # ~1 m lumpy rock, centred
    "rock2": "/Game/Bay/TerrainDetail/SM_Terrx_Rock2",
    "bench_seat": "/Game/Bay/ParkDetail/SM_ParkX_SlatSeat",  # 180 long y, 9 deep x, 4 thick z
    "bench_back": "/Game/Bay/ParkDetail/SM_ParkX_SlatBack",  # 180 long y, 3 deep x, 8 tall z
    "bench_bar": "/Game/Bay/ParkDetail/SM_ParkX_Bar",        # 100 x 100 x 100 chamfered bar
    "round_planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",  # foot z 0, rim z 50, r 61
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

COURSE_NAMES = ["LAGOON LINKS", "TIKI TEE CLUB", "CORAL COVE GOLF"]
ACCENTS = ["fabric_sage", "fabric_navy", "fabric_cream"]
DISTRICT_ORDER = ["gardens", "resort", "lakeside", "wellness", "sports", "campus",
                  "southwest", "west", "northwest", "oldtown", "techpark", "cinema",
                  "market", "music", "fashion", "estates", "hillside", "north", "south"]

SITE_W, SITE_D = 6000.0, 4200.0     # one course's pad, 60 x 42 m
FLAT_TOL = 250.0                    # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_COURSES = 3
MAX_LIGHTS = 24
ROWS_Y = (-1200.0, -660.0, -120.0, 420.0, 960.0, 1500.0)   # lane centres, 540 cm apart
SEGMENTS_X = ((-2550.0, -1050.0), (-700.0, 700.0), (1050.0, 2550.0))
LANE_W = 160.0
TURF_TOP = 10.0                     # putting surface height over the pad top
DECK_TOP = 18.0                     # clubhouse deck height over the pad top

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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "water", "bloom", "flower", "foam", "flag_")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. A course builds into its own Batch, merged only
    when the whole course succeeds."""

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

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

    def mesh3(self, label, key, x, y, z, yaw, sx, sy, sz, pitch=0.0, roll=0.0, mk=None):
        """One real mesh with a separate scale per axis (rocks, bench slats, pots)."""
        if min(sx, sy, sz) <= 0.0:
            return
        self._put(label, MESHES[key], mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def cone(self, label, mk, x, y, z, r, h, yaw=0.0):
        if r < 0.3 or h < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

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
        # mk may be None (a mesh) while the same label also has a material variant: sort a string key
        for (label, mesh, mk), ts in sorted(self.q.items(),
                                           key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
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
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

    def mesh3(self, label, key, lx, ly, z, yaw, sx, sy, sz, pitch=0.0, roll=0.0, mk=None):
        x, y = self.world(lx, ly)
        self.b.mesh3(label, key, x, y, self.oz + z, self.yaw + yaw, sx, sy, sz, pitch, roll, mk)

    def cone(self, label, mk, lx, ly, z, r, h, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + z, r, h, self.yaw + yaw)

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


_keepout_err = [False]


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there). A failed check is
    logged once and treated as a keep-out: a site that can't be checked is not built on."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception as e:  # noqa: BLE001
        if not _keepout_err[0]:
            _keepout_err[0] = True
            log(f"River Walk keep-out check failed ({e}): uncheckable sites are skipped")
        return True


# ------------------------------------------------------------------ small parts
def bollard(f, lx, ly, z0):
    """A slim black path bollard with a brass band and a warm glowing head under a cap."""
    f.box("boll_base", "black", lx, ly, z0 - 1.0, z0 + 3.0, 20.0, 20.0)
    f.cyl("boll_collar", "darkmetal", lx, ly, z0 + 3.0, z0 + 6.0, 8.0)
    f.cyl("boll_pole", "black", lx, ly, z0 + 6.0, z0 + 62.0, 5.0)
    f.cyl("boll_band", "brass", lx, ly, z0 + 58.0, z0 + 64.0, 6.2)
    f.cyl("boll_glass", "bulb_warm", lx, ly, z0 + 64.0, z0 + 80.0, 4.6)
    f.cyl("boll_cap", "black", lx, ly, z0 + 80.0, z0 + 86.0, 7.0)
    f.cyl("boll_finial", "brass", lx, ly, z0 + 86.0, z0 + 89.0, 2.5)
    bump("bollard lights")


def boulder(f, rng, lx, ly, z0, rx, ry, rz):
    """One weathered boulder: a real lumpy rock mesh, turned and seated into z0."""
    sx = rx * rng.uniform(0.9, 1.1)
    sy = ry * rng.uniform(0.9, 1.1)
    yaw = rng.uniform(0.0, 180.0)
    key = "rock1" if (int(abs(lx)) + int(abs(ly))) % 2 else "rock2"
    f.mesh3("boulder", key, lx, ly, z0 + rz * 0.72, yaw, sx / 50.0, sy / 50.0, rz / 42.0, mk="rock")
    bump("boulders")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in the lathe-turned round planter, with a shrub at its foot."""
    s = scale or rng.uniform(0.95, 1.35)
    f.mesh3("palm_pot", "round_planter", lx, ly, z0, 0.0,
            78.0 / 61.0, 78.0 / 61.0, 16.0 / 50.0, mk="planter")
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 105.0, ly + 40.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def flower_dot(f, rng, lx, ly, z0):
    mk = rng.choice(("bloom", "flower_white", "flower_red", "flower_gold"))
    f.ell("flower", mk, lx, ly, z0 + 7.0, 9.0, 9.0, 7.0)
    bump("flower dots")


def bench(f, lx, ly, z0, yaw=0.0):
    """A park bench on the real ParkX slat and bar meshes, backrest on the -ly side."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-27.0, -9.0, 9.0, 27.0):
        bf.mesh3("bench_seat", "bench_seat", 0.0, sy, 46.5, 90.0, 1.0, 200.0 / 180.0, 1.0,
                 mk="bench_slat")
    for zc in (72.0, 96.0):
        bf.mesh3("bench_back", "bench_back", 0.0, -36.0, zc, 90.0, 1.0, 200.0 / 180.0, 1.0,
                 mk="bench_slat")
    for sx in (-88.0, 88.0):
        for sy in (-20.0, 20.0):
            bf.mesh3("bench_leg", "bench_bar", sx, sy, 22.25, 0.0, 0.06, 0.06, 0.445,
                     mk="bench_metal")
        bf.mesh3("bench_arm", "bench_bar", sx, 0.0, 52.0, 0.0, 0.05, 0.52, 0.05, mk="bench_metal")
        bf.mesh3("bench_arm_post", "bench_bar", sx, 20.0, 47.0, 0.0, 0.05, 0.05, 0.05,
                 mk="bench_metal")
        bf.mesh3("bench_backpost", "bench_bar", sx, -36.0, 72.5, 0.0, 0.05, 0.05, 0.56,
                 mk="bench_metal")
    bump("benches")


def parasol(f, lx, ly, z0, mk="fabric_cream"):
    """A market parasol: a black pole, a ribbed fabric canopy and a brass finial."""
    f.cyl("par_pole", "black", lx, ly, z0, z0 + 250.0, 2.5)
    f.cone("par_canopy", mk, lx, ly, z0 + 226.0, 172.0, 44.0)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 92.0, 0.0)
        f.boxc("par_rib", "black", cx, cy, z0 + 224.5, 160.0, 1.6, 1.6, yaw=a, pitch=-14.0)
    f.cyl("par_finial", "brass", lx, ly, z0 + 248.0, z0 + 262.0, 3.2)
    f.ell("par_finial_tip", "brass", lx, ly, z0 + 266.0, 4.5, 4.5, 4.5)
    bump("parasols")


def sofa(f, lx, ly, z0, yaw):
    """A low lounge sofa: concrete base, pale cushions, navy pillows (no browns)."""
    sf = f.sub(lx, ly, yaw, z0)
    for sx in (-88.0, 88.0):
        for sy in (-30.0, 30.0):
            sf.cyl("sofa_leg", "brass", sx, sy, 0.0, 10.0, 4.0)
    sf.box("sofa_base", "concrete", 0.0, 0.0, 10.0, 45.0, 220.0, 84.0)
    sf.box("sofa_back", "concrete", 0.0, -33.0, 45.0, 105.0, 220.0, 18.0)
    for sx in (-104.0, 104.0):
        sf.box("sofa_arm", "concrete", sx, 0.0, 45.0, 78.0, 12.0, 84.0)
    for sx in (-51.0, 51.0):
        sf.box("sofa_cushion", "fabric_cream", sx, 4.0, 45.0, 63.0, 96.0, 72.0)
        sf.box("sofa_back_cushion", "fabric_cream", sx, -22.0, 63.0, 97.0, 96.0, 16.0)
    sf.box("sofa_pillow", "fabric_navy", -52.0, -8.0, 63.0, 88.0, 84.0, 30.0)
    sf.box("sofa_pillow_b", "fabric_sage", 52.0, -8.0, 63.0, 88.0, 84.0, 30.0)
    bump("sofas")


def chair(f, lx, ly, z0, yaw):
    """A dining chair facing local +x of its own frame."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "fabric_cream", 0.0, 0.0, 45.0, 50.0, 46.0, 44.0)
    cf.box("chair_cushion", "fabric_cream", 1.0, 0.0, 50.0, 53.0, 42.0, 40.0)
    cf.box("chair_back", "fabric_cream", -21.0, 0.0, 50.0, 92.0, 5.0, 44.0)
    cf.box("chair_back_cushion", "fabric_cream", -17.5, 0.0, 56.0, 88.0, 4.0, 38.0)
    for sx in (-18.0, 18.0):
        for sy in (-18.0, 18.0):
            cf.cyl("chair_leg", "darkmetal", sx, sy, -2.0, 45.0, 2.2)
    for sy in (-18.0, 18.0):
        cf.box("chair_stretcher", "darkmetal", 0.0, sy, 14.0, 16.0, 36.0, 2.0)
    bump("chairs")


def dining_table(f, lx, ly, z0, mk):
    f.cyl("dtab_top", "stonewhite", lx, ly, z0 + 72.0, z0 + 78.0, 62.0)
    f.cyl("dtab_band", "brass", lx, ly, z0 + 70.0, z0 + 72.0, 63.0)
    f.cyl("dtab_post", "darkmetal", lx, ly, z0, z0 + 70.0, 5.0)
    f.cyl("dtab_foot", "darkmetal", lx, ly, z0, z0 + 6.0, 30.0)
    for a in (45.0, 135.0, 225.0, 315.0):
        cx, cy = rel(lx, ly, a, 105.0, 0.0)
        chair(f, cx, cy, z0, a + 180.0)
    parasol(f, lx, ly, z0 + 78.0, mk)
    for a in (0.0, 120.0, 240.0):
        cx, cy = rel(lx, ly, a, 34.0, 0.0)
        f.cyl("dtab_glass", "glass", cx, cy, z0 + 78.0, z0 + 90.0, 3.4)
    f.cyl("dtab_candle", "glass", lx + 34.0, ly + 18.0, z0 + 78.0, z0 + 88.0, 5.0)
    f.ell("dtab_flame", "bulb_warm", lx + 34.0, ly + 18.0, z0 + 92.0, 3.0, 3.0, 4.0)
    bump("dining tables")


def coffee_table(f, lx, ly, z0):
    f.box("ctab_top", "stonewhite", lx, ly, z0 + 36.0, z0 + 42.0, 130.0, 65.0)
    f.box("ctab_shelf", "darkmetal", lx, ly, z0 + 12.0, z0 + 15.0, 110.0, 50.0)
    for sx in (-52.0, 52.0):
        for sy in (-22.0, 22.0):
            f.box("ctab_leg", "darkmetal", lx + sx, ly + sy, z0, z0 + 36.0, 6.0, 6.0)
    f.cyl("ctab_vase", "glass", lx, ly, z0 + 42.0, z0 + 58.0, 7.0)
    f.ell("ctab_bloom", "bloom", lx, ly, z0 + 62.0, 12.0, 12.0, 9.0)
    f.box("ctab_book", "fabric_navy", lx + 34.0, ly - 10.0, z0 + 42.0, z0 + 45.0, 26.0, 18.0)
    f.box("ctab_book_b", "stonewhite", lx + 34.0, ly - 10.0, z0 + 45.0, z0 + 47.0, 24.0, 16.0)
    bump("coffee tables")


def firepit(f, lx, ly, z0, light_it=True):
    """A stone-ringed fire bowl with layered flames; the bowl nests inside the ring."""
    for k in range(12):
        a = 360.0 * k / 12.0
        cx, cy = rel(lx, ly, a, 100.0, 0.0)
        f.mesh3("fire_stone", "rock1" if k % 2 else "rock2", cx, cy, z0 + 13.0, a + 90.0,
                0.62, 0.28, 0.34, mk="stone")
    f.cyl("fire_bowl", "black", lx, ly, z0 + 6.0, z0 + 24.0, 84.0)
    f.cyl("fire_bowl_rim", "darkmetal", lx, ly, z0 + 24.0, z0 + 28.0, 90.0)
    f.cyl("fire_coal", "black", lx, ly, z0 + 28.0, z0 + 32.0, 64.0)
    f.ell("fire_flame", "bulb_amber", lx, ly, z0 + 48.0, 15.0, 15.0, 20.0)
    f.ell("fire_flame_hi", "bulb_warm", lx, ly, z0 + 60.0, 7.5, 7.5, 13.0)
    bump("fire pits")
    if light_it:
        f.light("fire_light", lx, ly, z0 + 120.0, 45.0, 750.0, (255, 150, 80))


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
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
              math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0,
              3.6, 3.6, 5.0)
    bump("festoon spans")


def tiki_torch(f, lx, ly, z0):
    """A tiki torch: a dark pole with wrapped nodes, a brass collar and a warm flame tip."""
    f.cyl("torch_base", "darkmetal", lx, ly, z0, z0 + 8.0, 14.0)
    f.cyl("torch_pole", "black", lx, ly, z0 + 8.0, z0 + 150.0, 3.2)
    for zz in (z0 + 52.0, z0 + 96.0):
        f.cyl("torch_wrap", "planter", lx, ly, zz, zz + 6.0, 4.6)
    f.cyl("torch_collar", "brass", lx, ly, z0 + 132.0, z0 + 138.0, 7.0)
    f.cyl("torch_head", "planter", lx, ly, z0 + 138.0, z0 + 166.0, 9.0)
    f.ell("torch_flame", "bulb_amber", lx, ly, z0 + 174.0, 6.0, 6.0, 10.0)
    f.ell("torch_flame_hi", "bulb_warm", lx, ly, z0 + 182.0, 3.0, 3.0, 5.0)
    bump("tiki torches")


# ------------------------------------------------------------------ hole obstacles
def cave_tunnel(f, rng, xc, yc):
    """A rock cave across the lane: two boulder pillars and a lintel slab the ball putts under.
    The pillars sit at the lane edge (they used to stand 30 cm inside the putting line)."""
    for s in (-1.0, 1.0):
        py = yc + s * 175.0
        boulder(f, rng, xc, py, 0.0, 85.0, 58.0, 66.0)
        boulder(f, rng, xc + rng.uniform(-15.0, 15.0), py + rng.uniform(-8.0, 8.0), 82.0,
                78.0, 54.0, 58.0)
        boulder(f, rng, xc - 55.0, py + s * 30.0, 0.0, 55.0, 42.0, 42.0)
    f.boxc("cave_lintel", "rock", xc, yc, TURF_TOP + 198.0, 180.0, 360.0, 62.0,
           yaw=rng.uniform(-3.0, 3.0))
    # a shaded roof just under the lintel and a keystone on top: the tunnel reads deep, not open
    f.boxc("cave_ceiling", "black", xc, yc, TURF_TOP + 164.0, 150.0, 176.0, 2.0)
    f.mesh3("cave_key", "rock1", xc, yc, TURF_TOP + 245.0, 15.0, 1.35, 1.35, 0.85, mk="rock")
    boulder(f, rng, xc - 40.0, yc - 70.0, TURF_TOP + 222.0, 85.0, 70.0, 42.0)
    boulder(f, rng, xc + 45.0, yc + 80.0, TURF_TOP + 218.0, 75.0, 62.0, 38.0)
    for dx in (-70.0, 0.0, 70.0):
        f.mesh("cave_fern", "leaf", xc + dx, yc - 140.0, TURF_TOP + 228.0,
               rng.uniform(0.0, 360.0), rng.uniform(1.2, 1.7))
    for s in (-1.0, 1.0):
        f.mesh3("cave_moss", "leaf", xc + s * 40.0, yc - 60.0, TURF_TOP + 236.0, 90.0 * s,
                1.0, 1.0, 0.3)
        f.mesh3("cave_fern_base", "leaf", xc - 95.0, yc + s * 255.0, 0.0, 180.0 + 90.0 * s,
                1.0, 1.0, 0.9)
    bump("rock caves")


def waterfall(f, rng, pond_x, lane_y, occupied):
    """A waterfall grotto north of the lane: stacked boulders, a falling sheet, foam and a pond."""
    pond_y = lane_y + 230.0
    # pond: stone base, dark liner, water, and a ring of real rocks round the rim
    f.cyl("pond_base", "stone", pond_x, pond_y, 2.0, 12.0, 185.0, ry=118.0)
    f.cyl("pond_liner", "black", pond_x, pond_y, 12.0, 13.0, 170.0, ry=104.0)
    f.cyl("pond_water", "water", pond_x, pond_y, 13.0, 16.0, 168.0, ry=102.0)
    for k in range(10):
        a = math.radians(36.0 * k)
        rx = 178.0 + 3.0 * (k % 3)
        ry = 111.0 + 3.0 * (k % 2)
        f.mesh3("pond_rim", "rock1" if k % 2 else "rock2",
                pond_x + math.cos(a) * rx, pond_y + math.sin(a) * ry, 10.0, 36.0 * k,
                0.5 + 0.12 * (k % 3), 0.5, 0.42 + 0.08 * (k % 2), mk="rock")
    # grotto wall of boulders behind the pond (north side), three tiers
    wall_y = lane_y + 362.0
    for dx in (-115.0, 0.0, 115.0):
        boulder(f, rng, pond_x + dx + rng.uniform(-8.0, 8.0), wall_y, 0.0, 92.0, 48.0, 62.0)
    for dx in (-70.0, 55.0):
        boulder(f, rng, pond_x + dx, wall_y + 6.0, 92.0, 84.0, 46.0, 56.0)
    boulder(f, rng, pond_x - 170.0, pond_y + 30.0, 0.0, 62.0, 52.0, 48.0)
    boulder(f, rng, pond_x + 175.0, pond_y + 20.0, 0.0, 58.0, 50.0, 44.0)
    f.box("fall_lip", "stone", pond_x, wall_y - 18.0, 188.0, 208.0, 340.0, 84.0)
    # a wet dark band on the lip's face, under the falling water
    f.box("fall_lip_wet", "rock", pond_x, wall_y - 58.0, 186.0, 202.0, 320.0, 6.0)
    # the falling sheet: top tucked under the lip, foot buried in the pond water
    f.boxc("fall_sheet", "water", pond_x, lane_y + 316.0, 108.0, 150.0, 5.0, 196.0, roll=-8.0)
    f.boxc("fall_sheet_in", "foam", pond_x + 18.0, lane_y + 319.0, 100.0, 58.0, 3.0, 174.0, roll=-8.0)
    for k, (dx, w, h) in enumerate(((-44.0, 26.0, 180.0), (40.0, 20.0, 168.0))):
        f.boxc("fall_strand", "water", pond_x + dx, lane_y + 322.0 + 2.0 * k, 98.0, w, 2.0, h,
               roll=-8.0)
    for i, (rz, rr) in enumerate(((5.0, 46.0), (6.0, 32.0), (7.0, 20.0))):
        f.ell("fall_foam", "foam", pond_x + 12.0 * (i - 1), lane_y + 298.0 + 4.0 * i,
              16.0 + 0.6 * i, rr, rr * 0.5, rz)
    for k in range(5):
        rx, ry = pond_x - 150.0 + 75.0 * k, pond_y - 96.0 + 6.0 * (k % 2)
        h = 54.0 + 12.0 * (k % 3)
        f.cyl("reed_stalk", "turf", rx, ry, 12.0, h, 0.8)
        f.ell("reed_head", "bloom", rx, ry, h + 3.0, 2.2, 2.2, 5.0)
    f.mesh("fall_fern", "leaf", pond_x - 190.0, wall_y - 40.0, 120.0,
           rng.uniform(0.0, 360.0), 1.6)
    f.mesh("fall_fern", "leaf", pond_x + 195.0, wall_y - 40.0, 110.0,
           rng.uniform(0.0, 360.0), 1.4)
    occupied.append((pond_x - 230.0, pond_x + 230.0, lane_y + 100.0, lane_y + 420.0))
    bump("waterfalls")
    f.light("fall_light", pond_x, pond_y, 170.0, 30.0, 650.0, (185, 225, 255))


def pond_hazard(f, rng, pond_x, lane_y, occupied):
    """A still pond beside the lane with stepping stones and a palm at its end."""
    pond_y = lane_y + 230.0
    f.cyl("pond_base", "stone", pond_x, pond_y, 2.0, 12.0, 200.0, ry=115.0)
    f.cyl("pond_liner", "black", pond_x, pond_y, 12.0, 13.0, 184.0, ry=102.0)
    f.cyl("pond_water", "water", pond_x, pond_y, 13.0, 16.0, 182.0, ry=100.0)
    for k in range(12):
        a = math.radians(30.0 * k)
        f.mesh3("pond_rim", "rock1" if k % 2 else "rock2",
                pond_x + math.cos(a) * (192.0 + 3.0 * (k % 3)),
                pond_y + math.sin(a) * (108.0 + 2.0 * (k % 2)), 10.0, 30.0 * k,
                0.48 + 0.1 * (k % 3), 0.45, 0.4 + 0.06 * (k % 2), mk="rock")
    for dx in (-120.0, 0.0, 120.0):
        f.mesh3("pond_stone", "rock1" if dx else "rock2", pond_x + dx, pond_y, 14.0, 90.0,
                0.76, 0.6, 0.14, mk="stone")
    for k in range(4):
        px, py = pond_x - 90.0 + 60.0 * k, pond_y + 30.0 - 18.0 * k
        f.cyl("lily_pad", "turf", px, py, 16.2, 16.8, 16.0)
        if k % 2 == 0:
            f.ell("lily_flower", "flower_white", px, py, 18.0, 5.0, 5.0, 4.0)
        h = 58.0 + 8.0 * (k % 2)
        f.cyl("reed_stalk", "turf", pond_x - 60.0 + 40.0 * k, pond_y + 92.0, 12.0, h, 0.8)
        f.ell("reed_head", "bloom", pond_x - 60.0 + 40.0 * k, pond_y + 92.0, h + 3.0,
              2.0, 2.0, 4.5)
    boulder(f, rng, pond_x - 215.0, pond_y, 0.0, 55.0, 48.0, 40.0)
    boulder(f, rng, pond_x + 215.0, pond_y - 40.0, 0.0, 50.0, 44.0, 36.0)
    palm_at(f, rng, pond_x + 285.0, pond_y + 90.0, 4.0, scale=1.0)
    occupied.append((pond_x - 240.0, pond_x + 320.0, lane_y + 100.0, lane_y + 420.0))
    bump("pond hazards")


def sand_bunker(f, rng, xc, yc):
    """A sand bunker lapping across the south half of the lane, rimmed with stone."""
    f.box("bunker_sand", "sand", xc, yc - 28.0, TURF_TOP, TURF_TOP + 3.0, 280.0, 104.0)
    f.box("bunker_rim", "stone", xc, yc + 32.0, TURF_TOP, TURF_TOP + 10.0, 296.0, 16.0)
    for s in (-1.0, 1.0):
        f.box("bunker_rim_end", "stone", xc + s * 148.0, yc - 28.0, TURF_TOP, TURF_TOP + 10.0,
              16.0, 104.0)
    for k in range(5):
        f.box("bunker_rake", "sand", xc - 100.0 + 50.0 * k, yc - 62.0 + 11.0 * k,
              TURF_TOP + 3.0, TURF_TOP + 3.6, 32.0, 6.0)
    bump("sand bunkers")


def chicane(f, rng, xc, yc):
    """Two boulders nudging the line left then right, leaving a puttable gap each time."""
    boulder(f, rng, xc - 190.0, yc - 42.0, TURF_TOP, 72.0, 56.0, 58.0)
    boulder(f, rng, xc + 190.0, yc + 42.0, TURF_TOP, 72.0, 56.0, 58.0)
    bump("boulder chicanes")


def island_boulder(f, rng, xc, yc):
    """One fat boulder standing in the middle of the lane, gaps both sides."""
    boulder(f, rng, xc, yc, TURF_TOP, 58.0, 45.0, 64.0)
    boulder(f, rng, xc + 90.0, yc + 30.0, TURF_TOP, 40.0, 34.0, 34.0)
    bump("island boulders")


# ------------------------------------------------------------------ one hole
def build_hole(f, rng, number, x0, x1, yc, play_dir, accent, occupied):
    """One numbered hole: turf lane, stone edging, tee mat and sign, cup and flag, obstacle."""
    cx = (x0 + x1) / 2.0
    length = x1 - x0
    f.box("turf", "turf", cx, yc, -6.0, TURF_TOP, length, LANE_W)
    for s in (-1.0, 1.0):
        f.box("lane_fringe", "grass", cx, yc + s * (LANE_W / 2.0 - 2.0), TURF_TOP,
              TURF_TOP + 0.5, length, 4.0)
    # stone edging along both long sides, blocks butted edge to edge
    n = max(2, int(math.ceil(length / 140.0)))
    seg = length / n
    for s in (-1.0, 1.0):
        ey = yc + s * (LANE_W / 2.0 + 9.0)
        for k in range(n):
            f.box("lane_edge", "stonewhite", x0 + seg * (k + 0.5), ey, -4.0, 24.0, seg, 18.0)
    # a stone backstop behind the cup, so the far end of the lane reads finished
    back_x = x1 - 8.0 if play_dir > 0 else x0 + 8.0
    f.box("lane_backstop", "stonewhite", back_x, yc, -4.0, 24.0, 16.0, LANE_W + 36.0)
    f.box("lane_backstop_cap", "stone", back_x, yc, 24.0, 27.0, 20.0, LANE_W + 40.0)
    # tee mat at the start end, cup and flag at the far end
    if play_dir > 0:
        tee_x, cup_x = x0 + 115.0, x1 - 135.0
    else:
        tee_x, cup_x = x1 - 115.0, x0 + 135.0
    f.box("tee_mat", "stone", tee_x, yc, TURF_TOP, TURF_TOP + 3.0, 210.0, LANE_W - 24.0)
    f.cyl("cup_apron", "grass", cup_x, yc, TURF_TOP, TURF_TOP + 0.3, 22.0)
    for s in (-1.0, 1.0):
        f.ell("tee_marker", accent, tee_x - play_dir * 90.0, yc + s * (LANE_W / 2.0 - 14.0),
              TURF_TOP + 4.0, 5.0, 5.0, 4.0)
    f.cyl("cup_rim", "foam", cup_x, yc, TURF_TOP, TURF_TOP + 0.8, 15.0)
    f.cyl("cup_collar", "brass", cup_x, yc, TURF_TOP + 0.8, TURF_TOP + 1.6, 13.5)
    f.cyl("cup_dark", "black", cup_x, yc, TURF_TOP + 1.6, TURF_TOP + 2.2, 11.0)
    f.cyl("flag_collar", "brass", cup_x, yc, TURF_TOP + 2.2, TURF_TOP + 6.0, 3.2)
    f.cyl("flag_pole", "steel", cup_x, yc, TURF_TOP + 6.0, TURF_TOP + 165.0, 1.9)
    f.ell("flag_cap", "brass", cup_x, yc, TURF_TOP + 168.0, 3.0, 3.0, 4.0)
    f.boxc("flag_cloth", accent, cup_x + play_dir * 31.0, yc, TURF_TOP + 148.0, 62.0, 2.0, 34.0)
    f.box("flag_hem", accent, cup_x + play_dir * 31.0, yc, TURF_TOP + 131.0, TURF_TOP + 133.0,
          62.0, 2.4)
    # numbered tee sign on the north side, facing back toward the player
    sign_x, sign_y = tee_x, yc + LANE_W / 2.0 + 52.0
    f.cyl("tee_post", "black", sign_x, sign_y, 0.0, 70.0, 3.2)
    f.cyl("tee_post_cap", "brass", sign_x, sign_y, 70.0, 74.0, 4.0)
    f.box("tee_plate", "black", sign_x, sign_y, 74.0, 106.0, 4.0, 48.0)
    if play_dir > 0:
        f.text("tee_num", str(number), sign_x - 4.0, sign_y, 90.0, 17.0, (255, 236, 205), yaw=180.0)
    else:
        f.text("tee_num", str(number), sign_x + 4.0, sign_y, 90.0, 17.0, (255, 236, 205), yaw=0.0)
    # obstacle, cycling every six holes so each course has three of each kind
    kind = (number - 1) % 6
    if kind == 0:
        cave_tunnel(f, rng, x0 + length * 0.55, yc)
        tiki_torch(f, rng_x(x0, length, 0.30), yc + 150.0, 4.0)
        tiki_torch(f, rng_x(x0, length, 0.30), yc - 150.0, 4.0)
    elif kind == 1:
        chicane(f, rng, cx, yc)
        tiki_torch(f, cx, yc + 150.0, 4.0)
        tiki_torch(f, cx, yc - 150.0, 4.0)
    elif kind == 2:
        waterfall(f, rng, cup_x - play_dir * 230.0, yc, occupied)
    elif kind == 3:
        sand_bunker(f, rng, x0 + length * 0.58, yc)
        tiki_torch(f, x0 + length * 0.58, yc + 150.0, 4.0)
    elif kind == 4:
        pond_hazard(f, rng, x0 + length * 0.50, yc, occupied)
    else:
        island_boulder(f, rng, x0 + length * 0.50, yc)
        tiki_torch(f, x0 + length * 0.50, yc + 150.0, 4.0)
        tiki_torch(f, x0 + length * 0.50, yc - 150.0, 4.0)
    bump("holes")


def rng_x(x0, length, frac):
    return x0 + length * frac


# ------------------------------------------------------------------ clubhouse
def clubhouse(f, rng, name, accent):
    """The south-edge clubhouse: stone deck, bar pavilion, pergola terrace with seating."""
    deck_y0, deck_y1 = -2080.0, -1500.0
    deck_cy = (deck_y0 + deck_y1) / 2.0
    # raised stone deck (steps down to the bottom-row path on its north side)
    f.box("deck_body", "concrete", 0.0, deck_cy, -30.0, DECK_TOP - 8.0, 5600.0, 580.0)
    f.box("deck_top", "stone", 0.0, deck_cy, DECK_TOP - 8.0, DECK_TOP, 5600.0, 580.0)
    # dark edge fascia round the deck and a pale nosing on the top, so the slab reads built
    f.box("deck_fascia_n", "black", 0.0, -1501.0, DECK_TOP - 8.0, DECK_TOP, 5600.0, 4.0)
    f.box("deck_fascia_s", "black", 0.0, -2079.0, DECK_TOP - 8.0, DECK_TOP, 5600.0, 4.0)
    for sx in (-2799.0, 2799.0):
        f.box("deck_fascia_e", "black", sx, deck_cy, DECK_TOP - 8.0, DECK_TOP, 4.0, 580.0)
    f.box("deck_nose_n", "stonewhite", 0.0, -1509.0, DECK_TOP, DECK_TOP + 0.6, 5600.0, 18.0)
    f.box("deck_nose_s", "stonewhite", 0.0, -2071.0, DECK_TOP, DECK_TOP + 0.6, 5600.0, 18.0)
    for sx in (-2791.0, 2791.0):
        f.box("deck_nose_e", "stonewhite", sx, deck_cy, DECK_TOP, DECK_TOP + 0.6, 18.0, 580.0)
    for (sy, zt) in ((-1485.0, 12.0), (-1455.0, 6.0)):
        f.box("deck_step", "stone", -1600.0, sy, -6.0, zt, 1500.0, 30.0)
        f.box("deck_step", "stone", 1200.0, sy, -6.0, zt, 1500.0, 30.0)
        f.box("deck_step_nose", "stonewhite", -1600.0, sy + 13.0, zt, zt + 0.6, 1500.0, 4.0)
        f.box("deck_step_nose", "stonewhite", 1200.0, sy + 13.0, zt, zt + 0.6, 1500.0, 4.0)
    # pavilion footprint over the bar (west half of the deck)
    roof_z0, roof_z1 = DECK_TOP + 282.0, DECK_TOP + 304.0
    f.box("pav_back_wall", "white", -1600.0, -2062.0, DECK_TOP, DECK_TOP + 282.0, 2400.0, 24.0)
    f.box("pav_roof", "concrete", -1600.0, -1810.0, roof_z0, roof_z1, 2500.0, 590.0)
    f.box("pav_fascia", "black", -1600.0, -1510.0, roof_z0 - 26.0, roof_z1, 2500.0, 14.0)
    f.box("pav_fascia_s", "black", -1600.0, -2100.0, roof_z0 - 26.0, roof_z1, 2500.0, 14.0)
    for sx in (-2843.0, -357.0):
        f.box("pav_fascia_e", "black", sx, -1810.0, roof_z0 - 26.0, roof_z1, 14.0, 590.0)
    f.box("pav_roof_edge", "stonewhite", -1600.0, -1810.0, roof_z1, roof_z1 + 0.8, 2520.0, 610.0)
    for px in (-2780.0, -2200.0, -1600.0, -1000.0, -420.0):
        f.box("pav_post", "black", px, -1545.0, DECK_TOP, roof_z0, 16.0, 16.0)
        f.box("pav_post_base", "darkmetal", px, -1545.0, DECK_TOP, DECK_TOP + 8.0, 24.0, 24.0)
    # wall battens on the pavilion's inside face
    for i in range(9):
        bx = -2740.0 + i * 220.0
        f.box("pav_batten", "darkmetal", bx, -2049.0, DECK_TOP, DECK_TOP + 282.0, 4.0, 2.0)
    f.box("pav_chair_rail", "darkmetal", -1600.0, -2049.0, DECK_TOP + 96.0, DECK_TOP + 100.0,
          2400.0, 2.0)
    # lit fascia sign facing the course (+y), panel butted to the fascia face
    f.box("pav_sign", "black", -1600.0, -1498.0, DECK_TOP + 238.0, DECK_TOP + 286.0, 1500.0, 10.0)
    f.text("pav_name", name, -1600.0, -1490.0, DECK_TOP + 262.0, 34.0, (255, 236, 205), yaw=90.0)
    # warm glass panels in the back wall's east stretch, visible from the terrace
    for gx in (-760.0, -520.0):
        f.box("pav_glass_glow", "glow_warm", gx, -2049.0, DECK_TOP + 72.0, DECK_TOP + 213.0,
              170.0, 1.0)
        f.box("pav_wall_glass", "glass", gx, -2045.0, DECK_TOP + 70.0, DECK_TOP + 215.0, 180.0, 6.0)
        f.box("pav_wall_glass_top", "black", gx, -2045.0, DECK_TOP + 215.0, DECK_TOP + 223.0,
              192.0, 6.0)
        f.box("pav_wall_glass_sill", "black", gx, -2045.0, DECK_TOP + 62.0, DECK_TOP + 70.0,
              192.0, 6.0)
        for s in (-1.0, 1.0):
            f.box("pav_wall_glass_jamb", "black", gx + s * 93.0, -2045.0, DECK_TOP + 62.0,
                  DECK_TOP + 223.0, 6.0, 6.0)
        f.box("pav_wall_glass_mullion", "black", gx, -2041.5, DECK_TOP + 70.0, DECK_TOP + 215.0,
              4.0, 2.0)
        f.box("pav_wall_glass_transom", "black", gx, -2041.5, DECK_TOP + 145.0, DECK_TOP + 148.0,
              180.0, 2.0)
    # pendant lights hanging from the pavilion roof over the bar
    for px in (-2400.0, -1900.0, -1400.0):
        f.cyl("pendant_rod", "black", px, -1760.0, DECK_TOP + 242.0, roof_z0, 1.8)
        f.ell("pendant_bulb", "bulb_warm", px, -1760.0, DECK_TOP + 236.0, 9.0, 9.0, 12.0)
        f.cyl("pendant_cap", "black", px, -1760.0, DECK_TOP + 246.0, DECK_TOP + 254.0, 10.0)
    # the bar counter, facing north, with stools and a brass rail
    bar_y = -1760.0
    f.box("bar_plinth", "black", -1900.0, bar_y, DECK_TOP, DECK_TOP + 10.0, 1300.0, 84.0)
    f.box("bar_base", "darkmetal", -1900.0, bar_y, DECK_TOP + 10.0, DECK_TOP + 104.0, 1240.0, 70.0)
    for i in range(20):
        f.box("bar_slat", "black", -2470.0 + i * 60.0, -1724.0, DECK_TOP + 12.0,
              DECK_TOP + 92.0, 8.0, 2.0)
    f.box("bar_kick", "black", -1900.0, -1724.0, DECK_TOP + 10.0, DECK_TOP + 12.0, 1240.0, 2.0)
    f.box("bar_top_reveal", "black", -1900.0, bar_y, DECK_TOP + 102.0, DECK_TOP + 104.0,
          1320.0, 90.0)
    f.box("bar_top", "stonewhite", -1900.0, bar_y, DECK_TOP + 104.0, DECK_TOP + 112.0, 1340.0, 96.0)
    f.box("bar_led", "bulb_warm", -1900.0, bar_y + 37.0, DECK_TOP + 94.0, DECK_TOP + 100.0, 1240.0, 4.0)
    for i in range(6):
        sx = -2420.0 + i * 208.0
        f.cyl("bar_stool_seat", "fabric_navy", sx, bar_y + 95.0, DECK_TOP + 62.0,
              DECK_TOP + 72.0, 24.0)
        f.cyl("bar_stool_cushion", "fabric_cream", sx, bar_y + 95.0, DECK_TOP + 72.0,
              DECK_TOP + 76.0, 23.0)
        f.cyl("bar_stool_post", "steel", sx, bar_y + 95.0, DECK_TOP + 4.0, DECK_TOP + 62.0, 3.5)
        f.cyl("bar_stool_foot", "steel", sx, bar_y + 95.0, DECK_TOP, DECK_TOP + 4.0, 16.0)
        f.cyl("bar_stool_ring", "brass", sx, bar_y + 95.0, DECK_TOP + 28.0, DECK_TOP + 32.0, 12.0)
    f.boxc("bar_rail", "brass", -1900.0, bar_y + 52.0, DECK_TOP + 16.0, 1240.0, 4.0, 4.0)
    for i in range(5):
        f.box("bar_rail_bracket", "brass", -2400.0 + i * 250.0, bar_y + 44.0,
              DECK_TOP + 14.0, DECK_TOP + 18.0, 6.0, 18.0)
    # glassware and a tap tower on the counter
    f.box("bar_tray", "darkmetal", -2050.0, bar_y - 12.0, DECK_TOP + 112.0, DECK_TOP + 113.5,
          460.0, 56.0)
    for i in range(6):
        f.cyl("bar_glass", "glass", -2240.0 + i * 72.0, bar_y - 12.0, DECK_TOP + 113.5,
              DECK_TOP + 127.0, 4.2)
    f.cyl("tap_base", "brass", -2150.0, bar_y - 30.0, DECK_TOP + 112.0, DECK_TOP + 120.0, 10.0)
    f.cyl("tap_tower", "steel", -2150.0, bar_y - 30.0, DECK_TOP + 120.0, DECK_TOP + 168.0, 4.0)
    for i in range(3):
        f.box("tap_handle", "black", -2150.0, bar_y - 30.0 + (i - 1) * 16.0,
              DECK_TOP + 158.0, DECK_TOP + 172.0, 6.0, 6.0)
    # back bar against the back wall: a dark panel, mirror, shelves, bottles and warm glow
    f.box("backbar_panel", "darkmetal", -1900.0, -2030.0, DECK_TOP, DECK_TOP + 240.0, 1700.0, 8.0)
    f.box("backbar_mirror", "glass", -1900.0, -2025.0, DECK_TOP + 120.0, DECK_TOP + 210.0,
          1200.0, 2.0)
    f.box("backbar_mirror_frame", "brass", -1900.0, -2023.5, DECK_TOP + 210.0, DECK_TOP + 212.0,
          1210.0, 3.0)
    f.box("backbar_mirror_frame", "brass", -1900.0, -2023.5, DECK_TOP + 118.0, DECK_TOP + 120.0,
          1210.0, 3.0)
    for mx in (-2505.0, -1295.0):
        f.box("backbar_mirror_frame", "brass", mx, -2023.5, DECK_TOP + 118.0, DECK_TOP + 212.0,
              10.0, 3.0)
    for px in (-2520.0, -1280.0):
        f.box("backbar_post", "black", px, -2010.0, DECK_TOP, DECK_TOP + 230.0, 14.0, 14.0)
        f.box("backbar_post_foot", "brass", px, -2010.0, DECK_TOP, DECK_TOP + 8.0, 20.0, 20.0)
    for zi, zz in enumerate((DECK_TOP + 105.0, DECK_TOP + 160.0, DECK_TOP + 215.0)):
        f.box("backbar_shelf", "darkmetal", -1900.0, -2010.0, zz, zz + 6.0, 1250.0, 34.0)
        f.box("backbar_shelf_edge", "brass", -1900.0, -1992.5, zz, zz + 6.5, 1250.0, 1.0)
        for i in range(9):
            bx = -2440.0 + i * 135.0 + (18.0 if zi == 1 else 0.0)
            mk = "bottle" if (i + zi) % 3 else "glass"
            f.cyl("backbar_bottle", mk, bx, -2010.0, zz + 6.0, zz + 31.0, 4.6)
            f.cyl("backbar_neck", mk, bx, -2010.0, zz + 31.0, zz + 38.0, 1.8)
            f.cyl("backbar_cap", "brass", bx, -2010.0, zz + 38.0, zz + 40.0, 2.2)
    f.box("backbar_led", "bulb_warm", -1900.0, -1995.0, DECK_TOP + 196.0, DECK_TOP + 201.0,
          1250.0, 4.0)
    f.light("bar_light", -1900.0, -1780.0, DECK_TOP + 240.0, 55.0, 950.0)
    # putter rack and ball dispenser by the bar's east end
    for px in (-1085.0, -855.0):
        f.box("rack_side", "black", px, -1900.0, DECK_TOP, DECK_TOP + 105.0, 10.0, 60.0)
        f.box("rack_side_foot", "brass", px, -1900.0, DECK_TOP, DECK_TOP + 6.0, 16.0, 66.0)
    f.box("rack_rail", "steel", -970.0, -1900.0, DECK_TOP + 96.0, DECK_TOP + 104.0, 240.0, 8.0)
    for i in range(4):
        px = -1045.0 + i * 50.0
        f.cyl("putter_shaft", "steel", px, -1900.0, DECK_TOP + 4.0, DECK_TOP + 118.0, 1.7)
        f.cyl("putter_grip", "black", px, -1900.0, DECK_TOP + 96.0, DECK_TOP + 122.0, 2.6)
        f.box("putter_head", "black", px, -1900.0, DECK_TOP, DECK_TOP + 7.0, 16.0, 6.0)
    f.box("ball_dispenser", "black", -1150.0, -1960.0, DECK_TOP, DECK_TOP + 170.0, 90.0, 70.0)
    f.box("ball_slot", "glow_warm", -1150.0, -1923.0, DECK_TOP + 95.0, DECK_TOP + 125.0, 60.0, 4.0)
    f.box("ball_chute", "steel", -1150.0, -1920.0, DECK_TOP + 70.0, DECK_TOP + 80.0, 44.0, 10.0)
    f.box("ball_tray", "darkmetal", -1150.0, -1895.0, DECK_TOP, DECK_TOP + 6.0, 120.0, 64.0)
    f.ell("ball_pile", accent, -1150.0, -1895.0, DECK_TOP + 10.0, 22.0, 16.0, 9.0)
    # score lectern on the deck's north edge, facing the course
    lc = f.sub(-1600.0, -1530.0, 0.0, DECK_TOP)
    lc.box("lectern_post", "black", 0.0, 0.0, -2.0, 92.0, 10.0, 10.0)
    lc.cyl("lectern_foot", "darkmetal", 0.0, 0.0, -2.0, 4.0, 18.0)
    # roll tilts the board around x: its north edge drops, so the card faces the course (+y)
    lc.boxc("lectern_top", "darkmetal", 0.0, 4.0, 102.0, 74.0, 52.0, 4.0, roll=-32.0)
    lc.boxc("lectern_card", "foam", 0.0, 6.0, 105.0, 62.0, 42.0, 1.5, roll=-32.0)
    bump("score lecterns")
    # pergola over the east terrace: posts, beams, rafters and slats, seating underneath
    perg_top = DECK_TOP + 290.0
    for px in (-250.0, 900.0, 2050.0):
        for py in (-2030.0, -1550.0):
            f.box("perg_post", "black", px, py, DECK_TOP, perg_top, 16.0, 16.0)
            f.box("perg_post_base", "darkmetal", px, py, DECK_TOP, DECK_TOP + 8.0, 24.0, 24.0)
    for py in (-2030.0, -1550.0):
        f.box("perg_beam", "black", 900.0, py, perg_top, perg_top + 16.0, 2620.0, 16.0)
    for i in range(9):
        px = -150.0 + i * 280.0
        f.box("perg_slat", "concrete", px, -1790.0, perg_top + 16.0, perg_top + 22.0, 60.0, 560.0)
    for px in (-150.0, 350.0, 850.0, 1350.0, 1850.0):
        f.box("perg_rafter", "black", px, -1790.0, perg_top + 22.0, perg_top + 26.0, 10.0, 500.0)
    for px in (-50.0, 550.0, 1150.0, 1750.0):
        f.cyl("perg_lantern_wire", "black", px, -1790.0, perg_top + 12.0, perg_top + 16.0, 1.0)
        f.ell("perg_lantern_glow", "bulb_warm", px, -1790.0, perg_top, 7.0, 7.0, 9.0)
        f.cyl("perg_lantern_cap", "black", px, -1790.0, perg_top + 9.0, perg_top + 12.0, 9.0)
    for px in (-250.0, 900.0, 2050.0):
        for py in (-2030.0, -1550.0):
            for k in range(2):
                f.mesh3("perg_vine", "leaf", px + 10.0 - 20.0 * k, py + 9.0 - 18.0 * k,
                        DECK_TOP + 36.0 + 84.0 * k, 40.0 * k, 0.5, 0.5, 0.5)
    f.box("terrace_rug", "fabric_navy", 500.0, -1790.0, DECK_TOP, DECK_TOP + 2.5, 720.0, 420.0)
    f.box("terrace_rug_border", "fabric_cream", 500.0, -1790.0, DECK_TOP + 2.5, DECK_TOP + 2.9,
          700.0, 400.0)
    sofa(f, 260.0, -1950.0, DECK_TOP + 2.0, 90.0)
    sofa(f, 760.0, -1630.0, DECK_TOP + 2.0, 270.0)
    coffee_table(f, 510.0, -1790.0, DECK_TOP + 2.0)
    dining_table(f, 1450.0, -1900.0, DECK_TOP, "fabric_cream")
    dining_table(f, 1750.0, -1650.0, DECK_TOP, accent)
    parasol(f, 1100.0, -1850.0, DECK_TOP)
    firepit(f, 2350.0, -1790.0, DECK_TOP)
    sofa(f, 2050.0, -1790.0, DECK_TOP, 0.0)
    sofa(f, 2650.0, -1790.0, DECK_TOP, 180.0)
    # string lights under the pergola, post to post
    wx0, wy0 = f.world(-250.0, -2030.0)
    wx1, wy1 = f.world(2050.0, -2030.0)
    festoon(f.b, wx0, wy0, f.oz + perg_top - 10.0, wx1, wy1, f.oz + perg_top - 10.0)
    vx0, vy0 = f.world(-250.0, -1550.0)
    vx1, vy1 = f.world(2050.0, -1550.0)
    festoon(f.b, vx0, vy0, f.oz + perg_top - 10.0, vx1, vy1, f.oz + perg_top - 10.0)
    f.light("deck_light", 900.0, -1790.0, DECK_TOP + 250.0, 45.0, 1100.0, (255, 205, 150))
    # palms in planters flanking the pavilion and the fire pit
    palm_at(f, rng, -2650.0, -1620.0, DECK_TOP, scale=1.05)
    palm_at(f, rng, -220.0, -1650.0, DECK_TOP, scale=1.15)
    palm_at(f, rng, 2450.0, -1995.0, DECK_TOP, scale=0.95)
    bump("clubhouses")


# ------------------------------------------------------------------ one course
def build_course(b, cx, cy, pz, name, variant, rng):
    """The whole course on its pad frame (axis-aligned, centre cx, cy, pad top pz)."""
    f = Frame(b, cx, cy, pz, 0.0)
    accent = ACCENTS[variant % len(ACCENTS)]
    # paved walking paths: along the west and east ends and between the rows, edged in stone
    f.box("path_west", "pave", -2700.0, -50.0, -2.0, 6.0, 200.0, 3300.0)
    f.box("path_east", "pave", 2700.0, -50.0, -2.0, 6.0, 200.0, 3300.0)
    for sx in (-2700.0, 2700.0):
        for s in (-1.0, 1.0):
            f.box("path_edge", "stonewhite", sx + s * 94.0, -50.0, 6.0, 7.0, 12.0, 3300.0)
    for i in range(len(ROWS_Y) - 1):
        py = (ROWS_Y[i] + ROWS_Y[i + 1]) / 2.0
        f.box("path_mid", "pave", 0.0, py, -2.0, 6.0, 5800.0, 170.0)
        for s in (-1.0, 1.0):
            f.box("path_edge", "stonewhite", 0.0, py + s * 79.0, 6.0, 7.0, 5800.0, 12.0)
    # entrance path: from the grass apron to the south gate gap, with steps up to the deck
    f.box("path_gate", "pave", 2200.0, -2250.0, -4.0, 2.0, 560.0, 300.0)
    for s in (-1.0, 1.0):
        f.box("path_gate_edge", "stonewhite", 2200.0 + s * 274.0, -2250.0, 2.0, 3.0, 12.0, 300.0)
    f.box("gate_step", "stone", 2200.0, -2125.0, -6.0, 6.0, 560.0, 30.0)
    f.box("gate_step", "stone", 2200.0, -2095.0, -6.0, 12.0, 560.0, 30.0)
    f.box("gate_step_nose", "stonewhite", 2200.0, -2113.0, 6.0, 6.6, 560.0, 4.0)
    f.box("gate_step_nose", "stonewhite", 2200.0, -2083.0, 12.0, 12.6, 560.0, 4.0)
    # grey gravel planting beds between the rows, curbed in stone (paths sit 2 cm proud)
    for i in range(len(ROWS_Y) - 1):
        by0, by1 = ROWS_Y[i] + LANE_W / 2.0 + 18.0, ROWS_Y[i + 1] - LANE_W / 2.0 - 18.0
        f.box("bed_gravel", "gravel", 0.0, (by0 + by1) / 2.0, -6.0, 4.0, 5800.0, by1 - by0)
        for yy in (by0 + 5.0, by1 - 5.0):
            f.box("bed_curb", "stonewhite", 0.0, yy, 4.0, 8.5, 5200.0, 10.0)
    f.box("bed_gravel_n", "gravel", 0.0, ROWS_Y[-1] + LANE_W / 2.0 + 181.5, -6.0, 4.0,
          5800.0, 327.0)
    f.box("bed_curb_n", "stonewhite", 0.0, ROWS_Y[-1] + LANE_W / 2.0 + 23.0, 4.0, 8.5, 5200.0, 10.0)
    f.box("bed_curb_n2", "stonewhite", 0.0, ROWS_Y[-1] + LANE_W / 2.0 + 340.0, 4.0, 8.5, 5200.0, 10.0)
    f.box("bed_gravel_s", "gravel", 0.0, ROWS_Y[0] - LANE_W / 2.0 - 112.0, -6.0, 4.0,
          5800.0, 188.0)
    f.box("bed_curb_s", "stonewhite", 0.0, ROWS_Y[0] - LANE_W / 2.0 - 211.0, 4.0, 8.5, 5200.0, 10.0)
    f.box("bed_curb_s2", "stonewhite", 0.0, ROWS_Y[0] - LANE_W / 2.0 - 23.0, 4.0, 8.5, 5200.0, 10.0)
    # the 18 holes, serpentine numbering row by row
    occupied = []
    number = 0
    for ri, yc in enumerate(ROWS_Y):
        order = (0, 1, 2) if ri % 2 == 0 else (2, 1, 0)
        play_dir = 1 if ri % 2 == 0 else -1
        for si in order:
            number += 1
            x0, x1 = SEGMENTS_X[si]
            build_hole(f, rng, number, x0, x1, yc, play_dir, accent, occupied)

    def blocked_at(lx, ly, pad=130.0):
        return any(x0 - pad <= lx <= x1 + pad and y0 - pad <= ly <= y1 + pad
                   for (x0, x1, y0, y1) in occupied)

    # palms in the planter islands between segment ends, alternating rows
    for ri, yc in enumerate(ROWS_Y):
        for gx in (-875.0, 875.0):
            if ri % 2 == 0:
                palm_at(f, rng, gx, yc, 0.0, scale=rng.uniform(1.0, 1.3))
            else:
                shrub_at(f, rng, gx, yc, 0.0, scale=0.95)
                flower_dot(f, rng, gx - 70.0, yc + 80.0, 0.0)
                flower_dot(f, rng, gx + 70.0, yc - 80.0, 0.0)
    # bed planting: shrubs, flower dots and benches, kept clear of ponds and waterfalls
    for i in range(len(ROWS_Y) - 1):
        by = (ROWS_Y[i] + ROWS_Y[i + 1]) / 2.0
        for sx in (-2100.0, -1250.0, -350.0, 550.0, 1450.0, 2250.0):
            sy = by + (130.0 if int(sx) % 3 == 0 else -130.0)
            if blocked_at(sx, sy):
                continue
            shrub_at(f, rng, sx, sy, 4.0, scale=rng.uniform(0.7, 1.0))
            if (i + int(abs(sx))) % 2 == 0:
                flower_dot(f, rng, sx + 80.0, sy + 60.0, 4.0)
        bench_x = (-1600.0, 1600.0)[i % 2]
        if not blocked_at(bench_x, by - 125.0):
            bench(f, bench_x, by - 125.0, 4.0, yaw=0.0)
        for bx in (-2400.0, -800.0, 800.0, 2400.0):
            if not blocked_at(bx, by + 125.0):
                bollard(f, bx, by + 125.0, 4.0)
    # corner palms and rock clusters
    for (px, py) in ((-2720.0, 1780.0), (2720.0, 1780.0), (-2720.0, -1380.0), (2720.0, -1380.0)):
        if not blocked_at(px, py):
            palm_at(f, rng, px, py, 0.0, scale=rng.uniform(1.1, 1.4))
    for (px, py) in ((-2400.0, 1850.0), (1500.0, 1900.0), (-900.0, -1420.0)):
        boulder(f, rng, px, py, 0.0, 95.0, 75.0, 60.0)
        boulder(f, rng, px + 130.0, py + 40.0, 0.0, 62.0, 50.0, 42.0)
    # the clubhouse and its gate pylon
    clubhouse(f, rng, name, accent)
    f.box("gate_post", "stone", 1900.0, -2060.0, 0.0, 210.0, 34.0, 34.0)
    f.box("gate_post", "stone", 2500.0, -2060.0, 0.0, 210.0, 34.0, 34.0)
    for px in (1900.0, 2500.0):
        f.box("gate_plinth", "stone", px, -2060.0, DECK_TOP, DECK_TOP + 34.0, 50.0, 50.0)
        f.box("gate_cap", "stonewhite", px, -2060.0, 210.0, 222.0, 42.0, 42.0)
        f.box("gate_lantern_glow", "bulb_warm", px, -2060.0, 146.0, 174.0, 38.0, 38.0)
        f.box("gate_lantern_cap", "black", px, -2060.0, 174.0, 180.0, 44.0, 44.0)
        f.box("gate_lantern_base", "black", px, -2060.0, 140.0, 146.0, 44.0, 44.0)
    f.box("gate_beam", "black", 2200.0, -2060.0, 210.0, 232.0, 640.0, 16.0)
    f.box("gate_sign", "black", 2200.0, -2068.0, 232.0, 282.0, 560.0, 10.0)
    f.box("gate_sign_trim", "brass", 2200.0, -2068.0, 282.0, 285.0, 562.0, 11.0)
    f.text("gate_name", name, 2200.0, -2076.0, 257.0, 26.0, (255, 236, 205), yaw=270.0)
    f.boxc("gate_lamp", "bulb_warm", 2200.0, -2060.0, 203.0, 30.0, 12.0, 14.0)
    f.box("gate_mat", "fabric_navy", 2200.0, -2040.0, DECK_TOP, DECK_TOP + 0.8, 420.0, 80.0)
    bump("entrance gates", 1)
    f.light("gate_light", 2200.0, -2060.0, 240.0, 35.0, 750.0)
    return f


def pad(b, cx, cy, gz, foot, hw, hd):
    """The course ground: grass apron, pad body, kerb ring with a south entrance gap.
    Returns the pad top the course stands on."""
    y0 = cy - hd
    gx, gd = hw + 300.0, hd + 300.0                      # grass apron past the kerb
    b.box("grass_soil", "soil", cx, cy, foot, gz + 5.0, 2 * gx, 2 * gd)
    b.box("grass_top", "grass", cx, cy, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    b.box("pad_body", "soil", cx, cy, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a grass skin over the pad body (its top is pz; distinct from the apron top below it)
    b.box("pad_grass", "grass", cx, cy, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    pz = gz + 14.0
    # kerbs sit on the pad edge; the south kerb leaves the entrance gap (x +1900..+2500 local)
    for (lx, ly, sx, sy) in ((0.0, hd - 15.0, 2 * hw, 30.0),
                             (-hw + 15.0, 0.0, 30.0, 2 * hd),
                             (hw - 15.0, 0.0, 30.0, 2 * hd)):
        b.box("kerb", "kerb", cx + lx, cy + ly, foot, pz + 25.0, sx, sy)
    b.box("kerb_s_w", "kerb", cx + (-hw + 1900.0) / 2.0, y0 + 15.0, foot, pz + 25.0,
          1900.0 + hw, 30.0)
    b.box("kerb_s_e", "kerb", cx + (2500.0 + hw) / 2.0, y0 + 15.0, foot, pz + 25.0,
          hw - 2500.0, 30.0)
    return pz


def try_block(b, clear, block, district, name, variant, rng):
    """Try the block's centre as a course site. Returns the course centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 300.0, hd + 300.0
    if (cx - gx < x0 + 500.0 or cx + gx > x1 - 500.0
            or cy - gd < y0 + 500.0 or cy + gd > y1 - 500.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0,
                          what=f"mini golf {block} ({district})"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        build_course(local, cx, cy, pz, name, variant, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"course FAILED on {block} ({district}), nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 900.0)
    b.merge(local)
    log(f"built {name} on {block} ({district}) at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = []                  # (district, block, cx, cy)

    for district in DISTRICT_ORDER:
        if len(built) >= MAX_COURSES:
            break
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed_here = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed("pmgx-" + block))
            name = COURSE_NAMES[len(built) % len(COURSE_NAMES)]
            at = try_block(batch, clear, block, district, name, len(built), rng)
            if at is not None:
                built.append((district, block, at[0], at[1]))
                placed_here = True
                break
        if not placed_here:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a course")
        else:
            log(f"{district}: course placed ({len(built)}/{MAX_COURSES})")

    batch.flush()
    log(f"courses built: {len(built)}/{MAX_COURSES} " +
        (", ".join(f"{COURSE_NAMES[i % len(COURSE_NAMES)]} ({d} {blk})"
                   for i, (d, blk, _, _) in enumerate(built)) or "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")
    if len(built) < 2:
        log(f"ERROR: only {len(built)} course(s) built; job 384 asks for two or three "
            "(every district was tried; see the skip lines above)")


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
