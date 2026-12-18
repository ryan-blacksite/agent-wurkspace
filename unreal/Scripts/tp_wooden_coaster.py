"""tp_wooden_coaster: a giant wooden coaster on a timber lattice (job 1172).

SWARM.md job table, row 1172, word for word:
"| 1172 | `tp_wooden_coaster` | Theme park plot `wooden`: a giant wooden coaster on a timber lattice: steep drops, a tunnel, a long twisting out-and-back. A `track` ride. | `tpwx_` | `City/Attractions/ThemePark/Wooden` | 1162 | open |"

Governing section (SWARM.md, "Everything works", Dec 17), word for word (the part that binds this job):
"**Rides:** every actor of one ride carries `ride:<id>` (id starts with your prefix). One WurkRideStation box where
you press E and get off, tagged `type:track`, `type:wheel`, `type:tower`, `type:cable` or `type:balloon` (add
`slide` on water slides). Path: point actors labelled `<prefix>trk_<ride>_<0000>`, tagged WurkRidePoint and `i:<n>`,
every 2-5 m (closer on curves; the point's roll is the track's bank), with `lift`, `launch:<km/h>` or `brake` on the
point where that segment starts. Cars, cabins and baskets: tagged WurkRideCar and `car:<n>`, `seat:<cm>` for seat
height."

What it builds and where (found at run time, nothing guessed in advance): ONE wooden coaster on the
theme_park site's `wooden` plot from unreal/Scripts/attractions_sites.json (job 1162; falls back to that
job's first theme-park candidate subdivided the same way when the json is missing): a new ground slab on
piles over the water, then a timber-lattice out-and-back loop about 680 m long - a 45 m lift hill, a 39 m
first drop, airtime hills, a banked 180-degree turnaround, S-curves on the return leg, a 50 m tunnel, a
brake run back into the station. The station ("TIMBER GIANT") is the tagged WurkRideStation (type:track);
the centreline is tagged WurkRidePoint actors every 3 m (roll = bank, `lift` at the lift base, `brake` at
the brake run); two four-car trains sit on the track as tagged WurkRideCar actors. Around it: a covered
queue, an entry arch, a snack kiosk, an exit plaza with seating, lamps, night lights and planting.

Safety: the ONLY actors ever destroyed are tpwx_ from a previous run of this script. Nothing existing is
moved, hidden, re-materialled or deleted. All materials are new, in /Game/City/Attractions/ThemePark/Wooden.
Every piece stands on this job's own slab (clear.ground is only used to find the seabed for the piles);
the plot box is checked with city_clear (allow_water: open-ocean site) and claimed before building.

Run in the live editor (PC session only):  py "Scripts/tp_wooden_coaster.py"
Log: tp_wooden_coaster.txt next to this script. Never saves. Safe to re-run (destroys only tpwx_* first).
Units are centimetres, z is up.
Model: Muse Spark 1.3
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402 -- import-safe (no Unreal calls at import)

P = "tpwx_"
FOLDER = "City/Attractions/ThemePark/Wooden"
GAME = "/Game/City/Attractions/ThemePark/Wooden"
RIDE = "tpwx_timber"
RIDE_TAG = "ride:" + RIDE
SITES_JSON = os.path.join(HERE, "attractions_sites.json")

WATER_Z = -3750.0            # bay / ocean water surface
PAD_ABOVE_WATER = 850.0      # slab top above the water (dry deck over the sea)
SLAB_T = 120.0               # slab thickness
INSET = 1200.0               # layout margin inside the plot
STEP = 300.0                 # route point spacing (contract: 2-5 m)
BENT_EVERY = 2               # a timber bent every 2nd point (6 m)
LIFT_TOP = 4600.0            # lift hill height over the pad (46 m: a giant)
RAIL_GAUGE = 160.0           # rail centre offset each side of the centreline
TIE_W = 300.0                # cross-tie width
MAX_LIGHTS = 12

COASTER_NAME = "TIMBER GIANT"
KIOSK_NAME = "TIMBER BITES"
TUNNEL_NAME = "ECHO TUNNEL"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# Fallback when attractions_sites.json is missing: job 1162's first theme-park
# candidate, subdivided exactly the way theme_plots() does it (4 columns, south
# row gate/midway/hyper/launch, north row wooden/inverted/wing/family).
FALLBACK_WOODEN = {"x0": -230000.0, "x1": -215000.0,
                   "y0": 50000.0, "y1": 80000.0, "z": WATER_Z}

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0}
MAT = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print("[tpwx] " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ materials (all own, this job's folder)
_pos = [0]


def _node(mat, cls):
    _pos[0] += 1
    return mel.create_material_expression(mat, cls, -1200 + (_pos[0] % 10) * 140, (_pos[0] // 10) * 120)


def _const3(mat, rgb):
    e = _node(mat, unreal.MaterialExpressionConstant3Vector)
    e.set_editor_property("constant", unreal.LinearColor(float(rgb[0]), float(rgb[1]), float(rgb[2]), 1.0))
    return e


def _const(mat, value):
    e = _node(mat, unreal.MaterialExpressionConstant)
    e.set_editor_property("r", float(value))
    return e


def make_mat(name, rgb, rough=0.8, metal=0.0, emit=0.0):
    """A flat material in this job's folder, loaded if a previous run made it."""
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
        log("material %s: used_with_instanced_static_meshes not set (%s)" % (name, ex))
    mel.connect_material_property(_const3(m, rgb), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(_const(m, rough), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(_const(m, metal), "", MP.MP_METALLIC)
    if emit:
        mel.connect_material_property(
            _const3(m, (rgb[0] * emit, rgb[1] * emit, rgb[2] * emit)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    specs = [
        ("wood", "M_Tpwx_Wood", (0.55, 0.42, 0.29), 0.9, 0.0, 0.0),        # weathered lattice timber
        ("wooddark", "M_Tpwx_WoodDark", (0.30, 0.24, 0.17), 0.95, 0.0, 0.0),  # ties, shadowed timber
        ("rail", "M_Tpwx_Rail", (0.50, 0.53, 0.56), 0.4, 0.9, 0.0),        # running rails
        ("steel", "M_Tpwx_Steel", (0.42, 0.44, 0.47), 0.45, 0.85, 0.0),    # queue rails, posts
        ("black", "M_Tpwx_Black", (0.05, 0.05, 0.06), 0.7, 0.1, 0.0),
        ("white", "M_Tpwx_White", (0.92, 0.92, 0.90), 0.6, 0.0, 0.0),
        ("red", "M_Tpwx_Red", (0.62, 0.14, 0.10), 0.6, 0.0, 0.0),          # train fronts, sign boards
        ("cream", "M_Tpwx_Cream", (0.88, 0.82, 0.68), 0.7, 0.0, 0.0),      # seat pads, awnings
        ("navy", "M_Tpwx_Navy", (0.10, 0.16, 0.30), 0.7, 0.0, 0.0),        # car bodies
        ("concrete", "M_Tpwx_Concrete", (0.60, 0.60, 0.58), 0.9, 0.0, 0.0),  # slab
        ("stone", "M_Tpwx_Stone", (0.55, 0.54, 0.51), 0.85, 0.0, 0.0),     # plaza, portals
        ("tunnel", "M_Tpwx_Tunnel", (0.16, 0.14, 0.13), 0.95, 0.0, 0.0),   # tunnel interior
        ("glass", "M_Tpwx_Glass", (0.45, 0.68, 0.70), 0.15, 0.2, 0.0),     # kiosk glazing
        ("leaf", "M_Tpwx_Leaf", (0.16, 0.42, 0.18), 0.9, 0.0, 0.0),
        ("soil", "M_Tpwx_Soil", (0.16, 0.12, 0.09), 1.0, 0.0, 0.0),
        ("glowwarm", "M_Tpwx_GlowWarm", (1.0, 0.72, 0.42), 0.5, 0.0, 2.2),
        ("bulb", "M_Tpwx_BulbWarm", (1.0, 0.80, 0.55), 0.4, 0.0, 3.0),
    ]
    for key, name, rgb, rough, metal, emit in specs:
        MAT[key] = make_mat(name, rgb, rough=rough, metal=metal, emit=emit)
        bump("materials_made")
    log("materials: %d made in %s" % (len(specs), GAME))


# ------------------------------------------------------------------ spawning helpers
def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


_sds = [None]
_flagged = set()


def add_ism(a, mesh, mat, transforms, shadow=True, world_space=True):
    """One InstancedStaticMeshComponent (one mesh, one material) on actor a."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log("mesh %s did not load: %s skipped" % (mesh, a.get_actor_label()))
        return None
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
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM
    for _m in comp.get_materials():
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log("  note: ISM usage not flagged on %s: %s" % (base.get_name(), e))
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, world_space)
    return comp


def ism_actor(label, mesh, mat, transforms, shadow=True, folder=FOLDER):
    """One actor carrying every instance of one mesh and material."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a tpwx_ actor to clean up
    a.set_folder_path(folder)
    add_ism(a, mesh, mat, transforms, shadow)
    return a


def set_tags(a, tags):
    """Actor tags (the ride contract: WurkRideStation, WurkRidePoint, WurkRideCar, ride:<id>)."""
    try:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])
    except Exception as e:  # noqa: BLE001
        log("  note: tags %s not set on %s: %s" % (tags, a.get_actor_label(), e))


def special_actor(label, parts, tags, x, y, z, folder=FOLDER):
    """One tagged actor at (x, y, z) carrying one ISM per queued part, instances in its own space
    (a ride car or the ride station: the runtime moves the whole actor as one piece)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(float(x), float(y), float(z)))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for (part, mesh, mk), ts in sorted(parts.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
        if not ts:
            continue
        shadow = not (mk and any(w in mk for w in ("bulb", "glow", "glass")))
        add_ism(a, mesh, MAT[mk] if mk else None, ts, shadow, world_space=False)
    set_tags(a, tags)
    return a


def point_actor(label, x, y, z, yaw, tags, roll=0.0, folder=FOLDER + "/Route"):
    """A bare tagged actor: one ride route point (WurkRidePoint, i:<n>, ride:<id>)."""
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(float(x), float(y), float(z)),
                                  unreal.Rotator(roll=float(roll), pitch=0.0, yaw=float(yaw)))
    a.set_actor_label(P + label)
    a.set_folder_path(folder)
    set_tags(a, tags)
    return a


# ------------------------------------------------------------------ batch, signs, lights
class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue.

    NOTE: box/cyl/ell take centre positions and full sizes (engine-centred 100 cm shapes),
    while Frame.box/boxc take bottom/top heights above the frame. They must not be mixed up.
    """

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.specials = []   # (label, parts queue, tags, (x, y, z)): one tagged actor
        self.points = []     # (label, (x, y, yaw, z, roll), tags): one tagged route point

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MAT:
            raise KeyError("material key %r is not made by build_materials" % mk)
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def rodbox(self, label, mk, ax, ay, az, bx, by, bz, w, h):
        """A box beam from world point a to world point b (rails, ledgers, braces)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or min(w, h) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.asin(max(-1.0, min(1.0, dz / ln))))
        self.box(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0,
                 ln, w, h, yaw, pitch, 0.0)

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def rodw(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (cables, rails, rods)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, r, yaw, pitch, 0.0)

    def text(self, label, text, x, y, z, yaw, size, rgb, tags=None):
        self.texts.append((label, text, x, y, z, yaw, size, rgb, tags))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.specials += other.specials
        self.points += other.points

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not (mk and any(w in mk for w in ("bulb", "glow", "glass")))
            ism_actor("%s_%s_%s" % (label, mk or "mesh", mesh.rsplit("/", 1)[-1]),
                      mesh, MAT[mk] if mk else None, ts, shadow)
            n += len(ts)
        for label, parts, tags, (x, y, z) in self.specials:
            special_actor(label, parts, tags, x, y, z)
        for label, (x, y, yaw, z, roll), tags in self.points:
            point_actor(label, x, y, z, yaw, tags, roll)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d tagged ride actors; %d route points; "
            "%d signs; %d lights" % (n, len(self.q), len(self.specials), len(self.points),
                                     len(self.texts), len(self.lights)))
        self.q, self.texts, self.lights, self.specials, self.points = {}, [], [], [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb, tags=None):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(float(x), float(y), float(z)),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=float(yaw)))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), 255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, e))
    if not _text_mat[1]:
        _text_mat[1] = True
        try:
            if eal.does_asset_exist("/Game/City/Storefronts/M_SF_Text"):
                _text_mat[0] = unreal.load_asset("/Game/City/Storefronts/M_SF_Text")
        except Exception:  # noqa: BLE001
            pass
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + "%s_%02d" % (label, SEQ["text"]))
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    if tags:
        set_tags(a, tags)
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(x), float(y), float(z)))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), 255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + "%s_%02d" % (label, SEQ["light"]))
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    box() takes bottom/top heights above the frame; boxc() takes a centre height."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0, tags=None):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb, tags)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def rodw(self, label, mk, alx, aly, az, blx, bly, bz, r):
        """A world-space rod between two points given in this frame (local z above oz)."""
        ax, ay = self.world(alx, aly)
        bx, by = self.world(blx, bly)
        self.b.rodw(label, mk, ax, ay, self.oz + az, bx, by, self.oz + bz, r)

    def rodboxw(self, label, mk, alx, aly, az, blx, bly, bz, w, h):
        """A world-space box beam between two points given in this frame."""
        ax, ay = self.world(alx, aly)
        bx, by = self.world(blx, bly)
        self.b.rodbox(label, mk, ax, ay, self.oz + az, bx, by, self.oz + bz, w, h)


# ------------------------------------------------------------------ track geometry
def _crp(p0, p1, p2, p3, t):
    """Catmull-Rom interpolation of one 2D component tuple."""
    t2, t3 = t * t, t * t * t
    out = []
    for a, b, c, d in zip(p0, p1, p2, p3):
        out.append(0.5 * (2.0 * b + (-a + c) * t +
                          (2.0 * a - 5.0 * b + 4.0 * c - d) * t2 +
                          (-a + 3.0 * b - 3.0 * c + d) * t3))
    return (out[0], out[1])


def catmull_chain(ctrl, subdiv=10):
    """Smooth plan polyline through control points (open chain)."""
    pts = [ctrl[0]]
    for i in range(len(ctrl) - 1):
        p0 = ctrl[max(i - 1, 0)]
        p1 = ctrl[i]
        p2 = ctrl[i + 1]
        p3 = ctrl[min(i + 2, len(ctrl) - 1)]
        for j in range(1, subdiv + 1):
            pts.append(_crp(p0, p1, p2, p3, j / float(subdiv)))
    return pts


def resample(poly, step):
    """Plan points along a polyline every `step` cm, plus the exact end."""
    out = [poly[0]]
    acc = 0.0
    for a, b in zip(poly, poly[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg <= 1e-9:
            continue
        t = step - acc
        while t <= seg:
            out.append((a[0] + (b[0] - a[0]) * t / seg, a[1] + (b[1] - a[1]) * t / seg))
            t += step
        acc = seg - (t - step)
    if math.hypot(out[-1][0] - poly[-1][0], out[-1][1] - poly[-1][1]) > 1.0:
        out.append(poly[-1])
    return out


def _cumdist(poly):
    s, out = 0.0, [0.0]
    for a, b in zip(poly, poly[1:]):
        s += math.hypot(b[0] - a[0], b[1] - a[1])
        out.append(s)
    return out


def height_profile(ctrl):
    """Arclength-parameterised smooth height through (lx, ly, z) controls (smoothstep per leg)."""
    plan = [(c[0], c[1]) for c in ctrl]
    ss = _cumdist(plan)
    total = ss[-1]
    return ss, [c[2] for c in ctrl], total


def height_at(ss, zs, s):
    s = max(0.0, min(ss[-1], s))
    for i in range(len(ss) - 1):
        if s <= ss[i + 1]:
            span = ss[i + 1] - ss[i]
            u = 0.0 if span <= 1e-9 else (s - ss[i]) / span
            e = u * u * (3.0 - 2.0 * u)
            return zs[i] + (zs[i + 1] - zs[i]) * e
    return zs[-1]


def unwrap(yaws):
    out, prev = [], None
    for y in yaws:
        if prev is None:
            out.append(y)
        else:
            while y - prev > 180.0:
                y -= 360.0
            while y - prev < -180.0:
                y += 360.0
            out.append(y)
        prev = out[-1]
    return out


def layout_loop():
    """The out-and-back centreline in plot-local cm: (lx, ly, z-over-pad) control points.

    Station south, lift hill up the west leg, first drop, airtime hills, a banked 180-degree
    turnaround at the far north end, S-curves down the east leg, a straight tunnel shot, a
    brake run curving back into the station. The last point closes on the first.
    """
    c = [
        (6300.0, 800.0, 150.0),     # 0 station
        (4500.0, 1800.0, 150.0),    # 1 ease off the platform onto the west leg
        (3000.0, 3500.0, 150.0),    # 2 join the west leg
        (3000.0, 5500.0, 150.0),    # 3 lift base (lift tag)
        (3000.0, 12500.0, LIFT_TOP),  # 4 lift top (46 m)
        (3000.0, 16500.0, 700.0),   # 5 first drop (39 m, steep)
        (3000.0, 19500.0, 1600.0),  # 6 airtime hill crest
        (3000.0, 22000.0, 600.0),   # 7 valley
        (3200.0, 24500.0, 900.0),   # 8 turnaround entry, starts banking
        (5500.0, 26200.0, 1100.0),  # 9 turnaround
        (8500.0, 26200.0, 1100.0),  # 10 turnaround
        (10200.0, 24500.0, 900.0),  # 11 turnaround exit
        (10800.0, 22000.0, 600.0),  # 12 valley on the east leg
        (10800.0, 19500.0, 1500.0),  # 13 airtime hill
        (10800.0, 17000.0, 600.0),  # 14 valley
        (9500.0, 14500.0, 900.0),   # 15 S-curve
        (9500.0, 12000.0, 1300.0),  # 16 S hill
        (10800.0, 9500.0, 600.0),   # 17 valley, tunnel portal in
        (10800.0, 3500.0, 600.0),   # 18 tunnel shot south, portal out
        (10000.0, 2000.0, 400.0),   # 19 brake run starts (brake tag)
        (8000.0, 1000.0, 150.0),    # 20 ease back to the platform
    ]
    return c


def build_loop(ctrl):
    """Resampled loop: [(lx, ly, z, yaw, roll, tunnel)] every STEP cm, plus lift/brake indices."""
    closed2d = [(c[0], c[1]) for c in ctrl] + [(ctrl[0][0], ctrl[0][1])]
    plan = resample(catmull_chain(closed2d, 10), STEP)
    ss, zs, total = height_profile(ctrl + [ctrl[0]])
    ps = _cumdist(plan)
    # map each resampled arclength onto control arclength by fraction of total length
    ctrl_total = ss[-1]
    pts = []
    for i, (sx, sy) in enumerate(plan):
        frac = ps[i] / ps[-1] if ps[-1] > 0 else 0.0
        z = height_at(ss, zs, frac * ctrl_total)
        pts.append([sx, sy, z])
    raw_yaw = []
    for i in range(len(pts)):
        p = pts[max(i - 1, 0)]
        q = pts[min(i + 1, len(pts) - 1)]
        raw_yaw.append(math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])))
    yaw = unwrap(raw_yaw)
    ds = total / max(len(pts) - 1, 1)
    rolls = []
    for i in range(len(pts)):
        a = yaw[max(i - 2, 0)]
        b = yaw[min(i + 2, len(pts) - 1)]
        rate = (b - a) / max(4.0 * ds / 100.0, 1.0)   # deg of heading change per metre
        rolls.append(max(-22.0, min(22.0, -rate * 10.0)))
    # smooth the bank so faceting does not whip the cars
    sm = []
    for i in range(len(rolls)):
        lo, hi = max(0, i - 2), min(len(rolls), i + 3)
        sm.append(sum(rolls[lo:hi]) / (hi - lo))
    n = len(pts)
    # lift base: first low point before the climb; brake start: tunnel-exit straight
    lift_i, brake_i = 0, 0
    best = None
    for i, p in enumerate(pts):
        d = math.hypot(p[0] - ctrl[3][0], p[1] - ctrl[3][1])
        if best is None or d < best[0]:
            best = (d, i)
    lift_i = best[1]
    best = None
    for i, p in enumerate(pts):
        if i < n * 0.5:
            continue
        d = math.hypot(p[0] - ctrl[19][0], p[1] - ctrl[19][1])
        if best is None or d < best[0]:
            best = (d, i)
    brake_i = best[1]
    def _segdist(px, py, ax, ay, bx, by):
        dx, dy = bx - ax, by - ay
        dd = dx * dx + dy * dy
        u = 0.0 if dd <= 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / dd))
        return math.hypot(px - (ax + u * dx), py - (ay + u * dy))

    t17, t18 = ctrl[17], ctrl[18]
    out = []
    for i, p in enumerate(pts):
        lx, ly, z = p
        tunnel = (i > n * 0.5 and _segdist(lx, ly, t17[0], t17[1], t18[0], t18[1]) < 900.0)
        out.append((lx, ly, z, yaw[i], sm[i], tunnel))
    return out, lift_i, brake_i


# ------------------------------------------------------------------ the plot
def load_plot():
    """The wooden plot rect from job 1162's sites file, else the documented fallback."""
    try:
        with open(SITES_JSON, "r", encoding="utf-8") as fh:
            sites = json.load(fh)
        w = sites["theme_park"]["plots"]["wooden"]
        plot = {"x0": float(w["x0"]), "x1": float(w["x1"]),
                "y0": float(w["y0"]), "y1": float(w["y1"]), "z": float(w.get("z", WATER_Z))}
        log("plot wooden from attractions_sites.json: "
            "(%.0f..%.0f, %.0f..%.0f) z %.0f" % (plot["x0"], plot["x1"], plot["y0"], plot["y1"], plot["z"]))
        return plot
    except Exception as e:  # noqa: BLE001
        log("sites json missing/unreadable (%s); using fallback plot" % e)
        return dict(FALLBACK_WOODEN)


def lat_pt(x, y, yaw, along, side):
    """World plan point `along` cm forward and `side` cm left of (x, y) heading yaw."""
    r = math.radians(yaw)
    fx, fy = math.cos(r), math.sin(r)
    return (x + fx * along - fy * side, y + fy * along + fx * side)


# ------------------------------------------------------------------ slab on piles
def build_slab(b, clear, plot, pad_top):
    """The plot's own ground: a concrete deck on piles down to the seabed, kerbed edge."""
    x0, y0 = plot["x0"] + 400.0, plot["y0"] + 400.0
    x1, y1 = plot["x1"] - 400.0, plot["y1"] - 400.0
    b.box("slab", "concrete", (x0 + x1) / 2.0, (y0 + y1) / 2.0, pad_top - SLAB_T / 2.0,
          x1 - x0, y1 - y0, SLAB_T)
    # kerb ring proud of the deck (south run leaves the entrance gap)
    b.box("kerb_n", "stone", (x0 + x1) / 2.0, y1 - 15.0, pad_top + 12.0, x1 - x0, 30.0, 50.0)
    b.box("kerb_w", "stone", x0 + 15.0, (y0 + y1) / 2.0, pad_top + 12.0, 30.0, y1 - y0, 50.0)
    b.box("kerb_e", "stone", x1 - 15.0, (y0 + y1) / 2.0, pad_top + 12.0, 30.0, y1 - y0, 50.0)
    gap = 1400.0
    cx = (x0 + x1) / 2.0
    b.box("kerb_s_w", "stone", (x0 + cx - gap / 2.0) / 2.0, y0 + 15.0, pad_top + 12.0,
          (cx - gap / 2.0) - x0, 30.0, 50.0)
    b.box("kerb_s_e", "stone", (cx + gap / 2.0 + x1) / 2.0, y0 + 15.0, pad_top + 12.0,
          x1 - (cx + gap / 2.0), 30.0, 50.0)
    # fascia apron hiding the deck edge, and piles to the seabed on a 30 m grid
    b.box("fascia_n", "concrete", (x0 + x1) / 2.0, y1 - 5.0, pad_top - SLAB_T - 150.0, x1 - x0, 40.0, 300.0)
    b.box("fascia_s", "concrete", (x0 + x1) / 2.0, y0 + 5.0, pad_top - SLAB_T - 150.0, x1 - x0, 40.0, 300.0)
    b.box("fascia_w", "concrete", x0 + 5.0, (y0 + y1) / 2.0, pad_top - SLAB_T - 150.0, 40.0, y1 - y0, 300.0)
    b.box("fascia_e", "concrete", x1 - 5.0, (y0 + y1) / 2.0, pad_top - SLAB_T - 150.0, 40.0, y1 - y0, 300.0)
    nx = max(2, int((x1 - x0) / 3000.0) + 1)
    ny = max(2, int((y1 - y0) / 3000.0) + 1)
    for ix in range(nx):
        for iy in range(ny):
            px = x0 + (x1 - x0) * ix / (nx - 1.0)
            py = y0 + (y1 - y0) * iy / (ny - 1.0)
            try:
                sea = clear.ground(px, py)
            except Exception:  # noqa: BLE001
                sea = None
            if sea is None or sea > WATER_Z - 200.0:
                sea = WATER_Z - 800.0
            b.cyl("pile", "concrete", px, py, (sea + pad_top - SLAB_T) / 2.0,
                  pad_top - SLAB_T - sea, 60.0)
    bump("piles", nx * ny)
    log("slab: deck %.0f x %.0f m at top %.0f, %d piles" % ((x1 - x0) / 100.0, (y1 - y0) / 100.0,
                                                            pad_top, nx * ny))


# ------------------------------------------------------------------ timber structure + track
def build_track(b, loop, ox, oy, pad_top, lift_i):
    """Ties, rails, stringers, timber bents, ledgers, braces and the lift walkway.

    loop entries are plot-local (lx, ly, z-over-pad, yaw, roll, tunnel). Rail top
    (world) is pad_top + z. Returns world lists (X, Y, Z, yaw).
    """
    n = len(loop)
    X = [ox + p[0] for p in loop]
    Y = [oy + p[1] for p in loop]
    Z = [pad_top + p[2] for p in loop]
    YW = [p[3] for p in loop]
    # ties (every point plus a mid tie) and running rails between consecutive points
    for i in range(n):
        j = (i + 1) % n
        b.box("tie", "wooddark", X[i], Y[i], Z[i] - 38.0, 60.0, TIE_W, 26.0, YW[i])
        mx, my = (X[i] + X[j]) / 2.0, (Y[i] + Y[j]) / 2.0
        b.box("tie", "wooddark", mx, my, (Z[i] + Z[j]) / 2.0 - 38.0, 60.0, TIE_W, 26.0,
              math.degrees(math.atan2(Y[j] - Y[i], X[j] - X[i])))
        for s in (-RAIL_GAUGE, RAIL_GAUGE):
            ax, ay = lat_pt(X[i], Y[i], YW[i], 0.0, s)
            bx, by = lat_pt(X[j], Y[j], YW[j], 0.0, s)
            b.rodbox("rail", "rail", ax, ay, Z[i] - 13.0, bx, by, Z[j] - 13.0, 20.0, 26.0)
            cx, cy = lat_pt(X[i], Y[i], YW[i], 0.0, s)
            dx, dy = lat_pt(X[j], Y[j], YW[j], 0.0, s)
            b.rodbox("stringer", "wood", cx, cy, Z[i] - 71.0, dx, dy, Z[j] - 71.0, 30.0, 40.0)
    bump("ties", 2 * n)
    bump("rail segments", 2 * n)
    # timber bents every BENT_EVERY points, with ledgers and braces between them
    bents = list(range(0, n, BENT_EVERY))
    cap_top = {}
    for bi, i in enumerate(bents):
        zl = loop[i][2]
        cap = zl - 91.0          # cap beam top (over pad)
        cap_top[i] = cap
        if zl - 121.0 >= 60.0:
            for s in (-170.0, 170.0):
                px, py = lat_pt(X[i], Y[i], YW[i], 0.0, s)
                b.box("bent_post", "wood", px, py, pad_top + (cap - 30.0) / 2.0, 34.0, 34.0, cap - 30.0,
                      YW[i])
                b.box("bent_foot", "concrete", px, py, pad_top + 12.0, 120.0, 120.0, 30.0, YW[i])
            b.box("bent_cap", "wood", X[i], Y[i], pad_top + cap - 15.0, 100.0, 500.0, 30.0, YW[i])
        else:
            b.box("bent_sill", "wood", X[i], Y[i], pad_top + (cap - 30.0) / 2.0, 100.0, 500.0,
                  max(cap - 30.0, 30.0), YW[i])
        bump("bents")
    for k in range(len(bents)):
        i, j = bents[k], bents[(k + 1) % len(bents)]
        for s in (-170.0, 170.0):
            ax, ay = lat_pt(X[i], Y[i], YW[i], 0.0, s)
            bx, by = lat_pt(X[j], Y[j], YW[j], 0.0, s)
            za = pad_top + cap_top[i] - 45.0
            zb = pad_top + cap_top[j] - 45.0
            b.rodbox("ledger", "wood", ax, ay, za, bx, by, zb, 30.0, 30.0)
            lo_a, hi_a = pad_top + 40.0, pad_top + cap_top[i] - 60.0
            lo_b, hi_b = pad_top + 40.0, pad_top + cap_top[j] - 60.0
            if hi_a - lo_a > 200.0 and hi_b - lo_b > 200.0:
                if (k % 2) == 0:
                    b.rodbox("brace", "wood", ax, ay, lo_a, bx, by, hi_b, 22.0, 22.0)
                else:
                    b.rodbox("brace", "wood", ax, ay, hi_a, bx, by, lo_b, 22.0, 22.0)
    # maintenance walkway with a handrail along the lift climb (lift base to the top)
    top_i = max(range(n), key=lambda k: loop[k][2])
    ids = list(range(lift_i, top_i + 1)) if top_i >= lift_i else []
    last_post = [None]
    for k in ids:
        wx, wy = lat_pt(X[k], Y[k], YW[k], 0.0, 260.0)
        b.box("walkway", "wooddark", wx, wy, Z[k] - 107.0, 340.0, 130.0, 14.0, YW[k])
        if k % 3 == 0:
            b.box("walkrail_post", "wood", wx, wy, Z[k] - 100.0 + 55.0, 12.0, 12.0, 110.0, YW[k])
            if last_post[0] is not None:
                px, py, pz = last_post[0]
                b.rodbox("walkrail", "wood", px, py, pz, wx, wy, Z[k] - 100.0 + 110.0, 10.0, 10.0)
            last_post[0] = (wx, wy, Z[k] - 100.0 + 110.0)
    bump("walkway planks", len(ids))
    log("track: %d points, loop %.0f m, lift top %.0f cm over pad" % (n, sum(
        math.hypot(X[(i + 1) % n] - X[i], Y[(i + 1) % n] - Y[i]) for i in range(n)) / 100.0,
        loop[top_i][2]))
    return X, Y, Z, YW


# ------------------------------------------------------------------ tunnel
def build_tunnel(b, f, loop, ids):
    """The tunnel: timber-lined tube over the flagged return-leg shot, stone portals.

    f is a Frame on the pad (world). ids are loop indices inside the tunnel.
    Walls sit 330 cm each side of the centreline (Frame.box has no side parameter,
    so they are placed from world points); the roof spans across the top.
    """
    for k in ids:
        lx, ly, z, yaw = loop[k][0], loop[k][1], loop[k][2], loop[k][3]
        cx, cy = f.world(lx, ly)
        for s in (-330.0, 330.0):
            wx, wy = lat_pt(cx, cy, f.yaw + yaw, 0.0, s)
            b.box("tun_wall", "tunnel", wx, wy, f.oz + z + 130.0, 340.0, 60.0, 580.0,
                  f.yaw + yaw)
        b.box("tun_roof", "tunnel", cx, cy, f.oz + z + 445.0, 340.0, 780.0, 50.0, f.yaw + yaw)
    bump("tunnel segments", len(ids))
    # stone ribs every 6th tunnel point and portals at both ends
    ribs = ids[::6]
    for k in ribs + [ids[0], ids[-1]]:
        lx, ly, z, yaw = loop[k][0], loop[k][1], loop[k][2], loop[k][3]
        cx, cy = f.world(lx, ly)
        yw = f.yaw + yaw
        for s in (-390.0, 390.0):
            wx, wy = lat_pt(cx, cy, yw, 0.0, s)
            b.box("tun_rib", "stone", wx, wy, f.oz + z - 160.0 + 320.0, 120.0, 100.0, 640.0, yw)
        b.box("tun_lintel", "stone", cx, cy, f.oz + z + 540.0, 120.0, 980.0, 120.0, yw)
    # portal signs face outward along the track
    for k, face in ((ids[0], -1.0), (ids[-1], 1.0)):
        lx, ly, z, yaw = loop[k][0], loop[k][1], loop[k][2], loop[k][3]
        cx, cy = f.world(lx, ly)
        yw = f.yaw + yaw
        sx, sy = lat_pt(cx, cy, yw, face * 80.0, 0.0)
        b.box("tun_sign", "red", sx, sy, f.oz + z + 540.0, 14.0, 700.0, 110.0, yw)
        b.text("tunsign", TUNNEL_NAME, sx, sy, f.oz + z + 540.0,
               yw + (180.0 if face < 0 else 0.0), 64.0, (255, 236, 205))
        b.light("tunlamp", sx, sy, f.oz + z + 380.0, 40.0, 900.0)
    # two lamps inside the tube
    for k in (ids[len(ids) // 3], ids[2 * len(ids) // 3]):
        lx, ly, z, yaw = loop[k][0], loop[k][1], loop[k][2], loop[k][3]
        cx, cy = f.world(lx, ly)
        b.box("tun_bulb", "bulb", cx, cy, f.oz + z + 380.0, 24.0, 24.0, 24.0, f.yaw + yaw)
    if ids:
        log("tunnel: %d tube segments over %.0f m, portals at both ends" % (
            len(ids), len(ids) * STEP / 100.0))


# ------------------------------------------------------------------ station
def build_station(b, wx, wy, pad_top, yaw, rail_top):
    """The boarding platform as ONE tagged actor (WurkRideStation, type:track, ride:<id>).

    (wx, wy) is the platform centre in the world, yaw the travel heading, rail_top the
    rail-top world z. Parts are queued in the actor's own space (origin at pad level
    under the platform centre, +x along travel). The track runs at local y -660.
    """
    b2 = Batch()
    sf = Frame(b2, 0.0, 0.0, 0.0, yaw)
    deck = rail_top - pad_top - 80.0               # deck top meets the car floors (80 below rail top)
    sf.box("st_deck", "concrete", 0.0, 0.0, 0.0, deck, 3800.0, 800.0)
    sf.box("st_edge", "white", 0.0, -380.0, deck, deck + 6.0, 3800.0, 40.0)
    for px in (-1500.0, 0.0, 1500.0):
        for py in (-250.0, 250.0):
            sf.box("st_post", "wood", px, py, deck, deck + 320.0, 20.0, 20.0)
    sf.box("st_roof", "white", 0.0, 0.0, deck + 320.0, deck + 344.0, 4000.0, 1500.0)
    for py in (-740.0, 740.0):
        sf.box("st_fascia", "red", 0.0, py, deck + 284.0, deck + 344.0, 4000.0, 30.0)
    # sign board over the back wall, facing the track (-y local)
    for px in (-1000.0, 1000.0):
        sf.box("st_signpost", "black", px, 350.0, deck, deck + 300.0, 14.0, 14.0)
    sf.box("st_sign", "red", 0.0, 348.0, deck + 180.0, deck + 300.0, 2400.0, 16.0)
    # NOTE: signs are world actors, so they go on the world batch, not in the
    # actor-local parts (the par_balloon_field ride-station precedent).
    for txt, dz, size, rgb in ((COASTER_NAME, deck + 240.0, 90.0, (255, 236, 205)),
                               ("WOODEN OUT-AND-BACK", deck + 196.0, 44.0, (230, 225, 210))):
        tx, ty = rel(wx, wy, yaw, 0.0, 338.0)
        b.text("st_sign", txt, tx, ty, pad_top + dz, yaw - 90.0, size, rgb)
    # operator booth at the south end of the deck
    bf = sf.sub(-1600.0, 150.0)
    bf.box("st_booth", "wood", 0.0, 0.0, deck, deck + 110.0, 220.0, 220.0)
    bf.box("st_booth_glass", "glass", 0.0, -100.0, deck + 110.0, deck + 190.0, 200.0, 12.0)
    bf.box("st_booth_roof", "black", 0.0, 0.0, deck + 190.0, deck + 206.0, 300.0, 300.0)
    # benches on the deck (steel and stone, no browns on furniture)
    for px in (-600.0, 600.0):
        sf.box("st_bench_leg", "black", px - 70.0, 200.0, deck, deck + 45.0, 12.0, 60.0)
        sf.box("st_bench_leg", "black", px + 70.0, 200.0, deck, deck + 45.0, 12.0, 60.0)
        sf.box("st_bench_seat", "concrete", px, 200.0, deck + 45.0, deck + 57.0, 200.0, 70.0)
        sf.box("st_bench_back", "concrete", px, 232.0, deck + 57.0, deck + 117.0, 200.0, 14.0)
    bump("station benches", 2)
    b.specials.append(("station", b2.q, ["WurkRideStation", "type:track", RIDE_TAG],
                       (wx, wy, pad_top)))
    bump("ride stations", 1)
    log("station: %s platform %.0f m, deck meets rail top" % (COASTER_NAME, 38.0))


# ------------------------------------------------------------------ trains
def build_car(b2, t, tag, lead):
    """One open coaster car in actor-local space (origin at rail top, +x forward)."""
    b2.box("car_%s_chassis" % tag, "black", 0.0, 0.0, 30.0, 60.0, 480.0, 200.0)
    for sx in (-150.0, 150.0):
        for sy in (-95.0, 95.0):
            b2.ell("car_%s_wheel" % tag, "black", sx, sy, 28.0, 30.0, 14.0, 30.0)
    b2.box("car_%s_floor" % tag, "navy", 0.0, 0.0, 60.0, 80.0, 480.0, 210.0)
    for sy in (-97.0, 97.0):
        b2.box("car_%s_wall" % tag, "navy", 0.0, sy, 80.0, 150.0, 480.0, 16.0)
    nose = "red" if lead else "navy"
    b2.box("car_%s_nose" % tag, nose, 232.0, 0.0, 80.0, 150.0, 16.0, 210.0)
    b2.box("car_%s_tail" % tag, "navy", -232.0, 0.0, 80.0, 150.0, 16.0, 210.0)
    for sy in (-97.0, 97.0):
        b2.box("car_%s_stripe" % tag, "red", 0.0, sy, 128.0, 140.0, 480.0, 4.0)
    for rx in (-110.0, 90.0):
        b2.box("car_%s_seat" % tag, "cream", rx, 0.0, 85.0, 110.0, 150.0, 180.0)
        b2.box("car_%s_back" % tag, "cream", rx - 80.0, 0.0, 110.0, 180.0, 20.0, 180.0)
        b2.box("car_%s_bar" % tag, "steel", rx + 60.0, 0.0, 146.0, 154.0, 8.0, 170.0)
    bump("car rows", 2)


def build_cars(b, X, Y, Z, YW, st_i, brake_i):
    """Two four-car trains as tagged WurkRideCar actors (seat:110), staged to board."""
    n = len(X)
    starts = [((st_i - 2) % n, 0), ((brake_i + 2) % n, 1)]
    carnum = 0
    for start, t in starts:
        for k in range(4):
            i = (start - 2 * k) % n
            b2 = Batch()
            cf = Frame(b2, 0.0, 0.0, 0.0, YW[i])
            build_car(cf, t, "t%d_%d" % (t, k), lead=(k == 0))
            tags = ["WurkRideCar", RIDE_TAG, "car:%d" % carnum, "seat:110"]
            b.specials.append(("train%d_car%d" % (t, k), b2.q, tags, (X[i], Y[i], Z[i])))
            carnum += 1
    bump("ride cars", carnum)
    log("trains: 2 trains x 4 cars (%d tagged WurkRideCar actors, seat:110)" % carnum)


# ------------------------------------------------------------------ ride route points
def build_points(b, X, Y, Z, YW, rolls, lift_i, brake_i):
    """One WurkRidePoint actor per centreline sample (roll = bank), lift/brake tags set."""
    n = len(X)
    for i in range(n):
        yaw = ((YW[i] + 180.0) % 360.0) - 180.0
        tags = ["WurkRidePoint", "i:%d" % i, RIDE_TAG]
        if i == lift_i:
            tags.append("lift")
        if i == brake_i:
            tags.append("brake")
        b.points.append(("trk_%s_%04d" % (RIDE, i), (X[i], Y[i], yaw, Z[i], rolls[i]), tags))
    bump("route points", n)
    log("route: %d WurkRidePoint actors every %.0f cm (lift at i=%d, brake at i=%d)" % (
        n, STEP, lift_i, brake_i))


# ------------------------------------------------------------------ grounds: arch, queue, plaza, kiosk, fence, planting
def leaf_tree(f, lx, ly, variant=0):
    """A small leafy tree in a stone planter (own materials only)."""
    f.box("plant_base", "stone", lx, ly, 0.0, 60.0, 300.0, 300.0)
    f.box("plant_soil", "soil", lx, ly, 56.0, 68.0, 260.0, 260.0)
    f.cyl("plant_trunk", "wooddark", lx, ly, 68.0, 288.0, 14.0)
    f.ell("plant_leaf", "leaf", lx, ly, 330.0, 150.0, 150.0, 120.0)
    f.ell("plant_leaf2", "leaf", lx + (60.0 if variant % 2 else -60.0), ly + 40.0, 260.0,
          100.0, 100.0, 80.0)
    bump("trees")


def lamp_post(f, lx, ly, with_light=True, tag="lamp"):
    """A black lamp post with a warm bulb; optionally a real point light."""
    f.cyl("lamp_post", "black", lx, ly, 0.0, 420.0, 7.0)
    f.box("lamp_arm", "black", lx, ly + 40.0, 408.0, 420.0, 100.0, 8.0)
    f.ell("lamp_bulb", "bulb", lx, ly + 80.0, 396.0, 12.0, 12.0, 16.0)
    if with_light:
        f.light(tag, lx, ly + 80.0, 380.0, 45.0, 1400.0)
    bump("lamp posts")


def bench(f, lx, ly, yaw=0.0):
    """A bench: black steel legs, stone slats (no browns on furniture)."""
    sf = f.sub(lx, ly, yaw)
    for sx in (-70.0, 70.0):
        sf.box("bench_leg", "black", sx, 0.0, 0.0, 45.0, 12.0, 60.0)
    sf.box("bench_seat", "concrete", 0.0, 0.0, 45.0, 57.0, 200.0, 70.0)
    sf.box("bench_back", "concrete", 0.0, 32.0, 57.0, 117.0, 200.0, 14.0)
    bump("benches")


def build_ground(b, f, plot):
    """Everything around the track: entry arch, queue, plaza, kiosk, fence, planting, lamps.

    f is a Frame on the pad at the plot's work-area corner. Design coordinates below are in
    the 12600 x 27600 cm design sheet and are mapped onto this plot's work area, so a
    differently-sized wooden plot still holds the whole layout.
    """
    W = (plot["x1"] - plot["x0"]) - 2.0 * INSET
    D = (plot["y1"] - plot["y0"]) - 2.0 * INSET

    def LX(x):
        return x / 12600.0 * W

    def LY(y):
        return y / 27600.0 * D

    pad = f.oz
    # -- entry arch on the south fence line (guests arrive from the gate plot, south) --
    ax, ay = LX(6300.0), LY(-500.0)
    for sx in (-700.0, 700.0):
        f.box("arch_pylon", "stone", ax + sx, ay, 0.0, 600.0, 130.0, 130.0)
        f.box("arch_cap", "black", ax + sx, ay, 600.0, 630.0, 150.0, 150.0)
        f.ell("arch_bulb", "bulb", ax + sx, ay, 650.0, 12.0, 12.0, 16.0)
    f.box("arch_beam", "wood", ax, ay, 560.0, 680.0, 1660.0, 90.0)
    f.box("arch_board", "red", ax, ay - 52.0, 380.0, 500.0, 1400.0, 14.0)
    f.text("arch_name", COASTER_NAME, ax, ay - 60.0, 440.0, 90.0, (255, 236, 205), yaw=270.0)
    f.text("arch_sub", "GIANTS OF TIMBER • EST. 2026", ax, ay - 60.0, 402.0, 34.0, (230, 225, 210),
           yaw=270.0)
    f.light("arch_light_w", ax - 700.0, ay, 660.0, 40.0, 1000.0)
    f.light("arch_light_e", ax + 700.0, ay, 660.0, 40.0, 1000.0)
    # -- stone walkway from the arch to the queue entry --
    wx0, wy0 = f.world(LX(6300.0), LY(-350.0))
    wx1, wy1 = f.world(LX(7300.0), LY(-300.0))
    b.rodbox("walk", "stone", wx0, wy0, pad + 4.0, wx1, wy1, pad + 4.0, 420.0, 8.0)
    # -- queue: three switchback lanes east of the station --
    lanes = [LX(7100.0), LX(7300.0), LX(7500.0)]
    qy0, qy1 = LY(-300.0), LY(1300.0)
    for lx in lanes:
        for k in range(5):
            py = qy0 + (qy1 - qy0) * k / 4.0
            f.box("queue_post", "steel", lx, py, 0.0, 105.0, 10.0, 10.0)
        for h in (55.0, 100.0):
            for k in range(4):
                p0 = qy0 + (qy1 - qy0) * k / 4.0
                p1 = qy0 + (qy1 - qy0) * (k + 1) / 4.0
                f.rodboxw("queue_rail", "steel", lx, p0, h, lx, p1, h, 8.0, 8.0)
    for qy in (qy0, qy1):
        f.rodboxw("queue_rail", "steel", lanes[0], qy, 100.0, lanes[-1], qy, 100.0, 8.0, 8.0)
        f.rodboxw("queue_rail", "steel", lanes[0], qy, 55.0, lanes[-1], qy, 55.0, 8.0, 8.0)
    f.box("queue_sign_post", "black", lanes[1] - 150.0, qy0 - 120.0, 0.0, 260.0, 12.0, 12.0)
    f.box("queue_sign_post", "black", lanes[1] + 150.0, qy0 - 120.0, 0.0, 260.0, 12.0, 12.0)
    f.box("queue_sign", "red", lanes[1], qy0 - 120.0, 200.0, 300.0, 420.0, 12.0)
    f.text("queuesign", "QUEUE • 45 MIN", lanes[1], qy0 - 128.0, 250.0, 40.0, (255, 236, 205),
           yaw=270.0)
    lamp_post(f, LX(7700.0), LY(-300.0), True, "queuelamp")
    # -- plaza slab south-east of the queue --
    px0, px1, py0, py1 = LX(7800.0), LX(10800.0), LY(-600.0), LY(800.0)
    b.box("plaza", "stone", (2 * f.ox + px0 + px1) / 2.0, (2 * f.oy + py0 + py1) / 2.0,
          pad + 5.0, px1 - px0, py1 - py0, 10.0)
    # -- snack kiosk on the plaza --
    kx, ky = LX(9300.0), LY(100.0)
    kf = f.sub(kx, ky, 0.0)
    kf.box("kiosk_deck", "stone", 0.0, 0.0, 10.0, 28.0, 1200.0, 900.0)
    k2 = kf.sub(0.0, 0.0, 0.0, z=28.0)
    for sx in (-500.0, 500.0):
        for sy in (-350.0, 350.0):
            k2.box("kiosk_post", "black", sx, sy, 0.0, 300.0, 16.0, 16.0)
    k2.box("kiosk_roof", "cream", 0.0, 0.0, 300.0, 320.0, 1300.0, 1000.0)
    k2.box("kiosk_trim", "red", 0.0, -495.0, 280.0, 320.0, 1300.0, 14.0)
    k2.box("kiosk_counter", "steel", 0.0, -280.0, 0.0, 104.0, 1000.0, 70.0)
    k2.box("kiosk_ctop", "white", 0.0, -280.0, 104.0, 116.0, 1060.0, 100.0)
    k2.box("kiosk_back", "steel", 0.0, 320.0, 0.0, 250.0, 1000.0, 40.0)
    k2.box("kiosk_glass", "glass", 0.0, 200.0, 120.0, 250.0, 900.0, 12.0)
    k2.box("kiosk_menu", "black", -300.0, -320.0, 150.0, 250.0, 300.0, 10.0)
    k2.text("kiosksign", KIOSK_NAME, 0.0, -350.0, 250.0, 44.0, (255, 236, 205), yaw=270.0)
    k2.text("kioskmenu", "BITES • DRINKS", -300.0, -327.0, 200.0, 30.0, (230, 225, 210), yaw=270.0)
    k2.light("kiosklight", 0.0, 0.0, 280.0, 50.0, 1200.0)
    for sx in (-350.0, 350.0):
        k2.cyl("kiosk_stool_post", "steel", sx, -480.0, -18.0, 32.0, 3.5)
        k2.cyl("kiosk_stool", "navy", sx, -480.0, 38.0, 12.0, 24.0)
    bump("kiosks", 1)
    # -- benches, planters and lamps round the plaza --
    bench(f, LX(8200.0), LY(-350.0), yaw=90.0)
    bench(f, LX(10200.0), LY(-350.0), yaw=90.0)
    bench(f, LX(8200.0), LY(600.0), yaw=90.0)
    bench(f, LX(10200.0), LY(600.0), yaw=90.0)
    for i, (tx, ty) in enumerate(((8000.0, -450.0), (10600.0, -450.0), (8000.0, 650.0),
                                  (10600.0, 650.0), (6600.0, 1500.0), (5600.0, -200.0))):
        leaf_tree(f, LX(tx), LY(ty), variant=i)
    lamp_post(f, LX(8000.0), LY(-600.0), True, "plazalamp")
    lamp_post(f, LX(10600.0), LY(800.0), True, "plazalamp")
    lamp_post(f, LX(6600.0), LY(1600.0), False)
    lamp_post(f, LX(10200.0), LY(1300.0), False)
    # -- perimeter fence with the south entrance gap at the arch --
    fx0, fx1, fy0, fy1 = LX(-500.0), LX(13100.0), LY(-500.0), LY(28100.0)
    gap0, gap1 = LX(5600.0), LX(7000.0)
    runs = [((fx0, fy0), (gap0, fy0)), ((gap1, fy0), (fx1, fy0)),
            ((fx0, fy1), (fx1, fy1)), ((fx0, fy0), (fx0, fy1)), ((fx1, fy0), (fx1, fy1))]
    for (ax0, ay0), (ax1, ay1) in runs:
        ln = math.hypot(ax1 - ax0, ay1 - ay0)
        nposts = max(2, int(ln / 600.0) + 1)
        for k in range(nposts):
            px = ax0 + (ax1 - ax0) * k / (nposts - 1.0)
            py = ay0 + (ay1 - ay0) * k / (nposts - 1.0)
            wx, wy = f.world(px, py)
            b.box("fence_post", "wood", wx, wy, pad + 60.0, 16.0, 16.0, 120.0)
        for h in (60.0, 105.0):
            w0x, w0y = f.world(ax0, ay0)
            w1x, w1y = f.world(ax1, ay1)
            b.rodbox("fence_rail", "wood", w0x, w0y, pad + h, w1x, w1y, pad + h, 9.0, 9.0)
    bump("fence runs", len(runs))
    log("grounds: arch, 3-lane queue, plaza, kiosk, %d trees, fence with entry gap" % 6)


# ------------------------------------------------------------------ run
def station_index(loop, ux, uy, W, D):
    """Loop index nearest design point (ux, uy in design cm)."""
    best = None
    for i, p in enumerate(loop):
        d = math.hypot(p[0] - ux / 12600.0 * W, p[1] - uy / 27600.0 * D)
        if best is None or d < best[0]:
            best = (d, i)
    return best[1]


def run():
    build_materials()             # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log("removed %d old %s* actors (no other actor touched)" % (len(gone), P))

    plot = load_plot()
    pad_top = plot["z"] + PAD_ABOVE_WATER if plot["z"] < WATER_Z + 200.0 else plot["z"] + 100.0
    log("pad top %.0f (plot z %.0f)" % (pad_top, plot["z"]))

    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)   # open-ocean site
    if not clear.is_clear(plot["x0"], plot["x1"], plot["y0"], plot["y1"],
                           plot["z"] - 2000.0, pad_top + LIFT_TOP + 800.0,
                           what="wooden plot"):
        log("ERROR: wooden plot not clear; nothing built")
        return
    clear.claim(plot["x0"], plot["x1"], plot["y0"], plot["y1"],
                plot["z"] - 2000.0, pad_top + LIFT_TOP + 800.0)

    W = (plot["x1"] - plot["x0"]) - 2.0 * INSET
    D = (plot["y1"] - plot["y0"]) - 2.0 * INSET
    if W < 9000.0 or D < 20000.0:
        log("ERROR: wooden plot work area %.0f x %.0f m too small for the layout; nothing built"
            % (W / 100.0, D / 100.0))
        return
    ox, oy = plot["x0"] + INSET, plot["y0"] + INSET
    ctrl = [(x / 12600.0 * W, y / 27600.0 * D, z) for (x, y, z) in layout_loop()]
    loop, lift_i, brake_i = build_loop(ctrl)
    rolls = [p[4] for p in loop]
    n = len(loop)
    log("loop: %d points, lift i=%d, brake i=%d" % (n, lift_i, brake_i))

    b = Batch()
    build_slab(b, clear, plot, pad_top)
    f = Frame(b, ox, oy, pad_top, 0.0)
    X, Y, Z, YW = build_track(b, loop, ox, oy, pad_top, lift_i)
    tun_ids = [i for i in range(n) if loop[i][5]]
    if tun_ids:
        build_tunnel(b, f, loop, tun_ids)
    else:
        log("WARNING: no tunnel points flagged; tunnel skipped")
    st_i = station_index(loop, 6300.0, 800.0, W, D)
    st_yaw = YW[st_i]
    scx, scy = lat_pt(X[st_i], Y[st_i], st_yaw, 0.0, 660.0)
    build_station(b, scx, scy, pad_top, st_yaw, Z[st_i])
    # station lamp posts in the world batch (the station actor carries the deck)
    for sgn, tag in ((-1700.0, "stlight_a"), (1700.0, "stlight_b")):
        lx, ly = lat_pt(scx, scy, st_yaw, sgn, 1200.0)
        b.cyl("st_lamppost", "black", lx, ly, pad_top + 210.0, 420.0, 7.0)
        b.ell("st_lampbulb", "bulb", lx, ly, pad_top + 430.0, 12.0, 12.0, 16.0)
        b.light(tag, lx, ly, pad_top + 410.0, 45.0, 1400.0)
    build_cars(b, X, Y, Z, YW, st_i, brake_i)
    build_points(b, X, Y, Z, YW, rolls, lift_i, brake_i)
    build_ground(b, f, plot)
    b.flush()
    log("done: %s on plot (%.0f..%.0f, %.0f..%.0f), counts %s" % (
        COASTER_NAME, plot["x0"], plot["x1"], plot["y0"], plot["y1"], COUNT))
    log("spots not clear: %d" % clear.skipped)


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-2000:]))
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
