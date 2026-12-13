"""649. par_boat_bars (prefix pboax_, folder City/Paradise/BoatBars).

Job (unreal/Jobs/SWARM.md table row 649, word for word): "Floating boat bars moored along
the River Walk and the canals: a barge with a deck bar, stools, shade sails, string lights,
a gangway".

Section "Passes on 550-592 and paradise layer 3 (593-649, Dec 13)": 630-649 are new add-only
hangouts; same rules as 550-569 and 573-592: own prefix and folder, city_clear.Clearance
before every piece, stand on clear.ground(x, y), skip and log where that finds nothing,
invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear
of every earlier job's pieces. 649 stays clear of every boat lane. Every RULES.md pass holds.
No final pass.

What it builds (up to seven floating boat bars; each is fully checked before anything is
queued, and skipped + logged whole when blocked): a steel pontoon barge (gloss hull paint,
rub strake, boot-top stripe at the waterline, fenders on the lane side) hugging one bank,
deck about 90 cm over the water, with a deck bar at the stern (granite back bar with two lit
bottle shelves and a mirror, marble-topped counter on the serving face with foot rail, LED
line, reveals, glasses and an ice bucket, five stools, slatted pergola with pendants), a
mid-deck round table with two bistro chairs facing it and an umbrella, a fore lounge (two
lounge chairs facing the lane, side table with a lantern), flat shade sails on posts (two on
the long River Walk barges; one fore sail plus the umbrella on the shorter inlet/canal
barges) plus the bar pergola, planters with shrubs, festoon string lights on posts, steel rails with
a gap at the gangway, hanging fenders, mooring piles outside the four corners roped to deck
bollards, a brow gangway from the deck edge to the bank (its shore end standing on traced
ground), a lit bow name sign and a lit lane-side name panel (so arriving guests and passing
boats both read it), and one warm shadowless point light. Instanced: one ISM actor per part
and material, texts and lights spawned per barge.

Where (all read from district_plan / the canal plan at run time; nothing here invents its
own water):
- River Walk loop (district_plan ring): canal water is 18 m wide between the walkways
  (RW_WATER_Z -4360, walkways at RW_WALK_Z -4260). Four bars are searched for in the four
  gaps between the stairs/bridges/falls keep-outs (planned thetas 42.5, 137.5, 222.5, 317.5
  degrees, swept +-34 degrees in 2-degree steps), first hugging the OUTER bank (centreline
  offset +650 cm, beam 440 cm: lane edge at +430, so the tour boats' lanes (centreline
  +-260 cm, each 280 cm wide) stay untouched and at least 12 m of water stays open past
  every hull), then, if the
  outer bank has no clear spot in that quadrant, the inner (island) bank at offset -650 cm.
  Every candidate must keep 13.5 m of arc from a bridge centre, 24 m from the falls (90
  degrees) and 11.5 m from a stair (the gangway lands on the walkway), trace open water
  under all five hull points, pass Clearance.is_clear on its whole axis-aligned box
  (hull, piles, gangway and sail height; the box is claimed after a build), and trace a
  standable gangway shore on the walkway at a sane slope. Names: DRIFTLINE, EDDYLINE,
  SLACKWATER, QUIETWAKE.
- The inlet north of the falls (x 7500..9100, bay water -3750, between the road bridge at
  y -11900..-10300 and the falls overlook at y -14800, where hang_riverwalk's MIRAGE
  already floats mid-channel): one narrower bar (1050 x 360 cm) searched along the EAST
  bank (centre x 8890, lane edge x 8710, so 12 m of inlet stays open for boats and the
  hull box clears MIRAGE's deck edge after the 50 cm margin), centres
  tried from y -13800 out to -15075..-12925. Name: HEAD OF FALLS.
- The east-pad canal (job 42's corridor from bayx_east_blocks.json: water band
  y -1000..1000 at bay level, promenades on both banks): two bars (1000 x 460 cm) hugging
  the SOUTH bank, planned at x 28200 (middle stretch, between the mid-block footbridge
  and the next gondola: an 860 cm gap at planned stations, so this one builds only if
  the gondolas shifted or have not run yet, and is otherwise skipped and logged) and
  x 25200 (west stretch, between the west footbridge and the first gondola: at the
  gondolas' planned stations in par_canal_gondolas.py this is the one gap that fits a
  10 m hull plus margins). Centres shift in 200 cm steps up to +-2800 cm looking for a clear hull box;
  job 71's bridge spans from the same json are hard-excluded (footprint + 60 cm), and the
  gondolas / canal boats of jobs 44 and 554 stay clear through Clearance. Names: LOCKSIDE
  SOCIAL, TAILWATER. If job 71 has not cut the canal yet the water traces read dry and the
  canal bars are skipped + logged; re-running after job 71 completes them.

Clearance: allow_water=True (these bars float; the whole canal and the east half of the
loop sit inside city_clear's bay-water rectangles, so the RW_SITE / inlet / canal-band
guards below are what keep the job inside its area). Every actor destroyed at the start
starts with pboax_; nothing else is destroyed, hidden, moved or re-materialled. No actor
outside the three areas above is placed. Materials reused from the bay and street-life
kits on main (deck pave, boat white, boat glass, brushed steel, black, warm
bulb, granite); new flat gloss paints only in /Game/City/Paradise/BoatBars. No browns
anywhere (hull paints are navy, deep teal, oxblood and near-black gloss; canvas navy).

Builders copied here because those scripts run main() on import: Batch/Frame, ism_actor,
strand and make_mat from par_party_barges.py; ring maths from district_plan via DP.at.

Run in the live editor (PC session only):
    py "Scripts/par_boat_bars.py"
Log: par_boat_bars.txt next to this script. Never saves. Safe to re-run: destroys every
pboax_* actor first, touches nothing else.
Units are cm, z is up. Model: Muse Ember 1.1 Free.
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

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pboax_"
FOLDER = "City/Paradise/BoatBars"
ASSETS = "/Game/City/Paradise/BoatBars"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

WZ_RIVER = DP.RW_WATER_Z          # lower river water, -4360
WZ_BAY = DP.WATER_Z               # bay / inlet / canal water, -3750
MARGIN = 50.0                     # cm clearance margin (the city_clear default)

# canal plan (bayx_east_blocks.json, job 42): fallback values match par_canal_gondolas.py
CANAL_BAND = (-1000.0, 1000.0)    # water band (y0, y1)
CANAL_X = (24000.0, 40000.0)      # canal corridor x range
CANAL_BRIDGES = [(30800.0, 32800.0), (24038.5, 24600.0), (39400.0, 39961.5),
                 (27400.0, 28000.0), (35800.0, 36400.0)]   # (x0, x1) bridge spans

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pboax] " + str(msg))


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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass",
             "flame", "flower", "liquid", "mirror", "navlite", "glassware")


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

    def cone(self, key, mat, x, y, zc, r, h, yaw=0.0, pitch=0.0, roll=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CONE, mat, xform(x, y, zc, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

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
    """A local frame: +x forward (along the barge to the bow), +y to its left, z up from oz (deck top)."""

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

    def cone(self, key, mat, lx, ly, zc, r, h):
        x, y = self.w(lx, ly)
        self.b.cone(key, mat, x, y, self.oz + zc, r, h, yaw=self.yaw)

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
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pboax_DeckPave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pboax_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pboax_Glass", (0.02, 0.035, 0.06), 0.05, 0.30, 0.0),
    "steel": ("/Game/City/StreetLife/M_Lifex_BrushedSteel", "M_Pboax_Steel", (0.62, 0.63, 0.64), 0.35, 0.9, 0.0),
    "black": ("/Game/City/StreetLife/M_Lifex_Black", "M_Pboax_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pboax_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "granite": ("/Game/City/Grid/MI_Grid_Granite", "M_Pboax_Granite", (0.16, 0.16, 0.17), 0.35, 0.0, 0.0),
    "hull_navy": (None, "M_Pboax_HullNavy", (0.015, 0.040, 0.140), 0.18, 0.0, 0.0),
    "hull_teal": (None, "M_Pboax_HullTeal", (0.008, 0.150, 0.160), 0.18, 0.0, 0.0),
    "hull_ox": (None, "M_Pboax_HullOxblood", (0.300, 0.020, 0.030), 0.18, 0.0, 0.0),
    "hull_black": (None, "M_Pboax_HullBlack", (0.014, 0.014, 0.016), 0.20, 0.0, 0.0),
    "dark": (None, "M_Pboax_DarkSteel", (0.10, 0.11, 0.12), 0.45, 0.85, 0.0),
    "marble": (None, "M_Pboax_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "wire": (None, "M_Pboax_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "led": (None, "M_Pboax_WarmStrip", (1.0, 0.6, 0.28), 0.5, 0.0, 10.0),
    "flame": (None, "M_Pboax_Flame", (0.8, 0.4, 0.08), 0.15, 0.0, 3.0),
    "bottle": (None, "M_Pboax_Bottle", (0.06, 0.14, 0.10), 0.12, 0.0, 0.0),
    "liquid_amber": (None, "M_Pboax_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.2),
    "liquid_green": (None, "M_Pboax_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.8),
    "leaf": (None, "M_Pboax_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "soil": (None, "M_Pboax_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "weave": (None, "M_Pboax_Weave", (0.60, 0.60, 0.59), 0.85, 0.0, 0.0),
    "cushion": (None, "M_Pboax_Cushion", (0.74, 0.73, 0.70), 0.90, 0.0, 0.0),
    "canvas": (None, "M_Pboax_CanvasNavy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "rope": (None, "M_Pboax_Rope", (0.72, 0.72, 0.69), 0.90, 0.0, 0.0),
    "sign": (None, "M_Pboax_SignPanel", (0.03, 0.04, 0.06), 0.35, 0.2, 0.15),
    "glassware": (None, "M_Pboax_Glassware", (0.55, 0.65, 0.68), 0.08, 0.0, 0.0),
    "fender": (None, "M_Pboax_Fender", (0.05, 0.05, 0.055), 0.80, 0.0, 0.0),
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


def load_canal_plan():
    """Bridge spans and the water band from job 42's json (par_canal_gondolas reads the same file)."""
    global CANAL_BAND, CANAL_BRIDGES
    if not os.path.exists(BLOCKS_JSON):
        log(f"WARNING: {BLOCKS_JSON} missing: using nominal canal constants")
        return
    try:
        with open(BLOCKS_JSON, encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception as e:  # noqa: BLE001
        log(f"WARNING: could not read {BLOCKS_JSON} ({e}): using nominal canal constants")
        return
    canal = data.get("canal") or {}
    band = canal.get("water_band") or []
    if len(band) == 4:
        CANAL_BAND = (float(band[2]), float(band[3]))
    spans = [(float(b["x0"]), float(b["x1"])) for b in (canal.get("bridges") or [])
             if b.get("x0") is not None and b.get("x1") is not None]
    if spans:
        CANAL_BRIDGES = spans
    log(f"canal plan from bayx_east_blocks.json: water band y {CANAL_BAND[0]:.0f}..{CANAL_BAND[1]:.0f}, "
        f"{len(CANAL_BRIDGES)} bridge spans {CANAL_BRIDGES}")


# ------------------------------------------------------------------ furniture (local to a barge frame)
def bistro_chair(f, M, lx, ly, face):
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_frame", M["dark"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["dark"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["dark"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M["weave"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["dark"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["weave"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0)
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


def bar_stool(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["dark"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 62.0, 2.6)
    g.cyl("stool_seat", M["cushion"], 0.0, 0.0, 62.0, 67.0, 21.0)


def lantern(f, M, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["flame"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def umbrella(f, M, lx, ly):
    """A patio umbrella over the mid-deck table: pole, cone canopy, ribs, finial, rim bulbs."""
    g = f.sub(lx, ly)
    g.cyl("umbrella_pole", M["steel"], 0.0, 0.0, 2.0, 248.0, 2.4)
    g.cone("umbrella_canopy", M["canvas"], 0.0, 0.0, 240.0, 108.0, 46.0)
    g.cyl("umbrella_finial", M["steel"], 0.0, 0.0, 260.0, 272.0, 2.5)
    g.ell("bulb_finial", M["bulb"], 0.0, 0.0, 274.0, 3.2, 3.2, 3.2)
    for k in range(8):
        a = math.radians(22.5 + k * 45.0)
        rx, ry = 104.0 * math.cos(a), 104.0 * math.sin(a)
        g.rod("umbrella_rib", M["steel"], (0.0, 0.0, 240.0), (rx * 0.96, ry * 0.96, 219.0), 1.2)
        g.ell("bulb", M["bulb"], rx * 0.92, ry * 0.92, 215.0, 2.6, 2.6, 3.4)


def planter_lx(f, M, cx, ly, length=260.0):
    """A hollow steel planter running along lx at ly, with coping, soil and three shrubs."""
    f.box("planter_wall", M["dark"], cx, ly - 17.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["dark"], cx, ly + 17.0, 28.0, length, 4.0, 56.0)
    f.box("planter_wall", M["dark"], cx - length / 2.0 + 2.0, ly, 28.0, 4.0, 38.0, 56.0)
    f.box("planter_wall", M["dark"], cx + length / 2.0 - 2.0, ly, 28.0, 4.0, 38.0, 56.0)
    f.slab("planter_soil", M["soil"], cx - length / 2.0 + 6.0, cx + length / 2.0 - 6.0, ly - 15.0, ly + 15.0, 42.0, 48.0)
    f.box("planter_coping", M["granite"], cx, ly - 17.0, 58.0, length + 4.0, 7.0, 4.0)
    f.box("planter_coping", M["granite"], cx, ly + 17.0, 58.0, length + 4.0, 7.0, 4.0)
    for i, dx in enumerate((-length / 3.0, 0.0, length / 3.0)):
        f.ell("leaf_shrub", M["leaf"], cx + dx, ly, 72.0, 22.0, 20.0, 26.0, yaw=(i * 120.0) % 360.0)
        f.ell("leaf_shrub", M["leaf"], cx + dx + 16.0, ly + 7.0 - i * 5.0, 84.0, 14.0, 13.0, 17.0, yaw=(i * 120.0 + 60.0) % 360.0)
    for i, dx in enumerate((-length / 2.0 + 45.0, length / 2.0 - 45.0)):
        f.ell("bulb_shrub", M["bulb"] if i % 2 else M["leaf"], cx + dx, ly + 8.0, 60.0, 3.0, 3.0, 3.0)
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


def shade_sail(f, M, lx0, lx1, hw):
    """A flat tensioned canvas sail on four posts, with perimeter cables under the canvas edge."""
    lys = hw - 70.0
    for px in (lx0, lx1):
        for py in (-lys, lys):
            f.box("sail_post", M["dark"], px, py, 139.0, 6.0, 6.0, 278.0)
            f.ell("sail_cap", M["steel"], px, py, 280.0, 4.2, 4.2, 4.2)
    f.slab("sail_canvas", M["canvas"], lx0 - 15.0, lx1 + 15.0, -(hw - 62.0), hw - 62.0, 279.0, 282.0)
    for sly in (-(hw - 62.0) / 2.0, 0.0, (hw - 62.0) / 2.0):   # canvas seams, 1 cm proud of the cloth
        f.box("sail_seam", M["dark"], (lx0 + lx1) / 2.0, sly, 282.5, (lx1 - lx0) + 30.0, 5.0, 1.0)
    for py in (-lys, lys):
        f.rod("sail_cable", M["wire"], (lx0, py, 277.0), (lx1, py, 277.0), 1.6)
    for px in (lx0, lx1):
        f.rod("sail_cable", M["wire"], (px, -lys, 277.0), (px, lys, 277.0), 1.6)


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
    """Open water at x, y (par_canal_gondolas' gating): no hit, or a hit at the water level.
    A hit over the level is a deck/slab; a hit well under it is the bed or dry ground."""
    h = trace_z(x, y, wz + 320.0, wz - 320.0)
    return h is None or wz - 6.0 <= h <= wz + 1.0


def ring_offset_theta(x, y):
    """Ring offset (district_plan.ring) through (x, y) and its angle in degrees (rw_river's maths)."""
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


def in_rw_area(x, y):
    s = DP.RW_SITE
    if s[0] <= x <= s[1] and s[2] <= y <= s[3]:
        return True
    ix0, ix1, iy0, iy1 = DP.INLET
    return ix0 - 300.0 <= x <= ix1 + 300.0 and iy0 <= y <= iy1


def in_canal_area(x, y):
    return (CANAL_X[0] - 100.0 <= x <= CANAL_X[1] + 100.0
            and CANAL_BAND[0] - 100.0 <= y <= CANAL_BAND[1] + 100.0)


# ------------------------------------------------------------------ one boat bar
# Frame: lx along the barge (-hx stern .. +hx bow), ly across (-hw .. +hw); bs = bank side
# (+1 bank at +ly, -1 bank at -ly), ls = -bs = lane side. Deck top is oz (wz + deck_off);
# local z are heights over the deck. Geometry is queued into b only; the caller merges on success.
def build_barge(b, M, tag, name, hull_key, cx, cy, yaw, wz, deck_off, bs, length, beam, shore_gz):
    deck = wz + deck_off
    f = Frame(b, cx, cy, deck, yaw)
    hx, hw = length / 2.0, beam / 2.0
    ls = -bs
    wl = -float(deck_off)                      # waterline in local z (negative)

    # hull: gloss pontoon box under the deck, rub strake at the deck edge, boot-top stripe at
    # the waterline, deck in three slabs with 2 cm expansion gaps, LED line on the lane side
    f.slab("hull", M[hull_key], -hx, hx, -hw, hw, wl - 48.0, -14.0)
    for sy in (-1.0, 1.0):
        f.slab("hull_strake", M["black"], -hx - 4.0, hx + 4.0, sy * hw, sy * (hw + 5.0), -38.0, -18.0)
        f.box("hull_boot", M["white"], 0.0, sy * (hw + 0.5), wl - 2.0, length, 2.0, 12.0)
    third = length / 3.0
    for i in range(3):
        x0 = -hx + i * third + (1.0 if i else 0.0)
        x1 = -hx + (i + 1) * third - (0.0 if i == 2 else 1.0)
        f.slab("boat_deck", M["deck"], x0, x1, -hw, hw, -14.0, 0.0)
    f.slab("deck_edge", M["led"], -hx, hx, ls * hw, ls * (hw + 4.0), -6.0, -3.0)
    # fenders hanging on the lane side at the waterline
    for fx in (-hx * 0.55, 0.0, hx * 0.55):
        f.cyl("fender", M["fender"], fx, ls * (hw + 9.0), wl - 2.0, 38.0, 10.0)

    # rails: posts + two rails on the lane side, the bow end, and the bank side in two runs
    # leaving the gangway gap (lx -110..+110) open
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
    rail_run(hx - 14.0, hx - 14.0, -hw + 30.0, hw - 30.0, along_x=False)

    # ---- the bar at the stern: back bar, bottle shelves + mirror, counter, stools, pergola
    bb_w = beam - 150.0                          # back-bar width across
    ct_w = beam - 130.0                          # counter width across
    f.box("bar_backcab", M["granite"], -hx + 34.0, 0.0, 53.0, 68.0, bb_w, 106.0)
    f.box("bar_backtop", M["marble"], -hx + 34.0, 0.0, 107.5, 84.0, bb_w + 20.0, 3.0)
    f.box("glass_mirror", M["glass"], -hx + 58.0, 0.0, 168.0, 2.0, bb_w - 20.0, 124.0)   # sits on the back top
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
    f.box("bar_led", M["led"], ct_cx + 31.3, 0.0, 100.0, 1.6, ct_w, 1.8)   # serving face (+lx)
    f.rod("bar_footrail", M["steel"], (ct_cx + 54.0, -ct_w / 2.0 + 12.0, 30.0),
          (ct_cx + 54.0, ct_w / 2.0 - 12.0, 30.0), 3.0)
    for ly in (-ct_w / 4.0, 0.0, ct_w / 4.0):
        f.box("bar_footbracket", M["dark"], ct_cx + 43.0, ly, 30.0, 24.0, 2.0, 2.0)
    stool_step = min(65.0, (beam - 200.0) / 4.0)
    for i in range(5):
        bar_stool(f, M, -hx + 268.0, (i - 2) * stool_step)
    # glasses on the counter top, an ice bucket, and two bottle crates at the stern corners
    for i in range(5):
        f.cyl("glassware", M["glassware"], ct_cx + 8.0, (i - 2) * 50.0, 110.0, 119.0, 3.0)
    f.cyl("ice_bucket", M["steel"], ct_cx - 14.0, -(ct_w / 2.0 - 34.0), 110.0, 126.0, 11.0)
    f.cyl("ice_bucket_rim", M["steel"], ct_cx - 14.0, -(ct_w / 2.0 - 34.0), 124.0, 127.0, 12.0)
    for sy in (-1.0, 1.0):
        f.box("bar_crate", M["dark"], -hx + 95.0, sy * (bb_w / 2.0 + 34.0), 15.0, 44.0, 46.0, 30.0)
        f.box("bar_crate_top", M["black"], -hx + 95.0, sy * (bb_w / 2.0 + 34.0), 31.0, 38.0, 40.0, 2.0)
    # pergola over the bar: posts, side beams, slats across, LED under the bow beam, pendants
    for px in (-hx + 18.0, -hx + 300.0):
        for py in (-(hw - 42.0), hw - 42.0):
            f.box("bar_post", M["white"], px, py, 141.0, 7.0, 7.0, 282.0)
    for py in (-(hw - 42.0), hw - 42.0):
        f.box("bar_beam", M["white"], -hx + 159.0, py, 280.0, 292.0, 7.0, 8.0)
    lx = -hx + 30.0
    while lx <= -hx + 292.0:
        f.box("bar_slat", M["white"], lx, 0.0, 286.5, 12.0, beam - 70.0, 6.0)
        lx += 34.0
    f.box("bar_beam_led", M["led"], -hx + 300.0, 0.0, 275.0, 1.6, beam - 110.0, 2.0)
    for ly in (-70.0, 70.0):
        f.rod("bar_pendant_wire", M["black"], (ct_cx, ly, 282.0), (ct_cx, ly, 228.0), 1.2)
        f.ell("bulb_pendant", M["bulb"], ct_cx, ly, 220.0, 7.0, 7.0, 8.0)

    # ---- mid-deck table set facing each other, umbrella over it
    t_ly = ls * (hw - 150.0)
    table_round(f, M, 0.0, t_ly)
    bistro_chair(f, M, 0.0, t_ly + ls * 62.0, -ls * 90.0)     # lane chair faces the table/bank
    bistro_chair(f, M, 0.0, t_ly - ls * 62.0, ls * 90.0)      # bank chair faces the table/lane
    lantern(f, M, 14.0, t_ly + 16.0, 75.0)
    umbrella(f, M, 0.0, t_ly)

    # ---- fore lounge: two chairs facing the lane + side table, under the second sail
    ch_ly = ls * (hw - 110.0)
    lounge_chair(f, M, hx - 365.0, ch_ly, ls * 90.0)
    lounge_chair(f, M, hx - 225.0, ch_ly, ls * 90.0)
    side_table(f, M, hx - 295.0, ch_ly)
    lantern(f, M, hx - 295.0, ch_ly, 47.0)
    if length >= 1200.0:
        shade_sail(f, M, -hx + 415.0, -hx + 685.0, hw)        # over the table set (long barges only)
    # fore sail over the lounge; its stern post is clamped to lx +150 so on the short hulls
    # it clears the umbrella canopy (r108 at lx 0) and the mid sail panel edge
    shade_sail(f, M, max(hx - 455.0, 150.0), hx - 95.0, hw)

    # ---- planters (stern on the lane side, bow on the bank side; gangway gap stays clear)
    planter_lx(f, M, -hx + 450.0, ls * (hw - 40.0))
    planter_lx(f, M, hx - 195.0, bs * (hw - 40.0))

    # ---- festoon posts and strands (lane side, bank side, and across stern/mid/bow; the mid
    # pair sits at lx +180, clear of the gangway entrance at lx 0 on the bank side)
    fposts = [(-hx + 50.0, -(hw - 45.0)), (-hx + 50.0, hw - 45.0), (180.0, -(hw - 45.0)), (180.0, hw - 45.0),
              (hx - 50.0, -(hw - 45.0)), (hx - 50.0, hw - 45.0)]
    for px, py in fposts:
        f.cyl("festoon_base", M["dark"], px, py, 0.0, 2.5, 12.0)
        f.cyl("festoon_post", M["black"], px, py, 2.5, 260.0, 2.3)
        f.ell("festoon_cap", M["black"], px, py, 261.0, 3.2, 3.2, 3.2)
    strand(b, M, f, (-hx + 50.0, ls * (hw - 45.0)), (hx - 50.0, ls * (hw - 45.0)))
    strand(b, M, f, (-hx + 50.0, bs * (hw - 45.0)), (hx - 50.0, bs * (hw - 45.0)))
    strand(b, M, f, (-hx + 50.0, -(hw - 45.0)), (-hx + 50.0, hw - 45.0))
    strand(b, M, f, (180.0, -(hw - 45.0)), (180.0, hw - 45.0))
    strand(b, M, f, (hx - 50.0, -(hw - 45.0)), (hx - 50.0, hw - 45.0))
    count("string_strands", 5)

    # ---- signs: bow panel facing forward, lane-side panel facing the water lane
    for sy in (-(hw - 70.0), hw - 70.0):
        f.box("sign_post", M["dark"], hx - 55.0, sy, 75.0, 5.0, 5.0, 150.0)
    f.box("sign_panel", M["sign"], hx - 55.0, 0.0, 147.0, 4.0, beam - 120.0, 58.0)
    f.box("sign_led", M["led"], hx - 52.3, 0.0, 119.5, 1.0, beam - 140.0, 1.6)
    f.text(f"{tag}_bow", name, hx - 51.0, 0.0, 147.0, 0.0, 15.0, WHITE_TEXT)
    sc_cx = hx - 575.0
    for px in (sc_cx - 240.0, sc_cx + 240.0):
        f.box("sign_post", M["dark"], px, ls * (hw - 8.0), 75.0, 5.0, 6.0, 150.0)
    f.box("sign_panel", M["sign"], sc_cx, ls * (hw - 8.0), 174.0, 560.0, 4.0, 48.0)
    f.box("sign_led", M["led"], sc_cx, ls * (hw - 5.5), 152.5, 540.0, 1.0, 2.0)
    f.text(f"{tag}_lane", name, sc_cx, ls * (hw - 4.0), 174.0, ls * 90.0, 21.0, WHITE_TEXT)
    count("signs", 2)

    # ---- mooring: four piles outside the corners, ropes to deck bollards
    bollards = {(-1, -1): (-hx + 150.0, -(hw - 38.0)), (-1, 1): (-hx + 150.0, hw - 38.0),
                (1, -1): (hx - 45.0, -(hw - 38.0)), (1, 1): (hx - 45.0, hw - 38.0)}
    for (ex, ey), (bx_, by_) in bollards.items():
        px, py = ex * (hx + 30.0), ey * (hw - 30.0)
        wx, wy = f.w(px, py)
        b.cyl("moor_pile", M["dark"], wx, wy, wz - 220.0, deck + 75.0, 13.0)
        b.cyl("moor_cap", M["steel"], wx, wy, deck + 75.0, deck + 83.0, 16.0)
        exw, eyw = f.w(bx_, by_)
        b.cyl("moor_bollard", M["steel"], exw, eyw, deck, deck + 26.0, 7.0)
        b.cyl("moor_bollard_cap", M["dark"], exw, eyw, deck + 26.0, deck + 30.0, 8.5)
        world_rod(b, "rope", M["rope"], (wx, wy, deck + 68.0), (exw, eyw, deck + 28.0), 3.2)
        count("mooring_piles")

    # ---- gangway (brow plank) from the bank-side deck edge to the traced shore point
    d_edge = f.w(0.0, bs * hw)
    s_mid = f.w(0.0, bs * (hw + 270.0))
    tvec = (f.c, f.s)                                     # local +lx in world (tangent dir)
    def off_pt(base_xy, base_z, side):
        return (base_xy[0] + side * 55.0 * tvec[0], base_xy[1] + side * 55.0 * tvec[1], base_z)
    world_rod(b, "gangway", M["dark"], (d_edge[0], d_edge[1], deck + 2.0),
              (s_mid[0], s_mid[1], shore_gz + 2.0), 110.0, 5.0)
    f.box("gang_hinge", M["steel"], 0.0, bs * (hw + 1.0), 3.0, 120.0, 8.0, 6.0)
    for side in (-1.0, 1.0):
        world_rod(b, "gang_rail", M["steel"], off_pt(d_edge, deck + 96.0, side), off_pt(s_mid, shore_gz + 99.0, side), 2.4)
        for base_xy, base_z in ((d_edge, deck), (s_mid, shore_gz)):
            px, py, _pz = off_pt(base_xy, base_z, side)
            b.cyl("gang_post", M["steel"], px, py, base_z + 2.0, base_z + 96.0, 2.0)
    count("gangways")

    wx, wy = f.w(0.0, 0.0)
    LIGHT_Q.append((f"deck_{tag}", wx, wy, deck + 245.0, 450.0, 1600.0))
    count("boat_bars")
    return f


def try_barge(clear, M, out_batch, tag, name, hull_key, cx, cy, yaw, wz, deck_off, bs,
              length, beam, area):
    """Check one candidate spot, then queue its barge. True when built (queued + claimed)."""
    deck = wz + deck_off
    hx, hw = length / 2.0, beam / 2.0
    probe = Frame(out_batch, cx, cy, deck, yaw)          # w()/aabb() only; queues nothing
    ly_lo = min(-hw - 45.0, bs * (hw + 300.0))
    ly_hi = max(hw + 45.0, bs * (hw + 300.0))
    x0, x1, y0, y1 = probe.aabb(-hx - 95.0, hx + 95.0, ly_lo, ly_hi)
    z0, z1 = wz - 160.0, deck + 410.0
    what = f"boat bar {name} at ({cx:.0f},{cy:.0f})"
    if not clear.is_clear(x0, x1, y0, y1, z0, z1, margin=MARGIN, what=what):
        return False
    # open water under the hull (5 traces), inside the job's area, and (loop only) in the channel
    for lx, ly in ((-hx + 150.0, -(hw - 90.0)), (-hx + 150.0, hw - 90.0),
                   (hx - 150.0, -(hw - 90.0)), (hx - 150.0, hw - 90.0), (0.0, 0.0)):
        px, py = probe.w(lx, ly)
        if area in ("rw", "loop") and not in_rw_area(px, py):
            log(f"skip {what}: point ({px:.0f},{py:.0f}) outside the River Walk / inlet area")
            return False
        if area == "canal" and not in_canal_area(px, py):
            log(f"skip {what}: point ({px:.0f},{py:.0f}) outside the canal band")
            return False
        if area == "loop":
            off, _th = ring_offset_theta(px, py)
            if not (-880.0 <= off <= 880.0):
                log(f"skip {what}: point ({px:.0f},{py:.0f}) at ring offset {off:.0f}, outside the channel")
                return False
        if not is_open_water(px, py, wz):
            log(f"skip {what}: no open water at ({px:.0f},{py:.0f}) (dry, deck or bed traced)")
            return False
    # the gangway shore: traced ground on the walkway / promenade / bank at a sane slope
    sx, sy = probe.w(0.0, bs * (hw + 270.0))
    if area in ("rw", "loop") and not in_rw_area(sx, sy):
        log(f"skip {what}: gangway shore ({sx:.0f},{sy:.0f}) outside the River Walk / inlet area")
        return False
    if area == "canal" and not (CANAL_X[0] - 100.0 <= sx <= CANAL_X[1] + 100.0
                                and CANAL_BAND[0] - 1100.0 <= sy <= CANAL_BAND[1] + 1100.0):
        log(f"skip {what}: gangway shore ({sx:.0f},{sy:.0f}) off the canal promenades")
        return False
    gz = clear.ground(sx, sy)
    if gz is None or not (wz - 160.0 <= gz <= wz + 950.0) or abs(gz - deck) > 260.0:
        log(f"skip {what}: no standable gangway shore at ({sx:.0f},{sy:.0f}) (ground {gz})")
        return False
    # build into a scratch batch; merge only on success so a failure leaves no fragments
    local = Batch()
    n_text, n_light = len(TEXT_Q), len(LIGHT_Q)
    stat_snap = dict(STAT)
    try:
        build_barge(local, M, tag, name, hull_key, cx, cy, yaw, wz, deck_off, bs, length, beam, gz)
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
    log(f"{name}: built at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, {length:.0f} x {beam:.0f} cm, "
        f"deck top {deck:.0f}, gangway shore ground {gz:.0f}")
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


def search_loop(clear, M, B):
    """River Walk loop: outer bank first in each quadrant gap, inner (island) bank as fallback."""
    made = 0
    zones = [(42.5, "driftline", "DRIFTLINE"), (137.5, "eddyline", "EDDYLINE"),
             (222.5, "slackwater", "SLACKWATER"), (317.5, "quietwake", "QUIETWAKE")]
    inner_zones = [22.0, 157.0, 247.0, 337.0]
    hulls = ["hull_navy", "hull_teal", "hull_ox", "hull_black"]
    for idx, (th0, tag, name) in enumerate(zones):
        done = False
        for dth in sweep_offsets(34.0, 2.0):
            th = (th0 + dth) % 360.0
            if arc_to(th, DP.BRIDGES) < 1350.0 or arc_to(th, [90.0]) < 2400.0 or arc_to(th, DP.STAIRS_OUTER) < 1150.0:
                continue
            cx, cy, nyaw = DP.at(th, 650.0)
            if try_barge(clear, M, B, tag, name, hulls[idx], cx, cy, nyaw + 90.0,
                         WZ_RIVER, 90.0, -1, 1350.0, 440.0, "loop"):
                made += 1
                done = True
                break
        if done:
            continue
        log(f"loop {name}: no clear outer-bank spot in the swept arc; trying the island bank")
        for dth in sweep_offsets(20.0, 2.0):
            th = (inner_zones[idx] + dth) % 360.0
            if arc_to(th, DP.BRIDGES) < 1350.0 or arc_to(th, [90.0]) < 2400.0 or arc_to(th, DP.STAIRS_ISLAND) < 1150.0:
                continue
            cx, cy, nyaw = DP.at(th, -650.0)
            if try_barge(clear, M, B, tag, name, hulls[idx], cx, cy, nyaw + 90.0,
                         WZ_RIVER, 90.0, 1, 1350.0, 440.0, "loop"):
                made += 1
                done = True
                break
        if not done:
            log(f"loop {name}: SKIPPED whole quadrant (no clear water spot on either bank)")
    return made


def search_inlet(clear, M, B):
    """Inlet north of the falls, east bank, clear of MIRAGE (hrwx_), the road bridge and the overlook."""
    for cy in (-13800.0, -14200.0, -13400.0, -14600.0, -13000.0, -15000.0, -12600.0):
        if cy - 525.0 < -15600.0 or cy + 525.0 > -12400.0:     # keep off the falls lip and the road bridge
            continue
        if try_barge(clear, M, B, "headoffalls", "HEAD OF FALLS", "hull_teal", 8890.0, cy, -90.0,
                     WZ_BAY, 90.0, 1, 1050.0, 360.0, "rw"):
            return 1
    log("inlet HEAD OF FALLS: SKIPPED (no clear east-bank spot between MIRAGE and the bridges)")
    return 0


def search_canal(clear, M, B):
    """East-pad canal: two bars hugging the south bank in the gaps the gondolas leave,
    shifted along the canal for a clear box (see the module docstring)."""
    made = 0
    for tag, name, hull_key, cx0, bs in (("lockside", "LOCKSIDE SOCIAL", "hull_navy", 28200.0, -1),
                                         ("tailwater", "TAILWATER", "hull_ox", 25200.0, -1)):
        bank_edge = CANAL_BAND[1] if bs > 0 else CANAL_BAND[0]
        cy = bank_edge - bs * (30.0 + 230.0)                  # bank edge - 30 cm gap - half beam (460)
        done = False
        for shift in sweep_offsets(2800.0, 200.0):
            cx = cx0 + shift
            if any(cx - 500.0 - 60.0 < b1 and b0 < cx + 500.0 + 60.0 for b0, b1 in CANAL_BRIDGES):
                continue                                      # hard keep-out: job 71's bridge spans
            if try_barge(clear, M, B, tag, name, hull_key, cx, cy, 0.0,
                         WZ_BAY, 78.0, bs, 1000.0, 460.0, "canal"):
                made += 1
                done = True
                break
        if not done:
            log(f"canal {name} at planned x {cx0:.0f}: SKIPPED (no clear hull box in +-2800 cm; "
                "job 71 may not have cut the canal yet)")
    return made


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    load_canal_plan()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    M = build_materials()
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    B = Batch()
    made = 0
    made += search_loop(clear, M, B)
    made += search_inlet(clear, M, B)
    made += search_canal(clear, M, B)
    B.flush()
    spawn_texts()
    spawn_lights()
    log(f"made {made} of 7 planned boat bars (4 River Walk loop, 1 inlet, 2 canal); "
        f"clearance skipped {clear.skipped} spot(s)")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_boat_bars")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pboax] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
