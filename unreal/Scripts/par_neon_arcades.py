"""par_neon_arcades: Neon-lit covered arcades over pedestrian lanes in the Neon District (job 402).

SWARM.md job row 402, word for word:
"| 402 | `par_neon_arcades` | Neon-lit covered arcades over pedestrian lanes in the Neon District
(`bayx_east_towers.py`): new freestanding canopies with neon signs (invented names), bar kiosks and lounge
seating underneath | `pnax_` | `City/Paradise/NeonArcades` |  | open |"

Governing text (SWARM.md, "Water and Vegas touches (396-405, Dec 13)"): add-only, your own prefix and
folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` (and where that finds
nothing usable, skip the spot and log it), invented names, no people, no real brands, no browns on
furniture. Never build on Ryan's tower or inside another job's footprint; skip and log instead. "402
canopies stand on their own posts and never touch a building." The "City build-out" and "Outside cleanup"
texts also govern: additions only, real proportions, whites/greys/glass/dark metal, no browns, every spot
checked with city_clear. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check).

What it builds (label prefix pnax_, folder City/Paradise/NeonArcades; existing materials and engine
shapes only, instanced one actor per part, no new assets, nothing hidden, nothing removed except its own
prefix):
- Up to four arcades, one on each canal promenade from job 42's bayx_east_blocks.json (both banks, both
  sides of Lumen Avenue): on the block-side half of the 10 m promenade (|y| 1500..2000), so the canal-side
  walking strip and job 44's planter/bench/totem line (|y| ~1150..1390) stay clear. Each arcade is a
  freestanding glass canopy (22 x 5.8 m) on ten black-steel posts, never touching a building (the podium
  glass starts 3 m inside the block line, |y| >= 2300).
- Each arcade: a stone-and-paver deck with entry ramps at both ends, neon tubes under both eaves and both
  ends (teal, pink, violet or amber to match the district), a hanging double-sided sign blade with the
  arcade's invented name (AFTERGLOW, VOLTAIC, ULTRAVIOLET, HALFLIGHT), a bar kiosk (counter, back bar with
  lit shelves and bottles, glowing menu panel, four stools), two lounge sofa groups with a low table and a
  lantern each, warm string lights on three runs under the canopy, stone planters with shrubs at the
  corners, lantern posts marking both entries, and two warm shadowless point lights.
- Placement is found at run time: candidate centres every 2 m along each promenade's usable length (600 cm
  off each end, bridge landings and hang_neon's canal bars cut out), each checked with a 3 x 3 ground
  sample (spread at most 15 cm, never water) and Clearance.is_clear over the whole footprint up to 4.2 m;
  blocked or ungrounded candidates are skipped and logged, and the first clear one per promenade is built
  and claimed. A promenade with no clear stretch is skipped and logged.

Run in the live editor (PC session only, after jobs 42-44, 69-71):
    py "Scripts/par_neon_arcades.py"
Log: par_neon_arcades.txt next to this script. Safe to re-run: it destroys every pnax_ actor first.
"""

import math
import os
import sys
import json
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402

P = "pnax_"
FOLDER = "City/Paradise/NeonArcades"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "black": [SFM + "MI_SF_BlackMetal", SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "bottle": [SF + "M_SF_Bottle"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "pave": [LX + "M_Lifex_PaverField"],
    "inlay": [LX + "M_Lifex_PaverBorder"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "fabric_a": [LX + "M_Lifex_UmbCream"],
    "fabric_b": [LX + "M_Lifex_UmbNavy"],
    "fabric_c": [LX + "M_Lifex_UmbSage"],
    "neon_teal": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_violet": ["/Game/Bay/East/Infill/M_Neix_NeonViolet"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# One arcade per canal promenade: (promenade key substring, arcade name, neon key, sofa fabric).
# Names are invented; none collide with job 43's clubs/lounges or hang_neon's places.
ARCADE_PLAN = [
    ("south-w", "AFTERGLOW", "neon_amber", "fabric_a"),
    ("south-e", "VOLTAIC", "neon_teal", "fabric_b"),
    ("north-w", "ULTRAVIOLET", "neon_violet", "fabric_c"),
    ("north-e", "HALFLIGHT", "neon_pink", "fabric_a"),
]

ARC_L, ARC_D = 2000.0, 500.0      # arcade footprint: 20 m along the promenade, 5 m across
BAND_C = 1750.0                   # arcade band centre on each promenade, |y| (the band spans 1500..2000:
                                  # block-side half, so the walking strip and job 44's furniture line stay clear)
END_INSET = 600.0                 # candidates stay this far off each promenade end (job 42's rule)
BRIDGE_MARGIN = 300.0             # candidates keep this clear of job 71's bridge landings (from the json)
HANG_KEEP = [(27250.0, 28050.0),  # hang_neon.py SITES canal bars (world x of their decks): another job's
             (35700.0, 36500.0)]  # footprint, never built in
FLAT_TOL = 15.0                   # max ground spread under an arcade deck (cm)
WATER_TOL = 5.0
CLEAR_TOP = 420.0                 # footprint checked from the ground to this height (canopy top ~365)
MAX_LIGHTS = 12

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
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
    for path in (SHRUB, CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing mesh (should be on main): {path}")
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
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("neon_", "glass", "warmstrip", "bulb", "wire", "menu", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key or None, shadow); flush makes one ISM
    actor per queue. A None material keeps the mesh's own materials (e.g. the shrub). Sizes in cm."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, shadow), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None, shadow=True):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow and not label.startswith(NO_SHADOW))

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz), shadow)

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
        for (label, mesh, mk, shadow), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            ism_actor(f"{label}_{mesh.rsplit('/', 1)[-1]}", mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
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
    """A local frame: lx along the arcade, ly across it, z up from oz (the deck top). World
    pieces are axis-aligned to the frame yaw (always 0 here: promenades run along x)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll,
                   shadow)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll, shadow)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry, shadow)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll, shadow=shadow)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, shadow)

    def mesh(self, label, mk, path, lx, ly, zc, yaw=0.0, s=1.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + zc, self.yaw + yaw, s, shadow=shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ small parts
def deck(f, min_under, neon):
    """The arcade's own stone-and-paver platform: a skirt from under the lowest traced ground to
    1.5 cm under the paver top, pavers inset 60, a darker inlay down the centre, neon toe strips
    on both long sides (ends left open for walk-through), and shallow entry ramps at both ends."""
    f.box("deck_base", "stone", 0.0, 0.0, min_under, -1.5, ARC_L, ARC_D)
    f.box("deck_pave", "pave", 0.0, 0.0, -1.5, 0.0, ARC_L - 120.0, ARC_D - 120.0)
    f.box("deck_inlay", "inlay", 0.0, 0.0, 0.0, 1.2, ARC_L - 500.0, 44.0, shadow=False)
    # a stone kerb ring flush with the paver top: posts, planters and lanterns stand on it
    for ky in (-220.0, 220.0):
        f.box("deck_kerb", "stone", 0.0, ky, -1.5, 0.0, ARC_L, 60.0)
    for kx in (-970.0, 970.0):
        f.box("deck_kerb", "stone", kx, 0.0, -1.5, 0.0, 60.0, ARC_D - 120.0)
    for sy in (-1.0, 1.0):  # neon toe strips proud of both long faces (ends open for walk-through)
        f.box("deck_toe", neon, 0.0, sy * (ARC_D / 2.0 + 0.5), -6.0, -4.5, ARC_L - 240.0, 3.0,
              shadow=False)
    for ex in (-1.0, 1.0):  # entry ramps: sloped boxes from the paving up to the deck top
        ang = -ex * math.degrees(math.atan2(9.0, 80.0))
        f.boxc("deck_ramp", "stone", ex * 1037.5, 0.0, -5.0, 84.0, ARC_D - 120.0, 5.0,
               yaw=0.0, pitch=ang)
    bump("decks")


def canopy(f, neon):
    """Ten black-steel posts with base plates and brass collars, edge and end beams, purlins, a
    glass roof, and neon tubes under both eaves and both ends."""
    for lx in (-800.0, -400.0, 0.0, 400.0, 800.0):
        for ly in (-215.0, 215.0):
            f.box("post_plate", "black", lx, ly, 0.0, 1.2, 34.0, 34.0)
            f.box("post", "black", lx, ly, 1.2, 350.0, 12.0, 12.0)
            f.box("post_collar", "brass", lx, ly, 318.0, 334.0, 16.0, 16.0)
    for ly in (-262.0, 262.0):
        f.box("canopy_beam", "black", 0.0, ly, 340.0, 350.0, ARC_L + 200.0, 12.0)
        f.box("neon_eave", neon, 0.0, ly, 334.0, 337.0, ARC_L + 200.0, 3.0, shadow=False)
    for lx in (-1090.0, 1090.0):
        f.box("canopy_endbeam", "black", lx, 0.0, 340.0, 350.0, 12.0, 536.0)
        f.box("neon_end", neon, lx, 0.0, 334.0, 337.0, 3.0, 536.0, shadow=False)
    for lx in (-800.0, -400.0, 0.0, 400.0, 800.0):
        f.box("canopy_purlin", "black", lx, 0.0, 344.0, 350.0, 8.0, 536.0)
    f.box("canopy_glass", "glass", 0.0, 0.0, 350.0, 353.0, ARC_L + 200.0, 580.0, shadow=False)
    bump("canopies")


def sign_blade(f, name, neon, water_yaw):
    """The hanging sign blade under the canopy centre: dark panel on four rods, a neon underline,
    and the arcade name lit on both faces (each text 5.5 cm off its face, never inside the panel)."""
    for lx in (-600.0, -200.0, 200.0, 600.0):
        f.rod("sign_rod", "black", lx, 0.0, 322.0, 44.0, 1.2)
    # a hanger rail under the purlins carries the rods (it meets the 0 and +-400 purlins)
    f.box("sign_rail", "black", 0.0, 0.0, 338.0, 344.0, 1400.0, 6.0)
    f.box("sign_blade", "black", 0.0, 0.0, 236.0, 300.0, 1400.0, 5.0)
    f.box("sign_underline", neon, 0.0, 0.0, 230.0, 232.5, 1400.0, 2.5, shadow=False)
    for sy in (-1.0, 1.0):
        f.box("sign_backglow", "warmstrip", 0.0, sy * 3.5, 240.0, 296.0, 1320.0, 1.0, shadow=False)
    size = min(38.0, 1180.0 / max(1, len(name)))
    for sy, yaw in ((-5.5, water_yaw), (5.5, water_yaw + 180.0)):
        f.text("sign_name", name, 0.0, sy, 268.0, size, (255, 244, 225), yaw=yaw)
    bump("sign blades")


def kiosk(f, neon):
    """The bar kiosk at the east half: counter with a timber top, back bar with three lit shelves
    of bottles, a glowing menu panel, a neon top strip, and four stools."""
    f.box("kiosk_counter", "black", 620.0, 0.0, 0.0, 100.0, 300.0, 64.0)
    f.box("kiosk_top", "stone", 620.0, 0.0, 100.0, 104.0, 320.0, 80.0)
    f.box("kiosk_kick", "black", 620.0, -29.0, 0.0, 10.0, 292.0, 4.0)
    f.box("kiosk_backbar", "black", 850.0, 0.0, 0.0, 190.0, 8.0, 360.0)
    f.box("kiosk_backglow", "warmstrip", 845.0, 0.0, 10.0, 182.0, 1.0, 340.0, shadow=False)
    for i, sz in enumerate((60.0, 118.0, 168.0)):
        f.box("kiosk_shelf", "steel", 823.0, 0.0, sz, sz + 3.0, 44.0, 340.0)
        for k in range(10):
            h = 14.0 + ((i * 7 + k * 3) % 9)
            f.cyl("kiosk_bottle", "bottle", 823.0, -153.0 + k * 34.0, sz + 3.0, sz + 3.0 + h, 3.0,
                  shadow=False)
    f.box("kiosk_menu", "warmstrip", 843.0, 0.0, 96.0, 166.0, 1.5, 120.0, shadow=False)
    f.box("kiosk_topstrip", neon, 850.0, 0.0, 190.0, 192.0, 10.0, 360.0, shadow=False)
    for i, ly in enumerate((-135.0, -45.0, 45.0, 135.0)):
        f.cyl("stool_leg", "black", 455.0, ly, 0.0, 68.0, 2.5)
        f.cyl("stool_seat", ("fabric_a", "fabric_b", "fabric_c")[i % 3], 455.0, ly, 68.0, 74.0, 20.0)
        f.cyl("stool_ring", "steel", 455.0, ly, 22.0, 24.0, 9.0)
    bump("bar kiosks")


def sofa_group(f, lx, fabric):
    """A lounge group: two sofas facing over a low table on the inlay, cushions, and a lantern
    post with a glowing orb."""
    for sy in (-1.0, 1.0):
        f.box("sofa_base", fabric, lx, -30.0 + sy * 95.0, 0.0, 38.0, 200.0, 65.0)
        f.box("sofa_back", fabric, lx, -30.0 + sy * 122.0, 38.0, 78.0, 200.0, 12.0)
        f.box("sofa_arm", fabric, lx - 94.0, -30.0 + sy * 95.0, 38.0, 58.0, 12.0, 65.0)
        f.box("sofa_arm", fabric, lx + 94.0, -30.0 + sy * 95.0, 38.0, 58.0, 12.0, 65.0)
        for px in (-60.0, 0.0, 60.0):
            f.box("sofa_cushion", "fabric_a", lx + px, -30.0 + sy * 95.0, 38.0, 48.0, 52.0, 50.0)
    f.box("lounge_table", "black", lx, -30.0, 0.0, 32.0, 90.0, 60.0)
    f.box("lounge_tabletop", "stone", lx, -30.0, 32.0, 35.0, 96.0, 66.0)
    f.cyl("lounge_candle", "bulb", lx, -30.0, 35.0, 43.0, 3.5, shadow=False)
    f.cyl("lant_post", "black", lx + 130.0, 60.0, 0.0, 150.0, 2.5)
    f.ell("lant_orb", "bulb", lx + 130.0, 60.0, 160.0, 9.0, 9.0, 11.0, shadow=False)
    bump("lounge groups")


def string_lights(b, f, oz):
    """Three warm bulb runs under the canopy (bulb every 60 cm on a sagging wire). Wires are
    queued on the batch in world space; bulbs hang 14 cm under each wire point."""
    for ly in (-160.0, 80.0, 160.0):
        pts = []
        n = 36
        for i in range(n + 1):
            lx = -1080.0 + 2160.0 * i / n
            pts.append((lx, ly, 340.0 - 18.0 * math.sin(math.pi * i / n)))
        for a, c in zip(pts, pts[1:]):
            mx, my = (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0
            ln = math.hypot(c[0] - a[0], c[1] - a[1])
            wx, wy = f.world(mx, my)
            b.box("bulb_wire", "wire", wx, wy, oz + (a[2] + c[2]) / 2.0, ln, 1.2, 1.2,
                  f.yaw + math.degrees(math.atan2(c[1] - a[1], c[0] - a[0])), shadow=False)
        for p in pts[1:-1]:
            wx, wy = f.world(p[0], p[1])
            b.cyl("bulb_holder", "black", wx, wy, oz + p[2] - 4.0, oz + p[2], 1.0, shadow=False)
            b.ell("bulb_globe", "bulb", wx, wy, oz + p[2] - 16.0, 4.0, 4.0, 5.5, shadow=False)
    bump("string bulbs", 3 * (n - 1))


def planter(f, lx, ly):
    """A round stone planter with soil and a shrub at a deck corner."""
    f.cyl("planter_body", "planter", lx, ly, 0.0, 54.0, 36.0)
    f.cyl("planter_lip", "planter", lx, ly, 54.0, 60.0, 39.0)
    f.cyl("planter_soil", "soil", lx, ly, 60.0, 62.0, 32.0)
    f.mesh("planter_shrub", None, SHRUB, lx, ly, 62.0, yaw=15.0, s=1.15)
    bump("planters")


def entry_lantern(f, lx):
    """A slim lantern post marking a deck entry: base, pole, glowing head under a cap."""
    f.box("entry_base", "black", lx, 0.0, 0.0, 6.0, 16.0, 16.0)
    f.cyl("entry_pole", "black", lx, 0.0, 6.0, 150.0, 3.0)
    f.cyl("entry_head", "bulb", lx, 0.0, 150.0, 164.0, 7.0, shadow=False)
    f.cyl("entry_cap", "black", lx, 0.0, 164.0, 170.0, 9.0)
    bump("entry lanterns")


# ------------------------------------------------------------------ siting
def read_promenades():
    """The canal promenades from job 42's json: (key, x0, x1, band centre y, water-facing yaw)."""
    with open(BLOCKS_JSON, encoding="utf-8") as fh:
        data = json.load(fh)
    walks = [w for w in data.get("walks", []) if w.get("kind") == "canal_promenade"]
    if len(walks) < 4:
        raise RuntimeError(f"bayx_east_blocks.json has {len(walks)} canal promenades, need 4")
    bridges = [(float(b["x0"]), float(b["x1"])) for b in data.get("canal", {}).get("bridges", [])
               if isinstance(b, dict) and b.get("kind") == "foot"]
    out = []
    for w in walks:
        x0, x1, y0, y1 = (float(v) for v in w["rect"])
        cy = (y0 + y1) / 2.0
        side = "north" if cy > 0 else "south"
        end = "e" if (x0 + x1) / 2.0 > 32000.0 else "w"
        band = BAND_C if cy > 0 else -BAND_C
        water_yaw = -90.0 if cy > 0 else 90.0
        out.append({"key": f"{side}-{end}", "x0": x0, "x1": x1, "band": band, "water_yaw": water_yaw})
    cuts = [(x0 - BRIDGE_MARGIN, x1 + BRIDGE_MARGIN) for x0, x1 in bridges]
    cuts += [(x0 - 100.0, x1 + 100.0) for x0, x1 in HANG_KEEP]
    log(f"promenades: {len(out)}; bridge/keep-out cuts: {cuts}")
    return out, cuts


def free_ranges(lo, hi, cuts):
    """Usable along-ranges in lo..hi with every cut removed (cuts shorter than 1 m ignored)."""
    segs = [(lo, hi)]
    for c0, c1 in sorted(cuts):
        if c1 - c0 < 100.0:
            continue
        nxt = []
        for s0, s1 in segs:
            if c1 <= s0 or c0 >= s1:
                nxt.append((s0, s1))
                continue
            if c0 > s0:
                nxt.append((s0, c0))
            if c1 < s1:
                nxt.append((c1, s1))
        segs = nxt
    return [(s0, s1) for s0, s1 in segs if s1 - s0 >= ARC_L]


def try_site(clear, cx, band):
    """(ok, reason, info). info is (pz, min_under, claim box) when the site fits and is clear."""
    x0, x1 = cx - ARC_L / 2.0, cx + ARC_L / 2.0
    y0, y1 = band - ARC_D / 2.0, band + ARC_D / 2.0
    zs = []
    for gx in (x0, cx, x1):
        for gy in (y0, (y0 + y1) / 2.0, y1):
            z = clear.ground(gx, gy)
            if z is None:
                return False, f"no ground at ({gx:.0f},{gy:.0f})", None
            if abs(z - DP.WATER_Z) <= WATER_TOL:
                return False, f"water under ({gx:.0f},{gy:.0f})", None
            zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 8.0
    # the checked box pads x by 120 cm so the entry ramps (which reach past the deck) are clear too
    if not clear.is_clear(x0 - 120.0, x1 + 120.0, y0, y1, min(zs) - 10.0, pz + CLEAR_TOP,
                           what=f"arcade at ({cx:.0f},{band:.0f})"):
        why = clear.blocked_by(x0 - 120.0, x1 + 120.0, y0, y1, min(zs) - 10.0, pz + CLEAR_TOP) \
            or "blocked"
        return False, f"blocked by {why}", None
    return True, "", (pz, min(zs) - 4.0 - pz,
                      (x0 - 120.0, x1 + 120.0, y0, y1, min(zs) - 10.0, pz + CLEAR_TOP))


def build_arcade(b, cx, band, name, neon, fabric, water_yaw, pz, min_under):
    """The whole arcade on its deck frame (deck top pz)."""
    f = Frame(b, cx, band, pz, 0.0)
    deck(f, min_under, neon)
    canopy(f, neon)
    sign_blade(f, name, neon, water_yaw)
    kiosk(f, neon)
    sofa_group(f, -650.0, fabric)
    sofa_group(f, -150.0, "fabric_a" if fabric != "fabric_a" else "fabric_b")
    string_lights(b, f, pz)
    for px, py in ((-920.0, -190.0), (920.0, -190.0), (-920.0, 190.0), (920.0, 190.0)):
        planter(f, px, py)
    entry_lantern(f, -985.0)
    entry_lantern(f, 985.0)
    f.light(f"{name}_kiosk", 650.0, 0.0, 300.0, 150.0, 1200.0)
    f.light(f"{name}_lounge", -400.0, -30.0, 300.0, 120.0, 1100.0, rgb=(255, 190, 170))


# ------------------------------------------------------------------ run
def run():
    load_materials()  # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    proms, cuts = read_promenades()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    batch = Batch()
    built = []

    for key, name, neon, fabric in ARCADE_PLAN:
        prom = next((p for p in proms if p["key"] == key), None)
        if prom is None:
            SKIPPED.append(f"{name} (no {key} promenade in the json)")
            log(f"skip {name}: no {key} promenade in bayx_east_blocks.json")
            continue
        lo, hi = prom["x0"] + END_INSET, prom["x1"] - END_INSET
        ranges = free_ranges(lo, hi, [(c0, c1) for c0, c1 in cuts if c1 > lo and c0 < hi])
        cands = []
        for s0, s1 in ranges:
            c = s0 + ARC_L / 2.0
            while c <= s1 - ARC_L / 2.0 + 1.0:
                cands.append(c)
                c += 200.0
        log(f"{name} on {key} (band y {prom['band']:.0f}): {len(cands)} candidates")
        placed = False
        for cx in cands:
            ok, reason, info = try_site(clear, cx, prom["band"])
            if not ok:
                log(f"  candidate x {cx:.0f}: {reason}")
                continue
            pz, min_under, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_arcade(local, cx, prom["band"], name, neon, fabric, prom["water_yaw"], pz,
                             min_under)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"{name} FAILED at x {cx:.0f}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                continue
            clear.claim(*claim_box)
            batch.merge(local)
            built.append((name, cx, prom["band"], pz))
            log(f"built {name} on {key} at ({cx:.0f},{prom['band']:.0f}, deck {pz:.0f})")
            placed = True
            break
        if not placed:
            SKIPPED.append(f"{name} ({key}: nothing fitted)")
            log(f"skip {name}: no candidate fitted on {key}")

    batch.flush()
    log(f"arcades built: {len(built)}/4 " + (", ".join(f"{n} ({x:.0f},{y:.0f})" for n, x, y, _ in built)
                                            or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + ("; ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(LOG_PATH, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
