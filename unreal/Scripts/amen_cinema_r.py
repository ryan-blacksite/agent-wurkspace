"""amen_cinema_r: Cinema Quarter loft amenities (job 364 of the office swarm, re-issued Dec 13).

SWARM.md job table, row 364, word for word:
"| 364 | `amen_cinema_r` | Apartment amenities (add-only): Cinema Quarter lofts: a rooftop pool facing
an outdoor screen, float-in cinema loungers, a sky lounge | `amcix_` | `City/Amenities/Cinema` |
197 (PC order) | open (re-issued Dec 13: the 11:04 claim never handed in) |"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13)", word for word (the parts that bind this job):
"Ryan's apartment rule (top of this file): over-the-top amenities people can explore and use, everything
beautiful. Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix,
Clearance, no people, no real brands, logs, self-review passes, no final pass."
"Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can
see under the surface, sand beaches that slope into the water ... Never water hidden inside a solid deck."
"The amenities of the richest places in the world: lagoons and wave pools with beaches, slide towers ...
rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire
pits, palms, lifeguard stands, beach club lounges."
"Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way city_rooftops finds roofs, 4 m
from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."

Re-issue note: the 11:04 claim never handed in, so there is no earlier draft on main to fix; this script
starts fresh from main, following hang_cinema.py (same district, same roof-finding way) and the pool
detail of amen_uptown.py. It builds nothing at ground level: the quarter's ground is finished (grand
cinemas, backlot, rooftop cinema, cafe rows, lofts, Starlight Garden, hangout lawns, bars and patios).
Job 315 replaced the quarter's parking garage with a hangout plaza, so there is no garage roof; the roofs
that qualify are the two grand-cinema hall roofs (broad flat slabs cut only by fin walls and a glow crown)
and the film-loft roof (cut by its pergola and planters). The rooftop-cinema building's roof is already a
full open-air cinema and reads as occupied, so Clearance skips it, as it skips hang_cinema's decks.

What it builds (label prefix amcix_, folder City/Amenities/Cinema; engine shapes and existing materials
only, nothing created, nothing hidden, nothing removed but its own amcix_ actors). On the Cinema Quarter
blocks (district_plan.theme_blocks("cinema"): outskirts_plan "cinema", columns A-D, rows S9-S10, eight
90 m blocks). Roof spots are found at run time the way hang_cinema.py finds them: Clearance.ground()
traces on a lattice, flat within 12 cm, at least 15 m above the lowest ground sampled round the block;
each module is then fitted on a fine grid round the seed, tried at yaw 0 and yaw 90. Every module keeps
50 cm off every obstacle and 4 m off rooftop furniture, plant, cores, hatches, screens, rails and other
jobs' decks (furniture_blocker below; plain architecture such as fin walls and the glow crown needs only
the 50 cm check). Largest first, each module claimed after it builds:
  1. a rooftop pool cinema ("STARLIGHT PLUNGE", 20 x 10 m deck): a 9 x 6 m stone basin with the city's
     water, submerged steps and a bench ledge visible under the surface, a dark wet-edge band at the
     waterline, white coping, a glass infinity edge on the view side, a shallow sun-shelf with three
     float-in loungers sitting in the shallows facing the screen, a framed screen wall with a glowing face
     and the name on its beam, six dry loungers in two rows facing the screen, side tables, festoon poles
     with string lights, topiary, lanterns and a glass rail with a roof-access gap.
  2. a sky lounge ("THE PROJECTOR LOFT", 14 x 10 m deck): a pergola bar with a finned counter, a back-bar
     with three bottle shelves, stools and a lit name board, a lounge-sofa pair round a coffee table, a gas
     fire pit with four sofas, festoon lights, topiary and a glass rail with a roof-access gap.
A module with no fitting spot is logged and skipped; a district with no room ends cleanly.
No slides or lazy rivers are built (rooftop pool and lounge only), so no Rides JSONs and no WurkRide
actors are needed.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amcix_, and nothing else.
  It never moves, rotates, rescales, re-materials, hides or deletes any actor it did not make. Its
  "Removes" is nothing and it hides nothing.
- Every footprint passes Clearance.is_clear(...) at the module's real yaw and full height, then the
  4 m furniture keep-away, then the flat-roof check (9 traced points within 12 cm), and is claimed after.
  A spot with no ground, with anything in the way, or too close to rooftop furniture, plant, screens,
  rails or another job's deck is skipped and logged.
- Roof decks sit 0.5 cm above the roof slab they touch; no two new surfaces share a height over the same
  ground. Every piece stays inside the Cinema Quarter blocks.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights
  cast no shadows. No people, no real brands, no browns: whites, light greys, glass, brushed and black
  metal, brass trim; colour only in fabric, cushions, bottles and the screen glow.
- A module whose builder fails is logged with its traceback and its queued pieces are dropped; other
  modules still build.

Run in the live editor (PC session only, after jobs 197, 263 and 288 in the PC order):
    py "Scripts/amen_cinema_r.py"
Log: amen_cinema_r.txt next to this script.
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

P = "amcix_"
FOLDER = "City/Amenities/Cinema"
THEME = "cinema"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/). A key with no
# loadable path stops the run before anything is destroyed (RULES.md checklist item 8).
MATS = {
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "basin_pale": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "stone": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "waterline": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Plazas/M_PLZ_Concrete"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "screen": ["/Game/City/Rooftops/M_Roof_White", "/Game/City/Plazas/M_PLZ_White"],
    "screen_glow": ["/Game/City/Signage/M_SGN_GlowWhite",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "M_Lifex_Bark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
}

SOFA = ("linen_chalk", "linen_navy", "linen_teal")
POOL_NAME = "STARLIGHT PLUNGE"
LOUNGE_NAME = "THE PROJECTOR LOFT"

LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

POOL_W, POOL_D, POOL_H = 2000.0, 1000.0, 1100.0
LOUNGE_W, LOUNGE_D, LOUNGE_H = 1400.0, 1000.0, 750.0
CLEAR_MARGIN = 50.0    # every module is checked clear this far past its footprint
FURN_KEEP = 400.0      # keep this far off rooftop furniture, plant, screens, rails and other decks
MIN_UP = 1500.0        # a roof must stand this far above its block's lowest sampled ground
SEARCH_R = 1200.0      # fine-grid search radius round each roof seed (cm)
SEARCH_STEP = 100.0    # fine-grid step (cm)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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


# ------------------------------------------------------------------ transforms and instancing (the district kit)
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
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


NO_SHADOW = ("glow", "bulb", "fire", "water", "screen")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with
    them. flush() makes one ISM actor per queue. A module builds into its own Batch, merged on success."""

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
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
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

    def count(self):
        return sum(len(ts) for ts in self.q.values())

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
    a.set_actor_label(P + label)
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
    a.set_actor_label(P + label)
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


# ------------------------------------------------------------------ shared part builders (all in a Frame at deck top)
def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def sofa(f, lx, ly, z0, yaw, mk, width=200.0):
    """A low lounge sofa facing local +x of its turn: base, backrest behind (-x), arms, two seat cushions."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", mk, 0.0, 0.0, 0.0, 40.0, 85.0, width)
    sf.box("sofa_back", mk, -36.0, 0.0, 40.0, 82.0, 16.0, width)
    sf.box("sofa_cushion", "linen_chalk", 6.0, -width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    sf.box("sofa_cushion", "linen_chalk", 6.0, width / 4.0, 40.0, 52.0, 62.0, width / 2.0 - 14.0)
    for sy in (-1.0, 1.0):
        sf.box("sofa_arm", mk, 0.0, sy * (width / 2.0 - 9.0), 0.0, 62.0, 85.0, 18.0)
    for dx in (-34.0, 34.0):
        for dy in (-1.0, 1.0):
            sf.box("sofa_leg", "black", dx, dy * (width / 2.0 - 14.0), -8.0, 0.0, 5.0, 5.0)
    bump("sofas")


def coffee_table(f, lx, ly, z0):
    """A low stone coffee table, 120 x 60, 38 cm high. Its long side runs along local x."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.box("ctop", "table_top", 0.0, 0.0, 34.0, 38.0, 120.0, 60.0)
    for dx in (-48.0, 48.0):
        for dy in (-20.0, 20.0):
            tf.box("ctable_leg", "black", dx, dy, 0.0, 34.0, 5.0, 5.0)
    bump("coffee tables")


def side_table(f, lx, ly, z0, r=26.0, h=52.0):
    """A small round side table between seats."""
    f.cyl("stable_top", "table_top", lx, ly, z0 + h - 5.0, z0 + h, r)
    f.cyl("stable_stem", "black", lx, ly, z0 + 4.0, z0 + h - 5.0, 3.5)
    f.cyl("stable_foot", "black", lx, ly, z0, z0 + 4.0, r * 0.62)
    bump("side tables")


def bar_stool(f, lx, ly, z0, yaw=0.0):
    """A bar stool: round seat at 78 cm, a slim stem, a disc foot and a foot ring."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.cyl("stool_seat", "dark_metal", 0.0, 0.0, 74.0, 82.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, 4.0, 74.0, 3.0)
    sf.cyl("stool_foot", "black", 0.0, 0.0, 0.0, 4.0, 19.0)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, 24.0, 27.0, 17.0)
    bump("bar stools")


def bottles(f, rng, lx, ly, z0, width, n=7):
    """A row of back-bar bottles on a shelf along ly: small cylinders in amber, green and clear glass."""
    mats = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        u = -width / 2.0 + width * (i + 0.5) / n + rng.uniform(-4.0, 4.0)
        f.cyl("bottle", mats[i % 3], lx, ly + u, z0, z0 + 26.0, 4.2)
        f.cyl("bottle_neck", "steel", lx, ly + u, z0 + 26.0, z0 + 33.0, 1.6)
    bump("bottles", n)


def bar_counter(f, cx, cy, width, z0):
    """A bar counter running along local y at (cx, cy), served from +x: dark body with steel fins proud of
    the front (+x) face, a stone top overhanging both faces, a steel footrail."""
    f.box("bar_body", "dark_metal", cx, cy, z0, z0 + 104.0, 68.0, width)
    f.box("bar_kick", "black", cx, cy, z0, z0 + 10.0, 58.0, width - 12.0)
    y = cy - width / 2.0 + 22.0
    while y <= cy + width / 2.0 - 22.0:
        f.box("bar_fin", "steel", cx + 36.0, y, z0 + 12.0, z0 + 98.0, 5.0, 5.0)
        y += 17.0
    f.box("bar_top", "table_top", cx, cy, z0 + 104.0, z0 + 112.0, 92.0, width + 12.0)
    f.rod("bar_footrail", "steel", cx + 56.0, cy, z0 + 26.0, width - 80.0, 3.0, roll=90.0)
    bump("bar counters")


def back_bar(f, rng, cx, cy, width, z0):
    """A back-bar unit running along local y at (cx, cy), front facing +x: end panels, back panel, top,
    three bottle shelves with lit bottles and a warm strip under the top."""
    for sy in (-1.0, 1.0):
        f.box("back_end", "dark_metal", cx, cy + sy * (width / 2.0 - 6.0), z0, z0 + 212.0, 40.0, 12.0)
    f.box("back_panel", "dark_metal", cx - 17.0, cy, z0, z0 + 212.0, 6.0, width)
    f.box("back_top", "dark_metal", cx, cy, z0 + 206.0, z0 + 214.0, 44.0, width + 4.0)
    f.box("back_strip", "glow_warm", cx + 17.0, cy, z0 + 196.0, z0 + 199.0, 3.0, width - 20.0)
    for sz in (62.0, 112.0, 162.0):
        f.box("back_shelf", "black", cx, cy, z0 + sz, z0 + sz + 4.0, 34.0, width - 16.0)
        bottles(f, rng, cx, cy, z0 + sz + 4.0, width - 60.0, max(5, int(width // 75.0)))
    bump("back bars")


def pergola(f, x0, x1, y0, y1, z0, h=290.0):
    """A slatted pergola over the rectangle x0..x1, y0..y1 at deck z0: four posts, edge beams and slats."""
    for px in (x0 + 7.0, x1 - 7.0):
        for py in (y0 + 7.0, y1 - 7.0):
            f.box("perg_post", "dark_metal", px, py, z0, z0 + h - 18.0, 14.0, 14.0)
    for px in (x0 + 7.0, x1 - 7.0):                       # beams along y at both x ends
        f.box("perg_beam", "dark_metal", px, (y0 + y1) / 2.0, z0 + h - 18.0, z0 + h, 16.0, y1 - y0 + 20.0)
    for py in (y0 + 7.0, y1 - 7.0):                       # beams along x, butted between the end beams
        f.box("perg_beam", "dark_metal", (x0 + x1) / 2.0, py, z0 + h - 18.0, z0 + h, (x1 - x0) - 32.0, 16.0)
    y = y0 - 6.0
    while y <= y1 + 6.0:                                  # slats along x, spaced across y
        f.box("perg_slat", "black", (x0 + x1) / 2.0, y, z0 + h, z0 + h + 8.0, (x1 - x0) + 12.0, 9.0)
        y += 34.0
    bump("pergolas")


def festoon_pole(f, lx, ly, z0, h=380.0):
    """A slim festoon pole with a collar ring near the top."""
    f.cyl("fest_base", "black", lx, ly, z0 - 2.0, z0 + 30.0, 15.0)
    f.cyl("fest_pole", "black", lx, ly, z0 + 28.0, z0 + h, 5.0)
    f.cyl("fest_collar", "brass", lx, ly, z0 + h - 30.0, z0 + h - 20.0, 7.0)
    bump("festoon poles")
    return (lx, ly, z0 + h - 25.0)


def string_lights(f, p0, p1, sag=55.0):
    """A festoon string between two points (lx, ly, z) in frame f: short wire segments on a sagging curve
    and a warm globe bulb every other joint."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    n = max(4, int(dist / 45.0))
    yaw = math.degrees(math.atan2(dy, dx))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + dx * t, p0[1] + dy * t, p0[2] + dz * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(n):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2.0, (pts[i][1] + pts[i + 1][1]) / 2.0
        mz = (pts[i][2] + pts[i + 1][2]) / 2.0
        seg = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1], pts[i + 1][2] - pts[i][2])
        f.boxc("string_wire", "black", mx, my, mz, seg + 4.0, 1.8, 1.8, yaw=yaw)
        if i % 2 == 0:
            f.ell("string_bulb", "bulb", pts[i][0], pts[i][1], pts[i][2] - 9.0, 5.5, 5.5, 7.0)
    bump("string lights")


def fire_pit(f, rng, lx, ly, z0):
    """A round stone fire pit with a warm glow and four low sofas round it, backs outward, facing the fire."""
    f.cyl("firepit", "white", lx, ly, z0, z0 + 40.0, 70.0)
    f.cyl("firepit_glow", "fire", lx, ly, z0 + 40.0, z0 + 44.0, 48.0)
    f.light("fire_light", lx, ly, z0 + 95.0, 260.0, 520.0, (255, 170, 110))
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(lx, ly, a, 215.0, 0.0)
        sofa(f, sx, sy, z0, a + 180.0, rng.choice(SOFA), width=190.0)
    bump("fire pits")


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger: a low frame, a cushion with a raised back, facing local +x of its turn."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=40.0)
    bump("loungers")


def lantern_post(f, lx, ly, z0, h=300.0, lit=True, tag="a"):
    """A black lantern post: stepped base, pole, brass collar, warm glass lantern, cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 30.0, 15.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 28.0, z0 + h - 40.0, 5.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 42.0, z0 + h - 34.0, 7.0)
    f.box("lamp_glass", "glow_warm", lx, ly, z0 + h - 34.0, z0 + h + 16.0, 26.0, 26.0)
    f.box("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 38.0, 44.0, 44.0)
    if lit:
        f.light("lamp_" + tag, lx, ly, z0 + h - 8.0, 500.0, 700.0)
    bump("lanterns")


def glass_rail(f, lx0, lx1, ly0, ly1, z0, gap=None):
    """A glass panel rail with a steel top rail along one straight edge from (lx0, ly0) to (lx1, ly1) at
    deck z0. gap, if given, is (lo, hi) along the edge's length to leave open (roof access)."""
    length = math.hypot(lx1 - lx0, ly1 - ly0)
    yaw = math.degrees(math.atan2(ly1 - ly0, lx1 - lx0))
    segs = []
    if gap is None:
        segs = [(0.0, length)]
    else:
        if gap[0] > 30.0:
            segs.append((0.0, gap[0]))
        if length - gap[1] > 30.0:
            segs.append((gap[1], length))
    for (a, b) in segs:
        seg_len = b - a
        mid = (a + b) / 2.0
        mx, my = lx0 + (lx1 - lx0) * mid / length, ly0 + (ly1 - ly0) * mid / length
        f.boxc("rail_glass", "glass", mx, my, z0 + 57.0, seg_len, 3.0, 104.0, yaw=yaw)
        f.boxc("rail_top", "steel", mx, my, z0 + 112.0, seg_len, 7.0, 6.0, yaw=yaw)
        np_ = max(2, int(seg_len // 450.0) + 1)
        for i in range(np_):
            t = a + seg_len * i / (np_ - 1.0)
            px, py = lx0 + (lx1 - lx0) * t / length, ly0 + (ly1 - ly0) * t / length
            f.cyl("rail_post", "steel", px, py, z0, z0 + 112.0, 3.5)
    bump("glass rail runs")


def name_sign(f, label, name, lx, ly, z0, z1, width, size=44.0, board_mk="dark_metal", facing_yaw=0.0):
    """A lit name board facing local +x (turned facing_yaw more): a dark board with a brass edge and light
    lettering. lx, ly is the face it mounts on; z0..z1 are frame-local heights (the sub-frame keeps z 0)."""
    sf = f.sub(lx, ly, yaw=facing_yaw)
    sf.box(label + "_board", board_mk, 6.0, 0.0, z0, z1, 6.0, width)
    sf.box(label + "_edge", "brass", 10.0, 0.0, z1 - 2.0, z1, 3.0, width)
    sf.text(label + "_text", name, 12.0, 0.0, (z0 + z1) / 2.0, size, (255, 238, 205))
    bump("name signs")


def screen_wall(f, cx, cy, z0, width, height, name=None):
    """An outdoor screen wall at (cx, cy) facing local -x (the audience side): two posts, a top beam,
    diagonal braces, a dark frame and a glowing white face inset from it. The name, if given, goes on the
    top beam facing the audience."""
    for sy in (-1.0, 1.0):
        py = cy + sy * (width / 2.0 - 60.0)
        f.box("screen_post", "dark_metal", cx, py, z0, z0 + height, 34.0, 34.0)
        f.box("screen_foot", "dark_metal", cx, py, z0, z0 + 24.0, 170.0, 90.0)
        # diagonal brace from the post (upper, at the post face) down-back to the deck behind the screen
        top_z = z0 + height * 0.62
        foot_x = cx + 250.0
        bln = math.hypot(foot_x - cx, top_z - z0)
        bpitch = -math.degrees(math.atan2(top_z - z0, foot_x - cx))
        f.boxc("screen_brace", "dark_metal", (cx + foot_x) / 2.0, py, (top_z + z0) / 2.0, bln, 14.0, 14.0,
               pitch=bpitch)
    f.box("screen_beam", "dark_metal", cx, cy, z0 + height - 26.0, z0 + height, 30.0, width)
    f.box("screen_frame", "black", cx - 4.0, cy, z0 + 110.0, z0 + height - 30.0, 14.0, width - 60.0)
    f.box("screen_face", "screen", cx - 13.0, cy, z0 + 130.0, z0 + height - 50.0, 4.0, width - 110.0)
    f.box("screen_glow", "screen_glow", cx - 16.5, cy, z0 + 150.0, z0 + height - 70.0, 2.0, width - 180.0)
    if name:
        pw = min(width - 200.0, 900.0)
        sz = max(30.0, min(52.0, (pw - 24.0) / max(1, len(name) * 0.55)))
        name_sign(f, "screen_name", name, cx - 12.0, cy, z0 + height - 64.0, z0 + height - 8.0,
                  pw, size=sz, facing_yaw=180.0)
    f.light("screen_light", cx - 260.0, cy, z0 + height - 160.0, 420.0, 1400.0, (230, 240, 255))
    bump("screen walls")


# ------------------------------------------------------------------ the two modules (f: Frame at module centre, oz = roof top)
def build_pool(f, rng, name):
    """A rooftop pool cinema on a 20 x 10 m paver deck (screen at the +x end, audience facing +x): a 9 x 6 m
    stone basin with the city's water, submerged steps and a bench ledge under the surface, a dark wet-edge
    band at the waterline, white coping, a glass infinity edge on the view (-y) side, a shallow sun-shelf
    with three float-in loungers in the shallows facing the screen, six dry loungers in two rows facing the
    screen, side tables, festoon lights, topiary, lanterns and a glass rail with a roof-access gap."""
    w, d = POOL_W, POOL_D
    f.box("pool_deck", "deck", 0.0, 0.0, 0.5, 6.0, w, d)
    f.box("deck_trim", "dark_metal", 0.0, -d / 2.0 + 14.0, 6.0, 8.0, w, 28.0)
    f.box("deck_trim", "dark_metal", 0.0, d / 2.0 - 14.0, 6.0, 8.0, w, 28.0)
    bx, bw, bd = -400.0, 900.0, 600.0
    f.box("basin_floor", "basin_pale", bx, 0.0, 6.0, 12.0, bw, bd)
    for sy in (-1.0, 1.0):
        f.box("basin_wall", "stone", bx, sy * (bd / 2.0 - 10.0), 6.0, 96.0, bw, 20.0)
    f.box("basin_wall_w", "stone", bx - bw / 2.0 + 10.0, 0.0, 6.0, 96.0, 20.0, bd)
    f.box("basin_wall_e", "stone", bx + bw / 2.0 - 10.0, 0.0, 6.0, 96.0, 20.0, bd)
    f.box("pool_water", "water", bx, 0.0, 47.0, 57.0, bw - 24.0, bd - 44.0)
    for sy in (-1.0, 1.0):
        f.box("wet_edge", "waterline", bx, sy * ((bd - 44.0) / 2.0 - 6.0), 57.0, 58.5, bw - 24.0, 12.0)
    for ex in (-1.0, 1.0):
        f.box("wet_edge", "waterline", bx + ex * ((bw - 24.0) / 2.0 - 6.0), 0.0, 57.0, 58.5, 12.0,
              bd - 82.0)
    for sy in (-1.0, 1.0):
        f.box("pool_coping", "white", bx, sy * (bd / 2.0 - 10.0), 96.0, 104.0, bw + 40.0, 40.0)
    f.box("pool_coping_w", "white", bx - bw / 2.0 + 10.0, 0.0, 96.0, 104.0, 40.0, bd - 40.0)
    f.box("pool_coping_e", "white", bx + bw / 2.0 - 10.0, 0.0, 96.0, 104.0, 40.0, bd - 40.0)
    # Submerged steps down the west end (kept to the north half, clear of the sun-shelf) and a bench ledge
    # along the north wall east of the steps, both under the surface.
    for k in range(3):
        f.box("pool_step", "basin_pale", bx - bw / 2.0 + 45.0 + k * 90.0, -160.0, 12.0, 58.0 - k * 15.0,
              90.0, 240.0)
    f.box("pool_bench", "basin_pale", -200.0, -210.0, 12.0, 44.0, 300.0, 90.0)
    # Glass infinity edge on the view (-y) side: a glass panel in place of a wall, steel posts, brass rail.
    f.box("infinity_glass", "glass", bx, -bd / 2.0 - 12.0, 6.0, 56.0, bw - 24.0, 3.0)
    for i in range(7):
        f.box("infinity_post", "steel", bx - (bw - 24.0) / 2.0 + (bw - 24.0) * i / 6.0, -bd / 2.0 - 12.0,
              6.0, 56.0, 5.0, 5.0)
    f.box("infinity_rail", "brass", bx, -bd / 2.0 - 12.0, 56.0, 61.0, bw - 24.0, 6.0)
    # Sun-shelf along the south side of the basin: shallow water over a raised floor, three float-in
    # loungers facing the screen (+x).
    f.box("shelf_floor", "basin_pale", bx, 180.0, 12.0, 36.0, bw - 40.0, 200.0)
    for i, sxx in enumerate((-650.0, -400.0, -150.0)):
        lounger(f, sxx, 180.0, 36.0, 0.0, SOFA[i % len(SOFA)])
    # Screen wall at the +x end with the place name on its beam, facing the audience (-x).
    screen_wall(f, 650.0, 0.0, 6.0, 1000.0, 560.0, name)
    # Six dry loungers in two rows facing the screen, with side tables at the row ends.
    for i, sxx in enumerate((170.0, 420.0)):
        for j, syy in enumerate((-350.0, 0.0, 350.0)):
            lounger(f, sxx, syy, 6.0, 0.0, SOFA[(i + j) % len(SOFA)])
    side_table(f, 295.0, -350.0, 6.0)
    side_table(f, 295.0, 350.0, 6.0)
    # Festoon poles inset from the deck corners with strings along both long edges.
    poles = []
    for pxx in (-880.0, 880.0):
        for pyy in (-380.0, 380.0):
            poles.append(festoon_pole(f, pxx, pyy, 6.0))
    string_lights(f, poles[0], poles[1], sag=60.0)
    string_lights(f, poles[2], poles[3], sag=60.0)
    topiary(f, -930.0, 300.0, 6.0, kind=0)
    topiary(f, -930.0, -300.0, 6.0, kind=1)
    lantern_post(f, -940.0, 150.0, 6.0, tag="pool_w")
    lantern_post(f, 600.0, 0.0, 6.0, tag="pool_e")
    f.light("pool", 250.0, 120.0, 306.0, 800.0, 1100.0)
    ex, ey = w / 2.0 - 70.0, d / 2.0 - 70.0
    glass_rail(f, -ex, ex, -ey, -ey, 6.0)
    glass_rail(f, -ex, ex, ey, ey, 6.0)
    glass_rail(f, ex, ex, -ey, ey, 6.0)
    glass_rail(f, -ex, -ex, -ey, ey, 6.0, gap=(ey - 70.0, ey + 70.0))
    bump("pool cinemas")


def build_lounge(f, rng, name):
    """A sky lounge on a 14 x 10 m paver deck: a pergola bar with a finned counter, a back-bar with lit
    bottles, stools and a name board, a sofa pair round a coffee table, a gas fire pit with four sofas,
    festoon lights, topiary and a glass rail with a roof-access gap."""
    w, d = LOUNGE_W, LOUNGE_D
    f.box("lounge_deck", "deck", 0.0, 0.0, 0.5, 6.0, w, d)
    f.box("deck_trim", "dark_metal", 0.0, -d / 2.0 + 14.0, 6.0, 8.0, w, 28.0)
    f.box("deck_trim", "dark_metal", 0.0, d / 2.0 - 14.0, 6.0, 8.0, w, 28.0)
    pergola(f, -600.0, -50.0, -380.0, 380.0, 6.0, h=300.0)
    back_bar(f, rng, -560.0, 0.0, 560.0, 6.0)
    bar_counter(f, -420.0, 0.0, 560.0, 6.0)
    for syy in (-180.0, -60.0, 60.0, 180.0):
        bar_stool(f, -295.0, syy, 6.0)
    name_sign(f, "lounge_name", name, -535.0, 0.0, 176.0, 296.0, 560.0, size=40.0, facing_yaw=0.0)
    fire_pit(f, rng, 330.0, 50.0, 6.0)
    coffee_table(f, 90.0, -330.0, 6.0)
    sofa(f, -30.0, -330.0, 6.0, 0.0, rng.choice(SOFA), width=190.0)
    sofa(f, 210.0, -330.0, 6.0, 180.0, rng.choice(SOFA), width=190.0)
    topiary(f, -150.0, -360.0, 6.0, kind=0)
    topiary(f, 20.0, 360.0, 6.0, kind=1)
    poles = []
    for pxx in (-600.0, 600.0):
        for pyy in (-400.0, 400.0):
            poles.append(festoon_pole(f, pxx, pyy, 6.0))
    string_lights(f, poles[0], poles[1], sag=55.0)
    string_lights(f, poles[2], poles[3], sag=55.0)
    f.light("lounge", -460.0, 0.0, 260.0, 700.0, 900.0)
    ex, ey = w / 2.0 - 70.0, d / 2.0 - 70.0
    glass_rail(f, -ex, ex, -ey, -ey, 6.0)
    glass_rail(f, -ex, ex, ey, ey, 6.0)
    glass_rail(f, ex, ex, -ey, ey, 6.0)
    glass_rail(f, -ex, -ex, -ey, ey, 6.0, gap=(ey - 70.0, ey + 70.0))
    bump("sky lounges")


# ------------------------------------------------------------------ roof finding (the hang_cinema.py way, plus a fine fit)
FURN = ("perg_", "plant", "shrub", "topiar", "soil", "bed_", "core", "hatch", "mast", "ramp",
        "kiosk", "fest_", "pole", "loung", "sofa", "chair", "table", "firepit", "bar_", "_bar",
        "back_", "stool", "bottle", "screen_", "proj_", "booth", "sign", "lamp", "deck",
        "rail_", "marq", "blade", "tank", "duct", "vent", "awning", "umb_")


def furniture_blocker(clear, x0, x1, y0, y1, z, h):
    """Any rooftop furniture, plant, core, hatch, screen, rail or other job's deck within FURN_KEEP of the
    box (own claims skipped). Plain architecture (fin walls, glow crowns, parapets, slabs) needs only the
    50 cm Clearance check the caller already ran."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z + 1.0, z + h), max(z + 1.0, z + h))
    for i in clear._hits(q, FURN_KEEP):
        lb = clear.boxes[i][1].lower()
        if lb.startswith(P.lower()):
            continue
        if any(w in lb for w in FURN):
            return clear.boxes[i][1]
    return None


def find_roofs(clear, blocks):
    """Flat-roof candidate points (z, x, y, block) on the district blocks: Clearance.ground() traces on a
    5 m lattice (the city_rooftops.py way), flat within 12 cm over 8 neighbours at 6.5 m, and at least
    15 m above the lowest ground sampled round the block. Sorted highest first, seeded tie-break."""
    rng = random.Random(OP.seed("amen_cinema_r-roofs"))
    cand = []
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        per = []
        for fx in (0.15, 0.5, 0.85):
            for (px, py) in ((x0 + 400.0, y0 + (y1 - y0) * fx), (x1 - 400.0, y0 + (y1 - y0) * fx),
                             (x0 + (x1 - x0) * fx, y0 + 400.0), (x0 + (x1 - x0) * fx, y1 - 400.0)):
                z = clear.ground(px, py)
                if z is not None:
                    per.append(z)
        if not per:
            log(f"roofs on {block}: no ground round the block, skipped")
            continue
        gmin = min(per)
        y = y0 + 1500.0
        while y <= y1 - 1500.0:
            x = x0 + 1500.0
            while x <= x1 - 1500.0:
                z = clear.ground(x, y)
                if z is not None and z >= gmin + MIN_UP:
                    good = 0
                    for kk in range(8):
                        a = math.radians(kk * 45.0)
                        zn = clear.ground(x + 650.0 * math.cos(a), y + 650.0 * math.sin(a))
                        if zn is not None and abs(zn - z) <= 12.0:
                            good += 1
                    if good == 8:
                        cand.append((z, x, y, block, rng.random()))
                x += 500.0
            y += 500.0
    cand.sort(key=lambda c: (-c[0], c[4]))
    log(f"roof candidates: {len(cand)} flat points at least 15 m up on the district blocks")
    return cand


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    if yaw % 180.0 == 0.0:
        return cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
    return cx - d / 2.0, cx + d / 2.0, cy - w / 2.0, cy + w / 2.0


def roof_flat(clear, x, y, z, w, d):
    """The roof under the whole deck (rim inset 80, centre, edge mid-points): every trace within 12 cm."""
    for (ox, oy) in ((0.0, 0.0), (-w / 2.0 + 80.0, -d / 2.0 + 80.0), (-w / 2.0 + 80.0, d / 2.0 - 80.0),
                     (w / 2.0 - 80.0, -d / 2.0 + 80.0), (w / 2.0 - 80.0, d / 2.0 - 80.0),
                     (-w / 2.0 + 80.0, 0.0), (w / 2.0 - 80.0, 0.0), (0.0, -d / 2.0 + 80.0),
                     (0.0, d / 2.0 - 80.0)):
        zn = clear.ground(x + ox, y + oy)
        if zn is None or abs(zn - z) > 12.0:
            return False
    return True


def spot_problem(clear, x, y, z, w, d, h, yaw):
    """Why a deck centre at (x, y) on the roof at z, turned yaw, does not fit (None when it fits): 50 cm
    clear of everything, 4 m off rooftop furniture and other decks, roof flat under the whole deck. Quiet:
    the grid search calls this hundreds of times, so it never logs; the caller summarises."""
    ww, dd = (w, d) if yaw % 180.0 == 0.0 else (d, w)
    x0, x1, y0, y1 = rect_bounds(x, y, ww, dd, 0.0)
    why = clear.blocked_by(x0, x1, y0, y1, z + 1.0, z + h, margin=CLEAR_MARGIN)
    if why is not None:
        return f"blocked by {why}"
    why = furniture_blocker(clear, x0, x1, y0, y1, z, h)
    if why is not None:
        return f"rooftop furniture within 4 m ({why})"
    if not roof_flat(clear, x, y, z, ww, dd):
        return "roof not flat under the deck"
    return None


def find_spot(clear, cand, w, d, h, placed, what):
    """First deck centre that fits, largest-module first: roof seeds highest first, each tried at yaw 0 and
    yaw 90 on a fine grid round the seed, on a block with no place yet and at least 80 m from other places.
    Failure reasons are summarised once (the grid tries hundreds of centres)."""
    problems = {}
    for (z, sx, sy, block, _r) in cand:
        if any(pb == block or math.hypot(sx - px, sy - py) < 8000.0 for (pb, px, py) in placed):
            continue
        for yaw in (0.0, 90.0):
            gx = sx - SEARCH_R
            while gx <= sx + SEARCH_R:
                gy = sy - SEARCH_R
                while gy <= sy + SEARCH_R:
                    problem = spot_problem(clear, gx, gy, z, w, d, h, yaw)
                    if problem is None:
                        ww, dd = (w, d) if yaw % 180.0 == 0.0 else (d, w)
                        x0, x1, y0, y1 = rect_bounds(gx, gy, ww, dd, 0.0)
                        clear.is_clear(x0, x1, y0, y1, z + 1.0, z + h, margin=CLEAR_MARGIN,
                                       what=f"{what} on {block}")
                        return gx, gy, z, yaw, block
                    problems[problem] = problems.get(problem, 0) + 1
                    gy += SEARCH_STEP
                gx += SEARCH_STEP
    if problems:
        top = sorted(problems.items(), key=lambda kv: -kv[1])[:5]
        log(f"{what}: no fitting centre; top rejection reasons: "
            + "; ".join(f"{c} x {k}" for k, c in top))
    return None


def place_modules(b, clear, blocks):
    """Try each module on the roof candidates, largest first: fitted, built into its own Batch, merged on
    success and claimed. The pool cinema first, then the sky lounge on a different block at least 80 m away."""
    cand = find_roofs(clear, blocks)
    if not cand:
        log("no flat Cinema Quarter roofs at least 15 m up found (jobs 197/263 may not be run yet)")
        SKIPPED.append("rooftop pool cinema (no qualifying roof)")
        SKIPPED.append("sky lounge (no qualifying roof)")
        return 0
    plan = [("pool", POOL_W, POOL_D, POOL_H, build_pool, POOL_NAME),
            ("lounge", LOUNGE_W, LOUNGE_D, LOUNGE_H, build_lounge, LOUNGE_NAME)]
    placed = []
    for (kind, w, d, h, builder, name) in plan:
        what = f"{kind} '{name}'"
        found = find_spot(clear, cand, w, d, h, placed, what)
        if found is None:
            log(f"{what}: no flat free roof for a {w / 100:.0f} x {d / 100:.0f} m deck, skipped")
            SKIPPED.append(f"{kind} {name} (no clear spot)")
            continue
        x, y, z, yaw, block = found
        ww, dd = (w, d) if yaw % 180.0 == 0.0 else (d, w)
        x0, x1, y0, y1 = rect_bounds(x, y, ww, dd, 0.0)
        local = Batch()
        rng = random.Random(OP.seed(f"amen-{kind}-{block}-{x:.0f}-{y:.0f}"))
        try:
            builder(Frame(local, x, y, z, yaw), rng, name)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {what} on {block}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} {name} (error)")
            clear.claim(x0, x1, y0, y1, z + 1.0, z + h)
            continue
        b.merge(local)
        clear.claim(x0, x1, y0, y1, z + 1.0, z + h)
        placed.append((block, x, y))
        log(f"place {what} on the {block} roof at ({x:.0f},{y:.0f},{z:.0f}) yaw {yaw:.0f}")
        bump("places")
    return len(placed)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    try:
        n = place_modules(batch, clear, blocks)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED roof module search: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("roof modules (search error)")
        n = 0
    batch.flush()
    log(f"rooftop places: {n} (pool cinemas and sky lounges)")
    log("no slides or lazy rivers built: no Rides JSONs and no WurkRide actors needed")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
