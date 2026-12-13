"""563. par_floating_cinema (prefix pfcx_, folder City/Paradise/FloatingCinema).

Ryan's request, word for word: "A floating cinema on the bay: a screen on a barge, small
floating pods with daybeds, a dockside snack bar, string lights".

Governing section (SWARM.md, "Utopia nights out (550-569, Dec 13): add-only"): additions
only, own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y) (on the water's surface here: the build height is the bay water surface
and a site is skipped when ground() finds dry land), skip and log where nothing is usable.
Invented names, no people, no real brands, no browns on furniture. Never Ryan's tower,
never inside another job's footprint, keep clear of every earlier paradise and hangout
job's pieces (Clearance reads every prefix at run time). Every RULES.md pass holds (bug
pass, cleanup pass, photoreal bar, cross-check by another AI family). No final pass.

What it builds (site found at run time, nothing guessed in advance: the first of SITES
whose whole field box is clear, claimed afterwards): one floating cinema in open bay
water -- a screen barge (steel pontoon hull, deck, 20 m glowing screen face in a black
frame on columns with back cladding, top truss with a lit STARLIGHT TIDE sign, LED edge
strips, speaker stacks, floodlight glow heads, cleats, fenders, mooring piles with
lines), nine floating daybed pods in two arcs facing the screen (white pontoon hulls with
rub strakes, navy daybeds with cream towels and pillows, side tables with lanterns, tie
lines between neighbours), a floating snack dock (REEL BITES counter with a steel edge,
back bar with cups and menu board, navy canopy with LED strip, stools, cooler, planters,
corner light poles, swim ladder), a projector float behind the audience (booth, projector
with glowing lens aimed at the screen), four marker piles with anchor lights at the field
corners, and eight festoon strands with warm bulbs strung high over the field. Two real
shadowless warm point lights (snack counter, screen deck); everything else reads lit from
emissive materials. All instanced: one ISM actor per part and material.

Helpers read: city_clear.py (Clearance with allow_water=True, the floating-job habit from
jobs 29/371/372; is_clear/claim for the field and every structure) and rw_keepout.py
(every site corner is kept out of the River Walk). Look follows par_party_barges.py
(pontoon hulls, rub strips, bar building, festoon strands) and par_drive_in.py (screen
face proud of a black frame, back cladding, lit sign, floodlight glow). Engine shapes
plus the project's own kit meshes; no generated meshes. New flat materials only in
/Game/City/Paradise/FloatingCinema; everything else reuses bay/kit materials verified
under unreal/Content/ on this branch.

Pass 606 (photoreal pass in place, same prefix and folder; base build by Muse Spark):
- Real kit meshes instead of engine shapes where the kit has one: festoon bulbs are
  SM_Hbcx_Bulb, planter shrubs are SM_ext_shrub on the soil, the daybed seat is a
  SM_Hbcx_Cushion, its back cushions SM_Hbcx_BackCush and its pillow
  SM_Hbcx_CushionSq (chamfered, not cubes).
- Materials: the brown "bronze" counter edge is now real stainless
  (M_Boatd_Stainless); the lantern glass is lit warm glass; the screen is brighter.
- Real thickness and detail: the barge and snack-dock decks are laid in 60 cm boards
  over a dark subdeck (caulk shadow lines, no flat slab), the barge has a stainless
  perimeter handrail and a vented AV cabinet under the screen, the pods have a
  chamfered multi-stage pontoon profile, a stern grab rail and a boot stripe, the snack
  counter has a recessed plinth, a steel reveal, a foot rail, an under-counter LED
  line and bar-height stools, the canopy has rafters and warm downlights, the mooring
  piles have reflective bands.
- Bugs fixed: the screen frame's side bars ran 390 cm below the deck and stopped
  halfway up the screen (now 225..1065, matching the top and bottom bars) and their
  LED strips with them; the screen face left a 10 cm gap under the top bar (now a
  clean 3 cm bezel reveal all round). Moves, all logged: the menu board and its text
  sat buried behind the back-bar shelf and moved above it; the festoon strand ends
  that floated 5..65 cm off the sign posts and projector roof now land on them; the
  sign LED strip no longer floats 1 cm off the panel.

Safety: the only actors ever destroyed are pfcx_* from a previous run. Nothing existing is
moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):  py "Scripts/par_floating_cinema.py"
Log: par_floating_cinema.txt next to this script. Never saves. Safe to re-run (destroys
only pfcx_* first). Units are cm, z is up. Water surface z -3750.
Model: SubQ Savant 1.4 Free (pass 606; base build by Muse Spark 1.3)
"""

import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)
import rw_keepout as RWK  # noqa: E402 -- import-safe; only defines the keep-out helper

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pfcx_"
FOLDER = "City/Paradise/FloatingCinema"
ASSETS = "/Game/City/Paradise/FloatingCinema"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
# Project kit meshes reused instead of engine shapes (all verified under unreal/Content/).
BULB = "/Game/City/Hangout/BeachClub/SM_Hbcx_Bulb"          # lathe festoon bulb, 7 cm across
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"                 # strap-leaf shrub, pivot at the soil
CUSHION = "/Game/City/Hangout/BeachClub/SM_Hbcx_Cushion"    # 180 x 84 x 22 chamfered cushion
CUSHION_SQ = "/Game/City/Hangout/BeachClub/SM_Hbcx_CushionSq"   # 60 x 60 x 20 chamfered cushion
BACKCUSH = "/Game/City/Hangout/BeachClub/SM_Hbcx_BackCush"  # 22 x 180 x 60 chamfered back cushion

WZ = -3750.0            # bay water surface (tower_city_bay.WZ)
DECK = WZ + 75.0        # screen barge / snack dock deck top, 75 cm over the water
MARGIN = 50.0           # cm clearance margin

# The bay as tower_city_bay.py lays it out: A = x >= 6500, y >= -9000; B = -2500..6500, y >= 6500.
WATER_RECTS = ((6500.0, 60000.0, -9000.0, 60000.0), (-2500.0, 6500.0, 6500.0, 60000.0))

# Keep-outs other jobs own (rect x0, x1, y0, y1, cm).
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)   # city_marina (job 29)
PORT_EXCL = (9000.0, 25000.0, 11000.0, 33000.0)    # port_entry island search (job 61) + margin

# city_ocean.py's ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0         # heading deg, half width deg, falloff, ramp start

# Candidate cinema fields (cx, cy, yaw deg), first clear one wins. Local frame: +lx points
# from the audience toward the screen barge (screen faces -lx); pods arc west of it.
SITES = (
    (14000.0, 500.0, 0.0),
    (12500.0, 1800.0, 0.0),
    (13000.0, -2500.0, 0.0),
    (11000.0, 500.0, 0.0),
)

# Whole-field box in the site frame (covers screen barge + piles, all pods, snack dock,
# projector float and marker piles).
FIELD = (-2800.0, 2500.0, -2100.0, 3300.0)

# Pod arcs round the screen centre (site-local 1500, 0): (radius, (angles deg)).
POD_ARCS = (
    (2100.0, (-30.0, -12.0, 12.0, 30.0)),
    (2900.0, (-32.0, -16.0, 0.0, 16.0, 32.0)),
)

L = []
STAT = {}
TEXT_Q = []            # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []           # (label, x, y, z, candela, radius)
WORLD = None


def log(msg):
    L.append(str(msg))
    print("[pfcx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


def on_water(x, y):
    return any(r[0] <= x <= r[1] and r[2] <= y <= r[3] for r in WATER_RECTS)


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_MESHES = {}


def mesh_asset(path):
    """The cached kit mesh at path, or None when it is missing (the caller falls back to an engine shape)."""
    if path not in _MESHES:
        _MESHES[path] = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if _MESHES[path] is None:
            log(f"  mesh {path} missing on this branch: the engine-shape fallback is used")
    return _MESHES[path]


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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "glass", "screen", "flame", "rope")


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

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """Queue a kit mesh (a path or a loaded asset). False when it is missing: the caller falls back."""
        if isinstance(sm, str):
            sm = mesh_asset(sm)
        if sm is None:
            return False
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self._add(key, sm, mat, xform(x, y, z, yaw, pitch, sx, sy, sz, roll))
        return True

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
    """A local frame: +lx forward, +ly left, z up from oz; yaw is the heading."""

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

    def mesh(self, key, sm, mat, lx, ly, lz, yaw=0.0, sx=1.0, sy=None, sz=None):
        x, y = self.w(lx, ly)
        return self.b.mesh(key, sm, mat, x, y, self.oz + lz, self.yaw + yaw, sx=sx, sy=sy, sz=sz)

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


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Pfcx_Deck", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "hull": ("/Game/Bay/M_Bay_Steel", "M_Pfcx_HullSteel", (0.16, 0.17, 0.18), 0.45, 0.85, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pfcx_White", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pfcx_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "glass_lit": (None, "M_Pfcx_GlassLit", (1.0, 0.80, 0.52), 0.15, 0.0, 2.6),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Pfcx_Bulb", (1.0, 0.78, 0.5), 0.4, 0.0, 12.0),
    "navy": ("/Game/City/StreetLife/M_Lifex_UmbNavy", "M_Pfcx_Navy", (0.03, 0.05, 0.10), 0.85, 0.0, 0.0),
    "cream": ("/Game/City/StreetLife/M_Lifex_UmbCream", "M_Pfcx_Cream", (0.80, 0.78, 0.72), 0.90, 0.0, 0.0),
    "steel": ("/Game/Bay/BoatsDetail/M_Boatd_Stainless", "M_Pfcx_Stainless", (0.62, 0.63, 0.65), 0.25, 1.0, 0.0),
    "stone": ("/Game/City/Plazas/M_PLZ_StoneDark", "M_Pfcx_Stone", (0.05, 0.05, 0.055), 0.5, 0.0, 0.0),
    "marble": ("/Game/City/Plazas/M_PLZ_White", "M_Pfcx_CounterTop", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "screen": (None, "M_Pfcx_Screen", (0.78, 0.85, 0.92), 0.50, 0.0, 1.35),
    "led": (None, "M_Pfcx_Led", (0.30, 0.65, 1.0), 0.4, 0.0, 6.0),
    "rope": (None, "M_Pfcx_Rope", (0.72, 0.72, 0.69), 0.90, 0.0, 0.0),
    "leaf": (None, "M_Pfcx_Leaf", (0.045, 0.08, 0.03), 0.6, 0.0, 0.0),
    "soil": (None, "M_Pfcx_Soil", (0.025, 0.022, 0.02), 0.95, 0.0, 0.0),
    "lens": (None, "M_Pfcx_Lens", (0.75, 0.88, 1.0), 0.15, 0.0, 8.0),
    "nav_red": (None, "M_Pfcx_NavRed", (0.90, 0.05, 0.03), 0.4, 0.0, 6.0),
    "nav_grn": (None, "M_Pfcx_NavGreen", (0.03, 0.80, 0.10), 0.4, 0.0, 6.0),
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
    refresh = ("screen",)   # this pass changed these values: rebuild them even when the asset exists
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None or key in refresh:
            if mat is not None:
                log(f"  material {key}: refreshing {name} (its values changed in this pass)")
            elif path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused from the bay kit, {made} made in {ASSETS}")
    return M


# ------------------------------------------------------------------ furniture
def bar_stool(f, M, lx, ly, z0=0.0):
    """A bar-height stool (83 cm seat, 32 cm under the 115 cm counter top): base, stem, seat."""
    g = f.sub(lx, ly, dz=z0)
    g.cyl("stool_base", M["black"], 0.0, 0.0, -1.0, 2.5, 19.0)
    g.cyl("stool_stem", M["hull"], 0.0, 0.0, 2.5, 78.0, 2.6)
    g.cyl("stool_seat", M["navy"], 0.0, 0.0, 78.0, 83.0, 21.0)


def lantern(f, M, lx, ly, z):
    """A small table lantern with warm lit glass, a dark base and cap, and a bright core."""
    g = f.sub(lx, ly)
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", M["glass_lit"], 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", M["bulb"], 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def planter_box(f, M, lx, ly, length, dz=0.0):
    """A hollow steel planter with soil and real kit shrubs (checked by the caller)."""
    hw = length / 2.0
    f.box("planter_wall", M["hull"], lx - 18.0, ly, 27.5 + dz, 4.0, length, 57.0)
    f.box("planter_wall", M["hull"], lx + 18.0, ly, 27.5 + dz, 4.0, length, 57.0)
    f.box("planter_wall", M["hull"], lx, ly - hw + 2.0, 27.5 + dz, 40.0, 4.0, 57.0)
    f.box("planter_wall", M["hull"], lx, ly + hw - 2.0, 27.5 + dz, 40.0, 4.0, 57.0)
    f.slab("planter_soil", M["soil"], lx - 16.0, lx + 16.0, ly - hw + 4.0, ly + hw - 4.0,
           42.0 + dz, 48.0 + dz)
    f.box("planter_coping", M["white"], lx - 18.0, ly, 58.0 + dz, 7.0, length + 4.0, 4.0)
    f.box("planter_coping", M["white"], lx + 18.0, ly, 58.0 + dz, 7.0, length + 4.0, 4.0)
    for i, dy in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        if not f.mesh("leaf_shrub", SHRUB, None, lx, ly + dy, 48.0 + dz,
                      yaw=(i * 120.0) % 360.0, sx=0.55, sy=0.55, sz=0.5):
            f.ell("leaf_shrub", M["leaf"], lx, ly + dy, 72.0 + dz, 22.0, 22.0, 26.0,
                  yaw=(i * 120.0) % 360.0)
    count("planters")


def strand(b, M, f, a, b_, top_a, top_b):
    """A festoon wire between site-frame points a and b (each (lx, ly)) with warm bulbs."""
    ax, ay = f.w(*a)
    bx, by = f.w(*b_)
    az, bz = f.oz + top_a, f.oz + top_b
    span = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
    sag = min(0.045 * span, 34.0)
    n = max(2, int(span / 150.0))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t,
                    az + (bz - az) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["black"], pts[j], pts[j + 1], 0.6)
        if 0 < j < n:
            x, y, z = pts[j]
            if not b.mesh("bulb", BULB, M["bulb"], x, y, z - 5.5, sx=0.8, sy=0.8, sz=0.8):
                b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 1.5, z + 0.5, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ level work
def floor_z(x, y):
    """Traced floor just below the water surface (starts under the water so the water plane is not the hit)."""
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ - 5.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


def drive_pile(b, M, x, y, z_top, tag):
    """A steel mooring pile driven into the traced seabed (or 3 m under the water when no floor)."""
    fz = floor_z(x, y)
    z0 = (fz - 50.0) if fz is not None else (WZ - 300.0)
    b.cyl("moor_pile", M["hull"], x, y, z0, z_top, 18.0)
    b.cyl("moor_band", M["white"], x, y, z_top - 40.0, z_top - 15.0, 19.0)
    b.cyl("moor_cap", M["black"], x, y, z_top, z_top + 8.0, 21.0)
    count("piles")
    return z_top


def pile_with_line(f, M, lx, ly, cx_off, cy_off, deck_z, tag):
    """A pile outside the structure with a rope to a deck bollard (local coords)."""
    wx, wy = f.w(lx, ly)
    z_top = f.oz + deck_z + 80.0
    drive_pile(f.b, M, wx, wy, z_top, tag)
    ex, ey = f.w(lx + cx_off, ly + cy_off)
    f.b.cyl("moor_bollard", M["hull"], ex, ey, f.oz + deck_z, f.oz + deck_z + 26.0, 7.0)
    f.b.cyl("moor_bollard_cap", M["black"], ex, ey, f.oz + deck_z + 26.0, f.oz + deck_z + 30.0, 8.5)
    world_rod(f.b, "rope", M["rope"], (wx, wy, z_top - 10.0), (ex, ey, f.oz + deck_z + 28.0), 4.0)


# ------------------------------------------------------------------ the screen barge
# Site frame: screen barge centre (1500, 0); the screen face looks toward -lx (the pods).
def build_screen_barge(b, M, clear, f, tag):
    """The 20 m screen on a steel pontoon barge: hull, deck, screen, sign, speakers, piles."""
    sb = f.sub(1500.0, 0.0)
    x0, x1, y0, y1 = f.aabb(650.0, 2350.0, -1500.0, 1500.0)
    what = "screen barge"
    if not clear.is_clear(x0, x1, y0, y1, WZ - 260.0, WZ + 1400.0, margin=MARGIN, what=what):
        return False

    # hull: dark steel pontoon box with a rub strake, pale deck, LED toe strips, boot stripe
    sb.slab("hull", M["hull"], -600.0, 600.0, -1250.0, 1250.0, -150.0, 60.0)
    sb.slab("hull_strake", M["black"], -608.0, 608.0, -1258.0, -1250.0, 20.0, 40.0)
    sb.slab("hull_strake", M["black"], -608.0, 608.0, 1250.0, 1258.0, 20.0, 40.0)
    # deck in 60 cm boards over a dark subdeck: real caulk shadow lines, not one flat slab
    sb.slab("deck_base", M["black"], -600.0, 600.0, -1250.0, 1250.0, 59.0, 73.6)
    for k in range(41):
        by0 = -1250.0 + k * (2500.0 / 41)
        sb.slab("deck_plank", M["deck"], -600.0, 600.0, by0, by0 + (2500.0 / 41) - 0.8, 73.0, 75.0)
    sb.slab("deck_edge", M["led"], -600.0, 600.0, -1254.0, -1250.0, 71.0, 74.0)
    sb.slab("deck_edge", M["led"], -600.0, 600.0, 1250.0, 1254.0, 71.0, 74.0)
    for sy in (-1250.0, 1250.0):
        sb.box("hull_boot", M["white"], 0.0, sy + math.copysign(0.5, sy), 5.0, 1200.0, 2.0, 10.0)
    # stainless perimeter handrail round the working deck (open at the screen end)
    for px in range(-540, 541, 180):
        for py in (-1240.0, 1240.0):
            sb.cyl("rail_post", M["steel"], px, py, 75.0, 168.0, 2.0)
    for py in range(-1060, 1061, 180):
        sb.cyl("rail_post", M["steel"], -590.0, py, 75.0, 168.0, 2.0)
    for hz in (120.0, 165.0):
        for sy in (-1240.0, 1240.0):
            sb.box("rail_bar", M["steel"], -20.0, sy, hz, 1160.0, 4.0, 3.0)
        sb.box("rail_bar", M["steel"], -590.0, 0.0, hz, 4.0, 2480.0, 3.0)
    # lit portholes along both hull sides (warm dots at the waterline at night)
    for px in range(-500, 501, 250):
        for sy in (-1251.0, 1251.0):
            sb.box("porthole_rim", M["black"], px, sy, -40.0, 18.0, 2.0, 18.0)
            sb.box("porthole", M["bulb"], px, sy * 1.002, -40.0, 13.0, 2.0, 13.0)

    # screen columns and back cladding (the face stands west of them, toward the pods)
    for py in (-1000.0, -500.0, 0.0, 500.0, 1000.0):
        sb.box("scr_col", M["hull"], 550.0, py, 632.5, 40.0, 40.0, 1125.0)
    sb.box("scr_back", M["black"], 570.0, 0.0, 595.0, 10.0, 2500.0, 880.0)
    for py in (-750.0, -250.0, 250.0, 750.0):
        sb.box("scr_rib", M["hull"], 563.0, py, 595.0, 24.0, 8.0, 880.0)
    sb.box("scr_beam_top", M["hull"], 550.0, 0.0, 1210.0, 60.0, 2600.0, 40.0)
    # the glowing face, 20 x 8 m, its foot 1.5 m over the deck, proud of the columns; a
    # 3 cm black bezel reveal all round (it used to leave a 10 cm gap under the top bar)
    sb.box("screen_face", M["screen"], 530.0, 0.0, 630.0, 8.0, 1994.0, 804.0)
    # black frame round the face, the face proud of the frame backs
    sb.box("scr_frame_top", M["black"], 534.0, 0.0, 1065.0, 12.0, 2060.0, 60.0)
    sb.box("scr_frame_bot", M["black"], 534.0, 0.0, 195.0, 12.0, 2060.0, 60.0)
    for sy in (-1.0, 1.0):
        # the side bars run from the bottom bar to the top bar (they used to hang 390 cm
        # below the deck and stop halfway up)
        sb.box("scr_frame_side", M["black"], 534.0, sy * 1030.0, 630.0, 12.0, 60.0, 870.0)
    # cool LED edge strips on the frame front, facing the pods, a continuous outline
    sb.box("screen_led_top", M["led"], 526.0, 0.0, 1065.0, 2.0, 2040.0, 3.0)
    sb.box("screen_led_bot", M["led"], 526.0, 0.0, 195.0, 2.0, 2040.0, 3.0)
    for sy in (-1.0, 1.0):
        sb.box("screen_led_side", M["led"], 526.0, sy * 1030.0, 630.0, 2.0, 3.0, 870.0)
    # stub legs grounding the bottom frame to the deck
    for py in (-800.0, 0.0, 800.0):
        sb.box("scr_leg", M["hull"], 534.0, py, 120.0, 24.0, 24.0, 90.0)
    # AV rack under the screen: a dark vented cabinet with steel vent slots
    sb.box("av_rack", M["black"], 430.0, 0.0, 135.0, 60.0, 700.0, 120.0)
    for py in range(-300, 301, 75):
        sb.box("av_vent", M["steel"], 399.0, py, 135.0, 2.0, 45.0, 6.0)

    # top truss with the lit invented-name sign facing the pods (-lx)
    for sy in (-700.0, 700.0):
        sb.box("sign_post", M["hull"], 550.0, sy, 1250.0, 8.0, 8.0, 130.0)
    sb.box("sign_panel", M["black"], 552.0, 0.0, 1315.0, 10.0, 1500.0, 120.0)
    sb.box("sign_led", M["led"], 546.0, 0.0, 1258.0, 2.0, 1480.0, 3.0)
    sb.text(f"{tag}_screen", "STARLIGHT TIDE", 544.0, 0.0, 1315.0, 180.0, 55.0, WHITE_TEXT)
    count("signs")
    # white anchor lights on the sign posts, red/green at the outer (east) corners
    for sy in (-700.0, 700.0):
        sb.ell("bulb_anchor", M["bulb"], 550.0, sy, 1378.0, 7.0, 7.0, 7.0)
    sb.box("navlite_red", M["nav_red"], 590.0, 1240.0, 90.0, 8.0, 8.0, 10.0)
    sb.box("navlite_grn", M["nav_grn"], 590.0, -1240.0, 90.0, 8.0, 8.0, 10.0)

    # speaker stacks flanking the screen: dark boxes with steel grille lines
    for sy in (-1175.0, 1175.0):
        for zc in (119.5, 209.0, 298.5):
            sb.box("speaker_box", M["black"], 450.0, sy, zc, 90.0, 70.0, 89.0)
            sb.box("speaker_grille", M["hull"], 404.0, sy, zc, 2.0, 60.0, 69.0)
        sb.box("speaker_base", M["hull"], 450.0, sy, 81.0, 110.0, 90.0, 12.0)

    # floodlight glow: emissive heads on short posts in front, aimed at the face
    for py in (-600.0, 0.0, 600.0):
        sb.box("flood_post", M["black"], -100.0, py, 105.0, 12.0, 12.0, 120.0)
        sb.box("flood_head", M["lens"], -100.0, py, 150.0, 60.0, 24.0, 30.0, pitch=-30.0)

    # deck dressing kept clear of the screen sightlines: cleats, fenders, corner planters
    for px, py in ((-550.0, 1180.0), (550.0, 1180.0), (-550.0, -1180.0), (550.0, -1180.0)):
        sb.box("cleat", M["hull"], px, py, 77.0, 30.0, 10.0, 8.0)
    for py in (-1258.0, 1258.0):
        for px in (-400.0, 0.0, 400.0):
            sb.box("fender", M["white"], px, py, 15.0, 60.0, 18.0, 50.0)
    planter_box(sb, M, -450.0, 1050.0, 220.0, 75.0)
    planter_box(sb, M, -450.0, -1050.0, 220.0, 75.0)

    # mooring: four steel piles outside the corners, lines to deck bollards
    for px, py in ((-750.0, -1400.0), (-750.0, 1400.0), (750.0, -1400.0), (750.0, 1400.0)):
        pile_with_line(sb, M, px, py, 150.0 if px < 0 else -150.0,
                       150.0 if py < 0 else -150.0, 75.0, f"{tag} screen")

    wx, wy = f.w(1500.0, 0.0)
    LIGHT_Q.append((f"deck_{tag}", wx, wy, WZ + 350.0, 900.0, 2200.0))
    clear.claim(x0, x1, y0, y1, WZ - 260.0, WZ + 1400.0)
    count("screen_barges")
    log(f"screen barge {tag}: built, deck top {DECK:.0f}; moved: sign LED strip 1 cm back onto the sign panel")
    return True


# ------------------------------------------------------------------ the pods
def build_pod(b, M, clear, f, lx, ly, tag):
    """One floating daybed pod facing the screen (+lx): pontoon hull, daybed, table, lantern."""
    pf = f.sub(lx, ly)
    x0, x1, y0, y1 = f.aabb(lx - 280.0, lx + 280.0, ly - 280.0, ly + 280.0)
    what = f"pod {tag} at ({lx:.0f},{ly:.0f})"
    if not clear.is_clear(x0, x1, y0, y1, WZ - 100.0, WZ + 260.0, margin=MARGIN, what=what):
        return None

    # chamfered pontoon: dark lower hull, white freeboard, black rub strake, a deck ledge
    pf.cyl("pod_hull_low", M["hull"], 0.0, 0.0, -25.0, 9.0, 244.0)
    pf.cyl("pod_hull", M["white"], 0.0, 0.0, 8.0, 40.0, 260.0)
    pf.cyl("pod_rub", M["black"], 0.0, 0.0, 27.0, 36.0, 266.0)
    pf.cyl("pod_ledge", M["white"], 0.0, 0.0, 36.0, 45.0, 258.0)
    pf.cyl("pod_deck", M["deck"], 0.0, 0.0, 44.0, 51.5, 250.0)
    pf.cyl("hull_boot", M["navy"], 0.0, 0.0, 4.0, 12.0, 262.0)

    # daybed facing the screen: base, a real chamfered seat cushion, upright back, pillow, towel
    pf.box("daybed_base", M["white"], 0.0, 0.0, 68.5, 190.0, 90.0, 35.0)
    if not pf.mesh("daybed_cushion", CUSHION, M["navy"], 0.0, 0.0, 92.5, sz=0.6):
        pf.box("daybed_cushion", M["navy"], 0.0, 0.0, 93.0, 184.0, 86.0, 14.0)
    pf.box("daybed_back_frame", M["white"], -80.0, 0.0, 130.0, 30.0, 90.0, 90.0)
    if not all(pf.mesh("daybed_back", BACKCUSH, M["navy"], -62.0, 0.0, zc,
                       sx=0.35, sy=0.45, sz=0.6) for zc in (112.0, 148.5)):
        pf.box("daybed_back", M["navy"], -62.0, 0.0, 130.0, 8.0, 84.0, 80.0)
    if not pf.mesh("daybed_pillow", CUSHION_SQ, M["cream"], -55.0, 0.0, 152.0,
                   sx=0.7, sy=0.7, sz=0.6):
        pf.box("daybed_pillow", M["cream"], -54.0, 0.0, 150.0, 10.0, 60.0, 18.0)
    pf.box("daybed_towel", M["cream"], 30.0, 0.0, 99.6, 90.0, 60.0, 3.0)

    # side table with a lantern (kept low and to the side, clear of the screen view)
    pf.cyl("table_stem", M["hull"], 0.0, 100.0, 51.0, 105.0, 3.0)
    pf.cyl("table_top", M["marble"], 0.0, 100.0, 105.0, 109.0, 28.0)
    lantern(pf, M, 0.0, 100.0, 109.0)
    # popcorn box and cups on the table, clear of the lantern
    pf.box("popcorn", M["cream"], 14.0, 90.0, 117.0, 14.0, 14.0, 16.0)
    pf.cyl("cup", M["white"], -12.0, 108.0, 109.0, 119.0, 4.0)

    # stern bollard light (emissive only, no glare toward the screen)
    pf.cyl("pod_bollard", M["hull"], -180.0, -150.0, 51.0, 111.0, 5.0)
    pf.ell("bulb_bollard", M["bulb"], -180.0, -150.0, 115.0, 5.0, 5.0, 6.0)
    # stern grab rail so people can step aboard at the back
    for py in (-120.0, 120.0):
        pf.cyl("pod_rail_post", M["steel"], -190.0, py, 51.0, 130.0, 1.8)
    pf.box("pod_rail", M["steel"], -190.0, 0.0, 130.0, 3.0, 244.0, 3.0)
    # bow cleat for the tie lines to the neighbouring pods
    pf.box("cleat", M["hull"], 200.0, 0.0, 53.0, 30.0, 10.0, 8.0)

    clear.claim(x0, x1, y0, y1, WZ - 100.0, WZ + 260.0)
    count("pods")
    return (lx, ly)


# ------------------------------------------------------------------ the snack dock
def build_snack_dock(b, M, clear, f, tag):
    """The dockside snack bar: floating dock, REEL BITES counter, canopy, stools, poles, ladder."""
    sd = f.sub(300.0, 2700.0)
    x0, x1, y0, y1 = f.aabb(-650.0, 1250.0, 2200.0, 3200.0)
    what = "snack dock"
    if not clear.is_clear(x0, x1, y0, y1, WZ - 200.0, WZ + 700.0, margin=MARGIN, what=what):
        return False

    # pontoon hull and a deck in 60 cm boards over a dark subdeck (caulk shadow lines)
    sd.slab("dock_hull", M["hull"], -750.0, 750.0, -350.0, 350.0, -120.0, 60.0)
    sd.slab("dock_deck_base", M["black"], -750.0, 750.0, -350.0, 350.0, 59.0, 73.6)
    for k in range(12):
        by0 = -350.0 + k * (700.0 / 12)
        sd.slab("dock_deck", M["deck"], -750.0, 750.0, by0, by0 + (700.0 / 12) - 0.8, 73.0, 75.0)
    sd.slab("dock_edge", M["led"], -750.0, 750.0, -354.0, -350.0, 71.0, 74.0)
    for px in (-500.0, 0.0, 500.0):
        sd.box("fender", M["white"], px, -358.0, 15.0, 60.0, 18.0, 50.0)

    # counter: recessed plinth, stone body with a steel reveal, marble top, foot rail, LED
    sd.box("counter_plinth", M["black"], 0.0, 67.0, 82.25, 760.0, 45.0, 16.5)
    sd.box("snack_counter", M["stone"], 0.0, 67.0, 136.0, 800.0, 55.0, 92.0)
    sd.box("snack_top", M["marble"], 0.0, 67.0, 186.0, 840.0, 71.0, 8.0)
    sd.box("counter_reveal", M["steel"], 0.0, 38.8, 136.0, 780.0, 1.6, 88.0)
    sd.box("counter_led", M["led"], 0.0, 38.5, 88.0, 760.0, 2.0, 2.0)
    sd.rod("foot_rail", M["steel"], (-380.0, 18.0, 120.0), (380.0, 18.0, 120.0), 4.0)
    for bx in (-300.0, 0.0, 300.0):
        sd.box("foot_rail_arm", M["steel"], bx, 29.0, 120.0, 3.0, 22.0, 3.0)
    sd.box("snack_backcab", M["stone"], 0.0, 300.0, 125.0, 700.0, 40.0, 100.0)
    sd.box("snack_backtop", M["marble"], 0.0, 300.0, 176.5, 720.0, 50.0, 3.0)
    sd.slab("snack_shelf", M["stone"], -350.0, 350.0, 290.0, 310.0, 240.0, 243.0)
    for bx in (-300.0, -100.0, 100.0, 300.0):
        sd.box("snack_bracket", M["stone"], bx, 300.0, 207.5, 8.0, 8.0, 65.0)
    for i, cx in enumerate(range(-320, 321, 64)):
        sd.cyl("cup", M["white"], cx, 300.0, 243.0, 253.0, 4.0)
        if i % 3 == 0:
            sd.box("popcorn", M["cream"], cx + 32.0, 300.0, 251.0, 14.0, 14.0, 16.0)
    # menu board above the shelf (it used to sit buried behind it), hung from the canopy
    sd.box("menu_panel", M["black"], 0.0, 331.0, 300.0, 600.0, 6.0, 140.0)
    sd.text(f"{tag}_menu", "POPCORN  SODA  CANDY  ICE", 0.0, 327.0, 300.0, 270.0, 14.0, WHITE_TEXT)
    for mx in (-280.0, 280.0):
        sd.box("menu_hanger", M["steel"], mx, 331.0, 395.0, 3.0, 3.0, 50.0)

    # canopy: four posts, rafters, navy roof slab, downlights, fascia with the lit name
    for px in (-470.0, 470.0):
        for py in (30.0, 340.0):
            sd.box("canopy_post", M["white"], px, py, 249.5, 8.0, 8.0, 349.0)
    for py in range(20, 351, 55):
        sd.box("canopy_rafter", M["white"], 0.0, py, 418.0, 1010.0, 6.0, 6.0)
    sd.box("canopy_roof", M["navy"], 0.0, 185.0, 426.0, 1040.0, 370.0, 12.0)
    for px in (-350.0, 0.0, 350.0):
        for py in (90.0, 240.0):
            sd.cyl("canopy_downlight", M["bulb"], px, py, 412.0, 414.5, 5.0)
    sd.box("canopy_fascia", M["white"], 0.0, 5.0, 402.0, 1040.0, 8.0, 44.0)
    sd.box("canopy_led", M["led"], 0.0, 0.5, 383.0, 1020.0, 2.0, 2.0)
    sd.text(f"{tag}_snack", "REEL BITES", 0.0, 0.0, 402.0, 270.0, 30.0, WHITE_TEXT)
    count("signs")

    # four stools in front of the counter
    for px in (-300.0, -100.0, 100.0, 300.0):
        bar_stool(sd, M, px, -60.0, 75.0)

    # cooler, crates, planters at the ends
    sd.box("cooler", M["white"], 560.0, 220.0, 115.0, 120.0, 70.0, 80.0)
    sd.box("cooler_lid", M["navy"], 560.0, 220.0, 158.0, 124.0, 74.0, 6.0)
    for dx in (-600.0, -520.0):
        sd.box("crate", M["cream"], dx, 220.0, 95.0, 60.0, 60.0, 40.0)
    planter_box(sd, M, -650.0, 0.0, 200.0, 75.0)
    planter_box(sd, M, 650.0, 0.0, 200.0, 75.0)

    # four corner light poles with warm bulbs; one real light over the counter
    for px in (-700.0, 700.0):
        for py in (-300.0, 300.0):
            sd.cyl("dock_pole", M["black"], px, py, 75.0, 590.0, 2.5)
            sd.cyl("pole_fixture", M["black"], px, py, 590.0, 598.0, 7.0)
            sd.ell("bulb_pole", M["bulb"], px, py, 601.0, 5.0, 5.0, 5.0)
    wx, wy = sd.w(0.0, 180.0)
    LIGHT_Q.append((f"snack_{tag}", wx, wy, WZ + 380.0, 700.0, 1200.0))

    # swim ladder on the pod side, cleats, mooring piles with lines
    for lx in (-30.0, 30.0):
        sd.rod("ladder_rail", M["hull"], (lx, -350.0, 75.0), (lx, -350.0, -80.0), 3.0)
    for z in (50.0, 20.0, -10.0, -40.0):
        sd.rod("ladder_rung", M["hull"], (-30.0, -350.0, z), (30.0, -350.0, z), 2.0)
    for px, py in ((-700.0, 300.0), (700.0, 300.0), (-700.0, -300.0), (700.0, -300.0)):
        sd.box("cleat", M["hull"], px, py, 77.0, 30.0, 10.0, 8.0)
    for px, py in ((-850.0, -450.0), (-850.0, 450.0), (850.0, -450.0), (850.0, 450.0)):
        pile_with_line(sd, M, px, py, 150.0 if px < 0 else -150.0,
                       150.0 if py < 0 else -150.0, 75.0, f"{tag} snack")

    clear.claim(x0, x1, y0, y1, WZ - 200.0, WZ + 700.0)
    count("snack_docks")
    log(f"snack dock {tag}: built, deck top {DECK:.0f}; moved: menu board from behind the shelf"
        f" to above it (ly 321 -> 331, z 279 -> 300), the pendant light from WZ+450 (above the"
        f" canopy roof) to WZ+380 under it")
    return True


# ------------------------------------------------------------------ the projector float
def build_projector(b, M, clear, f, tag):
    """The projector float behind the audience: pontoon, booth, projector with glowing lens."""
    pj = f.sub(-2300.0, 0.0)
    x0, x1, y0, y1 = f.aabb(-2680.0, -1920.0, -330.0, 330.0)
    what = "projector float"
    if not clear.is_clear(x0, x1, y0, y1, WZ - 200.0, WZ + 500.0, margin=MARGIN, what=what):
        return False

    pj.slab("proj_hull", M["hull"], -250.0, 250.0, -200.0, 200.0, -100.0, 45.0)
    pj.slab("proj_deck", M["deck"], -250.0, 250.0, -200.0, 200.0, 45.0, 60.0)
    # booth: back panel, four posts, navy roof, projector on a stand, lens toward +lx
    pj.box("proj_back", M["black"], -180.0, 0.0, 220.0, 10.0, 360.0, 320.0)
    for px in (-150.0, 150.0):
        for py in (-150.0, 150.0):
            pj.box("proj_post", M["white"], px, py, 220.0, 8.0, 8.0, 320.0)
    pj.box("proj_roof", M["navy"], 0.0, 0.0, 386.0, 400.0, 380.0, 12.0)
    pj.box("proj_stand", M["black"], 0.0, -50.0, 130.0, 100.0, 80.0, 140.0)
    pj.box("projector", M["black"], 0.0, -50.0, 235.0, 130.0, 70.0, 70.0)
    pj.box("proj_lens", M["lens"], 69.0, -50.0, 235.0, 8.0, 30.0, 30.0)
    # operator desk with a lit glass monitor and a cable coil
    pj.box("proj_desk", M["stone"], 0.0, 60.0, 141.0, 110.0, 70.0, 6.0)
    pj.box("proj_monitor", M["black"], 0.0, 60.0, 162.0, 44.0, 8.0, 36.0)
    pj.box("proj_glass", M["glass_lit"], 0.0, 55.8, 162.0, 36.0, 1.2, 26.0)
    pj.cyl("cable_coil", M["black"], -100.0, 80.0, 59.5, 66.0, 22.0)
    pj.ell("bulb_booth", M["bulb"], -100.0, 0.0, 374.0, 6.0, 6.0, 6.0)
    for px, py in ((-230.0, 180.0), (230.0, 180.0), (-230.0, -180.0), (230.0, -180.0)):
        pj.box("cleat", M["hull"], px, py, 62.0, 30.0, 10.0, 8.0)
    for px, py in ((-330.0, -260.0), (-330.0, 260.0)):
        pile_with_line(pj, M, px, py, 80.0 if px < 0 else -80.0,
                       60.0 if py < 0 else -60.0, 60.0, f"{tag} proj")

    clear.claim(x0, x1, y0, y1, WZ - 200.0, WZ + 500.0)
    count("projectors")
    log(f"projector float {tag}: built, lens aimed at the screen")
    return True


def build_marker(b, M, clear, f, lx, ly, tag):
    """A field-corner marker pile with a white anchor light (no lines: it marks the field)."""
    x, y = f.w(lx, ly)
    what = f"marker pile {tag}"
    if not clear.is_clear(x - 80.0, x + 80.0, y - 80.0, y + 80.0, WZ - 260.0, WZ + 200.0,
                           margin=MARGIN, what=what):
        return False
    z_top = drive_pile(b, M, x, y, WZ + 155.0, tag)
    b.ell("bulb_anchor", M["bulb"], x, y, z_top + 14.0, 8.0, 8.0, 8.0)
    clear.claim(x - 80.0, x + 80.0, y - 80.0, y + 80.0, WZ - 260.0, WZ + 200.0)
    count("markers")
    return True


# ------------------------------------------------------------------ siting and run
def try_site(b, M, clear, cx, cy, yaw):
    """Try one candidate field. Returns the pod cleat points when the whole cinema was built."""
    f = Frame(b, cx, cy, WZ, yaw)
    x0, x1, y0, y1 = f.aabb(*FIELD)
    what = f"cinema field at ({cx:.0f},{cy:.0f})"
    for px, py in ((cx, cy), (x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        if not on_water(px, py):
            log(f"skip {what}: reaches out of the bay water at ({px:.0f},{py:.0f})")
            return None
        if RWK.rw_keepout(px, py):
            log(f"skip {what}: inside the River Walk keep-out at ({px:.0f},{py:.0f})")
            return None
    if in_shipping_lane(cx, cy):
        log(f"skip {what}: inside a shipping lane")
        return None
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        log(f"skip {what}: overlaps the marina berths (job 29)")
        return None
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        log(f"skip {what}: overlaps the port island search (job 61)")
        return None
    gz = clear.ground(cx, cy)
    if gz is not None and gz > WZ + 30.0:
        log(f"skip {what}: dry ground at z {gz:.0f} (water {WZ:.0f})")
        return None
    fz = floor_z(cx, cy)
    if fz is not None and fz > WZ - 190.0:
        log(f"skip {what}: water too shallow (floor {fz:.0f}, water {WZ:.0f})")
        return None
    if not clear.is_clear(x0, x1, y0, y1, WZ - 260.0, WZ + 1400.0, margin=MARGIN, what=what):
        return None

    # Check every pod box before building anything: a site with no clear pod is abandoned
    # cleanly here, never after the screen barge is already standing.
    pod_arcs = []
    for r, angles in POD_ARCS:
        arc = []
        for a in angles:
            lx = 1500.0 - r * math.cos(math.radians(a))
            ly = r * math.sin(math.radians(a))
            px0, px1, py0, py1 = f.aabb(lx - 280.0, lx + 280.0, ly - 280.0, ly + 280.0)
            if clear.is_clear(px0, px1, py0, py1, WZ - 100.0, WZ + 260.0, margin=MARGIN,
                               what=f"pod at ({lx:.0f},{ly:.0f})"):
                arc.append((lx, ly))
            else:
                arc.append(None)
        pod_arcs.append(arc)
    if not any(s for arc in pod_arcs for s in arc):
        log(f"skip {what}: no pod clear, cinema needs its audience")
        return None

    pods = []
    arcs_built = []
    if not build_screen_barge(b, M, clear, f, "screen"):
        log(f"skip {what}: screen barge blocked after the field check")
        return None
    for arc_spots in pod_arcs:
        arc = []
        for spot in arc_spots:
            if spot is None:
                arc.append(None)
                continue
            lx, ly = spot
            got = build_pod(b, M, clear, f, lx, ly, f"pod{len(pods)}")
            if got is None:
                log(f"pod at ({lx:.0f},{ly:.0f}): skipped, blocked")
                arc.append(None)
            else:
                pods.append(got)
                arc.append(got)
        arcs_built.append(arc)
    if not pods:
        log(f"skip {what}: no pod clear, cinema needs its audience")
        return None
    if not build_snack_dock(b, M, clear, f, "snack"):
        log(f"note {what}: snack dock blocked after the field check, cinema without snacks")
    if not build_projector(b, M, clear, f, "proj"):
        log(f"note {what}: projector float blocked after the field check")
    for i, (mlx, mly) in enumerate(((2400.0, 1900.0), (2400.0, -1900.0),
                                    (-2700.0, 1900.0), (-2700.0, -1900.0))):
        build_marker(b, M, clear, f, mlx, mly, f"marker{i}")

    # tie lines between neighbouring pods (bow cleat to bow cleat, at deck level)
    for arc in arcs_built:
        for p, q in zip(arc, arc[1:]):
            if p is None or q is None:
                continue
            # cleat world points: pod-local (200, 0) at deck height
            ax, ay = f.w(p[0] + 200.0, p[1])
            bx, by = f.w(q[0] + 200.0, q[1])
            world_rod(b, "rope", M["rope"], (ax, ay, WZ + 56.0), (bx, by, WZ + 56.0), 2.5)
            count("tie_lines")

    # festoon strands high over the field: edges, screen top, snack poles, projector roof.
    # Ends land on real anchors (sign panel top 1372..1376, projector roof 392): they used
    # to float 5..65 cm off them.
    strand(b, M, f, (-2700.0, 1900.0), (2400.0, 1900.0), 155.0, 155.0)
    strand(b, M, f, (-2700.0, -1900.0), (2400.0, -1900.0), 155.0, 155.0)
    strand(b, M, f, (-2700.0, 1900.0), (-400.0, 2400.0), 155.0, 595.0)
    strand(b, M, f, (2400.0, -1900.0), (2052.0, -745.0), 155.0, 1372.0)
    strand(b, M, f, (2052.0, 745.0), (1000.0, 2400.0), 1372.0, 595.0)
    strand(b, M, f, (-2300.0, 0.0), (-2700.0, 1900.0), 392.0, 155.0)
    strand(b, M, f, (-2300.0, 0.0), (-2700.0, -1900.0), 392.0, 155.0)
    strand(b, M, f, (2052.0, 0.0), (-2300.0, 0.0), 1376.0, 392.0)
    count("string_strands", 8)
    log("moved: two festoon ends from the mid-air (2050,+-760) 1380 to the sign panel top corners"
        " (2052,+-745) 1372; one from 1380 to the sign panel top 1376; two from 400 to the"
        " projector roof 392")

    clear.claim(x0, x1, y0, y1, WZ - 260.0, WZ + 1400.0)
    log(f"{what}: built with {len(pods)} pods")
    return pods


def clear_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def run():
    global WORLD
    WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    log(f"par_floating_cinema: start (prefix {P}, folder {FOLDER})")
    M = build_materials()
    n_old = clear_old()
    log(f"destroyed {n_old} {P}* actors from an earlier run (nothing else is ever destroyed)")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    pods = None
    for cx, cy, yaw in SITES:
        pods = try_site(b, M, clear, cx, cy, yaw)
        if pods:
            log(f"site chosen: ({cx:.0f},{cy:.0f}) yaw {yaw}")
            break
        log(f"site ({cx:.0f},{cy:.0f}) rejected, trying the next")
    if not pods:
        log("no clear site for the floating cinema: built nothing")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"skipped spots: {clear.skipped}")
    for key in sorted(STAT):
        log(f"count {key}: {STAT[key]}")
    log("nothing hidden, no existing actor moved or removed; only pfcx_* actors from the previous run destroyed")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_floating_cinema")

try:
    run()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pfcx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
