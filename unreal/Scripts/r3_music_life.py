"""r3_music_life: Music Row street life, ring 3 west far-south (job 354 of the office swarm).

SWARM.md job table, row 354, word for word:
"| 354 | `r3_music_life` | Music Row street life: marquee-lit sidewalks, busker corners, outdoor bar
patios, gig posters on kiosks, tour buses | `musl_` | `City/Ring3/Music/Life` | 196 | open |"

SWARM.md, "Ring 3 life (349-359, Dec 13)", word for word (the parts that bind this job):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the
buildings 190-198 put up, loaded with places to hang out (Ryan's utopia rule). Read that district's
script first (`r3_lakeside.py` etc.) and match its look; find its buildings at run time with
`city_clear.Clearance` and dress around them, never through them. Stand everything on
`clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it (ring 3's
landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep kerbs, crossings
and building doors clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3`
(357-359 cover all of ring 3). Invented names only, no real brands, no people, no browns on
furniture. 359 `r3_seams` works like 187 `r2_seams`: new pieces only, matching
`ring3_roads_r.py`/`ring2_roads.py`. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family)."

What it builds (label prefix musl_, folder City/Ring3/Music/Life; engine shapes and existing
materials only, no new assets). The district is district_plan.theme_blocks("music"): J/K x S5-S8,
eight 90 m blocks already built by r3_music.py (prefix musx_: concert hall, live rows, jazz club,
record row, lofts, Encore Green, garage). This script dresses the forecourt bands, corners and street
edges around those buildings, never through them:
  marquee-lit sidewalks: lamp posts and planter boxes along the forecourt edges, festoon (string
      light) spans bracketed across the front band so the marquee bulbs read down the sidewalk.
  busker corners: one per block on a front corner: a low two-tier stage pad, a mic stand with a boom,
      two amp boxes with a lit strip, an open tip case, four stools in an arc, two festoon posts with
      a span behind, one warm light.
  outdoor bar patios: one per block on the opposite front half: a U of planter boxes, two cafe tables
      with chairs, a shade umbrella over one table, a bar cart (counter, back shelf with lit bottles,
      menu board with an invented bar name), a festoon span across.
  gig poster kiosks: two per block near the front corners: a triangular totem with three lit poster
      panels (invented act names and nights), a stone base, a cap with a glowing finial.
  tour buses: on every other block, a coach bay on the block's east street edge: a paved bay with edge
      lines and wheel stops, a 12 m coach (dark body, glass band, windshield, six wheels, destination
      sign with an invented loop name, neon side stripe, mirrors, head/tail lights), a queue rail and
      a shuttle totem.
Everything stands on clear.ground(x, y), is checked with Clearance.is_clear() before it is placed and
claimed after; anything not clear (or with no ground, or water) is skipped and logged. The central
door lane of each block (12 m wide along +x from the block centre, where r3_music.py puts the
building doors and forecourt) is kept clear of new pieces. All pieces stay inside the block lines.

Rules this script keeps:
- Additions only. It destroys only actors whose label starts with musl_, and nothing else. It never
  moves, hides or deletes anything it did not make; it hides nothing (no hide-not-delete actors).
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
- Real point lights are few (one per busker corner, no shadows); bulbs, posters and signs are emissive.

Run in the live editor (PC session only, after job 196 r3_music):
    py "Scripts/r3_music_life.py"
Log: r3_music_life.txt next to this script.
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

P = "musl_"
FOLDER = "City/Ring3/Music/Life"
THEME = "music"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
RB = "/Game/City/RealBuildings/"
PLZ = "/Game/City/Plazas/"
SGN = "/Game/City/Signage/"
TR = "/Game/City/Traffic/"

# Existing materials only (every path checked against unreal/Content on this branch).
MATS = {
    "stone": SF + "M_SF_PaleStone",
    "render": RB + "M_RBT_Render",
    "limestone": RB + "M_RBT_Limestone",
    "white": PLZ + "M_PLZ_White",
    "stone_dark": PLZ + "M_PLZ_StoneDark",
    "concrete": PLZ + "M_PLZ_Concrete",
    "glass": SF + "M_SF_Glass",
    "glass_upper": SF + "M_SF_GlassUpper",
    "int_cafe": SF + "M_SF_Panel_cafe",
    "int_rest": SF + "M_SF_Panel_restaurant",
    "int_shop": SF + "M_SF_Panel_boutique",
    "int_upper": SF + "M_SF_Panel_upper",
    "int_floor": SF + "M_SF_InteriorFloor",
    "int_wood": SF + "M_SF_IntWood",
    "black": SF + "M_SF_Black",
    "black_metal": SF + "M_SF_BlackMetal",
    "sign_black": SGN + "M_SGN_Black",
    "brass": SF + "M_SF_BrassGold",
    "steel": LX + "M_Lifex_BrushedSteel",
    "neon_pink": SF + "M_SF_NeonPink",
    "neon_cyan": SF + "M_SF_NeonCyan",
    "neon_amber": SF + "M_SF_NeonAmber",
    "glow_warm": SGN + "M_SGN_GlowWarm",
    "glow_white": SGN + "M_SGN_GlowWhite",
    "bulb_warm": LX + "M_Lifex_BulbWarm",
    "bulb_amber": LX + "M_Lifex_BulbAmber",
    "downlight": RB + "M_RB_DownlightDim",
    "lantern": RB + "M_RB_Lantern",
    "wire": LX + "M_Lifex_Wire",
    "awning_red": SF + "M_SF_AwningRed",
    "awning_green": SF + "M_SF_AwningGreen",
    "umbrella": LX + "M_Lifex_UmbCream",
    "pavers": LX + "M_Lifex_PaverField",
    "path": RB + "M_RB_PathGranite",
    "leaf": LX + "M_Lifex_LeafA",
    "bark": LX + "MI_Lifex_BarkDark",
    "planter": LX + "M_Lifex_PlanterStone",
    "soil": LX + "M_Lifex_Soil",
    "bench_wood": LX + "M_Lifex_BenchWood",
    "table_top": LX + "M_Lifex_TableTop",
    "roof_dark": "/Game/City/Rooftops/M_Roof_Black",
    "roof_grey": "/Game/City/Rooftops/M_Roof_Grey",
    "car_glass": TR + "M_Traf_Glass",
    "tyre": TR + "M_Traf_Tyre",
    "rim": TR + "M_Traf_Rim_lux",
    "head_lamp": TR + "M_Traf_Head",
    "tail_lamp": TR + "M_Traf_Tail",
}

# Invented names only (never a real business or act). Signs take them in order, per run.
ACTS = ["THE MIDNIGHT LEDGERS", "VESPER VESPER", "GLASS HARBOUR", "THE PAPER AMPS",
        "JUNO & THE LOW HUM", "STATIC BLOOM", "THE COPPER NOTES", "NIGHTJAR",
        "HALF PAST BLUE", "THE VELVET DOWNBEAT", "PAPER THUNDER", "LOW HUM",
        "THE GILDED AMP", "FEEDBACK LOOP"]
BARS = ["The Encore Bar", "Stage Door", "Cafe Coda", "The Green Room", "Amps & Ales",
        "The Soundcheck", "Bis & Bar", "The Nightjar Bar"]
NIGHTS = ["FRI", "SAT", "THU", "SUN"]
LOOPS = ["MUSIC ROW NIGHT LOOP", "ENCORE CITY TOUR", "STAGE DOOR SHUTTLE", "MARQUEE LINE"]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LINE_KEEP = 300.0     # keep life pieces 3 m inside the block line (streets stay clear)
LANE_HALF = 700.0     # central door lane half width: |y - cy| < 700 east of centre stays clear

_used_names = set()


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def take_name(pool, rng):
    """An invented name, never repeating within the run."""
    bag = list(pool)
    rng.shuffle(bag)
    for n in bag:
        if n not in _used_names:
            _used_names.add(n)
            return n
    n = "%s %d" % (pool[0], len(_used_names) + 1)
    _used_names.add(n)
    return n


def load_materials():
    for key, path in MATS.items():
        if not eal.does_asset_exist(path):
            raise RuntimeError("missing material '%s' (%s)" % (key, path))
        mat = unreal.load_asset(path)
        if mat is None:
            raise RuntimeError("could not load material '%s' (%s)" % (key, path))
        M[key] = mat
    log("materials: %d existing assets loaded, none created" % len(M))


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "neon", "downlight", "sign", "glass")


class Batch(object):
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError("material key %r is not in MATS" % (mk,))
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

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor("%s_%s_%s" % (label, mk, mesh.rsplit("/", 1)[-1]), mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights"
            % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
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
        log("  text alignment not set for %s: %s" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame(object):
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
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, yaw, size, rgb):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def in_lane(cx, cy, x0, x1, y0, y1):
    """True when the box crosses the block's central door lane (east of centre)."""
    if x1 <= cx:
        return False
    return y0 < cy + LANE_HALF and y1 > cy - LANE_HALF


# ------------------------------------------------------------------ small parts (same look as r3_music.py)
def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black_metal", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_pole", "black_metal", lx, ly, z0 + 40.0, z0 + h - 40.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 42.0, z0 + h - 34.0, 8.0)
    f.box("lamp_head", "lantern", lx, ly, z0 + h - 34.0, z0 + h + 22.0, 30.0, 30.0)
    f.cyl("lamp_cap", "black_metal", lx, ly, z0 + h + 18.0, z0 + h + 52.0, 24.0)
    bump("lamps")


def bench(f, lx, ly, z0, yaw):
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black_metal", 0.0, sy, -1.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black_metal", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def planter_box(f, lx, ly, z0, length, width):
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    # Stone lip as four rim strips (a solid slab would bury the soil and shrubs).
    f.box("bed_lip", "stone_dark", lx, ly + width / 2.0 - 3.0, z0 + 43.0, z0 + 49.0, length + 6.0, 8.0)
    f.box("bed_lip", "stone_dark", lx, ly - width / 2.0 + 3.0, z0 + 43.0, z0 + 49.0, length + 6.0, 8.0)
    f.box("bed_lip", "stone_dark", lx + length / 2.0 - 3.0, ly, z0 + 43.0, z0 + 49.0, 8.0, width - 14.0)
    f.box("bed_lip", "stone_dark", lx - length / 2.0 + 3.0, ly, z0 + 43.0, z0 + 49.0, 8.0, width - 14.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 38.0, z0 + 43.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "leaf", x, ly, z0 + 72.0, 38.0, width * 0.36, 34.0)
    bump("planter beds")


def cafe_set(f, rng, lx, ly, z0, chairs=2):
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_top_rim", "brass", lx, ly, z0 + 69.5, z0 + 73.5, 37.0)
    f.cyl("cafe_stem", "black_metal", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black_metal", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        r = math.radians(a)
        dx, dy = f.world(lx + 62.0 * math.cos(r), ly + 62.0 * math.sin(r))
        cf = Frame(f.b, dx, dy, f.oz + z0, f.yaw + a + 180.0)
        cf.box("chair_seat", "black_metal", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black_metal", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for sxx, syy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black_metal", sxx, syy, 0.0, 45.0, 3.0, 3.0)
    bump("cafe tables")


def festoon(f, rng, x0, y0, x1, y1, z0, poles=True):
    """Two poles with a sagging wire and warm bulbs between them (frame-local endpoints)."""
    if poles:
        for px, py in ((x0, y0), (x1, y1)):
            f.cyl("fest_pole", "black_metal", px, py, z0 - 2.0, z0 + 320.0, 4.0)
            f.cyl("fest_cap", "black_metal", px, py, z0 + 318.0, z0 + 328.0, 6.0)
            f.ell("fest_finial", "bulb_amber", px, py, z0 + 332.0, 5.0, 5.0, 7.0)
    span = math.hypot(x1 - x0, y1 - y0)
    n = max(3, int(span / 120.0))
    prev = None
    for i in range(n + 1):
        t = i / n
        sag = math.sin(t * math.pi) * -45.0
        wx, wy = f.world(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
        pz = f.oz + z0 + 315.0 + sag
        if prev is not None:
            ln = math.hypot(wx - prev[0], wy - prev[1], pz - prev[2])
            ang = math.degrees(math.atan2(wy - prev[1], wx - prev[0]))
            f.b.box("fest_wire", "wire", (wx + prev[0]) / 2.0, (wy + prev[1]) / 2.0,
                    (pz + prev[2]) / 2.0, ln + 4.0, 1.0, 1.0, yaw=ang)
        f.ell("fest_bulb", "bulb_warm", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + 315.0 + sag - 8.0,
              5.0, 5.0, 7.0)
        prev = (wx, wy, pz)
    _ = rng
    bump("festoon spans")


# ------------------------------------------------------------------ life pieces
def poster_kiosk(f, rng, lx, ly, z0, acts):
    """A triangular gig-poster totem: stone base, three lit poster panels, cap and glowing finial."""
    tag = acts[0].replace(" ", "_")[:14]
    f.cyl("kiosk_base", "stone_dark", lx, ly, z0 - 2.0, z0 + 18.0, 95.0)
    f.cyl("kiosk_plinth", "concrete", lx, ly, z0 + 16.0, z0 + 24.0, 80.0)
    for k in range(3):
        a = 90.0 + k * 120.0
        r = math.radians(a)
        px, py = lx + math.cos(r) * 52.0, ly + math.sin(r) * 52.0
        pf = f.sub(px, py, a, z0)
        # Radial fin from the kiosk centre out to the poster face (never past it).
        pf.box("kiosk_core", "black_metal", -26.0, 0.0, 22.0, 264.0, 56.0, 10.0)
        pf.box("kiosk_paper", "glow_warm", 2.0, 0.0, 60.0, 240.0, 2.0, 120.0)
        pf.box("kiosk_trim_top", "brass", -26.0, 0.0, 262.0, 272.0, 64.0, 14.0)
        pf.box("kiosk_trim_base", "black_metal", -26.0, 0.0, 22.0, 32.0, 64.0, 14.0)
        # Act name split over two lines so it fits the 120 cm panel.
        words = acts[k % len(acts)].split()
        mid = max(1, (len(words) + 1) // 2)
        line1, line2 = " ".join(words[:mid]), " ".join(words[mid:]) or "LIVE"
        tx, ty = f.ox + px + math.cos(r) * 4.0, f.oy + py + math.sin(r) * 4.0
        f.b.text("poster_%s_%d_a" % (tag, k), line1, tx, ty, f.oz + z0 + 205.0, a, 16.0, (35, 30, 28))
        f.b.text("poster_%s_%d_b" % (tag, k), line2, tx, ty, f.oz + z0 + 180.0, a, 16.0, (35, 30, 28))
        f.b.text("poster_night_%s_%d" % (tag, k), rng.choice(NIGHTS) + " • 8 PM", tx, ty,
                 f.oz + z0 + 120.0, a, 18.0, (35, 30, 28))
    f.cyl("kiosk_cap", "black_metal", lx, ly, z0 + 270.0, z0 + 286.0, 78.0)
    f.ell("kiosk_finial", "bulb_amber", lx, ly, z0 + 294.0, 9.0, 9.0, 12.0)
    bump("poster kiosks")


def busker_corner(b, clear, cx, cy, dx, dy, rng, what):
    """A busker corner: stage pad, mic stand, amps, tip case, stools, festoon posts, one light."""
    wx, wy = cx + dx, cy + dy
    z = clear.ground(wx, wy)
    if z is None:
        log("skip %s busker: no ground" % what)
        return False
    hx, hy, h = 550.0, 550.0, 500.0
    x0, x1, y0, y1 = wx - hx, wx + hx, wy - hy, wy + hy
    if in_lane(cx, cy, x0, x1, y0, y1):
        log("skip %s busker: in the door lane" % what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what + " busker"):
        return False
    f = Frame(b, wx, wy, z, 0.0)
    # Two-tier round stage pad, the tiers overlapping into each other (no coplanar seat).
    f.cyl("busk_stage", "stone_dark", 0.0, 0.0, -6.0, 6.0, 260.0)
    f.cyl("busk_deck", "int_floor", 0.0, 0.0, 5.5, 10.5, 250.0)
    f.cyl("busk_riser", "stone_dark", 0.0, 0.0, 10.0, 28.0, 190.0)
    f.cyl("busk_top", "int_floor", 0.0, 0.0, 27.5, 31.5, 182.0)
    # Mic stand with a boom arm and a mic head (boom meets the pole top, mic hangs at its end).
    f.cyl("busk_mic_foot", "black_metal", 40.0, 0.0, 27.0, 33.0, 26.0)
    f.cyl("busk_mic_pole", "black_metal", 40.0, 0.0, 32.0, 182.0, 2.5)
    mf = f.sub(40.0, 0.0, 25.0, 182.0)
    mf.rod("busk_boom", "black_metal", 45.0, 0.0, -9.0, 90.0, 2.0, pitch=-12.0)
    mf.box("busk_mic", "black_metal", 88.0, 0.0, -22.0, -8.0, 12.0, 10.0)
    # Two amp boxes flanking the stage on the ground, with a lit strip on one.
    for sx in (-60.0, 60.0):
        f.box("busk_amp", "black", -320.0, sx, -1.0, 79.0, 60.0, 70.0)
        f.box("busk_amp_grille", "black_metal", -288.0, sx, 9.0, 71.0, 2.0, 58.0)
    f.box("busk_amp_glow", "bulb_amber", -320.0, -60.0, 77.0, 83.0, 60.0, 70.0)
    f.box("busk_tip", "int_wood", 170.0, 60.0, 31.0, 47.0, 70.0, 50.0)
    f.box("busk_tip_rim", "brass", 170.0, 60.0, 47.0, 53.0, 74.0, 54.0)
    # Four stools in an arc facing the stage (feet buried 1 cm so nothing sits coplanar).
    for k in range(4):
        a = 200.0 + k * 40.0
        r = math.radians(a)
        sx, sy = 420.0 * math.cos(r), 420.0 * math.sin(r)
        f.cyl("busk_stool", "int_wood", sx, sy, -1.0, 45.0, 22.0)
        f.cyl("busk_stool_foot", "black_metal", sx, sy, -1.0, 3.0, 20.0)
    # Festoon posts behind the stage with a span, and one warm light.
    festoon(f, rng, -450.0, -350.0, -450.0, 350.0, 0.0, poles=True)
    f.light("busk_%s" % what.replace(" ", "_"), 0.0, 0.0, 420.0, 1500.0, 1300.0)
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    bump("busker corners")
    log("  %s: busker corner" % what)
    return True


def bar_patio(b, clear, cx, cy, dx, dy, rng, what):
    """An outdoor bar patio: planter U, cafe tables, umbrella, bar cart, menu board, festoon span."""
    wx, wy = cx + dx, cy + dy
    z = clear.ground(wx, wy)
    if z is None:
        log("skip %s patio: no ground" % what)
        return False
    hx, hy, h = 550.0, 450.0, 420.0
    x0, x1, y0, y1 = wx - hx, wx + hx, wy - hy, wy + hy
    if in_lane(cx, cy, x0, x1, y0, y1):
        log("skip %s patio: in the door lane" % what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what + " patio"):
        return False
    f = Frame(b, wx, wy, z, 0.0)
    name = take_name(BARS, rng)
    # Planter U, open to the east (toward the street).
    planter_box(f, -480.0, 0.0, 0.0, 130.0, 830.0)
    planter_box(f, 0.0, 380.0, 0.0, 960.0, 130.0)
    planter_box(f, 0.0, -380.0, 0.0, 960.0, 130.0)
    # Rug pad under the tables, overlapping the ground (never coplanar).
    f.box("patio_rug", "concrete", 60.0, 0.0, -4.0, 0.5, 700.0, 560.0)
    # Two cafe tables; a two-tier shade canopy over the first (pole buried in the rug).
    cafe_set(f, rng, -120.0, -120.0, 0.0)
    cafe_set(f, rng, 140.0, 130.0, 0.0)
    f.cyl("umb_pole", "black_metal", -120.0, -120.0, -1.0, 232.0, 3.0)
    ux, uy = f.world(-120.0, -120.0)
    f.b.cyl("umb_canopy_low", "umbrella", ux, uy, z + 226.0, 10.0, 150.0, 0.0, 0.0, 0.0, 150.0)
    f.b.cyl("umb_canopy_top", "umbrella", ux, uy, z + 233.0, 10.0, 100.0, 0.0, 0.0, 0.0, 100.0)
    f.ell("umb_tip", "umbrella", -120.0, -120.0, 240.0, 6.0, 6.0, 8.0)
    # Bar cart on the west side: counter, top overlapping into it, a back shelf on posts
    # with lit bottles, a menu board on posts.
    f.box("bar_counter", "black_metal", -330.0, 0.0, 0.0, 100.0, 90.0, 260.0)
    f.box("bar_top", "int_wood", -330.0, 0.0, 99.0, 105.0, 100.0, 280.0)
    for py in (-110.0, 110.0):
        f.box("bar_shelf_post", "black_metal", -395.0, py, 0.0, 132.0, 8.0, 8.0)
    f.box("bar_shelf", "int_wood", -395.0, 0.0, 130.0, 230.0, 24.0, 240.0)
    for i in range(6):
        u = -100.0 + i * 40.0
        mk = "bulb_amber" if i % 2 else "neon_cyan"
        f.box("bar_bottle", mk, -395.0, u, 228.0, 258.0, 12.0, 10.0)
    for py in (80.0, 200.0):
        f.box("bar_menu_post", "black_metal", -280.0, py, 0.0, 122.0, 8.0, 8.0)
    f.box("bar_menu", "sign_black", -280.0, 140.0, 120.0, 220.0, 4.0, 210.0)
    f.text("bar_name_%s" % name.replace(" ", "_")[:14], name, -277.0, 140.0, 185.0, 0.0, 18.0,
           (255, 214, 150))
    f.text("bar_sub_%s" % name.replace(" ", "_")[:14], "BAR • LATE", -277.0, 140.0, 150.0, 0.0,
           16.0, (255, 240, 220))
    festoon(f, rng, -450.0, -320.0, 450.0, 320.0, 0.0, poles=True)
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    bump("bar patios")
    log("  %s: bar patio '%s'" % (what, name))
    return True


def kiosk_spot(b, clear, cx, cy, dx, dy, rng, acts, what):
    """One gig-poster kiosk near a front corner."""
    wx, wy = cx + dx, cy + dy
    z = clear.ground(wx, wy)
    if z is None:
        log("skip %s kiosk: no ground" % what)
        return False
    hx, hy, h = 130.0, 130.0, 330.0
    x0, x1, y0, y1 = wx - hx, wx + hx, wy - hy, wy + hy
    if in_lane(cx, cy, x0, x1, y0, y1):
        log("skip %s kiosk: in the door lane" % what)
        return False
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what + " kiosk"):
        return False
    f = Frame(b, wx, wy, z, 0.0)
    poster_kiosk(f, rng, 0.0, 0.0, 0.0, acts)
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    bump("kiosks placed")
    return True


def tour_bus_bay(b, clear, cx, cy, x1, rng, what):
    """A tour-bus bay on the block's east street edge: paved bay, coach, queue rail, totem."""
    wx = x1 - 1000.0
    wy = cy + 2500.0
    z = clear.ground(wx, wy)
    if z is None:
        log("skip %s bus: no ground" % what)
        return False
    hx, hy, h = 720.0, 800.0, 450.0
    x0, x1b, y0, y1 = wx - hx, wx + hx, wy - hy, wy + hy
    if in_lane(cx, cy, x0, x1b, y0, y1):
        log("skip %s bus: in the door lane" % what)
        return False
    if not clear.is_clear(x0, x1b, y0, y1, z - 10.0, z + h, margin=10.0, what=what + " bus bay"):
        return False
    f = Frame(b, wx, wy, z, 90.0)
    loop = take_name(LOOPS, rng)
    # Bay paving with edge lines and wheel stops (lines and stops sit into the pad).
    f.box("bay_pad", "concrete", 0.0, 0.0, -8.0, 0.5, 560.0, 1500.0)
    for sx in (-262.0, 262.0):
        f.box("bay_line", "white", 0.0, sx, 0.0, 1.5, 540.0, 8.0)
    for ly in (-450.0, 450.0):
        f.box("bay_stop", "stone_dark", 0.0, ly, 0.0, 18.0, 200.0, 16.0)
    # Coach, nose to +x (local): under-shadow, skirt, body, glass band, roof, windshield,
    # destination sign proud of the glass, neon side stripes overlapping into the body.
    f.box("bus_shadow", "black_metal", 0.0, 0.0, -1.0, 12.0, 1160.0, 240.0)
    f.box("bus_skirt", "black_metal", 0.0, 0.0, 10.0, 70.0, 1180.0, 246.0)
    f.box("bus_body", "black", 0.0, 0.0, 68.0, 200.0, 1200.0, 250.0)
    f.box("bus_glass", "car_glass", 0.0, 0.0, 198.0, 290.0, 1100.0, 252.0)
    f.box("bus_roof", "roof_grey", 0.0, 0.0, 288.0, 306.0, 1190.0, 244.0)
    f.box("bus_cap", "black_metal", -602.0, 0.0, 60.0, 290.0, 8.0, 246.0)
    f.box("bus_windshield", "car_glass", 596.0, 0.0, 120.0, 280.0, 10.0, 220.0)
    f.box("bus_dest", "glow_warm", 607.0, 0.0, 236.0, 266.0, 2.0, 230.0)
    f.text("bus_dest_%s" % what.replace(" ", "_"), loop, 609.5, 0.0, 251.0, -90.0, 17.0, (35, 30, 28))
    f.box("bus_stripe", "neon_amber", 20.0, 125.5, 150.0, 162.0, 900.0, 3.0)
    f.box("bus_stripe", "neon_amber", 20.0, -125.5, 150.0, 162.0, 900.0, 3.0)
    for dx, dy in ((430.0, 118.0), (430.0, -118.0), (-350.0, 118.0), (-350.0, -118.0),
                   (-480.0, 118.0), (-480.0, -118.0)):
        f.rod("bus_wheel", "tyre", dx, dy, 50.0, 22.0, 50.0, roll=90.0)
        f.rod("bus_hub", "rim", dx, dy, 50.0, 24.0, 20.0, roll=90.0)
    for dy in (90.0, -90.0):
        f.box("bus_head", "head_lamp", 601.0, dy, 90.0, 110.0, 3.0, 34.0)
        f.box("bus_tail", "tail_lamp", -601.0, dy, 100.0, 120.0, 3.0, 30.0)
    for dy in (132.0, -132.0):
        f.box("bus_mirror_arm", "black_metal", 560.0, dy, 258.0, 268.0, 60.0, 24.0)
        f.box("bus_mirror", "black_metal", 590.0, dy, 240.0, 280.0, 6.0, 16.0)
    # Queue rail and shuttle totem beside the bay (totem text faces +x like its panel).
    qf = f.sub(420.0, 0.0)
    for ly in (-500.0, 500.0):
        qf.cyl("bus_rail_post", "steel", 0.0, ly, -1.0, 95.0, 4.0)
    qf.rod("bus_rail", "steel", 0.0, 0.0, 95.0, 1000.0, 3.0, yaw=90.0)
    qf.box("bus_totem", "sign_black", 0.0, 620.0, -1.0, 260.0, 14.0, 120.0)
    qf.box("bus_totem_glow", "glow_white", 8.0, 620.0, 200.0, 250.0, 2.0, 110.0)
    qf.text("bus_totem_%s" % what.replace(" ", "_"), "TOUR BUS", 10.0, 620.0, 150.0, -90.0, 22.0,
            (35, 30, 28))
    clear.claim(x0, x1b, y0, y1, z - 10.0, z + h)
    bump("tour buses")
    log("  %s: tour bus '%s'" % (what, loop))
    return True


def sidewalk_dressing(b, clear, cx, cy, x0, x1, y0, y1, rng, what):
    """Lamp posts, planter boxes and benches along the forecourt edges (off the door lane)."""
    spots = [
        ("lamp", x1 - LINE_KEEP - 250.0, cy + 1300.0, 60.0, 60.0, 480.0),
        ("lamp", x1 - LINE_KEEP - 250.0, cy - 1300.0, 60.0, 60.0, 480.0),
        ("lamp", x1 - LINE_KEEP - 250.0, cy + 3300.0, 60.0, 60.0, 480.0),
        ("lamp", x1 - LINE_KEEP - 250.0, cy - 3300.0, 60.0, 60.0, 480.0),
        ("planter", cx + 3100.0, cy + 2200.0, 230.0, 90.0, 110.0),
        ("planter", cx + 3100.0, cy - 2200.0, 230.0, 90.0, 110.0),
        ("planter", cx + 3600.0, cy + 1300.0, 230.0, 90.0, 110.0),
        ("planter", cx + 3600.0, cy - 1300.0, 230.0, 90.0, 110.0),
        ("bench", cx + 3500.0, cy + 2400.0, 110.0, 70.0, 120.0),
        ("bench", cx + 3500.0, cy - 2400.0, 110.0, 70.0, 120.0),
    ]
    for kind, wx, wy, hx, hy, h in spots:
        if not (x0 + LINE_KEEP <= wx <= x1 - LINE_KEEP and y0 + LINE_KEEP <= wy <= y1 - LINE_KEEP):
            continue
        if in_lane(cx, cy, wx - hx, wx + hx, wy - hy, wy + hy):
            continue
        z = clear.ground(wx, wy)
        if z is None:
            log("skip %s %s: no ground" % (what, kind))
            continue
        if not clear.is_clear(wx - hx, wx + hx, wy - hy, wy + hy, z - 10.0, z + h, margin=10.0,
                              what="%s %s" % (what, kind)):
            continue
        f = Frame(b, wx, wy, z, 0.0)
        if kind == "lamp":
            lamp_post(f, 0.0, 0.0, 0.0)
        elif kind == "planter":
            planter_box(f, 0.0, 0.0, 0.0, 2 * hx - 30.0, 2 * hy - 30.0)
        else:
            bench(f, 0.0, 0.0, 0.0, 90.0 if wy > cy else -90.0)
        clear.claim(wx - hx, wx + hx, wy - hy, wy + hy, z - 10.0, z + h)
    # Festoon spans across the front band, east of the forecourts, clear of the door lane.
    for dy in (2000.0, -2000.0):
        wx0, wy0 = cx + 2600.0, cy + dy - 700.0
        wx1, wy1 = cx + 2600.0, cy + dy + 700.0
        z = clear.ground((wx0 + wx1) / 2.0, (wy0 + wy1) / 2.0)
        if z is None:
            log("skip %s festoon: no ground" % what)
            continue
        if in_lane(cx, cy, min(wx0, wx1) - 100.0, max(wx0, wx1) + 100.0,
                   min(wy0, wy1) - 100.0, max(wy0, wy1) + 100.0):
            continue
        if not clear.is_clear(min(wx0, wx1) - 100.0, max(wx0, wx1) + 100.0,
                              min(wy0, wy1) - 100.0, max(wy0, wy1) + 100.0,
                              z - 10.0, z + 380.0, margin=10.0, what=what + " festoon"):
            continue
        f = Frame(b, 0.0, 0.0, z, 0.0)
        festoon(f, rng, wx0, wy0, wx1, wy1, 0.0, poles=True)
        clear.claim(min(wx0, wx1) - 100.0, max(wx0, wx1) + 100.0,
                    min(wy0, wy1) - 100.0, max(wy0, wy1) + 100.0, z - 10.0, z + 380.0)


def build_block(b, clear, block, rng, bus):
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    what = "block %s" % block
    acts = [take_name(ACTS, rng) for _ in range(3)]
    # Busker corner on one front corner, bar patio on the other front half: both east of
    # the buildings' forecourts, clear of the central door lane.
    side = 1.0 if (OP.seed(block) % 2) else -1.0
    busker_corner(b, clear, cx, cy, 3200.0, side * 2900.0, rng, what)
    bar_patio(b, clear, cx, cy, 3100.0, -side * 2500.0, rng, what)
    # Poster kiosks near both front corners.
    kiosk_spot(b, clear, cx, cy, 3600.0, 3600.0, rng, acts, what)
    kiosk_spot(b, clear, cx, cy, 3600.0, -3600.0, rng, acts, what)
    # A tour bus bay on every other block (before the dressing, so the bay wins the edge).
    if bus:
        tour_bus_bay(b, clear, cx, cy, x1, rng, what)
    # Sidewalk dressing along the forecourt edges.
    sidewalk_dressing(b, clear, cx, cy, x0, x1, y0, y1, rng, what)


def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in list(ea.get_all_level_actors()):
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log("removed %d old %s actors" % (removed, P))

    blocks = DP.theme_blocks(THEME)
    log("district blocks: %s" % ", ".join(blocks))

    total = Batch()
    for i, block in enumerate(blocks):
        rng = random.Random(OP.seed(block) + 7919)
        b = Batch()
        try:
            build_block(b, clear, block, rng, bus=(i % 2 == 0))
        except Exception:  # noqa: BLE001
            log("FAILED block %s:\n%s" % (block, traceback.format_exc()))
            SKIPPED.append("block %s" % block)
            continue
        total.merge(b)
        bump("blocks dressed")
    total.flush()
    for k in sorted(COUNT):
        log("count %s: %d" % (k, COUNT[k]))
    log("dressed %d blocks (bus bays attempted on every other block)" % len(blocks))
    if SKIPPED:
        log("skipped (%d): %s" % (len(SKIPPED), "; ".join(SKIPPED)))
    else:
        log("skipped none")


try:
    main()
except Exception:  # noqa: BLE001
    log("FATAL:\n" + traceback.format_exc())

with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
