"""twin_kit: the shared plan and helpers of Ryan's twin towers (import it, don't run it; no side effects on import).

Ryan's brief (Dec 15, in words): two tall rectangular towers, one per lot, on the two empty paved downtown lots inside
the elevated walkway loop near the landmark supertall. Chicago business district look: black steel frame, dark
blue-black glass, strong vertical mullion grid, recessed balconies on every apartment floor, warm interior light,
flat roofs. Each sits on a wider podium that fills its lot; podium roofs are amenity decks. Towers rise 40+ floors;
the top floors are a glassy lit rooftop lounge. Glass skybridges at three heights. Parking underground only.

The lots (found from city_plan and confirmed by twin_survey.py): blocks B-N1 and B-S1, the two "enterable" lots
either side of the AXIS boulevard (y -1500..1500), inside the Meridian Belt walkway loop (par_belt_walks, pbltx_),
one block east of the supertall on C-N1.

Every twin_a_<part>.py script imports this module, makes actors labelled TWIN_<PART>_*, and on start destroys only
the actors with ITS OWN TWIN_<PART>_ prefix, so the parts can be re-run one at a time without wiping each other.
New materials are made in /Game/Jobs/twin (never a shared material edited). Nothing here saves anything.

Frames: the two lots mirror across the AXIS. A lot's `v` runs from its AXIS-side edge (v 0, y +-1500) to its far
edge (v 9000); x is the world x. Lot N is +y (s = +1), lot S is -y (s = -1). Everything is axis-aligned.
"""
import math
import os

import unreal

import city_plan as CP

ROOT = "TWIN_"
FOLDER = "City/Twin"
ASSETS = "/Game/Jobs/twin"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
MESH_PALM = "/Game/Exterior/Props/SM_ext_palm"
MESH_SHRUB = "/Game/Exterior/Props/SM_ext_shrub"

# ------------------------------------------------------------------ plan (cm)
LOT_X0, LOT_X1 = CP.COLS["B"]                 # -28330 .. -19330
AXIS_HALF = CP.AXIS[3]                        # 1500: the lots' AXIS-side edges are y +-1500
LOT_D = CP.BLOCK                              # 9000
XC = (LOT_X0 + LOT_X1) / 2.0                  # -23830
ST = CP.STOREY                                # 380 floor to floor
# Surveyed (twin_survey.json): lot pads top -3798.8, sidewalks -3783, asphalt -3798, walkway deck top -2298.
Z0 = CP.G + 20.0                              # -3780: finished ground floor, 3 cm over the sidewalks
BELT_DECK_Z = -2298.0                         # top of the Meridian Belt deck (pbltx_), traced
BELT_EDGE_X = -18320.0                        # west edge of the belt's east leg deck slab
SLAB = 30.0                                   # floor slab thickness

# podium: fills the lot but for a 1 m margin and the plaza strip on the AXIS side
PX0, PX1 = LOT_X0 + 100.0, LOT_X1 - 100.0     # -28230 .. -19430
PV0, PV1 = 1500.0, 8900.0                     # plaza v 0..1500, podium v 1500..8900
POD_TOP = 15                                  # the podium roof deck is the floor of storey 15
# shoulder: a wider base of the tower, storeys 15-17; its roof (storey 18's floor) is the upper amenity deck
SX0, SX1 = XC - 3800.0, XC + 3800.0           # every face is a whole number of 2 m bays on one shared grid
SV0, SV1 = 1500.0, 6700.0
SH_TOP = 18
# tower: storeys 18..TOP; rectangular, long side along the AXIS
TX0, TX1 = XC - 2600.0, XC + 2600.0           # 52 m
TV0, TV1 = 2100.0, 5700.0                     # 36 m
TOP = 68                                      # last storey; the roof is the floor of storey 69
LOUNGE0 = 66                                  # storeys 66-68: the rooftop lounge
OFFICE0 = 41                                  # storeys 41-65 offices; 9-40 apartments; 4-8 mall; 1-3 street life
MALL0, MALL1 = 4, 8
APT0 = 9
BAY = 200.0                                   # mullion spacing
BALC = 180.0                                  # balcony depth on apartment floors (glass line set back this far)

# bridges across the AXIS (x ranges; they run from podium face to podium face, tower face to tower face)
# The mall bridge: Ryan asked for storeys 3-5. The AXIS street lamps under it stand to z -2903 (8.9 m), higher
# than a storey-3 deck (7.6 m), and may not be moved, so the walkable decks are storeys 4 and 5 and the bridge's
# truss fills the top of storey 3.
MALL_BR_X = (XC - 1200.0, XC + 1200.0)        # 24 m wide
MALL_BR_F0, MALL_BR_F1 = 4, 5
LINK_V0, LINK_V1 = 1625.0, 2025.0             # the walkway link's door in each podium's east face (storey 5)
# ground-floor shopfront bays (twin_a_podium builds the doors, twin_a_life the venues, twin_a_parking the ramps)
NBX, NBV = 11, 9                              # 8 m bays along x, 8.2 m bays along v
AXIS_DOORS = (0, 1, 2, 3, 7, 8, 9, 10)        # bays 4-6 are the entrance portal
FAR_DOORS = (1, 3, 5, 7, 9)
SIDE_DOORS = (1, 3, 5)                        # counted from the AXIS side on the east and west faces
RAMP_BAY = 8                                  # the far-corner bay of the east and west faces: the garage mouths
UNIT_D = 1600.0                               # depth of the ground-floor shop units
# the garage (twin_a_parking): behind each mouth the cars turn toward the AXIS and go down a ramp in a well in
# the ground floor (twin_a_podium leaves the wells open); basements B1 and B2 lie under the whole podium
BV = (PV1 - PV0) / NBV                        # 822.2
RAMP_VA = PV0 + RAMP_BAY * BV                 # 8077.8: the head of the ramp, the AXIS-side line of the mouth bay
RAMP_D0, RAMP_D1 = 100.0, 760.0               # the ramp lane, measured in from the podium's east or west face
RAMP_SLOPE = 0.16
RAMP_COVER = 250.0                            # depth at which the ground floor closes over the ramp
RAMP_VB = RAMP_VA - RAMP_COVER / RAMP_SLOPE   # 6515.3: the well is open from here to RAMP_VA
B_DEPTH = (400.0, 760.0)                      # floor tops of B1 and B2 below the ground floor
# doors out to the amenity decks (twin_tower leaves the openings, twin_a_rooftops frames them)
DECK_DOOR_X = (XC - 200.0, XC + 200.0)        # the shoulder's far face, storey 15: out to the podium roof deck
SH_DOOR_V = (3700.0, 4100.0)                  # the tower's east and west faces, storey 18: out to the shoulder deck
MID_BR_X = (XC - 300.0, XC + 300.0)           # storey 25
MID_BR_F = 25
TOP_BR_X = (XC - 350.0, XC + 350.0)           # storey 66, between the rooftop lounges
TOP_BR_F = 66


def F(n):
    """Top of the floor of storey n (storey 1 is the ground floor)."""
    return Z0 + (n - 1) * ST


class Lot:
    def __init__(self, name, s):
        self.name, self.s = name, s

    def y(self, v):
        return self.s * (AXIS_HALF + v)

    def yy(self, v0, v1):
        a, b = self.y(v0), self.y(v1)
        return (a, b) if a <= b else (b, a)

    @property
    def yaw_axis(self):          # the way a sign on the AXIS-side face looks (toward the boulevard)
        return -90.0 * self.s

    @property
    def yaw_far(self):
        return 90.0 * self.s


LOT_N = Lot("N", 1.0)
LOT_S = Lot("S", -1.0)
LOTS = (LOT_N, LOT_S)
YAW_E, YAW_W = 0.0, 180.0


def ramp_wells(lot):
    """The two ramp wells of a lot as (x0, x1, y0, y1): holes in the ground floor behind the garage mouths."""
    y0, y1 = lot.yy(RAMP_VB, RAMP_VA)
    return [(PX0 + RAMP_D0, PX0 + RAMP_D1, y0, y1), (PX1 - RAMP_D1, PX1 - RAMP_D0, y0, y1)]

# ------------------------------------------------------------------ log
LOG = []
COUNT = {}


def log(msg):
    LOG.append(str(msg))
    print("twin: " + str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def write_log(script_file):
    try:
        with open(os.path.splitext(os.path.abspath(script_file))[0] + ".txt", "w", encoding="utf-8") as f:
            f.write("\n".join(LOG))
    except Exception:  # noqa: BLE001
        pass


# ------------------------------------------------------------------ materials (own, in /Game/Jobs/twin)
# key: (rgb, roughness, metallic, glow)
FLAT = {
    "frame": ((0.010, 0.010, 0.012), 0.40, 0.85, 0.0),       # black steel
    "frame_matte": ((0.014, 0.014, 0.016), 0.65, 0.2, 0.0),
    "steel": ((0.50, 0.50, 0.52), 0.30, 1.0, 0.0),
    "slab": ((0.40, 0.40, 0.40), 0.80, 0.0, 0.0),
    "soffit": ((0.74, 0.73, 0.71), 0.90, 0.0, 0.0),
    "core": ((0.085, 0.085, 0.09), 0.70, 0.0, 0.0),
    "floor_pale": ((0.62, 0.60, 0.57), 0.35, 0.0, 0.0),
    "floor_dark": ((0.055, 0.055, 0.06), 0.30, 0.0, 0.0),
    "floor_oak": ((0.36, 0.25, 0.15), 0.55, 0.0, 0.0),
    "pave": ((0.34, 0.335, 0.33), 0.75, 0.0, 0.0),
    "pave_dark": ((0.10, 0.10, 0.105), 0.60, 0.0, 0.0),
    "pave_pale": ((0.63, 0.62, 0.59), 0.70, 0.0, 0.0),
    "teak": ((0.33, 0.21, 0.12), 0.60, 0.0, 0.0),
    "white": ((0.86, 0.86, 0.84), 0.55, 0.0, 0.0),
    "cream": ((0.80, 0.74, 0.62), 0.70, 0.0, 0.0),
    "charcoal": ((0.05, 0.05, 0.055), 0.75, 0.0, 0.0),
    "tile": ((0.70, 0.86, 0.88), 0.25, 0.0, 0.0),
    "tile_dark": ((0.05, 0.16, 0.22), 0.25, 0.0, 0.0),
    "leaf": ((0.045, 0.15, 0.04), 0.85, 0.0, 0.0),
    "leaf2": ((0.09, 0.21, 0.05), 0.85, 0.0, 0.0),
    "soil": ((0.05, 0.035, 0.025), 0.95, 0.0, 0.0),
    "trunk": ((0.15, 0.115, 0.085), 0.9, 0.0, 0.0),
    "asphalt": ((0.03, 0.03, 0.032), 0.85, 0.0, 0.0),
    "line_yellow": ((0.85, 0.60, 0.04), 0.60, 0.0, 0.0),
    "line_white": ((0.85, 0.85, 0.85), 0.60, 0.0, 0.0),
    "red": ((0.45, 0.03, 0.04), 0.60, 0.0, 0.0),
    "brass": ((0.70, 0.52, 0.22), 0.30, 1.0, 0.0),
    "bottle": ((0.10, 0.30, 0.16), 0.15, 0.3, 0.6),
    # light
    "warm": ((1.0, 0.70, 0.40), 0.9, 0.0, 2.6),              # lit apartment wall behind the glass
    "warm_soft": ((1.0, 0.78, 0.52), 0.9, 0.0, 1.3),
    "office": ((1.0, 0.90, 0.76), 0.9, 0.0, 1.8),            # lit office wall
    "ceil": ((1.0, 0.82, 0.58), 0.9, 0.0, 5.0),              # ceiling light panel
    "glow": ((1.0, 0.76, 0.46), 0.9, 0.0, 9.0),              # lamp heads, strips
    "glow_white": ((1.0, 0.97, 0.92), 0.9, 0.0, 9.0),
    "neon_pink": ((1.0, 0.10, 0.45), 0.9, 0.0, 14.0),
    "neon_cyan": ((0.10, 0.85, 1.0), 0.9, 0.0, 14.0),
    "neon_amber": ((1.0, 0.50, 0.08), 0.9, 0.0, 12.0),
    "neon_violet": ((0.55, 0.20, 1.0), 0.9, 0.0, 14.0),
    "pool_light": ((0.25, 0.90, 1.0), 0.9, 0.0, 5.0),
    "sign_blue": ((0.01, 0.13, 0.75), 0.5, 0.0, 2.5),         # the parking sign field
    "screen": ((0.35, 0.55, 1.0), 0.9, 0.0, 3.0),
    # people (simple figures; Ryan asked for crowds)
    "skin_a": ((0.78, 0.57, 0.44), 0.7, 0.0, 0.0),
    "skin_b": ((0.52, 0.35, 0.25), 0.7, 0.0, 0.0),
    "skin_c": ((0.27, 0.17, 0.12), 0.7, 0.0, 0.0),
    "hair": ((0.03, 0.025, 0.02), 0.6, 0.0, 0.0),
    "cloth_navy": ((0.03, 0.05, 0.12), 0.8, 0.0, 0.0),
    "cloth_black": ((0.02, 0.02, 0.022), 0.8, 0.0, 0.0),
    "cloth_white": ((0.80, 0.80, 0.78), 0.8, 0.0, 0.0),
    "cloth_red": ((0.50, 0.04, 0.05), 0.8, 0.0, 0.0),
    "cloth_tan": ((0.55, 0.43, 0.30), 0.8, 0.0, 0.0),
    "cloth_olive": ((0.16, 0.19, 0.09), 0.8, 0.0, 0.0),
    "cloth_denim": ((0.10, 0.17, 0.30), 0.8, 0.0, 0.0),
    "cloth_pink": ((0.75, 0.30, 0.42), 0.8, 0.0, 0.0),
}
# key: (rgb, opacity face-on, opacity at grazing angles, roughness, metallic)
GLASS = {
    "glass": ((0.006, 0.014, 0.036), 0.50, 0.95, 0.03, 0.45),        # the towers' dark blue-black glass
    "glass_shop": ((0.02, 0.035, 0.05), 0.16, 0.70, 0.03, 0.3),      # storefronts, lounge: you see in
    "glass_rail": ((0.05, 0.07, 0.08), 0.12, 0.55, 0.04, 0.2),       # balcony and deck balustrades
    "glass_bridge": ((0.012, 0.03, 0.055), 0.24, 0.85, 0.03, 0.4),
    "water": ((0.01, 0.20, 0.27), 0.62, 0.92, 0.04, 0.0),
}
NO_SHADOW = ("glass", "water", "warm", "office", "ceil", "glow", "neon", "pool_light", "sign_blue", "screen",
             "line_")
M = {}
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _usage(m):
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        try:
            mel.set_base_material_usage(m, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: instanced-mesh usage not flagged on {m.get_name()}: {e}")


def _const(m, val, prop, y):
    k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -250, y)
    k.set_editor_property("r", float(val))
    mel.connect_material_property(k, "", prop)


def _new_or_load(name):
    path = f"{ASSETS}/{name}"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        m = unreal.load_asset(path)
        if m is not None:
            return m, False
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    return tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew()), True


def _flat(name, rgb, rough, metal, glow, rebuild):
    m, new = _new_or_load(name)
    if not (new or rebuild):
        return m
    mel.delete_all_material_expressions(m)
    _usage(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -500, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    if glow:
        g = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, 200)
        k = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -500, 250)
        k.set_editor_property("r", float(glow))
        mel.connect_material_expressions(c, "", g, "A")
        mel.connect_material_expressions(k, "", g, "B")
        mel.connect_material_property(g, "", MP.MP_EMISSIVE_COLOR)
    _const(m, rough, MP.MP_ROUGHNESS, 400)
    _const(m, metal, MP.MP_METALLIC, 500)
    mel.recompile_material(m)
    return m


def _glass(name, rgb, lo, hi, rough, metal, rebuild):
    """Two-sided translucent glass, clearer face-on and more mirror-like at grazing angles (city_enterable's
    lobby-glass recipe, own colours)."""
    m, new = _new_or_load(name)
    if not (new or rebuild):
        return m
    mel.delete_all_material_expressions(m)
    m.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property("two_sided", True)
    for prop, val in (("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING),
                      ("screen_space_reflections", False), ("allow_front_layer_translucency", False)):
        try:
            m.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  glass property {prop} not set on {name}: {e}")
    _usage(m)
    c = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -700, 0)
    c.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(c, "", MP.MP_BASE_COLOR)
    fr = mel.create_material_expression(m, unreal.MaterialExpressionFresnel, -700, 300)
    fr.set_editor_property("exponent", 3.0)
    a = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 450)
    a.set_editor_property("r", float(lo))
    b = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -700, 520)
    b.set_editor_property("r", float(hi))
    lerp = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, 400)
    mel.connect_material_expressions(a, "", lerp, "A")
    mel.connect_material_expressions(b, "", lerp, "B")
    mel.connect_material_expressions(fr, "", lerp, "Alpha")
    mel.connect_material_property(lerp, "", MP.MP_OPACITY)
    for val, prop, y in ((rough, MP.MP_ROUGHNESS, 200), (metal, MP.MP_METALLIC, 300), (1.0, MP.MP_SPECULAR, 100)):
        _const(m, val, prop, y)
    mel.recompile_material(m)
    return m


def materials(rebuild=False):
    """Load (or make) every twin material. rebuild=True rewrites the ones that exist (the podium script does)."""
    made = 0
    for key, (rgb, rough, metal, glow) in FLAT.items():
        M[key] = _flat("M_Twin_" + key, rgb, rough, metal, glow, rebuild)
        made += 1
    for key, (rgb, lo, hi, rough, metal) in GLASS.items():
        M[key] = _glass("M_Twin_" + key, rgb, lo, hi, rough, metal, rebuild)
        made += 1
    for key, m in M.items():
        if m is None:
            raise RuntimeError(f"material {key} could not be made in {ASSETS}")
    log(f"materials: {made} own materials ready in {ASSETS} (rebuild={rebuild}); no shared material touched")


# ------------------------------------------------------------------ actors
def destroy_own(prefix):
    """Destroy every actor whose label starts with this script's own TWIN_<PART>_ prefix. Nothing else."""
    if not prefix.startswith(ROOT) or len(prefix) <= len(ROOT):
        raise RuntimeError("refusing to destroy with a prefix that is not TWIN_<PART>_")
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(prefix)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {prefix}* actors (nothing else touched)")
    return len(gone)


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_BB = {}


def mesh_bb(path):
    if path not in _BB:
        _BB[path] = unreal.load_asset(path).get_bounding_box()
    return _BB[path]


def ism_actor(label, folder, mesh, mat, transforms, shadow=True, collide=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    if not collide:
        try:
            comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        except Exception:  # noqa: BLE001
            pass
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    return a


class Batch:
    """Queues instances by (tag, mesh, material key); flush() makes one instanced actor per group.
    Labels are <prefix><tag>_<material>_<mesh>, folder City/Twin/<Part>."""

    def __init__(self, prefix, part):
        self.prefix = prefix
        self.folder = FOLDER + "/" + part
        self.q = {}
        self.texts = []
        self.lights = []
        self.nocollide = set()
        self.seq = 0

    def _put(self, tag, mesh, mk, t):
        if mk is not None and mk not in M:
            raise KeyError(f"material key {mk!r} is not loaded")
        self.q.setdefault((tag, mesh, mk), []).append(t)

    # axis-aligned box from its extents
    def bx(self, tag, mk, x0, x1, y0, y1, z0, z1):
        sx, sy, sz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
        if min(sx, sy, sz) < 0.5:
            return
        self._put(tag, CUBE, mk, xform((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                       sx / 100.0, sy / 100.0, sz / 100.0))

    # the same in a lot's frame: v0..v1 from the AXIS-side edge
    def uv(self, tag, mk, lot, x0, x1, v0, v1, z0, z1):
        y0, y1 = lot.yy(v0, v1)
        self.bx(tag, mk, x0, x1, y0, y1, z0, z1)

    # a box by centre and size, turned
    def rbox(self, tag, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(tag, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, tag, mk, x, y, z0, z1, r, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(tag, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    def rod(self, tag, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(tag, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, tag, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(tag, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, tag, path, x, y, z_floor, yaw=0.0, s=1.0):
        """A real project mesh with its own materials, its lowest point on z_floor."""
        bb = mesh_bb(path)
        self._put(tag, path, None, xform(x, y, z_floor - bb.min.z * s, yaw, 0.0, 0.0, s, s, s))

    def text(self, tag, text, x, y, z, yaw, size, rgb=(255, 255, 255)):
        self.texts.append((tag, text, x, y, z, yaw, size, rgb))

    def light(self, tag, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((tag, x, y, z, intensity, radius, rgb))

    def no_collision(self, *tags):
        self.nocollide.update(tags)

    def flush(self):
        n = 0
        for (tag, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], str(kv[0][2]), kv[0][1])):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{self.prefix}{tag}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", self.folder, mesh,
                      M[mk] if mk else None, ts, shadow, tag not in self.nocollide)
            n += len(ts)
        for t in self.texts:
            self._text_now(*t)
        for li in self.lights:
            self._light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        bump("pieces", n)
        bump("actors", len(self.q) + len(self.texts) + len(self.lights))
        self.q, self.texts, self.lights = {}, [], []
        return n

    def _text_now(self, tag, text, x, y, z, yaw, size, rgb):
        a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                       unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {tag}: {e}")
        try:
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
        except Exception as e:  # noqa: BLE001
            log(f"  text material not set for {tag}: {e}")
        try:
            c.set_editor_property("cast_shadow", False)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(f"{self.prefix}sign_{tag}_{self.seq}")
        self.seq += 1
        a.set_folder_path(self.folder + "/Signs")

    def _light_now(self, tag, x, y, z, intensity, radius, rgb):
        a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        try:
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        except Exception:  # noqa: BLE001
            pass
        c.set_editor_property("intensity", float(intensity))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
        c.set_editor_property("cast_shadows", False)
        try:
            a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
        except Exception:  # noqa: BLE001
            pass
        a.set_actor_label(f"{self.prefix}light_{tag}_{self.seq}")
        self.seq += 1
        a.set_folder_path(self.folder + "/Lights")


# ------------------------------------------------------------------ small shared builders
def spans(a0, a1, holes):
    """The parts of a0..a1 left after cutting out the (h0, h1) holes."""
    out, cur = [], a0
    for h0, h1 in sorted(holes):
        h0, h1 = max(h0, a0), min(h1, a1)
        if h1 <= h0:
            continue
        if h0 > cur:
            out.append((cur, h0))
        cur = max(cur, h1)
    if cur < a1:
        out.append((cur, a1))
    return out


def rect_minus(b, tag, mk, x0, x1, y0, y1, z0, z1, holes):
    """A slab x0..x1, y0..y1 with rectangular holes (hx0, hx1, hy0, hy1) cut out, as boxes that butt edge to edge."""
    holes = [h for h in holes if h[0] < x1 and h[1] > x0 and h[2] < y1 and h[3] > y0]
    xs = sorted({x0, x1} | {min(max(h[0], x0), x1) for h in holes} | {min(max(h[1], x0), x1) for h in holes})
    for i in range(len(xs) - 1):
        a, c = xs[i], xs[i + 1]
        if c - a < 0.5:
            continue
        cut = [(h[2], h[3]) for h in holes if h[0] < c - 0.01 and h[1] > a + 0.01]
        for s0, s1 in spans(y0, y1, cut):
            b.bx(tag, mk, a, c, s0, s1, z0, z1)


def stair(b, tag, x, y, z_bot, z_top, run_dir, width, mk="pave", going=30.0, cross="y"):
    """A straight flight of real treads from (x, y, z_bot) rising toward run_dir (+1/-1) along x (cross='y') or
    along y (cross='x'); x, y is the centre of the bottom edge. Returns the run length."""
    rise = z_top - z_bot
    n = max(1, int(math.ceil(rise / 16.0)))
    h = rise / n
    for i in range(n):
        a0 = i * going
        zt = z_bot + (i + 1) * h
        if cross == "y":
            xa, xb = x + run_dir * a0, x + run_dir * (n * going)
            b.bx(tag, mk, min(xa, xb), max(xa, xb), y - width / 2.0, y + width / 2.0, zt - h, zt)
        else:
            ya, yb = y + run_dir * a0, y + run_dir * (n * going)
            b.bx(tag, mk, x - width / 2.0, x + width / 2.0, min(ya, yb), max(ya, yb), zt - h, zt)
    return n * going


def planter(b, tag, x0, x1, y0, y1, z, h=55.0, rng=None, tree=False):
    """A dark steel planter box with soil and clipped planting (boxes of leaf); a palm when tree is set."""
    b.bx(tag + "_box", "frame_matte", x0, x1, y0, y1, z, z + h)
    b.bx(tag + "_soil", "soil", x0 + 6, x1 - 6, y0 + 6, y1 - 6, z + h, z + h + 2.0)
    b.bx(tag + "_hedge", "leaf", x0 + 10, x1 - 10, y0 + 10, y1 - 10, z + h + 2.0, z + h + 42.0)
    w, d = x1 - x0, y1 - y0
    n = max(1, int(max(w, d) / 160.0))
    for i in range(n):
        t = (i + 0.5) / n
        cx = x0 + w * t if w >= d else (x0 + x1) / 2.0
        cy = y0 + d * t if d > w else (y0 + y1) / 2.0
        r = min(w, d) * 0.42
        b.ell(tag + "_puff", "leaf2", cx, cy, z + h + 55.0, r, r, 38.0)
    if tree:
        try:
            hh = mesh_bb(MESH_PALM)
            s = 520.0 / max(1.0, hh.max.z - hh.min.z)
            b.mesh(tag + "_palm", MESH_PALM, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z + h,
                   yaw=(rng.uniform(0.0, 360.0) if rng else 0.0), s=s)
        except Exception as e:  # noqa: BLE001
            log(f"  palm mesh not used ({e})")


def glass_rail(b, tag, x0, x1, y0, y1, z, h=110.0):
    """A glass balustrade along a straight axis-aligned line (x0==x1 or y0==y1) standing on z."""
    t = 3.0
    if abs(x1 - x0) < 0.01:
        b.bx(tag + "_pane", "glass_rail", x0 - t / 2, x0 + t / 2, min(y0, y1), max(y0, y1), z + 6.0, z + h - 4.0)
        b.bx(tag + "_shoe", "frame", x0 - 4, x0 + 4, min(y0, y1), max(y0, y1), z, z + 6.0)
        b.bx(tag + "_cap", "steel", x0 - 3, x0 + 3, min(y0, y1), max(y0, y1), z + h - 4.0, z + h)
    else:
        b.bx(tag + "_pane", "glass_rail", min(x0, x1), max(x0, x1), y0 - t / 2, y0 + t / 2, z + 6.0, z + h - 4.0)
        b.bx(tag + "_shoe", "frame", min(x0, x1), max(x0, x1), y0 - 4, y0 + 4, z, z + 6.0)
        b.bx(tag + "_cap", "steel", min(x0, x1), max(x0, x1), y0 - 3, y0 + 3, z + h - 4.0, z + h)


# ------------------------------------------------------------------ faces and facades
# A face is (kind, c, o, a0, a1): kind "x" is a wall in the plane x = c running along y from a0 to a1, kind "y" a
# wall in the plane y = c running along x; o (+1/-1) is the outward direction on that axis. Depth d is measured
# from the face plane, + outward.
def lot_faces(lot, x0, x1, v0, v1):
    y0, y1 = lot.yy(v0, v1)
    return {"axis": ("y", lot.y(v0), -lot.s, x0, x1), "far": ("y", lot.y(v1), lot.s, x0, x1),
            "W": ("x", x0, -1.0, y0, y1), "E": ("x", x1, 1.0, y0, y1)}


def vbay(lot, k, n):
    """Bay index along an E or W face for bay k counted from the AXIS side (faces run from low y to high y)."""
    return k if lot.s > 0 else n - 1 - k


def fbox(b, tag, mk, face, a0, a1, d0, d1, z0, z1):
    kind, c, o = face[0], face[1], face[2]
    lo, hi = c + o * d0, c + o * d1
    if lo > hi:
        lo, hi = hi, lo
    if kind == "x":
        b.bx(tag, mk, lo, hi, a0, a1, z0, z1)
    else:
        b.bx(tag, mk, a0, a1, lo, hi, z0, z1)


def face_point(face, a, d):
    """World (x, y) of the point at `a` along the face and depth d from it."""
    kind, c, o = face[0], face[1], face[2]
    return (c + o * d, a) if kind == "x" else (a, c + o * d)


def face_yaw(face):
    """The way a sign on this face looks (outward)."""
    kind, o = face[0], face[2]
    if kind == "x":
        return 0.0 if o > 0 else 180.0
    return 90.0 if o > 0 else -90.0


def curtain(b, tag, face, n0, n1, mode, rng, openings=(), glass="glass", lit="apt", p_lit=0.45, fins=True,
            room=400.0):
    """The towers' curtain wall on one face for storeys n0..n1: a black spandrel at every slab edge, glass, the
    strong vertical fin grid, and lit rooms behind the glass (real partition walls and ceilings, not a painted
    facade). mode "balcony" sets the glass line back BALC cm behind a glass balustrade, with a dividing wall
    between apartments. openings are (a0, a1, first storey, last storey): nothing is built there (a bridge door).
    """
    a0, a1 = face[3], face[4]
    length = a1 - a0
    nb = max(1, int(round(length / BAY)))
    step = length / nb
    rec = BALC if mode == "balcony" else 0.0
    nr = max(1, int(round(length / room)))
    rs = length / nr
    for n in range(n0, n1 + 1):
        z0, z1 = F(n), F(n + 1)
        cut = [(h0, h1) for (h0, h1, f0, f1) in openings if f0 <= n <= f1]
        for s0, s1 in spans(a0, a1, cut):
            fbox(b, tag + "_spandrel", "frame", face, s0, s1, -8.0, 5.0, z0 - 45.0, z0 + 22.0)
            fbox(b, tag + "_glass", glass, face, s0, s1, -rec - 5.0, -rec - 1.0, z0 + 22.0, z1 - 45.0)
            if mode == "balcony":
                fbox(b, tag + "_balustrade", "glass_rail", face, s0, s1, -4.0, -1.0, z0 + 22.0, z0 + 118.0)
                fbox(b, tag + "_railcap", "steel", face, s0, s1, -6.0, 1.0, z0 + 118.0, z0 + 123.0)
        if mode == "balcony":
            for k in range(1, nr):
                a = a0 + k * rs
                if any(h0 - 8.0 < a < h1 + 8.0 for h0, h1 in cut):
                    continue
                fbox(b, tag + "_divider", "frame_matte", face, a - 6.0, a + 6.0, -rec, -10.0, z0 + 22.0, z1 - 45.0)
        for k in range(nr):
            r0, r1 = a0 + k * rs, a0 + (k + 1) * rs
            if any(h0 < r1 and h1 > r0 for h0, h1 in cut):
                continue
            u = rng.random()
            if lit == "apt":
                if u < p_lit:
                    mk = "warm" if rng.random() < 0.6 else "warm_soft"
                    fbox(b, tag + "_room", mk, face, r0 + 12.0, r1 - 12.0, -rec - 430.0, -rec - 426.0,
                         z0 + 1.0, z1 - SLAB - 1.0)
                elif u < p_lit + 0.2:
                    fbox(b, tag + "_room", "core", face, r0 + 12.0, r1 - 12.0, -rec - 430.0, -rec - 426.0,
                         z0 + 1.0, z1 - SLAB - 1.0)
            elif lit == "office":
                if u < p_lit:
                    fbox(b, tag + "_ceiling", "ceil", face, r0 + 60.0, r1 - 60.0, -560.0, -90.0,
                         z1 - SLAB - 5.0, z1 - SLAB - 1.0)
                    if rng.random() < 0.4:
                        fbox(b, tag + "_room", "office", face, r0 + 12.0, r1 - 12.0, -704.0, -700.0,
                             z0 + 1.0, z1 - SLAB - 1.0)
            elif lit == "lounge":
                fbox(b, tag + "_ceiling", "ceil", face, r0 + 40.0, r1 - 40.0, -420.0, -60.0,
                     z1 - SLAB - 5.0, z1 - SLAB - 1.0)
    if fins:
        for k in range(nb + 1):
            a = a0 + k * step
            run0 = None
            for n in range(n0, n1 + 2):
                blocked = n > n1 or any(h0 - 1.0 < a < h1 + 1.0 and f0 <= n <= f1 for (h0, h1, f0, f1) in openings)
                if not blocked and run0 is None:
                    run0 = n
                if blocked and run0 is not None:
                    fbox(b, tag + "_fin", "frame", face, a - 6.0, a + 6.0, -10.0, 24.0, F(run0) - 45.0, F(n) - 45.0)
                    run0 = None


def storefront(b, tag, face, n_bays, doors=(), gaps=None):
    """Storeys 1-3 of a podium face: black posts at the bay lines, a band at each floor, clear shop glass, and a
    real doorway (an open 3.2 m gap under a canopy) in each bay listed in doors. gaps is {bay: last storey}: no
    glass and no post up to that storey (the entrance portal, a garage mouth)."""
    gaps = gaps or {}
    a0, a1 = face[3], face[4]
    step = (a1 - a0) / n_bays
    top = F(4) - 60.0
    for k in range(n_bays + 1):
        a = a0 + k * step
        g = min(gaps.get(k - 1, 0), gaps.get(k, 0)) if 0 < k < n_bays else 0
        fbox(b, tag + "_post", "frame", face, a - 22.0, a + 22.0, -14.0, 16.0, F(g + 1) if g else Z0, top)
    for n in (1, 2, 3):
        z0, z1 = F(n), F(n + 1)
        cut = [(a0 + k * step, a0 + (k + 1) * step) for k, g in gaps.items() if g > n]
        zb0, zb1 = (z1 - 60.0, z1 + 26.0) if n == 3 else (z1 - 45.0, z1 + 22.0)
        for s0, s1 in spans(a0, a1, cut):
            fbox(b, tag + "_band", "frame", face, s0, s1, -10.0, 12.0, zb0, zb1)
        for k in range(n_bays):
            if gaps.get(k, 0) >= n:
                continue
            b0, b1 = a0 + k * step + 22.0, a0 + (k + 1) * step - 22.0
            if n == 1 and k in doors:
                m = (b0 + b1) / 2.0
                fbox(b, tag + "_glass", "glass_shop", face, b0, m - 166.0, -5.0, -1.0, z0 + 8.0, z1 - 45.0)
                fbox(b, tag + "_glass", "glass_shop", face, m + 166.0, b1, -5.0, -1.0, z0 + 8.0, z1 - 45.0)
                fbox(b, tag + "_glass", "glass_shop", face, m - 160.0, m + 160.0, -5.0, -1.0, z0 + 276.0, z1 - 45.0)
                fbox(b, tag + "_sill", "frame", face, b0, m - 166.0, -8.0, 6.0, z0, z0 + 8.0)
                fbox(b, tag + "_sill", "frame", face, m + 166.0, b1, -8.0, 6.0, z0, z0 + 8.0)
                fbox(b, tag + "_doorframe", "frame", face, m - 166.0, m - 160.0, -12.0, 12.0, z0, z0 + 276.0)
                fbox(b, tag + "_doorframe", "frame", face, m + 160.0, m + 166.0, -12.0, 12.0, z0, z0 + 276.0)
                fbox(b, tag + "_doorframe", "frame", face, m - 160.0, m + 160.0, -12.0, 12.0, z0 + 270.0, z0 + 276.0)
                # the canopy stays inside the lot (the podium face is 1 m in from the lot edge)
                fbox(b, tag + "_canopy", "frame", face, m - 240.0, m + 240.0, 12.0, 95.0, z0 + 300.0, z0 + 314.0)
                fbox(b, tag + "_canopy_glow", "glow", face, m - 200.0, m + 200.0, 40.0, 50.0, z0 + 296.0, z0 + 300.0)
            else:
                fbox(b, tag + "_glass", "glass_shop", face, b0, b1, -5.0, -1.0, z0 + 8.0, z1 - 45.0)
                fbox(b, tag + "_sill", "frame", face, b0, b1, -8.0, 6.0, z0, z0 + 8.0)


def escalator(b, tag, x, y, z_bot, hx, hy, rise, width=110.0):
    """An escalator from the centre of its bottom edge (x, y, z_bot), rising `rise` along the unit heading
    (hx, hy) at 30 degrees: real treads, an inclined truss under them, glass balustrades and handrails, and a
    landing plate at each end. Returns (x, y) of the centre of its top edge."""
    run = rise / math.tan(math.radians(30.0))
    n = max(2, int(round(rise / 20.0)))
    h = rise / n
    g = run / n
    yaw = math.degrees(math.atan2(hy, hx))
    px, py = -hy, hx
    along_x = abs(hx) > 0.5
    for i in range(n):
        cx, cy = x + hx * (i + 0.5) * g, y + hy * (i + 0.5) * g
        zt = z_bot + (i + 1) * h
        if along_x:
            b.bx(tag + "_tread", "steel", cx - g / 2.0, cx + g / 2.0, cy - width / 2.0, cy + width / 2.0,
                 zt - h - 3.0, zt)
        else:
            b.bx(tag + "_tread", "steel", cx - width / 2.0, cx + width / 2.0, cy - g / 2.0, cy + g / 2.0,
                 zt - h - 3.0, zt)
    slope = math.hypot(run, rise)
    mx, my, mz = x + hx * run / 2.0, y + hy * run / 2.0, z_bot + rise / 2.0
    b.rbox(tag + "_truss", "frame", mx, my, mz - 38.0, slope, width + 36.0, 40.0, yaw=yaw, pitch=30.0)
    for s in (-1.0, 1.0):
        ox, oy = px * s * (width / 2.0 + 8.0), py * s * (width / 2.0 + 8.0)
        b.rbox(tag + "_skirt", "frame_matte", mx + ox, my + oy, mz + 2.0, slope, 14.0, 44.0, yaw=yaw, pitch=30.0)
        b.rbox(tag + "_balustrade", "glass_rail", mx + ox, my + oy, mz + 66.0, slope, 3.0, 84.0, yaw=yaw, pitch=30.0)
        b.rbox(tag + "_handrail", "charcoal", mx + ox, my + oy, mz + 112.0, slope + 30.0, 9.0, 8.0, yaw=yaw,
               pitch=30.0)
    for (ex, ey, ez, sgn) in ((x, y, z_bot, -1.0), (x + hx * run, y + hy * run, z_bot + rise, 1.0)):
        cx, cy = ex + hx * sgn * 60.0, ey + hy * sgn * 60.0
        if along_x:
            b.bx(tag + "_plate", "steel", cx - 60.0, cx + 60.0, cy - width / 2.0 - 14.0, cy + width / 2.0 + 14.0,
                 ez - 4.0, ez + 0.6)
        else:
            b.bx(tag + "_plate", "steel", cx - width / 2.0 - 14.0, cx + width / 2.0 + 14.0, cy - 60.0, cy + 60.0,
                 ez - 4.0, ez + 0.6)
    return x + hx * run, y + hy * run


def xbrace(b, tag, mk, x, y0, y1, z0, z1, t=22.0):
    """An X of two diagonals in the plane x = const between (y0, z0) and (y1, z1)."""
    dy, dz = y1 - y0, z1 - z0
    ln = math.hypot(dy, dz)
    ang = math.degrees(math.atan2(dz, abs(dy)))
    cy, cz = (y0 + y1) / 2.0, (z0 + z1) / 2.0
    b.rbox(tag, mk, x, cy, cz, ln, t, t, yaw=90.0, pitch=ang)
    b.rbox(tag, mk, x, cy, cz, ln, t, t, yaw=90.0, pitch=-ang)
