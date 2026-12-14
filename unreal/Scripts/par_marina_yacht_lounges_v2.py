"""1081. par_marina_yacht_lounges_v2 (prefix pmyl2x_, folder City/Paradise/YachtLounges2).

Job (unreal/Jobs/SWARM.md, table row 1081, word for word): "Marina yacht lounges
(requeued): dockside lounges beside moored superyachts with teak decks and fire tables |
`pmyl2x_` | `City/Paradise/YachtLounges2` |  | open".

Governing text (RULES.md + SWARM.md, the parts that bind this job): additions only, never
replace/move/hide anything built; destroy only this job's own pmyl2x_ prefix at the start and
build again (re-running gives the same result); every spot checked with
Scripts/city_clear.py, stood on clear.ground(x, y), skipped and logged when blocked; folder
City/Paradise/YachtLounges2; own materials made in this job's folder (never editing shared
ones); no save, delete or shell calls; keep out of the tower and the office
(/Game/Tower, /Game/Lobby, ...); invented names only, no people, no real brands. The Dec 13
utopia rule also governs: places to gather and talk, added on top of what is built.

What it builds (label prefix pmyl2x_, folder City/Paradise/YachtLounges2): up to six
dockside lounge pods, each tried whole and skipped with a log line when its box is not
clear: three on the superyacht quay deck (city_marina job 29: deck top -3705, x 6750..17250,
y 11400..11800) facing south over the three moored superyachts, one on the floating
harbour walkway, and two on the fixed landing (deck top -3690). Each pod is a freestanding
teak deck platform (bottom 0.5 cm over the deck it stands on, so no flicker) carrying two
lounge sofas facing each other across a stone fire table with an emissive fire bed, two
lounge chairs, side tables with lanterns, a planter with shrubs, lantern bollards, a lit
invented-name sign and one warm shadowless point light. Engine shapes only, instanced (one
ISM actor per part across all pods); materials are this job's own, made in
/Game/City/Paradise/YachtLounges2. Nothing existing is moved, hidden, re-materialled or
deleted. Every piece stands on a traced deck. No browns except the teak the job names
(cushions white/navy, stone grey, dark metal).

Run in the live editor (PC session only):
    py "Scripts/par_marina_yacht_lounges_v2.py"
Log: par_marina_yacht_lounges_v2.txt next to this script. Safe to re-run.
Model: Muse Spark 1.3
"""
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "pmyl2x_"
FOLDER = "City/Paradise/YachtLounges2"
GAME = "/Game/City/Paradise/YachtLounges2"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

LOG = []
COUNT = {}
SKIPPED = []
PLACES = []
M = {}
PARTS = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

NAMES = [
    "SUNSET LOUNGE",
    "TEAK LOUNGE",
    "FIRELIGHT LOUNGE",
    "HARBOR LOUNGE",
    "REGATTA LOUNGE",
    "SPINNAKER LOUNGE",
]

# candidate pods: (name, centre x, centre y, long axis along world x?)
CANDIDATES = [
    ("SUNSET LOUNGE", 8080.0, 11600.0, True),    # quay, beside superyacht 1 (x 8500)
    ("TEAK LOUNGE", 11070.0, 11600.0, True),     # quay, beside superyacht 2 (x 11600)
    ("FIRELIGHT LOUNGE", 14420.0, 11600.0, True),  # quay, beside superyacht 3 (x 15100)
    ("HARBOR LOUNGE", 10000.0, 8000.0, True),    # harbour walkway, over the finger berths
    ("REGATTA LOUNGE", 6720.0, 7700.0, False),   # fixed landing, north corner
    ("SPINNAKER LOUNGE", 6720.0, 6900.0, False),  # fixed landing, west of the kiosk
]

FOOT_LONG = 720.0       # platform length along its long axis
FOOT_WIDE = 340.0       # platform width across
PLATFORM_H = 14.0
ROOM_TOP = 330.0        # clearance/claim height over the deck (light at +230)
MAX_SLOPE = 60.0        # deck samples across one pod must lie within this


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ own materials
def _node(mat, cls):
    return mel.create_material_expression(mat, cls, -400, -200)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.7, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded when a previous run already made it."""
    path = "%s/%s" % (GAME, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, GAME, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as ex:  # noqa: BLE001
        log("material %s: ISM flag not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def make_materials():
    """This job's own materials. Runs before anything is destroyed, so a failure here stops
    the run with the old pmyl2x_ build intact."""
    defs = {
        "teak": ((0.42, 0.27, 0.15), 0.75, 0.0, 0.0),
        "stone": ((0.55, 0.55, 0.53), 0.85, 0.0, 0.0),
        "darkmetal": ((0.08, 0.08, 0.09), 0.50, 0.80, 0.0),
        "cushion": ((0.88, 0.87, 0.84), 0.90, 0.0, 0.0),
        "navy": ((0.10, 0.16, 0.30), 0.85, 0.0, 0.0),
        "fire": ((1.00, 0.45, 0.12), 0.60, 0.0, 3.0),
        "lantern": ((1.00, 0.72, 0.38), 0.40, 0.0, 2.2),
        "glass": ((0.10, 0.14, 0.16), 0.10, 0.30, 0.0),
        "leaf": ((0.16, 0.34, 0.16), 0.90, 0.0, 0.0),
        "planter": ((0.30, 0.30, 0.32), 0.80, 0.0, 0.0),
        "signpanel": ((0.06, 0.07, 0.09), 0.50, 0.20, 0.0),
    }
    for key, (rgb, rough, metal, emit) in defs.items():
        M[key] = make_mat("M_Pmyl2x_" + key.title(), rgb, rough, metal, emit)
    PARTS.update({
        "platform": (CUBE, "teak"),
        "plinth": (CUBE, "stone"),
        "firebase": (CUBE, "stone"),
        "firerim": (CUBE, "darkmetal"),
        "firebed": (CUBE, "fire"),
        "fireglass": (CUBE, "glass"),
        "seatbase": (CUBE, "teak"),
        "seatback": (CUBE, "teak"),
        "seatarm": (CUBE, "teak"),
        "cushion": (CUBE, "cushion"),
        "pillow": (CUBE, "navy"),
        "sidetable": (CUBE, "stone"),
        "tablelantern": (CUBE, "lantern"),
        "bollard": (CUBE, "darkmetal"),
        "bollardhead": (CUBE, "lantern"),
        "pot": (CUBE, "planter"),
        "shrub": (SPHERE, "leaf"),
        "signpost": (CUBE, "darkmetal"),
        "signpanel": (CUBE, "signpanel"),
    })
    log("materials: %d own assets in %s" % (len(M), GAME))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh_path, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material."""
    sm = unreal.load_asset(mesh_path)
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


NO_SHADOW = ("fire", "lantern", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and point lights.
    flush() makes one ISM actor per part across all pods."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def mesh(self, key, x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=1.0, sz=1.0):
        if key not in PARTS:
            raise KeyError("part %r is not defined" % (key,))
        sm, mk = PARTS[key]
        self.q.setdefault((key, sm, mk), []).append(xform(x, y, z, yaw, pitch, 0.0, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 190, 120)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(label, mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, len(self.q), len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights = {}, [], []
        return n


_TEXT_N = [0]
_LIGHT_N = [0]


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (front is +x)."""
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
    """A small warm point light, no shadows."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y))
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


class Pod:
    """One lounge pod in world-axis cm. (dx, dy) are offsets from the pod centre; when
    along_x is false the pod's long axis runs along world y (dx/dy and w/d swap)."""

    def __init__(self, b, cx, cy, top, along_x):
        self.b, self.cx, self.cy, self.top, self.ax = b, cx, cy, top, along_x

    def _map(self, dx, dy, w, d):
        if self.ax:
            return self.cx + dx, self.cy + dy, w, d
        return self.cx + dy, self.cy + dx, d, w

    def box(self, key, dx, dy, z0, w, d, h):
        """A box part: (dx, dy) centre in local cm, z0 bottom above the platform top."""
        x, y, ww, dd = self._map(dx, dy, w, d)
        self.b.mesh(key, x, y, self.top + z0 + h / 2.0, 0.0, 0.0,
                    sx=ww / 100.0, sy=dd / 100.0, sz=h / 100.0)

    def ball(self, key, dx, dy, zc, r, sz=1.0):
        x, y, _, _ = self._map(dx, dy, 0.0, 0.0)
        s = 2.0 * r / 100.0
        self.b.mesh(key, x, y, self.top + zc, 0.0, 0.0, sx=s, sy=s, sz=s * sz)

    def cyl(self, key, dx, dy, z0, r, h):
        x, y, _, _ = self._map(dx, dy, 0.0, 0.0)
        self.b.mesh(key, x, y, self.top + z0 + h / 2.0, 0.0, 0.0,
                    sx=2.0 * r / 100.0, sy=2.0 * r / 100.0, sz=h / 100.0)


def build_sofa(p, dx, dy, face):
    """A lounge sofa centred at (dx, dy), facing face (+1 faces +dy, -1 faces -dy):
    teak base, backrest on the far side, arms, white cushion, two navy pillows."""
    w, d = 220.0, 80.0
    p.box("seatbase", dx, dy, 0.0, w, d, 38.0)
    p.box("seatback", dx, dy - face * (d / 2.0 - 10.0), 38.0, w, 20.0, 55.0)
    p.box("seatarm", dx - (w / 2.0 - 10.0), dy, 38.0, 20.0, d, 24.0)
    p.box("seatarm", dx + (w / 2.0 - 10.0), dy, 38.0, 20.0, d, 24.0)
    p.box("cushion", dx, dy, 38.0, w - 20.0, d - 16.0, 12.0)
    p.box("pillow", dx - 55.0, dy + face * 14.0, 50.0, 36.0, 14.0, 32.0)
    p.box("pillow", dx + 55.0, dy + face * 14.0, 50.0, 36.0, 14.0, 32.0)
    bump("sofas")


def build_chair(p, dx, dy, face):
    """A lounge chair centred at (dx, dy), facing face along dx (+1 faces +dx)."""
    p.box("seatbase", dx, dy, 0.0, 70.0, 70.0, 35.0)
    p.box("seatback", dx - face * 28.0, dy, 35.0, 14.0, 70.0, 50.0)
    p.box("cushion", dx, dy, 35.0, 58.0, 58.0, 10.0)
    bump("chairs")


def build_pod(b, name, cx, cy, deck, along_x):
    """One dockside lounge pod: teak platform, two sofas across a fire table, chairs,
    side tables with lanterns, planter, lantern bollards, lit name sign, point light."""
    top = deck + 0.5 + PLATFORM_H
    p = Pod(b, cx, cy, top, along_x)
    # teak deck platform (bottom 0.5 cm over the quay/landing deck: no flicker)
    if along_x:
        b.mesh("platform", cx, cy, deck + 0.5 + PLATFORM_H / 2.0, sx=FOOT_LONG / 100.0, sy=FOOT_WIDE / 100.0,
               sz=PLATFORM_H / 100.0)
    else:
        b.mesh("platform", cx, cy, deck + 0.5 + PLATFORM_H / 2.0, sx=FOOT_WIDE / 100.0,
               sy=FOOT_LONG / 100.0, sz=PLATFORM_H / 100.0)
    # fire table at the centre: stone base, dark rim, emissive fire bed, glass guards
    p.box("firebase", 0.0, 0.0, 0.0, 100.0, 100.0, 42.0)
    p.box("firerim", 0.0, 0.0, 42.0, 108.0, 108.0, 8.0)
    p.box("firebed", 0.0, 0.0, 50.0, 76.0, 76.0, 14.0)
    p.box("fireglass", 0.0, 52.0, 58.0, 100.0, 4.0, 30.0)
    p.box("fireglass", 0.0, -52.0, 58.0, 100.0, 4.0, 30.0)
    p.box("fireglass", 52.0, 0.0, 58.0, 4.0, 100.0, 30.0)
    p.box("fireglass", -52.0, 0.0, 58.0, 4.0, 100.0, 30.0)
    bump("fire tables")
    # sofas north and south of the fire, facing it
    build_sofa(p, 0.0, 125.0, -1)
    build_sofa(p, 0.0, -125.0, 1)
    # lounge chairs east and west of the fire, facing it
    build_chair(p, 255.0, 0.0, -1)
    build_chair(p, -255.0, 0.0, 1)
    # side tables with lanterns at the sofa ends
    for tx in (170.0, -170.0):
        for ty in (125.0, -125.0):
            p.box("sidetable", tx, ty, 0.0, 44.0, 44.0, 45.0)
            p.box("tablelantern", tx, ty, 45.0, 18.0, 18.0, 22.0)
    bump("side tables", 4)
    # planter with shrubs at the west end, lantern bollards at the east corners
    p.box("pot", -300.0, 110.0, 0.0, 110.0, 60.0, 45.0)
    p.ball("shrub", -320.0, 110.0, 75.0, 30.0)
    p.ball("shrub", -280.0, 110.0, 67.0, 22.0)
    for bx, by in ((310.0, 140.0), (310.0, -140.0)):
        p.box("bollard", bx, by, 0.0, 12.0, 12.0, 150.0)
        p.box("bollardhead", bx, by, 150.0, 22.0, 22.0, 26.0)
    # lit name sign on a low plinth at the east end, facing along the quay/walk
    p.box("plinth", 325.0, 30.0, 0.0, 60.0, 150.0, 55.0)
    p.box("signpanel", 325.0, 30.0, 55.0, 8.0, 140.0, 40.0)
    if along_x:
        sign_x, sign_y, sign_yaw = cx + 333.0, cy + 30.0, 0.0
    else:
        sign_x, sign_y, sign_yaw = cx + 30.0, cy + 333.0, 90.0
    _TEXT_N[0] += 1
    b.text("sign_%d_name" % _TEXT_N[0], name, sign_x, sign_y, top + 75.0, sign_yaw, 22,
           (255, 206, 150))
    # one warm shadowless light over the fire table
    _LIGHT_N[0] += 1
    b.light("light_%d" % _LIGHT_N[0], cx, cy, top + 230.0, 120, 950)
    bump("pods")
    return top


def footprint(cx, cy, along_x):
    """World-axis box of one pod platform."""
    if along_x:
        return cx - FOOT_LONG / 2.0, cx + FOOT_LONG / 2.0, cy - FOOT_WIDE / 2.0, cy + FOOT_WIDE / 2.0
    return cx - FOOT_WIDE / 2.0, cx + FOOT_WIDE / 2.0, cy - FOOT_LONG / 2.0, cy + FOOT_LONG / 2.0


def sample_points(cx, cy, along_x):
    """Five ground probes across one pod: centre and near corners."""
    if along_x:
        return [(cx, cy), (cx - 330.0, cy - 140.0), (cx + 330.0, cy - 140.0),
                (cx - 330.0, cy + 140.0), (cx + 330.0, cy + 140.0)]
    return [(cx, cy), (cx - 140.0, cy - 330.0), (cx - 140.0, cy + 330.0),
            (cx + 140.0, cy - 330.0), (cx + 140.0, cy + 330.0)]


def run():
    make_materials()
    # destroy only our own prefix, then build again (idempotent re-run)
    own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    log("removed %d existing %s* actors" % (len(own), P))
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()
    for name, cx, cy, along_x in CANDIDATES:
        tag = "%s at (%.0f, %.0f)" % (name, cx, cy)
        x0, x1, y0, y1 = footprint(cx, cy, along_x)
        grounds = [clear.ground(x, y) for x, y in sample_points(cx, cy, along_x)]
        if any(g is None for g in grounds):
            SKIPPED.append("%s: no ground" % tag)
            log("skip %s: no ground" % tag)
            continue
        if max(grounds) - min(grounds) > MAX_SLOPE:
            SKIPPED.append("%s: slope %.0f cm" % (tag, max(grounds) - min(grounds)))
            log("skip %s: slope %.0f cm" % (tag, max(grounds) - min(grounds)))
            continue
        deck = max(grounds)
        if not clear.is_clear(x0, x1, y0, y1, deck - 30.0, deck + ROOM_TOP, margin=10.0, what=tag):
            SKIPPED.append("%s: blocked" % tag)
            continue
        build_pod(b, name, cx, cy, deck, along_x)
        clear.claim(x0, x1, y0, y1, deck - 30.0, deck + ROOM_TOP)
        PLACES.append("%s at (%.0f, %.0f) deck %.0f" % (name, cx, cy, deck))
        log("placed %s at (%.0f, %.0f) deck %.0f" % (name, cx, cy, deck))
    n = b.flush()
    log("pods: %d placed, %d skipped; %d instanced pieces" % (len(PLACES), len(SKIPPED), n))
    for p in PLACES:
        log("  place: %s" % p)
    for s in SKIPPED:
        log("  skipped: %s" % s)


def main():
    try:
        run()
    except Exception:  # noqa: BLE001
        LOG.append(traceback.format_exc())
        print(traceback.format_exc())
    finally:
        path = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
        with open(path, "w") as fh:
            fh.write("\n".join(LOG) + "\n")
            fh.write("counts: %s\n" % (COUNT,))


if __name__ == "__main__":
    main()
