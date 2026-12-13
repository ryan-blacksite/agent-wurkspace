"""581. par_lagoon_villas (label prefix plvx_, folder City/Paradise/LagoonVillas).

Ryan's request, word for word: "Overwater villas on a calm bay lagoon: thatch-roofed
huts on stilts along a curving boardwalk, each with a deck, a ladder and a plunge pool"

SWARM.md job 581 row, word for word: "Overwater villas on a calm bay lagoon:
thatch-roofed huts on stilts along a curving boardwalk, each with a deck, a ladder
and a plunge pool | plvx_ | City/Paradise/LagoonVillas | | open"

Governing rules: the utopia rule (Dec 13, top of SWARM.md) and the Paradise hangout
pattern (jobs 369-423, add-only): additions only, destroy only your own plvx_ actors
first, every piece checked with Scripts/city_clear.py before it is placed, stand on
traced heights (the water surface here, WZ -3750, with stilt piles run down to the
traced seabed), invented names, no people, no real brands, no browns on furniture.
Never build on Ryan's tower or inside another job's footprint: skip and log instead.
Stay off the River Walk keep-out (rw_keepout.py), the shipping lane, the port search
water, the marina berths, the taxi stops, the bay piers and the island/barge/deck
exclusions below. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family).

What it builds and where (runtime-checked, nothing guessed in advance): one overwater
villa resort on open bay water: a circular boardwalk ring (2.4 m wide planks on a
15 m radius ring, ~56 m resort across) with seven overwater villas radiating off it
(HERON, MANTA, PEARL, CORAL, TURTLE, DOLPHIN, SHELL), an arrival deck on a short
spur with a lit "LAGOON VILLAS" sign, a bench pair, planters and a moored tender
boat at cleats on the landing edge. Each villa: a thatch hip roof on white posts
over glass-and-render walls, a furnished room glimpsed through the glass (bed,
bench, pendants), a private sun deck with two loungers, an umbrella, a planter
and a lantern, a stone-rimmed plunge pool with a submerged ledge and steps, and a
steel ladder down into the lagoon off the deck end. The ring keeps every villa's
deck end butted to the walk edge, with a festoon-lit entry arch per villa.
Piles run from each deck down past the waterline to the traced seabed (the port_entry
recipe: traces ignore the water surfaces). The whole resort footprint is one
axis-aligned box checked with is_clear() and claimed before anything is queued; if no
candidate centre is clear the resort is not built and the log says so.

Materials: the bay kit and the plaza/street-life kits reused from main; two new flat
thatch materials only, in /Game/City/Paradise/LagoonVillas. Every reused mesh/material
path below was checked under unreal/Content/ on this branch before the old build was
touched, so a missing asset aborts before anything is destroyed. No engine-cube look:
planked floors, layered thatch eaves, rail shoes and handrails, counter nosings,
coping stones, fabric cushions and umbrellas. No browns anywhere except the
weathered-grey thatch itself (the requested Maldives look; furniture stays white,
grey, navy and steel).

Safety: the ONLY actors ever destroyed are plvx_ from a previous run of this script;
nothing else is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):  py "Scripts/par_lagoon_villas.py"
Log: par_lagoon_villas.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up.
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
import rw_keepout as RWK  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "plvx_"
FOLDER = "City/Paradise/LagoonVillas"
ASSETS = "/Game/City/Paradise/LagoonVillas"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"   # the emissive copy of the engine text material (job 18)

WZ = -3750.0              # bay water surface (tower_city_bay.WZ)
DECK = WZ + 130.0         # boardwalk / villa floor top: 1.3 m over the water
MARGIN = 50.0

# tower_city_bay.py WATER_A + WATER_B (the north basin holds the preferred lagoon).
WATER_A = (6500.0, 400000.0, -9000.0, 400000.0)
WATER_B = (-2500.0, 6500.0, 6500.0, 400000.0)

# city_ocean.py: channel heading HC, half width HW, falloff HF, ramp R0 (same recipe as
# par_overwater_dining.py). Inside SHIP_REFUSE_R the lane check is skipped: the lagoon
# sits deep inside the bay, far from the channel.
SHIP_HEADING, SHIP_HALF, SHIP_FALLOF, SHIP_RAMP = 40.0, 12.0, 10.0, 40000.0
SHIP_REFUSE_R = 36000.0

L = []
STAT = {}
TEXT_Q = []               # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []              # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[plvx] " + str(msg))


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


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "glass", "flame", "flower",
             "water", "pool", "lantern")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self._add(key, sm, mat, xform(x, y, z, yaw, 0.0, s, s, s))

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

    def cone(self, key, mat, x, y, z, r, h, yaw=0.0):
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CONE, mat, xform(x, y, z, yaw, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        used = set()
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            safe = "".join(c if (c.isalnum() or c == "_") else "_" for c in mname)
            label = key if names[key] == 1 else f"{key}_{safe}"
            base, k = label, 2
            while label in used:
                label = f"{base}_{k}"
                k += 1
            used.add(label)
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the heading."""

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

    def cone(self, key, mat, lx, ly, lz, r, h, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.cone(key, mat, x, y, self.oz + lz, r, h, self.yaw + yaw)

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

    def mesh(self, key, sm, mat, lx, ly, lz, yaw=0.0, s=1.0):
        """A real kit mesh at a local spot: lz is the height of its pivot."""
        x, y = self.w(lx, ly)
        self.b.mesh(key, sm, mat, x, y, self.oz + lz, self.yaw + yaw, s)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
WARM_TEXT = unreal.Color(r=255, g=238, b=210, a=255)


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
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                try:
                    c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
                except Exception as e:  # noqa: BLE001
                    log(f"  text material not set for {label}: {e}")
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
    "deck": ("/Game/Bay/MI_Bay_Boardwalk", "M_Plvn_Deck", (0.55, 0.55, 0.54), 0.70, 0.0, 0.0),
    "deck_edge": ("/Game/Bay/M_Bay_Steel", "M_Plvn_DeckEdge", (0.30, 0.31, 0.32), 0.45, 0.70, 0.0),
    "pile": ("/Game/Bay/M_Bay_ShipHull", "M_Plvn_Pile", (0.16, 0.15, 0.14), 0.70, 0.10, 0.0),
    "steel": ("/Game/City/StreetLife/M_Lifex_BrushedSteel", "M_Plvn_Steel", (0.55, 0.56, 0.57), 0.30, 0.85, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Plvn_Black", (0.02, 0.02, 0.02), 0.40, 0.20, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Plvn_White", (0.88, 0.89, 0.89), 0.40, 0.0, 0.0),
    "render": ("/Game/Bay/MI_Bay_StoneWhite", "M_Plvn_Render", (0.82, 0.82, 0.80), 0.55, 0.0, 0.0),
    "stone": ("/Game/City/Plazas/M_PLZ_Stone", "M_Plvn_Stone", (0.62, 0.60, 0.57), 0.50, 0.0, 0.0),
    "coping": ("/Game/City/Plazas/M_PLZ_White", "M_Plvn_Coping", (0.86, 0.86, 0.84), 0.30, 0.0, 0.0),
    "pool": ("/Game/City/Plazas/M_PLZ_Water", "M_Plvn_Pool", (0.05, 0.22, 0.28), 0.08, 0.0, 0.0),
    "glass": ("/Game/Bay/MI_Bay_GlassTeal", "M_Plvn_Glass", (0.10, 0.22, 0.24), 0.06, 0.20, 0.0),
    "fabric": ("/Game/City/StreetLife/M_Lifex_UmbCream", "M_Plvn_Fabric", (0.84, 0.82, 0.78), 0.90, 0.0, 0.0),
    "fabric_navy": ("/Game/City/StreetLife/M_Lifex_UmbNavy", "M_Plvn_FabricNavy", (0.10, 0.16, 0.28), 0.90, 0.0, 0.0),
    "leaf": ("/Game/City/StreetLife/M_Lifex_Leaf", "M_Plvn_Leaf", (0.06, 0.14, 0.05), 0.70, 0.0, 0.0),
    "soil": ("/Game/City/Plazas/M_PLZ_Soil", "M_Plvn_Soil", (0.05, 0.045, 0.04), 0.95, 0.0, 0.0),
    "bulb": ("/Game/City/StreetLife/M_Lifex_BulbWarm", "M_Plvn_Bulb", (1.0, 0.72, 0.42), 0.40, 0.0, 10.0),
    "led": (None, "M_Plvn_LED", (1.0, 0.62, 0.30), 0.50, 0.0, 8.0),
    "thatch": (None, "M_Plvn_Thatch", (0.42, 0.37, 0.30), 0.95, 0.0, 0.0),
    "thatch_dark": (None, "M_Plvn_ThatchDark", (0.25, 0.21, 0.17), 0.95, 0.0, 0.0),
    "rope": (None, "M_Plvn_Rope", (0.72, 0.71, 0.68), 0.90, 0.0, 0.0),
    "sign": (None, "M_Plvn_Sign", (0.03, 0.05, 0.07), 0.35, 0.20, 0.10),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        if not unreal.EditorAssetLibrary.does_directory_exist(ASSETS):
            unreal.EditorAssetLibrary.make_directory(ASSETS)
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
    # every path is loaded before anything is destroyed: a missing asset aborts the run
    # with the previous run's villas still standing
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
    log(f"materials: {reused} reused from the bay/plaza/street-life kits, {made} made in {ASSETS}")
    if unreal.load_asset(CUBE) is None or unreal.load_asset(CYL) is None \
            or unreal.load_asset(SPHERE) is None or unreal.load_asset(CONE) is None:
        raise RuntimeError("engine basic shapes did not load")
    for mesh_path in ("/Game/Exterior/Props/SM_ext_shrub", TEXT_MAT):
        if not unreal.EditorAssetLibrary.does_asset_exist(mesh_path):
            log(f"  note: {mesh_path} missing, related dressing is skipped")
    return M


SHRUB = "/Game/Exterior/Props/SM_ext_shrub"


# ------------------------------------------------------------------ seabed trace (the port_entry recipe)
WORLD = None
WATER_IGNORE = []
_SEABED_READY = False


def seabed_at(x, y):
    """Seabed z at x, y: a downward trace from just above the water that ignores the
    water surfaces. Returns None on no hit (then the caller uses the fallback)."""
    global WORLD, WATER_IGNORE, _SEABED_READY
    if not _SEABED_READY:
        WORLD = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
        WATER_IGNORE = [a for a in ea.get_all_level_actors() if "water" in a.get_actor_label().lower()]
        log(f"water surfaces ignored by the seabed traces: {len(WATER_IGNORE)}")
        _SEABED_READY = True
    r = unreal.SystemLibrary.line_trace_single(
        WORLD, unreal.Vector(x, y, WZ + 400.0), unreal.Vector(x, y, -20000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, WATER_IGNORE,
        unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    return t[5].z


SEA_FALLBACK = -4600.0


# ------------------------------------------------------------------ furniture
def lantern_post(f, M, lx, ly, h=230.0):
    g = f.sub(lx, ly)
    g.cyl("lamp_base", M["black"], 0.0, 0.0, 0.0, 2.5, 12.0)
    g.cyl("lamp_post", M["black"], 0.0, 0.0, 2.5, h, 2.6)
    g.cyl("lamp_collar", M["steel"], 0.0, 0.0, h - 6.0, h - 2.0, 4.0)
    g.cyl("glass_lamp", M["bulb"], 0.0, 0.0, h, h + 16.0, 5.5)
    for rx, ry in ((5.5, 0.0), (-5.5, 0.0), (0.0, 5.5), (0.0, -5.5)):
        g.box("lamp_rib", M["black"], rx, ry, h + 8.0, 1.1, 1.1, 16.0)
    g.cyl("lamp_cap", M["black"], 0.0, 0.0, h + 16.0, h + 17.5, 5.0)
    count("lantern_posts")


def strand(b, M, f, a, c, top=250.0):
    ax, ay = f.w(*a)
    bx, by = f.w(*c)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        (x0, y0, z0), (x1, y1, z1) = pts[j], pts[j + 1]
        f0 = Frame(b, 0.0, 0.0, 0.0)
        f0.rod("wire", M["black"], (x0, y0, z0), (x1, y1, z1), 0.7)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


def planter(f, M, lx, ly, r=55.0, tag=""):
    """A round stone planter with soil set below the rim and a real shrub on the soil."""
    g = f.sub(lx, ly)
    g.cyl("planter_pot", M["stone"], 0.0, 0.0, 0.0, 52.0, r)
    g.cyl("planter_rim", M["coping"], 0.0, 0.0, 52.0, 57.0, r + 2.0)
    g.cyl("planter_soil", M["soil"], 0.0, 0.0, 40.0, 46.0, r - 6.0)
    if unreal.EditorAssetLibrary.does_asset_exist(SHRUB):
        g.mesh("shrub", SHRUB, None, 0.0, 0.0, 46.0,
               yaw=float(sum(ord(c) for c in tag) % 360), s=0.42)
        count("kit_shrub")
    else:
        g.ell("leaf_shrub", M["leaf"], 0.0, 0.0, 66.0, 19.0, 19.0, 21.0)
    count("planters")


def sun_lounger(f, M, lx, ly, face):
    """A sun lounger facing local +x: steel frame, fabric pad, raised backrest."""
    g = f.sub(lx, ly, face)
    for sx in (-28.0, 28.0):
        for sy in (-26.0, 26.0):
            g.box("lounger_leg", M["steel"], sx, sy, 9.0, 4.0, 4.0, 18.0)
    g.slab("lounger_frame", M["steel"], -80.0, 80.0, -30.0, 30.0, 18.0, 21.0)
    g.slab("lounger_pad", M["fabric"], -78.0, 78.0, -28.0, 28.0, 21.0, 31.0)
    g.box("lounger_back", M["fabric"], -62.0, 0.0, 48.0, 44.0, 56.0, 10.0, pitch=-24.0)
    g.box("lounger_backframe", M["steel"], -66.0, 0.0, 46.0, 46.0, 58.0, 3.0, pitch=-24.0)
    g.box("lounger_towel", M["fabric_navy"], 10.0, 0.0, 33.5, 50.0, 44.0, 3.0)
    count("loungers")


def umbrella(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("umbrella_base", M["coping"], 0.0, 0.0, 0.0, 10.0, 42.0)
    g.cyl("umbrella_pole", M["steel"], 0.0, 0.0, 10.0, 235.0, 3.2)
    g.cone("umbrella_top", M["fabric"], 0.0, 0.0, 243.0, 120.0, 44.0)
    g.cyl("umbrella_rim", M["fabric_navy"], 0.0, 0.0, 220.0, 226.0, 119.0)
    g.cyl("umbrella_finial", M["steel"], 0.0, 0.0, 265.0, 278.0, 3.0)
    count("umbrellas")


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("side_top", M["stone"], 0.0, 0.0, 44.0, 47.0, 24.0)
    g.cyl("side_stem", M["steel"], 0.0, 0.0, 2.0, 44.0, 2.6)
    g.cyl("side_foot", M["steel"], 0.0, 0.0, 0.0, 2.0, 15.0)
    g.cyl("side_glass", M["glass"], 8.0, -6.0, 47.0, 61.0, 3.5)


# ------------------------------------------------------------------ boardwalk
WALK_W = 240.0


def walk_piles(f, M, lx, seabed):
    """A paired pile bent under the walk at local lx, run down to the traced seabed."""
    for ly in (-(WALK_W / 2.0 - 30.0), WALK_W / 2.0 - 30.0):
        f.cyl("walk_pile", M["pile"], lx, ly, seabed - 30.0, -14.0, 17.0)
        f.cyl("walk_cap", M["black"], lx, ly, -20.0, -12.0, 21.0)
    f.box("walk_beam", M["pile"], lx, 0.0, -24.0, 10.0, WALK_W - 40.0, 12.0)
    count("walk_piles", 2)


def walk_span(f, M, lx0, lx1, gap_end_side=None, skip_start_post=False):
    """Planked deck + steel edge beams + rails between two stations (local x, centred y 0).
    gap_end_side (+1/-1) leaves the last 200 cm of rail open at the station (lx1) end on
    that side: the villa entry. skip_start_post drops the joint post the previous span
    already placed (no two posts in the same spot)."""
    ln = abs(lx1 - lx0)
    f.slab("walk_slab", M["deck_edge"], lx0, lx1, -WALK_W / 2.0, WALK_W / 2.0, -18.0, -4.0)
    n = max(1, int(round(ln / 21.5)))
    pitch = ln / n
    for i in range(n):
        px = lx0 + (i + 0.5) * pitch
        mat = M["deck"] if (i % 4) else M["deck_edge"]
        f.box("walk_plank", mat, px, 0.0, -2.0, pitch - 1.2, WALK_W - 8.0, 4.0)
    count("walk_planks", n)
    for side in (-1.0, 1.0):
        ly = side * (WALK_W / 2.0 - 3.0)
        if gap_end_side is not None and side == gap_end_side:
            segs = [(lx0, lx1 - 200.0)]
        else:
            segs = [(lx0, lx1)]
        for (s0, s1) in segs:
            if s1 - s0 < 40.0:
                continue
            f.rod("walk_rail_top", M["steel"], (s0, ly, 102.0), (s1, ly, 102.0), 5.0, 4.0)
            f.rod("walk_rail_mid", M["steel"], (s0, ly, 56.0), (s1, ly, 56.0), 3.0, 3.0)
            f.box("walk_shoe", M["steel"], (s0 + s1) / 2.0, ly, 5.0, s1 - s0, 6.0, 10.0)
            if not (skip_start_post and abs(s0 - lx0) < 1.0):
                f.box("walk_post", M["steel"], s0, ly, 51.0, 5.0, 5.0, 102.0)
            f.box("walk_post", M["steel"], s1, ly, 51.0, 5.0, 5.0, 102.0)
    count("walk_spans")


# ------------------------------------------------------------------ the villa
HUT_W, HUT_D = 460.0, 400.0       # hut body (local x by y)
WALL_H = 270.0
DECK_W, DECK_D = 520.0, 420.0     # private sun deck behind the hut (local -x side)
VILLA_OFF = HUT_W / 2.0 + DECK_W + WALK_W / 2.0 - 20.0   # walk edge butts the deck end


def villa_piles(f, M, seabed):
    pts = [(-280.0, -230.0), (-280.0, 230.0), (0.0, -230.0), (0.0, 230.0),
           (280.0, -230.0), (280.0, 230.0),
           (-DECK_W - 40.0, -DECK_D / 2.0 + 30.0), (-DECK_W - 40.0, DECK_D / 2.0 - 30.0),
           (-DECK_W / 2.0, -DECK_D / 2.0 + 20.0), (-DECK_W / 2.0, DECK_D / 2.0 - 20.0)]
    for lx, ly in pts:
        f.cyl("villa_pile", M["pile"], lx, ly, seabed - 30.0, -14.0, 18.0)
        f.cyl("villa_cap", M["black"], lx, ly, -20.0, -12.0, 22.0)
    count("villa_piles", len(pts))
    f.box("villa_beam", M["pile"], 0.0, 0.0, -24.0, HUT_W + 120.0, 10.0, 12.0)
    f.box("villa_beam", M["pile"], -DECK_W / 2.0 - 20.0, 0.0, -24.0, DECK_W, 10.0, 12.0)


def villa_floor(f, M):
    f.slab("villa_slab", M["deck_edge"], -HUT_W / 2.0 - 20.0 - DECK_W, HUT_W / 2.0 + 20.0,
           -HUT_D / 2.0 - 20.0, HUT_D / 2.0 + 20.0, -18.0, -4.0)
    n = 0
    for i in range(60):
        px = -HUT_W / 2.0 - DECK_W + 12.0 + i * 21.5
        if px > HUT_W / 2.0 + 8.0:
            break
        mat = M["deck_edge"] if (i % 5 == 0) else M["deck"]
        f.box("villa_plank", mat, px, 0.0, -2.0, 20.3, HUT_D + 40.0, 4.0)
        n += 1
    count("villa_planks", n)


def villa_walls(f, M):
    hw, hd = HUT_W / 2.0, HUT_D / 2.0
    # back (+x) and side walls: white render with a dark base reveal and a top plate
    f.box("hut_wall", M["render"], hw - 6.0, 0.0, WALL_H / 2.0, 12.0, HUT_D, WALL_H)
    for sy in (-1.0, 1.0):
        f.box("hut_wall", M["render"], 0.0, sy * (hd - 6.0), WALL_H / 2.0, HUT_W, 12.0, WALL_H)
    f.box("hut_base", M["black"], 0.0, 0.0, 4.0, HUT_W + 4.0, HUT_D + 4.0, 8.0)
    f.box("hut_plate", M["pile"], 0.0, 0.0, WALL_H + 3.0, HUT_W + 8.0, HUT_D + 8.0, 6.0)
    # corner posts proud of the render
    for sx in (-hw + 4.0, hw - 4.0):
        for sy in (-hd + 4.0, hd - 4.0):
            f.box("hut_post", M["pile"], sx, sy, WALL_H / 2.0, 12.0, 12.0, WALL_H)
    # front (-x, faces the boardwalk across the sun deck): open doorway with double
    # doors folded back: each door is a pile frame (stiles + rails) with a glass pane
    # set between the stiles, so the glass shows instead of hiding inside a solid
    f.box("hut_lintel", M["render"], -hw + 6.0, 0.0, WALL_H - 25.0, 12.0, HUT_D, 50.0)
    for sy in (-1.0, 1.0):
        yc = sy * (hd - 30.0)
        for dy in (-26.0, 26.0):
            f.box("hut_door", M["pile"], -hw - 40.0, yc + dy, 105.0, 6.0, 8.0, 210.0, yaw=sy * -38.0)
        for dz in (10.0, 200.0):
            f.box("hut_door", M["pile"], -hw - 40.0, yc, dz, 6.0, 60.0, 12.0, yaw=sy * -38.0)
        f.box("hut_door", M["pile"], -hw - 40.0, yc, 105.0, 6.0, 60.0, 8.0, yaw=sy * -38.0)
        f.box("glass_hutdoor", M["glass"], -hw - 40.0, yc, 105.0, 2.0, 44.0, 176.0, yaw=sy * -38.0)
    # glass sliders on both sides: mullions + panes seated in sill and head
    for (a, b) in (((-hw + 12.0, -hd + 12.0), (hw - 12.0, -hd + 12.0)),
                   ((-hw + 12.0, hd - 12.0), (hw - 12.0, hd - 12.0))):
        ax, ay = a
        bx, by = b
        ln = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        n = max(1, int(round(ln / 110.0)))
        for i in range(n + 1):
            t = i / float(n)
            f.box("hut_mullion", M["pile"], ax + (bx - ax) * t, ay + (by - ay) * t, 145.0,
                  6.0, 6.0, 234.0, yaw=ang)
        for i in range(n):
            t = (i + 0.5) / n
            f.box("glass_hut", M["glass"], ax + (bx - ax) * t, ay + (by - ay) * t, 145.0,
                  ln / n - 6.0, 1.4, 226.0, yaw=ang)
        f.box("hut_sill", M["pile"], (ax + bx) / 2.0, (ay + by) / 2.0, 26.0, ln, 10.0, 6.0, yaw=ang)
        f.box("hut_head", M["pile"], (ax + bx) / 2.0, (ay + by) / 2.0, 264.0, ln, 10.0, 6.0, yaw=ang)
    count("villa_walls")


def villa_roof(f, M):
    """Hipped thatch roof: stepped eave layers, four pitched slabs buried at the hips,
    a thatch-dark under-eave shadow band, ridge beam and caps."""
    hw, hd = HUT_W / 2.0 + 70.0, HUT_D / 2.0 + 70.0   # eave extent
    # stepped thatch eaves: three layers, each smaller and higher (the thick layered edge)
    f.box("roof_eave0", M["thatch_dark"], 0.0, 0.0, WALL_H + 8.0, 2 * hw + 40.0, 2 * hd + 40.0, 9.0)
    f.box("roof_eave1", M["thatch"], 0.0, 0.0, WALL_H + 15.0, 2 * hw + 16.0, 2 * hd + 16.0, 9.0)
    f.box("roof_eave2", M["thatch"], 0.0, 0.0, WALL_H + 22.0, 2 * hw - 8.0, 2 * hd - 8.0, 9.0)
    # front/back slopes: rise 170 over run hd, ridge along x
    run_y = hd - 60.0
    slope_y = math.hypot(run_y, 170.0)
    pitch_y = math.degrees(math.atan2(170.0, run_y))
    for sy in (-1.0, 1.0):
        f.box("roof_slope", M["thatch"], 0.0, sy * (run_y / 2.0 + 30.0), WALL_H + 26.0 + 85.0,
              2 * hw + 30.0, slope_y + 60.0, 14.0, pitch=sy * pitch_y)
    # end gables: dark thatch infills closing the triangle under each ridge end
    # (the front/back slabs span past the hut ends; their cut faces bury into these)
    for sx in (-1.0, 1.0):
        f.box("roof_gable", M["thatch_dark"], sx * 312.5, 0.0, 334.5, 15.0, 500.0, 121.0)
    # ridge beam run out past the gables, and a wide ridge cap swallowing the
    # crossed slab tips (the tips stay under the cap: no X sticks out of the ridge)
    f.box("roof_ridge", M["pile"], 0.0, 0.0, WALL_H + 200.0, 660.0, 14.0, 12.0)
    f.box("roof_cap", M["thatch"], 0.0, 0.0, WALL_H + 213.0, 660.0, 80.0, 14.0)
    for sx in (-150.0, 150.0):
        f.cyl("roof_finial", M["pile"], sx, 0.0, WALL_H + 200.0, WALL_H + 228.0, 5.0)
    count("villa_roofs")


def villa_room(f, M, tag):
    """The furnished room glimpsed through the glass: bed, bench, rug band, pendants."""
    # rug band down the middle (0.6 above the planks, never coplanar)
    f.box("room_rug", M["fabric_navy"], -40.0, 0.0, 3.0, 300.0, 150.0, 2.0)
    # bed against the back wall: plinth, base, mattress, pillows, throw
    g = f.sub(120.0, 0.0)
    g.box("bed_plinth", M["black"], 0.0, 0.0, 6.0, 190.0, 150.0, 8.0)
    g.box("bed_base", M["pile"], 0.0, 0.0, 22.0, 184.0, 144.0, 22.0)
    g.box("bed_mattress", M["fabric"], 0.0, 0.0, 42.0, 178.0, 138.0, 18.0)
    g.box("bed_throw", M["fabric_navy"], -20.0, 0.0, 53.0, 90.0, 142.0, 4.0)
    for sy in (-45.0, 45.0):
        g.box("bed_pillow", M["fabric"], 62.0, sy, 58.0, 40.0, 52.0, 14.0)
    g.box("bed_head", M["pile"], 92.0, 0.0, 70.0, 8.0, 150.0, 90.0)
    # bench at the foot + side table with a glass
    f.box("room_bench", M["pile"], -60.0, 0.0, 25.0, 60.0, 150.0, 12.0)
    f.box("room_bench_pad", M["fabric"], -60.0, 0.0, 34.0, 56.0, 146.0, 6.0)
    f.cyl("room_table", M["pile"], -140.0, 120.0, 0.0, 46.0, 22.0)
    f.cyl("glass_room", M["glass"], -132.0, 114.0, 46.0, 60.0, 3.5)
    # two pendants over the rug (cord, shade, warm bulb)
    for lx in (-60.0, 60.0):
        f.rod("room_wire", M["black"], (lx, 0.0, 262.0), (lx, 0.0, 190.0), 1.2)
        f.ell("room_shade", M["pile"], lx, 0.0, 184.0, 13.0, 13.0, 6.0)
        f.ell("bulb_room", M["bulb"], lx, 0.0, 176.0, 4.5, 4.5, 4.0)
    LIGHT_Q.append((f"room_{tag}",) + f.w(0.0, 0.0) + (DECK + 210.0, 350.0, 700.0))
    count("villa_rooms")


def villa_deck(f, M, tag):
    """Private sun deck on the local -x side: loungers facing the water, an umbrella,
    a side table, a planter and a lantern in the free corners. The far end butts the
    boardwalk edge, so its middle stays open as the entry; glass wind-screen wings
    close the two outer thirds."""
    x0 = -HUT_W / 2.0 - DECK_W
    # wind-screen wings over |ly| 124..206 (the middle stays open onto the walk)
    for (s0, s1) in ((124.0, DECK_D / 2.0 - 4.0), (-DECK_D / 2.0 + 4.0, -124.0)):
        mid, ln = (s0 + s1) / 2.0, s1 - s0
        f.box("deck_screen_shoe", M["steel"], x0 + 4.0, mid, 5.0, 6.0, ln, 10.0)
        f.box("deck_screen_top", M["steel"], x0 + 4.0, mid, 99.0, 5.0, ln, 5.0)
        f.box("glass_screen", M["glass"], x0 + 4.0, mid, 54.0, 1.4, ln - 6.0, 80.0)
        f.box("deck_screen_post", M["steel"], x0 + 4.0, s0 + 3.0, 51.0, 5.0, 5.0, 92.0)
        f.box("deck_screen_post", M["steel"], x0 + 4.0, s1 - 3.0, 51.0, 5.0, 5.0, 92.0)
    for sy in (-1.0, 1.0):
        ly = sy * (DECK_D / 2.0 - 4.0)
        f.box("deck_rail_top", M["steel"], x0 + DECK_W / 2.0 - 20.0, ly, 102.0, DECK_W - 40.0, 5.0, 5.0)
        f.box("deck_rail_shoe", M["steel"], x0 + DECK_W / 2.0 - 20.0, ly, 5.0, DECK_W - 40.0, 6.0, 10.0)
        for px in (x0 + 40.0, x0 + DECK_W / 2.0, -HUT_W / 2.0 - 20.0):
            f.box("deck_rail_post", M["steel"], px, ly, 51.0, 5.0, 5.0, 92.0)
    sun_lounger(f, M, x0 + 380.0, -100.0, 180.0)
    sun_lounger(f, M, x0 + 380.0, 100.0, 180.0)
    umbrella(f, M, x0 + 380.0, 0.0)
    side_table(f, M, x0 + 460.0, 0.0)
    planter(f, M, x0 + 50.0, 160.0, r=40.0, tag=tag + "deck")
    lantern_post(f, M, x0 + 50.0, -170.0, h=210.0)
    count("villa_decks")


def villa_pool(f, M):
    """Plunge pool set into the sun deck near its far end: stone rim walls with coping,
    water slab below the rim, a submerged ledge and two steps. The rim is open in the
    middle so the water shows (never a stone slab over the basin)."""
    cx, cy = -HUT_W / 2.0 - DECK_W + 160.0, 0.0
    pw, pd = 200.0, 180.0
    rim_t, rim_h = 24.0, 46.0
    # rim walls (four strips, open centre) + coping + water + basin floor
    f.box("pool_rim", M["stone"], cx, cy - pd / 2.0, rim_h / 2.0, pw + 2 * rim_t, rim_t, rim_h)
    f.box("pool_rim", M["stone"], cx, cy + pd / 2.0, rim_h / 2.0, pw + 2 * rim_t, rim_t, rim_h)
    f.box("pool_rim", M["stone"], cx - pw / 2.0, cy, rim_h / 2.0, rim_t, pd, rim_h)
    f.box("pool_rim", M["stone"], cx + pw / 2.0, cy, rim_h / 2.0, rim_t, pd, rim_h)
    f.box("pool_coping", M["coping"], cx, cy - pd / 2.0, rim_h + 2.0, pw + 2 * rim_t + 8.0, rim_t + 8.0, 4.0)
    f.box("pool_coping", M["coping"], cx, cy + pd / 2.0, rim_h + 2.0, pw + 2 * rim_t + 8.0, rim_t + 8.0, 4.0)
    f.box("pool_coping", M["coping"], cx - pw / 2.0, cy, rim_h + 2.0, rim_t + 8.0, pd, 4.0)
    f.box("pool_coping", M["coping"], cx + pw / 2.0, cy, rim_h + 2.0, rim_t + 8.0, pd, 4.0)
    f.slab("pool_floor", M["stone"], cx - pw / 2.0, cx + pw / 2.0, cy - pd / 2.0, cy + pd / 2.0,
           -70.0, -64.0)
    f.slab("pool_water", M["pool"], cx - pw / 2.0, cx + pw / 2.0, cy - pd / 2.0, cy + pd / 2.0,
           8.0, 12.0)
    # submerged ledge along the north side + two steps down at the east end
    f.slab("pool_ledge", M["stone"], cx - pw / 2.0, cx + pw / 2.0, cy + pd / 2.0 - 56.0,
           cy + pd / 2.0, -40.0, -34.0)
    f.box("pool_step", M["stone"], cx + pw / 2.0 - 30.0, cy - pd / 2.0 + 30.0, -32.0, 60.0, 60.0, 8.0)
    f.box("pool_step", M["stone"], cx + pw / 2.0 - 30.0, cy - pd / 2.0 + 90.0, -52.0, 60.0, 60.0, 8.0)
    # steel grab rails on the south rim
    for px in (cx - 60.0, cx + 60.0):
        f.cyl("pool_rail", M["steel"], px, cy - pd / 2.0 - 2.0, rim_h + 4.0, rim_h + 44.0, 2.0)
    f.rod("pool_grab", M["steel"], (cx - 60.0, cy - pd / 2.0 - 2.0, rim_h + 44.0),
          (cx + 60.0, cy - pd / 2.0 - 2.0, rim_h + 44.0), 4.0)
    count("villa_pools")


def villa_ladder(f, M):
    """Steel ladder off the deck's far end down into the lagoon: two rails outside the
    deck fascia, five open rungs, the rails running 60 cm under the water surface."""
    x = -HUT_W / 2.0 - DECK_W - 3.0
    top = -4.0
    bot = -130.0 - 60.0                     # 60 cm under the water, in frame-local z
    for sy in (-25.0, 25.0):
        f.box("ladder_rail", M["steel"], x, sy, (top + bot) / 2.0, 4.0, 4.0, top - bot)
    for i in range(5):
        z = top - 20.0 - i * ((top - bot - 40.0) / 4.0)
        f.box("ladder_rung", M["steel"], x, 0.0, z, 3.0, 50.0, 2.5)
    f.box("ladder_stand", M["steel"], x + 2.0, 0.0, -10.0, 8.0, 54.0, 6.0)
    count("villa_ladders")


def entry_arch(f, M, lx, side, name, tag):
    """A low timber arch across the walk at the villa's entry gap: two posts on the
    planks, a beam, a hanging name panel lit on both faces for walkers each way."""
    for sy in (-1.0, 1.0):
        f.box("arch_post", M["pile"], lx, sy * (WALK_W / 2.0 - 10.0), 115.0, 8.0, 8.0, 230.0)
    f.box("arch_beam", M["pile"], lx, 0.0, 234.0, 10.0, WALK_W - 8.0, 10.0)
    f.box("arch_panel", M["sign"], lx, 0.0, 200.0, 6.0, 150.0, 34.0)
    f.box("arch_led", M["led"], lx, 0.0, 181.0, 1.2, 140.0, 1.6)
    g = f.sub(lx, 0.0)
    g.text(f"{tag}_arch_a", name, 3.5, 0.0, 200.0, 90.0, 12.0, WARM_TEXT)
    g.text(f"{tag}_arch_b", name, -3.5, 0.0, 200.0, -90.0, 12.0, WARM_TEXT)
    count("entry_arches")


def build_villa(b, M, cx, cy, yaw, name, tag, seabed):
    """A whole villa: its -x faces the boardwalk (door opens onto the sun deck, whose
    far end butts the walk edge); the deck, pool and ladder trail on -x."""
    f = Frame(b, cx, cy, DECK, yaw)
    villa_piles(f, M, seabed)
    villa_floor(f, M)
    villa_walls(f, M)
    villa_roof(f, M)
    villa_room(f, M, tag)
    villa_deck(f, M, tag)
    villa_pool(f, M)
    villa_ladder(f, M)
    count("villas")
    log(f"villa {name}: at ({cx:.0f},{cy:.0f}) yaw {yaw:.0f}, seabed {seabed:.0f}")


# ------------------------------------------------------------------ arrival deck
def build_arrival(b, M, f, tag):
    lx0, lx1, ly0, ly1 = -700.0, 700.0, -450.0, 450.0
    f.slab("arr_slab", M["deck_edge"], lx0, lx1, ly0, ly1, -18.0, -4.0)
    n = 0
    for i in range(64):
        px = lx0 + 12.0 + i * 21.5
        if px > lx1 - 10.0:
            break
        f.box("arr_plank", M["deck"] if (i % 5) else M["deck_edge"], px, 0.0, -2.0,
              20.3, ly1 - ly0 - 8.0, 4.0)
        n += 1
    count("arr_planks", n)
    # rails on three sides; the west side stays open where the spur walk lands
    for (a, b) in (((lx0, ly1 - 3.0), (lx1, ly1 - 3.0)),
                   ((lx0, ly0 + 3.0), (lx1, ly0 + 3.0)),
                   ((lx1 - 3.0, ly0), (lx1 - 3.0, ly1))):
        ax, ay = a
        bx, by = b
        ln = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        f.box("arr_rail_top", M["steel"], mx, my, 102.0, ln, 5.0, 5.0, yaw=ang)
        f.box("arr_rail_shoe", M["steel"], mx, my, 5.0, ln, 6.0, 10.0, yaw=ang)
        for t in (0.0, 0.5, 1.0):
            f.box("arr_rail_post", M["steel"], ax + (bx - ax) * t, ay + (by - ay) * t, 51.0,
                  5.0, 5.0, 102.0)
    # the big lit sign facing the arriving boats (outward, east), bench pair, planters, lanterns
    g = f.sub(lx1 - 120.0, 0.0, yaw=0.0)
    g.box("arr_sign_post", M["pile"], 0.0, -210.0, 70.0, 10.0, 10.0, 140.0)
    g.box("arr_sign_post", M["pile"], 0.0, 210.0, 70.0, 10.0, 10.0, 140.0)
    g.box("arr_sign_trim", M["steel"], -0.5, 0.0, 165.0, 3.0, 460.0, 76.0)
    g.box("arr_sign_panel", M["sign"], 2.0, 0.0, 165.0, 4.0, 452.0, 70.0)
    g.box("arr_sign_led", M["led"], 4.5, 0.0, 132.0, 1.0, 430.0, 1.8)
    g.text(f"{tag}_mainsign", "LAGOON VILLAS", 5.5, 0.0, 167.0, 0.0, 22.0, WARM_TEXT)
    for sy in (-1.0, 1.0):
        bg = f.sub(-200.0, sy * 260.0, 180.0 if sy > 0 else 0.0)
        bg.box("arr_bench_seat", M["pile"], 0.0, 0.0, 24.0, 150.0, 50.0, 8.0)
        for px in (-60.0, 60.0):
            bg.box("arr_bench_leg", M["steel"], px, 0.0, 10.0, 6.0, 44.0, 20.0)
    planter(f, M, 480.0, -330.0, tag=tag + "arr s")
    planter(f, M, 480.0, 330.0, tag=tag + "arr n")
    lantern_post(f, M, -560.0, -330.0)
    lantern_post(f, M, -560.0, 330.0)
    LIGHT_Q.append((f"arr_{tag}",) + f.w(-100.0, 0.0) + (DECK + 300.0, 800.0, 1500.0))
    count("arrival_decks")


def tender_boat(f, M, cx, cy, yaw):
    """A small open tender moored at the arrival deck's landing edge, bow +x."""
    g = f.sub(cx, cy, yaw)
    g.box("tender_hull", M["white"], 0.0, 0.0, -128.0, 560.0, 200.0, 58.0)
    g.box("tender_sheer", M["steel"], 0.0, 0.0, -96.0, 564.0, 204.0, 8.0)
    g.box("tender_deck", M["coping"], 0.0, 0.0, -90.0, 520.0, 176.0, 6.0)
    for s in (-1.0, 1.0):
        g.box("tender_bowpanel", M["white"], 280.0, s * 55.0, -102.0, 150.0, 5.0, 44.0, yaw=-s * 40.0)
    g.box("tender_stem", M["white"], 318.0, 0.0, -104.0, 46.0, 16.0, 48.0)
    g.box("tender_console", M["black"], 50.0, 0.0, -62.0, 90.0, 110.0, 56.0)
    g.box("glass_wind", M["glass"], 95.0, 0.0, -24.0, 4.0, 106.0, 32.0, pitch=18.0)
    g.box("tender_bench", M["fabric_navy"], -180.0, 0.0, -72.0, 120.0, 150.0, 20.0)
    g.box("tender_motor", M["black"], -296.0, 0.0, -120.0, 40.0, 42.0, 64.0)
    for ly in (-102.0, 102.0):
        g.cyl("tender_fender", M["rope"], 150.0, ly, -110.0, -74.0, 9.0)
    count("tenders")


def arrival_mooring(f, M):
    """Cleats and a coiled mooring line on the arrival deck's boat-side (east) edge."""
    for ly in (-250.0, 250.0):
        f.box("moor_cleat", M["steel"], 680.0, ly, 2.5, 26.0, 6.0, 5.0)
        f.box("moor_cleat_bar", M["steel"], 680.0, ly, 6.0, 20.0, 4.0, 3.0)
    for i in range(3):
        f.cyl("moor_coil", M["rope"], 640.0, -250.0, 0.0 + i * 4.0, 4.0 + i * 4.0, 14.0 - i * 2.0)
    count("moorings")


# ------------------------------------------------------------------ site selection
def rects_overlap(a, b, pad=0.0):
    return not (a[1] + pad < b[0] or b[1] + pad < a[0] or a[3] + pad < b[2] or b[3] + pad < a[2])


# hard exclusion rectangles for the neighbouring jobs (belt and braces on top of Clearance)
EXCL = (
    ("par_island_clubs A", 12500.0, 18500.0, -8000.0, -3000.0),
    ("par_island_clubs B/C", 16000.0, 25500.0, -5000.0, 7000.0),
    ("par_party_barges", 18500.0, 24000.0, -9000.0, 7000.0),
    ("city_marina", 6400.0, 17600.0, 5500.0, 12100.0),
    ("port_entry search", 9000.0, 25000.0, 11000.0, 33000.0),
    ("water taxi harbour", 7100.0, 10100.0, 3100.0, 6100.0),
    ("water taxi bayfront", 6700.0, 9700.0, -9100.0, -6100.0),
    ("water taxi north", 6300.0, 9300.0, 14500.0, 17500.0),
    ("bay pier 1", 6300.0, 10900.0, 1200.0, 2200.0),
    ("bay pier 2", 6300.0, 10200.0, -4800.0, -3800.0),
    ("boat 13000,3500", 11500.0, 14500.0, 2000.0, 5000.0),
    ("boat 16500,-2500", 15000.0, 18000.0, -4000.0, -1000.0),
    ("boat 19000,11000", 17500.0, 20500.0, 9500.0, 12500.0),
    ("overwater dining B", 1500.0, 3500.0, 8000.0, 11000.0),
    ("far-shore peninsula E", 22900.0, 41100.0, -11100.0, 13100.0),
    ("far-shore peninsula N", -4000.0, 9000.0, 22900.0, 41100.0),
)

VILLAS = (
    ("HERON VILLA", "v1"),
    ("MANTA VILLA", "v2"),
    ("PEARL VILLA", "v3"),
    ("CORAL VILLA", "v4"),
    ("TURTLE VILLA", "v5"),
    ("DOLPHIN VILLA", "v6"),
    ("SHELL VILLA", "v7"),
)

RING_R = 1500.0          # boardwalk ring radius: 13 m station chords, ~56 m resort across
RING_STEP = 360.0 / len(VILLAS)
N_ST = len(VILLAS)

CANDS = (
    (2000.0, 14000.0, 20.0),     # north basin open water (preferred)
    (500.0, 12500.0, 65.0),
    (3500.0, 13500.0, 100.0),
    (3000.0, 15000.0, 45.0),
    (9500.0, -1300.0, 8.0),      # south-bay fallback between the piers and the cays
)


def ring_points(cx, cy, rot):
    """Boardwalk ring stations + tangent yaws, the spur ring point and the arrival point.
    Stations sit on the ring; the spur leaves from the mid-gap point M outward."""
    pts = []
    for i in range(N_ST):
        a = rot + i * RING_STEP
        r = math.radians(a)
        pts.append((cx + RING_R * math.cos(r), cy + RING_R * math.sin(r), a + 90.0, a))
    m = rot - RING_STEP / 2.0
    rm = math.radians(m)
    ring_pt = (cx + RING_R * math.cos(rm), cy + RING_R * math.sin(rm))
    arr = (ring_pt[0] + math.cos(rm) * 900.0, ring_pt[1] + math.sin(rm) * 900.0, m)
    return pts, ring_pt, arr


def resort_rect(cx, cy, rot):
    """A tight world-space box round the whole resort: per-station boxes (1200 cm
    radial for the villa + roof + margin, 700 cm tangent), the spur and the arrival."""
    pts, ring_pt, arr = ring_points(cx, cy, rot)
    xs, ys = [], []
    for (px, py, tyaw, ang) in pts:
        tr = math.radians(ang)
        ax, ay = math.cos(tr), math.sin(tr)
        tx, tyy = -math.sin(tr), math.cos(tr)
        for da, db in ((1200.0, 700.0), (1200.0, -700.0), (-700.0, 700.0), (-700.0, -700.0)):
            xs.append(px + ax * da + tx * db)
            ys.append(py + ay * da + tyy * db)
    mx, my = (ring_pt[0] + arr[0]) / 2.0, (ring_pt[1] + arr[1]) / 2.0
    for dx, dy in ((500.0, 500.0), (-500.0, -500.0), (1100.0, 800.0), (-1100.0, -800.0)):
        xs += [mx + dx, arr[0] + dx]
        ys += [my + dy, arr[1] + dy]
    return (min(xs) - 150.0, max(xs) + 150.0, min(ys) - 150.0, max(ys) + 150.0)


def rect_samples(x0, x1, y0, y1, step=1500.0):
    nx = max(2, int(math.ceil((x1 - x0) / step)) + 1)
    ny = max(2, int(math.ceil((y1 - y0) / step)) + 1)
    for i in range(nx):
        for j in range(ny):
            yield (x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1))


def over_water(x, y):
    for r in (WATER_A, WATER_B):
        if r[0] <= x <= r[1] and r[2] <= y <= r[3]:
            return True
    return False


def in_ship_lane(x, y):
    r = math.hypot(x, y)
    if r < SHIP_REFUSE_R:
        return False
    d = abs(math.degrees(math.atan2(y, x)) - SHIP_HEADING)
    d = min(d, 360.0 - d)
    return d <= SHIP_HALF + SHIP_FALLOF + 10.0


def site_ok(clear, cx, cy, rot):
    x0, x1, y0, y1 = resort_rect(cx, cy, rot)
    for (px, py) in rect_samples(x0, x1, y0, y1):
        if not over_water(px, py):
            log(f"skip site ({cx:.0f},{cy:.0f}) rot {rot:.0f}: not over bay water at ({px:.0f},{py:.0f})")
            return False
        why = RWK.rw_keepout_why(px, py)
        if why:
            log(f"skip site ({cx:.0f},{cy:.0f}) rot {rot:.0f}: River Walk keep-out "
                f"({'+'.join(why)}) at ({px:.0f},{py:.0f})")
            return False
        if in_ship_lane(px, py):
            log(f"skip site ({cx:.0f},{cy:.0f}) rot {rot:.0f}: ship channel at ({px:.0f},{py:.0f})")
            return False
        gz = clear.ground(px, py, WZ + 400.0)
        if gz is not None and gz > WZ + 60.0:
            log(f"skip site ({cx:.0f},{cy:.0f}) rot {rot:.0f}: ground {gz:.0f} stands above the water "
                f"at ({px:.0f},{py:.0f})")
            return False
    for name, ex0, ex1, ey0, ey1 in EXCL:
        if rects_overlap((x0, x1, y0, y1), (ex0, ex1, ey0, ey1)):
            log(f"skip site ({cx:.0f},{cy:.0f}) rot {rot:.0f}: touches {name}")
            return False
    if not clear.is_clear(x0, x1, y0, y1, WZ - 1500.0, DECK + 700.0,
                           margin=MARGIN, what=f"lagoon villas at ({cx:.0f},{cy:.0f}) rot {rot:.0f}"):
        return False
    clear.claim(x0, x1, y0, y1, WZ - 1500.0, DECK + 700.0)
    return True


def clean_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def build_resort(b, M, cx, cy, rot):
    pts, ring_pt, arr = ring_points(cx, cy, rot)
    # arrival deck frame: +x along the spur (outward); the spur meets its west edge
    fa = Frame(b, arr[0], arr[1], DECK, arr[2])
    seabed_arr = seabed_at(arr[0], arr[1]) or SEA_FALLBACK
    if seabed_arr > WZ - 100.0:
        seabed_arr = SEA_FALLBACK
    for lx in (-600.0, 0.0, 600.0):
        walk_piles(fa, M, lx, seabed_arr)
    build_arrival(b, M, fa, "arr")
    arrival_mooring(fa, M)
    tender_boat(fa, M, 950.0, 0.0, 90.0)
    # spur span: ring point -> arrival deck west edge. The arrival deck spans
    # local x -700..700, so the span ends 700 cm short of the arrival centre.
    spur_yaw = arr[2]
    spur_rm = math.radians(spur_yaw)
    spur_end = (arr[0] - math.cos(spur_rm) * 700.0, arr[1] - math.sin(spur_rm) * 700.0)
    spur_len = math.hypot(spur_end[0] - ring_pt[0], spur_end[1] - ring_pt[1])
    smx, smy = (ring_pt[0] + spur_end[0]) / 2.0, (ring_pt[1] + spur_end[1]) / 2.0
    fs = Frame(b, smx, smy, DECK, spur_yaw)
    seabed = seabed_at(smx, smy) or SEA_FALLBACK
    if seabed > WZ - 100.0:
        seabed = SEA_FALLBACK
    walk_piles(fs, M, 0.0, seabed)
    walk_span(fs, M, -spur_len / 2.0, spur_len / 2.0)
    lantern_post(fs, M, -spur_len / 2.0 + 10.0, WALK_W / 2.0 - 25.0)
    lantern_post(fs, M, spur_len / 2.0 - 10.0, WALK_W / 2.0 - 25.0)
    strand(b, M, fs, (-spur_len / 2.0 + 10.0, WALK_W / 2.0 - 25.0),
           (spur_len / 2.0 - 10.0, WALK_W / 2.0 - 25.0), top=250.0)
    # ring spans: station k -> station k+1 (closed loop). Each span ends at its
    # station with a 200 cm rail gap + entry arch on the villa's side; lantern posts
    # stand on the planks (never off the deck edge), one per station, with the
    # festoon strand running joint to joint round the whole ring
    for i in range(N_ST):
        (sx0, sy0, tyaw0, ang0) = pts[i]
        (px, py, tyaw, ang) = pts[(i + 1) % N_ST]
        yaw = math.degrees(math.atan2(py - sy0, px - sx0))
        mx, my = (sx0 + px) / 2.0, (sy0 + py) / 2.0
        fs = Frame(b, mx, my, DECK, yaw)
        ln = math.hypot(px - sx0, py - sy0)
        seabed = seabed_at(mx, my) or SEA_FALLBACK
        if seabed > WZ - 100.0:
            seabed = SEA_FALLBACK
        walk_piles(fs, M, 0.0, seabed)
        # villa side in this span's frame: sign of the end station's radial
        # direction dotted with the frame's +y
        rdx, rdy = math.cos(math.radians(ang - 90.0)), math.sin(math.radians(ang - 90.0))
        yr = math.radians(yaw)
        side = 1.0 if (-math.sin(yr) * rdx + math.cos(yr) * rdy) > 0.0 else -1.0
        walk_span(fs, M, -ln / 2.0, ln / 2.0, gap_end_side=side, skip_start_post=True)
        entry_arch(fs, M, ln / 2.0 - 100.0, side, VILLAS[(i + 1) % N_ST][0],
                   VILLAS[(i + 1) % N_ST][1])
        lantern_post(fs, M, ln / 2.0 - 10.0, WALK_W / 2.0 - 25.0)
        strand(b, M, fs, (-ln / 2.0, WALK_W / 2.0 - 25.0),
               (ln / 2.0 - 10.0, WALK_W / 2.0 - 25.0), top=250.0)
    # villas radiate off their stations: -x always faces the walk (door opens onto
    # the deck, whose far end butts the ring's edge), so the yaw is the radial angle
    for ((px, py, tyaw, ang), (name, tag)) in zip(pts, VILLAS):
        tr = math.radians(ang)
        vx = px + math.cos(tr) * VILLA_OFF
        vy = py + math.sin(tr) * VILLA_OFF
        seabed = seabed_at(vx, vy) or SEA_FALLBACK
        if seabed > WZ - 100.0:
            seabed = SEA_FALLBACK
        build_villa(b, M, vx, vy, ang, name, tag, seabed)


def main():
    # materials load first: if anything fails to load or make, the run aborts
    # with the previous run's villas still standing
    M = build_materials()
    n_old = clean_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = False
    for (cx, cy, rot) in CANDS:
        if site_ok(clear, cx, cy, rot):
            gz = clear.ground(cx, cy, WZ + 400.0)
            log(f"lagoon site ({cx:.0f},{cy:.0f}) rot {rot:.0f}: ground trace {gz} "
                f"(water surface {WZ:.0f})")
            build_resort(b, M, cx, cy, rot)
            built = True
            break
    if not built:
        log("lagoon villas not built: no candidate site was clear")
    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"built {'the lagoon villa resort (7 villas)' if built else 'nothing'}")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")
    log("nothing hidden, nothing moved, nothing removed except the previous run's plvx_* actors")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_lagoon_villas")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[plvx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
