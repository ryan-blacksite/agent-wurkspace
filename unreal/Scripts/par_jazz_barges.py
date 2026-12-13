"""793. par_jazz_barges (prefix pjzbx_, folder City/Paradise/JazzBarges).

Job (unreal/Jobs/SWARM.md, table row 793, word for word): "Jazz barges moored on the
river: barges with a small stage, a bar and deck seating, a gangway to the walk".

Governing text: the utopia rule at the top of SWARM.md (Dec 13: every city job adds
places where people gather and talk; this is a virtual world), the City build-out rules
in RULES.md (additions only, every spot checked clear with Scripts/city_clear.py,
never move/hide/delete anything built), the "Outside cleanup" look (whites, greys,
glass, brushed and dark metal, no browns, invented names) and the "Wave 2" rules
(model rule, no people, no real brands, self-review passes in the hand-in). Nothing
is hidden or removed except this job's own pjzbx_* actors at the start of a re-run.

What it builds (up to three jazz barges on the River Walk loop; each is fully checked
before anything is queued and skipped + logged whole when blocked): a steel pontoon
barge (gloss hull paint in navy / deep teal / oxblood, rub strake, pale boot-top stripe
at the waterline, warm lit portholes, fenders on the lane side, deck in three slabs
with 2 cm expansion gaps) moored along a bank with its lane edge clear of the tour
boats' lanes (centreline offsets +-260 cm, each 280 cm wide, so the hull stops at
430 cm off the centreline). Deck about 90 cm over the lower-river water
(RW_WATER_Z -4360, walkways at RW_WALK_Z -4260), laid out bow to stern:
- Bow: a small stage (raised dark platform with a steel nosing) with a black grand
  piano (rounded bout, keys and fallboard, bench on the deck in front of the stage),
  a double bass in the stage corner, two mic stands, a music stand and a singer's
  stool, a dark backdrop with the barge's lit invented name facing the audience, and
  a lighting truss (two posts, a crossbar, three spot cans with warm lenses) over
  the stage front.
- Mid-deck: alley seating facing the stage and each other: four round marble tables
  with lanterns and velvet-seated bistro chairs (two on the lane side, two on the
  bank side clear of the gangway corridor), and a fore lounge pair facing the stage
  with a side table between them.
- Stern: a bar across the deck (granite back bar with two lit bottle shelves, mirror
  and crates, marble-topped counter on the serving face with foot rail, LED line,
  reveals, glasses and an ice bucket, five stools) under a slatted pergola with
  pendants.
Plus steel rails (posts and two rails, a gangway gap on the bank side), hollow
planters with shrubs on both sides clear of the gangway, festoon string lights on
posts, a lit name panel on the lane side for passing boats, four mooring piles
outside the corners roped to deck bollards, a brow gangway from the deck edge to
traced ground on the walkway, and warm shadowless point lights over the bar, the
audience and the stage. Instanced: one ISM actor per part and material; texts and
lights spawned per barge. No people, no real brands, no browns.

Where (all read from district_plan at run time; nothing here invents its own water):
the River Walk loop, hugging the OUTER bank (centreline offset +650 cm, beam 440 cm,
exactly as par_boat_bars moors) in the three arcs that job 649 does not use - between
the 270-degree bridge and the 300-degree stair (planned theta 285, "BLUE HOUR"),
between the 180-degree bridge and the 205-degree stair (theta 192, "VELVET REED"),
and between the 335-degree stair and the 0-degree bridge (theta 347, "MOON
QUARTET") - sweeping +-14 degrees in 2-degree steps, keeping 13.5 m of arc from a
bridge centre, 24 m from the falls (90 degrees) and 11.5 m from an outer stair (the
gangway lands on the walkway). If the outer bank has no clear spot in an arc, the
inner (island) bank at offset -650 cm is tried around the same theta with the island
stairs as keep-outs. Every candidate must trace open water under all five hull
points, stay inside the channel ring (offset -880..880 cm) and inside RW_SITE, pass
Clearance.is_clear on its whole axis-aligned box (hull, piles, gangway and festoon
height; the box is claimed after a build), and trace a standable gangway shore on
the walkway at a sane slope. The tour boats of rw_life, the boat bars of job 649 and
every other job's pieces stay clear through Clearance.

Clearance: allow_water=True (these barges float; the east half of the loop sits
inside city_clear's bay-water rectangle, so the RW_SITE / channel-ring guards in
this script are what keep the job inside its area). Every actor destroyed at the
start starts with pjzbx_; nothing else is destroyed, hidden, moved or re-materialled.
Materials reused from the bay, street-life and grid kits on main (deck pave, boat
white, boat glass, brushed steel, black, warm bulb, granite); new flat gloss paints
only in /Game/City/Paradise/JazzBarges. Builders copied here because those scripts
run main() on import: Batch/Frame, ism_actor, strand and make_mat from
par_party_barges.py / par_boat_bars.py; ring maths from district_plan.

Run in the live editor (PC session only):
    py "Scripts/par_jazz_barges.py"
Log: par_jazz_barges.txt next to this script. Never saves. Safe to re-run: destroys
every pjzbx_* actor first, touches nothing else.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pjzbx_"
FOLDER = "City/Paradise/JazzBarges"
ASSETS = "/Game/City/Paradise/JazzBarges"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

WZ = DP.RW_WATER_Z                  # lower river water, -4360
DECK_OFF = 90.0                     # deck top over the water
DECK = WZ + DECK_OFF                # -4270 (walkway RW_WALK_Z is -4260)
MARGIN = 50.0                       # cm clearance margin (the city_clear default)

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pjzbx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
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
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass",
             "flame", "flower", "liquid", "mirror", "navlite", "spot", "glassware")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward (along the barge to the bow/stage), +y to its left, z up from oz (deck top)."""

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
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, key, mat, p, q, w, h=None):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w, h)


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


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pjzbx_DeckPave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pjzbx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pjzbx_Glass", (0.02, 0.035, 0.06), 0.05, 0.30, 0.0),
    "steel": ("/Game/City/StreetLife/M_Lifex_BrushedSteel", "M_Pjzbx_Steel", (0.62, 0.63, 0.64), 0.35, 0.9, 0.0),
    "black": ("/Game/City/StreetLife/M_Lifex_Black", "M_Pjzbx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pjzbx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "M_Pjzbx_Granite", (0.16, 0.16, 0.17), 0.35, 0.0, 0.0),
    "hull_navy": (None, "M_Pjzbx_HullNavy", (0.015, 0.040, 0.140), 0.18, 0.0, 0.0),
    "hull_teal": (None, "M_Pjzbx_HullTeal", (0.008, 0.150, 0.160), 0.18, 0.0, 0.0),
    "hull_ox": (None, "M_Pjzbx_HullOxblood", (0.300, 0.020, 0.030), 0.18, 0.0, 0.0),
    "dark": (None, "M_Pjzbx_DarkSteel", (0.10, 0.11, 0.12), 0.45, 0.85, 0.0),
    "marble": (None, "M_Pjzbx_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "wire": (None, "M_Pjzbx_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (None, "M_Pjzbx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "bottle": (None, "M_Pjzbx_Bottle", (0.06, 0.14, 0.10), 0.12, 0.0, 0.0),
    "liquid_amber": (None, "M_Pjzbx_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pjzbx_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.8),
    "leaf": (None, "M_Pjzbx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "soil": (None, "M_Pjzbx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "weave": (None, "M_Pjzbx_Weave", (0.60, 0.60, 0.59), 0.85, 0.0, 0.0),
    "cushion": (None, "M_Pjzbx_Cushion", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "velvet_green": (None, "M_Pjzbx_VelvetGreen", (0.020, 0.120, 0.070), 0.95, 0.0, 0.0),
    "velvet_navy": (None, "M_Pjzbx_VelvetNavy", (0.020, 0.040, 0.120), 0.95, 0.0, 0.0),
    "piano": (None, "M_Pjzbx_PianoBlack", (0.008, 0.008, 0.010), 0.12, 0.10, 0.0),
    "bass": (None, "M_Pjzbx_BassCharcoal", (0.080, 0.070, 0.070), 0.40, 0.0, 0.0),
    "stage": (None, "M_Pjzbx_StageDeck", (0.060, 0.060, 0.065), 0.55, 0.25, 0.0),
    "rope": (None, "M_Pjzbx_Rope", (0.72, 0.72, 0.69), 0.90, 0.0, 0.0),
    "sign": (None, "M_Pjzbx_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "glassware": (None, "M_Pjzbx_Glassware", (0.55, 0.65, 0.68), 0.08, 0.0, 0.0),
    "fender": (None, "M_Pjzbx_Fender", (0.05, 0.05, 0.055), 0.80, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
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
    log(f"materials: {reused} reused, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ furniture (local to a barge frame)
def bistro_chair(f, M, lx, ly, face, seat_key="weave"):
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["dark"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["dark"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["dark"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M[seat_key], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["dark"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M[seat_key], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0)
    g.box("chair_frame", M["dark"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def table_round(f, M, lx, ly, r=34.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.8, r + 0.8)
    g.cyl("table_frame", M["dark"], 0.0, 0.0, 2.0, 72.0, 3.2)
    g.box("table_foot", M["dark"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["dark"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def lounge_chair(f, M, lx, ly, face):
    g = f.sub(lx, ly, face)
    for sx in (-33.0, 33.0):
        for sy in (-32.0, 32.0):
            g.box("lounge_frame", M["dark"], sx, sy, 12.0, 5.0, 5.0, 20.0)
    g.slab("lounge_frame", M["dark"], -36.0, 36.0, -35.0, 35.0, 18.0, 22.0)
    for s in (-1.0, 1.0):
        g.slab("lounge_frame", M["dark"], -36.0, 36.0, s * 31.5, s * 38.0, 50.0, 56.0)
        for sx in (-33.0, 33.0):
            g.box("lounge_frame", M["dark"], sx, s * 34.75, 36.0, 5.0, 5.0, 28.0)
        g.slab("lounge_frame", M["dark"], -38.0, -34.0, s * 28.0, s * 34.0, 22.0, 72.0)
    g.slab("lounge_frame", M["dark"], -38.0, -34.0, -28.0, 28.0, 22.0, 34.0)
    g.slab("lounge_cushion", M["cushion"], -33.0, 34.0, -34.0, 34.0, 22.0, 38.0)
    g.box("lounge_cushion", M["cushion"], -27.0, 0.0, 54.0, 12.0, 66.0, 34.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 24.0)
    g.cyl("table_frame", M["dark"], 0.0, 0.0, 2.0, 44.0, 2.8)


def bar_stool(f, M, lx, ly, seat_key):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["dark"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 62.0, 2.6)
    g.cyl("stool_seat", M[seat_key], 0.0, 0.0, 62.0, 67.0, 21.0)


def lantern(f, M, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def planter_lx(f, M, cx, ly, length=260.0):
    """A hollow steel planter running along lx at ly, with coping, soil and shrubs."""
    f.box("planter_wall", M["dark"], cx, ly - 17.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["dark"], cx, ly + 17.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["dark"], cx - length / 2.0 + 2.0, ly, 28.0, 4.0, 38.0, 56.0)
    f.box("planter_wall", M["dark"], cx + length / 2.0 - 2.0, ly, 28.0, 4.0, 38.0, 56.0)
    f.slab("planter_soil", M["soil"], cx - length / 2.0 + 6.0, cx + length / 2.0 - 6.0,
           ly - 15.0, ly + 15.0, 42.0, 48.0)
    f.box("planter_coping", M["granite"], cx, ly - 17.0, 58.0, length + 4.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], cx, ly + 17.0, 58.0, length + 4.0, 7.0, 4.0)
    for i, dx in enumerate((-length / 3.0, 0.0, length / 3.0)):
        f.ell("leaf_shrub", M["leaf"], cx + dx, ly, 72.0, 22.0, 20.0, 26.0, yaw=(i * 120.0) % 360.0)
        f.ell("leaf_shrub", M["leaf"], cx + dx + 16.0, ly + 7.0 - i * 5.0, 84.0, 14.0, 13.0, 17.0,
              yaw=(i * 120.0 + 60.0) % 360.0)
    count("planters")


def bottle_row_across(f, M, lx, z, lys, phase):
    for i, ly in enumerate(lys):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        f.cyl("bottle_body", M["bottle"], lx, ly, z, z + 21.0, 4.4)
        f.cyl("liquid_fill", M[liq], lx, ly, z + 1.0, z + 15.0, 3.7)
        f.cyl("bottle_neck", M["bottle"], lx, ly, z + 21.0, z + 29.0, 1.7)


def strand(b, M, f, a, b_, top=258.0):
    ax, ay = f.w(*a)
    bx, by = f.w(*b_)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ stage instruments
def grand_piano(f, M, cx, cy, seat_key):
    """Black grand piano on the stage (top z 55), keys end toward the audience (-lx
    of the barge): legs, body with a rounded bout, closed lid, key slip, fallboard,
    and the bench on the deck in front of the stage."""
    g = f.sub(cx, cy, 180.0)          # piano local +x (keys) points to barge -lx
    for sx in (-55.0, 55.0):
        for sy in (-45.0, 45.0):
            g.cyl("piano_leg", M["piano"], sx, sy, 54.0, 125.0, 4.5)
    g.cyl("piano_leg", M["piano"], 58.0, 0.0, 54.0, 125.0, 4.5)
    g.slab("piano_body", M["piano"], -72.0, 58.0, -62.0, 62.0, 125.0, 149.0)
    g.ell("piano_bout", M["piano"], 58.0, 0.0, 137.0, 30.0, 58.0, 12.0)
    g.slab("piano_lid", M["piano"], -74.0, 60.0, -64.0, 64.0, 149.0, 153.0)
    g.slab("piano_rim", M["steel"], -76.0, 62.0, -66.0, 66.0, 153.0, 155.0)
    g.box("piano_keyslip", M["dark"], 72.0, 0.0, 128.0, 10.0, 110.0, 3.0)
    g.box("piano_keys", M["white"], 88.0, 0.0, 134.0, 36.0, 104.0, 7.0)
    g.box("piano_fallboard", M["piano"], 72.0, 0.0, 146.0, 8.0, 110.0, 16.0)
    # bench on the deck in front of the keys (piano local +x past the stage front)
    for sx in (-14.0, 14.0):
        for sy in (-38.0, 38.0):
            g.cyl("piano_bench_leg", M["dark"], 150.0 + sx, sy, 0.0, 44.0, 2.2)
    g.box("piano_bench", M[seat_key], 150.0, 0.0, 48.0, 36.0, 95.0, 8.0)
    count("grand_pianos")


def double_bass(f, M, cx, cy):
    """Upright double bass standing on its endpin in the stage corner: two bouts,
    a neck and fingerboard, a small scroll. No player."""
    g = f.sub(cx, cy)
    g.cyl("bass_pin", M["steel"], 0.0, 0.0, 54.0, 76.0, 1.5)
    g.ell("bass_body", M["bass"], 0.0, 0.0, 118.0, 20.0, 30.0, 42.0)
    g.ell("bass_body", M["bass"], -2.0, 0.0, 188.0, 15.0, 22.0, 28.0)
    g.rod("bass_neck", M["bass"], (0.0, 0.0, 205.0), (-7.0, 0.0, 285.0), 5.0)
    g.box("bass_board", M["black"], -6.0, 0.0, 238.0, 3.0, 10.0, 72.0, pitch=6.0)
    g.ell("bass_scroll", M["bass"], -8.0, 0.0, 292.0, 6.0, 6.0, 8.0)
    count("double_basses")


def mic_stand(f, M, lx, ly, boom_to):
    g = f.sub(lx, ly)
    g.cyl("mic_base", M["dark"], 0.0, 0.0, 54.0, 57.0, 13.0)
    g.cyl("mic_pole", M["dark"], 0.0, 0.0, 57.0, 198.0, 1.6)
    g.rod("mic_boom", M["dark"], (0.0, 0.0, 195.0), boom_to, 1.6)
    g.ell("mic_head", M["black"], boom_to[0], boom_to[1], boom_to[2] + 4.0, 4.0, 4.0, 7.0)
    count("mic_stands")


# ------------------------------------------------------------------ water / ground traces
def trace_z(x, y, z_top, z_bot):
    """Top hit z on a short vertical trace, or None. Own actors are not spawned yet (Batch queues
    until flush), so the ignore list is the empty list (never None)."""
    r = unreal.SystemLibrary.line_trace_single(
        unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(),
        unreal.Vector(x, y, z_top), unreal.Vector(x, y, z_bot),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return float(t[5].z)


def is_open_water(x, y, wz):
    """Open water at x, y: no hit, or a hit at the water level. A hit over the level
    is a deck/slab; a hit well under it is the bed or dry ground."""
    h = trace_z(x, y, wz + 320.0, wz - 320.0)
    return h is None or wz - 6.0 <= h <= wz + 1.0


def ring_offset_theta(x, y):
    """Ring offset (district_plan.ring) through (x, y) and its angle in degrees."""
    cx, cy = DP.LOOP_C
    lo, hi = -DP.LOOP_B + 1.0, 30000.0
    for _ in range(40):
        m = (lo + hi) / 2.0
        a, b = DP.ring(m)
        if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 > 1.0:
            lo = m
        else:
            hi = m
    a, b = DP.ring(hi)
    return hi, math.degrees(math.atan2((y - cy) / b, (x - cx) / a)) % 360.0


def angdiff(a, b):
    return (a - b + 180.0) % 360.0 - 180.0


def cm_per_deg(th, off=0.0):
    a, b = DP.ring(off)
    t = math.radians(th)
    return math.hypot(a * math.sin(t), b * math.cos(t)) * math.pi / 180.0


def arc_to(th, targets):
    """Shortest arc length (cm) from theta to the nearest target angle."""
    return min(abs(angdiff(th, t)) * cm_per_deg(th, 0.0) for t in targets)


def in_rw_site(x, y):
    s = DP.RW_SITE
    return s[0] <= x <= s[1] and s[2] <= y <= s[3]


# ------------------------------------------------------------------ one jazz barge
# Frame: lx along the barge (-hx stern/bar .. +hx bow/stage), ly across (-hw .. +hw);
# bs = bank side (+1 bank at +ly, -1 bank at -ly), ls = -bs = lane side.
# Deck top is oz (WZ + DECK_OFF); local z are heights over the deck.
BLEN, BEAM = 1250.0, 440.0


def build_barge(b, M, tag, name, hull_key, seat_key, cx, cy, yaw, bs, shore_gz):
    f = Frame(b, cx, cy, DECK, yaw)
    hx, hw = BLEN / 2.0, BEAM / 2.0
    ls = -bs
    wl = -DECK_OFF                      # waterline in local z (negative)

    # hull: gloss pontoon box under the deck, rub strake at the deck edge, pale
    # boot-top stripe at the waterline, deck in three slabs with 2 cm expansion
    # gaps, LED line and lit portholes on the lane side, hanging fenders there
    f.slab("hull", M[hull_key], -hx, hx, -hw, hw, wl - 48.0, -14.0)
    for sy in (-1.0, 1.0):
        f.slab("hull_strake", M["black"], -hx - 4.0, hx + 4.0, sy * hw, sy * (hw + 5.0), -38.0, -18.0)
        f.box("hull_boot", M["white"], 0.0, sy * (hw + 0.5), wl - 2.0, BLEN, 2.0, 12.0)
    third = BLEN / 3.0
    for i in range(3):
        x0 = -hx + i * third + (1.0 if i else 0.0)
        x1 = -hx + (i + 1) * third - (0.0 if i == 2 else 1.0)
        f.slab("boat_deck", M["deck"], x0, x1, -hw, hw, -14.0, 0.0)
    f.slab("deck_edge", M["led"], -hx, hx, ls * hw, ls * (hw + 4.0), -6.0, -3.0)
    for fx in (-400.0, 0.0, 400.0):
        f.cyl("fender", M["fender"], fx, ls * (hw + 9.0), wl - 2.0, 38.0, 10.0)
    for px in range(-450, 451, 300):
        f.box("porthole_rim", M["dark"], float(px), ls * (hw + 1.0), wl + 25.0, 20.0, 2.0, 20.0)
        f.box("porthole", M["bulb"], float(px), ls * (hw + 2.5), wl + 25.0, 15.0, 2.0, 15.0)

    # rails: posts + two rails on the lane side, two runs on the bank side leaving
    # the gangway gap (lx -110..+110), the bow end behind the backdrop, and the
    # stern end in two runs up to the back bar
    def rail_run(xa, xb, ya, yb, along_x=True):
        n = max(2, int(abs(xb - xa) / 185.0) + 1) if along_x else max(2, int(abs(yb - ya) / 185.0) + 1)
        for i in range(n + 1):
            t = i / float(n)
            f.box("rail_post", M["steel"], xa + (xb - xa) * t, ya + (yb - ya) * t, 52.0, 5.0, 5.0, 104.0)
        for hz in (102.0, 56.0):
            if along_x:
                f.box("rail", M["steel"], (xa + xb) / 2.0, ya, hz, abs(xb - xa), 4.0, 4.0)
            else:
                f.box("rail", M["steel"], xa, (ya + yb) / 2.0, hz, 4.0, abs(yb - ya), 4.0)

    rail_run(-hx + 30.0, hx - 30.0, ls * (hw - 14.0), ls * (hw - 14.0))
    rail_run(-hx + 30.0, -110.0, bs * (hw - 14.0), bs * (hw - 14.0))
    rail_run(110.0, hx - 30.0, bs * (hw - 14.0), bs * (hw - 14.0))
    rail_run(hx - 6.0, hx - 6.0, -hw + 30.0, hw - 30.0, along_x=False)
    rail_run(-hx + 14.0, -hx + 14.0, -(hw - 14.0), -150.0, along_x=False)
    rail_run(-hx + 14.0, -hx + 14.0, 150.0, hw - 14.0, along_x=False)

    # ---- stage at the bow: platform, backdrop with lit name, truss, piano, bass
    f.slab("stage", M["stage"], 370.0, 605.0, -185.0, 185.0, 0.0, 55.0)
    f.box("stage_nosing", M["steel"], 367.0, 0.0, 28.0, 6.0, 372.0, 56.0)
    f.box("stage_backdrop", M["dark"], 612.0, 0.0, 137.5, 4.0, 370.0, 275.0)
    for sy in (-148.0, -74.0, 0.0, 74.0, 148.0):
        f.box("backdrop_slat", M["steel"], 609.0, sy, 132.5, 2.0, 6.0, 145.0)
    f.box("sign_panel", M["sign"], 608.0, 0.0, 232.0, 3.0, 300.0, 44.0)
    for sy in (-120.0, 120.0):
        f.box("sign_mount", M["steel"], 609.75, sy, 232.0, 2.5, 8.0, 8.0)
    f.text(f"{tag}_stage", name, 605.0, 0.0, 232.0, 180.0, 17.0, WHITE_TEXT)
    count("signs")
    for py in (-165.0, 165.0):
        f.box("truss_post", M["dark"], 378.0, py, 169.5, 6.0, 6.0, 231.0)
    f.rod("truss_bar", M["dark"], (378.0, -165.0, 280.0), (378.0, 165.0, 280.0), 5.0)
    for py in (-120.0, 0.0, 120.0):
        f.rod("spot_hanger", M["black"], (378.0, py, 280.0), (378.0, py, 268.0), 1.6)
        f.cyl("spot_can", M["black"], 378.0, py, 248.0, 268.0, 7.0)
        f.ell("spot_lens", M["bulb"], 378.0, py, 246.0, 6.0, 6.0, 3.0)
    grand_piano(f, M, 480.0, 0.0, seat_key)
    double_bass(f, M, 555.0, 150.0)
    mic_stand(f, M, 400.0, -160.0, (-15.0, 25.0, 212.0))
    mic_stand(f, M, 415.0, 105.0, (25.0, 10.0, 205.0))
    g = f.sub(445.0, 135.0)
    g.cyl("musicstand_pole", M["dark"], 0.0, 0.0, 54.0, 150.0, 1.6)
    g.cyl("musicstand_base", M["dark"], 0.0, 0.0, 54.0, 57.0, 12.0)
    g.box("musicstand_desk", M["black"], 0.0, 0.0, 168.0, 3.0, 48.0, 36.0, pitch=18.0)
    f.cyl("singer_stool_base", M["dark"], 460.0, 110.0, 54.0, 57.0, 16.0)
    f.cyl("singer_stool_stem", M["steel"], 460.0, 110.0, 57.0, 95.0, 2.4)
    f.cyl("singer_stool_seat", M[seat_key], 460.0, 110.0, 95.0, 101.0, 20.0)

    # ---- the bar at the stern: back bar, bottle shelves + mirror, counter, stools
    bb_w = BEAM - 150.0                       # back-bar width across (290)
    ct_w = BEAM - 130.0                       # counter width across (310)
    f.box("bar_backcab", M["granite"], -hx + 34.0, 0.0, 53.0, 68.0, bb_w, 106.0)
    f.box("bar_backtop", M["marble"], -hx + 34.0, 0.0, 107.5, 84.0, bb_w + 20.0, 3.0)
    f.box("glass_mirror", M["glass"], -hx + 58.0, 0.0, 168.0, 2.0, bb_w - 20.0, 124.0)
    for sy in (-1.0, 1.0):
        f.box("bar_shelfpost", M["dark"], -hx + 88.0, sy * (bb_w / 2.0 - 6.0), 150.0, 5.0, 5.0, 92.0)
    bottle_lys = [float(v) for v in range(int(-bb_w / 2.0 + 18.0), int(bb_w / 2.0 - 17.0), 24)]
    for z in (141.0, 183.0):
        f.slab("bar_shelf", M["granite"], -hx + 60.0, -hx + 92.0, -(bb_w / 2.0 - 4.0), bb_w / 2.0 - 4.0, z - 3.0, z)
        bottle_row_across(f, M, -hx + 76.0, z, bottle_lys, 1 if z < 150.0 else 2)
    ct_cx = -hx + 178.0
    f.box("bar_counter", M["granite"], ct_cx, 0.0, 53.0, 62.0, ct_w, 106.0)
    f.box("bar_counter_top", M["marble"], ct_cx, 0.0, 108.0, 78.0, ct_w + 24.0, 4.0)
    for ly in range(int(-ct_w / 2.0 + 14.0), int(ct_w / 2.0 - 13.0), 30):
        f.box("bar_reveal", M["dark"], ct_cx + 32.0, float(ly), 53.0, 1.6, 3.0, 96.0)
    f.box("bar_led", M["led"], ct_cx + 31.3, 0.0, 100.0, 1.6, ct_w, 1.8)
    f.rod("bar_footrail", M["steel"], (ct_cx + 54.0, -ct_w / 2.0 + 12.0, 30.0),
          (ct_cx + 54.0, ct_w / 2.0 - 12.0, 30.0), 3.0)
    for ly in (-ct_w / 4.0, 0.0, ct_w / 4.0):
        f.box("bar_footbracket", M["dark"], ct_cx + 43.0, ly, 30.0, 24.0, 2.0, 2.0)
    stool_step = min(65.0, (BEAM - 200.0) / 4.0)
    for i in range(5):
        bar_stool(f, M, -hx + 268.0, (i - 2) * stool_step, seat_key)
    for i in range(5):
        f.cyl("glassware", M["glassware"], ct_cx + 8.0, (i - 2) * 50.0, 110.0, 119.0, 3.0)
    f.cyl("ice_bucket", M["steel"], ct_cx - 14.0, -(ct_w / 2.0 - 34.0), 110.0, 126.0, 11.0)
    f.cyl("ice_bucket_rim", M["steel"], ct_cx - 14.0, -(ct_w / 2.0 - 34.0), 124.0, 127.0, 12.0)
    for sy in (-1.0, 1.0):
        f.box("bar_crate", M["dark"], -hx + 95.0, sy * (bb_w / 2.0 + 34.0), 15.0, 44.0, 46.0, 30.0)
        f.box("bar_crate_top", M["black"], -hx + 95.0, sy * (bb_w / 2.0 + 34.0), 31.0, 38.0, 40.0, 2.0)
    # pergola over the bar: posts, side beams, slats across, LED under the bow beam
    for px in (-hx + 18.0, -hx + 300.0):
        for py in (-(hw - 42.0), hw - 42.0):
            f.box("bar_post", M["white"], px, py, 141.0, 7.0, 7.0, 282.0)
    for py in (-(hw - 42.0), hw - 42.0):
        f.box("bar_beam", M["white"], -hx + 159.0, py, 280.0, 292.0, 7.0, 8.0)
    lx = -hx + 30.0
    while lx <= -hx + 292.0:
        f.box("bar_slat", M["white"], lx, 0.0, 286.5, 12.0, BEAM - 70.0, 6.0)
        lx += 34.0
    f.box("bar_beam_led", M["led"], -hx + 300.0, 0.0, 275.0, 1.6, BEAM - 110.0, 2.0)
    for ly in (-70.0, 70.0):
        f.rod("bar_pendant_wire", M["black"], (ct_cx, ly, 282.0), (ct_cx, ly, 228.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], ct_cx, ly, 220.0, 7.0, 7.0, 8.0)

    # ---- audience: four table sets and a fore lounge pair facing the stage
    def table_set(lx, ly):
        table_round(f, M, lx, ly)
        bistro_chair(f, M, lx - 62.0, ly, 0.0, seat_key)       # faces the stage (+lx)
        bistro_chair(f, M, lx + 62.0, ly, 180.0, seat_key)     # faces back across the table
        lantern(f, M, lx + 10.0, ly + 14.0, 75.0)
        count("table_sets")

    table_set(-170.0, ls * 90.0)
    table_set(60.0, ls * 90.0)
    table_set(-190.0, bs * 90.0)
    table_set(155.0, bs * 90.0)
    lounge_chair(f, M, 295.0, ls * 118.0, 0.0)
    lounge_chair(f, M, 295.0, bs * 118.0, 0.0)
    side_table(f, M, 275.0, 0.0)
    lantern(f, M, 275.0, 0.0, 47.0)

    # ---- planters clear of the gangway corridor (lx -110..+110 on the bank side)
    planter_lx(f, M, 180.0, ls * (hw - 40.0), 260.0)
    planter_lx(f, M, 260.0, bs * (hw - 40.0), 180.0)

    # ---- festoon posts (stern pair, mid pair at the deck edge, bow pair beside
    # the stage) and strands along both sides and across stern and mid-deck
    fposts = [(-hx + 50.0, -(hw - 45.0)), (-hx + 50.0, hw - 45.0),
              (180.0, -(hw - 75.0)), (180.0, hw - 75.0),
              (hx - 20.0, -(hw - 15.0)), (hx - 20.0, hw - 15.0)]
    for px, py in fposts:
        f.cyl("festoon_base", M["dark"], px, py, 0.0, 2.5, 12.0)
        f.cyl("festoon_post", M["black"], px, py, 2.5, 260.0, 2.3)
        f.ell("festoon_cap", M["black"], px, py, 261.0, 3.2, 3.2, 3.2)
    strand(b, M, f, (-hx + 50.0, ls * (hw - 45.0)), (180.0, ls * (hw - 75.0)))
    strand(b, M, f, (180.0, ls * (hw - 75.0)), (hx - 20.0, ls * (hw - 15.0)))
    strand(b, M, f, (-hx + 50.0, bs * (hw - 45.0)), (180.0, bs * (hw - 75.0)))
    strand(b, M, f, (180.0, bs * (hw - 75.0)), (hx - 20.0, bs * (hw - 15.0)))
    strand(b, M, f, (-hx + 50.0, -(hw - 45.0)), (-hx + 50.0, hw - 45.0))
    strand(b, M, f, (180.0, -(hw - 75.0)), (180.0, hw - 75.0))
    count("string_strands", 6)

    # ---- lane-side name panel for passing boats and the opposite walk
    for px in (-160.0, 240.0):
        f.box("sign_post", M["dark"], px, ls * (hw - 8.0), 75.0, 5.0, 6.0, 150.0)
    f.box("sign_panel", M["sign"], 40.0, ls * (hw - 8.0), 174.0, 480.0, 4.0, 48.0)
    f.box("sign_led", M["led"], 40.0, ls * (hw - 5.5), 152.5, 460.0, 1.0, 2.0)
    f.text(f"{tag}_lane", name, 40.0, ls * (hw - 3.0), 174.0, ls * 90.0, 20.0, WHITE_TEXT)
    count("signs")

    # ---- mooring: four piles outside the corners, ropes to deck bollards (the
    # bow pair land at lx 340, in front of the stage, since the stage slab
    # covers the bow deck corners)
    bollards = {(-1, -1): (-hx + 150.0, -(hw - 38.0)), (-1, 1): (-hx + 150.0, hw - 38.0),
                (1, -1): (340.0, -(hw - 38.0)), (1, 1): (340.0, hw - 38.0)}
    for (ex, ey), (bx_, by_) in bollards.items():
        px, py = ex * (hx + 30.0), ey * (hw - 30.0)
        wx, wy = f.w(px, py)
        b.cyl("moor_pile", M["dark"], wx, wy, WZ - 220.0, DECK + 75.0, 13.0)
        b.cyl("moor_cap", M["steel"], wx, wy, DECK + 75.0, DECK + 83.0, 16.0)
        exw, eyw = f.w(bx_, by_)
        b.cyl("moor_bollard", M["steel"], exw, eyw, DECK, DECK + 26.0, 7.0)
        b.cyl("moor_bollard_cap", M["dark"], exw, eyw, DECK + 26.0, DECK + 30.0, 8.5)
        world_rod(b, "rope", M["rope"], (wx, wy, DECK + 68.0), (exw, eyw, DECK + 28.0), 3.2)
        count("mooring_piles")

    # ---- gangway (brow plank) from the bank-side deck edge to the traced shore
    d_edge = f.w(0.0, bs * hw)
    s_mid = f.w(0.0, bs * (hw + 270.0))
    tvec = (f.c, f.s)

    def off_pt(base_xy, base_z, side):
        return (base_xy[0] + side * 55.0 * tvec[0], base_xy[1] + side * 55.0 * tvec[1], base_z)

    world_rod(b, "gangway", M["dark"], (d_edge[0], d_edge[1], DECK + 2.0),
              (s_mid[0], s_mid[1], shore_gz + 2.0), 110.0, 5.0)
    f.box("gang_hinge", M["steel"], 0.0, bs * (hw + 1.0), 3.0, 120.0, 8.0, 6.0)
    for side in (-1.0, 1.0):
        world_rod(b, "gang_rail", M["steel"], off_pt(d_edge, DECK + 96.0, side), off_pt(s_mid, shore_gz + 99.0, side), 2.4)
        for base_xy, base_z in ((d_edge, DECK), (s_mid, shore_gz)):
            px, py, _pz = off_pt(base_xy, base_z, side)
            b.cyl("gang_post", M["steel"], px, py, base_z + 2.0, base_z + 96.0, 2.0)
    count("gangways")

    wx, wy = f.w(0.0, 0.0)
    LIGHT_Q.append((f"deck_{tag}", wx, wy, DECK + 245.0, 500.0, 1500.0))
    wx, wy = f.w(420.0, 0.0)
    LIGHT_Q.append((f"stage_{tag}", wx, wy, DECK + 250.0, 700.0, 1000.0))
    wx, wy = f.w(-470.0, 0.0)
    LIGHT_Q.append((f"bar_{tag}", wx, wy, DECK + 235.0, 400.0, 900.0))
    count("jazz_barges")
    return f


def try_barge(clear, M, out_batch, tag, name, hull_key, seat_key, cx, cy, yaw, bs):
    """Check one candidate spot, then queue its barge. True when built (queued + claimed)."""
    hx, hw = BLEN / 2.0, BEAM / 2.0
    probe = Frame(out_batch, cx, cy, DECK, yaw)
    ly_lo = min(-hw - 45.0, bs * (hw + 300.0))
    ly_hi = max(hw + 45.0, bs * (hw + 300.0))
    x0, x1, y0, y1 = probe.aabb(-hx - 95.0, hx + 95.0, ly_lo, ly_hi)
    z0, z1 = WZ - 160.0, DECK + 410.0
    what = f"jazz barge {name} at ({cx:.0f},{cy:.0f})"
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=MARGIN, what=what):
        return False
    for lx, ly in ((-hx + 150.0, -(hw - 90.0)), (-hx + 150.0, hw - 90.0),
                   (hx - 150.0, -(hw - 90.0)), (hx - 150.0, hw - 90.0), (0.0, 0.0)):
        px, py = probe.w(lx, ly)
        if not in_rw_site(px, py):
            log(f"skip {what}: point ({px:.0f},{py:.0f}) outside RW_SITE")
            return False
        off, _th = ring_offset_theta(px, py)
        if not (-880.0 <= off <= 880.0):
            log(f"skip {what}: point ({px:.0f},{py:.0f}) at ring offset {off:.0f}, outside the channel")
            return False
        if not is_open_water(px, py, WZ):
            log(f"skip {what}: no open water at ({px:.0f},{py:.0f}) (dry, deck or bed traced)")
            return False
    sx, sy = probe.w(0.0, bs * (hw + 270.0))
    if not in_rw_site(sx, sy):
        log(f"skip {what}: gangway shore ({sx:.0f},{sy:.0f}) outside RW_SITE")
        return False
    gz = clear.ground(sx, sy)
    if gz is None or not (WZ - 160.0 <= gz <= WZ + 950.0) or abs(gz - DECK) > 260.0:
        log(f"skip {what}: no standable gangway shore at ({sx:.0f},{sy:.0f}) (ground {gz})")
        return False
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        build_barge(local, M, tag, name, hull_key, seat_key, cx, cy, yaw, bs, gz)
    except Exception:  # noqa: BLE001
        del TEXT_Q[n_text:]
        del LIGHT_Q[n_light:]
        STAT.clear()
        STAT.update(stat_snap)
        log(f"skip {what}: build failed, nothing queued:\n{traceback.format_exc()}")
        return False
    for key, (mat, ts) in local.q.items():
        out_batch.q.setdefault(key, (mat, []))[1].extend(ts)
    clear.claim(x0, x1, y0, y1, z0, z1)
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, {BLEN:.0f} x {BEAM:.0f} cm, "
        f"deck top {DECK:.0f}, gangway shore ground {gz:.0f}")
    return True


# ------------------------------------------------------------------ searches
def sweep_offsets(limit, step):
    """[0, +d, -d, +2d, -2d, ...] up to limit."""
    out = [0.0]
    d = step
    while d <= limit + 0.001:
        out.append(d)
        out.append(-d)
        d += step
    return out


ZONES = (("bluehour", "BLUE HOUR", "hull_navy", "velvet_green", 285.0),
         ("velvetreed", "VELVET REED", "hull_teal", "velvet_navy", 192.0),
         ("moonquartet", "MOON QUARTET", "hull_ox", "velvet_green", 347.0))


def search_loop(clear, M, B):
    """Outer bank first in each planned arc, island bank as fallback (see docstring)."""
    made = 0
    for tag, name, hull_key, seat_key, th0 in ZONES:
        done = False
        for dth in sweep_offsets(14.0, 2.0):
            th = (th0 + dth) % 360.0
            if arc_to(th, DP.BRIDGES) < 1350.0 or arc_to(th, [90.0]) < 2400.0 \
                    or arc_to(th, DP.STAIRS_OUTER) < 1150.0:
                continue
            cx, cy, nyaw = DP.at(th, 650.0)
            if try_barge(clear, M, B, tag, name, hull_key, seat_key, cx, cy, nyaw + 90.0, -1):
                made += 1
                done = True
                break
        if done:
            continue
        log(f"loop {name}: no clear outer-bank spot in the swept arc; trying the island bank")
        for dth in sweep_offsets(14.0, 2.0):
            th = (th0 + dth) % 360.0
            if arc_to(th, DP.BRIDGES) < 1350.0 or arc_to(th, [90.0]) < 2400.0 \
                    or arc_to(th, DP.STAIRS_ISLAND) < 1150.0:
                continue
            cx, cy, nyaw = DP.at(th, -650.0)
            if try_barge(clear, M, B, tag, name, hull_key, seat_key, cx, cy, nyaw + 90.0, 1):
                made += 1
                done = True
                break
        if not done:
            log(f"loop {name}: SKIPPED whole arc (no clear water spot on either bank)")
    return made


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    M = build_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    made = search_loop(clear, M, B)
    B.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(ZONES)} planned jazz barges; clearance skipped {clear.skipped} spot(s)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_jazz_barges")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pjzbx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
