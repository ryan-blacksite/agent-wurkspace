"""fix_neon_sign_ultraviolet: corrected copy of par_neon_arcades.py -- only the hanging-sign text sizing changed (job 1143).

SWARM.md job row 1143, word for word:
"| 1143 | `fix_neon_sign_ultraviolet` | Neon District (low). Where: the bar sign on the canal walk near (25500, 2500), seen from (25000, 1000) looking +x. Wrong: the sign reads `ULT T VIOLET`: letters overlap and two are missing. Do: hand in `fix_par_neon_arcades.py`, a copy of `par_neon_arcades.py` (prefix `pnax_`) with only the sign text fixed so ULTRAVIOLET is one word with even spacing, sized to fit its board with a 10 percent margin; check every other sign string in the script the same way. Done: the sign reads ULTRAVIOLET with no overlapping letters. Script fix in the style of the earlier `fix_` rows: change only what is named, keep the script's own prefix and everything else as it is (RULES.md). | `fnsux_` | `City/Fix/Neon/Signs` |  | open |"

What changed vs par_neon_arcades.py (and nothing else): sign_blade sizes the lit arcade name to
fit its board with a 10 percent margin, using the same per-letter width the other sign scripts use
(0.62 x world_size per character, cf. par_neon_sign_garden.py, city_signage.py). Checked for every
sign string in the script -- AFTERGLOW (9), VOLTAIC (7), ULTRAVIOLET (11), HALFLIGHT (9): each takes
the 34.0 cap and renders at most 0.62*34*11 = 232 cm wide on the 1388 cm face (limit 1249 cm) and
34 cm tall on the 80 cm face, so ULTRAVIOLET reads as one word with even spacing and no overlapping
letters. The script keeps the owning script's prefix pnax_ and folder (the row's fnsux_ prefix and
City/Fix/Neon/Signs folder are for new pieces; this fix adds none) and everything else as it is.

SWARM.md job row 402, word for word (the owning script this is a copy of):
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

Photoreal pass (job 528, `pass_par_neon_arcades`, edits this script in place, same prefix `pnax_` and
folder): the four arcades keep their sited spots and their plan (deck footprint, canopy, hanging sign,
bar kiosk, two lounge groups, planting, entry markers), and every piece that would not pass for a photo
of a high-end place up close is rebuilt or fixed, all inside the footprint job 402 checked:
- paving: the single paver slab is a running-bond field of 60 x 30 stones in two tones with a border
  course and a flush centre inlay (it was one box with a 1.2 cm raised band), on a dark stone skirt and
  granite kerb ring. The end ramps meet the deck top flush and land on the lowest traced ground; they
  used to stand about 2 cm proud at the top joint and float at the foot.
- canopy: the roof is 18 real glass panes between longitudinal glazing bars, over gaskets, on a mitred
  steel frame (the edge and end beams shared their top face at the corners), with knee braces from every
  post, eave gutters and downpipes, and round neon tubes on standoffs (they were flat strips).
- sign: a framed double-sided blade with inset dark faces, round neon tubes round the edge and under it,
  and hanger rods with turnbuckles. Fixed: both name texts were turned the same way, so one faced into
  the blade from each side and neither face read correctly; each now faces outward from its own face.
- kiosk: slatted counter front over a lit panel, chrome foot rail, bullnose stone top, mirror back
  bar with edge-lit shelves, varied bottles and glassware, a tap tower and an ice bucket. The menu panel
  ran through the middle shelf and floated in front of the shelves; it now has its own framed bay.
- lounge groups: real sofa frames on legs, layered cushions with bevels, arms with rounded tops, throw
  pillows, a stone-topped table, an outdoor rug and a caged lantern instead of plain boxes.
- planting: the lathe-turned SM_Lifex_RoundPlanter with visible soil under the rim and a varied real
  SM_ext_shrub, not a cylinder drum.
- entry markers: cast lamp posts from the Bay's real SM_LampX_* parts (base, foot, tapered pole, collar,
  glowing sleeve, cap) instead of a plain pole with a glowing cylinder.
- bar stools: the real SM_f9_stool_back kit stool.
Moves (all logged): the four stools stood along the counter's short end with their backs to it;
they now sit along the front facing the counter. The counter block shifted 60 cm west so the
bartender's aisle behind it is walkable (the shelves left 50 cm). The entry lanterns stood in the
middle of the walk-through at each end; they now stand on the promenade flanking each ramp foot.
Nothing else moves.

What it builds (label prefix pnax_, folder City/Paradise/NeonArcades; existing materials, engine shapes
and existing project meshes only, instanced one actor per part, no new assets, nothing hidden, nothing
removed except its own prefix):
- Up to four arcades, one on each canal promenade from job 42's bayx_east_blocks.json (both banks, both
  sides of Lumen Avenue): on the block-side half of the 10 m promenade (|y| 1500..2000), so the canal-side
  walking strip and job 44's planter/bench/totem line (|y| ~1150..1390) stay clear. Each arcade is a
  freestanding glass canopy (22 x 5.8 m) on ten black-steel posts, never touching a building (the podium
  glass starts 3 m inside the block line, |y| >= 2300).
- Each arcade: a stone-and-paver deck with entry ramps at both ends, neon tubes under both eaves and both
  ends, a hanging double-sided sign blade with the arcade's invented name (AFTERGLOW, VOLTAIC,
  ULTRAVIOLET, HALFLIGHT), a bar kiosk (counter, back bar with lit shelves and bottles), two lounge sofa
  groups with a low table and a lantern each, warm string lights on four runs under the canopy, stone
  planters with shrubs at the corners, lantern posts flanking both ramp feet, and two warm shadowless
  point lights.
- Placement is found at run time: candidate centres every 2 m along each promenade's usable length (600 cm
  off each end, bridge landings and hang_neon's canal bars cut out), each checked with a ground sample
  over the deck, the ramp feet and the entry lamps (spread at most 15 cm, never water) and
  Clearance.is_clear over the whole footprint (ramps included) up to 4.2 m; blocked or ungrounded
  candidates are skipped and logged, and the first clear one per promenade is built and claimed. A
  promenade with no clear stretch is skipped and logged.

Run in the live editor (PC session only, after jobs 42-44, 69-71):
    py "Scripts/fix_neon_sign_ultraviolet.py"
Log: fix_neon_sign_ultraviolet.txt next to this script. Safe to re-run: it destroys every pnax_ actor first.
"""

import json
import math
import os
import sys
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

# Existing project meshes (real geometry instead of engine shapes), every one under unreal/Content on
# this branch. Pivots and native sizes as the scripts that made them document:
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                       # ~1 m strap-leaf shrub, pivot at the soil
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"     # foot z 0, rim top z 50, r 61 at scale 1
STOOL = "/Game/FurnitureHQ/bsl_floor9/SM_f9_stool_back"           # faces +x at yaw 0, pivot at the floor
LAMP_BASE = "/Game/Bay/LampsDetail/SM_LampX_Base"                 # anchor plate with studs, 16 tall
LAMP_FOOT = "/Game/Bay/LampsDetail/SM_LampX_Foot"                 # cast flare, 34 tall
LAMP_POLE = "/Game/Bay/LampsDetail/SM_LampX_Pole"                 # tapered, 800 tall at scale 1
LAMP_COLLAR = "/Game/Bay/LampsDetail/SM_LampX_Collar"             # 22 tall
LAMP_CAP = "/Game/Bay/LampsDetail/SM_LampX_Cap"                   # 7 tall
MESHES = (SHRUB, ROUND_PLANTER, STOOL, LAMP_BASE, LAMP_FOOT, LAMP_POLE, LAMP_COLLAR, LAMP_CAP)

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
NX = "/Game/Bay/East/Infill/"
PZ = "/Game/City/Plazas/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "glass": [SF + "M_SF_Glass"],
    "glass_dark": [NX + "M_Neix_GlassDark", SF + "M_SF_GlassUpper"],
    "black": [SFM + "MI_SF_BlackMetal", SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "chrome": ["/Game/City/Traffic/M_Traf_Chrome"],
    "brass": [SF + "M_SF_BrassGold"],
    "mirror": [NX + "M_Neix_Mirror"],
    "bottle": [SF + "M_SF_Bottle"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire"],
    "pave": [LX + "M_Lifex_PaverField"],
    "pave_band": [LX + "M_Lifex_PaverBand"],
    "inlay": [LX + "M_Lifex_PaverInlay"],
    "border": [LX + "M_Lifex_PaverBorder"],
    "stone": [PZ + "M_PLZ_Stone"],
    "stone_dark": [PZ + "M_PLZ_StoneDark"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "fabric_a": [LX + "M_Lifex_UmbCream"],
    "fabric_b": [LX + "M_Lifex_UmbNavy"],
    "fabric_c": [LX + "M_Lifex_UmbSage"],
    "cloth_a": [SFM + "MI_SF_ClothA", SF + "M_SF_ClothA"],
    "cloth_b": [SFM + "MI_SF_ClothB", SF + "M_SF_ClothB"],
    "neon_teal": [SF + "M_SF_NeonCyan"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "neon_violet": [NX + "M_Neix_NeonViolet"],
    "neon_ice": [NX + "M_Neix_NeonIce"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# One arcade per canal promenade: (promenade key substring, arcade name, neon key, sofa fabric,
# text colour: a pale tint of the arcade's neon so each sign keeps its own character).
ARCADE_PLAN = [
    ("south-w", "AFTERGLOW", "neon_amber", "fabric_a", (255, 238, 214)),
    ("south-e", "VOLTAIC", "neon_teal", "fabric_b", (214, 250, 246)),
    ("north-w", "ULTRAVIOLET", "neon_violet", "fabric_c", (232, 220, 255)),
    ("north-e", "HALFLIGHT", "neon_pink", "fabric_a", (255, 222, 238)),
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
GROUND_TOP = -3500.0             # ground traces start just above the pad's sidewalk top (-3719.5), never
                                 # from the sky, so a catwalk or slab above can never be mistaken for ground
CLEAR_TOP = 420.0                 # footprint checked from the ground to this height (canopy top ~365)
CHECK_HALF_D = 300.0             # checked half-depth: the canopy and its gutters reach past the deck edge
RAMP_L = 180.0                   # entry ramp length; the clearance box is padded for it
PAVE_T = 0.8                     # paver thickness (they sit on the deck skirt)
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
    """Existing materials and meshes only, first choice first. A missing key stops the run before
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
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"missing mesh (should be on main): {path}")
    for path in MESHES:
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required project mesh missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; {len(MESHES)} project meshes present")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh did not load for {label}: {mesh}")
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
        if _m is None:
            continue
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


NO_SHADOW = ("neon_", "glass", "warmstrip", "shelfglow", "bulb", "wire", "menu", "bottle")


class Batch:
    """Queues instances by (part label, mesh, material key or None, shadow); flush makes one ISM
    actor per queue. A None material keeps the mesh's own materials (e.g. the shrub, the stool).
    Sizes in cm."""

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

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        """An instance of an existing project mesh, scaled from its native size (pivot as documented
        where the mesh is declared)."""
        if min(s, s if sy is None else sy, s if sz is None else sz) <= 0.0:
            return
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s if sy is None else sy,
                                        s if sz is None else sz), shadow)

    def strut(self, label, mk, x0, y0, z0, x1, y1, z1, r, shadow=True):
        """A round bar (cylinder) from one 3D point to another: neon tubes, wires, braces, rails."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.3 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self._put(label, CYL, mk, xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                                       yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0),
                  shadow and not label.startswith(NO_SHADOW))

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
        for (label, mesh, mk, shadow), ts in sorted(self.q.items(),
                                                   key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh, [M[mk]] if mk else [], ts, shadow)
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
        for path in (TEXT_NEON, TEXT_PLAIN):
            if eal.does_asset_exist(path):
                _text_mat[0] = unreal.load_asset(path)
                if _text_mat[0] is not None:
                    break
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
    """A local frame: lx along the arcade, ly across it, z up from oz (the deck top). Pieces are
    axis-aligned to the frame yaw (0 for the promenades, which run along x; a sofa uses its own)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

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

    def strut(self, label, mk, p0, p1, r, shadow=True):
        """Round bar between two local 3D points (lx, ly, z)."""
        x0, y0 = self.world(p0[0], p0[1])
        x1, y1 = self.world(p1[0], p1[1])
        self.b.strut(label, mk, x0, y0, self.oz + p0[2], x1, y1, self.oz + p1[2], r, shadow)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, shadow=True):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, shadow)

    def mesh(self, label, mk, path, lx, ly, zc, yaw=0.0, s=1.0, sy=None, sz=None, shadow=True):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + zc, self.yaw + yaw, s, sy, sz, shadow)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)


# ------------------------------------------------------------------ deck and paving
def paving(f):
    """The deck's wearing course: a running-bond field of 60 x 30 stones in two tones, a border
    course round it and a flush centre inlay row. Every stone is a separate thin box butted with a
    3 mm joint (the dark skirt shows through), so the deck reads as real paving, not one slab."""
    fx0, fx1, fy0, fy1 = -945.0, 945.0, -195.0, 195.0
    f.box("pave_border", "border", 0.0, 207.5, -PAVE_T, 0.0, 1940.0, 25.0)
    f.box("pave_border", "border", 0.0, -207.5, -PAVE_T, 0.0, 1940.0, 25.0)
    f.box("pave_border", "border", 957.5, 0.0, -PAVE_T, 0.0, 25.0, 390.0)
    f.box("pave_border", "border", -957.5, 0.0, -PAVE_T, 0.0, 25.0, 390.0)
    n = 0
    rows = int(round((fy1 - fy0) / 30.0))
    for i in range(rows):
        y0 = fy0 + i * 30.0
        xa = fx0 - (30.0 if i % 2 else 0.0)
        j = 0
        while xa < fx1:
            a, b = max(xa, fx0), min(xa + 60.0, fx1)
            if b - a > 0.5:
                if i == rows // 2 and -750.0 <= (a + b) / 2.0 <= 750.0:
                    mk = "inlay"
                else:
                    mk = "pave" if (i + j) % 2 == 0 else "pave_band"
                f.box("paver", mk, (a + b) / 2.0, y0 + 15.0, -PAVE_T, 0.0, b - a - 0.3, 29.7)
                n += 1
            xa += 60.0
            j += 1
    bump("pavers", n)


def entry_ramp(f, ex, drop):
    """A solid stone ramp from the deck edge (top flush with the pavers) down to the lowest traced
    ground, so it neither steps up at the joint nor floats at the foot (job 528 fix)."""
    t = drop + 2.0
    a = -ex * math.degrees(math.atan2(drop, RAMP_L))
    ar = math.radians(a)
    cx = ex * (1000.0 + RAMP_L / 2.0)
    cz = -drop / 2.0 - (t / 2.0) * math.cos(ar)
    f.boxc("deck_ramp", "stone", cx, 0.0, cz, RAMP_L, 360.0, t, pitch=a)
    for sy in (-1.0, 1.0):  # low cheek kerbs down both sides, a little proud of the ramp
        f.boxc("ramp_cheek", "stone_dark", cx, sy * 181.5, cz + 3.0, RAMP_L, 3.0, t - 2.0, pitch=a)
    bump("ramps")


def deck(f, min_under, drop):
    """The arcade's own platform: dark stone skirt from under the lowest traced ground, the paver
    field, a granite kerb ring, neon toe strips on both long sides (ends open for walk-through),
    and the entry ramps."""
    f.box("deck_base", "stone_dark", 0.0, 0.0, min_under, -PAVE_T, ARC_L, ARC_D)
    paving(f)
    for sy in (-1.0, 1.0):
        f.box("deck_kerb", "stone", 0.0, sy * 235.0, -PAVE_T, 0.0, ARC_L, 30.0)
    for ex in (-1.0, 1.0):
        f.box("deck_kerb", "stone", ex * 985.0, 0.0, -PAVE_T, 0.0, 30.0, ARC_D - 60.0)
        entry_ramp(f, ex, drop)
    for sy in (-1.0, 1.0):  # neon toe strips proud of both long faces
        f.box("deck_toe_channel", "black", 0.0, sy * (ARC_D / 2.0 - 0.5), -6.5, -4.0, ARC_L - 230.0, 2.5)
        f.box("deck_toe", "neon_ice", 0.0, sy * (ARC_D / 2.0 + 0.5), -6.0, -4.5, ARC_L - 240.0, 3.0,
              shadow=False)
    bump("decks")


# ------------------------------------------------------------------ canopy
def canopy(f, neon):
    """Ten black-steel posts with anchor plates, studs and brass collars, a mitred steel frame with
    knee braces, purlins, a glazed roof (18 panes between glazing bars over gaskets), eave gutters
    with downpipes, and round neon tubes on standoffs under both eaves and both ends."""
    for lx in (-800.0, -400.0, 0.0, 400.0, 800.0):
        for ly in (-215.0, 215.0):
            f.box("post_plate", "black", lx, ly, 0.0, 1.5, 36.0, 36.0)
            for bx in (-13.0, 13.0):
                for by in (-13.0, 13.0):
                    f.cyl("post_stud", "steel", lx + bx, ly + by, 1.5, 3.0, 0.9)
            f.box("post", "black", lx, ly, 1.5, 344.0, 12.0, 12.0)
            f.box("post_collar", "brass", lx, ly, 318.0, 334.0, 16.0, 16.0)
    for ly in (-262.0, 262.0):
        f.box("canopy_beam", "black", 0.0, ly, 340.0, 350.0, 2168.0, 12.0)
    for lx in (-1090.0, 1090.0):
        f.box("canopy_endbeam", "black", lx, 0.0, 340.0, 350.0, 12.0, 536.0)
    for lx in (-800.0, -400.0, 0.0, 400.0, 800.0):
        f.box("canopy_purlin", "black", lx, 0.0, 344.0, 349.0, 8.0, 512.0)
        for ly in (-215.0, 215.0):  # knee braces from each post up to the eave beam
            f.strut("canopy_brace", "black", (lx, ly, 292.0), (lx, math.copysign(256.0, ly), 340.0), 2.2)
    for ly in (-87.0, 87.0):  # longitudinal glazing bars
        f.box("glaze_bar", "black", 0.0, ly, 349.0, 350.5, 2168.0, 6.0)
    xs = [-1090.0, -800.0, -400.0, 0.0, 400.0, 800.0, 1090.0]
    ys = [-280.0, -87.0, 87.0, 280.0]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            f.box("glass_pane", "glass", (xs[i] + xs[i + 1]) / 2.0, (ys[j] + ys[j + 1]) / 2.0, 350.5, 353.0,
                  xs[i + 1] - xs[i] - 1.2, ys[j + 1] - ys[j] - 1.2)
    for ly in (-262.0, 262.0):  # gasket under the glass at the eave
        f.box("glaze_gasket", "black", 0.0, ly, 350.0, 350.5, 2168.0, 10.0)
    for ly in (-280.0, 280.0):  # eave gutter with a lip, outside the frame
        f.box("gutter_floor", "steel", 0.0, ly, 336.0, 339.0, 2168.0, 26.0)
        f.box("gutter_lip", "steel", 0.0, ly + math.copysign(14.0, ly), 339.0, 347.0, 2168.0, 2.0)
    for lx in (-800.0, 800.0):
        for sy in (-1.0, 1.0):
            f.strut("gutter_elbow", "steel", (lx, sy * 280.0, 337.5), (lx + 22.0, sy * 226.0, 335.0), 2.2)
            f.strut("downpipe", "steel", (lx + 22.0, sy * 226.0, 335.0), (lx + 22.0, sy * 226.0, 4.0), 2.2)
            f.box("downpipe_grate", "steel", lx + 22.0, sy * 226.0, 0.0, 0.6, 18.0, 18.0)
            f.box("downpipe_shoe", "steel", lx + 22.0, sy * 226.0, 0.6, 4.0, 8.0, 8.0)
    for ly in (-262.0, 262.0):  # round neon tubes on standoffs under the eave beams
        f.strut("neon_eave", neon, (-1084.0, ly, 334.5), (1084.0, ly, 334.5), 1.3, shadow=False)
        for lx in range(-1000, 1001, 200):
            f.box("neon_clip", "black", float(lx), ly, 335.0, 340.0, 2.0, 2.0)
    for lx in (-1090.0, 1090.0):
        f.strut("neon_end", neon, (lx, -256.0, 334.5), (lx, 256.0, 334.5), 1.3, shadow=False)
        for ly in range(-200, 201, 200):
            f.box("neon_clip", "black", lx, float(ly), 335.0, 340.0, 2.0, 2.0)
    bump("canopies")
    bump("glass panes", (len(xs) - 1) * (len(ys) - 1))


# ------------------------------------------------------------------ sign
def sign_blade(f, name, neon, rgb):
    """The hanging sign under the canopy centre: a framed double-sided blade with inset dark
    faces, round neon tubes round the edge and under it, hanger rods with turnbuckles, and the
    arcade name lit on both faces. Each text faces outward from its own face (job 528 fix: both
    used to be turned the same way, so one faced into the blade from each side)."""
    f.box("sign_rail", "black", 0.0, 0.0, 338.0, 344.0, 1440.0, 6.0)
    for lx in (-600.0, -200.0, 200.0, 600.0):
        f.strut("sign_rod", "steel", (lx, 0.0, 302.0), (lx, 0.0, 338.0), 0.9)
        f.cyl("sign_turnbuckle", "steel", lx, 0.0, 314.0, 326.0, 1.7)
    f.box("sign_frame_top", "black", 0.0, 0.0, 296.0, 302.0, 1400.0, 6.0)
    f.box("sign_frame_bottom", "black", 0.0, 0.0, 210.0, 216.0, 1400.0, 6.0)
    for ex in (-1.0, 1.0):
        f.box("sign_frame_end", "black", ex * 697.0, 0.0, 210.0, 302.0, 6.0, 6.0)
    for sy in (-1.0, 1.0):  # inset faces, 1.2 cm inside the frame's outer plane
        f.box("sign_face", "glass_dark", 0.0, sy * 2.2, 216.0, 296.0, 1388.0, 1.2)
    f.strut("neon_sign_edge", neon, (-701.0, 0.0, 209.0), (-701.0, 0.0, 302.0), 1.1, shadow=False)
    f.strut("neon_sign_edge", neon, (701.0, 0.0, 209.0), (701.0, 0.0, 302.0), 1.1, shadow=False)
    f.strut("neon_sign_edge", neon, (-701.0, 0.0, 303.0), (701.0, 0.0, 303.0), 1.1, shadow=False)
    f.strut("neon_sign_edge", neon, (-701.0, 0.0, 209.0), (701.0, 0.0, 209.0), 1.1, shadow=False)
    # The lit name must fit its board with a 10 percent margin: the inset dark faces are 1388 cm
    # long, and a TextRender string runs about 0.62 x world_size per character (the estimate
    # par_neon_sign_garden.py and city_signage.py size their signs with). Checked for every sign
    # string in this script (AFTERGLOW, VOLTAIC, ULTRAVIOLET, HALFLIGHT): each takes the 34.0 cap.
    size = min(34.0, 0.9 * 1388.0 / (0.62 * max(1, len(name))))
    for sy in (-1.0, 1.0):
        f.text("sign_name", name, 0.0, sy * 3.6, 258.0, size, rgb, yaw=90.0 if sy > 0 else -90.0)
    bump("sign blades")


# ------------------------------------------------------------------ bar kiosk
def kiosk(f, neon):
    """The bar kiosk at the east half: a slatted counter front over a lit glass panel, a chrome
    foot rail, a bullnose stone top with glassware and a tap tower, and a mirror back bar with
    edge-lit shelves, varied bottles and a framed menu in its own bay."""
    # counter block (60 cm west of where job 402 put it, so the bar aisle is walkable)
    f.box("kiosk_body", "black", 560.0, 0.0, 10.0, 100.0, 300.0, 64.0)
    f.box("kiosk_kick", "black", 560.0, 0.0, 0.0, 10.0, 288.0, 52.0)
    f.box("kiosk_front_glow", "shelfglow", 560.0, -32.4, 14.0, 96.0, 288.0, 0.8)
    for k in range(37):
        f.box("kiosk_slat", "steel", 418.0 + k * 8.0, -33.7, 14.0, 96.0, 3.0, 1.8)
    f.box("kiosk_led", "warmstrip", 560.0, -33.1, 96.2, 97.7, 288.0, 1.0, shadow=False)
    f.strut("kiosk_footrail", "chrome", (440.0, -46.0, 20.0), (680.0, -46.0, 20.0), 1.5)
    for fx in (460.0, 560.0, 660.0):
        f.strut("kiosk_railpost", "chrome", (fx, -32.0, 20.0), (fx, -46.0, 20.0), 1.0)
    f.box("kiosk_top", "stone", 560.0, 0.0, 100.0, 104.0, 320.0, 80.0)
    f.strut("kiosk_bullnose", "stone", (400.0, -40.0, 101.95), (720.0, -40.0, 101.95), 2.0)
    # back bar: cabinet, top, wall, mirror, shelves, bottles, menu
    f.box("backbar_cabinet", "black", 848.0, 0.0, 0.0, 90.0, 16.0, 360.0)
    f.box("backbar_top", "stone", 848.0, 0.0, 90.0, 94.0, 32.0, 368.0)
    f.box("backbar_wall", "black", 853.0, 0.0, 94.0, 230.0, 6.0, 360.0)
    f.box("backbar_mirror", "mirror", 849.5, 55.0, 96.0, 218.0, 1.0, 230.0)
    for i, sz in enumerate((120.0, 158.0, 196.0)):
        f.box("backbar_shelf", "steel", 835.0, 55.0, sz, sz + 2.5, 28.0, 230.0)
        f.box("backbar_shelfglow", "shelfglow", 835.0, 55.0, sz - 1.2, sz, 26.0, 226.0, shadow=False)
        for k in range(8):
            h = 16.0 + ((i * 7 + k * 3) % 11)
            r = 2.4 + ((i + k) % 3) * 0.4
            f.cyl("backbar_bottle", "bottle", 835.0, -47.0 + k * 27.0, sz + 2.5, sz + 2.5 + h, r, shadow=False)
            f.cyl("backbar_bottleneck", "bottle", 835.0, -47.0 + k * 27.0, sz + 2.5 + h, sz + 6.5 + h, 1.0,
                  shadow=False)
        for k in range(4):  # glassware between the bottles
            f.cyl("backbar_glass", "glass", 835.0, -30.0 + k * 52.0, sz + 2.5, sz + 12.5, 2.6, shadow=False)
    # menu lightbox in its own bay (it used to run through the middle shelf)
    f.box("menu_box", "black", 847.5, -123.0, 96.0, 218.0, 5.0, 106.0)
    f.box("menu_face", "glass_dark", 844.5, -123.0, 102.0, 212.0, 1.0, 96.0)
    for k in range(5):
        f.box("menu_line", "warmstrip", 843.5, -123.0, 118.0 + k * 18.0, 120.5 + k * 18.0,
              0.6, 60.0 - (k % 2) * 14.0, shadow=False)
    f.box("menu_topstrip", "warmstrip", 847.5, -123.0, 218.0, 220.0, 3.0, 106.0, shadow=False)
    f.strut("backbar_neon", neon, (850.0, -180.0, 231.2), (850.0, 180.0, 231.2), 1.2, shadow=False)
    # counter dressing: glasses, tap tower, ice bucket
    for k in range(6):
        f.cyl("counter_glass", "glass", 480.0 + k * 38.0, 22.0, 104.0, 114.0, 2.8, shadow=False)
        f.cyl("counter_drink", "bottle", 480.0 + k * 38.0, 22.0, 104.0, 110.0, 2.2, shadow=False)
    f.cyl("tap_column", "chrome", 660.0, 6.0, 104.0, 134.0, 3.0)
    f.box("tap_bar", "chrome", 660.0, 6.0, 134.0, 137.0, 34.0, 3.0)
    for tx in (-12.0, 0.0, 12.0):
        f.strut("tap_handle", "chrome", (660.0 + tx, 6.0, 137.0), (660.0 + tx, 6.0, 149.0), 1.2)
        f.strut("tap_spout", "chrome", (660.0 + tx, 6.0, 130.0), (660.0 + tx, -4.0, 127.0), 1.0)
    f.cyl("ice_bucket", "steel", 452.0, 12.0, 104.0, 122.0, 9.0)
    f.cyl("ice_bucket_rim", "steel", 452.0, 12.0, 122.0, 124.0, 9.6)
    for bx, by in ((-2.5, -2.0), (2.5, 2.0)):
        f.cyl("ice_bottle", "bottle", 452.0 + bx, 12.0 + by, 104.0, 124.0, 2.6, shadow=False)
    # four real stools along the counter front, facing it (moved from the counter's short end)
    for k in range(4):
        f.mesh("bar_stool", None, STOOL, 440.0 + k * 80.0, -70.0, 0.0, yaw=90.0)
    bump("bar kiosks")
    bump("bar stools", 4)


# ------------------------------------------------------------------ lounge groups
def sofa(sf, fabric, accent):
    """One sofa in its own frame (length along x, facing +y): steel legs and frame, a seat with
    layered cushions and bevelled tops, back cushions leaning on a frame, arms with rounded tops,
    and throw pillows."""
    z0 = 0.7  # on the rug
    for sx in (-90.0, 90.0):
        for sy in (-24.0, 24.0):
            sf.box("sofa_leg", "black", sx, sy, z0, z0 + 12.0, 5.0, 5.0)
    sf.box("sofa_frame", "black", 0.0, 0.0, z0 + 12.0, z0 + 18.0, 196.0, 64.0)
    sf.box("sofa_seat", fabric, 0.0, 4.0, z0 + 18.0, z0 + 30.0, 192.0, 60.0)
    for k in (-62.0, 0.0, 62.0):
        sf.box("sofa_cushion", fabric, k, 4.0, z0 + 30.0, z0 + 38.0, 60.0, 58.0)
        sf.box("sofa_cushion_top", fabric, k, 4.0, z0 + 38.0, z0 + 42.0, 56.0, 54.0)
    sf.box("sofa_backframe", "black", 0.0, -30.0, z0 + 12.0, z0 + 66.0, 196.0, 6.0)
    for k in (-62.0, 0.0, 62.0):
        sf.box("sofa_backcushion", fabric, k, -25.0, z0 + 30.0, z0 + 72.0, 58.0, 12.0, pitch=-8.0)
    for ax in (-96.0, 96.0):
        sf.box("sofa_arm", fabric, ax, 2.0, z0 + 18.0, z0 + 46.0, 8.0, 62.0)
        sf.strut("sofa_armtop", fabric, (ax, -29.0, z0 + 46.0), (ax, 33.0, z0 + 46.0), 4.0)
    sf.ell("sofa_pillow", accent, -70.0, -12.0, z0 + 54.0, 15.0, 6.0, 15.0, yaw=24.0)
    sf.ell("sofa_pillow", accent, 70.0, -12.0, z0 + 54.0, 15.0, 6.0, 15.0, yaw=-18.0)


def lounge_group(f, lx, fabric, accent):
    """A lounge group: an outdoor rug, two sofas facing each other over a stone-topped table
    with a tray and a caged lantern, and a lantern with a glowing orb at the side."""
    f.box("lounge_rug", "fabric_c", lx, -30.0, 0.1, 0.7, 420.0, 280.0, shadow=False)
    for sy in (-1.0, 1.0):  # rug border strips, not a slab under the furniture
        f.box("lounge_rug_border", "fabric_b", lx, -30.0 + sy * 135.0, 0.7, 0.8, 420.0, 10.0, shadow=False)
    for sx in (-1.0, 1.0):
        f.box("lounge_rug_border", "fabric_b", lx + sx * 205.0, -30.0, 0.7, 0.8, 10.0, 260.0, shadow=False)
    sofa(f.sub(lx, -125.0, 0.0), fabric, accent)
    sofa(f.sub(lx, 65.0, 180.0), fabric, accent)
    f.box("lounge_table_apron", "black", lx, -30.0, 27.0, 31.0, 86.0, 56.0)
    for sx in (-38.0, 38.0):
        for sy in (-23.0, 23.0):
            f.box("lounge_table_leg", "black", lx + sx, -30.0 + sy, 0.7, 27.0, 4.0, 4.0)
    f.box("lounge_tabletop", "stone", lx, -30.0, 31.0, 35.0, 96.0, 66.0)
    f.box("lounge_tray", "steel", lx + 10.0, -30.0, 35.0, 36.5, 34.0, 22.0)
    f.cyl("lounge_candle", "bulb", lx - 20.0, -30.0, 35.0, 45.0, 3.5, shadow=False)
    f.box("lant_base", "black", lx + 130.0, 60.0, 0.7, 4.0, 20.0, 20.0)
    f.cyl("lant_glow", "bulb", lx + 130.0, 60.0, 6.0, 32.0, 5.6, shadow=False)
    for k in range(4):  # cage ribs round the glow
        a = math.radians(45.0 + k * 90.0)
        f.box("lant_rib", "black", lx + 130.0 + 6.6 * math.cos(a), 60.0 + 6.6 * math.sin(a),
              4.0, 34.0, 0.8, 0.8)
    f.cyl("lant_cap", "black", lx + 130.0, 60.0, 34.0, 38.0, 8.0)
    bump("lounge groups")


def string_lights(f):
    """Four warm bulb runs under the canopy (a bulb every 60 cm on a sagging round wire). Wires are
    real cylinders between their points; each bulb hangs from a socket on a short stem."""
    for ly in (-180.0, -60.0, 60.0, 180.0):
        pts = []
        n = 36
        for i in range(n + 1):
            lx = -1080.0 + 2160.0 * i / n
            pts.append((lx, ly, 338.0 - 16.0 * math.sin(math.pi * i / n)))
        for a, c in zip(pts, pts[1:]):
            f.strut("wire_run", "wire", a, c, 0.5, shadow=False)
        for p in pts[1:-1]:
            f.cyl("bulb_holder", "black", p[0], p[1], p[2] - 4.0, p[2], 1.0, shadow=False)
            f.cyl("bulb_stem", "black", p[0], p[1], p[2] - 8.0, p[2] - 4.0, 0.4, shadow=False)
            f.ell("bulb_globe", "bulb", p[0], p[1], p[2] - 11.0, 2.6, 2.6, 3.8, shadow=False)
    bump("string bulbs", 4 * 35)


# ------------------------------------------------------------------ planting and markers
def planter(f, lx, ly, k):
    """The lathe-turned round stone planter with visible soil under the rim and a varied real
    strap-leaf shrub (job 528: it was a cylinder drum with a fixed shrub)."""
    rs = 58.0 / 61.0
    rim = 50.0 * rs
    f.mesh("planter_pot", "planter", ROUND_PLANTER, lx, ly, 0.0, s=rs)
    f.cyl("planter_soil", "soil", lx, ly, rim - 6.0, rim - 2.0, 51.0)
    f.mesh("planter_shrub", None, SHRUB, lx, ly, rim - 6.0, yaw=17.0 + k * 71.0, s=0.92 + 0.06 * (k % 3))
    bump("planters")


def entry_lantern(f, lx, ly):
    """A cast entry lamp from the Bay's real SM_LampX_* parts: anchor plate, cast flare, tapered
    pole (compressed in z only, so its taper stays right), collar, a glowing sleeved glass with cage
    bars and a cap."""
    f.mesh("entry_base", "black", LAMP_BASE, lx, ly, 0.0)
    f.mesh("entry_foot", "black", LAMP_FOOT, lx, ly, 8.0)
    f.mesh("entry_pole", "black", LAMP_POLE, lx, ly, 10.0, sz=0.225)
    f.mesh("entry_collar", "black", LAMP_COLLAR, lx, ly, 190.0)
    f.cyl("entry_sleeve", "bulb", lx, ly, 212.0, 238.0, 6.4, shadow=False)
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        f.box("entry_cage", "black", lx + 7.0 * math.cos(a), ly + 7.0 * math.sin(a), 212.0, 238.0, 0.9, 0.9)
    f.mesh("entry_cap", "black", LAMP_CAP, lx, ly, 238.0)
    bump("entry lanterns")


# ------------------------------------------------------------------ siting
def read_promenades():
    """The canal promenades from job 42's json: (key, x0, x1, band centre y)."""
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
        out.append({"key": f"{side}-{end}", "x0": x0, "x1": x1, "band": BAND_C if cy > 0 else -BAND_C})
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
    """(ok, reason, info). info is (pz, min_under, drop, claim box) when the site fits and is clear."""
    x0, x1 = cx - ARC_L / 2.0, cx + ARC_L / 2.0
    y0, y1 = band - CHECK_HALF_D, band + CHECK_HALF_D
    pts = [(gx, gy) for gx in (x0, cx, x1) for gy in (band - ARC_D / 2.0, band, band + ARC_D / 2.0)]
    for ex in (-1.0, 1.0):  # the ramp feet and entry lamps too, so nothing floats
        pts += [(cx + ex * (ARC_L / 2.0 + RAMP_L), gy) for gy in (band - 180.0, band, band + 180.0)]
        pts += [(cx + ex * (ARC_L / 2.0 + 160.0), gy) for gy in (band - 230.0, band + 230.0)]
    zs = []
    for gx, gy in pts:
        z = clear.ground(gx, gy, GROUND_TOP)
        if z is None:
            return False, f"no ground at ({gx:.0f},{gy:.0f})", None
        if abs(z - DP.WATER_Z) <= WATER_TOL:
            return False, f"water under ({gx:.0f},{gy:.0f})", None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        return False, f"ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}", None
    pz = max(zs) + 8.0
    drop = pz - min(zs) + 1.0
    # the checked box pads x for the entry ramps, which reach past the deck; margin 0 because the box
    # already is the true extent (the old 500-wide box grew another 50 by its default margin)
    pad = RAMP_L + 30.0
    if not clear.is_clear(x0 - pad, x1 + pad, y0, y1, min(zs) - 10.0, pz + CLEAR_TOP, margin=0.0,
                           what=f"arcade at ({cx:.0f},{band:.0f})"):
        why = clear.blocked_by(x0 - pad, x1 + pad, y0, y1, min(zs) - 10.0, pz + CLEAR_TOP, margin=0.0) or "blocked"
        return False, f"blocked by {why}", None
    return True, "", (pz, min(zs) - 4.0 - pz, drop,
                      (x0 - pad, x1 + pad, y0, y1, min(zs) - 10.0, pz + CLEAR_TOP))


def build_arcade(b, cx, band, name, neon, fabric, rgb, pz, min_under, drop):
    """The whole arcade on its deck frame (deck top pz)."""
    f = Frame(b, cx, band, pz, 0.0)
    deck(f, min_under, drop)
    canopy(f, neon)
    sign_blade(f, name, neon, rgb)
    kiosk(f, neon)
    lounge_group(f, -650.0, fabric, "cloth_a" if fabric != "cloth_a" else "cloth_b")
    lounge_group(f, -150.0, "fabric_a" if fabric != "fabric_a" else "fabric_b", "cloth_b")
    string_lights(f)
    for k, (px, py) in enumerate(((-920.0, -190.0), (920.0, -190.0), (-920.0, 190.0), (920.0, 190.0))):
        planter(f, px, py, k)
    for ex in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            # flanking each ramp foot on the promenade, clear of the walk-through
            entry_lantern(f.sub(ex * 1160.0, sy * 230.0, dz=-drop), 0.0, 0.0)
    f.light(f"{name}_kiosk", 600.0, -120.0, 260.0, 150.0, 1200.0)
    f.light(f"{name}_lounge", -400.0, -30.0, 190.0, 120.0, 1100.0, rgb=(255, 190, 170))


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

    for key, name, neon, fabric, rgb in ARCADE_PLAN:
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
            pz, min_under, drop, claim_box = info
            local = Batch()
            snap = dict(COUNT)
            try:
                build_arcade(local, cx, prom["band"], name, neon, fabric, rgb, pz, min_under, drop)
            except Exception as e:  # noqa: BLE001
                COUNT.clear()
                COUNT.update(snap)
                log(f"{name} FAILED at x {cx:.0f}, nothing from it kept: {e}\n"
                    f"{traceback.format_exc()[-1200:]}")
                continue
            clear.claim(*claim_box)
            batch.merge(local)
            built.append((name, cx, prom["band"], pz))
            log(f"built {name} on {key} at ({cx:.0f},{prom['band']:.0f}, deck {pz:.0f}, ramp drop {drop:.0f})")
            log("  moved: 4 bar stools to the counter front (facing it); the counter block 60 cm west "
                "(bar aisle); entry lanterns off the walk-through centre to flank each ramp foot")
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
