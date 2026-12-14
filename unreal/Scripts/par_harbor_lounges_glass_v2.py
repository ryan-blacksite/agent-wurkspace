"""1078. par_harbor_lounges_glass_v2 (label prefix phlg2x_, folder City/Paradise/HarborGlassLounges2).

Ryan's request, word for word (SWARM.md job table row 1078): "Glass harbor lounges on
pontoons (requeued): floating glass rooms with sofas and a bar, linked by gangways".

What it builds (additions only, ONE floating complex, the first candidate spot that
passes every check at run time): three pontoon pavilions in a north-south chain on
open bay water -- a south sofa lounge, a middle bar lounge and a north sofa lounge --
each a twin-float pontoon (deck 90 cm over the water) carrying a glass room with
steel mullions, corner posts, a sliding door onto an east terrace with a glass rail,
a white roof slab with fascia, skylights and a lit invented-name sign. Inside: a
pale floor and rug, a three-seat sofa and armchairs facing the glass, coffee and
side tables with books and lanterns; the south lounge gathers round a fire table,
the north lounge has a drinks credenza, and the middle lounge has the bar (granite
counter with marble top, foot rail, LED line and reveals, a back bar with two lit
shelves and bottles, four stools, pendants). The pavilions are linked by two
railed gangways on support floats. Round the decks: festoon corner poles with
sagging bulb strands, planters, bollards, fenders, mooring dolphin piles with
ropes to the deck bollards, and two tender boats on the west (shore) side reached
by gang planks. Warm shadowless point lights, one per glass room.

Where (found at run time, nothing guessed): candidates in open bay water east of
the harbour shore, tried in order -- (17500, -2000, yaw -6), (21000, 10200, yaw 5),
(17500, -6000, yaw 10) -- all clear of the marina berths, the port island search,
the ship channel lane and the River Walk keep-out, and each checked whole with
city_clear.Clearance (allow_water=True, this job floats) and claimed before
anything is placed. A blocked candidate is skipped and logged; if no candidate
is clear, nothing is built and the log says so.

Safety (RULES.md): the only actors ever destroyed are phlg2x_* from a previous run
of this script, and that happens only after every material has loaded, so a
missing asset stops the run with the old build intact. Nothing existing is moved,
hidden, re-materialled or deleted. New materials are made only in this job's own
folder (/Game/City/Paradise/HarborGlassLounges2); reused bay-kit materials are
loaded read-only. Everything is instanced (one ISM actor per part and material),
plus a few TextRender signs and point lights. No people, no real brands, no browns
on furniture, no save calls. Structure copied from par_party_barges.py (job 372,
floating decks) and par_harbor_swim_baths.py (job 790, candidate/clearance habits).

Run in the live editor (PC session only):
    py "Scripts/par_harbor_lounges_glass_v2.py"
Log: par_harbor_lounges_glass_v2.txt next to this script. Never saves. Safe to
re-run (destroys only phlg2x_* first). Units are cm, z is up. Bay water z -3750.
Model: Muse Ember 1.1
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

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "phlg2x_"
FOLDER = "City/Paradise/HarborGlassLounges2"
ASSETS = "/Game/City/Paradise/HarborGlassLounges2"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

WZ = -3750.0            # bay water surface (tower_city_bay.WZ)
DECK = WZ + 90.0        # pontoon deck top, 90 cm over the water
MARGIN = 50.0

# city_ocean.py ship channel (cited, not imported: that script builds on import).
HC, HW, HF, R0 = 40.0, 12.0, 10.0, 40000.0
WATER_A = (6500.0, 60000.0, -9000.0, 60000.0)          # bay water A (tower_city_bay)
MARINA_EXCL = (6500.0, 17600.0, 5600.0, 12100.0)       # city_marina (job 29)
PORT_EXCL = (12000.0, 22000.0, 14000.0, 30000.0)       # port_entry island search (job 61)

# Pavilion layout in the complex frame: lx east (out to the bay), ly north.
# Three 15.0 m x 11.0 m pontoons centred at ly -1900 / 0 / +1900, so the gangway
# gaps between deck edges are 8.0 m each.
PV_LX, PV_LY = 1500.0, 1100.0
PV_CENTRES = (-1900.0, 0.0, 1900.0)
# Checked footprint in local coords (tenders west, mooring piles out).
FP_LX0, FP_LX1, FP_LY0, FP_LY1 = -1580.0, 1010.0, -2780.0, 2780.0

CANDIDATES = (
    (17500.0, -2000.0, -6.0),
    (21000.0, 10200.0, 5.0),
    (17500.0, -6000.0, 10.0),
)

LOG_LINES = []
COUNT = {}
M = {}


def log(msg):
    LOG_LINES.append(str(msg))
    print("[phlg2x] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive).
# Existing paths were verified under unreal/Content/ on this branch; anything
# missing is made in this job's own folder, never edited in place.
MAT_SPEC = {
    "deck": ("/Game/Bay/MI_Bay_PaveLight", "M_Phlg2_DeckPave", (0.60, 0.61, 0.62), 0.60, 0.0, 0.0),
    "hull": ("/Game/Bay/M_Bay_Steel", "M_Phlg2_HullSteel", (0.16, 0.17, 0.18), 0.45, 0.85, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Phlg2_Steel", (0.45, 0.46, 0.48), 0.35, 0.90, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Phlg2_BoatWhite", (0.84, 0.85, 0.86), 0.35, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Phlg2_Glass", (0.10, 0.16, 0.20), 0.06, 0.20, 0.0),
    "glass_pale": ("/Game/City/Storefronts/M_SF_Glass", "M_Phlg2_GlassPale", (0.45, 0.58, 0.62), 0.08, 0.10, 0.0),
    "glass_teal": ("/Game/Bay/MI_Bay_GlassTeal", "M_Phlg2_GlassTeal", (0.10, 0.35, 0.38), 0.10, 0.10, 0.0),
    "darkmetal": ("/Game/City/Furniture/M_Furn_DarkMetal", "M_Phlg2_DarkMetal", (0.12, 0.13, 0.14), 0.45, 0.80, 0.0),
    "brass": ("/Game/City/Storefronts/M_SF_BrassGold", "M_Phlg2_Brass", (0.62, 0.45, 0.18), 0.30, 0.90, 0.0),
    "black": (None, "M_Phlg2_Black", (0.012, 0.012, 0.013), 0.40, 0.0, 0.0),
    "granite": (None, "M_Phlg2_Granite", (0.10, 0.10, 0.11), 0.18, 0.0, 0.0),
    "marble": (None, "M_Phlg2_MarbleWhite", (0.86, 0.86, 0.84), 0.14, 0.0, 0.0),
    "floor_pale": (None, "M_Phlg2_FloorPale", (0.62, 0.62, 0.60), 0.55, 0.0, 0.0),
    "rug": (None, "M_Phlg2_RugTeal", (0.08, 0.20, 0.22), 0.95, 0.0, 0.0),
    "cushion": (None, "M_Phlg2_CushionGrey", (0.66, 0.66, 0.64), 0.95, 0.0, 0.0),
    "cushion_teal": (None, "M_Phlg2_CushionTeal", (0.10, 0.38, 0.42), 0.95, 0.0, 0.0),
    "cushion_navy": (None, "M_Phlg2_CushionNavy", (0.08, 0.12, 0.28), 0.95, 0.0, 0.0),
    "weave": (None, "M_Phlg2_Weave", (0.60, 0.60, 0.59), 0.85, 0.0, 0.0),
    "led": (None, "M_Phlg2_WarmStrip", (1.0, 0.62, 0.30), 0.5, 0.0, 8.0),
    "bulb": (None, "M_Phlg2_Bulb", (1.0, 0.80, 0.52), 0.4, 0.0, 10.0),
    "wire": (None, "M_Phlg2_Wire", (0.02, 0.02, 0.02), 0.5, 0.0, 0.0),
    "sign": (None, "M_Phlg2_SignPanel", (0.03, 0.05, 0.08), 0.35, 0.2, 0.25),
    "bottle": (None, "M_Phlg2_Bottle", (0.06, 0.14, 0.10), 0.12, 0.0, 0.0),
    "liquid_amber": (None, "M_Phlg2_LiquidAmber", (0.85, 0.45, 0.10), 0.20, 0.0, 1.0),
    "liquid_green": (None, "M_Phlg2_LiquidGreen", (0.10, 0.35, 0.16), 0.20, 0.0, 0.7),
    "leaf": ("/Game/City/StreetLife/M_Lifex_LeafA", "M_Phlg2_Leaf", (0.05, 0.10, 0.04), 0.6, 0.0, 0.0),
    "soil": (None, "M_Phlg2_Soil", (0.03, 0.03, 0.03), 0.95, 0.0, 0.0),
    "flame": (None, "M_Phlg2_Flame", (0.85, 0.42, 0.08), 0.15, 0.0, 4.0),
    "coal": (None, "M_Phlg2_Coal", (0.05, 0.04, 0.04), 0.9, 0.0, 0.4),
    "fender": (None, "M_Phlg2_Fender", (0.72, 0.73, 0.74), 0.50, 0.0, 0.0),
    "rope": (None, "M_Phlg2_Rope", (0.68, 0.68, 0.65), 0.90, 0.0, 0.0),
    "nav_red": (None, "M_Phlg2_NavRed", (0.90, 0.05, 0.03), 0.4, 0.0, 6.0),
    "nav_grn": (None, "M_Phlg2_NavGreen", (0.03, 0.80, 0.10), 0.4, 0.0, 6.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = "%s/%s" % (ASSETS, name)
    if eal.does_asset_exist(path):
        return unreal.load_asset(path)
    m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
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
        e.set_editor_property("constant",
                              unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and eal.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log("  material %s: %s missing, making %s in %s" % (key, path, name, ASSETS))
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        if mat is None:
            raise RuntimeError("material %s did not load" % key)
        M[key] = mat
    log("materials: %d reused from the bay kit, %d made in %s" % (reused, made, ASSETS))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an ISM component)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError("mesh for %s did not load: %s" % (label, mesh))
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a phlg2x_ actor
    a.set_folder_path(FOLDER)
    if _sds[0] is None:
        _sds[0] = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    so = _sds[0]
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(
        parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
        blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    comp = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(
        so.k2_find_subobject_data_from_handle(handle))
    comp.set_static_mesh(sm)
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:  # Map Check: ISM use
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(transforms, False, True)
    return a


NO_SHADOW = ("bulb", "led", "glass", "flame", "leaf", "wire", "liquid", "nav", "glow")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM
    actor per queue, then the queued signs and lights."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.warned = 0

    def _put(self, label, mesh, mk, t):
        if mk not in MAT_SPEC:
            raise KeyError("material key %r is not in MAT_SPEC" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            if self.warned < 20:
                log("WARNING: degenerate box %s at (%.0f,%.0f,%.0f) %.1fx%.1fx%.1f, skipped"
                    % (label, x, y, z, sx, sy, sz))
                self.warned += 1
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

    def text(self, label, words, x, y, z, yaw, size, rgb):
        self.texts.append((label, words, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
        bump("instances", n)
        bump("ism_actors", len(self.q))
        self.q, self.texts, self.lights = {}, [], []


_USED = [0]


def uniq(label):
    _USED[0] += 1
    return "%s_%d" % (label, _USED[0])


def text_now(label, words, x, y, z, yaw, size, rgb):
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", words)
    except Exception:  # noqa: BLE001
        c.set_text(words)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    try:
        if eal.does_asset_exist(TEXT_MAT):
            c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log("  text material not set for %s: %s" % (label, e))
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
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
    a.set_actor_label(P + uniq(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


WARM_TEXT = (255, 228, 190)


class Frame:
    """A local frame: +lx forward (east in the complex frame), +ly left (north),
    lz up from oz (the complex oz is the pontoon deck top). Box z ranges and
    centres are relative to oz; sub-frames carry their own dz."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, label, mk, lx0, lx1, ly0, ly1, z0, z1):
        self.box(label, mk, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, z0, z1,
                 abs(lx1 - lx0), abs(ly1 - ly0))

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.w(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r,
                   self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def rod(self, label, mk, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        x0, y0 = self.w(a[0], a[1])
        x1, y1 = self.w(b[0], b[1])
        dx, dy, dz = x1 - x0, y1 - y0, b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        hl = math.hypot(dx, dy)
        pitch = math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz > 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0,
                   self.oz + (a[2] + b[2]) / 2.0, ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, zc, size, rgb=WARM_TEXT, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.text(label, words, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.w(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def world_rod(b, label, mk, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(label, mk, p, q, w)


def strand(f, a, b, top):
    """A sagging festoon strand between two local points a and b at height top (lz of f)."""
    ax, ay = f.w(a[0], a[1])
    bx, by = f.w(b[0], b[1])
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.05 * span, 36.0)
    n = max(4, int(span // 180))
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t,
                    f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(f.b, "wire", "wire", pts[j], pts[j + 1], 0.7)
        if 0 < j < n:
            xx, yy, zz = pts[j]
            f.b.ell("bulb", "bulb", xx, yy, zz - 6.0, 3.2, 3.2, 4.4)
            f.b.cyl("bulb_socket", "black", xx, yy, zz - 0.9, 3.3, 1.3)
            bump("string_bulbs")


# ------------------------------------------------------------------ furniture (facing +lx in their own frame)
def sofa(f, lx, ly, face, length=290.0, cushion="cushion", pillow="cushion_teal"):
    g = f.sub(lx, ly, face)
    hl = length / 2.0
    for sx in (-38.0, 38.0):
        for sy in (-hl + 14.0, hl - 14.0):
            g.box("sofa_leg", "darkmetal", sx, sy, 0.0, 12.0, 5.0, 5.0)
    g.slab("sofa_base", "darkmetal", -47.0, 47.0, -hl, hl, 12.0, 32.0)
    n = 3 if length > 200.0 else 1
    seg = length / n
    for i in range(n):
        cy = -hl + seg * (i + 0.5)
        g.box("sofa_seat", cushion, -2.0, cy, 32.0, 50.0, 82.0, seg - 5.0)
        g.box("sofa_backcushion", cushion, -36.0, cy, 50.0, 100.0, 16.0, seg - 5.0)
    g.slab("sofa_back", "darkmetal", -47.0, -30.0, -hl, hl, 32.0, 106.0)
    for sgn in (-1.0, 1.0):
        g.box("sofa_arm", "darkmetal", 0.0, sgn * (hl - 8.0), 32.0, 66.0, 94.0, 16.0)
        g.boxc("sofa_armpad", cushion, 0.0, sgn * (hl - 8.0), 70.0, 88.0, 15.0, 8.0)
    for i, py in enumerate((-hl + 52.0, hl - 52.0)):
        g.boxc("sofa_pillow", pillow if i == 0 else "cushion_navy", -18.0, py, 66.0,
               16.0, 34.0, 34.0, yaw=(-12.0 if i == 0 else 12.0))
    bump("sofas")


def armchair(f, lx, ly, face, cushion="cushion"):
    g = f.sub(lx, ly, face)
    for sx in (-36.0, 36.0):
        for sy in (-32.0, 32.0):
            g.box("chair_leg", "darkmetal", sx, sy, 0.0, 12.0, 5.0, 5.0)
    g.slab("chair_base", "darkmetal", -44.0, 44.0, -44.0, 44.0, 12.0, 32.0)
    g.box("chair_seat", cushion, -2.0, 0.0, 32.0, 50.0, 78.0, 72.0)
    g.slab("chair_back", "darkmetal", -44.0, -28.0, -44.0, 44.0, 32.0, 104.0)
    g.box("chair_backcushion", cushion, -33.0, 0.0, 50.0, 98.0, 15.0, 72.0)
    for sgn in (-1.0, 1.0):
        g.box("chair_arm", "darkmetal", 0.0, sgn * 36.0, 32.0, 64.0, 90.0, 15.0)
    g.boxc("chair_pillow", "cushion_teal", -16.0, 0.0, 64.0, 15.0, 32.0, 32.0, yaw=8.0)
    bump("armchairs")


def coffee_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("ctable_top", "marble", 0.0, 0.0, 42.0, 46.0, 52.0)
    g.cyl("ctable_edge", "marble", 0.0, 0.0, 44.5, 45.5, 52.8)
    g.cyl("ctable_stem", "darkmetal", 0.0, 0.0, 3.0, 42.0, 4.0)
    g.cyl("ctable_base", "darkmetal", 0.0, 0.0, 0.0, 3.0, 26.0)
    g.boxc("book", "cushion_navy", -12.0, 6.0, 48.5, 30.0, 22.0, 5.0, yaw=18.0)
    g.boxc("book", "cushion_teal", -10.0, 8.0, 53.5, 26.0, 19.0, 5.0, yaw=-8.0)
    bump("tables")


def side_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("stable_top", "marble", 0.0, 0.0, 52.0, 55.0, 27.0)
    g.cyl("stable_stem", "darkmetal", 0.0, 0.0, 2.0, 52.0, 3.0)
    g.cyl("stable_base", "darkmetal", 0.0, 0.0, 0.0, 2.5, 16.0)
    bump("side_tables")


def lantern(f, lx, ly, z):
    g = f.sub(lx, ly)
    g.cyl("lantern_base", "black", 0.0, 0.0, z, z + 1.5, 6.5)
    g.cyl("lantern_glass", "glass_pale", 0.0, 0.0, z + 1.5, z + 17.0, 5.5)
    g.cyl("lantern_flame", "flame", 0.0, 0.0, z + 2.0, z + 8.0, 2.0)
    g.cyl("lantern_cap", "black", 0.0, 0.0, z + 17.0, z + 18.5, 5.0)


def fire_table(f, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("fire_pedestal", "granite", 0.0, 0.0, 2.0, 52.0, 30.0)
    g.cyl("fire_top", "marble", 0.0, 0.0, 52.0, 57.0, 58.0)
    g.cyl("fire_bowl", "black", 0.0, 0.0, 57.0, 66.0, 30.0)
    g.ell("coal_bed", "coal", 0.0, 0.0, 65.0, 24.0, 24.0, 6.0)
    g.ell("flame_main", "flame", 0.0, 0.0, 76.0, 11.0, 11.0, 17.0)
    g.ell("flame_tip", "flame", 0.0, 0.0, 92.0, 6.0, 6.0, 10.0)
    bump("fire_tables")


def bar_stool(f, lx, ly, face):
    g = f.sub(lx, ly, face)
    g.cyl("stool_base", "darkmetal", 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", "steel", 0.0, 0.0, 2.5, 60.0, 2.6)
    g.cyl("stool_seat", "cushion_teal", 0.0, 0.0, 60.0, 66.0, 21.0)
    g.box("stool_footring", "steel", 0.0, 0.0, 22.0, 24.5, 2.0, 2.0)
    bump("bar_stools")


def bottle_row(f, ly, z, xs, phase):
    for i, lx in enumerate(xs):
        liq = "liquid_amber" if (i + phase) % 3 else "liquid_green"
        f.cyl("bottle_body", "bottle", lx, ly, z, z + 20.0, 4.4)
        f.cyl("liquid_fill", liq, lx, ly, z + 1.0, z + 14.0, 3.7)
        f.cyl("bottle_neck", "bottle", lx, ly, z + 20.0, z + 27.0, 1.7)
    bump("bottles", len(xs))


def planter(f, lx, ly, length):
    """A low steel planter with soil, coping and three clipped shrubs; length runs along ly."""
    hw = length / 2.0
    f.box("planter_wall", "darkmetal", lx - 18.0, ly, 0.0, 52.0, 4.0, length)
    f.box("planter_wall", "darkmetal", lx + 18.0, ly, 0.0, 52.0, 4.0, length)
    f.box("planter_wall", "darkmetal", lx, ly - hw + 2.0, 0.0, 52.0, 40.0, 4.0)
    f.box("planter_wall", "darkmetal", lx, ly + hw - 2.0, 0.0, 52.0, 40.0, 4.0)
    f.slab("planter_soil", "soil", lx - 16.0, lx + 16.0, ly - hw + 4.0, ly + hw - 4.0, 40.0, 46.0)
    f.box("planter_coping", "granite", lx - 18.0, ly, 52.0, 56.0, 7.0, length + 4.0)
    f.box("planter_coping", "granite", lx + 18.0, ly, 52.0, 56.0, 7.0, length + 4.0)
    for i, dy in enumerate((-hw / 3.0, 0.0, hw / 3.0)):
        f.ell("leaf_shrub", "leaf", lx, ly + dy, 70.0, 21.0, 21.0, 25.0, yaw=(i * 120.0) % 360.0)
    bump("planters")


def bench(f, lx, ly, face):
    """A terrace bench facing +lx in its own frame."""
    g = f.sub(lx, ly, face)
    for sy in (-85.0, 85.0):
        g.box("bench_leg", "darkmetal", 0.0, sy, 0.0, 44.0, 54.0, 7.0)
    g.slab("bench_seat", "weave", -28.0, 28.0, -115.0, 115.0, 44.0, 51.0)
    g.slab("bench_back", "weave", -34.0, -24.0, -115.0, 115.0, 51.0, 94.0)
    g.box("bench_backrail", "darkmetal", -29.0, 0.0, 94.0, 100.0, 5.0, 230.0)
    bump("benches")


# ------------------------------------------------------------------ pavilion
# Pavilion frame p: lx -750 stern-west .. +750 bay-east, ly -550 .. +550.
# Glass room: lx -520 .. +420, ly -400 .. +400, walls z 22..282, roof 305..325.
# East terrace strip lx 420..750 carries the glass view rail.
GR_LX0, GR_LX1, GR_LY = -520.0, 420.0, 400.0
GR_TOP = 282.0


def build_room_shell(p):
    # pale interior floor on the deck (top z 2, edges butt the glass faces)
    p.slab("room_floor", "floor_pale", GR_LX0 + 8.0, GR_LX1 - 5.0, -GR_LY + 5.0, GR_LY - 5.0, 0.0, 2.0)
    # corner posts and eave/header beams
    for cx in (GR_LX0, GR_LX1):
        for cy in (-GR_LY, GR_LY):
            p.box("room_post", "darkmetal", cx, cy, 0.0, 305.0, 9.0, 9.0)
    for (lx, ly, sx, sy) in ((GR_LX0, 0.0, 10.0, 2 * GR_LY), (GR_LX1, 0.0, 10.0, 2 * GR_LY),
                             ((GR_LX0 + GR_LX1) / 2.0, -GR_LY, GR_LX1 - GR_LX0, 10.0),
                             ((GR_LX0 + GR_LX1) / 2.0, GR_LY, GR_LX1 - GR_LX0, 10.0)):
        p.box("room_sill", "darkmetal", lx, ly, 0.0, 22.0, sx, sy)
        p.box("room_header", "darkmetal", lx, ly, GR_TOP, 305.0, sx, sy)
    # east glass face (front): two runs with a 110 cm door gap at ly -55..55
    for (ly0, ly1) in ((-GR_LY, -55.0), (55.0, GR_LY)):
        p.box("room_glass", "glass_pale", GR_LX1, (ly0 + ly1) / 2.0, 22.0, GR_TOP, 3.0, ly1 - ly0)
    # west glass face (full) and the two side faces (full)
    p.box("room_glass", "glass_pale", GR_LX0, 0.0, 22.0, GR_TOP, 3.0, 2 * GR_LY)
    for sgn in (-1.0, 1.0):
        p.box("room_glass", "glass_pale", (GR_LX0 + GR_LX1) / 2.0, sgn * GR_LY, 22.0, GR_TOP,
              GR_LX1 - GR_LX0, 3.0)
    # mullions over the glass on all four faces
    ly = -GR_LY + 90.0
    while ly < GR_LY - 40.0:
        if not (-70.0 < ly < 40.0):      # keep the door gap clear on the east face
            p.box("room_mullion", "darkmetal", GR_LX1, ly, 22.0, GR_TOP, 10.0, 7.0)
        p.box("room_mullion", "darkmetal", GR_LX0, ly, 22.0, GR_TOP, 10.0, 7.0)
        ly += 115.0
    lx = GR_LX0 + 110.0
    while lx < GR_LX1 - 40.0:
        for sgn in (-1.0, 1.0):
            p.box("room_mullion", "darkmetal", lx, sgn * GR_LY, 22.0, GR_TOP, 7.0, 10.0)
        lx += 115.0
    # open door leaf, angled out onto the terrace, with a brass pull
    p.boxc("room_door", "glass_pale", GR_LX1 + 26.0, -72.0, 152.0, 3.0, 104.0, 252.0, yaw=32.0)
    p.box("room_door_frame", "darkmetal", GR_LX1 + 26.0, -72.0, 22.0, 32.0, 5.0, 104.0, yaw=32.0)
    p.cyl("door_pull", "brass", GR_LX1 + 52.0, -104.0, 95.0, 175.0, 2.0)
    # threshold plate at the doorway
    p.box("door_plate", "steel", GR_LX1 + 12.0, 0.0, 0.0, 3.5, 24.0, 120.0)
    # roof slab with overhang, dark fascia band and warm LED under the front eave
    p.slab("roof", "white", GR_LX0 - 45.0, GR_LX1 + 45.0, -GR_LY - 45.0, GR_LY + 45.0, 305.0, 325.0)
    p.box("roof_fascia", "darkmetal", GR_LX1 + 42.0, 0.0, 292.0, 305.0, 6.0, 2 * GR_LY + 90.0)
    p.box("roof_fascia", "darkmetal", GR_LX0 - 42.0, 0.0, 292.0, 305.0, 6.0, 2 * GR_LY + 90.0)
    p.box("eave_led", "led", GR_LX1 + 40.0, 0.0, 288.0, 291.0, 2.0, 2 * GR_LY + 80.0)
    # two low skylight boxes and a vent on the roof
    for sx in (-320.0, 120.0):
        p.box("skylight", "glass", sx, 0.0, 325.0, 340.0, 220.0, 300.0)
        p.box("skylight_rim", "darkmetal", sx, 0.0, 325.0, 329.0, 232.0, 312.0)
    p.cyl("roof_vent", "steel", -60.0, -260.0, 325.0, 365.0, 13.0)
    p.cyl("roof_vent_cap", "darkmetal", -60.0, -260.0, 365.0, 372.0, 17.0)
    bump("glass_rooms")


def build_pontoon(p):
    # twin floats under the waterline with a white boot stripe at the waterline
    for sgn in (-1.0, 1.0):
        p.slab("float", "hull", -680.0, 680.0, sgn * 380.0 - 90.0, sgn * 380.0 + 90.0, -270.0, -28.0)
        p.box("float_boot", "white", 0.0, sgn * 472.0, -102.0, -88.0, 1360.0, 3.0)
        p.box("rub_strake", "black", 0.0, sgn * 553.0, -48.0, -26.0, 1500.0, 6.0)
    for bx in (-500.0, 0.0, 500.0):
        p.box("float_beam", "hull", bx, 0.0, -30.0, -6.0, 30.0, 940.0)
    # deck slab and its warm edge strips on the east/west end faces
    p.slab("deck", "deck", -750.0, 750.0, -550.0, 550.0, -25.0, 0.0)
    for sgn in (-1.0, 1.0):
        p.box("deck_edge_led", "led", sgn * 752.0, 0.0, -14.0, -5.0, 3.0, 1100.0)
    bump("pontoons")


def deck_rails(p, tender_gap_ly=None):
    """Toe boards round the deck (gaps at the gangways and the tender gap) plus a
    steel rail on the west edge and a glass rail on the east terrace edge."""
    # north/south toe boards, split round the gangway mouth (lx -120..120)
    for sgn in (-1.0, 1.0):
        for (lx0, lx1) in ((-750.0, -123.0), (123.0, 750.0)):
            p.box("toe_board", "darkmetal", (lx0 + lx1) / 2.0, sgn * 545.0, 0.0, 12.0,
                  lx1 - lx0, 9.0)
    # east toe board under the glass rail
    p.box("toe_board", "darkmetal", 745.0, 0.0, 0.0, 12.0, 9.0, 1100.0)
    # west toe board, split round the tender boarding gap when there is one
    segs = [(-550.0, 550.0)]
    if tender_gap_ly is not None:
        segs = [(-550.0, tender_gap_ly - 60.0), (tender_gap_ly + 60.0, 550.0)]
    for (ly0, ly1) in segs:
        if ly1 - ly0 > 20.0:
            p.box("toe_board", "darkmetal", -745.0, (ly0 + ly1) / 2.0, 0.0, 12.0, 9.0, ly1 - ly0)
    # west steel rail: posts plus two rails, same tender gap
    rail_segs = segs
    for (ly0, ly1) in rail_segs:
        if ly1 - ly0 < 40.0:
            continue
        n = max(2, int((ly1 - ly0) // 180) + 1)
        for i in range(n):
            py = ly0 + (ly1 - ly0) * i / float(n - 1)
            p.box("rail_post", "steel", -738.0, py, 0.0, 100.0, 5.0, 5.0)
        for hz in (96.0, 54.0):
            p.box("west_rail", "steel", -738.0, (ly0 + ly1) / 2.0, hz, hz + 4.0, 4.0, ly1 - ly0)
    # east glass rail on the terrace: posts, glass band, steel top rail
    p.box("terrace_glass", "glass_pale", 692.0, 0.0, 18.0, 92.0, 3.0, 1040.0)
    p.box("terrace_toprail", "steel", 692.0, 0.0, 92.0, 99.0, 9.0, 1060.0)
    py = -520.0
    while py <= 521.0:
        p.box("terrace_post", "steel", 692.0, py, 0.0, 99.0, 6.0, 6.0)
        py += 260.0
    bump("deck_rails")


def build_pavilion(f, tag, centre_ly, kind, tender_ly=None):
    p = f.sub(0.0, centre_ly, 0.0)
    build_pontoon(p)
    build_room_shell(p)
    deck_rails(p, tender_gap_ly=(tender_ly - centre_ly) if tender_ly is not None else None)

    # interior floor rug (top 3.5, furniture legs stand through it from z 2)
    p.slab("rug", "rug", -450.0, 330.0, -330.0, 330.0, 2.0, 3.5)

    if kind == "bar":
        # bar along the north wall: counter facing south, back bar against the glass
        cb_ly, bb_ly = 238.0, 352.0
        p.box("bar_counter", "granite", -100.0, cb_ly, 2.0, 110.0, 500.0, 56.0)
        p.box("bar_counter_top", "marble", -100.0, cb_ly, 110.0, 114.0, 532.0, 72.0)
        for lx in range(-330, 131, 30):
            p.box("bar_reveal", "darkmetal", lx, cb_ly - 29.0, 8.0, 100.0, 3.0, 1.6)
        p.box("bar_led", "led", -100.0, cb_ly - 28.6, 102.0, 104.0, 1.6, 460.0)
        p.box("bar_footrail", "steel", -100.0, cb_ly - 44.0, 26.0, 29.0, 420.0, 3.0)
        for lx in (-280.0, -160.0, -40.0, 80.0):
            p.box("bar_footbracket", "darkmetal", lx, cb_ly - 44.0, 2.0, 27.0, 2.0, 2.0)
        p.box("bar_backcab", "granite", -100.0, bb_ly, 2.0, 96.0, 440.0, 52.0)
        p.box("bar_backtop", "marble", -100.0, bb_ly, 96.0, 99.5, 452.0, 58.0)
        for sx in (-310.0, 110.0):
            p.box("bar_shelfpost", "darkmetal", sx, bb_ly + 14.0, 99.0, 215.0, 5.0, 5.0)
        for z in (138.0, 182.0):
            p.slab("bar_shelf", "granite", -316.0, 116.0, bb_ly + 2.0, bb_ly + 26.0, z, z + 3.0)
        p.box("bar_mirror", "glass", -100.0, GR_LY - 4.0, 110.0, 230.0, 420.0, 1.4)
        xs = [float(v) for v in range(-300, 101, 27)]
        bottle_row(p, bb_ly + 14.0, 141.0, xs, 1)
        bottle_row(p, bb_ly + 14.0, 185.0, xs, 2)
        # glasses and a shaker on the counter top
        for gx in (-240.0, -180.0, 20.0, 80.0):
            p.cyl("bar_glass", "glass_teal", gx, cb_ly - 10.0, 114.0, 126.0, 4.2)
        p.cyl("bar_shaker", "steel", -60.0, cb_ly + 8.0, 114.0, 134.0, 6.0)
        for lx in (-280.0, -170.0, -60.0, 50.0):
            bar_stool(p, lx, cb_ly - 72.0, 90.0)
        for lx in (-260.0, -100.0, 60.0):
            p.rod("pendant_wire", "black", (lx, cb_ly, 300.0), (lx, cb_ly, 228.0), 1.2)
            p.ell("bulb_pendant", "bulb", lx, cb_ly, 218.0, 8.0, 8.0, 9.0)
        # south-end seating: sofa facing the bar (north), coffee table, armchair
        sofa(p, -80.0, -262.0, 90.0, length=280.0)
        coffee_table(p, -80.0, -138.0)
        armchair(p, 196.0, -210.0, 180.0)
        armchair(p, 196.0, -70.0, 180.0, cushion="cushion_teal")
        side_table(p, 196.0, -140.0)
        lantern(p, 196.0, -140.0, 55.0)
        # hanging sign panel over the counter, facing the stools and sofa
        p.box("bar_sign_panel", "sign", -100.0, cb_ly - 52.0, 228.0, 276.0, 440.0, 5.0)
        for lx in (-260.0, 60.0):
            p.rod("bar_sign_hanger", "darkmetal", (lx, cb_ly - 52.0, 276.0),
                  (lx, cb_ly - 52.0, 300.0), 2.0)
        p.text(tag + "_barsign", "PONTOON BAR", -100.0, cb_ly - 56.0, 252.0, 26, yaw=-90.0)
    elif kind == "fire":
        sofa(p, -330.0, 0.0, 0.0, length=300.0)
        fire_table(p, -165.0, 0.0)
        armchair(p, 70.0, -120.0, 180.0)
        armchair(p, 70.0, 120.0, 180.0, cushion="cushion_teal")
        side_table(p, 70.0, 0.0)
        lantern(p, 70.0, 0.0, 55.0)
        side_table(p, -330.0, -195.0)
        lantern(p, -330.0, -195.0, 55.0)
        side_table(p, -330.0, 195.0)
        planter(p, 330.0, -320.0, 130.0)
        p.light(tag + "_firelight", -165.0, 0.0, 150.0, 320.0, 850.0, (255, 190, 130))
    else:  # north lounge: sofa pair, coffee table, drinks credenza on the west glass
        sofa(p, -330.0, -110.0, 0.0, length=230.0)
        sofa(p, -330.0, 140.0, 0.0, length=230.0, cushion="cushion_teal", pillow="cushion_navy")
        coffee_table(p, -160.0, -110.0)
        coffee_table(p, -160.0, 140.0)
        armchair(p, 60.0, 15.0, 180.0)
        side_table(p, -240.0, 15.0)
        lantern(p, -240.0, 15.0, 55.0)
        # credenza against the west glass with jugs and glasses
        p.box("credenza", "granite", -452.0, 0.0, 2.0, 78.0, 44.0, 300.0)
        p.box("credenza_top", "marble", -452.0, 0.0, 78.0, 82.0, 52.0, 312.0)
        for jx, jy in ((-452.0, -90.0), (-452.0, -30.0), (-452.0, 70.0)):
            p.cyl("jug", "glass_teal", jx, jy, 82.0, 112.0, 11.0)
            p.cyl("jug_lid", "brass", jx, jy, 112.0, 120.0, 5.5)
        for gy in (-60.0, 0.0, 40.0, 110.0):
            p.cyl("credenza_glass", "glass_pale", -452.0, gy, 82.0, 94.0, 4.2)

    # pendant globes over the room (bar pavilion has its own over the counter)
    if kind != "bar":
        for lx, ly in ((-200.0, -150.0), (-200.0, 150.0)):
            p.rod("pendant_wire", "black", (lx, ly, 300.0), (lx, ly, 232.0), 1.2)
            p.ell("bulb_pendant", "bulb", lx, ly, 222.0, 9.0, 9.0, 10.0)

    # terrace: bench facing the bay, corner planters, a lantern pair by the door
    bench(p, 575.0, 0.0, 0.0)
    planter(p, 610.0, -435.0, 190.0)
    planter(p, 610.0, 435.0, 190.0)
    side_table(p, 540.0, -190.0)
    lantern(p, 540.0, -190.0, 55.0)
    side_table(p, 540.0, 190.0)
    lantern(p, 540.0, 190.0, 55.0)

    # roof sign on the east fascia, hung from two brackets off the header
    sign_words = {"bar": "PONTOON BAR", "fire": "SOUTH LOUNGE"}.get(kind, "NORTH LOUNGE")
    p.box("sign_panel", "sign", GR_LX1 + 58.0, 0.0, 246.0, 302.0, 6.0, 520.0)
    for sy in (-180.0, 180.0):
        p.box("sign_bracket", "darkmetal", GR_LX1 + 30.0, sy, 292.0, 296.0, 56.0, 4.0)
    p.text(tag + "_roofsign", sign_words, GR_LX1 + 64.0, 0.0, 274.0, 21, yaw=0.0)
    p.box("sign_led", "led", GR_LX1 + 61.8, 0.0, 250.0, 252.0, 1.6, 490.0)

    # festoon corner poles and strands along the east and west deck edges
    for px, py in ((-660.0, -480.0), (-660.0, 480.0), (660.0, -480.0), (660.0, 480.0)):
        p.cyl("festoon_base", "darkmetal", px, py, 0.0, 2.5, 12.0)
        p.cyl("festoon_post", "black", px, py, 2.5, 255.0, 2.3)
        p.ell("festoon_cap", "black", px, py, 257.0, 3.4, 3.4, 3.4)
    strand(p, (660.0, -480.0), (660.0, 480.0), 255.0)
    strand(p, (-660.0, -480.0), (-660.0, 480.0), 255.0)
    bump("string_strands", 2)

    # fenders on both long faces and bollards at the four deck corners
    for sgn in (-1.0, 1.0):
        for fy in (-350.0, 0.0, 350.0):
            p.boxc("fender", "fender", sgn * 758.0, fy, -52.0, 16.0, 72.0, 58.0)
            p.boxc("fender_band", "black", sgn * 758.0, fy, -52.0, 18.0, 74.0, 10.0)
    for bx, by in ((-680.0, -500.0), (-680.0, 500.0), (680.0, -500.0), (680.0, 500.0)):
        p.cyl("bollard", "darkmetal", bx, by, 0.0, 26.0, 7.0)
        p.cyl("bollard_cap", "black", bx, by, 26.0, 30.0, 8.5)

    p.light(tag + "_roomlight", -60.0, 0.0, 238.0, 650.0, 1250.0)
    bump("pavilions")


def build_gangway(f, centre_ly):
    """A railed plank gangway bridging the 8 m gap between two pontoon decks."""
    g = f.sub(0.0, centre_ly, 0.0)
    length, width = 800.0, 240.0
    # four deck segments with 2 cm expansion gaps, top 2 cm proud of the decks
    seg = length / 4.0
    for i in range(4):
        y0 = -length / 2.0 + i * seg + (1.0 if i > 0 else 0.0)
        y1 = y0 + seg - 2.0 if i < 3 else length / 2.0
        g.slab("gang_deck", "deck", -width / 2.0, width / 2.0, y0, y1, -18.0, 2.0)
    # support float amidships and side stringers
    g.slab("gang_float", "hull", -105.0, 105.0, -170.0, 170.0, -270.0, -30.0)
    for sgn in (-1.0, 1.0):
        g.box("gang_stringer", "darkmetal", sgn * 126.0, 0.0, -20.0, 14.0, 8.0, length)
    # handrail posts and two rails each side
    for sgn in (-1.0, 1.0):
        for py in (-length / 2.0 + 10.0, -200.0, 0.0, 200.0, length / 2.0 - 10.0):
            g.box("gang_post", "steel", sgn * 112.0, py, 2.0, 102.0, 5.0, 5.0)
        for hz in (96.0, 54.0):
            g.box("gang_rail", "steel", sgn * 112.0, 0.0, hz, hz + 4.0, 4.0, length - 10.0)
    # a festoon cross-strand over the middle of the walkway, on two slim poles
    for sgn in (-1.0, 1.0):
        g.cyl("gang_festoon_pole", "black", sgn * 112.0, 0.0, 102.0, 215.0, 2.3)
    strand(g, (-112.0, 0.0), (112.0, 0.0), 215.0)
    bump("gangways")


def build_tender(f, at_ly):
    """A small day tender moored on the west side, reached by a gang plank."""
    t = f.sub(-1085.0, at_ly, 0.0, (WZ + 76.0) - DECK)
    t.boxc("tender_hull", "white", 0.0, 0.0, -70.0, 720.0, 240.0, 120.0)
    t.boxc("tender_stripe", "darkmetal", 0.0, 0.0, -38.0, 722.0, 242.0, 16.0)
    t.slab("tender_deck", "marble", -345.0, 345.0, -105.0, 105.0, -4.0, 0.0)
    for sgn in (-1.0, 1.0):
        t.box("tender_rim", "white", 0.0, sgn * 114.0, 0.0, 22.0, 720.0, 12.0)
    t.box("tender_rim", "white", 354.0, 0.0, 0.0, 22.0, 12.0, 216.0)
    t.box("tender_rim", "white", -354.0, 0.0, 0.0, 22.0, 12.0, 216.0)
    t.box("tender_console", "white", -30.0, 0.0, 0.0, 70.0, 64.0, 56.0)
    t.box("tender_console_top", "darkmetal", -30.0, 0.0, 70.0, 73.0, 58.0, 50.0)
    t.boxc("glass_screen", "glass", -2.0, 0.0, 90.0, 3.0, 50.0, 32.0, pitch=-18.0)
    t.slab("tender_benchpad", "cushion", -320.0, -210.0, -90.0, 90.0, 34.0, 45.0)
    t.slab("tender_sunpad", "cushion", 210.0, 340.0, -85.0, 85.0, 2.0, 10.0)
    t.box("tender_bracket", "darkmetal", -375.0, 0.0, -95.0, -20.0, 16.0, 26.0)
    t.boxc("tender_motor", "darkmetal", -398.0, 0.0, -45.0, 36.0, 28.0, 95.0)
    t.box("tender_cowl", "white", -398.0, 0.0, 2.0, 12.0, 30.0, 24.0)
    t.box("tender_cleat", "steel", 330.0, 0.0, 0.0, 6.0, 20.0, 6.0)
    t.boxc("navlite_red", "nav_red", 348.0, 108.0, 26.0, 7.0, 7.0, 9.0)
    t.boxc("navlite_grn", "nav_grn", 348.0, -108.0, 26.0, 7.0, 7.0, 9.0)
    # gang plank from the deck edge down to the tender rim
    f.rod("gang_plank", "deck", (-742.0, at_ly, 3.0), (-928.0, at_ly, 8.0), 74.0, 6.0)
    bump("tenders")


def build_mooring(f):
    """Four dolphin piles outside the complex corners, roped to the end bollards."""
    corners = ((-980.0, -2620.0, -680.0, -2400.0), (980.0, -2620.0, 680.0, -2400.0),
               (-980.0, 2620.0, -680.0, 2400.0), (980.0, 2620.0, 680.0, 2400.0))
    for (px, py, bx, by) in corners:
        wx, wy = f.w(px, py)
        f.b.cyl("moor_pile", "hull", wx, wy, (WZ - 250.0 + DECK + 82.0) / 2.0,
                (DECK + 82.0) - (WZ - 250.0), 18.0)
        f.b.cyl("moor_cap", "darkmetal", wx, wy, DECK + 86.0, 8.0, 21.0)
        ex, ey = f.w(bx, by)
        ex2 = ex + (wx - ex) * 0.12
        ey2 = ey + (wy - ey) * 0.12
        world_rod(f.b, "rope", "rope", (wx, wy, DECK + 72.0), (ex2, ey2, DECK + 30.0), 3.5)
    bump("mooring_piles", 4)


# ------------------------------------------------------------------ site checks
def on_bay_water(x, y):
    return WATER_A[0] <= x <= WATER_A[1] and WATER_A[2] <= y <= WATER_A[3]


def in_shipping_lane(x, y):
    if math.hypot(x, y) < R0:
        return False
    d = abs((math.degrees(math.atan2(y, x)) - HC + 180.0) % 360.0 - 180.0)
    return d <= HW + HF


def rects_overlap(a, b):
    return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]


def site_ok(clear, cx, cy, yaw):
    """Static checks for one candidate centre. Returns (ok, reason, aabb)."""
    f = Frame(None, cx, cy, DECK, yaw)
    x0, x1, y0, y1 = f.aabb(FP_LX0, FP_LX1, FP_LY0, FP_LY1)
    tag = "glass lounges at (%.0f, %.0f)" % (cx, cy)
    # every footprint corner + centre: on the bay, outside the keep-out and the lane
    pts = [(cx, cy)] + [f.w(a, b) for a in (FP_LX0, FP_LX1) for b in (FP_LY0, FP_LY1)]
    for (x, y) in pts:
        if not on_bay_water(x, y):
            return False, "%s: off the bay water at (%.0f, %.0f)" % (tag, x, y), (x0, x1, y0, y1)
        if RWK.rw_keepout(x, y):
            return False, "%s: inside the River Walk keep-out at (%.0f, %.0f)" % (tag, x, y), (x0, x1, y0, y1)
        if in_shipping_lane(x, y):
            return False, "%s: inside the ship channel lane" % tag, (x0, x1, y0, y1)
    # dry land under the pontoons would strand the floats: sampled ground must not
    # stand over the water surface
    for (lx, ly) in ((0.0, -1900.0), (0.0, 0.0), (0.0, 1900.0), (600.0, 0.0), (-600.0, 0.0)):
        x, y = f.w(lx, ly)
        gz = clear.ground(x, y)
        if gz is not None and gz > WZ + 30.0:
            return False, "%s: dry ground at z %.0f in the water at (%.0f, %.0f)" % (tag, gz, x, y), (x0, x1, y0, y1)
    # clear of the marina berths and the port island search
    if rects_overlap((x0, x1, y0, y1), MARINA_EXCL):
        return False, "%s: overlaps the marina berths (job 29)" % tag, (x0, x1, y0, y1)
    if rects_overlap((x0, x1, y0, y1), PORT_EXCL):
        return False, "%s: overlaps the port island search (job 61)" % tag, (x0, x1, y0, y1)
    return True, "", (x0, x1, y0, y1)


def build_complex(b, cx, cy, yaw):
    """Queue the whole three-pavilion complex at one centre (checks already passed)."""
    f = Frame(b, cx, cy, DECK, yaw)
    build_pavilion(f, "south", PV_CENTRES[0], "fire", tender_ly=PV_CENTRES[0])
    build_pavilion(f, "bar", PV_CENTRES[1], "bar", tender_ly=PV_CENTRES[1])
    build_pavilion(f, "north", PV_CENTRES[2], "north")
    build_gangway(f, -950.0)
    build_gangway(f, 950.0)
    build_tender(f, PV_CENTRES[0])
    build_tender(f, PV_CENTRES[1])
    build_mooring(f)
    # main name on the bar pavilion's west face, toward the shore and the tenders
    p = f.sub(0.0, PV_CENTRES[1], 0.0)
    p.box("sign_panel_west", "sign", GR_LX0 - 34.0, 0.0, 246.0, 302.0, 6.0, 640.0)
    for sy in (-230.0, 230.0):
        p.box("sign_bracket_w", "darkmetal", GR_LX0 - 16.0, sy, 292.0, 296.0, 30.0, 4.0)
    p.text("main_sign", "GLASS HARBOUR LOUNGE", GR_LX0 - 39.0, 0.0, 274.0, 19, yaw=180.0)
    p.box("sign_led_west", "led", GR_LX0 - 37.8, 0.0, 250.0, 252.0, 1.6, 610.0)
    bump("complexes")
    log("GLASS HARBOUR LOUNGE: queued at (%.0f, %.0f) yaw %.0f, deck top %.0f"
        % (cx, cy, yaw, DECK))
    return True


# ------------------------------------------------------------------ run
def clear_old():
    mine = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        eas.destroy_actor(a)
    return len(mine)


def main():
    log("par_harbor_lounges_glass_v2: start (prefix %s, folder %s)" % (P, FOLDER))
    build_materials()
    n_old = clear_old()
    log("destroyed %d %s* actors from an earlier run (nothing else is ever destroyed)"
        % (n_old, P))
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = 0
    for (cx, cy, yaw) in CANDIDATES:
        ok, why, (x0, x1, y0, y1) = site_ok(clear, cx, cy, yaw)
        if not ok:
            log("skip candidate (%.0f, %.0f): %s" % (cx, cy, why))
            continue
        if not clear.is_clear(x0, x1, y0, y1, WZ - 300.0, DECK + 700.0,
                              margin=MARGIN, what="glass lounges at (%.0f, %.0f)" % (cx, cy)):
            log("skip candidate (%.0f, %.0f): clearance box blocked (see skip line above)" % (cx, cy))
            continue
        clear.claim(x0, x1, y0, y1, WZ - 300.0, DECK + 700.0)
        build_complex(b, cx, cy, yaw)
        built += 1
        break   # one linked complex; the gangways only exist whole
    b.flush()
    if built:
        log("built 1 glass-harbour-lounge complex (3 pontoon rooms, 2 gangways)")
    else:
        log("built nothing: every candidate failed its checks (see skips above)")
    for k in sorted(COUNT):
        log("stat %s: %d" % (k, COUNT[k]))


try:
    _BASE = os.path.splitext(__file__)[0]
except NameError:
    _BASE = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_harbor_lounges_glass_v2")

try:
    main()
except Exception:  # noqa: BLE001
    LOG_LINES.append("ERROR:\n" + traceback.format_exc())
    print("[phlg2x] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_BASE + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG_LINES) + "\n")
