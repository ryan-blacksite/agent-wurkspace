"""270. hang_marina (prefix hmrx_, folder City/Hangout/Marina).

Job (unreal/Jobs/SWARM.md, table row 270): "Hangout layer (add-only): Marina and harbour walk: yacht club
lounge, waterfront seafood patios, dock bars, a sunset deck". Section 270: "Marina and harbour walk: yacht
club lounge, waterfront seafood patios, dock bars, a sunset deck." Needs 29 (city_marina) and 47
(bayx_north_life) in PC run order.

Hangout-layer rules kept (SWARM.md "Hangout layer (265-289)"): additions only, destroy only hmrx_ first,
never destroy/move/hide another job's actors; every piece or group checked with one
city_clear.Clearance(own_prefix="hmrx_") before it is placed and claimed after; at least 3 m of clear
walking width kept on every promenade/harbour walk; no people, no real brands, no browns; invented names;
each place has seating, a bar or serving counter where the strip allows one, warm light, shade, planting
and a lit name sign. Aim 6-12 places, at least two with a water view (all eleven face water).

What it builds (11 candidate places; each is built only from spots that pass clearance and ground traces,
so a blocked spot is skipped and logged, piece by piece, never forced):

Promenade stretches (job 13's west/north decks, promx_ paving top z -3698.6, traced at every spot):
each stretch is a bar kiosk at its far end (granite counter with a marble top and steel foot rail, back
bar with shelves of lit bottles, five stools, a slatted pergola, three pendant globes), bistro tables for
four with umbrellas and lounge pairs between them, festoon string lights on slim posts along both edges
of the seating strip, stone planters with shrubs and flowers along the walking lane, potted palms in the
real round planters, a lit name sign, and one warm shadowless point light. The seating strip is kept off
the lane: on the west deck the lane west of the seating strip stays at least 3 m wide everywhere (3.3 m at
the planters), on the north deck the equivalent strip south of the seating.
  - west deck (x 5600..6440, water +x): A y -7950..-5550 "HALYARD SEAFOOD", B y -3950..-1750
    "TIDE AND TABLE", C y -1150..1250 "MARINA ROW KITCHEN", D y 2750..4950 "CORNER CLUB PATIO".
    The two bay piers (tower_city_bay pier1 y 1700, pier2 y -4300, both east of x 6500) fall in the gaps
    between stretches, with their mouths left clear; the bay's rail_west (x 6485) is never approached
    closer than the seating strip allows.
  - north deck (y 5600..6440, water +y): S1 east end x 5600 westward "CAPSTAN SEAFOOD", S2 x 3100
    westward "NORTH QUAY SOCIAL", S3 x 900 westward "LANTERN ROW BAR". The marina gangway head
    (city_marina, y 5940..6120 at the east corner) is east of S1's bar and stays clear.

North pad harbour walk (jobs 45-47, east sidewalk x 8500..9000, top z -3723 traced): two narrower
seafood patios of bistro tables for two and lounge pairs facing the water, chairs along the walk so the
3 m lane (x 8500..8800) stays clear, umbrellas where job 47's festoon posts (50 cm in from the edge) leave
headroom, a lit name sign at the south end of each, and no bar (the strip is 2 m wide past the lane).
  - "PIER NINE SEAFOOD" y 26600..30200, "EAST HARBOUR SOCIAL" y 33600..37200.

The marina itself (job 29, marx_):
  - "YACHT CLUB LOUNGE" on the fixed landing (deck top -3690, x 6510..7200, y 5700..8200): two lounge
    pairs facing east over the marina on its west strip, a bistro table, a fire-pit lounge at its north
    end, festoon lights along the west rail, and a small lit blade sign. The harbourmaster kiosk, the
    gangway head and the link to the superyacht quay are left clear (every spot checked).
  - "SUNSET DECK": one new floating pontoon east of job 29's fuel dock (x 17406..19606, y 7520..8480,
    deck top -3705 = 45 cm over the water, floats, rub strips, cleats), reached from the fuel dock's open
    east edge (2 cm expansion gap, no gate needed). Glass-and-steel rails on its south, north and east
    edges (the west edge is the entrance), a dock bar at its east end (counter, back bar with lit bottles,
    stools, slatted pergola, sign facing west over the marina), two umbrella tables, a lounge pair, a
    fire-pit lounge and festoon strands. It stays south of y 12000, clear of port_entry's island search
    area, and clear of Ryan's office view strip: every piece of this job sits at y >= 5700, north of
    y -1400..1400.

Clearance: allow_water=True, as jobs 29 and 47 use for the marina and the north pad (both stand in
city_clear's bay-water rectangles). That only opens the fixed rectangles above; every land piece still
has to trace to its known deck level (promenade paving, north-pad sidewalk, landing deck, all within a
few cm) before it is built, so nothing is ever stood on water by mistake. Pieces that stand on a claimed
deck start 1 cm above its top (touching, not overlapping, no coplanar faces).

Builders reused under the hmrx_ prefix (copied, as the other life scripts do, because those scripts run
their main() on import): Batch/Frame/ism_actor and the furniture (bistro chairs, marble tables, octagonal
umbrellas, lounge chairs, lanterns), string-light strands and materials from rw_life.py; the short-trace
surface check and hidden-actor skip from bayx_north_life.py; the pontoon deck/float/rub-strip look and
the 2 cm expansion-gap margin from city_marina.py. Materials reused from the street-life, storefront and
bay kits on main; new flat materials only in /Game/City/Hangout/Marina. Everything instanced: one ISM
actor per part and material. Lights are warm, shadowless points (bar pergolas, fire pits, one per patio).

Photoreal pass (pass_hang_marina, job 470, Dec 13): same 11 places, same prefix and folder, same claimed
footprints. Two placements moved because the originals could never build (each was blocked by this script's
own clearance claim, proved by simulating the claim sequence): the first planter in every promenade stretch
moves ly 520 -> 505 and shortens 210 -> 200 cm (its end overlapped the festoon post's claim at ly 640 by 1 cm),
and the landing's third festoon post moves y 8100 -> 8170 (the fire-lounge claim swallowed its spot; the
landing deck runs to y 8200). Bug fixes: lounge-chair legs floated 2 cm over the deck and their back cushions
floated 1 cm in front of the back posts; bar/sign LED strips cast shadows and the sign LEDs floated off their
panels; the bar-stool footring was a solid disc; the fire coals sat on top of a solid drum and the flames
inside them; umbrella bulbs floated below their ribs; bottle liquids were sealed inside opaque bodies.
Look: sunset-deck rails are now translucent glass captured in a steel bottom channel and butted into the
posts and handrail; bottles are translucent amber/green shells over the glowing liquid cores; shelf LEDs
under both back-bar shelves, pendant caps, sign hangers and a sunset fascia bracket; table edge bands sit
0.6 cm below the tops (no near-coplanar faces); cleats claimed and the pontoon claim covers its rub strips.
Soil is neutral near-black (no browns). No actor hidden, nothing destroyed but hmrx_*.

Run in the live editor (PC session only, after jobs 29 and 47):  py "Scripts/hang_marina.py"
Log: hang_marina.txt next to this script. Never saves. Safe to re-run: destroys every hmrx_* actor first.
Units are cm, z is up, +x toward the bay, +y north.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "hmrx_"
FOLDER = "City/Hangout/Marina"
ASSETS = "/Game/City/Hangout/Marina"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"
LEAF_A = "/Game/City/StreetLife/SM_Lifex_LeafA"
LEAF_B = "/Game/City/StreetLife/SM_Lifex_LeafB"

WATER_Z = -3750.0
PROM_Z = -3698.6            # promx_ paving top on the west/north decks (out_promenade.PZ)
PAD_Z = -3723.0             # north-pad sidewalk top (bayx_north_blocks.json levels)
LAND_Z = -3690.0            # city_marina fixed landing deck top
DECK_Z = -3705.0            # city_marina floating pontoon deck top (45 cm over the water)
MARGIN = 15.0               # cm: furniture checks (bayx_north_life's margin); butting decks use their own gaps

L = []
STAT = {}
TEXT_Q = []                 # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                # (label, x, y, z, intensity, radius)
IGNORE = []                 # actors traces skip: ours (none mid-run) and all-hidden actors (job 45's old towers)


def log(msg):
    L.append(str(msg))
    print("[hmrx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing (rw_life.py)
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass", "flame", "flower", "liquid")
NO_SHADOW_KEYS = {"rail_glass", "bottle_body", "bottle_neck"}   # glass parts cast no shadow; *_led by suffix below


class Batch:
    """Queues instances by (part, mesh, material) and turns each queue into one ISM actor at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
        self._add(key, mesh, mat, xform(x, y, z, yaw, pitch, s, sy, sz, roll))

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts,
                      shadow=not (key.startswith(NO_SHADOW) or key.endswith("_led") or key in NO_SHADOW_KEYS))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the frame's heading in the world."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, x, y, self.oz + lz, self.yaw + yaw, s, sy, sz, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        """normal_deg is the outward normal's angle from local +x (so -ly toward the lane is -90)."""
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                           unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials (rw_life pattern)
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/MI/"
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "stone_pale": (SF + "MI_SF_PaleStone", "M_Hmrx_PaleStone", (0.62, 0.61, 0.58), 0.62, 0.0, 0.0),
    "planter": (LX + "M_Lifex_PlanterStone", "M_Hmrx_PlanterStone", (0.55, 0.55, 0.53), 0.70, 0.0, 0.0),
    "granite": (SF + "MI_SF_BlackStone", "M_Hmrx_BlackStone", (0.025, 0.024, 0.026), 0.18, 0.0, 0.0),
    "bmetal": (SF + "MI_SF_BlackMetal", "M_Hmrx_BlackMetal", (0.02, 0.02, 0.022), 0.40, 0.85, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_Hmrx_Steel", (0.56, 0.56, 0.57), 0.32, 1.0, 0.0),
    "steel_bay": ("/Game/Bay/M_Bay_Steel", "M_Hmrx_BaySteel", (0.45, 0.46, 0.47), 0.40, 0.85, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Hmrx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "glass": (SF + "MI_SF_Glass", "M_Hmrx_Glass", (0.03, 0.045, 0.06), 0.03, 0.4, 0.0),
    "glass_dark": ("/Game/Bay/MI_Bay_DarkGlass", "M_Hmrx_DarkGlass", (0.03, 0.05, 0.07), 0.08, 0.35, 0.0),
    "soil": (LX + "M_Lifex_Soil", "M_Hmrx_Soil", (0.020, 0.020, 0.020), 0.95, 0.0, 0.0),
    "leaf": (LX + "MI_Lifex_Leaf_s1", "M_Hmrx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "leaf2": (LX + "MI_Lifex_Leaf_shrub_a", "M_Hmrx_Leaf2", (0.04, 0.09, 0.03), 0.6, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Hmrx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "wire": (LX + "M_Lifex_Wire", "M_Hmrx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (SF + "MI_SF_WarmStrip", "M_Hmrx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "lens": (SF + "MI_SF_WarmDisc", "M_Hmrx_WarmDisc", (1.0, 0.85, 0.65), 0.5, 0.0, 14.0),
    "flame": (SF + "MI_SF_Amber", "M_Hmrx_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "canvas_cream": (LX + "M_Lifex_UmbCream", "M_Hmrx_CanvasCream", (0.60, 0.57, 0.5), 0.85, 0.0, 0.0),
    "canvas_navy": (LX + "M_Lifex_UmbNavy", "M_Hmrx_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "canvas_sage": (LX + "M_Lifex_UmbSage", "M_Hmrx_CanvasSage", (0.04, 0.16, 0.09), 0.85, 0.0, 0.0),
    "tabletop": (LX + "M_Lifex_TableTop", "M_Hmrx_TableTop", (0.72, 0.72, 0.70), 0.35, 0.0, 0.0),
    "deck_pave": ("/Game/Bay/MI_Bay_PaveLight", "M_Hmrx_DeckPave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "flower_white": (LX + "M_Lifex_FlowerWhite", "M_Hmrx_FlowerWhite", (0.92, 0.90, 0.84), 0.7, 0.0, 0.0),
    "flower_gold": (LX + "M_Lifex_FlowerGold", "M_Hmrx_FlowerGold", (0.85, 0.62, 0.18), 0.7, 0.0, 0.0),
    # new materials (nothing on main fits)
    "marble": (None, "M_Hmrx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "weave_cream": (None, "M_Hmrx_WeaveCream", (0.66, 0.63, 0.56), 0.85, 0.0, 0.0),
    "weave_char": (None, "M_Hmrx_WeaveCharcoal", (0.06, 0.065, 0.07), 0.85, 0.0, 0.0),
    "cushion_white": (None, "M_Hmrx_CushionWhite", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "cushion_char": (None, "M_Hmrx_CushionCharcoal", (0.08, 0.085, 0.09), 0.92, 0.0, 0.0),
    "canvas_white": (None, "M_Hmrx_CanvasWhite", (0.80, 0.80, 0.78), 0.85, 0.0, 0.0),
    "canvas_char": (None, "M_Hmrx_CanvasCharcoal", (0.07, 0.072, 0.078), 0.85, 0.0, 0.0),
    "rubber": (None, "M_Hmrx_Rubber", (0.015, 0.015, 0.016), 0.75, 0.0, 0.0),
    "float_dark": (None, "M_Hmrx_FloatDark", (0.13, 0.14, 0.15), 0.65, 0.0, 0.0),
    "sign_panel": (None, "M_Hmrx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "liquid_amber": (None, "M_Hmrx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Hmrx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.8),
    "coal": (None, "M_Hmrx_Coal", (0.05, 0.04, 0.04), 0.9, 0.0, 0.4),
}
CANVASES = ("canvas_navy", "canvas_cream", "canvas_sage", "canvas_white", "canvas_char")


def make_mat(name, rgb, rough, metal, emit, opacity=None):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
    if opacity is not None:
        m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    if opacity is not None:
        o = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 450)
        o.set_editor_property("r", float(opacity))
        mel.connect_material_property(o, "", MP.MP_OPACITY)
    mel.recompile_material(m)
    return m


def build_materials():
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    # translucent shells the flat spec cannot express: rail glass (hang_business's rail-glass recipe) and
    # bottle bodies over the emissive liquid cores (an opaque body hid the liquid completely)
    M["rail_glass"] = make_mat("M_Hmrx_RailGlass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.18)
    M["bottle_amber"] = make_mat("M_Hmrx_BottleAmber", (0.80, 0.42, 0.10), 0.15, 0.0, 0.25, opacity=0.38)
    M["bottle_green"] = make_mat("M_Hmrx_BottleGreen", (0.08, 0.32, 0.14), 0.15, 0.0, 0.20, opacity=0.38)
    made += 3
    log(f"materials: {reused} reused from the street-life, storefront and bay kits, {made} made in {ASSETS}")
    return M


def load_meshes():
    G = {}
    for key, path in (("palm", PALM), ("round_planter", ROUND_PLANTER), ("leaf_a", LEAF_A), ("leaf_b", LEAF_B)):
        a = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if a is None:
            raise RuntimeError(f"mesh missing on main: {path} (needed for planters and palms)")
        G[key] = a
    return G


# ------------------------------------------------------------------ traces and checks
def trace_down(x, y, z_from, z_to):
    """Top z at x, y between z_from and z_to, as bayx_north_life.trace_z: short traces only from the caller's
    expected level, skipping our own and all-hidden actors (job 45's hidden towers keep collision), HLOD and
    landscape proxies. None on no hit."""
    world = CLEAR.world
    ignore = list(IGNORE)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, z_from), unreal.Vector(x, y, z_to),
                                                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                    unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None
        t = h.to_tuple()
        if not t[0]:
            return None
        a = t[9] if len(t) > 9 else None
        if a is not None and ("HLOD" in a.get_actor_label() or a.get_class().get_name().startswith("Landscape")):
            ignore.append(a)
            continue
        return t[5].z
    return None


def flat_z(f, lx, ly, hx, hy, expected):
    """Mean deck z over a spot's centre and inset corners, traced just either side of the expected level
    (RULES checklist 3: never from the sky). None if any point misses or the spot is not flat within 4 cm."""
    pts = [(lx, ly)]
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pts.append((lx + sx * max(10.0, hx - 12.0), ly + sy * max(10.0, hy - 12.0)))
    zs = []
    for px, py in pts:
        wx, wy = f.w(px, py)
        z = trace_down(wx, wy, expected + 55.0, expected - 55.0)
        if z is None:
            return None
        zs.append(z)
    if max(zs) - min(zs) > 4.0:
        return None
    return sum(zs) / len(zs)


def rect_ok(f, lx0, lx1, ly0, ly1, zl, zh, what, margin=MARGIN):
    x0, x1, y0, y1 = f.aabb(lx0, lx1, ly0, ly1)
    return CLEAR.is_clear(x0, x1, y0, y1, f.oz + zl, f.oz + zh, margin=margin, what=what)


def rect_claim(f, lx0, lx1, ly0, ly1, zl, zh):
    x0, x1, y0, y1 = f.aabb(lx0, lx1, ly0, ly1)
    CLEAR.claim(x0, x1, y0, y1, f.oz + zl, f.oz + zh)


# ------------------------------------------------------------------ furniture (rw_life.py, under hmrx_)
def bistro_chair(f, M, lx, ly, face, weave):
    """A black aluminium bistro chair with a woven seat and back; it faces `face` (frame degrees)."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["bmetal"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):                                      # leg stretchers, front and back
        g.rod("chair_frame", M["bmetal"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):                                      # ... and along both sides
        g.rod("chair_frame", M["bmetal"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M[weave], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    g.slab("chair_frame", M["bmetal"], -22.0, 22.0, -22.0, -20.0, 43.0, 47.0)
    g.slab("chair_frame", M["bmetal"], -22.0, 22.0, 20.0, 22.0, 43.0, 47.0)
    for sy in (-19.0, 19.0):                                    # back posts rake back a little
        g.rod("chair_frame", M["bmetal"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M[weave], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)   # raked to meet the back posts
    g.box("chair_frame", M["bmetal"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def table_round(f, M, lx, ly, r=32.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.4, r + 0.8)
    g.cyl("table_apron", M["bmetal"], 0.0, 0.0, 64.0, 69.0, r * 0.52)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 69.0, 72.0, r * 0.6)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 2.0, 69.0, 3.2)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def table_square(f, M, lx, ly, s=78.0):
    g = f.sub(lx, ly)
    g.slab("table_top", M["marble"], -s / 2, s / 2, -s / 2, s / 2, 72.0, 75.0)
    g.slab("table_nosing", M["marble"], -s / 2 - 0.8, s / 2 + 0.8, -s / 2 - 0.8, s / 2 + 0.8, 73.8, 74.4)
    g.slab("table_apron", M["bmetal"], -s / 2 + 8.0, s / 2 - 8.0, -s / 2 - 8.0, -s / 2 - 8.0, 64.0, 69.0)
    g.slab("table_frame", M["bmetal"], -s / 2 + 4, s / 2 - 4, -s / 2 + 4, s / 2 - 4, 68.0, 72.0)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 2.0, 68.0, 3.6)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 62.0, 6.0, 2.4)
    g.box("table_foot", M["bmetal"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def lantern(f, M, lx, ly, z):
    """A small hurricane lantern on a table: glass chimney, black base and cap, a warm candle inside."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def umbrella(f, M, lx, ly, fabric, r=118.0, h=228.0):
    """An octagonal market umbrella: aluminium pole through the table, eight pitched canvas panels, ribs, a finial,
    a valance and warm bulbs under the ribs (rw_life.py)."""
    g = f.sub(lx, ly, 22.5)
    g.cyl("umbrella_pole", M["steel"], 0.0, 0.0, 2.0, h + 22.0, 2.4)
    g.cyl("umbrella_base", M["granite"], 0.0, 0.0, 0.0, 6.0, 24.0)
    slope = 15.0
    for k in range(8):
        a = k * 45.0
        apo = r * math.cos(math.radians(22.5))
        mid = apo / 2.0
        zc = h + 4.0 + (apo - mid) * math.tan(math.radians(slope))
        x, y = mid * math.cos(math.radians(a)), mid * math.sin(math.radians(a))
        width = 2.0 * r * math.sin(math.radians(22.5)) + 1.0
        g.box("umbrella_canopy", M[fabric], x, y, zc, apo / math.cos(math.radians(slope)), width, 1.8, yaw=a,
              pitch=-slope)
        ex, ey = apo * math.cos(math.radians(a)), apo * math.sin(math.radians(a))
        g.box("umbrella_valance", M[fabric], ex, ey, h - 4.0, 1.2, width, 14.0, yaw=a)
        ra = a + 22.5
        rx, ry = r * math.cos(math.radians(ra)), r * math.sin(math.radians(ra))
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, h + 16.0), (rx * 0.97, ry * 0.97, h + 3.0), 1.2)
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, h - 30.0), (rx * 0.5, ry * 0.5, h + 9.0), 1.0)
        g.ell("bulb", M["bulb"], rx * 0.62, ry * 0.62, h + 6.0, 2.6, 2.6, 3.4)
        g.cyl("bulb_socket", M["black"], rx * 0.62, ry * 0.62, h + 6.0, h + 10.0, 1.1)
    g.cyl("umbrella_finial", M["steel"], 0.0, 0.0, h + 4.0 + apo * math.tan(math.radians(slope)),
          h + 12.0 + apo * math.tan(math.radians(slope)), 7.0)
    _apex = h + 4.0 + apo * math.tan(math.radians(slope))          # the cone's apex at the pole
    g.cyl("umbrella_vent", M[fabric], 0.0, 0.0, _apex + 0.3, _apex + 3.9, 20.0)
    g.cyl("umbrella_vent_cap", M["steel"], 0.0, 0.0, _apex + 0.3 + 3.6, _apex + 4.9, 8.0)


def lounge_chair(f, M, lx, ly, face, cushion):
    """A low outdoor lounge chair: black aluminium frame, deep cushions (rw_life.py)."""
    g = f.sub(lx, ly, face)
    for _sx in (-33.0, 33.0):                                    # legs, not solid sides
        for _sy in (-32.0, 32.0):
            g.box("lounge_frame", M["bmetal"], _sx, _sy, 11.0, 5.0, 5.0, 22.0)   # feet on the deck (was floating 2 cm)
    g.slab("lounge_frame", M["bmetal"], -36.0, 36.0, -35.0, 35.0, 18.0, 22.0)
    for _s in (-1.0, 1.0):                                       # armrests on posts, open underneath
        g.slab("lounge_frame", M["bmetal"], -36.0, 36.0, _s * 31.5, _s * 38.0, 50.0, 56.0)
        for _sx in (-33.0, 33.0):
            g.box("lounge_frame", M["bmetal"], _sx, _s * 34.75, 36.0, 5.0, 5.0, 28.0)
    for _s in (-1.0, 1.0):                                       # an open back: two posts and a low rail
        g.slab("lounge_frame", M["bmetal"], -38.0, -34.0, _s * 28.0, _s * 34.0, 22.0, 72.0)
    g.slab("lounge_frame", M["bmetal"], -38.0, -34.0, -28.0, 28.0, 22.0, 34.0)
    g.slab("lounge_cushion", M[cushion], -33.0, 34.0, -34.0, 34.0, 22.0, 38.0)
    g.box("lounge_cushion", M[cushion], -28.0, 0.0, 54.0, 12.0, 66.0, 34.0, pitch=0.0)   # back face butts the back posts


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 45.8, 46.4, 26.6)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 2.0, 44.0, 2.8)
    g.cyl("table_frame", M["bmetal"], 0.0, 0.0, 0.0, 2.0, 20.0)


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["bmetal"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 62.0, 2.6)
    for k in range(12):                                       # a real foot ring: 12 segments on spokes, not a solid disc
        a = math.radians(k * 30.0)
        g.box("stool_footring", M["steel"], 15.0 * math.cos(a), 15.0 * math.sin(a), 21.2, 7.8, 2.0, 2.2,
              yaw=k * 30.0 + 90.0)
    for k in range(4):
        a = math.radians(k * 90.0)
        g.rod("stool_footring", M["steel"], (0.0, 0.0, 21.2), (15.0 * math.cos(a), 15.0 * math.sin(a), 21.2), 1.6)
    g.cyl("stool_seat", M["cushion_char"], 0.0, 0.0, 62.0, 67.0, 21.0)
    g.cyl("stool_seatrim", M["bmetal"], 0.0, 0.0, 60.0, 62.4, 21.5)


# ------------------------------------------------------------------ clusters (checked by the caller)
def cluster_four(f, M, lx, ly, fabric, weave, cushion):
    """A square table for four with an umbrella: chairs on all four sides, facing in."""
    table_square(f, M, lx, ly)
    bistro_chair(f, M, lx + 56.0, ly, 180.0, weave)
    bistro_chair(f, M, lx - 56.0, ly, 0.0, weave)
    bistro_chair(f, M, lx, ly + 56.0, -90.0, weave)
    bistro_chair(f, M, lx, ly - 56.0, 90.0, weave)
    lantern(f, M, lx + 14.0, ly + 14.0, 75.0)


def cluster_bistro2(f, M, lx, ly, weave, along=False):
    """A round bistro table for two. along=True puts the chairs along the walk (the north-pad strip)."""
    table_round(f, M, lx, ly, r=34.0)
    if along:
        bistro_chair(f, M, lx, ly + 58.0, -90.0, weave)
        bistro_chair(f, M, lx, ly - 58.0, 90.0, weave)
    else:
        bistro_chair(f, M, lx + 58.0, ly, 180.0, weave)
        bistro_chair(f, M, lx - 58.0, ly, 0.0, weave)
    lantern(f, M, lx + 10.0, ly + 8.0, 75.0)


def cluster_lounge(f, M, lx, ly, cushion, face=0.0):
    """Two lounge chairs side by side facing `face` (0 = frame +x, toward the water), a side table between."""
    c, s = math.cos(math.radians(face)), math.sin(math.radians(face))
    for off in (-52.0, 52.0):
        lounge_chair(f, M, lx - s * off, ly + c * off, face, cushion)
    side_table(f, M, lx - 4.0, ly)
    lantern(f, M, lx - 4.0, ly, 47.0)


def fire_pit(f, M, lx, ly):
    """A steel fire bowl with charcoal logs and a glowing coal bed."""
    g = f.sub(lx, ly)
    g.cyl("fire_bowl", M["bmetal"], 0.0, 0.0, 4.0, 30.0, 47.0)
    g.cyl("fire_rimband", M["granite"], 0.0, 0.0, 28.0, 33.0, 50.0)
    g.cyl("fire_base", M["bmetal"], 0.0, 0.0, 0.0, 5.0, 30.0)
    g.cyl("fire_coals", M["coal"], 0.0, 0.0, 30.0, 32.5, 34.0)      # coal bed recessed in the bowl, rim proud of it
    g.ell("flame_coals", M["flame"], 0.0, 0.0, 34.0, 17.0, 17.0, 3.0)
    for a in (20.0, 80.0, 140.0):
        dx, dy = 30.0 * math.cos(math.radians(a)), 30.0 * math.sin(math.radians(a))
        g.rod("fire_log", M["coal"], (-dx, -dy, 35.0), (dx, dy, 35.0), 6.0)


def fire_lounge(f, M, lx, ly, cushion):
    """Four lounge chairs round a fire pit, facing the centre."""
    fire_pit(f, M, lx, ly)
    lounge_chair(f, M, lx + 98.0, ly, 180.0, cushion)
    lounge_chair(f, M, lx - 98.0, ly, 0.0, cushion)
    lounge_chair(f, M, lx, ly + 98.0, -90.0, cushion)
    lounge_chair(f, M, lx, ly - 98.0, 90.0, cushion)


def bottle_row(f, M, ly, z, xs, phase):
    """Lit bottles along a back-bar shelf: glass body and neck over an amber or green liquid."""
    for i, lx in enumerate(xs):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        body = M["bottle_amber" if liq.endswith("amber") else "bottle_green"]
        f.cyl("bottle_body", body, lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", body, lx, ly, z + 21.0, z + 29.0, 1.7)


def build_bar(f, M, name, tag, cb):
    """The end-of-stretch bar in a promenade frame (lx across toward the water, ly along toward the bar).

    cb is the counter front's ly. Counter across lx -210..210, bartender gap, back bar with two lit
    shelves, five stools on the cluster side, a slatted pergola over all of it, pendants, LEDs and the
    lit name on the pergola's front fascia facing back down the stretch (-ly). Checked and claimed whole.
    """
    bb = cb + 215.0                       # back-bar cabinet front
    x0, x1, y0, y1 = -232.0, 232.0, cb - 66.0, bb + 78.0
    if not rect_ok(f, x0, x1, y0, y1, 1.0, 292.0, f"bar {name}"):
        return False
    # counter: granite body, marble top with an overhang, vertical steel reveals on the front, a foot rail
    f.box("bar_counter", M["granite"], 0.0, cb + 27.0, 54.0, 420.0, 55.0, 108.0)
    f.box("bar_counter_top", M["marble"], 0.0, cb + 27.0, 110.0, 450.0, 71.0, 4.0)
    f.box("bar_counter_nosing", M["marble"], 0.0, cb - 1.75, 107.0, 450.0, 2.5, 2.0)
    for lx in range(-195, 196, 30):
        f.box("bar_reveal", M["steel"], float(lx), cb - 1.0, 54.0, 3.0, 1.6, 96.0)
    f.box("bar_footrail", M["steel"], 0.0, cb - 17.0, 27.0, 400.0, 3.0, 3.0)
    for lx in (-180.0, -90.0, 0.0, 90.0, 180.0):      # foot-rail brackets back to the counter front
        f.box("bar_footrail_arm", M["steel"], lx, cb - 9.0, 27.0, 3.0, 17.0, 2.0)
    f.box("bar_led", M["led"], 0.0, cb - 1.3, 104.0, 420.0, 1.6, 1.8)
    # back bar: cabinet, two shelves with bottles, a dark-glass mirror behind
    f.box("bar_backcab", M["granite"], 0.0, bb + 25.0, 52.0, 420.0, 50.0, 104.0)
    f.box("bar_backtop", M["marble"], 0.0, bb + 25.0, 105.75, 440.0, 60.0, 3.5)
    for sx in (-205.0, 205.0):
        f.box("bar_shelfpost", M["bmetal"], sx, bb + 38.0, 160.0, 5.0, 5.0, 112.0)
    for z in (140.0, 182.0):
        f.slab("bar_shelf", M["granite"], -208.0, 208.0, bb + 26.0, bb + 50.0, z, z + 3.0)
        f.box("bar_shelf_led", M["led"], 0.0, bb + 25.2, z - 1.0, 416.0, 1.6, 2.0)   # under-shelf strip over the bottles
    f.box("glass_mirror", M["glass_dark"], 0.0, bb + 52.0, 162.0, 416.0, 1.4, 118.0)
    xs = [float(v) for v in range(-190, 191, 24)]
    bottle_row(f, M, cb + 48.0, 112.0, xs[::2], 1)   # service bottles along the back of the counter top
    bottle_row(f, M, bb + 25.0, 107.5, xs, 0)
    bottle_row(f, M, bb + 38.0, 143.0, xs, 1)
    bottle_row(f, M, bb + 38.0, 185.0, xs, 2)
    # stools on the cluster side of the counter
    for lx in (-160.0, -80.0, 0.0, 80.0, 160.0):
        bar_stool(f, M, lx, cb - 42.0)
    # slatted pergola: four posts, side beams, slats across, LED strip along the front beam
    for px in (-208.0, 208.0):
        for py in (cb - 28.0, bb + 66.0):
            f.box("bar_post", M["stone_pale"], px, py, 142.0, 8.0, 8.0, 284.0)
    for px in (-208.0, 208.0):
        f.box("bar_beam", M["stone_pale"], px, (cb - 28.0 + bb + 66.0) / 2.0, 280.0, 9.0, bb + 94.0 - cb, 10.0)
    ly = cb - 40.0
    while ly <= bb + 74.0:
        f.box("bar_slat", M["stone_pale"], 0.0, ly, 278.0, 452.0, 12.0, 6.0)
        ly += 28.0
    f.box("bar_beam_led", M["led"], 0.0, cb - 40.0, 274.0, 410.0, 1.6, 2.0)
    # pendant globes over the counter
    for lx in (-130.0, 0.0, 130.0):
        f.rod("bar_pendant_wire", M["black"], (lx, cb + 27.0, 276.0), (lx, cb + 27.0, 222.0), 1.2)
        f.cyl("bar_pendant_cap", M["black"], lx, cb + 27.0, 218.0, 224.0, 3.0)
        f.ell("bulb_pendant", M["bulb"], lx, cb + 27.0, 214.0, 7.0, 7.0, 8.0)
    # lit name on the front fascia of the pergola, facing back down the stretch (ends land on the posts)
    f.box("sign_fascia", M["sign_panel"], 0.0, cb - 34.0, 238.0, 416.0, 4.0, 56.0)
    for lx in (-180.0, 180.0):                                       # steel hangers up to the first slat
        f.box("sign_hanger", M["bmetal"], lx, cb - 34.0, 270.0, 3.0, 3.0, 18.0)
    f.text(f"{tag}_bar", name, 0.0, cb - 37.5, 238.0, -90.0, 17.0, WHITE_TEXT)
    wx, wy = f.w(0.0, (cb + bb) / 2.0)
    LIGHT_Q.append((f"bar_{tag}", wx, wy, f.oz + 235.0, 900.0, 1300.0))
    rect_claim(f, x0, x1, y0, y1, 1.0, 292.0)
    count("bars")
    return True


def planter(f, M, G, lx, ly, length, tag):
    """A hollow stone planter (walls, soil, granite coping) with shrub clusters and flowers, along the lane."""
    if not rect_ok(f, lx - 28.0, lx + 28.0, ly - length / 2.0, ly + length / 2.0, 1.0, 130.0, f"planter {tag}"):
        return False
    hw = length / 2.0
    f.box("planter_wall", M["planter"], lx - 18.0, ly, 28.0, 4.0, length, 56.0)
    f.box("planter_wall", M["planter"], lx + 18.0, ly, 28.0, 4.0, length, 56.0)
    f.box("planter_wall", M["planter"], lx, ly - hw + 2.0, 28.0, 40.0, 4.0, 56.0)
    f.box("planter_wall", M["planter"], lx, ly + hw - 2.0, 28.0, 40.0, 4.0, 56.0)
    f.slab("planter_soil", M["soil"], lx - 16.0, lx + 16.0, ly - hw + 4.0, ly + hw - 4.0, 42.0, 48.0)
    for sx in (-18.0, 18.0):
        f.box("planter_coping", M["granite"], lx + sx, ly, 58.0, 7.0, length + 4.0, 4.0)
    f.box("planter_coping", M["granite"], lx, ly - hw + 2.0, 58.0, 47.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], lx, ly + hw - 2.0, 58.0, 47.0, 7.0, 4.0)
    for i, dy in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        leaf = G["leaf_a"] if (i + sum(tag.encode())) % 2 else G["leaf_b"]
        f.mesh("leaf_shrub", leaf, M["leaf2"], lx, ly + dy, 52.0, yaw=(i * 120.0 + 35.0) % 360.0, s=0.46, sz=0.34)
    for i, dy in enumerate((-hw + 45.0, -hw / 6.0, hw / 6.0, hw - 45.0)):
        f.ell("flower_dot", M["flower_white" if i % 2 else "flower_gold"], lx + (10.0 if i % 2 else -10.0),
              ly + dy, 56.0, 3.2, 3.2, 2.6)
    rect_claim(f, lx - 28.0, lx + 28.0, ly - length / 2.0, ly + length / 2.0, 1.0, 130.0)
    count("planters")
    return True


def palm_planter(f, M, G, lx, ly, tag, yaw):
    """A palm in the real round planter (street_life's lathe-turned mesh) with an in-deck uplight lens."""
    if not rect_ok(f, lx - 85.0, lx + 62.0, ly - 62.0, ly + 62.0, 1.0, 130.0, f"palm planter {tag}"):
        return False
    if not rect_ok(f, lx - 45.0, lx + 45.0, ly - 45.0, ly + 45.0, 130.0, 660.0, f"palm crown {tag}", margin=5.0):
        return False
    rs = 55.0 / 61.0
    f.mesh("round_planter", G["round_planter"], M["planter"], lx, ly, 0.0, yaw=0.0, s=rs)
    f.cyl("palm_soil", M["soil"], lx, ly, 45.0 * rs, 47.0, 49.0)
    f.mesh("palm", G["palm"], None, lx, ly, 46.0, yaw=yaw, s=0.68)
    f.cyl("uplight_body", M["black"], lx - 72.0, ly, 0.0, 2.0, 8.0)
    f.cyl("lens_uplight", M["lens"], lx - 72.0, ly, 2.0, 3.0, 5.5)
    rect_claim(f, lx - 85.0, lx + 62.0, ly - 62.0, ly + 62.0, 1.0, 660.0)
    count("palm_planters")
    return True


def sign_post(f, M, lx, ly, name, tag, width=150.0, size=10.5):
    """A lit blade sign on two posts at a stretch entrance, name facing -ly (the approach)."""
    if not rect_ok(f, lx - width / 2.0 - 6.0, lx + width / 2.0 + 6.0, ly - 8.0, ly + 8.0, 1.0, 262.0, f"sign {name}"):
        return False
    for px in (lx - width / 2.0 + 10.0, lx + width / 2.0 - 10.0):
        f.box("sign_post", M["bmetal"], px, ly, 125.0, 5.0, 5.0, 250.0)
        f.cyl("sign_base", M["bmetal"], px, ly, 0.0, 3.0, 11.0)
    f.box("sign_panel", M["sign_panel"], lx, ly, 218.0, width, 4.0, 56.0)
    f.box("sign_led", M["led"], lx, ly - 2.4, 188.0, width - 16.0, 1.6, 2.0)   # sunk 0.4 cm into the panel face, not floating
    f.text(f"{tag}_sign", name, lx, ly - 4.5, 218.0, -90.0, size, WHITE_TEXT)
    rect_claim(f, lx - width / 2.0 - 6.0, lx + width / 2.0 + 6.0, ly - 8.0, ly + 8.0, 1.0, 262.0)
    count("signs")
    return True


def festoon_post(f, M, lx, ly, tag):
    # 5 cm margin: on the landing the post stands 29 cm inside the west rail line, between its posts
    if not rect_ok(f, lx - 16.0, lx + 16.0, ly - 16.0, ly + 16.0, 1.0, 264.0, f"festoon post {tag}", margin=5.0):
        return False
    f.cyl("festoon_base", M["bmetal"], lx, ly, 0.0, 2.5, 12.0)
    f.cyl("festoon_post", M["black"], lx, ly, 2.5, 260.0, 2.3)
    f.ell("festoon_cap", M["black"], lx, ly, 261.0, 3.2, 3.2, 3.2)
    rect_claim(f, lx - 16.0, lx + 16.0, ly - 16.0, ly + 16.0, 1.0, 264.0)
    return True


def strand(B, M, f, a, b, top=258.0):
    """One sagging festoon strand between two frame-local posts (lx, ly) at height top."""
    ax, ay = f.w(*a)
    bx, by = f.w(*b)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(B, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            B.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            B.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ places
def build_prom_stretch(B, M, G, tag, name, origin, yaw, fabric, weave, cushion, flower_seed):
    """One promenade stretch on a traced deck. Frame: lx toward the water, ly along toward the bar.
    origin is the stretch's near-end centre (world), yaw its heading. Bar counter front at ly 2180."""
    f0 = Frame(B, origin[0], origin[1], PROM_Z, yaw)
    zs = []
    for ly in (300.0, 1200.0, 2100.0):
        wx, wy = f0.w(0.0, ly)
        z = trace_down(wx, wy, PROM_Z + 55.0, PROM_Z - 55.0)
        if z is not None:
            zs.append(z)
    if len(zs) < 2 or max(zs) - min(zs) > 5.0:
        log(f"{name}: promenade deck not traced flat near ({origin[0]:.0f},{origin[1]:.0f}): {zs}; skipped")
        return False
    deck_z = sum(zs) / len(zs)
    f = Frame(B, origin[0], origin[1], deck_z, yaw)
    made = 0
    bar_cb = 2180.0
    if build_bar(f, M, name, tag, bar_cb):
        made += 1
    # clusters: four-top with umbrella, lounge pair, four-top with umbrella, lounge pair, 640 apart
    kinds = (("four", True), ("lounge", False), ("four", True), ("lounge", False))
    cluster_lys = (180.0, 820.0, 1460.0, 1850.0)
    clusters = 0
    for i, (kind, want_umb) in enumerate(kinds):
        ly = cluster_lys[i]
        if ly > bar_cb - 300.0:
            continue
        z = flat_z(f, 0.0, ly, 95.0, 95.0, deck_z)
        if z is None:
            log(f"  {name}: cluster at ly {ly:.0f} skipped: ground not flat at promenade level")
            continue
        cf = Frame(B, f.ox, f.oy, z, yaw)
        if kind == "four":
            if not rect_ok(cf, -95.0, 95.0, ly - 95.0, ly + 95.0, 1.0, 130.0, f"{name} four-top"):
                continue
            cluster_four(cf, M, 0.0, ly, fabric, weave, cushion)
            rect_claim(cf, -95.0, 95.0, ly - 95.0, ly + 95.0, 1.0, 130.0)
            if want_umb and rect_ok(cf, -122.0, 122.0, ly - 122.0, ly + 122.0, 195.0, 268.0,
                                    f"{name} umbrella", margin=5.0):
                umbrella(cf, M, 0.0, ly, fabric)
                rect_claim(cf, -122.0, 122.0, ly - 122.0, ly + 122.0, 195.0, 268.0)
                count("umbrellas")
            count("four_tops")
        else:
            if not rect_ok(cf, -52.0, 82.0, ly - 98.0, ly + 98.0, 1.0, 110.0, f"{name} lounge pair"):
                continue
            cluster_lounge(cf, M, 28.0, ly, cushion, face=0.0)
            rect_claim(cf, -52.0, 82.0, ly - 98.0, ly + 98.0, 1.0, 110.0)
            count("lounge_pairs")
        clusters += 1
    # festoon posts along both strip edges and the strands between them
    post_lys = [0.0, 640.0, 1280.0, 1760.0]
    posts = {}
    for side_lx in (-215.0, 215.0):
        for ly in post_lys:
            posts[(side_lx, ly)] = festoon_post(f, M, side_lx, ly, f"{tag} {side_lx:.0f}/{ly:.0f}")
    for side_lx in (-215.0, 215.0):
        for a, b in zip(post_lys, post_lys[1:]):
            if posts.get((side_lx, a)) and posts.get((side_lx, b)):
                strand(B, M, f, (side_lx, a), (side_lx, b))
                count("string_strands")
    # planters along the lane edge, a palm at the entrance, the name sign
    for ly, plen in ((505.0, 200.0), (1420.0, 210.0)):   # first planter ends clear of the ly 640 post's claim
        planter(f, M, G, -238.0, ly, plen, f"{tag} {ly:.0f}")
    palm_planter(f, M, G, -218.0, -170.0, f"{tag} entrance", yaw=(flower_seed * 47.0) % 360.0)
    sign_post(f, M, -218.0, -330.0, name, tag)
    wx, wy = f.w(0.0, 1050.0)
    LIGHT_Q.append((f"patio_{tag}", wx, wy, deck_z + 255.0, 650.0, 1200.0))
    ok = made + clusters >= 3
    log(f"{name}: {'built' if ok else 'mostly skipped'}: bar {'yes' if made else 'no'}, {clusters} clusters, "
        f"deck z {deck_z:.1f}")
    return ok


def build_north_pad(B, M, G, tag, name, x, y0, fabric, weave, cushion):
    """A harbour-walk patio on the north pad's east sidewalk (x 8500..9000): lane x 8500..8800 kept clear,
    tables for two (chairs along the walk) and lounge pairs facing the water in the 2 m strip past it."""
    f0 = Frame(B, x, y0, PAD_Z, 0.0)
    samples = []
    for ly in (400.0, 1800.0, 3200.0):
        wx, wy = f0.w(0.0, ly)
        z = trace_down(wx, wy, PAD_Z + 55.0, PAD_Z - 55.0)
        if z is not None:
            samples.append(z)
    if len(samples) < 2 or max(samples) - min(samples) > 5.0:
        log(f"{name}: north-pad sidewalk not traced flat at x {x:.0f}, y {y0:.0f}: {samples}; skipped")
        return False
    deck_z = sum(samples) / len(samples)
    f = Frame(B, x, y0, deck_z, 0.0)
    clusters = 0
    for i in range(6):
        ly = 250.0 + i * 640.0
        z = flat_z(f, 0.0, ly, 60.0, 98.0, deck_z)
        if z is None:
            log(f"  {name}: cluster at ly {ly:.0f} skipped: ground not flat at sidewalk level")
            continue
        cf = Frame(B, x, y0, z, 0.0)
        if i % 2 == 0:
            if not rect_ok(cf, -52.0, 52.0, ly - 92.0, ly + 92.0, 1.0, 130.0, f"{name} bistro"):
                continue
            cluster_bistro2(cf, M, 0.0, ly, weave, along=True)
            rect_claim(cf, -52.0, 52.0, ly - 92.0, ly + 92.0, 1.0, 130.0)
            count("bistro2_np")
        else:
            if not rect_ok(cf, -48.0, 48.0, ly - 98.0, ly + 98.0, 1.0, 110.0, f"{name} lounge pair"):
                continue
            cluster_lounge(cf, M, 0.0, ly, cushion, face=0.0)
            rect_claim(cf, -48.0, 48.0, ly - 98.0, ly + 98.0, 1.0, 110.0)
            count("lounge_pairs_np")
        # shade where job 47's festoon posts leave headroom (the canopy may hang a few cm past the edge);
        # the pole goes through the bistro table, or the lounge pair's side table
        umb_x = 0.0 if i % 2 == 0 else -4.0
        if rect_ok(cf, umb_x - 122.0, umb_x + 122.0, ly - 122.0, ly + 122.0, 195.0, 268.0,
                   f"{name} umbrella", margin=5.0):
            umbrella(cf, M, umb_x, ly, fabric)
            rect_claim(cf, umb_x - 122.0, umb_x + 122.0, ly - 122.0, ly + 122.0, 195.0, 268.0)
            count("umbrellas")
        clusters += 1
    sign_post(f, M, 0.0, -180.0, name, tag, width=170.0, size=11.0)
    wx, wy = f.w(0.0, 1800.0)
    LIGHT_Q.append((f"patio_{tag}", wx, wy, deck_z + 260.0, 550.0, 1100.0))
    ok = clusters >= 2
    log(f"{name}: {'built' if ok else 'mostly skipped'}: {clusters} clusters on the east harbour walk, "
        f"sidewalk z {deck_z:.1f}, lane x 8500..8800 clear")
    return ok


def build_landing_lounge(B, M, G):
    """Yacht club lounge clusters on job 29's fixed landing: west strip lounge pairs facing the marina,
    a bistro table, a fire-pit lounge at the north end, festoon strands along the west rail, blade sign."""
    f = Frame(B, 0.0, 0.0, LAND_Z, 0.0)      # world frame: lx = world x, ly = world y
    clusters = 0

    def traced(cx, cy, hx, hy):
        return flat_z(f, cx, cy, hx, hy, LAND_Z)

    for cy in (7000.0, 7400.0):
        z = traced(6640.0, cy, 52.0, 98.0)
        if z is None:
            log(f"  yacht club lounge pair at y {cy:.0f} skipped: landing deck not traced flat there")
            continue
        cf = Frame(B, 0.0, 0.0, z, 0.0)
        if not rect_ok(cf, 6592.0, 6688.0, cy - 98.0, cy + 98.0, 1.0, 110.0, "landing lounge pair"):
            continue
        cluster_lounge(cf, M, 6640.0, cy, "cushion_white", face=0.0)
        rect_claim(cf, 6592.0, 6688.0, cy - 98.0, cy + 98.0, 1.0, 110.0)
        clusters += 1
        count("lounge_pairs_landing")
    z = traced(6680.0, 7720.0, 88.0, 92.0)
    if z is not None:
        cf = Frame(B, 0.0, 0.0, z, 0.0)
        if rect_ok(cf, 6592.0, 6768.0, 7628.0, 7812.0, 1.0, 130.0, "landing bistro"):
            cluster_bistro2(cf, M, 6680.0, 7720.0, "weave_cream", along=False)
            rect_claim(cf, 6592.0, 6768.0, 7628.0, 7812.0, 1.0, 130.0)
            if rect_ok(cf, 6558.0, 6802.0, 7598.0, 7842.0, 195.0, 268.0, "landing umbrella", margin=5.0):
                umbrella(cf, M, 6680.0, 7720.0, "canvas_navy")
                rect_claim(cf, 6558.0, 6802.0, 7598.0, 7842.0, 195.0, 268.0)
                count("umbrellas")
            clusters += 1
            count("bistro_landing")
    else:
        log("  landing bistro skipped: deck not traced flat at (6680,7720)")
    z = traced(6680.0, 8000.0, 140.0, 140.0)
    if z is not None:
        cf = Frame(B, 0.0, 0.0, z, 0.0)
        if rect_ok(cf, 6540.0, 6820.0, 7860.0, 8140.0, 1.0, 110.0, "landing fire lounge"):
            fire_lounge(cf, M, 6680.0, 8000.0, "cushion_white")
            rect_claim(cf, 6540.0, 6820.0, 7860.0, 8140.0, 1.0, 110.0)
            clusters += 1
            count("fire_lounges")
            LIGHT_Q.append(("fire_landing", 6680.0, 8000.0, z + 95.0, 800.0, 750.0))
    else:
        log("  landing fire lounge skipped: deck not traced flat at (6680,8000)")
    # festoon posts inside the west rail line, strands along it over the lounge chairs' backs
    wf = Frame(B, 0.0, 0.0, LAND_Z, 0.0)
    built_posts = []
    for py in (6900.0, 7500.0, 8170.0):   # 8170, not 8100: the fire-lounge claim swallowed the 8100 spot
        if festoon_post(wf, M, 6545.0, py, f"landing {py:.0f}"):
            built_posts.append(py)
    for a, b in zip(built_posts, built_posts[1:]):
        if b - a <= 700.0:
            strand(B, M, wf, (6545.0, a), (6545.0, b))
            count("string_strands")
    # blade sign facing south (the gangway approach), two posts on the landing's west strip
    if rect_ok(wf, 6548.0, 6662.0, 6840.0, 6860.0, 1.0, 262.0, "landing sign"):
        for px in (6562.0, 6648.0):
            wf.box("sign_post", M["bmetal"], px, 6850.0, 125.0, 5.0, 5.0, 250.0)
            wf.cyl("sign_base", M["bmetal"], px, 6850.0, 0.0, 3.0, 11.0)
        wf.box("sign_panel", M["sign_panel"], 6605.0, 6850.0, 218.0, 112.0, 4.0, 56.0)
        wf.box("sign_led", M["led"], 6605.0, 6847.6, 188.0, 96.0, 1.6, 2.0)
        wf.text("landing_sign", "YACHT CLUB LOUNGE", 6605.0, 6845.5, 218.0, -90.0, 8.5, WHITE_TEXT)
        rect_claim(wf, 6548.0, 6662.0, 6840.0, 6860.0, 1.0, 262.0)
        count("signs")
    ok = clusters >= 2
    log(f"YACHT CLUB LOUNGE (fixed landing): {'built' if ok else 'mostly skipped'}: {clusters} clusters "
        f"on deck top {LAND_Z:.0f}, kiosk and gangway head left clear")
    return ok


def build_sunset_deck(B, M, G):
    """Sunset deck: a new floating pontoon east of job 29's fuel dock, with a dock bar at its east end."""
    f = Frame(B, 17406.0, 7520.0, DECK_Z, 0.0)     # lx east, ly north; deck local z 0 = top -3705
    name = "SUNSET DECK"
    if not rect_ok(f, 0.0, 2200.0, 0.0, 960.0, -115.0, 0.0, "sunset deck pontoon"):
        log(f"{name}: pontoon footprint blocked; skipped")
        return False
    # deck slabs in four segments with 2 cm expansion joints (city_marina's pattern), floats below
    for i in range(4):
        x0 = i * 550.0
        x1 = x0 + 550.0 - (2.0 if i < 3 else 0.0)
        f.slab("sunset_deck", M["deck_pave"], x0, x1, 0.0, 960.0, -15.0, 0.0)
        f.slab("sunset_float", M["float_dark"], x0 + 60.0, x1 - 60.0, 60.0, 900.0, -115.0, -15.0)
    for (rx0, rx1, ry0, ry1) in ((2200.0, 2204.0, 0.0, 960.0), (0.0, 2200.0, -4.0, 0.0), (0.0, 2200.0, 960.0, 964.0)):
        f.slab("sunset_rub", M["rubber"], rx0, rx1, ry0, ry1, -28.0, -8.0)   # proud of the deck faces, never coplanar
    for cy in (240.0, 480.0, 720.0):                 # cleats on the east berthing edge
        f.box("dock_cleat", M["steel_bay"], 2182.0, cy, 3.5, 10.0, 30.0, 7.0)
    rect_claim(f, -4.0, 2204.0, -4.0, 964.0, -115.0, 0.0)   # claim covers the proud rub strips too
    rect_claim(f, 2176.0, 2188.0, 220.0, 740.0, 0.0, 7.0)    # and the cleats standing on the deck edge

    def glass_rail(run_pts, fixed, axis, skip_end_posts=False):
        """Posts every ~180 cm plus glass bays and a steel handrail along one straight edge.
        axis 'x': the run goes along lx at ly=fixed; axis 'y': along ly at lx=fixed.
        skip_end_posts: the runs either side already put the corner posts there (no duplicates)."""
        lo, hi = run_pts
        n = max(1, int(round((hi - lo) / 180.0)))
        all_posts = [lo + (hi - lo) * i / n for i in range(n + 1)]
        posts = all_posts[1:-1] if skip_end_posts else all_posts
        for p in posts:
            if axis == "x":
                f.cyl("rail_post", M["steel"], p, fixed, 0.0, 102.0, 3.2)
                f.cyl("rail_plate", M["steel"], p, fixed, 0.0, 1.5, 7.0)
            else:
                f.cyl("rail_post", M["steel"], fixed, p, 0.0, 102.0, 3.2)
                f.cyl("rail_plate", M["steel"], fixed, p, 0.0, 1.5, 7.0)
        for a, b in zip(all_posts, all_posts[1:]):
            a2, b2 = a + 2.0, b - 2.0   # glass ends embedded in the posts: no open slits beside them
            if axis == "x":
                f.slab("rail_glass", M["rail_glass"], a2, b2, fixed - 0.7, fixed + 0.7, 12.0, 98.0)
                f.box("rail_channel", M["steel"], (a + b) / 2.0, fixed, 13.0, b - a + 2.0, 3.6, 6.0)
                f.box("rail_hand", M["steel"], (a + b) / 2.0, fixed, 100.0, b - a + 2.0, 5.0, 4.0)
            else:
                f.slab("rail_glass", M["rail_glass"], fixed - 0.7, fixed + 0.7, a2, b2, 12.0, 98.0)
                f.box("rail_channel", M["steel"], fixed, (a + b) / 2.0, 13.0, 3.6, b - a + 2.0, 6.0)
                f.box("rail_hand", M["steel"], fixed, (a + b) / 2.0, 100.0, 5.0, b - a + 2.0, 4.0)

    glass_rail((8.0, 2192.0), 8.0, "x")           # south edge
    glass_rail((8.0, 2192.0), 952.0, "x")         # north edge
    glass_rail((8.0, 952.0), 2192.0, "y", skip_end_posts=True)   # east (west edge is the entrance)
    rect_claim(f, 0.0, 2200.0, 0.0, 16.0, 0.0, 106.0)
    rect_claim(f, 0.0, 2200.0, 944.0, 960.0, 0.0, 106.0)
    rect_claim(f, 2184.0, 2200.0, 0.0, 960.0, 0.0, 106.0)

    # dock bar at the east end: counter facing west, back bar, stools, slatted pergola, sign facing west
    bar_ok = False
    if rect_ok(f, 1565.0, 2010.0, 60.0, 900.0, 1.0, 292.0, "sunset deck bar"):
        bar_ok = True
        f.box("bar_counter", M["granite"], 1680.0, 480.0, 54.0, 55.0, 600.0, 108.0)
        f.box("bar_counter_top", M["marble"], 1680.0, 480.0, 110.0, 75.0, 640.0, 4.0)
        for ly in range(200, 761, 40):
            f.box("bar_reveal", M["steel"], 1651.7, float(ly), 54.0, 1.6, 3.0, 96.0)
        f.box("bar_footrail", M["steel"], 1635.0, 480.0, 27.0, 3.0, 560.0, 3.0)
        for ly in (280.0, 390.0, 480.0, 570.0, 680.0):      # foot-rail brackets back to the counter front
            f.box("bar_footrail_arm", M["steel"], 1644.0, ly, 27.0, 17.0, 3.0, 2.0)
        f.box("bar_led", M["led"], 1651.7, 480.0, 104.0, 1.6, 600.0, 1.8)
        f.box("bar_backcab", M["granite"], 1845.0, 480.0, 52.0, 50.0, 600.0, 104.0)
        f.box("bar_backtop", M["marble"], 1845.0, 480.0, 105.75, 60.0, 640.0, 3.5)
        for sy in (280.0, 680.0):
            f.box("bar_shelfpost", M["bmetal"], 1860.0, float(sy), 160.0, 5.0, 5.0, 112.0)
        for z in (140.0, 182.0):
            f.slab("bar_shelf", M["granite"], 1848.0, 1872.0, 272.0, 688.0, z, z + 3.0)
            f.box("bar_shelf_led", M["led"], 1847.2, 480.0, z - 1.0, 1.6, 416.0, 2.0)   # under-shelf strip
        f.box("glass_mirror", M["glass_dark"], 1874.0, 480.0, 162.0, 1.4, 416.0, 118.0)
        ys = [float(v) for v in range(290, 671, 24)]

        def bottle_row_y(ly, z, phase):
            for i, yy in enumerate(ys):
                liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
                body = M["bottle_amber" if liq.endswith("amber") else "bottle_green"]
                f.cyl("bottle_body", body, ly, yy, z, z + 21.0, 4.4)
                f.cyl("liquid_fill", M[liq], ly, yy, z + 1.0, z + 15.0, 3.7)
                f.cyl("bottle_neck", body, ly, yy, z + 21.0, z + 29.0, 1.7)

        bottle_row_y(1700.0, 112.0, 1)   # service bottles along the back of the counter top
        bottle_row_y(1845.0, 107.5, 0)
        bottle_row_y(1860.0, 143.0, 1)
        bottle_row_y(1860.0, 185.0, 2)
        for ly in (240.0, 360.0, 480.0, 600.0, 720.0):
            bar_stool(f, M, 1590.0, ly)
        for px in (1620.0, 1980.0):
            for py in (90.0, 870.0):
                f.box("bar_post", M["stone_pale"], px, py, 142.0, 8.0, 8.0, 284.0)
        for py in (90.0, 870.0):
            f.box("bar_beam", M["stone_pale"], 1800.0, py, 280.0, 368.0, 9.0, 10.0)
        f.box("bar_beam", M["stone_pale"], 1620.0, 480.0, 280.0, 9.0, 780.0, 10.0)
        lx = 1628.0
        while lx <= 1992.0:
            f.box("bar_slat", M["stone_pale"], lx, 480.0, 278.0, 12.0, 800.0, 6.0)
            lx += 28.0
        for ly in (300.0, 480.0, 660.0):
            f.rod("bar_pendant_wire", M["black"], (1680.0, ly, 276.0), (1680.0, ly, 222.0), 1.2)
            f.cyl("bar_pendant_cap", M["black"], 1680.0, ly, 218.0, 224.0, 3.0)
            f.ell("bulb_pendant", M["bulb"], 1680.0, ly, 214.0, 7.0, 7.0, 8.0)
        # sign on the pergola's west beam line, facing west over the deck and the marina (top meets the beam)
        f.box("sign_fascia", M["sign_panel"], 1615.0, 480.0, 246.5, 6.0, 420.0, 57.0)
        for ly in (360.0, 600.0):                                       # brackets tying the fascia top into the west beam
            f.box("sign_bracket", M["bmetal"], 1619.0, ly, 276.0, 8.0, 3.0, 6.0)
        f.text("sunset_bar", name, 1610.5, 480.0, 246.5, 180.0, 17.0, WHITE_TEXT)
        rect_claim(f, 1565.0, 2010.0, 60.0, 900.0, 1.0, 292.0)
        LIGHT_Q.append(("bar_sunset", 17406.0 + 1750.0, 7520.0 + 480.0, DECK_Z + 235.0, 900.0, 1300.0))
        count("bars")

    clusters = 0
    if rect_ok(f, 280.0, 560.0, 340.0, 620.0, 1.0, 110.0, "sunset fire lounge"):
        fire_lounge(f, M, 420.0, 480.0, "cushion_char")
        rect_claim(f, 280.0, 560.0, 340.0, 620.0, 1.0, 110.0)
        clusters += 1
        count("fire_lounges")
        LIGHT_Q.append(("fire_sunset", 17406.0 + 420.0, 7520.0 + 480.0, DECK_Z + 95.0, 800.0, 750.0))
    for ly in (280.0, 680.0):
        if rect_ok(f, 955.0, 1145.0, ly - 95.0, ly + 95.0, 1.0, 130.0, "sunset four-top"):
            cluster_four(f, M, 1050.0, ly, "canvas_cream", "weave_cream", "cushion_white")
            rect_claim(f, 955.0, 1145.0, ly - 95.0, ly + 95.0, 1.0, 130.0)
            if rect_ok(f, 928.0, 1172.0, ly - 122.0, ly + 122.0, 195.0, 268.0, "sunset umbrella", margin=5.0):
                umbrella(f, M, 1050.0, ly, "canvas_cream")
                rect_claim(f, 928.0, 1172.0, ly - 122.0, ly + 122.0, 195.0, 268.0)
                count("umbrellas")
            clusters += 1
            count("four_tops")
    if rect_ok(f, 1332.0, 1428.0, 382.0, 578.0, 1.0, 110.0, "sunset lounge pair"):
        cluster_lounge(f, M, 1380.0, 480.0, "cushion_char", face=0.0)
        rect_claim(f, 1332.0, 1428.0, 382.0, 578.0, 1.0, 110.0)
        clusters += 1
        count("lounge_pairs")
    posts = {}
    for px, py in ((30.0, 60.0), (30.0, 900.0), (1450.0, 60.0), (1450.0, 900.0)):
        posts[(px, py)] = festoon_post(f, M, px, py, f"sunset {px:.0f}/{py:.0f}")
    for px in (30.0, 1450.0):
        if posts.get((px, 60.0)) and posts.get((px, 900.0)):
            strand(B, M, f, (px, 60.0), (px, 900.0))
            count("string_strands")
    # entrance sign at the west edge, facing the fuel dock approach (normal -lx); clear of the strand at lx 30
    if rect_ok(f, 55.0, 95.0, 425.0, 535.0, 1.0, 262.0, "sunset entrance sign"):
        for py in (435.0, 525.0):
            f.box("sign_post", M["bmetal"], 75.0, py, 125.0, 5.0, 5.0, 250.0)
            f.cyl("sign_base", M["bmetal"], 75.0, py, 0.0, 3.0, 11.0)
        f.box("sign_panel", M["sign_panel"], 75.0, 480.0, 218.0, 4.0, 110.0, 56.0)
        f.box("sign_led", M["led"], 72.6, 480.0, 188.0, 1.6, 94.0, 2.0)   # sunk into the panel face (was floating 1.2 cm)
        f.text("sunset_sign", name, 71.5, 480.0, 218.0, 180.0, 10.5, WHITE_TEXT)
        rect_claim(f, 55.0, 95.0, 425.0, 535.0, 1.0, 262.0)
        count("signs")
    ok = bar_ok and clusters >= 2
    log(f"{name}: {'built' if ok else 'mostly skipped'}: pontoon x 17406..19606, y 7520..8480, bar "
        f"{'yes' if bar_ok else 'no'}, {clusters} clusters, glass rails south/north/east, entrance west")
    return ok


def main():
    log("hang_marina: start (prefix %s, folder %s)" % (P, FOLDER))
    acts = {a.get_actor_label(): a for a in ea.get_all_level_actors()}
    removed = 0
    for label, a in list(acts.items()):
        if label.startswith(P):
            try:
                ea.destroy_actor(a)
                removed += 1
            except Exception as ex:  # noqa: BLE001
                log("destroy failed for %s: %s" % (label, ex))
    log(f"hang_marina: removed {removed} actors with prefix {P} (only hmrx_ actors are ever destroyed)")

    global CLEAR, IGNORE
    mats = build_materials()
    meshes = load_meshes()
    CLEAR = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    IGNORE = []
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            IGNORE.append(a)
            continue
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            IGNORE.append(a)
    log(f"traces skip {len(IGNORE)} actors (own prefix + all-hidden)")

    B = Batch()
    built = []
    # west promenade deck: frame yaw 0 (lx east to the water, ly north toward the bar)
    west = [
        ("westa", "HALYARD SEAFOOD", (6200.0, -7950.0), "canvas_navy", "weave_char", "cushion_white"),
        ("westb", "TIDE AND TABLE", (6200.0, -3950.0), "canvas_cream", "weave_cream", "cushion_char"),
        ("westc", "MARINA ROW KITCHEN", (6200.0, -1150.0), "canvas_sage", "weave_cream", "cushion_white"),
        ("westd", "CORNER CLUB PATIO", (6200.0, 2750.0), "canvas_char", "weave_char", "cushion_char"),
    ]
    for i, (tag, name, origin, fabric, weave, cushion) in enumerate(west):
        if build_prom_stretch(B, mats, meshes, tag, name, origin, 0.0, fabric, weave, cushion, i + 1):
            built.append(name)
    # north promenade deck: frame yaw 90 (lx north to the water, ly west toward the bar); origins at east ends
    north = [
        ("north1", "CAPSTAN SEAFOOD", (5600.0, 6200.0), "canvas_cream", "weave_cream", "cushion_white"),
        ("north2", "NORTH QUAY SOCIAL", (3100.0, 6200.0), "canvas_navy", "weave_char", "cushion_char"),
        ("north3", "LANTERN ROW BAR", (900.0, 6200.0), "canvas_char", "weave_char", "cushion_white"),
    ]
    for i, (tag, name, origin, fabric, weave, cushion) in enumerate(north):
        if build_prom_stretch(B, mats, meshes, tag, name, origin, 90.0, fabric, weave, cushion, i + 5):
            built.append(name)
    # north-pad east harbour walk (sidewalk centre x 8890)
    if build_north_pad(B, mats, meshes, "npa", "PIER NINE SEAFOOD", 8890.0, 26600.0,
                       "canvas_cream", "weave_cream", "cushion_white"):
        built.append("PIER NINE SEAFOOD")
    if build_north_pad(B, mats, meshes, "npb", "EAST HARBOUR SOCIAL", 8890.0, 33600.0,
                       "canvas_navy", "weave_char", "cushion_char"):
        built.append("EAST HARBOUR SOCIAL")
    # the marina: landing lounge, then the new sunset-deck pontoon
    if build_landing_lounge(B, mats, meshes):
        built.append("YACHT CLUB LOUNGE")
    if build_sunset_deck(B, mats, meshes):
        built.append("SUNSET DECK")

    B.flush()
    spawn_texts()
    spawn_lights()
    log("photoreal pass (pass_hang_marina): planter ly 505 and landing post y 8170 moved (own-claim blocks in "
        "the original); lounge feet/cushions grounded, LEDs shadowless and butted, footring segmented, coals "
        "recessed, bottles and rail glass translucent, shelf LEDs, pendant caps, sign hangers")
    log(f"hang_marina: done: {len(built)} of 11 places built ({', '.join(built) or 'none'}); "
        f"{STAT.get('instances', 0)} instanced pieces in {STAT.get('ism_actors', 0)} actors, "
        f"{STAT.get('texts', 0)} name signs, {STAT.get('lights', 0)} point lights, "
        f"{CLEAR.skipped} spots skipped (blocked); bars {STAT.get('bars', 0)}, "
        f"four-tops {STAT.get('four_tops', 0)}, lounge pairs {STAT.get('lounge_pairs', 0) + STAT.get('lounge_pairs_np', 0) + STAT.get('lounge_pairs_landing', 0)}, "
        f"umbrellas {STAT.get('umbrellas', 0)}, planters {STAT.get('planters', 0)}, palm planters {STAT.get('palm_planters', 0)}; "
        f"nothing hidden, nothing destroyed except hmrx_")


try:
    _base = os.path.splitext(os.path.abspath(__file__))[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "hang_marina")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[hmrx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
