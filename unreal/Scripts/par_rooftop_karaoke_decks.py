"""par_rooftop_karaoke_decks: Rooftop karaoke decks on club roofs (job 914 of the office swarm).

SWARM.md job table, row 914, word for word:
"| 914 | `par_rooftop_karaoke_decks` | Rooftop karaoke decks: a small stage with screens, sofas, a bar and
string lights on a club roof | `prkdx_` | `City/Paradise/RooftopKaraoke` |  | open |"

Governing text (SWARM.md, "Passes on 835-876 and paradise layer 10 (881-917, Dec 13)"), word for word:
"898-917 are add-only hangouts for every family, with the same rules as 739-758: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces. The rideable ones (901 alpine slide, 904 pool bars sunken, 905 trampoline parks,
913 waterpark tower) must be usable by the user. Anything in the bay stays clear of every boat lane. Every
RULES.md pass holds. No final pass."
This job is not rideable and builds nothing in the bay.

The club roofs this job dresses are found the way par_rooftop_dj_decks.py (job 635) handled the same words:
the Strip's hotel roofs (osoux_/stix_ slabs over the S4/S5 blocks either side of the boulevard, south
district) and the Neon District's tower roofs (bxet_/neix_ slabs on the east pad blocks SW/SE/NW, never
the NE globe block). Later rooftop jobs (par_rooftop_dance_floors.py, job 874) followed the same reading
and left only roofs job 635 did not take; this job does the same again, at a smaller, karaoke-first scale.

What it builds (label prefix prkdx_, folder City/Paradise/RooftopKaraoke; existing materials and engine
shapes only, no new assets, nothing hidden, nothing removed except its own prefix):
- Up to four rooftop karaoke decks, two on Strip hotel roofs and two on Neon tower roofs. Roofs are found
  at run time with a lattice trace over the club-district blocks: flat points at least 14 m over the street
  (Strip, datum traced per block) or lot (Neon, from bayx_east_blocks.json) on a host building actor, 6 of
  8 neighbours level within 60 cm on the same actor, tallest first. A deck spot (21x15 m down to 18x13 m,
  yaw 0 then 90) is then validated at the candidate centre: a dense trace grid over the whole deck plus a
  2 m ring outside it must land on the same host roof actor at the one height (parapets, penthouses, plant
  and slab edges reject the spot); city_clear.Clearance must be clear over the footprint with a 4 m margin
  (keep clear of stairs, hatches and rooftop plant); and no earlier dressed-roof piece (hangout, amenity,
  night-light and paradise rooftop prefixes, job 635's pdjx_ clubs and job 874's prdfx_ dance floors
  included) may sit within 4 m of it. Deck centres stay at least 80 m apart. Everything not validated is
  skipped and logged; a deck that fails mid-build is kept whole or not at all. Both areas sit far from
  Ryan's tower (protected in city_clear anyway) and outside the River Walk ground.
- Each deck, on a jointed stone paver deck with a granite border on a screed (tops offset so nothing is
  coplanar), glass balustrade round the edge (gate gap in the south rail beside the stage steps, warm cap
  lights at the gate posts, a small SING TONIGHT board just inside the gate): a small stage at the west end
  (charcoal skirt, stone top slab with a neon nosing, a centre step) carrying a big lyric screen behind
  the singer (black frame on post feet, dark face with the song title, a YOUR TURN TONIGHT cue and a
  lyric line in lit letters, a neon progress strip and tick blocks, a brass cap), two smaller lyric
  screens on tripod stands at the stage's front corners angled in toward the seats, two microphone stands
  with boom arms and mic heads, a foldback monitor speaker facing the singer, and two PA speaker stacks
  flanking the big screen; two sofas facing the stage across a rug (split seat and back cushions, pillows,
  a folded throw on one arm each, coffee tables with a glass, a bottle and a brass dish) and two armchairs
  flanking them, all facing the singer, with a song-request kiosk beside the gate path; a long bar across the east end behind the seats (stone pad,
  counter with stools, a brass footrail and taps facing the stage, glasses and bottles on the top, a menu
  board standing on the counter, a back bar with lit shelves of bottles against a warm glow panel, a
  canopy on posts with pendants and a lit fascia carrying the deck's invented name facing the seats);
  four corner planters with real shrub plants; four festoon poles with sagging string-light wires round
  the seats and warm bulbs; two low warm point lights per deck (no shadows, capped at eight). Invented
  song titles and venue names only, no people, no real brands, no browns.

Run in the live editor (PC session only, after jobs 36 out_south, 81 strip_infill, 43 bayx_east_towers,
635 par_rooftop_dj_decks and 874 par_rooftop_dance_floors have run):
    py "Scripts/par_rooftop_karaoke_decks.py"
Log: par_rooftop_karaoke_decks.txt next to this script. Safe to re-run.
Model: Muse Ember 1.1 Free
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

P = "prkdx_"
FOLDER = "City/Paradise/RooftopKaraoke"

PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
SH = "/Game/City/Shops/"
# Existing materials only, first choice first. Every path below was checked under unreal/Content/ on this branch.
MATS = {
    "pave": [PLZ + "M_PLZ_Stone"],
    "border": [RB + "M_RB_PathGranite"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "charcoal": [PLZ + "M_PLZ_StoneDark"],
    "black": [SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "warm": [SH + "M_SHOP_WarmGlass"],
    "amber": [SF + "M_SF_Amber"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "screenface": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [SF + "M_SF_PlasterNavy"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", SH + "M_SHOP_Soil"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "glow_cool": [SG + "M_SGN_GlowCool"],
}
MESHES = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

VENUES = ["ECHO ROOF KARAOKE", "MIDNIGHT MIC CLUB", "SKYLINE SING-ALONG", "VELVET VOCAL DECK"]
SONGS = ["NEON HEARTBEAT", "MIDNIGHT DRIVE", "ECHO HIGH TONIGHT", "PALM SKY SERENADE"]
CUES = ["WE SING UNDER CITY LIGHTS", "HOLD THAT HIGH NOTE", "TURN THE SKY UP", "ONE MORE CHORUS"]
LYRICS = [("SING IT LOUD", "YOUR TURN NOW"), ("HOLD THE NOTE", "SING IT BACK"),
          ("LIGHTS UP HIGH", "ALL TOGETHER"), ("ENCORE AGAIN", "TAKE THE MIC")]
NEONS = ["neon_pink", "neon_cyan", "neon_amber", "glow_cool"]

SIZES = [(2100.0, 1500.0), (1950.0, 1400.0), (1800.0, 1300.0)]   # deck (w along stage axis, d across)
STEP = 1000.0              # candidate lattice (10 m) over the club-district blocks
ROOF_MIN_UP = 1400.0       # roof at least 14 m over the street/lot datum (par_rooftop_dj_decks rule)
FLAT_TOL = 60.0            # flat-test and support-grid height tolerance (cm)
FLAT_R = 320.0             # neighbour sampling radius for the flat test
FLAT_NEED = 6              # of the 8 neighbours
MARGIN = 400.0             # keep 4 m clear of roof plant, parapets, cores and hatches
CHECK_H = 620.0            # clearance height over the roof (biggest piece: screen cap at roof + ~580)
MIN_SEP = 8000.0           # deck centres at least 80 m apart
MAX_DECKS = 4
MAX_PER_AREA = 2
MAX_LIGHTS = 8             # two per deck
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

STRIP_PREFIXES = ("osoux_", "stix_")     # out_south hotels/clubs and strip_infill on the Strip
NEON_PREFIXES = ("bxet_", "neix_")       # bayx_east_towers and neon_infill on the east pad
# Roof pieces from earlier hangout/amenity/night/paradise jobs (jobs 635 and 874 first: this job fills the
# club roofs they did not take). A karaoke deck never lands within 4 m of one.
DRESSED_PREFIXES = (
    "pdjx_", "prdfx_", "pdvx_", "pjrfx_", "prcx_", "prgx_", "prkx_", "prwbx_", "prtx_", "prtkx_", "prhdx_",
    "pprcx_", "prtnx_", "prmgx_", "prcpx_", "prbqx_", "prghx_", "prhtx_", "pyogx_", "prlwx_", "psrex_",
    "pctbx_", "pgrbx_", "pnscx_", "pebrx_", "pbgx_", "pisx_", "pskx_", "hrtx_", "hstx_", "hnex_", "hr3rx_",
    "hupx_", "hfsx_", "amupx_", "amnwx_", "amfsx_", "amdtx_", "nl334x_", "nl337x_", "nr3lx_", "rtopx_",
)

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
_IGN = []

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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
    for need in (CUBE, CYL, SPHERE):
        if unreal.load_asset(need) is None:
            raise RuntimeError(f"required engine mesh missing: {need}")
    if not eal.does_asset_exist(TEXT_MAT) or unreal.load_asset(TEXT_MAT) is None:
        raise RuntimeError(f"required text material missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials loaded, none created")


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
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prkdx_ actor to clean up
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
    return a


NO_SHADOW = ("glass", "roofglass", "warm", "bulb", "amber", "bottle", "screenface", "neon", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key, no_shadow); flush() makes one ISM actor per queue.
    A deck builds into its own Batch, merged only when the whole deck succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, no_shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, no_shadow), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, zc, its axis along local z before the turn."""
        if min(r, length) < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  any(w in (mk or "") for w in NO_SHADOW))

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None, xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale), False)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (label, mesh, mk, no_shadow), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, not no_shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception:  # noqa: BLE001
        pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx along the deck, ly across) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx along the deck (stage at -lx, bar at +lx), ly across, z absolute world heights.
    box()/cyl() take bottom/top heights; ell() and text()/light() take a centre height."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, z, self.yaw + yaw, scale)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


def world_bbox(cx, cy, yaw, w, d):
    """(x0, x1, y0, y1) of a w x d footprint centred at cx, cy and turned by yaw."""
    r = math.radians(yaw)
    ex = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    ey = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


# ------------------------------------------------------------------ roof finding (par_rooftop_dj_decks' method)
def roof_at(clear, x, y):
    """(top z, actor label) under x, y, looking past HLOD stand-ins and hidden actors from the sky."""
    ignore = list(_IGN)
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                    unreal.Vector(x, y, -20000.0),
                                                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                    True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        if "HLOD" in label or "HLOD" in actor.get_class().get_name():
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)   # a hidden old building: look through it, never stand on it
            continue
        return t[5].z, label
    return None, ""


def _frange(a, b, s):
    out = []
    v = a
    while v <= b:
        out.append(v)
        v += s
    return out


def scan_rect(clear, x0, x1, y0, y1, prefixes, datum, what):
    """Flat host-roof points over one rect: a 10 m lattice, points at least ROOF_MIN_UP over datum
    whose 8 neighbours at FLAT_R are level within FLAT_TOL on the same actor. Returns [(z, x, y, host)]."""
    cands = []
    for gx in _frange(x0, x1, STEP):
        for gy in _frange(y0, y1, STEP):
            z, who = roof_at(clear, gx, gy)
            if z is None or z < datum + ROOF_MIN_UP or not who.startswith(prefixes):
                continue
            good = 0
            for k in range(8):
                a = math.radians(k * 45.0)
                zn, wn = roof_at(clear, gx + FLAT_R * math.cos(a), gy + FLAT_R * math.sin(a))
                if zn is not None and abs(zn - z) <= FLAT_TOL and wn == who:
                    good += 1
            if good >= FLAT_NEED:
                cands.append((z, gx, gy, who))
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"{what}: {len(cands)} flat roof points at least {ROOF_MIN_UP:.0f} cm over datum")
    return cands


def datum_of(clear, block):
    """Street datum for one Strip block: the lower-quartile traced ground inside it (streets sit lowest)."""
    x0, x1, y0, y1 = OP.block(block)
    zs = []
    for gx in _frange(x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, STEP * 2):
        for gy in _frange(y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP, STEP * 2):
            z = clear.ground(gx, gy)
            if z is not None and z > -6000.0:
                zs.append(z)
    if not zs:
        return None
    zs.sort()
    return zs[len(zs) // 4]


def dressed_boxes(clear):
    """[(box, label)] for every piece of an earlier dressed-roof job, per instance for instanced
    meshes (the way city_clear._scan does it: one whole-component bound of an ISM actor whose
    instances span a district would falsely block every roof in it)."""
    out = []
    for a in clear.eas.get_all_level_actors():
        label = a.get_actor_label()
        if not label or label.startswith(P) or not label.startswith(DRESSED_PREFIXES):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                sm = c.static_mesh
                if sm is None:
                    continue
                bb = sm.get_bounding_box()
                lo, hi = bb.min, bb.max
                corners = [unreal.Vector(x, y, z) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    pts = [t.transform_location(p) for p in corners]
                    out.append(((min(p.x for p in pts), max(p.x for p in pts),
                                 min(p.y for p in pts), max(p.y for p in pts),
                                 min(p.z for p in pts), max(p.z for p in pts)), label))
            else:
                o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
                out.append(((o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z), label))
    return out


def dressed_near(dressed, x0, x1, y0, y1, z0, z1):
    """Label of an already-dressed roof piece overlapping the box grown by MARGIN, or None."""
    q = (x0 - MARGIN, x1 + MARGIN, y0 - MARGIN, y1 + MARGIN, z0, z1)
    for (b, label) in dressed:
        if CC._boxes_overlap(q, b):
            return label
    return None


def support_ok(clear, cx, cy, yaw, w, d, z, host):
    """Dense trace grid over a w x d deck plus a 2 m ring outside it: every sample must land on the
    same host roof actor at the one height, so parapet tops, plant bases and slab edges also reject.
    Ring samples first (a spot near a slab edge fails there, fast), then the interior grid."""
    hw, hd = w / 2.0, d / 2.0
    ap = 200.0
    pts = []
    for i in range(9):
        t = i / 8.0
        pts.append((-hw - ap + (w + 2 * ap) * t, -hd - ap))
        pts.append((-hw - ap + (w + 2 * ap) * t, hd + ap))
        pts.append((-hw - ap, -hd - ap + (d + 2 * ap) * t))
        pts.append((hw + ap, -hd - ap + (d + 2 * ap) * t))
    nx = max(2, int(round(w / 200.0)))
    ny = max(2, int(round(d / 200.0)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            pts.append((-hw + w * i / nx, -hd + d * j / ny))
    for (lx, ly) in pts:
        wx, wy = rel(cx, cy, yaw, lx, ly)
        zn, wn = roof_at(clear, wx, wy)
        if zn is None or abs(zn - z) > FLAT_TOL or wn != host:
            return False
    return True


def pick_spots(clear, dressed, cands, want, centres):
    """Centre-out validation of roof candidates into deck spots: [(z, x, y, yaw, w, d, host)].
    Tallest candidates first; sizes largest first; yaw 0 then 90 (axis-aligned roofs)."""
    picks = []
    for (z, x, y, who) in cands:
        if len(picks) >= want:
            break
        if any(math.hypot(x - px, y - py) < MIN_SEP for (px, py) in centres):
            continue
        if any(math.hypot(x - p[1], y - p[2]) < MIN_SEP for p in picks):
            continue
        done = False
        for (w, d) in SIZES:
            if done:
                break
            for yaw in (0.0, 90.0):
                if not support_ok(clear, x, y, yaw, w, d, z, who):
                    continue
                bx0, bx1, by0, by1 = world_bbox(x, y, yaw, w, d)
                if not clear.is_clear(bx0, bx1, by0, by1, z + 2.0, z + CHECK_H, MARGIN,
                                      what=f"karaoke deck at ({x:.0f},{y:.0f},{z:.0f})"):
                    continue
                bad = dressed_near(dressed, bx0, bx1, by0, by1, z, z + CHECK_H)
                if bad is not None:
                    log(f"skip deck at ({x:.0f},{y:.0f}) on {who}: roof already dressed by {bad}")
                    continue
                picks.append((z, x, y, yaw, w, d, who))
                done = True
                break
    return picks


# ------------------------------------------------------------------ small builders
def _rail_run(f, tag, p0, p1, deck, posts_done):
    """One straight balustrade run: posts (deduped at corners), shoe, glass pane and steel top rail
    per bay. Built in the deck frame (lx, ly), so runs are axis-aligned in local space."""
    ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if ln < 1.0:
        return
    n = max(1, int(round(ln / 180.0)))
    pts = [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
    for (x, y) in pts:
        key = (round(x), round(y))
        if key not in posts_done:
            f.box(f"{tag}_post", "darkmetal", x, y, deck, deck + 106.0, 6.0, 6.0)
            posts_done.add(key)
    for a, b in zip(pts[:-1], pts[1:]):
        if abs(b[0] - a[0]) > abs(b[1] - a[1]):      # run along lx
            x0, x1 = min(a[0], b[0]) + 4, max(a[0], b[0]) - 4
            if x1 - x0 < 4:
                continue
            f.box(f"{tag}_shoe", "darkmetal", (x0 + x1) / 2.0, a[1], deck, deck + 13.0, x1 - x0, 8.0)
            f.box(f"{tag}_glass", "roofglass", (x0 + x1) / 2.0, a[1], deck + 13.0, deck + 106.0, x1 - x0, 1.4)
            f.box(f"{tag}_top", "steel", (x0 + x1) / 2.0, a[1], deck + 106.0, deck + 113.0, x1 - x0, 9.0)
        else:                                        # run along ly
            y0, y1 = min(a[1], b[1]) + 4, max(a[1], b[1]) - 4
            if y1 - y0 < 4:
                continue
            f.box(f"{tag}_shoe", "darkmetal", a[0], (y0 + y1) / 2.0, deck, deck + 13.0, 8.0, y1 - y0)
            f.box(f"{tag}_glass", "roofglass", a[0], (y0 + y1) / 2.0, deck + 13.0, deck + 106.0, 1.4, y1 - y0)
            f.box(f"{tag}_top", "steel", a[0], (y0 + y1) / 2.0, deck + 106.0, deck + 113.0, 9.0, y1 - y0)


def glass_rail(f, tag, hw, hd, deck):
    """Glass balustrade inset 60 cm from the deck edge, on the paver tops. The south rail has a
    150 cm gate gap centred at lx -250 (over the open floor beside the stage steps, clear of the
    bar and the seats) with a gate post and warm cap light each side; a small SING TONIGHT board
    stands just inside the gate facing into the deck."""
    ix, iy = hw - 60.0, hd - 60.0
    gx, gw = -250.0, 75.0
    done = {(round(gx - gw), round(-iy)), (round(gx + gw), round(-iy))}   # gate posts replace the rail posts
    _rail_run(f, tag, (-ix, iy), (ix, iy), deck, done)                    # north rail
    _rail_run(f, tag, (-ix, -iy), (-ix, iy), deck, done)                  # west rail (behind the stage)
    _rail_run(f, tag, (ix, -iy), (ix, iy), deck, done)                    # east rail (behind the bar)
    _rail_run(f, tag, (-ix, -iy), (gx - gw, -iy), deck, done)             # south rail, west of the gate
    _rail_run(f, tag, (gx + gw, -iy), (ix, -iy), deck, done)              # south rail, east of the gate
    for s in (-1.0, 1.0):
        f.box(f"{tag}_gatepost", "darkmetal", gx + s * gw, -iy, deck, deck + 118.0, 12.0, 12.0)
        f.box(f"{tag}_gatecap", "bulb", gx + s * gw, -iy, deck + 118.0, deck + 128.0, 14.0, 14.0)
    sx, sy = 120.0, -hd + 110.0
    for dx in (-120.0, 120.0):
        f.box(f"{tag}_gatesign_leg", "darkmetal", sx + dx, sy - 9.0, deck, deck + 66.0, 10.0, 10.0)
    f.box(f"{tag}_gatesign", "black", sx, sy, deck + 18.0, deck + 66.0, 340.0, 8.0)
    f.text(f"{tag}_gatesign_t", "SING TONIGHT", sx, sy + 16.0, deck + 42.0, 17.0, (255, 236, 205), yaw=90.0)
    bump("rails")


def planter(f, tag, lx, ly, deck, rng):
    """A corner stone planter: pot, coping strips round the rim (butted at the corners), recessed
    soil, and one real shrub plant from the level's shrub mesh."""
    f.box(f"{tag}_pot", "planter", lx, ly, deck, deck + 52.0, 120.0, 120.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_cope_n", "pave", lx, ly + s * 57.0, deck + 52.0, deck + 58.0, 132.0, 12.0)
        f.box(f"{tag}_cope_e", "pave", lx + s * 57.0, ly, deck + 52.0, deck + 58.0, 12.0, 102.0)
    f.box(f"{tag}_soil", "soil", lx, ly, deck + 48.0, deck + 55.0, 96.0, 96.0)
    f.mesh(f"{tag}_shrub", "shrub", lx, ly, deck + 55.0, rng.uniform(0.0, 360.0), rng.uniform(0.65, 0.8))
    bump("corner planters")


def festoon(b, x0, y0, z0, x1, y1, z1, sag=55.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height), in world coordinates."""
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
        b.ell("fest_bulb", "bulb" if i % 3 else "amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def sofa_facing_stage(f, tag, lx, ly, base_z, width, kind):
    """A sofa (or armchair when width is small) facing the stage at -lx: feet, charcoal base and arms,
    a tall backrest on the +lx (rear) edge, split cream seat and back cushions with seams between them,
    two pillows against the back cushions, and a folded throw over the north arm. Stands on base_z."""
    sf = f.sub(lx, ly, 0.0)
    inner = width - 28.0
    for dx in (-32.0, 32.0):
        for dy in (-(width / 2.0 - 18.0), width / 2.0 - 18.0):
            sf.cyl(f"{tag}_foot", "darkmetal", dx, dy, base_z, base_z + 8.0, 3.5)
    sf.box(f"{tag}_base", "charcoal", 0.0, 0.0, base_z + 8.0, base_z + 40.0, 88.0, width)
    for s in (-1.0, 1.0):
        sf.box(f"{tag}_arm", "charcoal", 0.0, s * (width / 2.0 - 7.0), base_z + 8.0, base_z + 64.0, 88.0, 14.0)
    sf.box(f"{tag}_back", "charcoal", 36.0, 0.0, base_z + 40.0, base_z + 94.0, 16.0, inner)
    n = 2 if width > 180.0 else 1
    cw = (inner - (n - 1) * 4.0) / n
    for i in range(n):
        cy = -inner / 2.0 + cw / 2.0 + i * (cw + 4.0)
        sf.box(f"{tag}_seat", "cream", -14.0, cy, base_z + 40.0, base_z + 58.0, 62.0, cw)
        sf.box(f"{tag}_backcush", "cream", 21.0, cy, base_z + 58.0, base_z + 90.0, 14.0, cw - 8.0)
        sf.box(f"{tag}_pillow", "navy" if i % 2 == 0 else "teal", 6.0, cy, base_z + 58.0, base_z + 82.0, 12.0, 44.0)
    sf.box(f"{tag}_throw", "teal", 0.0, width / 2.0 - 7.0, base_z + 64.0, base_z + 68.0, 70.0, 16.0)
    bump(kind)


def coffee_table(f, tag, lx, ly, base_z):
    """A coffee table between a sofa and the stage: stone top on a dark apron and four legs, with a
    drinking glass, a bottle and a small brass dish standing on the top (bottoms butt the top surface)."""
    f.box(f"{tag}_top", "white", lx, ly, base_z + 36.0, base_z + 42.0, 64.0, 170.0)
    f.box(f"{tag}_apron", "darkmetal", lx, ly, base_z + 28.0, base_z + 36.0, 50.0, 150.0)
    for dx in (-24.0, 24.0):
        for dy in (-70.0, 70.0):
            f.box(f"{tag}_leg", "black", lx + dx, ly + dy, base_z, base_z + 36.0, 6.0, 6.0)
    f.cyl(f"{tag}_glass", "glass", lx - 10.0, ly - 40.0, base_z + 42.0, base_z + 54.0, 6.0)
    f.cyl(f"{tag}_bottle", "bottle", lx + 12.0, ly + 35.0, base_z + 42.0, base_z + 68.0, 4.6)
    f.cyl(f"{tag}_bneck", "bottle", lx + 12.0, ly + 35.0, base_z + 68.0, base_z + 76.0, 1.6)
    f.cyl(f"{tag}_dish", "brass", lx + 5.0, ly - 5.0, base_z + 42.0, base_z + 47.0, 11.0)
    bump("coffee tables")


# ------------------------------------------------------------------ stage, screens and bar
def stage_and_screens(f, tag, hw, deck, song, cue, lyric_a, lyric_b, neon):
    """The karaoke stage at the west end: skirt and stone top slab with a neon nosing and a centre
    step, the big lyric screen behind the singer, two tripod side screens angled in at the seats,
    microphone stands, a foldback monitor and two PA stacks on the stage top."""
    top = deck + 22.0
    scx = -hw + 256.0                       # stage centre lx; top slab spans scx-186 .. scx+186, its west
    # face 10 cm east of the west rail posts (rail at -hw+60) so nothing embeds in the rail
    f.box(f"{tag}_stage_skirt", "charcoal", scx, 0.0, deck, deck + 16.0, 360.0, 840.0)
    f.box(f"{tag}_stage_top", "concrete", scx, 0.0, deck + 16.0, top, 372.0, 848.0)
    f.box(f"{tag}_stage_nose", neon, scx + 187.0, 0.0, deck + 16.0, deck + 20.0, 2.0, 848.0)
    for sy in (-1.0, 1.0):                  # steel corner angles on the front corners, proud of both faces
        f.box(f"{tag}_stage_corner", "steel", scx + 184.0, sy * 422.0, deck, top, 10.0, 10.0)
    se = scx + 186.0                        # stage front (east) face of the top slab
    f.box(f"{tag}_step", "concrete", se + 35.0, 0.0, deck, deck + 11.0, 70.0, 340.0)
    f.box(f"{tag}_step_nose", neon, se + 71.0, 0.0, deck + 7.0, deck + 11.0, 2.0, 340.0)

    # big lyric screen behind the singer: post feet on the stage top, panel butted to the posts
    sx = -hw + 141.0
    for s in (-1.0, 1.0):
        f.box(f"{tag}_scr_foot", "darkmetal", sx + 15.0, s * 330.0, top, top + 10.0, 140.0, 26.0)
        f.box(f"{tag}_scr_post", "black", sx - 15.0, s * 330.0, top + 10.0, deck + 560.0, 16.0, 16.0)
    f.box(f"{tag}_scr_frame", "black", sx, 0.0, deck + 205.0, deck + 560.0, 14.0, 760.0)
    f.box(f"{tag}_scr_face", "screenface", sx + 9.0, 0.0, deck + 225.0, deck + 540.0, 4.0, 700.0)
    f.box(f"{tag}_scr_cap", "brass", sx, 0.0, deck + 560.0, deck + 570.0, 20.0, 776.0)
    f.box(f"{tag}_scr_prog", neon, sx + 13.0, 0.0, deck + 225.0, deck + 235.0, 4.0, 700.0)
    for i in range(5):
        f.box(f"{tag}_scr_tick", "bulb", sx + 13.0, -240.0 + i * 120.0, deck + 242.0, deck + 250.0, 4.0, 70.0)
    f.text(f"{tag}_scr_song", song, sx + 24.0, 0.0, deck + 448.0, 34.0, (255, 248, 235), yaw=0.0)
    f.text(f"{tag}_scr_cue2", cue, sx + 24.0, 0.0, deck + 392.0, 22.0, (255, 214, 160), yaw=0.0)
    f.text(f"{tag}_scr_turn", "YOUR TURN TONIGHT", sx + 24.0, 0.0, deck + 332.0, 24.0, (255, 248, 235), yaw=0.0)
    f.text(f"{tag}_scr_lyric", "SING THE CHORUS", sx + 24.0, 0.0, deck + 286.0, 20.0, (255, 214, 160), yaw=0.0)
    f.light(f"{tag}_stage_light", -hw + 500.0, 0.0, deck + 300.0, 50.0, 1100.0)

    # two PA stacks on the stage top flanking the big screen, cones facing the seats (+lx)
    for s in (-1.0, 1.0):
        pkx, pky = -hw + 236.0, s * 350.0
        f.box(f"{tag}_pa_cab", "black", pkx, pky, top, top + 190.0, 90.0, 110.0)
        f.box(f"{tag}_pa_cap", "darkmetal", pkx, pky, top + 190.0, top + 198.0, 96.0, 116.0)
        for dz in (65.0, 130.0):
            f.ell(f"{tag}_pa_cone", "charcoal", pkx + 48.0, pky, top + dz, 6.0, 30.0, 30.0)
            f.ell(f"{tag}_pa_dust", "black", pkx + 56.0, pky, top + dz, 3.0, 12.0, 12.0)
        f.box(f"{tag}_pa_strip", "bulb", pkx + 47.0, pky, top + 170.0, top + 178.0, 4.0, 100.0)

    # two lyric side screens on tripod stands at the stage front corners, angled in at the seats
    for s, lyric in ((-1.0, lyric_b), (1.0, lyric_a)):
        sf = f.sub(-hw + 381.0, s * 280.0, -15.0 * s)
        for ang in (90.0, 210.0, 330.0):
            dx = 26.0 * math.cos(math.radians(ang))
            dy = 26.0 * math.sin(math.radians(ang))
            sf.box(f"{tag}_side_foot", "darkmetal", dx, dy, top, top + 6.0, 64.0, 6.0, yaw=ang)
        sf.cyl(f"{tag}_side_post", "steel", 0.0, 0.0, top + 6.0, deck + 175.0, 3.0)
        sf.box(f"{tag}_side_back", "black", 0.0, 0.0, deck + 175.0, deck + 375.0, 12.0, 280.0)
        sf.box(f"{tag}_side_face", "screenface", 8.0, 0.0, deck + 195.0, deck + 355.0, 4.0, 256.0)
        sf.box(f"{tag}_side_strip", neon, 12.0, 0.0, deck + 195.0, deck + 203.0, 4.0, 256.0)
        sf.text(f"{tag}_side_lyric", lyric, 22.0, 0.0, deck + 278.0, 17.0, (255, 248, 235), yaw=0.0)

    # microphone stands in front of the singers, booms reaching east over the stage front
    for s in (-1.0, 1.0):
        mlx, mly = -hw + 336.0, s * 90.0
        f.cyl(f"{tag}_mic_base", "black", mlx, mly, top, top + 5.0, 15.0)
        f.cyl(f"{tag}_mic_post", "steel", mlx, mly, top + 5.0, top + 150.0, 1.8)
        f.box(f"{tag}_mic_boom", "darkmetal", mlx + 28.0, mly, top + 144.0, top + 148.0, 62.0, 3.0)
        f.cyl(f"{tag}_mic_body", "black", mlx + 58.0, mly, top + 126.0, top + 145.0, 2.5)
        f.ell(f"{tag}_mic_head", "charcoal", mlx + 58.0, mly, top + 149.0, 7.0, 5.0, 5.0)

    # foldback monitor on the stage floor east of the singers, cones on its west face aimed at them
    mkx = -hw + 396.0
    f.box(f"{tag}_fold_cab", "black", mkx, 0.0, top, top + 48.0, 50.0, 180.0)
    for s in (-1.0, 1.0):
        f.ell(f"{tag}_fold_cone", "charcoal", mkx - 29.0, s * 45.0, top + 24.0, 5.0, 28.0, 14.0)
        f.ell(f"{tag}_fold_dust", "black", mkx - 36.0, s * 45.0, top + 24.0, 3.0, 10.0, 6.0)
    bump("stages with screens")


def song_kiosk(f, tag, deck, neon):
    """A song-request kiosk on the open floor south-east of the gate path: plinth and pedestal, a
    tilted-look upright panel with a dark touch face, a neon strip along its foot and PICK A SONG
    in lit letters facing the seats (-lx). Clear of the gate path, the gate sign and the armchair."""
    kx, ky = -140.0, -500.0
    f.box(f"{tag}_kiosk_base", "darkmetal", kx, ky, deck, deck + 6.0, 56.0, 48.0)
    f.box(f"{tag}_kiosk_ped", "black", kx, ky, deck + 6.0, deck + 118.0, 40.0, 36.0)
    f.box(f"{tag}_kiosk_panel", "black", kx, ky, deck + 118.0, deck + 208.0, 8.0, 120.0)
    f.box(f"{tag}_kiosk_face", "screenface", kx - 6.0, ky, deck + 128.0, deck + 198.0, 4.0, 104.0)
    f.box(f"{tag}_kiosk_strip", neon, kx - 10.0, ky, deck + 128.0, deck + 136.0, 4.0, 104.0)
    f.text(f"{tag}_kiosk_t", "PICK A SONG", kx - 20.0, ky, deck + 168.0, 13.0, (255, 248, 235), yaw=180.0)
    bump("song kiosks")


def long_bar(f, tag, hw, hd, deck, venue, neon):
    """The long bar across the east end behind the seats, long axis along ly: stone pad, counter with
    stools, a brass footrail and taps facing the stage (-lx), glasses and bottles on the top, a menu
    board standing on the counter, a back bar with lit bottle shelves against a warm glow panel, and a
    canopy on posts with pendants and a lit fascia name facing the seats."""
    bx = hw
    bar_len = min(840.0, hd * 2.0 - 460.0)
    f.box(f"{tag}_pad", "border", bx - 270.0, 0.0, deck, deck + 8.0, 400.0, bar_len + 120.0)
    # back bar: kick base on the pad, warm glow panel above it, shelves butted to the panel's west face
    f.box(f"{tag}_back_kick", "black", bx - 110.0, 0.0, deck + 8.0, deck + 60.0, 18.0, bar_len)
    f.box(f"{tag}_back_glow", "warm", bx - 110.0, 0.0, deck + 60.0, deck + 260.0, 18.0, bar_len)
    f.box(f"{tag}_back_trim", "brass", bx - 110.0, 0.0, deck + 260.0, deck + 268.0, 24.0, bar_len + 20.0)
    for zi in (130.0, 195.0):
        f.box(f"{tag}_shelf", "black", bx - 154.0, 0.0, deck + zi, deck + zi + 6.0, 70.0, bar_len - 20.0)
        f.box(f"{tag}_shelf_strip", "bulb", bx - 186.0, 0.0, deck + zi - 5.0, deck + zi, 6.0, bar_len - 60.0)
        by = -bar_len / 2.0 + 70.0
        k = 0
        while by <= bar_len / 2.0 - 70.0:
            mk = "bottle" if (k + int(zi)) % 3 else "glass"
            f.cyl(f"{tag}_bottle", mk, bx - 154.0, by, deck + zi + 6.0, deck + zi + 30.0, 4.6)
            f.cyl(f"{tag}_bneck", mk, bx - 154.0, by, deck + zi + 30.0, deck + zi + 38.0, 1.6)
            by += 110.0
            k += 1
    # canopy on four posts standing on the pad, roof slab butted on the post tops
    for px in (bx - 390.0, bx - 130.0):
        for py in (-(bar_len / 2.0 + 30.0), bar_len / 2.0 + 30.0):
            f.box(f"{tag}_post", "black", px, py, deck + 8.0, deck + 320.0, 16.0, 16.0)
            f.box(f"{tag}_collar", "brass", px, py, deck + 300.0, deck + 312.0, 22.0, 22.0)
    f.box(f"{tag}_roof", "darkmetal", bx - 260.0, 0.0, deck + 320.0, deck + 336.0, 360.0, bar_len + 140.0)
    for py in (-300.0, 0.0, 300.0):
        f.cyl(f"{tag}_pend_rod", "black", bx - 260.0, py, deck + 280.0, deck + 320.0, 1.8)
        f.ell(f"{tag}_pendant", "bulb", bx - 260.0, py, deck + 274.0, 9.0, 9.0, 12.0)
    # counter facing the stage, on the pad
    f.box(f"{tag}_base", "darkmetal", bx - 330.0, 0.0, deck + 8.0, deck + 112.0, 80.0, bar_len - 80.0)
    f.box(f"{tag}_top", "white", bx - 325.0, 0.0, deck + 112.0, deck + 122.0, 110.0, bar_len - 40.0)
    f.box(f"{tag}_led", "bulb", bx - 372.0, 0.0, deck + 100.0, deck + 106.0, 4.0, bar_len - 120.0)
    for py in (-(bar_len / 2.0 - 140.0), 0.0, bar_len / 2.0 - 140.0):
        f.cyl(f"{tag}_rail_post", "brass", bx - 405.0, py, deck + 8.0, deck + 94.0, 2.0)
    f.box(f"{tag}_footrail", "brass", bx - 405.0, 0.0, deck + 94.0, deck + 100.0, 4.0, bar_len - 120.0)
    n_stool = 4
    for i in range(n_stool):
        sy = -(bar_len - 300.0) / 2.0 + i * (bar_len - 300.0) / (n_stool - 1)
        f.cyl(f"{tag}_stool_seat", "teal", bx - 440.0, sy, deck + 76.0, deck + 86.0, 24.0)
        f.cyl(f"{tag}_stool_post", "steel", bx - 440.0, sy, deck + 8.0, deck + 76.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "darkmetal", bx - 440.0, sy, deck + 8.0, deck + 14.0, 16.0)
    for py in (-240.0, 0.0, 240.0):
        f.cyl(f"{tag}_tap", "brass", bx - 310.0, py, deck + 122.0, deck + 150.0, 2.4)
        f.box(f"{tag}_tap_head", "black", bx - 310.0, py, deck + 150.0, deck + 162.0, 10.0, 10.0)
    for py in (-180.0, 90.0, 270.0):
        f.cyl(f"{tag}_top_glass", "glass", bx - 350.0, py, deck + 122.0, deck + 134.0, 5.0)
    for py in (-320.0, 320.0):
        f.cyl(f"{tag}_top_bottle", "bottle", bx - 295.0, py, deck + 122.0, deck + 148.0, 4.6)
        f.cyl(f"{tag}_top_bneck", "bottle", bx - 295.0, py, deck + 148.0, deck + 156.0, 1.6)
    # menu board standing on the counter top at its south end, text facing the seats (-lx)
    my = -(bar_len / 2.0 - 170.0)
    f.box(f"{tag}_menu", "black", bx - 325.0, my, deck + 122.0, deck + 212.0, 8.0, 300.0)
    f.text(f"{tag}_menu_t", "BEER WINE SPRITZ", bx - 341.0, my, deck + 167.0, 15.0, (255, 236, 205), yaw=180.0)
    # lit fascia hanging under the canopy's west edge, name facing the seats
    for py in (-300.0, 300.0):
        f.cyl(f"{tag}_fascia_rod", "black", bx - 435.0, py, deck + 305.0, deck + 320.0, 1.8)
    f.box(f"{tag}_fascia", "black", bx - 435.0, 0.0, deck + 235.0, deck + 305.0, 8.0, bar_len - 160.0)
    f.box(f"{tag}_fascia_neon", neon, bx - 441.0, 0.0, deck + 292.0, deck + 300.0, 4.0, bar_len - 160.0)
    f.text(f"{tag}_bar_name", venue, bx - 453.0, 0.0, deck + 262.0, 23.0, (255, 236, 205), yaw=180.0)
    f.light(f"{tag}_bar_light", bx - 260.0, 0.0, deck + 270.0, 50.0, 1100.0)
    bump("bars with backs")


# ------------------------------------------------------------------ one deck
def build_deck(b, tag, cx, cy, yaw, w, d, roof_z, idx, rng):
    """Queue one whole karaoke deck on its validated deck rect. Deck top is roof_z + 7 throughout."""
    f = Frame(b, cx, cy, yaw)
    hw, hd = w / 2.0, d / 2.0
    deck = roof_z + 7.0
    neon = NEONS[idx % len(NEONS)]
    lyric_a, lyric_b = LYRICS[idx % len(LYRICS)]
    # deck: screed, jointed pavers, granite border 1 cm proud at the edge
    f.box(f"{tag}screed", "concrete", 0.0, 0.0, roof_z + 1.0, roof_z + 3.0, w, d)
    nx = max(1, int(round(w / 112.0)))
    ny = max(1, int(round(d / 112.0)))
    for i in range(nx):
        for j in range(ny):
            f.box(f"{tag}paver", "pave", -hw + (i + 0.5) * w / nx, -hd + (j + 0.5) * d / ny,
                  deck - 5.0, deck, w / nx - 2.0, d / ny - 2.0)
    bw = 50.0
    f.box(f"{tag}bord_n", "border", 0.0, hd - bw / 2.0, deck - 5.0, deck + 1.0, w, bw)
    f.box(f"{tag}bord_s", "border", 0.0, -hd + bw / 2.0, deck - 5.0, deck + 1.0, w, bw)
    f.box(f"{tag}bord_e", "border", hw - bw / 2.0, 0.0, deck - 5.0, deck + 1.0, bw, d - 2 * bw)
    f.box(f"{tag}bord_w", "border", -hw + bw / 2.0, 0.0, deck - 5.0, deck + 1.0, bw, d - 2 * bw)
    glass_rail(f, tag, hw, hd, deck)
    stage_and_screens(f, tag, hw, deck, SONGS[idx % len(SONGS)], CUES[idx % len(CUES)], lyric_a, lyric_b, neon)

    # seats facing the stage: a rug, two sofas with coffee tables in front of them, armchairs flanking
    f.box(f"{tag}rug", "navy", -20.0, 0.0, deck, deck + 2.0, 360.0, 600.0)
    sofa_facing_stage(f, f"{tag}sofa_s", 60.0, -135.0, deck + 2.0, 230.0, "sofas")
    sofa_facing_stage(f, f"{tag}sofa_n", 60.0, 135.0, deck + 2.0, 230.0, "sofas")
    coffee_table(f, f"{tag}ctab_s", -90.0, -135.0, deck + 2.0)
    coffee_table(f, f"{tag}ctab_n", -90.0, 135.0, deck + 2.0)
    sofa_facing_stage(f, f"{tag}chair_s", 60.0, -400.0, deck, 104.0, "armchairs")
    sofa_facing_stage(f, f"{tag}chair_n", 60.0, 400.0, deck, 104.0, "armchairs")

    song_kiosk(f, tag, deck, neon)
    long_bar(f, tag, hw, hd, deck, VENUES[idx % len(VENUES)], neon)

    # corner planters: beside the stage (west) and west of the bar pad (east), clear of poles and pads
    planter(f, f"{tag}pl_w_s", -hw + 160.0, -500.0, deck, rng)
    planter(f, f"{tag}pl_w_n", -hw + 160.0, 500.0, deck, rng)
    planter(f, f"{tag}pl_e_s", hw - 560.0, -500.0, deck, rng)
    planter(f, f"{tag}pl_e_n", hw - 560.0, 500.0, deck, rng)

    # string lights: four poles round the seating (clear of the planters) with sagging wires between them
    pole_w, pole_e = -hw + 480.0, hw - 660.0
    pole_ly = hd - 140.0
    for px in (pole_w, pole_e):
        for py in (-pole_ly, pole_ly):
            f.box(f"{tag}fpole_foot", "darkmetal", px, py, deck, deck + 8.0, 30.0, 30.0)
            f.box(f"{tag}fpole", "black", px, py, deck + 8.0, deck + 320.0, 8.0, 8.0)
            f.box(f"{tag}fpole_cap", "brass", px, py, deck + 320.0, deck + 328.0, 12.0, 12.0)
    for (lx0, ly0, lx1, ly1) in ((pole_w, -pole_ly, pole_w, pole_ly),
                                 (pole_e, -pole_ly, pole_e, pole_ly),
                                 (pole_w, -pole_ly, pole_e, -pole_ly),
                                 (pole_w, pole_ly, pole_e, pole_ly)):
        x0, y0 = f.world(lx0, ly0)
        x1, y1 = f.world(lx1, ly1)
        festoon(b, x0, y0, deck + 320.0, x1, y1, deck + 320.0)
    bump("karaoke decks built")


# ------------------------------------------------------------------ run
def build_area(clear, dressed, batch, area, cands, centres, built):
    """Validate and build up to MAX_PER_AREA decks from one area's candidates. Picks are already
    at least MIN_SEP apart, so no two share a roof spot; host labels are not deduped because one ISM
    slab actor can carry many buildings' roofs."""
    picks = pick_spots(clear, dressed, cands, MAX_PER_AREA, centres)
    made = 0
    for (rz, rx, ry, yaw, w, d, who) in picks:
        if len(built) >= MAX_DECKS or made >= MAX_PER_AREA:
            break
        idx = len(built)
        local = Batch()
        snap = dict(COUNT)
        try:
            build_deck(local, f"d{idx:02d}_", rx, ry, yaw, w, d, rz, idx, random.Random(91400 + idx))
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"karaoke deck FAILED on {who} ({area}) at ({rx:.0f},{ry:.0f}): {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            continue
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, w, d)
        clear.claim(bx0, bx1, by0, by1, rz + 2.0, rz + CHECK_H)
        batch.merge(local)
        centres.append((rx, ry))
        built.append((area, rx, ry, rz, VENUES[idx % len(VENUES)]))
        made += 1
        log(f"built {VENUES[idx % len(VENUES)]} on {who} ({area}) at ({rx:.0f}, {ry:.0f}) roof {rz:.0f}, "
            f"deck {w:.0f}x{d:.0f} yaw {yaw:.0f}")
    log(f"{area}: {made} karaoke deck(s) built here")
    return made


def main():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    # The whole Neon pad sits inside city_clear's coarse bay-water rectangle, so allow_water=True
    # (the way hang_neon.py and par_rooftop_dj_decks.py use it); the Strip is unaffected.

    global _IGN
    _IGN = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P} (no other actor touched)")
    _IGN = []

    dressed = dressed_boxes(clear)
    log(f"dressed-roof pieces from earlier jobs: {len(dressed)} boxes")

    batch = Batch()
    built = []
    centres = []

    # --- Strip clubs: osoux_/stix_ hotel roofs over the S4/S5 blocks either side of the boulevard ---
    try:
        strip_blocks = [f"{c}-{r}" for c in ("A", "B", "C", "D") for r in ("S4", "S5")]
        strip_cands = []
        for block in strip_blocks:
            x0, x1, y0, y1 = OP.block(block)
            datum = datum_of(clear, block)
            if datum is None:
                log(f"strip {block}: no street datum traced, block skipped")
                continue
            strip_cands.extend(scan_rect(clear, x0 + 2000.0, x1 - 2000.0, y0 + 2000.0, y1 - 2000.0,
                                         STRIP_PREFIXES, datum, f"strip {block}"))
        strip_cands.sort(key=lambda c: (-c[0], c[1], c[2]))
        build_area(clear, dressed, batch, "strip", strip_cands, centres, built)
    except Exception as e:  # noqa: BLE001
        log(f"strip karaoke decks failed ({e}): continuing with the Neon District\n"
            f"{traceback.format_exc()[-1200:]}")

    # --- Neon District: bxet_/neix_ tower roofs on the SW/SE/NW east-pad blocks (never the NE globe) ---
    if len(built) < MAX_DECKS:
        try:
            with open(BLOCKS_JSON, encoding="utf-8") as fh:
                data = json.load(fh)
            blocks = data["blocks"]
            lot_z = float(data.get("levels", {}).get("lot_top", -3720.0))
        except Exception as e:  # noqa: BLE001
            log(f"neon blocks not loaded ({e}): neon karaoke decks skipped")
            blocks, lot_z = [], -3720.0
        try:
            neon_cands = []
            for blk in blocks:
                if blk.get("name") not in ("SW", "SE", "NW"):
                    continue
                neon_cands.extend(scan_rect(clear, blk["x0"] + 2000.0, blk["x1"] - 2000.0,
                                            blk["y0"] + 2000.0, blk["y1"] - 2000.0,
                                            NEON_PREFIXES, lot_z, f"neon {blk['name']}"))
            neon_cands.sort(key=lambda c: (-c[0], c[1], c[2]))
            build_area(clear, dressed, batch, "neon", neon_cands, centres, built)
        except Exception as e:  # noqa: BLE001
            log(f"neon karaoke decks failed ({e})\n{traceback.format_exc()[-1200:]}")

    batch.flush()
    log(f"done: {len(built)} rooftop karaoke decks, {COUNT}")
    if not built:
        log("WARNING: no club-district roof passed every check this run; nothing was built")
    elif len(built) < MAX_DECKS:
        log(f"note: {len(built)} of {MAX_DECKS} karaoke decks built (every other validated spot "
            f"was skipped above for the reason logged)")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_ROOFTOP_KARAOKE_DECKS DONE")
