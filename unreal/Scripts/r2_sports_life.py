"""r2_sports_life: job 144 of the office swarm, the Sports Quarter's street life (ring 2).

SWARM.md job table, row 144, word for word:
"Sports Quarter street life: fan plazas, ticket kiosks, team-colour banners (invented teams), bike racks,
food carts"

SWARM.md, "Ring 2 life (143-150, Dec 13)", word for word (the rules that bind this job):
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress
around them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and
moving cars (149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

Where: the Sports Quarter, ring 2 southwest, columns E-I x rows S7-S8 (outskirts_plan.DISTRICTS_RING2["sports"]):
the ten 90 m blocks job 114 (r2_sports.py) builds in, found at run time with city_clear.Clearance. Every piece
stays inside a block, LINE_KEEP inside the block line, so job 112's streets, sidewalks, kerbs, crossings and lamps
stay clear and nothing stands on asphalt.

What it builds (label prefix sptl_, folder City/Ring2/Sports/Life; engine shapes and existing materials only, no
new assets, no new materials):
  fan plazas: a stone-paved plaza with a lit orb monument on a granite base in team-colour panels, benches facing
      it, planter beds, a bistro table, two team banners and a string of warm bulbs across;
  ticket kiosks: a lit booth: stone foot, dark metal frame, warm glass ticket window over a counter, canopy,
      "TICKETS" sign band, a fixture board on the side, brass queue posts with a rope, a bin;
  team-colour banners: slim black posts, a crossbar and a hanging cloth in an invented team's colours (Harbour
      Comets, Southbank Forge, Meridian Kings, Tidewater Nine, Copper Line FC, Saltmarsh Rovers), a crest disc,
      trim and the team name on a small plaque;
  bike racks: a stone strip with a row of black staples and painted bikes in team colours;
  food carts: a painted two-wheel cart with a lit serving hatch, a striped awning, an invented name on its sign
      band, a counter, a menu A-board, stools and a bin.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with sptl_, and nothing else. It never
  moves, rotates, rescales, re-materials, hides or edits any existing actor. Its "Removes" is nothing and its hide
  list is empty: it hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint and full height) and
  claimed after. A spot with no ground, ground varying too much under a pad, or something in the way is skipped
  and logged. Job 112's streets and job 114's buildings are in the level when this runs, so it dresses around them.
- Ground comes from Clearance.ground() traces, never a guess; a spot with no ground is logged and skipped.
- Pieces stay LINE_KEEP (60 cm) inside the block line. Nothing is placed on asphalt.
- A block whose builder fails is logged with its traceback and its partial pieces dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 114 r2_sports):
    py "Scripts/r2_sports_life.py"
Log: r2_sports_life.txt next to this script.

Dec 13 photoreal pass (job 181 `pass_r2_sports_life`, same prefix `sptl_`, same folder
`City/Ring2/Sports/Life`, edits this script in place: real thickness and materials, lit glass, no browns,
no people). Nothing moves except the logged fixes below; every block keeps its use, footprint and height.
What changed, on top of where each piece already stands:
- fix 168 (open fix job, folded in here): the fan-plaza bulb wire endpoints only translated with the plaza,
  so on a turned plaza the wire floated away from the bulbs; both endpoints now go through the frame helper
  (`f.seg`), which rotates them like the bulbs.
- three silently-dropped pieces restored (their z spans were inverted, so `Batch.box` dropped them and the
  detail never appeared): the banner's diagonal sash, the kiosk fixture board's four lines, and the food
  cart menu board's four lines.
- the kiosk gets a warm interior light over the counter, so its glass front reads lit at night like the
  cart hatch; the cart's lit hatch backing doubles to 4 cm so it reads as a lit room through the glass.
- the banner name shrinks to fit its plaque (14-16 invented-team names overflowed the 62 cm plaque at 7 cm
  letters); the plaque widens to 72 cm and the letters sit 1 cm proud of its face.
- coplanar and embedded bits seated: the monument plaque stands 0.5 cm off the base face (its back was
  exactly coplanar), the monument uplights move inside the cap edge, the bench back posts run 2 cm into the
  seat frame, the planter flowers sit on the lip top instead of inside it, and the cart flag thins to cloth
  thickness.
Palette check: pale stone, granite, dark metal, brushed steel, brass trim, glass and team colours only; no
brown facades, awnings or furniture (brass and gold are metal/paint trim, not brown surfaces).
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

P = "sptl_"
FOLDER = "City/Ring2/Sports/Life"
THEME = "sports"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PL = "/Game/City/Plazas/"
PK = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
RF = "/Game/City/Rooftops/"
SG = "/Game/City/Signage/"

# Existing materials only, first choice first, every path checked on main. A key with no loadable path stops the
# run before anything is destroyed (RULES checklist item 8: every asset path must exist).
MATS = {
    "pavers": [LX + "M_Lifex_PaverField", RB + "M_RB_Pavers"],
    "paver_band": [LX + "M_Lifex_PaverBand", PL + "M_PLZ_StoneDark"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "granite": [RB + "M_RB_PathGranite", PL + "M_PLZ_StoneDark"],
    "darkstone": [PL + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "black": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "darkmetal": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", RB + "M_RB_Lantern"],
    "glass": [SF + "MI_SF_Glass", RF + "M_Roof_Glass"],
    "int_warm": [SF + "MI_SF_Panel_upper", SF + "MI_SF_Panel_restaurant"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "glowwarm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glowwhite": [SG + "M_SGN_GlowWhite", LX + "M_Lifex_BulbWarm"],
    "lens": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "shrub": [PK + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "tabletop": [LX + "M_Lifex_TableTop", PL + "M_PLZ_White"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "umb_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbCream"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "paint_white": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_white"],
    "paint_black": [TR + "M_Traf_Paint_nero", TR + "M_Traf_Paint_black"],
    "paint_silver": [TR + "M_Traf_Paint_argento", TR + "M_Traf_Paint_silver"],
    "paint_navy": [TR + "M_Traf_Paint_navy", TR + "M_Traf_Paint_blue"],
    "paint_blue": [TR + "M_Traf_Paint_blue", TR + "M_Traf_Paint_navy"],
    "paint_red": [TR + "M_Traf_Paint_red", TR + "M_Traf_Paint_rosso"],
    "paint_orange": [TR + "M_Traf_Paint_arancio", TR + "M_Traf_Paint_red"],
    "paint_green": [TR + "M_Traf_Paint_green", TR + "M_Traf_Paint_verde"],
    "paint_verde": [TR + "M_Traf_Paint_verde", TR + "M_Traf_Paint_green"],
    "paint_gold": [TR + "M_Traf_Paint_champagne", TR + "M_Traf_Paint_sand"],
    "paint_perla": [TR + "M_Traf_Paint_perla", TR + "M_Traf_Paint_white"],
    "cloth_navy": [LX + "M_Lifex_UmbNavy", TR + "M_Traf_Paint_navy"],
    "cloth_cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "cloth_red": [LX + "M_Lifex_AwningRed", SF + "MI_SF_AwningRed"],
    "cloth_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningGreen"],
    "cloth_sage": [LX + "M_Lifex_UmbSage", PL + "M_PLZ_Shrub"],
}

# Invented teams only (never a real club). a/b: cloth colours, p: a paint for hard parts, c: trim/crest.
TEAMS = [
    {"name": "HARBOUR COMETS", "a": "cloth_navy", "b": "cloth_cream", "p": "paint_navy", "c": "steel"},
    {"name": "SOUTHBANK FORGE", "a": "paint_orange", "b": "paint_black", "p": "paint_orange", "c": "brass"},
    {"name": "MERIDIAN KINGS", "a": "paint_green", "b": "cloth_cream", "p": "paint_green", "c": "paint_gold"},
    {"name": "TIDEWATER NINE", "a": "cloth_teal", "b": "cloth_cream", "p": "paint_blue", "c": "paint_white"},
    {"name": "COPPER LINE FC", "a": "cloth_red", "b": "paint_black", "p": "paint_red", "c": "paint_silver"},
    {"name": "SALTMARSH ROVERS", "a": "cloth_sage", "b": "cloth_cream", "p": "paint_verde", "c": "paint_perla"},
]
KIOSK_SIGNS = ["TICKETS", "WILL CALL", "MATCHDAY TICKETS"]
CART_NAMES = ["MATCH DAY BITES", "THE HALF-TIME GRILL", "CORNER KICK COFFEE", "EXTRA TIME EATS",
              "THE TERRACE KITCHEN", "FULL WHISTLE SNACKS", "THE FAN FARE", "STOPPAGE TIME SWEETS"]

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

LINE_KEEP = 60.0       # every piece stays this far inside the block line (streets, kerbs, lamps stay clear)
HALF = 3000.0          # a block's buildable half square (90 m less EDGE_KEEP each side, over 2)
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP     # local x of the block line, less LINE_KEEP (4440)
STRIP = 3560.0         # radial centre of the free strip between r2_sports' topiary and planter rows
CORNER = LINE - 460.0  # the band's corner square, clear of the forecourt rows


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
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


NO_SHADOW = ("glow", "bulb", "lens", "wire")   # emissive and hair-thin pieces never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder stretched from p0 (its bottom) to p1 (its top): a wire, a rope, a rod."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                       yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def bar(self, label, mk, p0, p1, w, h=None):
        """A straight square-section bar from world point p0 to p1 (its long axis is local x: pitch is
        atan2(dz, horizontal), so a rising bar pitches up)."""
        h = w if h is None else h
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self._put(label, CUBE, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                                        yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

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

    def bar(self, label, mk, ax, ay, az, bx, by, bz, w, h=None):
        """A square-section bar from local point a to local point b."""
        ox, oy = self.world(ax, ay)
        px, py = self.world(bx, by)
        self.b.bar(label, mk, (ox, oy, self.oz + az), (px, py, self.oz + bz), w, h)

    def seg(self, label, mk, p0, p1, r):
        """A wire or rope from local point p0 to p1 (both include their z)."""
        a = self.world(p0[0], p0[1]) + (self.oz + p0[2],)
        c = self.world(p1[0], p1[1]) + (self.oz + p1[2],)
        self.b.seg(label, mk, a, c, r)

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


# ------------------------------------------------------------------ blocks and ground
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def site_ground(clear, x, y):
    """Ground z at x, y, or None for no ground (and for a hit that is sky, not land)."""
    z = clear.ground(x, y)
    if z is None or z > 50000.0 or z < -20000.0:
        return None
    return z


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None.
    The ground is sampled at the centre and four corners: a piece stands at the lowest one (its foot sinks in, so
    nothing floats on a slope), and a spot varying by more than 60 cm is skipped."""
    wx, wy = f.world(lx, ly)
    zs = []
    for ox, oy in ((0.0, 0.0), (hx, hy), (hx, -hy), (-hx, hy), (-hx, -hy)):
        x, y = f.world(lx + ox, ly + oy)
        z = site_ground(clear, x, y)
        if z is None:
            log(f"skip {what}: no ground")
            return None
        zs.append(z)
    if max(zs) - min(zs) > 60.0:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the spot")
        return None
    z = min(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def pad_check(clear, f, lx, ly, w, d, h, what, slope=100.0):
    """(base, top, box) for a w x d pad when the ground under it varies by at most slope and the pad and full height
    are clear (box is left for the caller to claim once its contents are built), else None."""
    zs = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            wx, wy = f.world(lx + i * w / 2.0, ly + j * d / 2.0)
            z = site_ground(clear, wx, wy)
            if z is None:
                log(f"skip {what}: no ground under the pad")
                return None
            zs.append(z)
    if max(zs) - min(zs) > slope:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the pad")
        return None
    cx, cy = f.world(lx, ly)
    base, top = min(zs) - 16.0, max(zs) + 18.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 80.0, d + 80.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, base, top + h, margin=10.0, what=what):
        return None
    return base, top, (x0, x1, y0, y1)


# ------------------------------------------------------------------ small dressing
def planter_box(f, lx, ly, z0, length, width):
    """A long low stone planter with soil, clipped shrubs and a flower edge."""
    f.box("plnt_wall", "planter", lx, ly, z0 - 2.0, z0 + 46.0, length, width)
    f.box("plnt_lip", "pale", lx, ly, z0 + 46.0, z0 + 52.0, length + 10.0, width + 10.0)
    f.box("plnt_soil", "soil", lx, ly, z0 + 42.0, z0 + 47.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 80.0))
    for i in range(n):
        x = lx - length / 2.0 + 40.0 + (length - 80.0) * i / max(1, n - 1)
        f.ell("plnt_shrub", "shrub", x, ly, z0 + 78.0, 34.0, width * 0.34, 32.0)
        if i % 2 == 0:
            f.ell("plnt_flower", "white", x + 20.0, ly + width * 0.30, z0 + 58.0, 10.0, 9.0, 6.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: pale stone seat slats and back slats, black cast end frames. Faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "pale", -20.0 + k * 15.0, 0.0, 42.0, 46.0, 12.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "pale", 22.0 + k * 3.0, 0.0, 58.0 + k * 18.0, 76.0 + k * 18.0, 4.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 44.0, 92.0, 5.0, 6.0)   # 2 cm into the seat frame, never floating
        bf.box("bench_arm", "black", -6.0, sy, 40.0, 44.0, 4.0, 40.0)
    bump("benches")


def litter_bin(f, lx, ly, z0):
    """A street bin: black drum, brushed steel band and lid, a dark slot."""
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 80.0, 26.0)
    f.cyl("bin_band", "steel", lx, ly, z0 + 80.0, z0 + 88.0, 28.0)
    f.cyl("bin_lid", "darkmetal", lx, ly, z0 + 88.0, z0 + 94.0, 24.0)
    f.box("bin_slot", "darkmetal", lx, ly - 26.5, z0 + 60.0, z0 + 76.0, 14.0, 2.0)
    bump("bins")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2, top="granite"):
    """A round cafe table with chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", top, lx, ly, z0 + 70.0, z0 + 74.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 70.0, 3.2)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 74.0, z0 + 252.0, 2.6)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(lx, ly, a, 72.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 236.0, 152.0, 212.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 248.0, z0 + 264.0, 4.0)
    bump("cafe tables")


def bulb_string(f, p0, p1, z0, z1, sag=24.0, every=42.0):
    """Warm bulbs along a sagging wire from p0 at height z0 to p1 at height z1 (local points)."""
    d = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(3, int(d / every))
    pts = []
    for k in range(n + 1):
        t = k / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for k in range(n):
        # both wire ends go through the frame (fix 168: f.ox + local only translated, so on a turned plaza the
        # wire floated away from the bulbs; f.seg is the frame helper and rotates the endpoints like f.ell does)
        f.seg("bulb_wire", "wire", pts[k], pts[k + 1], 0.7)
        if k:
            f.ell("bulb", "bulb", pts[k][0], pts[k][1], pts[k][2] - 5.0, 3.4, 3.4, 4.6)
    bump("bulb strings")


# ------------------------------------------------------------------ team banners
def team_banner(b, clear, f, lx, ly, yaw, team, idx, block, z_at=None):
    """A team banner: two slim black posts with brass finials, a crossbar and a hanging cloth in the team's
    colours (hoops, a sash or halves by idx), a crest disc, a bottom trim and the team name on a plaque.
    z_at None: check and claim the spot; z_at 0: stand on a pad that was already checked."""
    h, w = 430.0, 136.0
    if z_at is None:
        z = spot_ok(clear, f, lx, ly, 42.0, w / 2.0 + 16.0, h + 20.0, f"banner {team['name']} {block}")
        if z is None:
            return False
    else:
        z = z_at
    bf = Frame(b, *f.world(lx, ly), f.oz + z, f.yaw + yaw)
    for s in (-1.0, 1.0):
        bf.box("bnr_foot", "granite", 0.0, s * (w / 2.0), -6.0, 10.0, 36.0, 42.0)
        bf.cyl("bnr_post", "black", 0.0, s * (w / 2.0), 8.0, h, 3.6)
        bf.cyl("bnr_finial", "brass", 0.0, s * (w / 2.0), h, h + 18.0, 5.0)
    bf.rod("bnr_bar", "black", 0.0, 0.0, h - 6.0, w + 12.0, 2.4, roll=90.0)
    bz0, z1 = 165.0, h - 18.0
    cw = w - 14.0
    bf.box("bnr_cloth", team["a"], 0.0, 0.0, bz0, z1, 3.0, cw)
    zb = (bz0 + z1) / 2.0
    if idx % 3 == 0:                                   # hoops
        bf.box("bnr_band", team["b"], 2.0, 0.0, zb + 34.0, zb + 58.0, 0.6, cw)
        bf.box("bnr_band", team["b"], 2.0, 0.0, zb - 60.0, zb - 36.0, 0.6, cw)
    elif idx % 3 == 1:                                 # a diagonal sash
        bf.box("bnr_sash", team["b"], 2.0, 0.0, zb - 20.0, zb + 20.0, 0.6, cw * 1.24, roll=32.0)
    else:                                              # halves
        bf.box("bnr_half", team["b"], 2.0, cw / 4.0, bz0, z1, 0.6, cw / 2.0)
    for s in (-1.0, 1.0):                               # brass hangers from the crossbar to the cloth
        bf.box("bnr_hanger", "brass", 0.0, s * 48.0, z1, h - 4.0, 3.0, 3.0)
    bf.box("bnr_trim", team["c"], 2.0, 0.0, bz0, bz0 + 12.0, 0.6, cw)
    bf.rod("bnr_crest", team["c"], 3.4, 0.0, z1 - 52.0, 3.0, 22.0, pitch=90.0)
    bf.rod("bnr_crest_in", team["b"], 5.4, 0.0, z1 - 52.0, 2.0, 15.0, pitch=90.0)
    bf.box("bnr_plaque", "black", 4.0, 0.0, 112.0, 152.0, 8.0, 72.0)
    bf.text(f"bnr_name_{block}_{idx}", team["name"], 9.0, 0.0, 132.0, 5.0, (235, 240, 245))
    bump("team banners")
    return True


# ------------------------------------------------------------------ ticket kiosk
def ticket_kiosk(b, clear, f, lx, ly, yaw, block, sign):
    """A lit ticket booth: stone foot, dark frame, warm glass window over a counter, canopy, sign band,
    a fixture board on the side, brass queue posts with a rope and a bin."""
    W, D, H = 300.0, 240.0, 336.0
    z = spot_ok(clear, f, lx, ly, D / 2.0 + 80.0, W / 2.0 + 45.0, H, f"ticket kiosk {block}")
    if z is None:
        return False
    kf = Frame(b, *f.world(lx, ly), z, f.yaw + yaw)
    kf.box("kio_foot", "granite", 0.0, 0.0, -8.0, 14.0, D + 40.0, W + 40.0)
    kf.box("kio_foot_cap", "pale", 0.0, 0.0, 14.0, 18.0, D + 26.0, W + 26.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            kf.box("kio_post", "darkmetal", sx * (D / 2.0 - 8.0), sy * (W / 2.0 - 8.0), 18.0, 268.0, 11.0, 11.0)
    kf.box("kio_base", "black", 0.0, 0.0, 18.0, 92.0, D - 6.0, W - 6.0)
    kf.box("kio_floor", "granite", -10.0, 0.0, 92.0, 94.0, D - 40.0, W - 40.0)
    for s in (-1.0, 1.0):                                # the booth's side walls, so the room reads solid
        kf.box("kio_side", "darkmetal", -10.0, s * (W / 2.0 - 20.0), 92.0, 248.0, D - 40.0, 3.0)
    kf.box("kio_room", "int_warm", -30.0, 0.0, 92.0, 248.0, 4.0, W - 40.0)
    kf.box("kio_counter", "granite", 24.0, 0.0, 92.0, 100.0, 90.0, W - 20.0)
    kf.box("kio_glass", "glass", D / 2.0 - 5.0, 0.0, 104.0, 244.0, 2.0, W - 40.0)
    for u in (-(W / 2.0 - 20.0), 0.0, W / 2.0 - 20.0):
        kf.box("kio_mullion", "black", D / 2.0 - 3.0, u, 98.0, 250.0, 5.0, 6.0)
    kf.box("kio_sill", "steel", D / 2.0 - 2.0, 0.0, 96.0, 100.0, 8.0, W - 30.0)
    kf.light(f"kio_light_{block}", -30.0, 0.0, 220.0, 250.0, 700.0)   # warm interior over the counter, so the
    # glass front reads lit at night (no shadows, like every other light this script makes)
    kf.box("kio_roof", "darkmetal", 0.0, 0.0, 268.0, 282.0, D + 30.0, W + 30.0)
    kf.box("kio_roof_edge", "steel", 0.0, 0.0, 282.0, 288.0, D + 38.0, W + 38.0)
    kf.box("kio_vent", "steel", -30.0, 90.0, 282.0, 306.0, 70.0, 60.0)
    kf.box("kio_vent_grille", "black", -30.0, 90.0, 306.0, 308.0, 62.0, 52.0)
    kf.box("kio_sign", "black", D / 2.0 - 26.0, 0.0, 288.0, H, 52.0, W - 10.0)
    kf.text(f"kio_sign_text_{block}", sign, D / 2.0 + 1.5, 0.0, 311.0, 19.0, (255, 214, 160))
    kf.box("kio_canopy", "steel", D / 2.0 + 40.0, 0.0, 252.0, 258.0, 80.0, W + 16.0)
    kf.box("kio_canopy_lip", "darkmetal", D / 2.0 + 78.0, 0.0, 246.0, 252.0, 6.0, W + 16.0)
    for sy in (-1.0, 1.0):
        kf.box("kio_brace", "steel", D / 2.0 + 40.0, sy * (W / 2.0 - 24.0), 258.0, 276.0, 76.0, 4.0, pitch=-26.0)
    # fixture board on the +ly side, facing the walk
    kf.box("kio_board_frame", "black", -10.0, W / 2.0 + 4.0, 108.0, 238.0, 128.0, 6.0)
    kf.box("kio_board", "glowwhite", -10.0, W / 2.0 + 7.5, 118.0, 228.0, 108.0, 1.0)
    kf.box("kio_board_head", "glowwarm", -10.0, W / 2.0 + 8.2, 204.0, 224.0, 100.0, 0.8)
    for k in range(4):
        kf.box("kio_board_line", "black", -10.0, W / 2.0 + 8.0, 182.0 - k * 16.0, 186.0 - k * 16.0, 88.0, 0.8)
    # queue posts and rope out front, then a bin
    for sy in (-1.0, 1.0):
        kf.cyl("kio_que_post", "brass", D / 2.0 + 60.0, sy * 108.0, 0.0, 88.0, 3.4)
        kf.cyl("kio_que_foot", "brass", D / 2.0 + 60.0, sy * 108.0, -1.0, 4.0, 15.0)
        kf.ell("kio_que_knob", "brass", D / 2.0 + 60.0, sy * 108.0, 92.0, 5.0, 5.0, 5.0)
    kf.seg("kio_que_rope", "paint_red", (D / 2.0 + 60.0, -108.0, 82.0), (D / 2.0 + 60.0, 0.0, 70.0), 1.6)
    kf.seg("kio_que_rope", "paint_red", (D / 2.0 + 60.0, 0.0, 70.0), (D / 2.0 + 60.0, 108.0, 82.0), 1.6)
    litter_bin(kf, D / 2.0 + 46.0, -(W / 2.0 + 14.0), 0.0)
    bump("ticket kiosks")
    return True


# ------------------------------------------------------------------ food cart
def food_cart(b, clear, f, lx, ly, yaw, team, name, block):
    """A two-wheel food cart: painted body with a team stripe, a lit serving hatch and counter, a striped
    awning, a sign band with the invented name, a menu A-board, two stools and a bin."""
    W, D, H = 620.0, 220.0, 340.0
    z = spot_ok(clear, f, lx, ly, D / 2.0 + 90.0, W / 2.0 + 55.0, H, f"food cart {block}")
    if z is None:
        return False
    cf = Frame(b, *f.world(lx, ly), z, f.yaw + yaw)
    cf.box("cart_chassis", "black", 0.0, 0.0, 24.0, 40.0, 170.0, 470.0)
    cf.box("cart_body", "white", 0.0, 0.0, 40.0, 172.0, 184.0, 430.0)
    cf.box("cart_team", team["p"], 0.0, 0.0, 172.0, 182.0, 188.0, 434.0)
    cf.box("cart_band", team["b"], 0.0, 0.0, 62.0, 80.0, 188.0, 434.0)
    cf.box("cart_trim", "steel", 0.0, 0.0, 80.0, 84.0, 188.0, 434.0)
    for s in (-1.0, 1.0):
        cf.rod("cart_wheel", "tyre", s * 94.0, -140.0, 34.0, 8.0, 34.0, pitch=90.0)
        cf.rod("cart_rim", "rim", s * 98.0, -140.0, 34.0, 2.0, 24.0, pitch=90.0)
        cf.box("cart_mud", "black", s * 92.0, -140.0, 64.0, 70.0, 16.0, 84.0)
    cf.box("cart_tow", "steel", 0.0, -250.0, 28.0, 34.0, 60.0, 70.0)
    cf.rod("cart_jockey", "black", 0.0, -278.0, 14.0, 5.0, 14.0, pitch=90.0)
    cf.box("cart_roof", "white", 0.0, 0.0, 182.0, 192.0, 200.0, 446.0)
    # serving side (+lx): lit hatch, counter, glass, striped awning
    cf.box("cart_hatch_room", "int_cafe", 92.0, -20.0, 96.0, 166.0, 4.0, 230.0)
    cf.box("cart_hatch_frame", "black", 94.0, -20.0, 90.0, 96.0, 4.0, 240.0)
    cf.box("cart_hatch_frame", "black", 94.0, -20.0, 166.0, 172.0, 4.0, 240.0)
    for s in (-1.0, 1.0):
        cf.box("cart_hatch_frame", "black", 94.0, -20.0 + s * 118.0, 90.0, 172.0, 4.0, 6.0)
    cf.box("cart_counter", "tabletop", 108.0, -20.0, 90.0, 96.0, 34.0, 260.0)
    cf.box("cart_glass", "glass", 96.0, -20.0, 118.0, 164.0, 1.5, 230.0)
    cf.box("cart_hatch_light", "glowwarm", 96.5, -20.0, 164.0, 168.0, 1.0, 230.0)
    for k in range(5):                                   # awning in alternating team stripes
        mk = team["a"] if k % 2 == 0 else team["b"]
        cf.box("cart_awning", mk, 126.0, -160.0 + k * 70.0, 178.0, 182.0, 66.0, 70.0, pitch=-14.0)
    cf.box("cart_awning_bar", "steel", 92.0, -20.0, 178.0, 184.0, 4.0, 330.0)
    cf.box("cart_awning_valance", team["a"], 158.0, -20.0, 150.0, 178.0, 2.0, 350.0)
    cf.box("cart_sign", "black", 30.0, 0.0, 192.0, 250.0, 8.0, 400.0)
    cf.box("cart_sign_trim", team["c"], 34.0, 0.0, 192.0, 196.0, 1.0, 400.0)
    cf.text(f"cart_name_{block}", name, 36.0, 0.0, 222.0, 17.0, (255, 222, 170))
    cf.box("cart_vent", "steel", -40.0, 120.0, 192.0, 226.0, 46.0, 46.0)
    cf.cyl("cart_flag_pole", "steel", -60.0, 200.0, 192.0, 330.0, 2.0)
    cf.box("cart_flag", team["b"], -60.0, 172.0, 288.0, 322.0, 1.2, 52.0, roll=0.0, pitch=0.0)
    cf.box("cart_flag_stripe", team["a"], -60.0, 172.0, 298.0, 306.0, 1.6, 52.0)
    for k in range(4):                                  # warm bulbs under the awning
        cf.ell("cart_bulb", "bulb", 150.0, -120.0 + k * 70.0, 172.0, 3.2, 3.2, 4.2)
    # A-board and stools by the hatch
    ab = cf.sub(150.0, -250.0, 90.0)
    ab.box("menu_leg", "black", 0.0, -24.0, 0.0, 92.0, 3.0, 3.0, pitch=12.0)
    ab.box("menu_leg", "black", 0.0, 24.0, 0.0, 92.0, 3.0, 3.0, pitch=12.0)
    ab.box("menu_board", "black", 6.0, 0.0, 20.0, 88.0, 3.0, 58.0, pitch=12.0)
    ab.box("menu_face", "glowwhite", 8.0, 0.0, 24.0, 84.0, 0.8, 50.0, pitch=12.0)
    for k in range(4):
        ab.box("menu_line", "black", 8.6, 0.0, 74.0 - k * 13.0, 76.0 - k * 13.0, 0.5, 42.0, pitch=12.0)
    for sy in (-110.0, -40.0):
        cf.cyl("stool_seat", team["b"], 150.0, sy, 66.0, 72.0, 20.0)
        cf.cyl("stool_post", "black", 150.0, sy, 0.0, 66.0, 2.6)
        cf.cyl("stool_foot", "black", 150.0, sy, -1.0, 2.0, 18.0)
    litter_bin(cf, 165.0, 160.0, 0.0)
    bump("food carts")
    return True


# ------------------------------------------------------------------ bikes and racks
def bike(f, lx, ly, z0, yaw, paint):
    """A city bike standing upright: two wheels in the ride plane, a diamond frame, bars, saddle and stand."""
    bf = f.sub(lx, ly, yaw, z0)
    for dx in (-55.0, 55.0):
        bf.rod("bike_tyre", "tyre", dx, 0.0, 34.0, 5.0, 34.0, roll=90.0)
        bf.rod("bike_rim", "rim", dx, 0.0, 34.0, 6.0, 27.0, roll=90.0)
        bf.rod("bike_hub", "steel", dx, 0.0, 34.0, 10.0, 4.0, roll=90.0)
    bf.bar("bike_frame", paint, -4.0, 0.0, 32.0, -45.0, 0.0, 92.0, 6.0)
    bf.bar("bike_frame", paint, -45.0, 0.0, 92.0, 46.0, 0.0, 94.0, 6.0)
    bf.bar("bike_frame", paint, -4.0, 0.0, 32.0, 52.0, 0.0, 62.0, 6.0)
    bf.bar("bike_frame", paint, -4.0, 0.0, 32.0, -55.0, 0.0, 34.0, 4.0)
    bf.bar("bike_frame", paint, -45.0, 0.0, 92.0, -55.0, 0.0, 34.0, 4.0)
    bf.bar("bike_fork", "steel", 52.0, 0.0, 62.0, 55.0, 0.0, 34.0, 3.5)
    bf.bar("bike_frame", paint, 46.0, 0.0, 94.0, 52.0, 0.0, 62.0, 5.0)
    bf.rod("bike_bars", "black", 48.0, 0.0, 100.0, 40.0, 2.6, roll=90.0)
    bf.box("bike_grips", "black", 48.0, 0.0, 96.0, 104.0, 3.5, 34.0)
    bf.box("bike_seat", "black", -46.0, 0.0, 96.0, 100.0, 22.0, 9.0)
    bf.rod("bike_crank", "steel", -4.0, 0.0, 32.0, 26.0, 2.0, pitch=90.0)
    bf.box("bike_stand", "black", -34.0, 8.0, 0.0, 26.0, 2.5, 4.0)
    bump("bikes")


def bike_rack(b, clear, f, lx, ly, yaw, block, paints):
    """A stone strip with five black staples and three painted bikes."""
    n, gap = 5, 95.0
    w = n * gap + 60.0
    z = spot_ok(clear, f, lx, ly, 105.0, w / 2.0 + 30.0, 130.0, f"bike rack {block}")
    if z is None:
        return False
    rf = Frame(b, *f.world(lx, ly), z, f.yaw + yaw)
    rf.box("rack_pad", "pavers", 0.0, 0.0, -12.0, 2.0, 120.0, w)
    rf.box("rack_edge", "darkstone", 0.0, 0.0, 2.0, 3.0, 100.0, w - 16.0)
    for i in range(n):
        u = -(n - 1) * gap / 2.0 + i * gap
        for s in (-3.5, 3.5):
            rf.box("rack_post", "black", 0.0, u + s, 3.0, 84.0, 7.0, 7.0)
        rf.box("rack_top", "black", 0.0, u, 78.0, 88.0, 7.0, 14.0)
    for i, paint in enumerate(paints):
        bike(rf, 0.0, -142.5 + i * 95.0, 2.0, 0.0, paint)
    bump("bike racks")
    return True


# ------------------------------------------------------------------ fan plaza
def fan_plaza(b, clear, f, lx, ly, block, team, idx):
    """A stone-paved fan plaza: a lit orb monument on a granite base with team panels, benches facing it,
    planter beds, a bistro table, two team banners and a string of warm bulbs. Checked as one pad, claimed after."""
    PW, PD, H = 1000.0, 1500.0, 470.0
    got = pad_check(clear, f, lx, ly, PW, PD, H, f"fan plaza {block}", slope=250.0)
    if got is None:
        return False
    base, top, box = got
    pf = Frame(b, *f.world(lx, ly), top, f.yaw)
    hw, hd = PW / 2.0, PD / 2.0
    pf.box("plz_field", "pavers", 0.0, 0.0, base - top, -0.5, PW - 44.0, PD - 44.0)
    for s in (-1.0, 1.0):
        pf.box("plz_edge", "darkstone", s * (hw - 12.0), 0.0, base - top, 0.5, 24.0, PD)
        pf.box("plz_edge", "darkstone", 0.0, s * (hd - 12.0), base - top, 0.5, PW - 48.0, 24.0)
    pf.cyl("plz_ring", "darkstone", 0.0, 0.0, -3.0, 0.4, 330.0)
    pf.cyl("plz_medal", "paver_band", 0.0, 0.0, -3.0, 0.9, 300.0)
    # the monument: granite base with team-colour panels, a steel column, a brass cup and a lit orb
    pf.box("mon_base", "granite", 0.0, 0.0, 0.0, 92.0, 176.0, 176.0)
    pf.box("mon_cap", "pale", 0.0, 0.0, 92.0, 106.0, 196.0, 196.0)
    pf.box("mon_plinth", "granite", 0.0, 0.0, 106.0, 142.0, 120.0, 120.0)
    for s in (-1.0, 1.0):
        pf.box("mon_team_a", team["p"], s * 61.0, 0.0, 106.0, 142.0, 3.0, 104.0)
        pf.box("mon_team_b", team["b"], 0.0, s * 61.0, 106.0, 142.0, 104.0, 3.0)
    pf.cyl("mon_col", "steel", 0.0, 0.0, 142.0, 244.0, 9.0)
    pf.cyl("mon_collar", "brass", 0.0, 0.0, 234.0, 248.0, 15.0)
    pf.cyl("mon_cup", "brass", 0.0, 0.0, 248.0, 266.0, 26.0)
    pf.ell("mon_orb", "glowwhite", 0.0, 0.0, 300.0, 40.0, 40.0, 40.0)
    for k in range(12):                                 # a team-colour ring round the orb
        a = k * 30.0
        px, py = rel(0.0, 0.0, a, 47.0, 0.0)
        pf.box("mon_orb_ring", team["c"], px, py, 297.0, 303.0, 26.0, 5.0, yaw=a + 90.0)
    for s in (-1.0, 1.0):
        pf.box("mon_uplight", "lens", s * 80.0, 0.0, 106.0, 110.0, 18.0, 30.0)
        pf.box("mon_uplight", "lens", 0.0, s * 80.0, 106.0, 110.0, 30.0, 18.0)
    pf.box("mon_plaque", "brass", 89.5, 0.0, 30.0, 66.0, 2.0, 116.0)
    pf.text(f"mon_name_{block}", team["name"], 91.5, 0.0, 48.0, 8.0, (35, 30, 20))
    # benches at the long edges, facing the monument
    for s in (-1.0, 1.0):
        bench(pf, 0.0, s * 560.0, 0.0, 90.0 if s > 0 else -90.0)
    # planter beds along the short edges, and a cafe table between the monument and a bench
    for s in (-1.0, 1.0):
        planter_box(pf.sub(s * 410.0, 0.0, 90.0), 0.0, 0.0, 0.0, 520.0, 70.0)
    bistro_set(pf, random.Random(idx * 7 + 1), 0.0, 380.0, 0.0, umbrella="umb_navy", chairs=2)
    # team banners at the corners and warm bulbs between them
    for s in (-1.0, 1.0):
        team_banner(b, clear, pf, 420.0, s * 640.0, 0.0, team, idx + (1 if s > 0 else 0), block, z_at=0.0)
    bulb_string(pf, (420.0, -572.0), (420.0, 572.0), 425.0, 425.0, sag=30.0)
    pf.light(f"plz_light_{block}", 0.0, 0.0, 290.0, 900.0, 1500.0, (255, 216, 175))
    clear.claim(box[0], box[1], box[2], box[3], base, top + H)
    bump("fan plazas")
    return True


# ------------------------------------------------------------------ per-block build
def place_sides(sides, make):
    """Try make(yaw) for each side yaw in order; True on the first that builds."""
    for yaw in sides:
        if make(yaw):
            return True
    return False


def build_block(b, clear, rng, block, idx):
    """One block's street life: a fan plaza, a ticket kiosk, a food cart, a bike rack and team banners, each
    checked clear and skipped where it does not fit."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    sides = [fy, fy + 90.0, fy + 180.0, fy - 90.0]
    rng.shuffle(sides)
    team = TEAMS[idx % len(TEAMS)]
    sign = KIOSK_SIGNS[idx % len(KIOSK_SIGNS)]

    def frame(yaw):
        return Frame(b, cx, cy, 0.0, yaw)

    made = 0
    for lx, ly in ((3600.0, 0.0), (3550.0, 3620.0), (3550.0, -3620.0), (2400.0, 2400.0), (2400.0, -2400.0),
                   (-2400.0, 2400.0), (-2400.0, -2400.0)):
        if place_sides(sides, lambda yaw, lx=lx, ly=ly: fan_plaza(b, clear, frame(yaw), lx, ly, block, team, idx)):
            made += 1
            break
    if place_sides(sides, lambda yaw: any(ticket_kiosk(b, clear, frame(yaw), STRIP, u, 0.0, block, sign)
                                         for u in (1150.0, -1150.0, 2050.0, -2050.0))):
        made += 1
    if place_sides(sides, lambda yaw: any(food_cart(b, clear, frame(yaw), 3550.0, u, 0.0, team,
                                                    CART_NAMES[idx % len(CART_NAMES)], block)
                                         for u in (-900.0, 900.0, 1800.0, -1800.0))):
        made += 1
    if place_sides(sides, lambda yaw: bike_rack(b, clear, frame(yaw), STRIP, 2500.0, 0.0, block,
                                               [team["p"], TEAMS[(idx + 2) % len(TEAMS)]["p"],
                                                TEAMS[(idx + 4) % len(TEAMS)]["p"]])):
        made += 1
    # team banners along the band, one per side at most, up to four per block
    nb = 0
    for yaw in sides:
        if nb >= 4:
            break
        for lx, u in ((STRIP - 160.0, CORNER - 980.0), (STRIP + 90.0, -CORNER), (STRIP - 160.0, CORNER),
                      (STRIP + 90.0, CORNER - 980.0)):
            if team_banner(b, clear, frame(yaw), lx, u, 0.0, TEAMS[(idx + nb) % len(TEAMS)], idx + nb, block):
                nb += 1
                break
    made += nb
    return made


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for i, block in enumerate(blocks):
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            n = build_block(local, clear, rng, block, i)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if n and (local.count() or local.texts or local.lights):
            batch.merge(local)
            log(f"{block}: {n} pieces")
        else:
            SKIPPED.append(block)
            log(f"{block}: nothing clear, block left empty")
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
