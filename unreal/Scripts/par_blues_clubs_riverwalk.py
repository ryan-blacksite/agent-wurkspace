"""par_blues_clubs_riverwalk: Chicago blues clubs on the River Walk (job 1103).

SWARM.md job table, row 1103, word for word:
"| 1103 | `par_blues_clubs_riverwalk` | Chicago blues clubs: brick blues bars with small stages and river patios | `pbcrx_` | `City/Paradise/BluesClubs` |  | open |"

Governing text: RULES.md (two rules: never delete/rename a file; never change or destroy anything that
isn't yours -- spawn/change only your own prefix), the City build-out rules (additions only, every spot
checked with city_clear.Clearance(own_prefix=...), stand on clear.ground(x, y), skip and log), and the
Dec 13 utopia rule (add places where people gather and talk). The River Walk's outer bank itself is a
continuous ring of buildings built into the bank (job 56, rw_lounges) and the island ring is job 57's,
so a land plot for a new brick bar does not exist there: like par_boat_bars (649), par_jazz_barges
(793) and par_gastropubs_riverwalk (961), the clubs are moored in the channel hugging a bank, the
proven add-only mooring that keeps the tour-boat lanes untouched. Brick is this job's named material,
so the cabin walls are muted brick red with darker brick pilasters and pale mortar trim; everything
else keeps the outside-cleanup palette (whites, greys, black metal, deep velvet). Invented names, no
people, no real brands.

What it builds (label prefix pbcrx_, folder City/Paradise/BluesClubs; new materials only in
/Game/City/Paradise/BluesClubs; existing materials first, every path checked under unreal/Content
before anything is destroyed; nothing hidden, nothing removed except pbcrx_*):
- Up to three moored blues-club barges (1350 x 420 cm hulls, deck 90 cm over the lower-river water
  RW_WATER_Z -4360, as jobs 649/793/961 moor), planned at loop angles 52, 148 and 232 degrees -- the
  gaps between the bridges/stairs/falls keep-outs that boat bars (42.5/137.5/222.5/317.5), jazz
  barges (285/192/347), gastropubs (10/170/255) and floating markets (35/125/205/290) leave -- swept
  +-10 degrees in 2-degree steps, outer bank first (centreline offset +650 cm, lane edge at +440 cm
  so the rw_life tour boats' lanes stay untouched), island bank (offset -650 cm) as fallback. Each
  keeps 15 m of arc from a bridge centre, 24 m from the falls (90 degrees) and 13.5 m from a stair
  (the gangway lands on the walkway beside it).
- Each barge: charcoal hull with a black strake, pale boot-top at the waterline, lane-side fenders,
  deck in three slabs with expansion gaps and a warm LED edge on the lane side.
- The brick club cabin on the bank half (940 cm long): brick back and end walls with darker brick
  pilasters, pale mortar course bands and a stone parapet cap; a full-height glass front on the lane
  side with black mullions, brick piers, kick plates and a half-open pair of sliding glass doors to
  the patio; a bow entry door from the bow deck; a flat roof slab with a brick parapet, roof plant
  (HVAC box, vent) and a dark fascia band carrying the club's invented name in lit letters. Inside,
  seen through the glass: a SMALL STAGE at the stern end -- low platform with a steel nosing, a drum
  kit (kick, snare, hi-hat, ride, throne), two guitar amps with grille cloths, two mic stands, a
  music stand, a guitar on a stand and a stage stool, a dark backdrop with a lit strip and a small
  wash truss with three cans over the stage front; a long bar along the back wall (granite counter,
  marble top, brass foot rail, mirror back-bar with two lit bottle shelves, beer taps and glasses,
  velvet stools, globe pendants); and two cafe tables with chairs between the bar and the glass.
- The river patio on the lane half of the deck: three round marble tables with lanterns and
  glassware, two bistro chairs at every table facing each other across it, parasols at the end
  tables, a steel rail in a shoe along the lane edge, steel end rails, and festoon strings on posts.
- Bow and stern decks: hollow round planters with shrubs in the lane corners, steel kegs, a crate
  and two guitar cases at the stern, mooring piles outside the four corners roped to deck bollards,
  and a brow gangway from the bow deck bank edge to traced standable ground on the walkway.
- Warm shadowless point lights over the stage, the bar, the patio and the entry deck. Instanced: one
  ISM actor per part and material; texts and lights spawned per club. No people, no real brands.

Where: the River Walk loop in district_plan.RW_SITE (no piece outside it), channel ring offsets
-880..880 cm for the hull, gangway shore traced on the walkway. Clearance runs with allow_water=True
(the clubs float; the east half of the loop sits inside city_clear's coarse bay-water rectangle, so
the RW_SITE / channel-ring / open-water guards in this script are what keep the job in its area).

Run in the live editor (PC session only):
    py "Scripts/par_blues_clubs_riverwalk.py"
Log: par_blues_clubs_riverwalk.txt next to this script. Never saves. Safe to re-run: destroys every
pbcrx_* actor first, touches nothing else. Units are cm, z is up. Model: Muse Ember 1.1 Free.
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

P = "pbcrx_"
FOLDER = "City/Paradise/BluesClubs"
ASSETS = "/Game/City/Paradise/BluesClubs"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WZ = DP.RW_WATER_Z                  # lower river water, -4360
DECK_OFF = 90.0                     # deck top over the water
DECK = WZ + DECK_OFF                # -4270 (walkway RW_WALK_Z is -4260)
MARGIN = 50.0                       # cm clearance margin (the city_clear default)
HLEN, HBEAM = 1350.0, 420.0         # hull length (lx) x beam (ly)

L = []
STAT = {}
TEXT_Q = []                         # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []                        # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pbcrx] " + str(msg))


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


# Emissive/glass/canopy parts cast no shadows (none of them needs one, and shadow acne on thin glass
# slabs is worse than none).
NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "glass", "parasol", "canopy", "fender", "sign", "mirror")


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

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
        self._add(key, mesh, mat, xform(x, y, z, yaw, pitch, s, sy, sz, roll))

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
    """A local frame: +x along the hull (stern -hx .. bow +hx), +y to its left, z up from oz (deck top).

    For a club hugging the outer bank the frame yaw is the ellipse outward normal + 90 degrees (the
    counter-clockwise tangent), so +y (left) points toward the channel centre (the lane side) and the
    bank side is -y: bs = -1 on the outer bank, +1 on the island bank (jobs 649/793/961 frames).
    """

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
        """lz is the centre height over the frame origin."""
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        """A box spanning lx0..lx1, ly0..ly1, z0..z1 (local; either ly order works)."""
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0, sy=None, sz=None, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, x, y, self.oz + lz, self.yaw + yaw, s, sy, sz, pitch)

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
_TEXT = [None]


def spawn_texts():
    if _TEXT[0] is None:
        _TEXT[0] = unreal.load_asset(TEXT_MAT) if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT) else False
        if _TEXT[0] is False:
            log(f"  {TEXT_MAT} missing: signs use the default text material")
            _TEXT[0] = None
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
            if _TEXT[0] is not None:
                c.set_editor_property("text_material", _TEXT[0])
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Signs")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("signs", n)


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
# Existing first (each checked under unreal/Content on this branch); new flat materials only in ASSETS.
LX = "/Game/City/StreetLife/"
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pbcrx_DeckPave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pbcrx_BoatWhite", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "M_Pbcrx_Granite", (0.16, 0.16, 0.17), 0.35, 0.0, 0.0),
    "steel": (LX + "M_Lifex_BrushedSteel", "M_Pbcrx_Steel", (0.62, 0.63, 0.64), 0.35, 0.9, 0.0),
    "black": (LX + "M_Lifex_Black", "M_Pbcrx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "bulb": (LX + "M_Lifex_BulbWarm", "M_Pbcrx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "canvas": (LX + "M_Lifex_UmbCream", "M_Pbcrx_CanvasCream", (0.72, 0.70, 0.64), 0.85, 0.0, 0.0),
    "mirror": ("/Game/Bay/M_Bay_BoatGlass", "M_Pbcrx_MirrorGlass", (0.10, 0.14, 0.17), 0.08, 0.6, 0.0),
    "brick": (None, "M_Pbcrx_Brick", (0.360, 0.130, 0.100), 0.85, 0.0, 0.0),
    "brick_dark": (None, "M_Pbcrx_BrickDark", (0.210, 0.080, 0.065), 0.85, 0.0, 0.0),
    "mortar": (None, "M_Pbcrx_Mortar", (0.720, 0.680, 0.600), 0.80, 0.0, 0.0),
    "hull": (None, "M_Pbcrx_HullCharcoal", (0.020, 0.022, 0.028), 0.18, 0.0, 0.0),
    "darksteel": (None, "M_Pbcrx_DarkSteel", (0.045, 0.048, 0.052), 0.45, 0.80, 0.0),
    "stone": (None, "M_Pbcrx_PaleStone", (0.720, 0.710, 0.680), 0.65, 0.0, 0.0),
    "marble": (None, "M_Pbcrx_MarbleWhite", (0.860, 0.860, 0.840), 0.14, 0.0, 0.0),
    "wire": (None, "M_Pbcrx_Wire", (0.020, 0.020, 0.020), 0.5, 0.0, 0.0),
    "led": (None, "M_Pbcrx_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "bottle_green": (None, "M_Pbcrx_BottleGreen", (0.050, 0.200, 0.090), 0.12, 0.0, 0.35),
    "bottle_amber": (None, "M_Pbcrx_BottleAmber", (0.550, 0.250, 0.050), 0.12, 0.0, 0.35),
    "leaf": (None, "M_Pbcrx_Leaf", (0.045, 0.080, 0.030), 0.6, 0.0, 0.0),
    "soil": (None, "M_Pbcrx_Soil", (0.025, 0.022, 0.020), 0.95, 0.0, 0.0),
    "weave": (None, "M_Pbcrx_WeaveGrey", (0.420, 0.430, 0.440), 0.85, 0.0, 0.0),
    "velvet_red": (None, "M_Pbcrx_VelvetRed", (0.300, 0.040, 0.050), 0.95, 0.0, 0.0),
    "velvet_teal": (None, "M_Pbcrx_VelvetTeal", (0.020, 0.140, 0.130), 0.95, 0.0, 0.0),
    "velvet_plum": (None, "M_Pbcrx_VelvetPlum", (0.160, 0.050, 0.140), 0.95, 0.0, 0.0),
    "rope": (None, "M_Pbcrx_Rope", (0.620, 0.600, 0.550), 0.90, 0.0, 0.0),
    "fender": (None, "M_Pbcrx_Fender", (0.050, 0.050, 0.055), 0.80, 0.0, 0.0),
    "glassware": (None, "M_Pbcrx_Glassware", (0.550, 0.650, 0.680), 0.08, 0.0, 0.0),
    "sign": (None, "M_Pbcrx_SignPanel", (0.030, 0.040, 0.060), 0.35, 0.2, 0.15),
    "grille": (None, "M_Pbcrx_AmpGrille", (0.180, 0.180, 0.180), 0.90, 0.0, 0.0),
    "case_black": (None, "M_Pbcrx_GuitarCase", (0.015, 0.015, 0.018), 0.55, 0.0, 0.0),
}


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
    except Exception:  # noqa: BLE001
        pass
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
    # Real see-through glazing (the flat spec above is opaque): cabin front glass and end panes.
    M["glazing"] = make_mat("M_Pbcrx_Glass", (0.35, 0.45, 0.48), 0.05, 0.0, 0.0, opacity=0.18)
    made += 1
    log(f"materials: {reused} reused, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ furniture (local to a club frame)
def bistro_chair(f, M, lx, ly, face, seat_key="weave"):
    """Chair facing local +x of its subframe: legs, woven seat, back posts/panel/top rail."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["darksteel"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darksteel"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["darksteel"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M[seat_key], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["darksteel"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M[seat_key], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0)
    g.box("chair_frame", M["darksteel"], -24.0, 0.0, 86.0, 2.6, 41.0, 2.6)


def round_table(f, M, lx, ly, r=34.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.8, 74.8, r + 0.8)
    g.cyl("table_frame", M["darksteel"], 0.0, 0.0, 2.0, 72.0, 3.2)
    g.box("table_foot", M["darksteel"], 0.0, 0.0, 1.2, 56.0, 6.0, 2.4)
    g.box("table_foot", M["darksteel"], 0.0, 0.0, 1.2, 6.0, 56.0, 2.4)


def parasol(f, M, lx, ly):
    """Cream parasol over a patio table: pole through the table centre, shallow cone canopy,
    vent cap and four ribs under the canopy."""
    g = f.sub(lx, ly)
    g.cyl("parasol_pole", M["steel"], 0.0, 0.0, 0.0, 212.0, 2.2)
    g.mesh("parasol_canopy", CONE, M["canvas"], 0.0, 0.0, 236.0, 0.0, 1.9, 1.9, 0.36)
    g.cyl("parasol_cap", M["darksteel"], 0.0, 0.0, 253.0, 260.0, 8.0)
    for ex, ey in ((88.0, 0.0), (-88.0, 0.0), (0.0, 88.0), (0.0, -88.0)):
        g.rod("parasol_rib", M["darksteel"], (0.0, 0.0, 208.0), (ex, ey, 222.0), 1.4)
    count("parasols")


def lantern(f, M, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["bulb"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def bar_stool(f, M, lx, ly, seat_key):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["darksteel"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 62.0, 2.6)
    g.cyl("stool_seat", M[seat_key], 0.0, 0.0, 62.0, 67.0, 21.0)
    g.cyl("stool_foot", M["darksteel"], 0.0, 0.0, 18.0, 20.0, 14.0)


def planter_round(f, M, lx, ly):
    """Round planter: steel drum, visible soil set into an open granite rim ring (eight segments,
    so the soil shows instead of sitting buried under a solid cap), two leafy shrubs."""
    g = f.sub(lx, ly)
    g.cyl("planter_wall", M["darksteel"], 0.0, 0.0, 0.0, 38.0, 28.0)
    g.cyl("planter_soil", M["soil"], 0.0, 0.0, 38.0, 42.0, 25.0)
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        g.box("planter_rim", M["granite"], 26.5 * math.cos(a), 26.5 * math.sin(a), 42.0,
              21.0, 6.0, 8.0, yaw=math.degrees(a) + 90.0)
    g.ell("leaf_shrub", M["leaf"], 0.0, 0.0, 68.0, 24.0, 22.0, 26.0)
    g.ell("leaf_shrub", M["leaf"], 12.0, 8.0, 82.0, 15.0, 13.0, 17.0, yaw=60.0)
    count("planters")


def strand(b, M, f, a, c):
    """Festoon wire with sag between local points a and c (each (lx, ly, lz)); bulbs hang on it."""
    ax, ay = f.w(a[0], a[1])
    bx, by = f.w(c[0], c[1])
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t,
                    f.oz + a[2] + (c[2] - a[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["wire"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


def bottle_row(f, M, lx0, lx1, ly, z, phase):
    """Bottles standing in a row along lx on a shelf at height z (frame f)."""
    n = max(2, int((lx1 - lx0) / 24.0) + 1)
    for i in range(n):
        lx = lx0 + (lx1 - lx0) * (i / float(n - 1)) if n > 1 else lx0
        mat = M["bottle_amber"] if (i + phase) % 3 else M["bottle_green"]
        h = 21.0 + (i % 3) * 2.0
        f.cyl("bottle_body", mat, lx, ly, z, z + h, 4.4)
        f.cyl("bottle_neck", mat, lx, ly, z + h, z + h + 8.0, 1.7)


def mic_stand(f, M, lx, ly, z0, face=35.0):
    """A mic stand on the stage (frame f stands on the stage top): weighted base, slim pole,
    a boom angled toward the audience and a mic head."""
    g = f.sub(lx, ly, face, z0)
    g.cyl("mic_base", M["black"], 0.0, 0.0, -2.0, 4.0, 16.0)
    g.cyl("mic_pole", M["steel"], 0.0, 0.0, 4.0, 150.0, 1.8)
    g.rod("mic_boom", M["steel"], (0.0, 0.0, 146.0), (58.0, 0.0, 176.0), 1.5)
    g.ell("mic_head", M["black"], 62.0, 0.0, 178.0, 5.0, 5.0, 8.0)
    g.cyl("mic_band", M["mortar"], 58.0, 0.0, 170.0, 175.0, 5.4)


def amp_stack(f, M, lx, ly, z0):
    """A guitar amp on the stage: black cabinet, grille-cloth face toward the audience (+lx of
    its subframe), control strip and a small pilot light."""
    g = f.sub(lx, ly, 0.0, z0)
    g.box("amp_cabinet", M["black"], 0.0, 0.0, 26.0, 52.0, 34.0, 52.0)
    g.slab("amp_grille", M["grille"], 27.0, 29.0, -28.0, 28.0, 8.0, 44.0)
    g.slab("amp_topstrip", M["darksteel"], 16.0, 27.0, -28.0, 28.0, 44.0, 52.0)
    g.ell("amp_pilot", M["bulb"], 24.0, 22.0, 48.0, 1.6, 1.6, 1.6)
    g.box("amp_handle", M["darksteel"], 0.0, 0.0, 54.0, 18.0, 4.0, 3.0)


def guitar_on_stand(f, M, lx, ly, z0, s):
    """An electric guitar leaning on a stand at the stage front corner: flattened body,
    neck up at a lean, pickup plate. It reads from the patio through the glass. No player."""
    g = f.sub(lx, ly, 0.0, z0)
    g.ell("guitar_body", M["velvet_red"] if s < 0 else M["black"], 0.0, 0.0, 38.0, 20.0, 9.0, 26.0)
    g.rod("guitar_neck", M["darksteel"], (4.0, 0.0, 58.0), (16.0, 0.0, 118.0), 5.0, 3.0)
    g.box("guitar_head", M["black"], 18.0, 0.0, 122.0, 6.0, 5.0, 14.0, pitch=-28.0)
    g.slab("guitar_plate", M["mortar"], 8.0, 10.0, -8.0, 8.0, 30.0, 46.0)
    for sy in (-14.0, 14.0):
        g.rod("guitar_standleg", M["steel"], (0.0, sy, 2.0), (-6.0, sy, 34.0), 1.6)


def drum_kit(f, M, lx, ly, z0):
    """A compact blues drum kit on the stage (frame f stands on the stage top): kick drum
    facing the audience, snare, hi-hat, ride cymbal, floor tom and throne. No drummer."""
    g = f.sub(lx, ly, 0.0, z0)
    # kick: a cylinder pitched so its axis lies along local +x (toward the audience)
    wx, wy = g.w(0.0, 0.0)
    g.b.cyl("kick_shell", M["black"], wx, wy, g.oz + 28.0, g.oz + 68.0, 26.0, yaw=g.yaw, pitch=90.0)
    hx, hy = g.w(21.0, 0.0)
    g.b.cyl("kick_head", M["white"], hx, hy, g.oz + 48.0, g.oz + 50.0, 23.0, yaw=g.yaw, pitch=90.0)
    for a_deg in (90.0, 210.0, 330.0):
        px, py = g.w(20.0 * math.cos(math.radians(a_deg)), 20.0 * math.sin(math.radians(a_deg)))
        g.b.box("kick_leg", M["steel"], px, py, g.oz + 6.0, 3.0, 3.0, 12.0, yaw=g.yaw)
    # snare on its stand
    g.cyl("snare_shell", M["steel"], 30.0, -30.0, 48.0, 62.0, 17.0)
    g.cyl("snare_head", M["white"], 30.0, -30.0, 62.0, 63.5, 16.5)
    g.cyl("snare_stand", M["steel"], 30.0, -30.0, 0.0, 48.0, 1.6)
    # hi-hat
    g.cyl("hat_stand", M["steel"], 42.0, 32.0, 0.0, 80.0, 1.4)
    g.cyl("hat_low", M["mortar"], 42.0, 32.0, 80.0, 81.8, 15.0)
    g.cyl("hat_top", M["mortar"], 42.0, 32.0, 83.0, 84.8, 15.0)
    # ride on a tilted stand
    g.cyl("ride_stand", M["steel"], 18.0, 48.0, 0.0, 92.0, 1.4)
    rx, ry = g.w(18.0, 48.0)
    g.b.cyl("ride_cymbal", M["mortar"], rx, ry, g.oz + 92.0, g.oz + 94.0, 22.0, yaw=g.yaw, pitch=14.0)
    # floor tom
    g.cyl("tom_shell", M["black"], -22.0, -36.0, 24.0, 60.0, 20.0)
    g.cyl("tom_head", M["white"], -22.0, -36.0, 60.0, 61.5, 19.0)
    for a_deg in (60.0, 180.0, 300.0):
        px, py = g.w(-22.0 + 17.0 * math.cos(math.radians(a_deg)),
                     -36.0 + 17.0 * math.sin(math.radians(a_deg)))
        g.b.box("tom_leg", M["steel"], px, py, g.oz + 10.0, 3.0, 3.0, 20.0, yaw=g.yaw)
    # throne
    g.cyl("throne_seat", M["velvet_red"], -44.0, 24.0, 52.0, 60.0, 16.0)
    g.cyl("throne_stem", M["steel"], -44.0, 24.0, 0.0, 52.0, 1.8)
    count("drum_kits")


# ------------------------------------------------------------------ water / ground traces
def trace_z(x, y, z_top, z_bot):
    """Top hit z on a short vertical trace, or None. Traces run before anything is spawned (Batch
    queues until flush), so the ignore list is the empty list (never None)."""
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
    """Open water at x, y: no hit, or a hit at the water level. A hit over the level is a deck/slab
    or another barge; a hit well under it is the bed or dry ground."""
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


# ------------------------------------------------------------------ one blues club
# Frame: lx along the hull (-hx stern .. +hx bow/entry deck), ly across (-hw .. +hw).
# s = bs (bank side sign in ly), ls = -bs (lane side). Deck top is oz (WZ + DECK_OFF);
# local z are heights over the deck. Cabin on the bank half (ly s*0..s*180), patio on the
# lane half (ly ls*0..ls*210), entry through the bow end wall from the bow deck.
CAB0, CAB1 = -510.0, 430.0           # cabin ends in lx (940 cm of brick bar)
CAB_BACK = 180.0                    # cabin back wall at ly s*CAB_BACK
CAB_H = 315.0                       # cabin wall top / roof underside


def build_club(b, M, tag, name, seat_key, cx, cy, yaw, bs, shore_gz):
    f = Frame(b, cx, cy, DECK, yaw)
    hx, hw = HLEN / 2.0, HBEAM / 2.0
    s, ls = float(bs), -float(bs)
    wl = -DECK_OFF                  # waterline in local z (negative)

    # ---- hull: charcoal pontoon box, strake, boot-top at the waterline, deck in three slabs
    # with 2 cm expansion gaps, LED edge and hanging fenders on the lane side
    f.slab("hull", M["hull"], -hx, hx, -hw, hw, wl - 54.0, -14.0)
    for sy in (-1.0, 1.0):
        f.slab("hull_strake", M["black"], -hx - 4.0, hx + 4.0, sy * hw, sy * (hw + 5.0), -38.0, -18.0)
        f.box("hull_boot", M["white"], 0.0, sy * (hw + 0.5), wl - 2.0, HLEN, 2.0, 12.0)
    third = HLEN / 3.0
    for i in range(3):
        x0 = -hx + i * third + (1.0 if i else 0.0)
        x1 = -hx + (i + 1) * third - (0.0 if i == 2 else 1.0)
        f.slab("boat_deck", M["deck"], x0, x1, -hw, hw, -14.0, 0.0)
    f.slab("deck_edge", M["led"], -hx, hx, ls * hw, ls * (hw + 4.0), -6.0, -3.0)
    for fx in (-480.0, 0.0, 480.0):
        f.cyl("fender", M["fender"], fx, ls * (hw + 9.0), wl - 2.0, 38.0, 10.0)

    # ---- cabin plinth (extended under the end walls, so they stand on it) and brick back wall,
    # with darker brick pilasters on its outer face and pale mortar course bands
    f.slab("cabin_plinth", M["darksteel"], CAB0 - 6.0, CAB1 + 6.0, 0.0, s * CAB_BACK, 0.0, 8.0)
    f.slab("cabin_back", M["brick"], CAB0, CAB1, s * 172.0, s * CAB_BACK, 8.0, CAB_H)
    for px in (-510.0, -255.0, 0.0, 255.0, 430.0):
        f.box("brick_pilaster", M["brick_dark"], px, s * (CAB_BACK + 3.0), (8.0 + CAB_H) / 2.0,
              26.0, 6.0, CAB_H - 8.0)
    for mz in (90.0, 170.0, 250.0):
        f.box("mortar_band", M["mortar"], 0.0, s * (CAB_BACK + 1.5), mz, CAB1 - CAB0, 3.0, 5.0)
    # pale stone parapet cap along the back wall top (bank side, seen from the walkway above)
    f.box("parapet_cap", M["stone"], 0.0, s * CAB_BACK, CAB_H + 4.0, CAB1 - CAB0 + 12.0, 14.0, 8.0)

    # ---- glass front (ly = 0 plane, lane side of the cabin): kick, panes, mullions, header.
    # Five bays between brick piers; bay 3 (lx -40..148) is the sliding door to the patio.
    f.box("glass_kick", M["darksteel"], 0.0, ls * 2.0, 17.0, CAB1 - CAB0, 6.0, 18.0)
    f.box("glass_header", M["darksteel"], 0.0, ls * 2.0, 288.0, CAB1 - CAB0, 6.0, 20.0)
    bay_edges = [CAB0 + i * (CAB1 - CAB0) / 5.0 for i in range(6)]
    for i in range(5):
        if i == 3:
            continue                                    # open door bay (leaves below)
        f.slab("cabin_glass", M["glazing"], bay_edges[i] + 16.0, bay_edges[i + 1] - 16.0,
               ls * 0.0, ls * 1.6, 26.0, 278.0)
    for ex in bay_edges:                               # brick piers stand proud of the glass line
        f.box("brick_pier", M["brick_dark"], ex, ls * 4.0, (8.0 + CAB_H) / 2.0, 24.0, 12.0, CAB_H - 8.0)
    for ex in bay_edges[1:-1]:
        f.box("mullion", M["darksteel"], ex + 16.0, 0.0, 152.0, 5.0, 8.0, 252.0)
    # sliding door leaves, half open: two panes stacked on offset tracks at the bay's bow side,
    # each with its pull handle mounted on its own face
    f.slab("door_glass", M["glazing"], 40.0, 120.0, ls * 3.0, ls * 4.6, 26.0, 278.0)
    f.slab("door_glass", M["glazing"], 32.0, 112.0, ls * 7.0, ls * 8.6, 26.0, 278.0)
    f.cyl("door_pull", M["steel"], 112.0, ls * 6.4, 90.0, 150.0, 1.8)
    f.cyl("door_pull", M["steel"], 40.0, ls * 10.4, 90.0, 150.0, 1.8)
    f.slab("door_threshold", M["steel"], -40.0, 148.0, ls * 14.0, s * 14.0, 0.0, 9.0)

    # ---- stern end wall (lx CAB0): solid brick bank half, glazed lane half, mortar bands outside
    f.slab("end_wall", M["brick"], CAB0 - 6.0, CAB0, s * 90.0, s * CAB_BACK, 8.0, CAB_H)
    f.slab("end_kick", M["darksteel"], CAB0 - 6.0, CAB0, 0.0, s * 90.0, 8.0, 26.0)
    f.slab("end_glass", M["glazing"], CAB0 - 6.0, CAB0, 0.0, s * 90.0, 26.0, 278.0)
    f.slab("end_header", M["brick"], CAB0 - 6.0, CAB0, 0.0, s * 90.0, 278.0, CAB_H)
    for mz in (90.0, 170.0, 250.0):
        f.box("mortar_band_end", M["mortar"], CAB0 - 7.5, s * 135.0, mz, 3.0, 90.0, 5.0)
    # ---- bow end wall (lx CAB1): entry door (ly s*45..s*125, z 8..218 open) from the bow deck
    f.slab("end_wall", M["brick"], CAB1, CAB1 + 6.0, s * 125.0, s * CAB_BACK, 8.0, CAB_H)
    f.slab("end_kick", M["darksteel"], CAB1, CAB1 + 6.0, 0.0, s * 45.0, 8.0, 26.0)
    f.slab("end_glass", M["glazing"], CAB1, CAB1 + 6.0, 0.0, s * 45.0, 26.0, 278.0)
    f.slab("end_header", M["brick"], CAB1, CAB1 + 6.0, 0.0, s * 45.0, 278.0, CAB_H)
    f.slab("end_lintel", M["brick"], CAB1, CAB1 + 6.0, s * 45.0, s * 125.0, 218.0, CAB_H)
    f.box("door_post", M["darksteel"], CAB1 + 3.0, s * 45.0, 113.0, 8.0, 7.0, 210.0)
    f.box("door_post", M["darksteel"], CAB1 + 3.0, s * 125.0, 113.0, 8.0, 7.0, 210.0)
    f.slab("door_threshold", M["steel"], CAB1 - 6.0, CAB1 + 26.0, s * 45.0, s * 125.0, 0.0, 9.0)
    for mz in (90.0, 170.0):
        f.box("mortar_band_end", M["mortar"], CAB1 + 7.5, s * 152.0, mz, 3.0, 56.0, 5.0)
    # lit entry sign over the bow door, facing the entry deck (+lx)
    f.slab("entry_sign", M["sign"], CAB1 + 6.0, CAB1 + 14.0, s * 25.0, s * 145.0, 228.0, 266.0)
    f.text(f"{tag}_entry", "BLUES", CAB1 + 15.5, s * 85.0, 247.0, 0.0, 16.0, WHITE_TEXT)

    # ---- roof: deep slab with overhangs, dark fascia band carrying the name on the lane face,
    # brick parapet upstand on the ends, inset top slab, roof plant (HVAC box + vent)
    f.slab("roof_slab", M["darksteel"], CAB0 - 36.0, CAB1 + 36.0, ls * 16.0, s * 206.0, CAB_H, CAB_H + 18.0)
    f.box("fascia", M["sign"], 0.0, ls * 18.0, 304.0, CAB1 - CAB0 + 72.0, 8.0, 54.0)
    f.box("fascia_led", M["led"], 0.0, ls * 22.5, 280.0, CAB1 - CAB0 + 52.0, 1.0, 2.0)
    f.text(f"{tag}_fascia", name, 0.0, ls * 23.0, 304.0, ls * 90.0, 42.0, WHITE_TEXT)
    for ex in (CAB0 - 30.0, CAB1 + 30.0):
        f.box("brick_parapet", M["brick"], ex, s * 100.0, CAB_H + 27.0, 10.0, 210.0, 18.0)
    f.slab("roof_top", M["granite"], CAB0 - 16.0, CAB1 + 16.0, ls * 8.0, s * 198.0, CAB_H + 18.0, CAB_H + 26.0)
    f.box("hvac", M["darksteel"], -380.0, s * 120.0, CAB_H + 52.0, 170.0, 110.0, 52.0)
    f.cyl("roof_vent", M["steel"], 380.0, s * 135.0, CAB_H + 26.0, CAB_H + 70.0, 22.0)
    f.cyl("roof_vent_cap", M["darksteel"], 380.0, s * 135.0, CAB_H + 70.0, CAB_H + 76.0, 27.0)

    # ---- interior (frame gi stands on the plinth top, deck+8): the small stage at the stern end.
    # The audience in the cabin and on the patio faces -lx toward it; the bar runs down the back wall.
    gi = f.sub(0.0, 0.0, 0.0, 8.0)
    STAGE_Z = 28.0
    # stage platform: dark deck with a steel nosing on the audience edge and a brick-red front skirt
    gi.slab("stage_platform", M["black"], -505.0, -245.0, s * 8.0, s * 168.0, 0.0, STAGE_Z)
    gi.slab("stage_top", M["granite"], -505.0, -248.0, s * 8.0, s * 168.0, STAGE_Z, STAGE_Z + 1.0)
    gi.slab("stage_skirt", M["brick_dark"], -248.0, -245.0, s * 8.0, s * 168.0, 0.0, STAGE_Z)
    gi.box("stage_nosing", M["steel"], -246.5, s * 88.0, STAGE_Z + 0.5, 3.0, 160.0, 2.0)
    # backdrop panel on the stern wall face with a lit strip along its top
    gi.slab("stage_backdrop", M["brick_dark"], -502.0, -496.0, s * 14.0, s * 162.0, STAGE_Z, 238.0)
    gi.box("stage_backdrop_led", M["led"], -495.5, s * 88.0, 229.0, 2.0, 148.0, 2.0)
    # wash truss: two posts at the stage front corners, a crossbar, three cans with warm lenses.
    # Roof underside is local z 307 in gi (CAB_H - 8 plinth), so the bar hangs clear of it.
    for py in (s * 20.0, s * 156.0):
        gi.cyl("truss_post", M["darksteel"], -262.0, py, STAGE_Z, 252.0, 3.0)
    gi.rod("truss_bar", M["darksteel"], (-262.0, s * 20.0, 252.0), (-262.0, s * 156.0, 252.0), 3.0)
    for cy_ in (s * 45.0, s * 88.0, s * 131.0):
        gi.cyl("stage_can", M["black"], -262.0, cy_, 240.0, 252.0, 7.0)
        gi.cyl("stage_can_lens", M["bulb"], -262.0, cy_, 237.0, 240.0, 5.5)
    # the band's gear on the stage top (frame st stands on the stage top)
    st = gi.sub(0.0, 0.0, 0.0, STAGE_Z + 1.0)
    drum_kit(st, M, -400.0, s * 88.0, 0.0)
    amp_stack(st, M, -470.0, s * 140.0, 0.0)
    amp_stack(st, M, -470.0, s * 36.0, 0.0)
    guitar_on_stand(st, M, -285.0, s * 140.0, 0.0, s)
    mic_stand(st, M, -330.0, s * 62.0, 0.0, face=20.0)
    mic_stand(st, M, -315.0, s * 118.0, 0.0, face=-25.0)
    # music stand and a singer's stool at the stage front
    st.cyl("ms_base", M["black"], -300.0, s * 92.0, -2.0, 3.0, 14.0)
    st.cyl("ms_mast", M["steel"], -300.0, s * 92.0, 3.0, 92.0, 1.5)
    st.box("ms_desk", M["black"], -300.0, s * 92.0, 112.0, 2.0, 44.0, 30.0, yaw=0.0, pitch=-18.0)
    st.box("ms_score", M["mortar"], -303.0, s * 92.0, 112.0, 1.0, 34.0, 24.0, yaw=0.0, pitch=-18.0)
    st.cyl("stage_stool_seat", M[seat_key], -340.0, s * 92.0, 58.0, 64.0, 18.0)
    st.cyl("stage_stool_stem", M["steel"], -340.0, s * 92.0, 0.0, 58.0, 2.4)
    count("stages")

    # ---- the long bar along the back wall: counter, marble top, foot rail, LED line, stools
    gi.slab("bar_counter", M["granite"], -120.0, 360.0, s * 100.0, s * 145.0, 0.0, 105.0)
    gi.slab("bar_counter_top", M["marble"], -135.0, 375.0, s * 93.0, s * 153.0, 105.0, 109.0)
    gi.box("bar_led", M["led"], 120.0, s * 98.5, 96.0, 510.0, 1.6, 1.8)
    gi.rod("bar_footrail", M["steel"], (-120.0, s * 74.0, 28.0), (360.0, s * 74.0, 28.0), 3.0)
    for lx in (-60.0, 120.0, 300.0):
        gi.box("bar_footbracket", M["darksteel"], lx, s * 87.0, 28.0, 2.0, 26.0, 2.0)
    for lx in (-60.0, 60.0, 180.0, 300.0):
        bar_stool(gi, M, lx, s * 52.0, seat_key)
        count("bar_stools")
    # back-bar cabinet, mirror and two lit bottle shelves against the brick back wall
    gi.slab("bar_backcab", M["granite"], -100.0, 340.0, s * 156.0, s * 172.0, 0.0, 105.0)
    gi.slab("bar_backtop", M["marble"], -112.0, 352.0, s * 150.0, s * 176.0, 105.0, 109.0)
    gi.slab("bar_mirror", M["mirror"], -100.0, 340.0, s * 170.0, s * 172.0, 140.0, 258.0)
    for shelf_z in (140.0, 184.0):
        gi.slab("bar_shelf", M["granite"], -100.0, 340.0, s * 150.0, s * 172.0, shelf_z - 3.0, shelf_z)
        gi.box("shelf_led", M["led"], 120.0, s * 150.5, shelf_z - 4.0, 440.0, 2.0, 2.0)
        bottle_row(gi, M, -80.0, 320.0, s * 161.0, shelf_z, 1 if shelf_z < 150.0 else 2)
    # beer taps, glasses and an ice bucket on the counter top
    for lx in (-40.0, 140.0, 270.0):
        gi.cyl("tap_tower", M["steel"], lx, s * 136.0, 109.0, 134.0, 3.0)
        gi.rod("tap_handle", M["darksteel"], (lx, s * 136.0, 134.0), (lx + 14.0, s * 136.0, 142.0), 1.8)
    for lx in (0.0, 110.0, 220.0, 320.0):
        gi.cyl("glassware", M["glassware"], lx, s * 114.0, 109.0, 118.0, 3.0)
    gi.cyl("ice_bucket", M["steel"], 300.0, s * 124.0, 109.0, 125.0, 11.0)
    gi.cyl("ice_bucket_rim", M["steel"], 300.0, s * 124.0, 123.0, 126.0, 12.0)
    # pendants over the counter (roof underside is local z 307 in gi)
    for lx in (-60.0, 120.0, 300.0):
        gi.rod("pendant_wire", M["black"], (lx, s * 122.0, 307.0), (lx, s * 122.0, 252.0), 1.2)
        gi.cyl("pendant_shade", M["darksteel"], lx, s * 122.0, 242.0, 252.0, 16.0)
        gi.ell("bulb_pendant", M["bulb"], lx, s * 122.0, 234.0, 7.0, 7.0, 8.0)
    # two cafe tables inside, between the bar and the glass, chairs facing the stage (-lx)
    for lx in (190.0, 340.0):
        round_table(gi, M, lx, s * 42.0, r=30.0)
        bistro_chair(gi, M, lx + 62.0, s * 42.0, -90.0, seat_key)
        bistro_chair(gi, M, lx - 62.0, s * 42.0, 90.0, seat_key)
        lantern(gi, M, lx + 10.0, s * 32.0, 75.0)
        count("inside_tables")
        count("inside_chairs", 2)

    # ---- river patio over the water (lane half): tables, chairs facing across them, parasols
    def patio_set(lx, with_parasol):
        ly_t = ls * 105.0
        round_table(f, M, lx, ly_t)
        if with_parasol:
            parasol(f, M, lx, ly_t)
        bistro_chair(f, M, lx, ly_t - ls * 58.0, ls * 90.0, seat_key)    # cabin side, faces the lane
        bistro_chair(f, M, lx, ly_t + ls * 58.0, -ls * 90.0, seat_key)   # lane side, faces the cabin
        lantern(f, M, lx + 14.0, ly_t + ls * 16.0, 75.0)
        for gx, gy in ((-18.0, -10.0), (20.0, 12.0)):
            f.cyl("glassware", M["glassware"], lx + gx, ly_t + ls * gy, 75.0, 83.0, 3.0)
        count("patio_tables")
        count("patio_chairs", 2)

    patio_set(-380.0, True)
    patio_set(-20.0, False)
    patio_set(340.0, True)

    # ---- lane-edge steel rail in a shoe with a cap rail, full hull length
    rail_posts = [-620.0, -310.0, 0.0, 310.0, 620.0]
    f.slab("rail_shoe", M["steel"], -620.0, 620.0, ls * 192.0, ls * 204.0, 0.0, 10.0)
    for i in range(len(rail_posts) - 1):
        f.box("rail_mid", M["darksteel"], (rail_posts[i] + rail_posts[i + 1]) / 2.0,
              ls * 198.0, 56.0, abs(rail_posts[i + 1] - rail_posts[i]) - 6.0, 2.0, 2.0)
    for px in rail_posts:
        f.box("rail_post", M["steel"], px, ls * 198.0, 55.0, 6.0, 7.0, 100.0)
    f.box("rail_cap", M["steel"], 0.0, ls * 198.0, 107.0, 1256.0, 9.0, 7.0)

    # ---- end rails across the bow and stern decks, bank-side rails clear of the gangway
    def steel_rail(along_x, fixed, a, b):
        n = max(2, int(abs(b - a) / 160.0) + 1)
        for i in range(n + 1):
            t = i / float(n)
            v = a + (b - a) * t
            if along_x:
                f.box("rail_post", M["steel"], v, fixed, 52.0, 5.0, 5.0, 104.0)
            else:
                f.box("rail_post", M["steel"], fixed, v, 52.0, 5.0, 5.0, 104.0)
        for hz in (102.0, 56.0):
            if along_x:
                f.box("rail", M["steel"], (a + b) / 2.0, fixed, hz, abs(b - a), 4.0, 4.0)
            else:
                f.box("rail", M["steel"], fixed, (a + b) / 2.0, hz, 4.0, abs(b - a), 4.0)

    steel_rail(False, hx - 10.0, -hw + 20.0, hw - 20.0)     # bow end
    steel_rail(False, -hx + 10.0, -hw + 20.0, hw - 20.0)    # stern end
    steel_rail(True, s * (hw - 14.0), -hx + 20.0, CAB0)     # bank side, stern deck
    steel_rail(True, s * (hw - 14.0), 650.0, hx - 20.0)     # bank side, bow deck past the gangway gap

    # ---- festoon posts at the patio ends and three strands (along the lane edge + two cross)
    for px in (-500.0, 500.0):
        f.cyl("festoon_base", M["darksteel"], px, ls * 185.0, 0.0, 2.5, 12.0)
        f.cyl("festoon_post", M["black"], px, ls * 185.0, 2.5, 262.0, 2.3)
        f.ell("festoon_cap", M["black"], px, ls * 185.0, 263.0, 3.2, 3.2, 3.2)
    strand(b, M, f, (-500.0, ls * 185.0, 262.0), (500.0, ls * 185.0, 262.0))
    strand(b, M, f, (-500.0, ls * 16.0, 292.0), (-500.0, ls * 185.0, 262.0))
    strand(b, M, f, (500.0, ls * 16.0, 292.0), (500.0, ls * 185.0, 262.0))
    count("string_strands", 3)

    # ---- bow and stern deck furniture: planters in the lane corners, kegs, a crate and
    # guitar cases at the stern (the band's spare gear, stacked where it loads from the walkway)
    planter_round(f, M, 610.0, ls * 140.0)
    planter_round(f, M, -610.0, ls * 140.0)
    planter_round(f, M, -610.0, s * 140.0)
    for kx, ky in ((-560.0, s * 95.0), (-530.0, ls * 120.0)):
        f.cyl("keg", M["steel"], kx, ky, 0.0, 72.0, 26.0)
        f.cyl("keg_rim", M["darksteel"], kx, ky, 0.0, 6.0, 27.0)
        f.cyl("keg_rim", M["darksteel"], kx, ky, 62.0, 68.0, 27.0)
        count("kegs")
    f.box("crate", M["darksteel"], -555.0, s * 160.0, 22.5, 56.0, 30.0, 45.0)
    f.box("crate_lid", M["black"], -555.0, s * 160.0, 46.5, 60.0, 34.0, 3.0)
    for gx, gy in ((-600.0, s * 45.0), (-610.0, s * 75.0)):
        f.box("guitar_case", M["case_black"], gx, gy, 52.0, 22.0, 12.0, 104.0, pitch=-12.0)
        f.box("guitar_case_latch", M["steel"], gx + 8.0, gy, 70.0, 4.0, 13.0, 6.0, pitch=-12.0)
        count("guitar_cases")
    # entry mat on the bow deck where the gangway lands
    f.slab("entry_mat", M["darksteel"], 560.0, 660.0, s * 150.0, s * 205.0, 0.0, 2.0)

    # ---- mooring: four piles outside the corners, ropes to deck bollards
    bollards = {(-1, -1): (-(hx - 110.0), -(hw - 38.0)), (-1, 1): (-(hx - 110.0), hw - 38.0),
                (1, -1): (hx - 110.0, -(hw - 38.0)), (1, 1): (hx - 110.0, hw - 38.0)}
    for (ex, ey), (bx_, by_) in bollards.items():
        px, py = ex * (hx + 30.0), ey * (hw - 30.0)
        wx, wy = f.w(px, py)
        b.cyl("moor_pile", M["darksteel"], wx, wy, WZ - 220.0, DECK + 75.0, 13.0)
        b.cyl("moor_cap", M["steel"], wx, wy, DECK + 75.0, DECK + 83.0, 16.0)
        exw, eyw = f.w(bx_, by_)
        b.cyl("moor_bollard", M["steel"], exw, eyw, DECK, DECK + 26.0, 7.0)
        b.cyl("moor_bollard_cap", M["darksteel"], exw, eyw, DECK + 26.0, DECK + 30.0, 8.5)
        world_rod(b, "rope", M["rope"], (wx, wy, DECK + 68.0), (exw, eyw, DECK + 28.0), 3.2)
        count("mooring_piles")

    # ---- gangway (brow plank) from the bow deck bank edge to the traced walkway shore
    d_edge = f.w(600.0, s * hw)
    s_mid = f.w(600.0, s * (hw + 270.0))
    tvec = (f.c, f.s)

    def off_pt(base_xy, base_z, side):
        return (base_xy[0] + side * 55.0 * tvec[0], base_xy[1] + side * 55.0 * tvec[1], base_z)

    world_rod(b, "gangway", M["darksteel"], (d_edge[0], d_edge[1], DECK + 2.0),
              (s_mid[0], s_mid[1], shore_gz + 2.0), 110.0, 5.0)
    f.box("gang_hinge", M["steel"], 600.0, s * (hw + 1.0), 3.0, 120.0, 8.0, 6.0)
    for side in (-1.0, 1.0):
        world_rod(b, "gang_rail", M["steel"], off_pt(d_edge, DECK + 96.0, side),
                  off_pt(s_mid, shore_gz + 99.0, side), 2.4)
        for base_xy, base_z in ((d_edge, DECK), (s_mid, shore_gz)):
            px, py, _pz = off_pt(base_xy, base_z, side)
            b.cyl("gang_post", M["steel"], px, py, base_z, base_z + 96.0, 2.0)
    count("gangways")

    wx, wy = f.w(-380.0, s * 88.0)
    LIGHT_Q.append((f"stage_{tag}", wx, wy, DECK + 270.0, 350.0, 900.0))
    wx, wy = f.w(140.0, s * 110.0)
    LIGHT_Q.append((f"bar_{tag}", wx, wy, DECK + 275.0, 300.0, 900.0))
    wx, wy = f.w(-20.0, ls * 105.0)
    LIGHT_Q.append((f"patio_{tag}", wx, wy, DECK + 255.0, 400.0, 1200.0))
    wx, wy = f.w(640.0, 0.0)
    LIGHT_Q.append((f"entry_{tag}", wx, wy, DECK + 240.0, 200.0, 700.0))
    count("blues_clubs")
    return f


def try_club(clear, M, out_batch, tag, name, seat_key, cx, cy, yaw, bs):
    """Check one candidate spot whole, then queue its club. True when built (queued + claimed)."""
    hx, hw = HLEN / 2.0, HBEAM / 2.0
    s = float(bs)
    probe = Frame(out_batch, cx, cy, DECK, yaw)
    ly_lo = min(-hw - 60.0, s * (hw + 310.0))
    ly_hi = max(hw + 60.0, s * (hw + 310.0))
    x0, x1, y0, y1 = probe.aabb(-hx - 95.0, hx + 95.0, ly_lo, ly_hi)
    z0, z1 = WZ - 260.0, DECK + 420.0
    what = f"blues club {name} at ({cx:.0f},{cy:.0f})"
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=MARGIN, what=what):
        return False
    for lx, ly in ((-hx + 130.0, -(hw - 90.0)), (-hx + 130.0, hw - 90.0),
                   (hx - 130.0, -(hw - 90.0)), (hx - 130.0, hw - 90.0), (0.0, 0.0)):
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
    sx, sy = probe.w(600.0, s * (hw + 270.0))
    if not in_rw_site(sx, sy):
        log(f"skip {what}: gangway shore ({sx:.0f},{sy:.0f}) outside RW_SITE")
        return False
    soff, _sth = ring_offset_theta(sx, sy)
    if s < 0 and not (950.0 <= soff <= 1450.0):       # outer walkway band (900..1500)
        log(f"skip {what}: gangway shore ({sx:.0f},{sy:.0f}) at ring offset {soff:.0f}, not on the outer walkway")
        return False
    if s > 0 and not (-1450.0 <= soff <= -950.0):     # island walkway band (-1500..-900)
        log(f"skip {what}: gangway shore ({sx:.0f},{sy:.0f}) at ring offset {soff:.0f}, not on the island walkway")
        return False
    gz = clear.ground(sx, sy)
    if gz is None or not (WZ - 160.0 <= gz <= WZ + 950.0) or abs(gz - DECK) > 260.0:
        log(f"skip {what}: no standable gangway shore at ({sx:.0f},{sy:.0f}) (ground {gz})")
        return False
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        build_club(local, M, tag, name, seat_key, cx, cy, yaw, bs, gz)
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
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, {HLEN:.0f} x {HBEAM:.0f} cm, "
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


# Planned arcs: the gaps between keep-outs that par_boat_bars (42.5/137.5/222.5/317.5), par_jazz_barges
# (285/192/347), par_gastropubs_riverwalk (10/170/255) and par_floating_markets (35/125/205/290) do not
# use. Clearance still decides at run time. Shorter 1350 cm hulls thread the narrower gaps.
ZONES = (("delta", "DELTA BLUE", "velvet_red", 52.0),
         ("crosstown", "CROSSTOWN BLUES", "velvet_teal", 148.0),
         ("meridian", "BLUE MERIDIAN", "velvet_plum", 232.0))
BRIDGE_KEEP_ARC = 1500.0
FALLS_KEEP_ARC = 2400.0
STAIR_KEEP_ARC = 1350.0


def search_loop(clear, M, B):
    """Outer bank first in each planned arc, island bank as fallback (see docstring)."""
    made = 0
    for tag, name, seat_key, th0 in ZONES:
        done = False
        for dth in sweep_offsets(10.0, 2.0):
            th = (th0 + dth) % 360.0
            if arc_to(th, DP.BRIDGES) < BRIDGE_KEEP_ARC or arc_to(th, [90.0]) < FALLS_KEEP_ARC \
                    or arc_to(th, DP.STAIRS_OUTER) < STAIR_KEEP_ARC:
                continue
            cx, cy, nyaw = DP.at(th, 650.0)
            if try_club(clear, M, B, tag, name, seat_key, cx, cy, nyaw + 90.0, -1):
                made += 1
                done = True
                break
        if done:
            continue
        log(f"loop {name}: no clear outer-bank spot in the swept arc; trying the island bank")
        for dth in sweep_offsets(10.0, 2.0):
            th = (th0 + dth) % 360.0
            if arc_to(th, DP.BRIDGES) < BRIDGE_KEEP_ARC or arc_to(th, [90.0]) < FALLS_KEEP_ARC \
                    or arc_to(th, DP.STAIRS_ISLAND) < STAIR_KEEP_ARC:
                continue
            cx, cy, nyaw = DP.at(th, -650.0)
            if try_club(clear, M, B, tag, name, seat_key, cx, cy, nyaw + 90.0, 1):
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
    # Materials first: if a material cannot be made/loaded the run stops before anything is
    # destroyed (the previous run's clubs stay in place).
    M = build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    made = search_loop(clear, M, B)
    B.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of {len(ZONES)} planned blues clubs; clearance skipped {clear.skipped} spot(s)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_blues_clubs_riverwalk")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pbcrx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
