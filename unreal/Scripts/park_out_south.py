"""park_out_south (job 303): parking fix on out_south.py (base: main) - hide the Strip garage.

SWARM.md, job table row 303, word for word:
"| 303 | `park_out_south` | Parking fix on out_south.py (base: main): hide the garage; see Parking | `osoux_` | `City/Outskirts/South` |  | open |"

SWARM.md, "Parking, beaches and channel mansions (300-324, Dec 13)", job 303, word for word:
"- **303 `park_out_south`** (`out_south.py`): **Keep it, hidden:** The Strip is a hub (hotels, arena): keep its garage, hidden
(wrapped with shops and a marquee face, rooftop pool club or lounge)."

Ryan (Dec 13, SWARM.md, the parking rule): "One thing I am noticing is random parking structures way away from anything
that would need it. No parking downtown though. Parking has to be wise, not random... Oh, don't worry, up on the hill
3 miles away is a parking structure."
Ryan (Dec 13, SWARM.md, the utopia rule): every city job adds places where people gather and talk (clubs, bars, pubs,
lounges, rooftop terraces with views, pools, cafes, plazas with seating) on top of what is built.

How this script answers it (additive wrap, run AFTER out_south.py): out_south.py on main builds one 4-6 deck garage on
its `parking` block (D-S6 today: 50 x 50 m at the block centre, 4 decks), with open screened decks. This script finds
that garage in the live level (its `osoux_gar_slab` / `osoux_gar_core` bounds, verified against the block the theme
assigns), reads its real centre, base height and deck count from those bounds, and wraps it:
  - ground floor: a one-storey liner of lit shops on all four street faces (freestanding pavilions on their own stone
    foundations between the garage plinth edge and the EDGE_KEEP line), each unit a real shallow room behind recessed
    glass (lit back wall, display plinth and goods, ceiling glow, door with brass handle), a fascia sign with an
    invented name, and a striped awning over the forecourt. The north (front) face keeps a 12 m vehicle portal aligned
    with the garage ramp bay, with an entry canopy, barrier arm, "P" totem, a dark drive lane and a waiting car.
  - upper decks: fin-and-band cladding hung 6 cm proud of the garage screens on every face (white stone fins, a dark
    spandrel band at every deck slab, stone base rail and coping), so the open decks and parked cars no longer show
    from the street; the screens behind the fins keep the ventilation read.
  - marquee face: a lit sign cabinet with chase bulbs and the name SOLSTICE ROOFTOP across the front (north) face.
  - rooftop pool club on the top deck (inside the existing parapet, clear of the stair core): a deck slab, a rimmed
    pool with a swim-up bar (stools in the water, back shelf with bottles, canopy with its name), three curtained
    cabanas with daybeds, loungers with umbrellas, cafe tables, a fire-pit lounge, planted beds, palms in planters,
    festoon lights on poles, uplights in the pool and warm/cool point lights (no people).
What it does NOT do: it never moves, hides or deletes any existing actor. The garage, its plinth, screens, cars,
palms and paving all stay exactly as out_south.py built them. At the start it destroys only actors labelled
osoux_pk_* (its own wrap from a previous run), so a re-run gives the same wrap and removing osoux_pk_* uncovers the
garage again. If the garage is not found (out_south.py not run yet, or built somewhere else than the theme says),
it logs the found bounds and builds nothing for that garage.
Label prefix osoux_pk_ (inside the job's osoux_ family, distinct so the district is never destroyed), folder
City/Outskirts/South. Engine shapes and existing materials only, no new assets. Invented names only, no people.

Rules this script keeps:
- Additions only. "Removes" is nothing. The only destroy call is on osoux_pk_* actors at the start, after every
  material has loaded (a missing material stops the run with the old wrap intact).
- Every piece is checked with city_clear.Clearance before it is queued and claimed after, all checks for a group
  before any of its claims (the fix2_out_south lesson). Liner and cladding boxes butt the garage faces with margin 0
  and a real 2-6 cm gap, so they clear the garage's own boxes without touching them. Anything blocked, with no
  ground, or on ground varying more than SLOPE_BUILD is skipped and logged.
- Buildings stay EDGE_KEEP (15 m) inside the block line; awnings, the entry canopy and forecourt furniture are
  checked projections over the existing ring paving, inside LINE_KEEP from the block line.
- A garage whose wrap builder fails is logged with its traceback and its queued pieces are dropped (Batch per garage).

Run in the live editor (PC session only, after out_south.py):
    py "Scripts/park_out_south.py"
Log: park_out_south.txt next to this script.
"""
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "osoux_pk_"
FOLDER = "City/Outskirts/South"
THEME = "strip"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only (copied from out_south.py, first choice first). A key with no loadable path stops the run
# before anything is destroyed (RULES checklist item 8). Every path below was checked under unreal/Content on main.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "glass": [SF + "MI_SF_Glass"],
    "int_boutique": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "int_jewel": [SF + "MI_SF_Panel_jewel", SF + "MI_SF_Panel_boutique"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_lounge": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "spandrel": [SF + "MI_SF_BlackStone", "/Game/City/Rooftops/M_Roof_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", "/Game/City/Rooftops/M_Roof_Grey"],
    "awning_stripe": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "drive": ["/Game/City/RealBuildings/M_RB_PlazaDark", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "line_white": ["/Game/City/Plazas/M_PLZ_White"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "glow_strip": ["/Game/Materials/Exterior/M_Ext_WarmStrip", "/Game/City/Signage/M_SGN_GlowWarm"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "carpet": ["/Game/City/RealBuildings/M_RBT_Awning2", LX + "M_Lifex_AwningRed"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
}

SHOP_NAMES = ["Velmara Boutique", "Cafe Solanna", "Orin Jewels", "Lumen Gallery", "Nocturne Bar", "Cafe Verano",
              "Argenta Gioia", "Studio Ostara", "Maison Velour", "Cafe Lirien", "Opalo Bar", "Atelier Solenne",
              "Terra Gioia", "Lumiere Cafe", "Bistro Cantor", "Vela Gioia"]
SHOP_INTS = ("int_boutique", "int_jewel", "int_cafe", "int_lounge")
SHOP_IDX = [0]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

GW = 5000.0            # garage footprint (out_south build_parking: 5000 x 5000)
LH = 320.0             # garage deck-to-deck height (out_south garage())
LINER_IN = 2650.0      # liner inner face: the garage plinth edge (2500 + RIM 150)
LINER_OUT = 2990.0     # liner outer face: 10 cm inside the EDGE_KEEP line (3000 from centre)
LINER_H = 480.0
CLAD_BOT = 600.0       # cladding bottom, garage-local z (a shadow band above the liner roofs)
CLAD_X0 = 2506.0       # cladding inner face: 6 cm proud of the garage screens (outer face 2500)
PORTAL0, PORTAL1 = 900.0, 2100.0   # vehicle portal in the north liner (garage-local y), at the ramp bay

NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing (copied from out_south.py)
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights. Flush makes one ISM actor
    per queue. One Batch per garage, merged only if that garage succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_used_labels = set()


def unique_label(label):
    """Text and light actors repeat one label per shop/unit; give each actor its own label so label lookups
    (the acts-by-label pattern in RULES.md) never collide."""
    if label not in _used_labels:
        _used_labels.add(label)
        return label
    n = 2
    while f"{label}_{n}" in _used_labels:
        n += 1
    out = f"{label}_{n}"
    _used_labels.add(out)
    return out


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
        log(f"  text alignment not set for {label}: {e}")
    a.set_actor_label(P + unique_label(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + unique_label(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ plan helpers (copied from out_south.py)
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side a block faces (out_south.py): S4 faces south onto the boulevard, everything else north."""
    return -90.0 if block.split("-")[1] == "S4" else 90.0


def assign_uses(blocks):
    """Whole blocks per use from THEMES (copied from out_south.py assign_uses, so the parking block found here is
    the block out_south.py actually built its garage on)."""
    mix = {k: v for k, v in DP.THEMES[THEME].items() if v > 0}
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items()}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    front = sorted((bl for bl in blocks if bl.split("-")[1] in ("S4", "S5")), key=OP.seed)
    back = sorted((bl for bl in blocks if bl.split("-")[1] not in ("S4", "S5")), key=OP.seed)
    pool = []
    for k in ("hotel_fountain", "marquee_mall", "club", "park", "parking"):
        pool += [k] * counts.get(k, 0)
    for k in counts:
        if k not in ("hotel_fountain", "marquee_mall", "club", "park", "parking"):
            pool += [k] * counts[k]
    uses = {}
    for bl in front + back:
        uses[bl] = pool.pop(0)
    return uses


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None.
    Copied from out_south.py."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers_light", tile=300.0, lift=0.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it (copied from out_south.py,
    with a `lift` so the entry lane's tops sit 1.5 cm above the existing ring paving instead of sharing its plane)."""
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                                  ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = clear.ground(wx, wy)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            bx0, bx1, by0, by1 = rect_bounds(wx, wy, tx, ty, f.yaw)
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0 + lift, pts["c"] + 6.0 + lift, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + lift, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


# ------------------------------------------------------------------ small parts (copied/adapted from out_south.py)
def palm(f, rng, lx, ly, z0, h, uplight=True):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot.
    Copied from out_south.py (the per-palm light is dropped; the roof festoon carries the light)."""
    lean = rng.uniform(-4.0, 4.0)
    la = rng.uniform(0.0, 360.0)
    segs = 7
    sh = (h - 60.0) / segs
    x, y = lx, ly
    for k in range(segs):
        r = 21.0 - k * 1.3
        dx, dy = rel(0.0, 0.0, la, math.sin(math.radians(lean)) * sh, 0.0)
        f.cyl("palm_trunk", "palm_bark", x + dx / 2.0, y + dy / 2.0, z0 + k * sh - 2.0, z0 + (k + 1) * sh, r)
        f.cyl("palm_ring", "palm_ring", x + dx, y + dy, z0 + (k + 1) * sh - 6.0, z0 + (k + 1) * sh, r + 2.5)
        x, y = x + dx, y + dy
    top = z0 + h - 60.0
    f.ell("palm_head", "palm_ring", x, y, top + 20.0, 34.0, 34.0, 55.0)
    n = 14
    for k in range(n):
        a = k * 360.0 / n + rng.uniform(-8.0, 8.0)
        ln = rng.uniform(320.0, 400.0)
        p = rng.uniform(-5.0, 30.0) if k % 3 == 0 else -rng.uniform(5.0, 30.0)
        p2 = p - rng.uniform(25.0, 40.0)
        l1, l2 = ln * 0.52, ln * 0.52
        rl = rng.uniform(-12.0, 12.0)
        cx, cy = rel(x, y, a, math.cos(math.radians(p)) * l1 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, top + 40.0 + math.sin(math.radians(p)) * l1 / 2.0, l1, 64.0, 4.0,
               yaw=a, pitch=p, roll=rl)
        ex = math.cos(math.radians(p)) * l1
        ez = top + 40.0 + math.sin(math.radians(p)) * l1
        cx, cy = rel(x, y, a, ex + math.cos(math.radians(p2)) * l2 / 2.0, 0.0)
        f.boxc("palm_frond", "frond", cx, cy, ez + math.sin(math.radians(p2)) * l2 / 2.0, l2, 40.0, 4.0,
               yaw=a, pitch=p2, roll=rl)
    if uplight:
        f.cyl("palm_uplight", "uplight", lx, ly, z0 - 1.0, z0 + 4.0, 18.0)
    bump("palms")


def topiary(f, lx, ly, z0, kind=0):
    """A carved stone planter with a clipped ball or cone topiary (from out_south.py, ball/cone only)."""
    s = 80.0
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0, z0 + 82.0, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0, z0 + 80.0, s - 4.0, s - 4.0)
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, z0 + 128.0, 50.0, 50.0, 50.0)
    else:
        f.cone("topiary", "box_leaf", lx, ly, z0 + 75.0, z0 + 230.0, 42.0)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width):
    """A long low stone planter with clipped shrubs and a flower edge (from out_south.py)."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", "flower_white", x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bistro_set(f, rng, lx, ly, z0, chairs=2):
    """A round cafe table with bistro chairs facing it and a square market umbrella (from out_south.py)."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(lx, ly, a, 70.0, 0.0)
        f.boxc("umb_panel", "umbrella", cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
    f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m (from out_south.py)."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)
    cf.box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    cf.box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    cf.box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


# ------------------------------------------------------------------ find the garage out_south.py built
def comp_bounds(a):
    """(cx, cy, z_bottom, z_top, size_x, size_y) per static-mesh component of an actor (the city_clear pattern)."""
    out = []
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        try:
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
        except Exception:  # noqa: BLE001
            continue
        out.append((o.x, o.y, o.z - e.z, o.z + e.z, 2.0 * e.x, 2.0 * e.y))
    return out


def scan_garage_actors():
    """Bounds of every osoux_ garage slab and stair-core actor in the level (district actors only; our own
    osoux_pk_* wrap actors never match the gar_ names)."""
    slabs, cores = [], []
    for a in ea.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith("osoux_"):
            continue
        if "gar_slab" in lab:
            slabs += comp_bounds(a)
        elif "gar_core_" in lab and "glass" not in lab:
            cores += comp_bounds(a)
    return slabs, cores


def locate_garage(block, slabs, cores):
    """The garage on `block` from its slab/core bounds, verified against out_south.py's build (5000 x 5000 at the
    block centre on a plinth, decks of 320 + a 160 top, core 600 x 600 at local (-2200, +2200)). Raises ValueError
    with what was found when the garage is missing or does not match, so the caller builds nothing for it."""
    ecx, ecy = block_centre(block)
    yaw = front_yaw(block)
    if not slabs:
        raise ValueError(f"no osoux_ gar_slab actor in the level (out_south.py run yet? it builds the garage on {block})")
    sx, sy, sz0, sz1, ssx, ssy = min(slabs, key=lambda s: (s[0] - ecx) ** 2 + (s[1] - ecy) ** 2)
    dist = math.hypot(sx - ecx, sy - ecy)
    if dist > 1500.0:
        raise ValueError(f"nearest gar_slab centre ({sx:.0f}, {sy:.0f}) is {dist:.0f} cm from the {block} centre "
                         f"({ecx:.0f}, {ecy:.0f}); not wrapping a garage that is not on this block")
    if abs(ssx - GW) > 80.0 or abs(ssy - GW) > 80.0:
        raise ValueError(f"gar_slab footprint {ssx:.0f} x {ssy:.0f} cm is not the {GW:.0f} cm square out_south.py builds")
    hgt = sz1 - sz0
    decks = int(round((hgt - 30.0) / LH))
    if decks < 1 or abs(hgt - (decks * LH + 30.0)) > 4.0:
        raise ValueError(f"gar_slab height {hgt:.0f} cm does not fit decks of {LH:.0f} + 30 (found centre "
                         f"{sx:.0f}, {sy:.0f}, base {sz0:.0f})")
    ox, oy = rel(sx, sy, yaw, -GW / 2.0 + 300.0, GW / 2.0 - 300.0)
    if not cores:
        raise ValueError("no osoux_ gar_core actor in the level to verify the garage yaw")
    cx0, cy0, cz0, cz1, csx, csy = min(cores, key=lambda s: (s[0] - ox) ** 2 + (s[1] - oy) ** 2)
    cdist = math.hypot(cx0 - ox, cy0 - oy)
    if cdist > 400.0 or abs(csx - 600.0) > 80.0 or abs(csy - 600.0) > 80.0 or abs((cz1 - cz0) - (decks * LH + 160.0)) > 4.0:
        raise ValueError(f"gar_core at ({cx0:.0f}, {cy0:.0f}) {csx:.0f} x {csy:.0f} x {cz1 - cz0:.0f} does not match the "
                         f"expected core at ({ox:.0f}, {oy:.0f}) for yaw {yaw:.0f}, {decks} decks")
    return {"block": block, "cx": sx, "cy": sy, "yaw": yaw, "base": sz0, "decks": decks}


# ------------------------------------------------------------------ the wrap
def face_specs():
    """(name, garage-local face centre (lx, ly), yaw offset from the garage frame, face length, runs along the face).
    Face frames have local +x outward, +y along the face. North/south liners carry the corners (length 5980, to the
    EDGE_KEEP corners); east/west liners butt between them (5300). The north runs leave the vehicle portal open."""
    return [
        ("north", (2500.0, 0.0), 0.0, 5980.0, [(-2990.0, PORTAL0), (PORTAL1, 2990.0)]),
        ("south", (-2500.0, 0.0), 180.0, 5980.0, [(-2990.0, 2990.0)]),
        ("east", (0.0, 2500.0), 90.0, 5300.0, [(-2650.0, 2650.0)]),
        ("west", (0.0, -2500.0), -90.0, 5300.0, [(-2650.0, 2650.0)]),
    ]


def liner_checks(clear, gf, g):
    """Check (do not claim, do not queue) every liner foundation and shop unit on all four faces. Returns the face
    data the queue step needs. All checks run before any claim: a unit box overlaps its own foundation's box, and
    foundation-first claiming would block every unit (the fix2_out_south lesson)."""
    block = g["block"]
    faces = []
    for name, (flx, fly), yoff, _flen, runs in face_specs():
        ff0 = gf.sub(flx, fly, yoff)
        for (u0, u1) in runs:
            run_len = u1 - u0
            uc_run = (u0 + u1) / 2.0
            zs = []
            for t in (0.0, 0.25, 0.5, 0.75, 1.0):
                wx, wy = ff0.world(320.0, u0 + run_len * t)
                zs.append(clear.ground(wx, wy))
            if any(z is None for z in zs):
                log(f"skip liner {name} run on {block}: no ground under part of it")
                faces.append({"face": name, "ok": False})
                continue
            mn, mx = min(zs), max(zs)
            if mx - mn > OP.SLOPE_BUILD:
                log(f"skip liner {name} run on {block}: ground varies {mx - mn:.0f} cm (more than SLOPE_BUILD)")
                faces.append({"face": name, "ok": False})
                continue
            oz = mx + 20.0
            rf = Frame(gf.b, ff0.ox, ff0.oy, oz, ff0.yaw)
            wx, wy = rf.world(320.0, uc_run)
            fx0, fx1, fy0, fy1 = rect_bounds(wx, wy, LINER_OUT - LINER_IN, run_len, rf.yaw)
            found_ok = clear.is_clear(fx0, fx1, fy0, fy1, mn - 100.0, oz, margin=0.0,
                                      what=f"liner foundation {name} {block}")
            found_box = (fx0, fx1, fy0, fy1, mn - 100.0, oz)
            n_units = max(1, int(round(run_len / 1400.0)))
            uw = run_len / n_units
            units = []
            for i in range(n_units):
                uu0, uu1 = u0 + uw * i, u0 + uw * (i + 1)
                uuc = (uu0 + uu1) / 2.0
                wx, wy = rf.world(323.0, uuc)
                ux0, ux1, uy0, uy1 = rect_bounds(wx, wy, 643.0, uw, rf.yaw)
                ok = clear.is_clear(ux0, ux1, uy0, uy1, mn - 10.0, oz + LINER_H + 30.0, margin=0.0,
                                    what=f"liner shop {name} {block} unit {i + 1}")
                units.append({"u0": uu0, "u1": uu1, "uc": uuc, "ok": ok,
                              "box": (ux0, ux1, uy0, uy1, mn - 10.0, oz + LINER_H + 30.0)})
            faces.append({"face": name, "ok": True, "rf": rf, "u0": u0, "u1": u1, "run_len": run_len, "uc_run": uc_run,
                          "mn": mn, "oz": oz, "found_ok": found_ok, "found_box": found_box, "uw": uw, "units": units})
    return faces


def queue_liner_run(b, fd, block):
    """Queue one checked liner run: foundation, party walls and piers once, then each cleared shop unit."""
    rf, oz, mn = fd["rf"], fd["oz"], fd["mn"]
    u0, run_len, uw, units = fd["u0"], fd["run_len"], fd["uw"], fd["units"]
    good = [u for u in units if u["ok"]]
    if not fd["found_ok"] or not good:
        return 0
    rf.box("pk_found", "plinth", 320.0, fd["uc_run"], mn - 100.0 - oz, 0.0, LINER_OUT - LINER_IN, run_len)
    rf.box("pk_roof", "roof", 246.0, fd["uc_run"], LINER_H - 16.0, LINER_H, 488.0, run_len)
    bounds = [u0 + uw * i for i in range(len(units) + 1)]
    for ub in bounds:
        rf.box("pk_party", "stone_white", 320.0, ub, 0.0, LINER_H - 16.0, LINER_OUT - LINER_IN, 8.0)
        rf.box("pk_pier", "white_panel", 486.0, ub, 0.0, LINER_H, 16.0, 28.0)   # front proud of roof edge and fascia
    built = 0
    for u in units:
        if not u["ok"]:
            continue
        idx = SHOP_IDX[0]
        SHOP_IDX[0] += 1
        name = SHOP_NAMES[idx % len(SHOP_NAMES)]
        interior = SHOP_INTS[idx % len(SHOP_INTS)]
        awn = "awning_stripe" if idx % 2 == 0 else "awning_cream"
        lift = 0.6 if idx % 2 else 0.0
        uc, uu0, uu1 = u["uc"], u["u0"], u["u1"]
        rf.box("pk_floor", "interior_floor", 320.0, uc, lift, 6.0 + lift, LINER_OUT - LINER_IN, uw)
        rf.box("pk_back", interior, 185.0, uc, 0.0, LINER_H - 16.0, 10.0, uw - 8.0)
        rf.box("pk_ceilglow", "soffit_glow", 305.0, uc, 436.0, 452.0, 230.0, uw - 120.0)
        rf.box("pk_display", "stone_trim", 300.0, uc - uw * 0.18, 6.0 + lift, 72.0 + lift, 150.0, uw * 0.42)
        for gi in range(3):
            rf.box("pk_goods", ("int_jewel", "brass", "stone_trim")[(idx + gi) % 3],
                   300.0, uc - uw * 0.18 + (gi - 1) * uw * 0.13, 72.0 + lift, 108.0 + lift + (gi % 2) * 10.0, 60.0, 80.0)
        door_y = uc
        for (g0, g1) in ((uu0 + 28.0, door_y - 54.0), (door_y + 54.0, uu1 - 28.0)):
            if g1 - g0 >= 20.0:
                rf.box("pk_glass", "shop_glass", 430.0, (g0 + g1) / 2.0, 50.0, 392.0, 3.0, g1 - g0)
        for (g0, g1) in ((uu0 + 28.0, door_y - 56.0), (door_y + 56.0, uu1 - 28.0)):
            if g1 - g0 >= 20.0:
                rf.box("pk_riser", "mullion", 433.0, (g0 + g1) / 2.0, 6.0 + lift, 50.0, 10.0, g1 - g0)
        rf.box("pk_head", "mullion", 431.0, uc, 384.0, 394.0, 8.0, uw - 40.0)
        ndiv = max(2, int(round(uw / 330.0)))
        for i in range(1, ndiv):
            rf.box("pk_mull", "mullion", 434.0, uu0 + uw * i / ndiv, 50.0, 384.0, 8.0, 7.0)
        rf.box("pk_door", "window_lit", 432.0, door_y, 6.0 + lift, 306.0, 4.0, 96.0)
        for s in (-1.0, 1.0):
            rf.box("pk_doorframe", "mullion", 434.0, door_y + s * 52.0, 6.0 + lift, 306.0, 8.0, 8.0)
        rf.box("pk_doorframe", "mullion", 434.0, door_y, 300.0, 310.0, 8.0, 112.0)
        rf.box("pk_handle", "brass", 438.0, door_y, 96.0, 101.0, 6.0, 44.0)
        rf.box("pk_fascia", "white_panel", 485.0, uc, 392.0, LINER_H, 14.0, uw)
        rf.box("pk_fascia_glow", "sign_glow", 493.0, uc, 406.0, 466.0, 2.0, uw - 170.0)
        rf.text("pk_shopname", name.upper(), 500.0, uc, 436.0, 62.0, (40, 30, 20))
        rf.box("pk_soffit", "soffit_glow", 455.0, uc, 386.0, 392.0, 70.0, uw - 30.0)
        for hx in (uc - uw * 0.3, uc, uc + uw * 0.3):
            rf.cyl("pk_hangrod", "black", 420.0, hx, 306.0, 436.0, 2.0)
        rf.box("pk_hangsign", "glow_strip", 420.0, uc, 298.0, 306.0, 6.0, uw * 0.66)
        rf.boxc("pk_awning", awn, 565.0, uc, 366.0, 159.0, uw - 64.0, 4.0, pitch=-19.0)
        rf.box("pk_valance", awn, 642.0, uc, 318.0, 342.0, 4.0, uw - 64.0)
        rf.light("pk_shop_light", 320.0, uc, 300.0, 500.0, 1100.0)
        built += 1
        bump("shop units")
    log(f"  liner {fd['face']} on {block}: {built} shop units")
    return built


def clad_checks(clear, gf, clad_top, block):
    """Check (do not claim) the fin cladding on all four faces. Lengths butt at the corners with margin 0."""
    out = []
    specs = [
        ("north", gf.sub(2500.0, 0.0, 0.0), 5036.0),
        ("south", gf.sub(-2500.0, 0.0, 180.0), 5036.0),
        ("east", gf.sub(0.0, 2500.0, 90.0), 5000.0),
        ("west", gf.sub(0.0, -2500.0, -90.0), 5000.0),
    ]
    for name, cf, length in specs:
        wx, wy = cf.world(12.0, 0.0)
        x0, x1, y0, y1 = rect_bounds(wx, wy, 12.0, length, cf.yaw)
        ok = clear.is_clear(x0, x1, y0, y1, gf.oz + CLAD_BOT - 5.0, gf.oz + clad_top + 5.0, margin=0.0,
                            what=f"cladding {name} {block}")
        out.append({"face": name, "cf": cf, "length": length, "ok": ok, "box": (x0, x1, y0, y1, gf.oz + CLAD_BOT - 5.0,
                                                                                  gf.oz + clad_top + 5.0)})
    return out


def queue_cladding(cd, decks, clad_top, block):
    if not cd["ok"]:
        return 0
    cf, length = cd["cf"], cd["length"]
    cf.box("pk_clad_band", "stone_trim", 12.0, 0.0, CLAD_BOT, CLAD_BOT + 48.0, 12.0, length)
    for k in range(1, decks + 1):
        cf.box("pk_clad_band", "spandrel", 12.0, 0.0, k * LH - 6.0, k * LH + 36.0, 12.0, length)
    cf.box("pk_clad_band", "stone_trim", 12.0, 0.0, clad_top - 42.0, clad_top, 12.0, length)
    n = max(2, int(round(length / 275.0)))
    bw = length / n
    for i in range(n):
        u = -length / 2.0 + bw * (i + 0.5)
        cf.box("pk_clad_fin", "stone_white", 12.0, u, CLAD_BOT, clad_top - 42.0, 10.0, 150.0)
    bump("cladding fins", n)
    log(f"  cladding {cd['face']} on {block}: {n} fins")
    return n


def marquee_checks(clear, gf, decks, block):
    """Check (do not claim) the north marquee cabinet and the portal lintel panel."""
    cab_bot, cab_top = decks * LH - 260.0, decks * LH + 170.0
    wx, wy = gf.world(2540.0, 0.0)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 44.0, 3800.0, gf.yaw)
    mq_ok = clear.is_clear(x0, x1, y0, y1, gf.oz + cab_bot - 5.0, gf.oz + cab_top + 5.0, margin=0.0,
                           what=f"marquee face {block}")
    wx, wy = gf.world(2512.0, (PORTAL0 + PORTAL1) / 2.0)
    lx0, lx1, ly0, ly1 = rect_bounds(wx, wy, 12.0, PORTAL1 - PORTAL0, gf.yaw)
    ln_ok = clear.is_clear(lx0, lx1, ly0, ly1, gf.oz + 475.0, gf.oz + 605.0, margin=0.0,
                           what=f"portal lintel {block}")
    return {"mq_ok": mq_ok, "mq_box": (x0, x1, y0, y1, gf.oz + cab_bot - 5.0, gf.oz + cab_top + 5.0),
            "cab_bot": cab_bot, "cab_top": cab_top, "ln_ok": ln_ok,
            "ln_box": (lx0, lx1, ly0, ly1, gf.oz + 475.0, gf.oz + 605.0)}


def queue_marquee(gf, mq, block):
    built = 0
    if mq["ln_ok"]:
        gf.box("pk_lintel", "white_panel", 2512.0, (PORTAL0 + PORTAL1) / 2.0, LINER_H, CLAD_BOT, 12.0, PORTAL1 - PORTAL0)
        gf.box("pk_lintel_glow", "glow_strip", 2519.0, (PORTAL0 + PORTAL1) / 2.0, 560.0, 572.0, 2.0, PORTAL1 - PORTAL0 - 100.0)
        gf.text("pk_lintel_name", "PARKING", 2526.0, (PORTAL0 + PORTAL1) / 2.0, 540.0, 64.0, (40, 30, 20))
        built += 1
    if mq["mq_ok"]:
        cab_bot, cab_top = mq["cab_bot"], mq["cab_top"]
        gf.box("pk_marquee_cab", "black", 2540.0, 0.0, cab_bot, cab_top, 44.0, 3800.0)
        gf.box("pk_marquee_face", "sign_glow", 2563.0, 0.0, cab_bot + 22.0, cab_top - 22.0, 2.0, 3660.0)
        for zz in (cab_bot + 16.0, cab_top - 16.0):
            for k in range(41):
                gf.ell("pk_marquee_bulb", "bulb", 2568.0, -1820.0 + 3640.0 * k / 40.0, zz, 6.0, 6.0, 6.0)
        for sy in (-1865.0, 1865.0):
            for zz in (cab_bot + 110.0, (cab_bot + cab_top) / 2.0, cab_top - 110.0):
                gf.ell("pk_marquee_bulb", "bulb", 2568.0, sy, zz, 6.0, 6.0, 6.0)
        gf.text("pk_marquee_name", "SOLSTICE ROOFTOP", 2572.0, 0.0, (cab_bot + cab_top) / 2.0, 230.0, (40, 30, 20))
        bump("marquee bulbs", 88)
        built += 1
        log(f"  marquee face on {block}: SOLSTICE ROOFTOP")
    return built


def entry_and_forecourt(b, clear, rng, gf, block):
    """Entry canopy, posts, barrier, P totem, waiting car, drive lane, portal planters and cafe tables. These
    spot-check and queue inline (small boxes, clear of the liner/cladding/rooftop check areas already passed).
    Returns the number of groups built."""
    built = 0
    pc = (PORTAL0 + PORTAL1) / 2.0
    post_spots = [(3650.0, PORTAL0 + 100.0), (3650.0, PORTAL1 - 100.0)]
    pzs = []
    for (lx, ly) in post_spots:
        wx, wy = gf.world(lx, ly)
        pzs.append(clear.ground(wx, wy))
    if all(z is not None for z in pzs):
        lo = min(pzs) - 10.0
        wx, wy = gf.world(3119.0, pc)
        x0, x1, y0, y1 = rect_bounds(wx, wy, 1202.0, PORTAL1 - PORTAL0, gf.yaw)
        if clear.is_clear(x0, x1, y0, y1, lo, gf.oz + 446.0, margin=10.0, what=f"entry canopy {block}"):
            tops = [gf.oz + 420.0 - gz for gz in pzs]
            if all(t > 320.0 for t in tops):      # both posts stand the canopy well clear of the lane under it
                clear.claim(x0, x1, y0, y1, gf.oz + 410.0, gf.oz + 446.0)
                gf.box("pk_canopy", "black", 3119.0, pc, 420.0, 442.0, 1202.0, PORTAL1 - PORTAL0)
                gf.box("pk_canopy_soffit", "soffit_glow", 3119.0, pc, 418.0, 420.0, 1172.0, PORTAL1 - PORTAL0 - 30.0)
                gf.box("pk_canopy_fascia", "brass", 3710.0, pc, 416.0, 446.0, 40.0, PORTAL1 - PORTAL0 + 4.0)
                for (lx, ly), gz, top in zip(post_spots, pzs, tops):
                    pf = Frame(b, *gf.world(lx, ly), gz, gf.yaw)
                    pf.cyl("pk_canopy_post", "black", 0.0, 0.0, -5.0, top, 7.0)
                gf.light("pk_entry_light", 3300.0, pc, 380.0, 700.0, 1500.0)
                built += 1
                bump("entry canopies")
            else:
                log(f"skip entry canopy {block}: ground at a canopy post is too high for a clear lane")
    else:
        log(f"skip entry canopy {block}: no ground at a canopy post")
    # barrier arm across the lane, island at its south end
    gz = clear.ground(*gf.world(3350.0, pc))
    if gz is not None:
        wx, wy = gf.world(3350.0, pc)
        x0, x1, y0, y1 = rect_bounds(wx, wy, 60.0, 1080.0, gf.yaw)
        if clear.is_clear(x0, x1, y0, y1, gz - 10.0, gz + 140.0, margin=10.0, what=f"barrier arm {block}"):
            clear.claim(x0, x1, y0, y1, gz - 10.0, gz + 140.0)
            bf = Frame(b, wx, wy, gz, gf.yaw)
            bf.box("pk_barrier_island", "concrete", 0.0, -420.0, 0.0, 96.0, 90.0, 160.0)
            bf.box("pk_barrier_unit", "black", 0.0, -420.0, 96.0, 122.0, 60.0, 90.0)
            bf.box("pk_barrier_light", "glow_strip", 0.0, -420.0, 122.0, 132.0, 34.0, 34.0)
            bf.box("pk_barrier_receiver", "concrete", 0.0, 520.0, 0.0, 112.0, 70.0, 90.0)
            for i in range(5):
                bf.box("pk_barrier_arm", "carpet" if i % 2 == 0 else "line_white", 0.0, -305.0 + 172.0 * i, 104.0, 112.0,
                       24.0, 166.0)
            # (carpet is a red cloth material in out_south's set; the arm reads red/white, no brown, no brand)
            built += 1
            bump("barrier arms")
    z = spot_ok(clear, gf, 3250.0, 2450.0, 70.0, 70.0, 360.0, f"P totem {block}")
    if z is not None:
        pf = Frame(b, *gf.world(3250.0, 2450.0), z, gf.yaw)
        pf.cyl("pk_totem_post", "steel", 0.0, 0.0, 0.0, 200.0, 7.0)
        pf.box("pk_totem_panel", "white_panel", 0.0, 0.0, 190.0, 350.0, 60.0, 90.0)
        pf.box("pk_totem_face", "sign_glow", 31.0, 0.0, 205.0, 335.0, 2.0, 74.0)
        pf.text("pk_totem_p", "P", 38.0, 0.0, 270.0, 120.0, (40, 30, 20))
        built += 1
        bump("P totems")
    z = spot_ok(clear, gf, 3750.0, pc, 275.0, 115.0, 170.0, f"entry car {block}")
    if z is not None:
        car(Frame(b, *gf.world(3750.0, pc), z, gf.yaw), 0.0, 0.0, 0.0, 180.0,
            rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
        built += 1
    pave_strip(b, clear, gf, 2700.0, 3750.0, PORTAL0 + 50.0, PORTAL1 - 50.0, mk="drive", lift=1.5)
    for i, ly in enumerate((650.0, 2350.0)):
        z = spot_ok(clear, gf, 3280.0, ly, 80.0, 260.0, 260.0, f"portal planter {block}")
        if z is not None:
            pf = Frame(b, *gf.world(3280.0, ly), z, gf.yaw + 90.0)
            planter_bed(pf, rng, 0.0, 0.0, 0.0, 500.0, 160.0)
            topiary(Frame(b, *gf.world(3280.0, ly), z, gf.yaw), 0.0, 0.0, 0.0, kind=i % 2)
            built += 1
    for (lx, ly) in ((3350.0, -1800.0), (3350.0, -500.0), (3350.0, 2400.0), (-3350.0, -1500.0), (-3350.0, 500.0),
                     (1500.0, -3350.0)):
        z = spot_ok(clear, gf, lx, ly, 110.0, 110.0, 300.0, f"cafe table {block}")
        if z is not None:
            bistro_set(Frame(b, *gf.world(lx, ly), z, gf.yaw), rng, 0.0, 0.0, 0.0, chairs=2)
            built += 1
    return built


def rooftop_checks(clear, rf, block):
    """Check (do not claim) every rooftop pool-club group inside the parapet, clear of the stair core corner
    (garage-local lx -2500..-1900, ly 1900..2500)."""
    groups = [
        # name, centre (lx, ly), sizes (sx, sy), top above the roof slab
        ("deck_main", (250.0, 0.0), (4200.0, 4700.0), 30.0),
        ("deck_strip", (-2100.0, -250.0), (500.0, 4100.0), 30.0),
        ("pool", (-350.0, -1150.0), (2900.0, 1600.0), 110.0),
        ("bar", (-400.0, -280.0), (2100.0, 420.0), 360.0),
        ("cabana1", (1200.0, -2150.0), (760.0, 440.0), 310.0),
        ("cabana2", (300.0, -2150.0), (760.0, 440.0), 310.0),
        ("cabana3", (-600.0, -2150.0), (760.0, 440.0), 310.0),
        ("loungers", (1950.0, 0.0), (700.0, 3700.0), 310.0),
        ("cafe_tables", (1025.0, 1500.0), (1100.0, 560.0), 310.0),
        ("fire_lounge", (-1500.0, 800.0), (950.0, 950.0), 220.0),
        ("planters", (0.0, 2150.0), (3700.0, 340.0), 210.0),   # sized to the planter boxes, clear of the core corner
        ("roof_sign", (0.0, 2280.0), (1750.0, 90.0), 190.0),
    ]
    out = {}
    for name, (lx, ly), (sx, sy), top in groups:
        wx, wy = rf.world(lx, ly)
        x0, x1, y0, y1 = rect_bounds(wx, wy, sx, sy, rf.yaw)
        out[name] = {"ok": clear.is_clear(x0, x1, y0, y1, rf.oz - 10.0, rf.oz + top, margin=10.0,
                                          what=f"rooftop {name} {block}"),
                     "box": (x0, x1, y0, y1, rf.oz - 10.0, rf.oz + top)}
    return out


def umbrella(rf, ux, uy):
    """A market umbrella over a lounger (from out_south bistro_set panels)."""
    rf.cyl("pk_umb_pole", "black", ux, uy, 18.0, 262.0, 3.0)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(ux, uy, a, 70.0, 0.0)
        rf.boxc("pk_umb_panel", "umbrella", cx, cy, 256.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
    rf.cyl("pk_umb_finial", "black", ux, uy, 258.0, 274.0, 4.0)


def queue_rooftop(b, clear, rng, rf, groups, poles):
    """Queue the checked rooftop groups. `poles` holds festoon pole tops (lx, ly) already spot-checked inline."""
    built = 0
    if groups["deck_main"]["ok"]:
        rf.box("pk_roof_deck", "pavers_light", 250.0, 0.0, 0.0, 18.0, 4200.0, 4700.0)
        built += 1
    if groups["deck_strip"]["ok"]:
        rf.box("pk_roof_deck", "pavers_light", -2100.0, -250.0, 0.0, 18.6, 500.0, 4100.0)
        built += 1
    if groups["pool"]["ok"]:
        rf.box("pk_pool_floor", "black_marble", -350.0, -1150.0, 0.0, 40.0, 2720.0, 1420.0)
        rf.box("pk_pool_water", "water", -350.0, -1150.0, 40.0, 55.0, 2720.0, 1420.0)
        rf.box("pk_pool_rim", "stone_trim", -350.0, -1880.0, 18.0, 78.0, 2800.0, 40.0)
        rf.box("pk_pool_rim", "stone_trim", -350.0, -420.0, 18.0, 78.6, 2800.0, 40.0)
        rf.box("pk_pool_rim", "stone_trim", -1730.0, -1150.0, 18.0, 78.0, 40.0, 1380.0)
        rf.box("pk_pool_rim", "stone_trim", 1030.0, -1150.0, 18.0, 78.6, 40.0, 1380.0)
        for (jx, jy) in ((-1550.0, -1700.0), (850.0, -1700.0), (-1550.0, -600.0), (850.0, -600.0)):
            rf.cyl("pk_pool_uplight", "uplight", jx, jy, 55.0, 56.5, 10.0)
        for sx_ in (-1050.0, -550.0, -50.0, 350.0):
            rf.cyl("pk_stool_stem", "black", sx_, -520.0, 40.0, 80.0, 5.0)
            rf.cyl("pk_stool_seat", "stone_trim", sx_, -520.0, 80.0, 88.0, 27.0)
        rf.light("pk_pool_light", -350.0, -1150.0, 300.0, 900.0, 2200.0, (215, 230, 255))
        built += 1
        bump("rooftop pools")
    if groups["bar"]["ok"]:
        rf.box("pk_bar_counter", "black_marble", -400.0, -290.0, 18.0, 108.0, 1700.0, 180.0)
        rf.box("pk_bar_top", "stone_trim", -400.0, -290.0, 108.0, 114.0, 1760.0, 240.0)
        rf.box("pk_bar_edge", "brass", -400.0, -385.0, 100.0, 108.0, 1700.0, 6.0)
        for bx in (-1200.0, 400.0):
            rf.cyl("pk_bar_post", "black", bx, -370.0, 18.0, 318.0, 5.0)
            rf.cyl("pk_bar_post", "black", bx, -210.0, 18.0, 318.0, 5.0)
        rf.box("pk_bar_shelf", "black", -400.0, -215.0, 150.0, 156.0, 1700.0, 70.0)
        for i in range(9):
            rf.cyl("pk_bottle", ("glass", "brass", "window_lit")[i % 3], -1150.0 + i * 190.0, -215.0, 156.0, 186.0, 4.5)
        rf.box("pk_bar_roof", "black", -400.0, -290.0, 318.0, 334.0, 1900.0, 420.0)
        rf.box("pk_bar_soffit", "soffit_glow", -400.0, -290.0, 312.0, 318.0, 1800.0, 360.0)
        rf.box("pk_bar_fascia", "brass", -400.0, -502.0, 312.0, 340.0, 1900.0, 4.0)
        rf.text("pk_bar_name", "SOLSTICE POOL BAR", -400.0, -510.0, 326.0, 52.0, (255, 220, 170), yaw=-90.0)
        for i in range(10):
            rf.ell("pk_bar_bulb", "bulb", -1250.0 + i * 185.0, -470.0, 307.0, 5.0, 5.0, 5.0)
        rf.light("pk_bar_light", -400.0, -290.0, 260.0, 700.0, 1600.0)
        built += 1
        bump("rooftop bars")
    for cname, ccx in (("cabana1", 1200.0), ("cabana2", 300.0), ("cabana3", -600.0)):
        if not groups[cname]["ok"]:
            continue
        rf.box("pk_cabana_deck", "stone_trim", ccx, -2150.0, 18.0, 32.0, 700.0, 400.0)
        for dx in (-320.0, 320.0):
            for dy in (-170.0, 170.0):
                rf.cyl("pk_cabana_post", "black", ccx + dx, -2150.0 + dy, 32.0, 272.0, 5.0)
        rf.box("pk_cabana_roof", "white_panel", ccx, -2150.0, 272.0, 286.0, 760.0, 460.0)
        rf.box("pk_cabana_curtain", "awning_cream", ccx, -2330.0, 32.0, 240.0, 640.0, 6.0)
        rf.box("pk_cabana_curtain", "awning_cream", ccx - 330.0, -2150.0, 32.0, 240.0, 5.0, 200.0)
        rf.box("pk_daybed", "black", ccx, -2180.0, 32.0, 58.0, 560.0, 190.0)
        rf.box("pk_daybed_top", "white_panel", ccx, -2180.0, 58.0, 74.0, 540.0, 175.0)
        for dx in (-150.0, 150.0):
            rf.box("pk_daybed_pillow", "int_lounge", ccx + dx, -2260.0, 74.0, 92.0, 180.0, 60.0)
        rf.cyl("pk_side_table", "stone_trim", ccx + 300.0, -2020.0, 32.0, 62.0, 22.0)
        rf.cyl("pk_side_table_top", "stone_trim", ccx + 300.0, -2020.0, 62.0, 68.0, 28.0)
        built += 1
        bump("cabanas")
    if groups["loungers"]["ok"]:
        for cy in (-1200.0, 0.0, 1200.0):
            rf.box("pk_lounger", "black", 1950.0, cy, 18.0, 46.0, 520.0, 190.0)
            rf.box("pk_lounger_top", "white_panel", 1950.0, cy, 46.0, 62.0, 500.0, 175.0)
            rf.boxc("pk_lounger_back", "white_panel", 2180.0, cy, 88.0, 180.0, 175.0, 14.0, pitch=38.0)
            rf.box("pk_lounger_pillow", "int_cafe", 2050.0, cy, 62.0, 80.0, 200.0, 120.0)
            umbrella(rf, 1850.0, cy + 420.0)
        built += 1
        bump("loungers", 3)
    if groups["cafe_tables"]["ok"]:
        for (lx, ly) in ((700.0, 1500.0), (1350.0, 1500.0)):
            bistro_set(rf, rng, lx, ly, 18.0, chairs=2)
        built += 1
    if groups["fire_lounge"]["ok"]:
        rf.cyl("pk_firepit", "black_marble", -1500.0, 800.0, 18.0, 58.0, 72.0)
        rf.cyl("pk_fireglow", "glow_strip", -1500.0, 800.0, 58.0, 64.0, 50.0)
        for a in (0.0, 60.0, 120.0):
            rf.rod("pk_firelog", "black", -1500.0, 800.0, 70.0, 96.0, 7.0, yaw=a, pitch=90.0)
        rf.box("pk_lounge_seat", "stone_trim", -1750.0, 800.0, 18.0, 62.0, 60.0, 420.0)
        rf.box("pk_lounge_back", "stone_trim", -1786.0, 800.0, 62.0, 150.0, 24.0, 420.0)
        rf.box("pk_lounge_cush", "int_lounge", -1748.0, 800.0, 62.0, 76.0, 52.0, 400.0)
        rf.box("pk_lounge_seat", "stone_trim", -1250.0, 800.0, 18.0, 62.0, 60.0, 420.0)
        rf.box("pk_lounge_back", "stone_trim", -1214.0, 800.0, 62.0, 150.0, 24.0, 420.0)
        rf.box("pk_lounge_cush", "int_lounge", -1252.0, 800.0, 62.0, 76.0, 52.0, 400.0)
        rf.light("pk_fire_light", -1500.0, 800.0, 200.0, 650.0, 1300.0)
        built += 1
    if groups["planters"]["ok"]:
        for ccx in (-1500.0, -500.0, 500.0, 1500.0):
            rf.box("pk_roof_planter", "planter", ccx, 2150.0, 18.0, 66.0, 640.0, 300.0)
            rf.box("pk_roof_soil", "soil", ccx, 2150.0, 60.0, 68.0, 600.0, 260.0)
            for j, dx in enumerate((-200.0, 0.0, 200.0)):
                rf.ell("pk_roof_shrub", "box_leaf", ccx + dx, 2150.0 + (40.0 if j % 2 else -40.0), 96.0, 64.0, 58.0, 52.0)
                rf.ell("pk_roof_flower", "flower_white", ccx + dx, 2025.0, 74.0, 16.0, 14.0, 10.0)
        built += 1
        bump("roof planters", 4)
    if groups["roof_sign"]["ok"]:
        rf.box("pk_roof_sign", "black", 0.0, 2280.0, 18.0, 168.0, 1700.0, 16.0)
        rf.box("pk_roof_sign_face", "sign_glow", 0.0, 2289.0, 36.0, 150.0, 1620.0, 2.0)
        rf.text("pk_roof_sign_name", "SOLSTICE ROOFTOP POOL CLUB", 0.0, 2296.0, 93.0, 72.0, (40, 30, 20), yaw=90.0)
        built += 1
    pole_tops = [(lx, ly, 398.0) for (lx, ly) in poles]
    if len(pole_tops) >= 2:
        spans = [(pole_tops[i], pole_tops[(i + 1) % len(pole_tops)]) for i in range(len(pole_tops))]
        for (p1, p2) in spans:
            mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
            sag = 52.0
            for (qa, qb, za, zb) in ((p1, (mx, my, p1[2] - sag), p1[2], p1[2] - sag),
                                     ((mx, my, p2[2] - sag), p2, p2[2] - sag, p2[2])):
                dx, dy = qb[0] - qa[0], qb[1] - qa[1]
                seg_len = math.hypot(dx, dy)
                if seg_len < 10.0:
                    continue
                yaw = math.degrees(math.atan2(dy, dx))
                pitch = math.degrees(math.atan2(zb - za, seg_len))
                rf.boxc("pk_festoon_wire", "black", (qa[0] + qb[0]) / 2.0, (qa[1] + qb[1]) / 2.0, (za + zb) / 2.0,
                        seg_len + 6.0, 2.0, 2.0, yaw=yaw, pitch=pitch)
            for t in (0.25, 0.5, 0.75):
                if t < 0.5:
                    bx = p1[0] + (mx - p1[0]) * (t * 2.0)
                    by = p1[1] + (my - p1[1]) * (t * 2.0)
                    bz = p1[2] - sag * (t * 2.0)
                else:
                    bx = mx + (p2[0] - mx) * ((t - 0.5) * 2.0)
                    by = my + (p2[1] - my) * ((t - 0.5) * 2.0)
                    bz = (p1[2] - sag) + sag * ((t - 0.5) * 2.0)
                rf.ell("pk_festoon_bulb", "bulb", bx, by, bz - 12.0, 6.0, 6.0, 6.0)
        bump("festoon spans", len(spans))
        built += 1
    return built


def build_wrap(b, clear, rng, g):
    """Wrap one located garage. All group checks run before any group claim, then furniture spot-checks queue
    inline, then claims, then the queued groups. Returns True when a real wrap went up."""
    block, decks = g["block"], g["decks"]
    gf = Frame(b, g["cx"], g["cy"], g["base"], g["yaw"])
    clad_top = decks * LH + 180.0
    liners = liner_checks(clear, gf, g)
    clads = clad_checks(clear, gf, clad_top, block)
    mq = marquee_checks(clear, gf, decks, block)
    roof_top_world = g["base"] + decks * LH + 30.0
    rf = Frame(b, g["cx"], g["cy"], roof_top_world, g["yaw"])
    groups = rooftop_checks(clear, rf, block)
    # inline spot-checked furniture (claims as it goes; clear of the check areas above)
    n_entry = entry_and_forecourt(b, clear, rng, gf, block)
    poles = []
    for (lx, ly) in ((1650.0, 1950.0), (-1400.0, 1950.0), (-1150.0, -1950.0), (1650.0, -1950.0)):
        z = spot_ok(clear, rf, lx, ly, 40.0, 40.0, 420.0, f"festoon pole {block}")
        if z is not None:
            pf = Frame(b, *rf.world(lx, ly), z, rf.yaw)
            pf.cyl("pk_festoon_pole", "black", 0.0, 0.0, 18.0, 398.0, 5.0)
            pf.ell("pk_festoon_finial", "black", 0.0, 0.0, 402.0, 8.0, 8.0, 8.0)
            poles.append((lx, ly))
    for (lx, ly) in ((2000.0, -2000.0), (2000.0, 2000.0), (-1400.0, -2050.0), (-1400.0, 1550.0)):
        z = spot_ok(clear, rf, lx, ly, 115.0, 115.0, 1250.0, f"rooftop palm {block}")
        if z is not None:
            pf = Frame(b, *rf.world(lx, ly), z, rf.yaw)
            pf.cyl("pk_palm_planter", "planter", 0.0, 0.0, 16.0, 76.0, 95.0)
            pf.cyl("pk_palm_planter_lip", "planter", 0.0, 0.0, 76.0, 86.0, 103.0)
            palm(pf, rng, 0.0, 0.0, 86.0, rng.uniform(890.0, 1120.0))
    # claims (every check above has passed or failed on its own; claims now record what queues next)
    for fd in liners:
        if not fd.get("ok"):
            continue
        if fd["found_ok"]:
            clear.claim(*fd["found_box"])
        for u in fd["units"]:
            if u["ok"]:
                clear.claim(*u["box"])
    for cd in clads:
        if cd["ok"]:
            clear.claim(*cd["box"])
    if mq["mq_ok"]:
        clear.claim(*mq["mq_box"])
    if mq["ln_ok"]:
        clear.claim(*mq["ln_box"])
    for grp in groups.values():
        if grp["ok"]:
            clear.claim(*grp["box"])
    # queue the checked groups
    n_units = 0
    for fd in liners:
        if fd.get("ok"):
            n_units += queue_liner_run(b, fd, block)
    n_fins = 0
    for cd in clads:
        n_fins += queue_cladding(cd, decks, clad_top, block)
    n_mq = queue_marquee(gf, mq, block)
    n_roof = queue_rooftop(b, clear, rng, rf, groups, poles)
    n_groups = [1 if fd.get("ok") and fd["found_ok"] and any(u["ok"] for u in fd["units"]) else 0 for fd in liners]
    ok = bool(n_units or n_fins or n_mq or n_roof)
    log(f"  wrap on {block}: {n_units} shops, {n_fins} fins, marquee/lintel {n_mq}, rooftop groups {n_roof}, "
        f"entry/forecourt groups {n_entry}, festoon poles {len(poles)}; liner runs live {sum(n_groups)}/{len(liners)}")
    if not ok:
        SKIPPED.append(f"garage wrap on {block} (every group blocked)")
    return ok


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old wrap intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched; the osoux_ district is never destroyed)")
    blocks = DP.theme_blocks(THEME)
    uses = assign_uses(blocks)
    parking = [bl for bl in blocks if uses[bl] == "parking"]
    log(f"blocks: {', '.join(blocks)}")
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    log(f"parking blocks to wrap: {', '.join(parking) or 'none'}")
    if not parking:
        raise RuntimeError("no parking block in the strip theme; nothing to wrap")
    clear = CC.Clearance(own_prefix=P, log=log)
    slabs, cores = scan_garage_actors()
    log(f"found {len(slabs)} gar_slab bounds and {len(cores)} gar_core bounds from osoux_ actors")
    batch = Batch()
    for block in parking:
        rng = random.Random(OP.seed(block + "-pk"))
        local = Batch()
        try:
            g = locate_garage(block, slabs, cores)
            log(f"garage on {block}: centre ({g['cx']:.0f}, {g['cy']:.0f}), base z {g['base']:.0f}, "
                f"{g['decks']} decks, yaw {g['yaw']:.0f}")
            ok = build_wrap(local, clear, rng, g)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED wrap on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"garage wrap on {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump("garages wrapped")
            log(f"garage wrap on {block}: built")
        else:
            SKIPPED.append(f"garage wrap on {block}")
    batch.flush()
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
