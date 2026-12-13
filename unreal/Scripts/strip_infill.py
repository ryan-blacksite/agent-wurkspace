"""strip_infill: fill the Strip's skipped lots (job 81 of the office swarm).

SWARM.md job table, row 81, word for word:
"The Strip: fill skipped lots (fountain hotels, marquee malls, a casino-free resort tower)"

SWARM.md, "Wave 2 (Ryan, Dec 12 night): jobs 80-111, in three layers", word for word (layer 1, the part that binds
this job):
"**District buildings (80-86):** fill what the district jobs left empty. Find empty blocks at run time: a block
where `city_clear.Clearance` finds no building is empty; never guess. Build on `district_plan.theme_blocks(...)`
with that district's theme and the same rules as 35-39 (`EDGE_KEEP`, plinths, skip steep lots). If the district's
own script isn't on main yet, read it on its branch (`swarm/out_north`, `swarm/out_south`, `swarm/out_west`) and
build against it."

SWARM.md, "## 36. The Strip (theme for job 36, plus 64 and 65)", word for word (the look this job fills in):
"**Picture to match:** blacksite-comms `references/city/strip-at-night.png`. Falling short of it gets the hand-in sent
back. The boulevard is the cross street between rows S4 and S5 (y -49500..-46500), from the Paseo west to the west edge
avenue. Hotels on the S4 and S5 blocks face it, set back behind **fountain lakes** (a long pool between the hotel and
the sidewalk, with fountain heads in rows; they don't need to dance yet), lit porte-cocheres, marquee signs, a few low
lit malls and clubs between. The towers are tall, curved or stepped glass in white, silver and pale grey (no gold, no
brown), lit at night. `STRIP_ARENA_BLOCKS` and `STRIP_THEATER_BLOCK` are kept for 64 and 65."

SWARM.md, "The city direction", word for word (the Strip):
"- **The Strip**: the Bellagio end of Las Vegas, never the trashy end. The south district (36), arena (64), theater (65)."

What it builds (label prefix stix_, folder City/Outskirts/South/Infill; engine shapes and existing materials only, no
new assets). It runs after job 36 (`out_south.py`) has built the Strip. For every block in
`district_plan.theme_blocks("strip")` (which already leaves out the arena and theatre blocks) it asks
`city_clear.Clearance` whether any building stands there: the block square clear from just above its lowest ground
to 25 m up, sampled out to the block line where buildings never reach (EDGE_KEEP), so a building covering the middle
can't pass for empty ground. Paving and lawns are surfaces, so a block job 36 fully built reads as taken and a block
it skipped reads as empty. Never a guess: a block that is not empty is left exactly as it is.
  On each empty block one building, in a fixed order (boulevard blocks first, each group by `outskirts_plan.seed`):
  resort: a casino-free resort tower. A raised entry terrace with steps down to the drive, a lit two-level podium
      (lobby, spa, restaurant and shops behind glass), a rooftop pool terrace (raised pool, black basin, still water,
      uplights, cabanas, loungers, palms in planters, a glass rail), and a slender tower with rounded ends: white
      balcony slabs on every floor with glass rails, silver-glass curtain walls lit from inside, and a lit glass crown
      with the resort's name. No gaming floor, no casino: spa, pool, restaurants and lounges.
  hotel_fountain: job 36's fountain hotel (the same builders, under stix_): a palm promenade, the fountain lake with
      rows of jets, a drive with a lit porte-cochere, a two-level white podium, and a curved or stepped glass tower
      34-44 floors with a lit crown and the hotel's name.
  marquee_mall: job 36's marquee mall (same builders, under stix_): a two-level arcade with white columns and a deep
      lit soffit, lit shopfronts in real rooms, a three-storey glass entrance under a marquee with chase lights, roof
      signs, and a palm forecourt with a round fountain.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with stix_, and nothing else. It never
  moves, hides or deletes anything it did not make (its "Removes" is nothing), and it fills no block that has a
  building on it.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after: podiums with their towers, steps, lakes, fountains, pylons, malls, pool terraces, palms,
  benches, cars. Paving checks each tile. A spot with no ground, steeper than OP.SLOPE_BUILD or in the way is skipped
  and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint and rim to a base above the
  highest, so nothing floats or sinks; every small part stands on the ground traced under it.
- Buildings stay EDGE_KEEP inside the block line. Forecourt pieces stay LINE_KEEP inside it, and the paving runs to
  PAVE_KEEP (3 cm) inside it, meeting job 34's sidewalk with no bare strip between. The arena and theatre blocks are
  not touched.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material); lights cast no
  shadows.

Run in the live editor (PC session only, after job 36 out_south):
    py "Scripts/strip_infill.py"
Log: strip_infill.txt next to this script.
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

P = "stix_"
FOLDER = "City/Outskirts/South/Infill"
THEME = "strip"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first (the Strip district's kit). A key with no loadable path stops the run
# before anything is destroyed.
MATS = {
    "stone_trim": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", SF + "MI_SF_BlackStone"],
    "window_lit": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "glass_body": ["/Game/City/Rooftops/M_Roof_Glass", SF + "MI_SF_GlassUpper"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "int_boutique": [SF + "MI_SF_Panel_boutique", SF + "MI_SF_Panel_upper"],
    "int_jewel": [SF + "MI_SF_Panel_jewel", SF + "MI_SF_Panel_boutique"],
    "int_cafe": [SF + "MI_SF_Panel_cafe", SF + "MI_SF_Panel_restaurant"],
    "int_lounge": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_DimCurtain"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Paving"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "roof": ["/Game/Materials/Tower/M_Roof_Membrane", "/Game/City/Rooftops/M_Roof_Grey"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "bench_wood": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "glass_silver": ["/Game/Bay/ReskinDetail/MI_Reskx_Silver_Flat", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "glow_strip": ["/Game/Materials/Exterior/M_Ext_WarmStrip", "/Game/City/Signage/M_SGN_GlowWarm"],
    "sign_glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "screen": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "int_lobby": [SF + "MI_SF_Panel_upper_dining", SF + "MI_SF_Panel_upper"],
    "drive": ["/Game/City/RealBuildings/M_RB_PlazaDark", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "deck": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
}

# Invented names only (never a real business).
NAMES = {
    "hotel": ["The Solenne", "Vellaire Resort", "The Castavia", "Orsano Grand", "Belmonde Resort & Spa",
              "The Avelline", "Marisante Hotel", "The Cerulean Crown", "Hotel Palorina", "The Estralla"],
    "mall": ["The Galleria Vellaro", "Promenade Ostara", "The Arcades Belmonde", "Corso Marisante"],
    "resort": ["The Meridian Vela", "Solace Crest", "The Aurelian", "Vantare Resort"],
}

# ================================================================== shared district kit (same in out_north/out_south/out_west)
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

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0       # forecourt pieces stay this far inside the block line (job 34's base course ends on the line)
PAVE_KEEP = 3.0        # the ring paving's outer edge stays this far inside the block line, meeting job 34's sidewalk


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


# ------------------------------------------------------------------ transforms and instancing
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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


# ------------------------------------------------------------------ ground, lots, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h, "yaw": yaw}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def entry_steps(f, clear, s, width, ly, what):
    """A flight of stone steps down the plinth's front (+x) face to the drive, when the base stands more than 40 cm
    above it: 34 cm treads, risers up to 17 cm, low cheek curbs. Checked and claimed; returns the number of risers."""
    edge = s["w"] / 2.0 + RIM
    x, y = f.world(edge + 120.0, ly)
    gz = clear.ground(x, y)
    if gz is None:
        return 0
    drop = s["base"] - gz
    if drop < 40.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front; steps capped at 24")
        n = 24
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    cx, cy = f.world(edge + run / 2.0 + 2.0, ly)
    x0, x1, y0, y1 = rect_bounds(cx, cy, run - 4.0, width + 40.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base
        f.box("entry_step", "plinth_cap", edge + 34.0 * k + 17.0, ly, gz - s["base"] - 30.0, -rise * (k + 1),
              34.0, width)
    for sy in (-1.0, 1.0):                    # low cheek curbs
        f.box("step_cheek", "plinth", edge + run / 2.0, ly + sy * (width / 2.0 + 20.0), gz - s["base"] - 30.0, 8.0,
              run, 40.0)
    clear.claim(x0, x1, y0, y1, gz - 30.0, s["base"])
    bump("step flights")
    return n


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def palm(f, rng, lx, ly, z0, h, uplight=True, light=False):
    """A tall palm: a slim ringed trunk with a slight lean, a full crown of drooping fronds, an uplight at its foot."""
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
    for k in range(n):                        # each frond arches: a wide inner half, a narrower drooping outer half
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
        f.cyl("palm_uplight", "uplight", lx, ly, -1.0, 4.0, 18.0)
        if light:
            f.light("palm_light", lx, ly, 120.0, 900.0, 900.0, (255, 214, 170))
    bump("palms")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth, body, lip) with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    else:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    bump("topiaries")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m: shaped body, glasshouse, wheels with rims, lit lamps."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)          # bonnet
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                      # boot deck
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


def canopy(f, lx, ly, z, depth, width, posts=True, edge="brass", yaw=0.0, soffit="soffit_glow", post_z0=0.0):
    """A flat entrance canopy reaching out along local -y of yaw: a thin slab with a lit soffit and a metal fascia,
    on two slim posts at its front corners (posts start at local z post_z0, the ground under them)."""
    cf = f.sub(lx, ly, yaw)
    cf.box("canopy", "black", 0.0, -depth / 2.0, z, z + 22.0, width, depth)
    cf.box("canopy_soffit", soffit, 0.0, -depth / 2.0, z - 1.5, z, width - 30.0, depth - 30.0)
    cf.box("canopy_fascia", edge, 0.0, -depth + 2.0, z - 4.0, z + 26.0, width + 4.0, 4.0)
    for sx in (-1.0, 1.0):
        cf.box("canopy_fascia", edge, sx * (width / 2.0 + 2.0), -depth / 2.0, z - 4.0, z + 26.0, 4.0, depth)
        if posts:
            cf.cyl("canopy_post", edge, sx * (width / 2.0 - 25.0), -depth + 25.0, post_z0 - 5.0, z, 6.0)


def curtain_wall(f, rng, u0, u1, z0, z1, floor_h, bay, glass="shop_glass", lit="window_lit", lit_share=0.25,
                 mull="mullion_light", spandrel="white_panel", depth=0.0):
    """A curtain wall on a face frame (local x out of the face, y along it) from u0 to u1, z0 to z1: glass panes
    (a share lit warm from inside at night), vertical mullions every bay, a transom and spandrel at every floor.
    depth is the face's x (the glass sits 4 cm in front of it)."""
    nb = max(1, int(round((u1 - u0) / bay)))
    bw = (u1 - u0) / nb
    nf = max(1, int(round((z1 - z0) / floor_h)))
    fh = (z1 - z0) / nf
    for k in range(nf):
        zb = z0 + k * fh
        for i in range(nb):
            u = u0 + bw * (i + 0.5)
            mk = lit if rng.random() < lit_share else glass
            f.box("cw_pane", mk, depth + 4.0, u, zb + 70.0, zb + fh - 4.0, 3.0, bw - 6.0)
        f.box("cw_spandrel", spandrel, depth + 5.0, (u0 + u1) / 2.0, zb, zb + 70.0, 4.0, u1 - u0)
        f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, zb + 66.0, zb + 74.0, 8.0, u1 - u0)
    for i in range(nb + 1):
        f.box("cw_mullion", mull, depth + 9.0, u0 + bw * i, z0, z1, 10.0, 7.0)
    f.box("cw_transom", mull, depth + 8.0, (u0 + u1) / 2.0, z1 - 4.0, z1 + 4.0, 8.0, u1 - u0)


def shopfront(f, rng, u0, u1, z0, z1, interior="int_lobby", glass="shop_glass", frame="black", depth=0.0,
              recess=35.0, room=260.0, sill=40.0, door_at=None, lift=0.0):
    """A lit shopfront on a face frame (x out, y along): a stall riser, glass in a slim black frame set back
    `recess` cm, and a warm room `room` cm deep behind it (back wall, ceiling glow), so it reads as a lit room."""
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    gx = depth - recess
    f.box("sf_riser", frame, gx + 4.0, uc, z0, z0 + sill, 10.0, w)
    f.box("sf_glass", glass, gx, uc, z0 + sill, z1 - 8.0, 2.0, w - 8.0)
    f.box("sf_frame", frame, gx + 3.0, uc, z1 - 10.0, z1, 8.0, w)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        f.box("sf_frame", frame, gx + 3.0, u0 + w * i / n, z0 + sill, z1 - 10.0, 7.0, 6.0)
    f.box("sf_room", interior, gx - room, uc, z0, z1, 6.0, w)                       # lit back wall
    f.box("sf_floor", "interior_floor", gx - room / 2.0, uc, z0 - 2.0 + lift, z0 + 1.0 + lift, room, w)
    f.box("sf_ceiling", "soffit_glow", gx - room / 2.0, uc, z1 - 2.0 + lift, z1 + 4.0 + lift, room, w)
    for s in (-1.0, 1.0):                                                           # reveals
        f.box("sf_reveal", frame, gx + recess / 2.0, uc + s * (w / 2.0 - 3.0), z0, z1, recess, 6.0)
    if door_at is not None:
        f.box("sf_door", "brass", gx + 5.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 40.0)   # pull handle


# ------------------------------------------------------------------ ground-following paving, spots
def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed."""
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
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))      # pitch up: local x rises
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))     # roll up: local y falls, so negate
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


def low_balustrade(f, u0, u1, x, z, h=90.0, mk="stone_trim"):
    """A low stone balustrade along a frame's y from u0 to u1 at local x: plinth, balusters, piers, coping."""
    w = u1 - u0
    f.box("bal_base", mk, x, (u0 + u1) / 2.0, z, z + 14.0, 30.0, w)
    f.box("bal_coping", mk, x, (u0 + u1) / 2.0, z + h - 12.0, z + h, 36.0, w)
    n = int(w / 18.0)
    for i in range(n):
        y = u0 + 9.0 + (w - 18.0) * i / max(1, n - 1)
        if i % 12 == 0:
            f.box("bal_pier", mk, x, y, z + 14.0, z + h - 12.0, 30.0, 30.0)
        else:
            f.cyl("baluster", mk, x, y, z + 14.0, z + h - 12.0, 4.8)


# ================================================================== the Strip
INNER = 6000.0        # a block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
FACE = HALF + RIM + 50.0
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP      # local x of the block line, less LINE_KEEP
PAVE_LINE = HALF + OP.EDGE_KEEP - PAVE_KEEP - 2.0   # pave_strip edge for the ring: its tiles overrun their cell by 2 cm
BLVD_Y = (OP.ROWS_OUT["S5"][1], OP.ROWS_OUT["S4"][0])   # the boulevard: the cross street between S5 and S4


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side a block faces: S4 blocks face south onto the boulevard, S5 north onto it, S6 north to S5's street."""
    row = block.split("-")[1]
    return -90.0 if row == "S4" else 90.0


def on_boulevard(block):
    return block.split("-")[1] in ("S4", "S5")


# ------------------------------------------------------------------ hotel towers
def facets_arc(xc, R, span, n):
    """Facets (centre x, centre y, outward yaw, width) of an arc of radius R about (xc, 0), convex toward +x."""
    out = []
    for k in range(n):
        t = math.radians(-span / 2.0 + span * (k + 0.5) / n)
        w = 2.0 * R * math.sin(math.radians(span / n) / 2.0)
        out.append((xc + R * math.cos(t), R * math.sin(t), math.degrees(t), w))
    return out


def facets_round_slab(L, D, n_end=6):
    """Facets of a slab L long (local y) and D deep (local x) with half-round ends, centred on the origin."""
    s = (L - D) / 2.0
    out = [(D / 2.0, 0.0, 0.0, 2 * s), (-D / 2.0, 0.0, 180.0, 2 * s)]
    r = D / 2.0
    for sy in (1.0, -1.0):
        for k in range(n_end):
            a = 180.0 * (k + 0.5) / n_end                   # round the end: 0..180 deg (+y end), 180..360 (-y end)
            t = math.radians(a if sy > 0 else 180.0 + a)
            w = 2.0 * r * math.sin(math.radians(180.0 / n_end) / 2.0)
            cxp = r * math.cos(math.radians(180.0 / n_end) / 2.0)
            out.append((cxp * math.cos(t), sy * s + cxp * math.sin(t), math.degrees(t), w))
    return out


def glass_skin(f, rng, facets, z0, z1, fh, lit_share, fins=True):
    """Curtain walls on a list of facets (each a face frame: x out, y along), white fins at every facet joint, a
    stone floor band every 5th floor."""
    for (x, y, yaw, w) in facets:
        ff = f.sub(x, y, yaw)
        curtain_wall(ff, rng, -w / 2.0 + 4.0, w / 2.0 - 4.0, z0, z1, fh, min(160.0, w / max(1, round(w / 160.0))),
                     glass="window_dark", lit="window_lit", lit_share=lit_share, mull="mullion_light",
                     spandrel="glass_silver", depth=-12.0)
        if fins:
            ff.box("tw_fin", "white_panel", 30.0, w / 2.0, z0, z1 + 60.0, 60.0, 22.0)
        nfl = int(round((z1 - z0) / fh))
        for k in range(5, nfl, 5):
            ff.box("tw_band", "white_panel", 6.0, 0.0, z0 + k * fh - 30.0, z0 + k * fh + 20.0, 16.0, w + 2.0)


def crown(f, facets, z, h, name_facet=None, name="", rgb=(255, 248, 235), label="tower_name"):
    """A lit crown over the top floors: a glass screen on every facet with white fins, a glowing line at its foot and
    top, and the tower's name across the facet facing the boulevard."""
    for i, (x, y, yaw, w) in enumerate(facets):
        ff = f.sub(x, y, yaw)
        ff.box("crown_screen", "shop_glass", 8.0, 0.0, z, z + h, 3.0, w)
        ff.box("crown_line", "crown_glow", 12.0, 0.0, z - 10.0, z + 10.0, 6.0, w + 2.0)
        ff.box("crown_line", "crown_glow", 12.0, 0.0, z + h - 14.0, z + h, 6.0, w + 2.0)
        n = max(1, int(w / 220.0))
        for k in range(n + 1):
            ff.box("crown_fin", "white_panel", 14.0, -w / 2.0 + w * k / n, z, z + h + 120.0, 24.0, 14.0)
        if i == name_facet and name:
            ff.text(label, name, 30.0, 0.0, z - 260.0, 420.0, rgb)


def hotel_tower(f, rng, kind, z0, floors, name):
    """The tower over the podium (frame at the podium roof). kind "arc": a crescent slab bowed toward the boulevard,
    fins at every facet; kind "steps": three stacked slabs with half-round ends, each tier set back, roof terraces
    with palms at each step. Both glass in white and silver, a lit crown with the hotel's name."""
    fh = 340.0
    if kind == "arc":
        R, Dt, span, n = 4500.0, 1500.0, 64.0, 14
        xc = -800.0 - R
        H = floors * fh
        outer = facets_arc(xc, R, span, n)
        inner = [(x, y, yaw + 180.0, w) for (x, y, yaw, w) in facets_arc(xc, R - Dt, span, n)]
        for (x, y, yaw, w), (xi, yi, _, wi) in zip(outer, inner):
            mx, my = (x + xi) / 2.0, (y + yi) / 2.0
            f.boxc("tw_body", "glass_body", mx, my, z0 + H / 2.0, Dt - 30.0, w + 10.0, H, yaw=yaw)
            f.boxc("tw_roof", "roof", mx, my, z0 + H + 15.0, Dt - 60.0, w, 30.0, yaw=yaw)
        for sgn in (-1.0, 1.0):                     # white stone end walls with a lit slot, the full height
            t = math.radians(sgn * span / 2.0)
            rm = R - Dt / 2.0
            ex, ey = xc + rm * math.cos(t), rm * math.sin(t)
            ef = f.sub(ex, ey, math.degrees(t) + sgn * 90.0)
            ef.box("tw_end", "white_panel", 20.0, 0.0, z0 - 20.0, z0 + H + 700.0, 80.0, Dt + 60.0)
            ef.box("tw_end_slot", "glow_strip", 61.0, 0.0, z0 + 200.0, z0 + H + 600.0, 3.0, 40.0)
        glass_skin(f, rng, outer, z0, z0 + H, fh, 0.32)
        glass_skin(f, rng, inner, z0, z0 + H, fh, 0.22, fins=False)
        crown(f, outer, z0 + H, 700.0, name_facet=n // 2, name=name)
        crown(f, inner, z0 + H, 700.0)
        return H + 820.0
    # stepped slabs with round ends
    tiers = [(5200.0, 1800.0, int(floors * 0.5)), (4200.0, 1600.0, int(floors * 0.3)), (3000.0, 1400.0, 0)]
    tiers[2] = (3000.0, 1400.0, floors - tiers[0][2] - tiers[1][2])
    z = z0
    xs = -1700.0
    last = None
    for ti, (L, D, nf) in enumerate(tiers):
        H = nf * fh
        cxp = xs - ti * 120.0
        tf = f.sub(cxp, 0.0, 0.0)
        tf.box("tw_body", "glass_body", 0.0, 0.0, z, z + H, D - 30.0, L - D)
        for sy in (-1.0, 1.0):
            tf.cyl("tw_body", "glass_body", 0.0, sy * (L - D) / 2.0, z, z + H,
                   D / 2.0 * math.cos(math.radians(15.0)) - 22.0)          # inside the facet planes of the ends
        fac = facets_round_slab(L, D)
        glass_skin(tf, rng, fac, z, z + H, fh, 0.3)
        if ti < 2:                                  # the terrace on top of this tier, round the next one
            tf.box("tw_terrace", "white_panel", 0.0, 0.0, z + H, z + H + 30.0, D + 60.0, L - D)
            for sy in (-1.0, 1.0):
                tf.cyl("tw_terrace", "white_panel", 0.0, sy * (L - D) / 2.0, z + H, z + H + 30.0, D / 2.0 + 30.0)
                tf.box("tw_terrace_rail", "rail_glass", D / 2.0 + 25.0, sy * (L - D) / 4.0, z + H + 30.0, z + H + 140.0,
                       3.0, (L - D) / 2.0)
                tf.box("tw_terrace_rail", "rail_glass", -D / 2.0 - 25.0, sy * (L - D) / 4.0, z + H + 30.0,
                       z + H + 140.0, 3.0, (L - D) / 2.0)
                palm(tf, rng, 0.0, sy * (L / 2.0 - 160.0), z + H + 30.0, 700.0, uplight=True)
        last = (tf, fac, z + H)
        z += H
    tf, fac, ztop = last
    crown(tf, fac, ztop, 700.0, name_facet=0, name=name)
    tf.box("tw_roof", "roof", 0.0, 0.0, ztop, ztop + 30.0, 1100.0, 1500.0)
    return ztop - z0 + 820.0


# ------------------------------------------------------------------ the hotel block
def fountain_lake(b, clear, rng, f, block):
    """The fountain lake between the drive and the promenade: a raised stone basin with a balustrade on its street
    side, a black basin floor, still water, three rows of fountain heads (thin jets of three heights, nozzles, foam
    at the foot), tall shooters on the middle row, and underwater uplights. Returns its site or None."""
    lx, w, d = 2050.0, 1600.0, 5800.0
    wx, wy = f.world(lx, 0.0)
    s = find_lot(clear, [(wx, wy)], w, d, 1900.0, f.yaw, f"fountain lake on {block}", slope=250.0)
    if s is None:
        return None
    lf = site_frame(b, s)
    lf.box("lake_wall", "plinth", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], 40.0, w + 2 * RIM, d + 2 * RIM)
    lf.box("lake_floor", "black_marble", 0.0, 0.0, 40.0, 44.0, w + 4.0, d + 4.0)
    lf.box("lake_water", "water", 0.0, 0.0, 66.0, 68.0, w + 4.0, d + 4.0)
    for sx in (-1.0, 1.0):                           # the coping ring round the water, 30 cm proud of it
        lf.box("lake_coping", "stone_trim", sx * (w / 2.0 + RIM / 2.0), 0.0, 40.0, 98.0, RIM, d + 2 * RIM)
        lf.box("lake_coping", "stone_trim", 0.0, sx * (d / 2.0 + RIM / 2.0), 40.0, 98.0, w, RIM)
    low_balustrade(lf, -d / 2.0 - RIM + 20.0, d / 2.0 + RIM - 20.0, w / 2.0 + RIM - 30.0, 98.0)
    rows = (-450.0, 0.0, 450.0)
    n = 0
    for ri, x in enumerate(rows):
        y = -d / 2.0 + 150.0
        k = 0
        while y < d / 2.0 - 140.0:
            tall = ri == 1 and k % 6 == 3
            h = 1500.0 if tall else (rng.choice((380.0, 520.0, 680.0)) if ri != 1 else 820.0)
            lf.cyl("lake_nozzle", "black", x, y, 60.0, 70.0, 7.0)
            lf.cyl("lake_jet", "jet", x, y, 68.0, 68.0 + h, 3.2 if not tall else 6.0)
            lf.cyl("lake_jet", "jet", x, y, 68.0 + h * 0.6, 68.0 + h * 0.98, 6.0 if not tall else 11.0)
            lf.ell("lake_foam", "jet", x, y, 70.0, 30.0, 30.0, 8.0)
            if k % 2 == 0:
                lf.cyl("lake_uplight", "uplight", x + 60.0, y, 44.0, 46.0, 12.0)
            y += 120.0
            k += 1
            n += 1
    for y in (-d / 3.0, 0.0, d / 3.0):
        lf.light("lake_light", 0.0, y, 300.0, 1200.0, 2400.0, (215, 230, 255))
    bump("fountain heads", n)
    claim_site(clear, s)
    return s


def marquee_pylon(b, clear, f, lx, ly, name, block, h=1900.0):
    """A marquee pylon: a stone base, two white columns, a lit sign cabinet with chase lights round its border and a
    screen below, the name on both faces (it faces up and down the boulevard)."""
    wx, wy = f.world(lx, ly)
    s = find_lot(clear, [(wx, wy)], 260.0, 1300.0, h + 120.0, f.yaw, f"marquee pylon on {block}", slope=200.0)
    if s is None:
        return None
    pf = site_frame(b, s)
    plinth(pf, s)
    pf.box("pylon_base", "stone_trim", 0.0, 0.0, 0.0, 120.0, 220.0, 1100.0)
    for sy in (-1.0, 1.0):
        pf.box("pylon_column", "white_panel", 0.0, sy * 420.0, 120.0, h - 600.0, 90.0, 120.0)
    pf.box("pylon_cabinet", "white_panel", 0.0, 0.0, h - 620.0, h, 110.0, 1260.0)
    for sx in (-1.0, 1.0):
        pf.box("pylon_face", "sign_glow", sx * 56.0, 0.0, h - 560.0, h - 60.0, 3.0, 1160.0)
        pf.box("pylon_screen", "screen", sx * 46.0, 0.0, h - 1300.0, h - 700.0, 3.0, 760.0)
        for k in range(30):                         # chase lights round the cabinet
            t = k / 30.0
            if t < 0.5:
                y, z = -580.0 + 2320.0 * t, h - 30.0
            else:
                y, z = 580.0 - 2320.0 * (t - 0.5), h - 590.0
            pf.ell("pylon_bulb", "bulb", sx * 58.0, y, z, 6.0, 6.0, 6.0)
        pf.text("pylon_name", name, sx * 60.0, 0.0, h - 310.0, 150.0, (40, 30, 20), yaw=0.0 if sx > 0 else 180.0)
    pf.box("pylon_screen_frame", "black", 0.0, 0.0, h - 1310.0, h - 690.0, 86.0, 780.0)
    claim_site(clear, s)
    bump("marquee pylons")
    return s


def porte_cochere_clear(clear, pc, base, rim, depth, width, top, block):
    """True when the porte-cochere's whole reach is clear: the part beyond the podium's own plinth claim (local y from
    about -rim out to -depth, full width), from the lowest ground under it up to its top. It is then claimed: the slab and
    its fascia as one band from 30 cm under the soffit to the top (so the drive, its paving and cars stay free under
    it), and each post's own column from the ground. False (logged) when the ground is missing or anything is in the
    way, and the hotel goes up without it."""
    zs = [clear.ground(*pc.world(lx, ly)) for lx in (-width / 2.0, 0.0, width / 2.0)
          for ly in (-rim - 2.0, -depth / 2.0, -depth)]
    if any(z is None for z in zs):
        log(f"skip porte-cochere on {block}: no ground under part of it")
        return False
    lo = min(zs) - 10.0
    near = rim + 12.0                     # 12 cm off the podium's claim, so the 10 cm check margin doesn't touch it
    cx, cy = pc.world(0.0, -(near + depth + 10.0) / 2.0)
    x0, x1, y0, y1 = rect_bounds(cx, cy, width + 20.0, depth + 10.0 - near, pc.yaw)
    if not clear.is_clear(x0, x1, y0, y1, lo, base + top, margin=10.0, what=f"porte-cochere on {block}"):
        return False
    clear.claim(x0, x1, y0, y1, base + 590.0, base + top)
    for sx in (-1.0, 1.0):
        px, py = pc.world(sx * (width / 2.0 - 25.0), -depth + 25.0)
        clear.claim(px - 25.0, px + 25.0, py - 25.0, py + 25.0, lo, base + top)
    bump("porte-cocheres")
    return True


def build_hotel(b, clear, rng, block, name, kind):
    """A Strip resort hotel facing the boulevard: from the street in, a palm promenade, the fountain lake, a drive
    with a lit porte-cochere, a two-level podium with a lit lobby and shops, and a curved or stepped glass tower."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    floors = rng.randint(34, 42) if kind == "arc" else rng.randint(36, 44)
    pod_h = 1650.0
    # the podium (and the tower over it) first: without it the block is skipped
    pw, pd, pcx = 2550.0, 5600.0, -1625.0
    wx, wy = f.world(pcx, 0.0)
    est = floors * 340.0 + 900.0
    s = find_lot(clear, [(wx, wy)], pw, pd, pod_h + est, fy, f"hotel podium and tower on {block}")
    if s is None:
        SKIPPED.append(f"hotel on {block}")
        return False
    pf = site_frame(b, s)
    plinth(pf, s)
    claim_site(clear, s)
    lobby = 750.0
    # podium: a lit glass lobby across the drive face, shops round the sides, a white upper level with a light line
    pf.box("pod_core", "white_panel", -300.0, 0.0, 0.0, lobby, pw - 600.0, pd)
    front = pf.sub(pw / 2.0, 0.0, 0.0)
    nb = 8
    for i in range(nb):
        u0 = -pd / 2.0 + 120.0 + (pd - 240.0) * i / nb + 25.0
        u1 = u0 + (pd - 240.0) / nb - 50.0
        shopfront(front, rng, u0, u1, 0.0, lobby - 40.0, interior=("int_lobby" if 2 <= i <= 5 else "int_boutique"),
                  frame="mullion_light", recess=40.0, room=560.0, door_at=(u0 + u1) / 2.0 if i in (3, 4) else None)
    for i in range(nb + 1):
        front.box("pod_pier", "white_panel", 8.0, -pd / 2.0 + 120.0 + (pd - 240.0) * i / nb, 0.0, lobby, 16.0, 50.0)
    for side in (1.0, -1.0):                       # shops along both side faces
        sf = pf.sub(0.0, side * pd / 2.0, side * 90.0)
        for i in range(4):
            u0 = -pw / 2.0 + 150.0 + (pw - 300.0) * i / 4 + 25.0
            u1 = u0 + (pw - 300.0) / 4 - 50.0
            shopfront(sf, rng, u0, u1, 0.0, lobby - 60.0, interior=rng.choice(("int_boutique", "int_jewel", "int_cafe")),
                      frame="mullion_light", recess=40.0, room=300.0, lift=0.6)
    pf.box("pod_upper", "white_panel", 0.0, 0.0, lobby, pod_h, pw, pd)
    for sgn, fx, L in ((0.0, pw / 2.0, pd), (180.0, -pw / 2.0, pd)):
        uf = pf.sub(fx, 0.0, sgn)
        uf.box("pod_light_line", "glow_strip", 3.0, 0.0, lobby + 30.0, lobby + 50.0, 4.0, L)
        uf.box("pod_light_line", "glow_strip", 3.0, 0.0, pod_h - 60.0, pod_h - 40.0, 4.0, L)
        curtain_wall(uf, rng, -L / 2.0 + 300.0, L / 2.0 - 300.0, lobby + 120.0, pod_h - 120.0, pod_h - lobby - 240.0,
                     300.0, glass="window_dark", lit="window_lit", lit_share=0.4, mull="mullion_light",
                     spandrel="white_panel", depth=0.0)
    front.text("hotel_podium_name", name, 14.0, 0.0, lobby + (pod_h - lobby) / 2.0, 140.0, (255, 246, 230))
    pf.box("pod_roof", "roof", 0.0, 0.0, pod_h, pod_h + 25.0, pw - 40.0, pd - 40.0)
    pf.box("pod_parapet", "white_panel", pw / 2.0 - 10.0, 0.0, pod_h, pod_h + 110.0, 20.0, pd)
    for sx in (-1.0, 1.0):                          # topiary on the plinth either side of the drive face
        topiary(Frame(b, *pf.world(pw / 2.0, 0.0), s["base"], fy + 90.0), sx * 1500.0, -60.0, 0.0, kind=1, size=1.2)
    tower_h = hotel_tower(Frame(b, cx, cy, s["base"], fy), rng, kind, pod_h + 25.0, floors, name)  # block axes
    log(f"  hotel '{name}' on {block}: {kind} tower, {floors} floors over a {pod_h / 100:.1f} m podium "
        f"(top about {(pod_h + tower_h) / 100:.0f} m), ground {s['mn']:.0f}..{s['mx']:.0f}")
    entry_steps(pf, clear, s, 900.0, 0.0, f"hotel entry steps on {block}")
    # the drive between the podium and the lake, out to both side streets
    pave_strip(b, clear, f, -150.0, 1050.0, -PAVE_LINE, PAVE_LINE, mk="drive", tile=300.0)
    # porte-cochere over the drive (after the drive paving, which is only ground to the clearance check), on slim
    # white columns on the lake side
    pc = Frame(b, *pf.world(pw / 2.0, 0.0), s["base"], fy + 90.0)       # its local -y points out over the drive
    if porte_cochere_clear(clear, pc, s["base"], RIM, 1250.0, 2600.0, 700.0, block):
        gz = clear.ground(*pc.world(0.0, -1225.0))
        canopy(pc, 0.0, 0.0, 620.0, 1250.0, 2600.0, posts=True, edge="mullion_light",
               post_z0=(gz - s["base"]) if gz is not None else -40.0)
        pc.box("pc_fascia_glow", "crown_glow", 0.0, -1252.0, 640.0, 650.0, 2600.0, 3.0)
        pc.light("porte_light", 0.0, -600.0, 560.0, 900.0, 1800.0)
        pc.text("porte_name", name, 0.0, -1256.0, 685.0, 70.0, (255, 246, 230), yaw=-90.0)
    lake = fountain_lake(b, clear, rng, f, block)
    for k, ly in enumerate((-700.0, 0.0, 700.0)):  # cars in the drive under the porte-cochere
        z = spot_ok(clear, f, 450.0, ly, 110.0, 260.0, 160.0, f"drive car {block}")
        if z is not None:
            car(Frame(b, *f.world(450.0, ly), z, fy), 0.0, 0.0, 0.0, 90.0 if k % 2 else -90.0,
                rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
    # the promenade between the lake and the street: paving, uplit palms, benches, the pylon at one end
    pave_strip(b, clear, f, HALF + 10.0, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers_light")
    pylon_y = (HALF + 600.0) * (1.0 if rng.random() < 0.5 else -1.0)
    marquee_pylon(b, clear, f, LINE - 350.0, pylon_y, name, block)
    ly = -LINE + 450.0
    k = 0
    while ly < LINE - 400.0:
        for lx in (HALF + 330.0, LINE - 250.0):
            z = spot_ok(clear, f, lx, ly, 70.0, 70.0, 1200.0, f"promenade palm {block}")
            if z is not None:
                palm(Frame(b, *f.world(lx, ly), z, fy), rng, 0.0, 0.0, 0.0, rng.uniform(950.0, 1250.0),
                     light=(k % 4 == 0 and lx < LINE - 300.0))
        if k % 2 == 1:
            z = spot_ok(clear, f, HALF + 330.0, ly + 400.0, 40.0, 100.0, 100.0, f"promenade bench {block}")
            if z is not None:
                bench(Frame(b, *f.world(HALF + 330.0, ly + 400.0), z, fy), 0.0, 0.0, 0.0, 0.0)   # faces the lake
        ly += 800.0
        k += 1
    # the sides and back: paving to the block line round the drive, palms along the side streets and the back
    grounds(b, clear, rng, f, block, HALF + 10.0, gaps=((-150.0, 1050.0),))
    if lake is None:
        log(f"  {block}: no fountain lake (logged above); the hotel stands without it")
    return True


# ------------------------------------------------------------------ malls
def grounds(b, clear, rng, f, block, x0, gaps=(), palms=("left", "right", "back")):
    """Paving over the rest of the block's ring to the block line, without overlaps: the front area from x0 out,
    the two side bands and the back band (skipping the x intervals in gaps), and palms along the chosen block lines."""
    def strips(xa, xb):
        cuts = sorted(g for g in gaps if g[1] > xa and g[0] < xb)
        out, x = [], xa
        for g0, g1 in cuts:
            if g0 > x:
                out.append((x, g0))
            x = max(x, g1)
        if x < xb:
            out.append((x, xb))
        return out
    for xa, xb in strips(-PAVE_LINE, x0):
        pave_strip(b, clear, f, xa, xb, FACE, PAVE_LINE)
        pave_strip(b, clear, f, xa, xb, -PAVE_LINE, -FACE)
    pave_strip(b, clear, f, -PAVE_LINE, -FACE, -FACE, FACE)
    for side, yaw in (("left", 90.0), ("right", -90.0), ("back", 180.0)):
        if side not in palms:
            continue
        sf = Frame(b, f.ox, f.oy, 0.0, f.yaw + yaw)
        u = -HALF + 450.0
        while u < HALF - 300.0:
            z = spot_ok(clear, sf, LINE - 220.0, u, 70.0, 70.0, 1200.0, f"edge palm {block}")
            if z is not None:
                palm(Frame(b, *sf.world(LINE - 220.0, u), z, sf.yaw), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1150.0))
            u += 900.0


def build_mall(b, clear, rng, block, name):
    """A low lit mall: a two-level arcade along the front with white columns and a deep canopy, lit shopfronts set in
    real rooms, a three-storey glass entrance under a marquee with chase lights and the mall's name, a lit glass upper
    level, roof signs, and a palm forecourt with a round fountain."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    w, d, mcx = 3600.0, 5600.0, -900.0
    g1, g2 = 620.0, 520.0
    H = g1 + g2
    wx, wy = f.world(mcx, 0.0)
    s = find_lot(clear, [(wx, wy)], w, d, H + 900.0, fy, f"mall on {block}")
    if s is None:
        SKIPPED.append(f"mall on {block}")
        return False
    mf = site_frame(b, s)
    plinth(mf, s)
    entry_steps(mf, clear, s, 1200.0, 0.0, f"mall entry steps on {block}")
    claim_site(clear, s, 40.0)
    mf.box("mall_core", "white_panel", -300.0, 0.0, 0.0, g1, w - 600.0, d - 600.0)
    for k, (fx, fyy, fyaw, L) in enumerate(((w / 2.0, 0.0, 0.0, d), (0.0, d / 2.0, 90.0, w), (0.0, -d / 2.0, -90.0, w))):
        ff = mf.sub(fx, fyy, fyaw)
        nb = int(L // 650.0)
        bw = (L - 200.0) / nb
        for i in range(nb):
            u0 = -L / 2.0 + 100.0 + bw * i + 30.0
            u1 = u0 + bw - 60.0
            uc = (u0 + u1) / 2.0
            if k == 0 and abs(uc) < 700.0:
                continue                             # the entrance portal goes here
            shopfront(ff, rng, u0, u1, 0.0, g1 - 80.0, interior=rng.choice(("int_boutique", "int_jewel", "int_cafe")),
                      frame="mullion_light", recess=30.0, room=300.0 if k else 420.0, door_at=uc,
                      lift=0.0 if k == 0 else 0.6)
        for i in range(nb + 1):
            u = -L / 2.0 + 100.0 + bw * i
            if k == 0:
                ff.cyl("mall_column", "white_panel", 330.0, u, 0.0, g1, 28.0)
            ff.box("mall_pier", "white_panel", 6.0, u, 0.0, g1, 12.0, 60.0)
        if k == 0:
            ff.box("mall_arcade_roof", "white_panel", 180.0, 0.0, g1 - 20.0, g1 + 40.0, 380.0, L)
            ff.box("mall_arcade_soffit", "soffit_glow", 180.0, 0.0, g1 - 22.0, g1 - 20.0, 360.0, L - 20.0)
        ff.box("mall_band", "white_panel", 3.0, 0.0, g1, g1 + 60.0, 8.0, L)
        curtain_wall(ff, rng, -L / 2.0 + 60.0, L / 2.0 - 60.0, g1 + 60.0, H - 80.0, H - g1 - 140.0, 250.0,
                     glass="window_dark", lit="window_lit", lit_share=0.55, mull="mullion_light",
                     spandrel="white_panel", depth=-30.0)
        ff.box("mall_frieze", "sign_glow" if k == 0 else "white_panel", 6.0, 0.0, H - 80.0, H + 40.0, 10.0, L)
    mf.box("mall_upper", "white_panel", -30.0, 0.0, g1, H, w - 60.0, d - 60.0)
    mf.box("mall_roof", "roof", 0.0, 0.0, H, H + 25.0, w, d)
    mf.box("mall_parapet", "white_panel", w / 2.0, 0.0, H + 25.0, H + 120.0, 20.0, d)
    # the entrance portal: three storeys of lit glass in a white frame, a marquee canopy with chase lights
    ef = mf.sub(w / 2.0, 0.0, 0.0)
    for sy in (-1.0, 1.0):                           # white piers and a lintel round a lit glass atrium front
        ef.box("portal_frame", "white_panel", 40.0, sy * 690.0, 0.0, H + 360.0, 80.0, 80.0)
    ef.box("portal_frame", "white_panel", 40.0, 0.0, H + 280.0, H + 360.0, 80.0, 1460.0)
    ef.box("portal_glass", "int_lobby", 20.0, 0.0, 0.0, H + 280.0, 3.0, 1300.0)
    for k in range(6):
        ef.box("portal_mullion", "mullion_light", 24.0, -650.0 + 260.0 * k, 0.0, H + 280.0, 6.0, 6.0)
    for zz in (g1, H):
        ef.box("portal_mullion", "mullion_light", 24.0, 0.0, zz - 4.0, zz + 4.0, 6.0, 1300.0)
    ef.box("marquee", "white_panel", 330.0, 0.0, g1 + 20.0, g1 + 170.0, 500.0, 1700.0)
    ef.box("marquee_face", "sign_glow", 581.0, 0.0, g1 + 40.0, g1 + 150.0, 2.0, 1660.0)
    ef.box("marquee_soffit", "soffit_glow", 330.0, 0.0, g1 + 18.0, g1 + 20.0, 480.0, 1680.0)
    for k in range(40):
        ef.ell("marquee_bulb", "bulb", 584.0, -820.0 + 1640.0 * k / 39.0, g1 + 160.0, 5.0, 5.0, 5.0)
        ef.ell("marquee_bulb", "bulb", 584.0, -820.0 + 1640.0 * k / 39.0, g1 + 30.0, 5.0, 5.0, 5.0)
    ef.text("mall_name", name, 590.0, 0.0, g1 + 95.0, 80.0, (40, 30, 20))
    ef.text("mall_roof_name", name, 90.0, 0.0, H + 220.0, 160.0, (255, 246, 230))
    ef.light("mall_light", 330.0, 0.0, g1 - 60.0, 800.0, 1600.0)
    # roof plant behind the parapet
    mf.box("mall_plant", "roof_metal", -600.0, 800.0, H + 25.0, H + 260.0, 700.0, 500.0)
    mf.box("mall_plant", "roof_metal", -600.0, -900.0, H + 25.0, H + 230.0, 500.0, 400.0)
    forecourt_plaza(b, clear, rng, f, block, mcx + w / 2.0 + RIM + 50.0)
    for sy in (-1.0, 1.0):                           # cafe tables either side of the entrance
        for i in range(2):
            for j in range(2):
                lx, ly = mcx + w / 2.0 + RIM + 450.0 + j * 300.0, sy * (1500.0 + i * 320.0)
                z = spot_ok(clear, f, lx, ly, 110.0, 110.0, 280.0, f"mall cafe table {block}")
                if z is not None:
                    bistro_set(Frame(b, *f.world(lx, ly), z, f.yaw), rng, 0.0, 0.0, 0.0, chairs=rng.choice((2, 3, 4)))
    for ly in (-1700.0, 1700.0):             # cars in the lay-by at the kerb
        z = spot_ok(clear, f, LINE - 120.0, ly, 110.0, 270.0, 160.0, f"mall car {block}")
        if z is not None:
            car(Frame(b, *f.world(LINE - 120.0, ly), z, f.yaw), 0.0, 0.0, 0.0, 90.0,
                rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
    log(f"  mall '{name}' on {block}: two levels, {d / 100:.0f} m front")
    return True


def forecourt_plaza(b, clear, rng, f, block, x0):
    """The plaza from a building's front (local x0) to the block line: paving, a round fountain on the axis, palms in
    lit planters, benches; the side and back bands get paving and a palm row."""
    pave_strip(b, clear, f, x0, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers_light")
    fx = (x0 + LINE) / 2.0
    z = spot_ok(clear, f, fx, 0.0, 420.0, 420.0, 600.0, f"plaza fountain {block}")
    if z is not None:
        pf = Frame(b, *f.world(fx, 0.0), z, f.yaw)
        pf.cyl("pf_basin", "stone_trim", 0.0, 0.0, -10.0, 55.0, 400.0)
        pf.cyl("pf_water", "water", 0.0, 0.0, 40.0, 50.0, 380.0)
        pf.cyl("pf_bowl", "stone_trim", 0.0, 0.0, 40.0, 150.0, 40.0)
        for k in range(12):
            x, y = rel(0.0, 0.0, k * 30.0, 260.0, 0.0)
            pf.cyl("pf_jet", "jet", x, y, 50.0, 50.0 + (360.0 if k % 2 else 240.0), 3.0)
            pf.cyl("pf_uplight", "uplight", x * 1.2, y * 1.2, 48.0, 50.0, 10.0)
        pf.cyl("pf_jet", "jet", 0.0, 0.0, 150.0, 650.0, 6.0)
        pf.light("pf_light", 0.0, 0.0, 120.0, 600.0, 1200.0, (215, 230, 255))
    for ly in (-LINE + 400.0, -2400.0, -1200.0, 1200.0, 2400.0, LINE - 400.0):
        for lx in (x0 + 250.0, LINE - 250.0):
            z = spot_ok(clear, f, lx, ly, 70.0, 70.0, 1200.0, f"plaza palm {block}")
            if z is not None:
                pf = Frame(b, *f.world(lx, ly), z, f.yaw)
                pf.cyl("palm_planter", "planter", 0.0, 0.0, -2.0, 60.0, 90.0)
                pf.cyl("palm_planter_lip", "planter", 0.0, 0.0, 60.0, 70.0, 98.0)
                palm(pf, rng, 0.0, 0.0, 70.0, rng.uniform(900.0, 1150.0))
    grounds(b, clear, rng, f, block, x0)


# ------------------------------------------------------------------ the resort
def resort_tower(f, rng, z0, floors, name):
    """The resort's tower over the podium roof (frame at the roof): a slender slab with half-round ends, a white
    balcony slab and a glass rail on every floor, silver-glass curtain walls lit from inside, a lit glass crown with
    the resort's name. Returns its height above z0."""
    fh = 330.0
    H = floors * fh
    L, D = 3300.0, 2100.0
    fac = facets_round_slab(L, D, n_end=6)
    f.box("rt_body", "white_panel", 0.0, 0.0, z0 - 20.0, z0 + H, D - 80.0, L - D)
    for sy in (-1.0, 1.0):
        f.cyl("rt_body", "white_panel", 0.0, sy * (L - D) / 2.0, z0 - 20.0, z0 + H, D / 2.0 - 40.0)
    glass_skin(f, rng, fac, z0, z0 + H, fh, 0.34, fins=False)
    for (x, y, yaw, w) in fac:                     # balcony ring: a slab and a glass rail on every floor
        ff = f.sub(x, y, yaw)
        for k in range(floors):
            z = z0 + (k + 1) * fh
            ff.box("rt_slab", "white_panel", 30.0, 0.0, z - 22.0, z, 60.0, w - 2.0)
            ff.box("rt_rail", "rail_glass", 48.0, 0.0, z, z + 105.0, 2.5, w - 8.0)
            ff.box("rt_rail_top", "steel", 48.0, 0.0, z + 105.0, z + 110.0, 8.0, w - 8.0)
    crown(f, fac, z0 + H, 620.0, name_facet=0, name=name, label="resort_name")
    f.box("rt_roof", "roof", 0.0, 0.0, z0 + H, z0 + H + 25.0, D - 300.0, L - 300.0)
    for sy in (-1.0, 1.0):
        f.box("rt_roof_plant", "roof_metal", 0.0, sy * 700.0, z0 + H + 25.0, z0 + H + 220.0, 500.0, 600.0)
    return H + 750.0


def pool_deck(f, rng, w, d, tower_x, tower_half):
    """The resort's rooftop pool terrace on the podium roof (frame at the roof top, front toward +x): a raised pool
    with a black basin, still water, a coping ring and uplights, a paved deck, cabanas, loungers, palms in
    planters, a glass rail round the roof edge, and warm lights."""
    x0 = tower_x + tower_half + 200.0
    x1 = w / 2.0 - 150.0
    if x1 - x0 < 900.0:
        return
    cx = (x0 + x1) / 2.0
    f.box("pool_deck", "deck", cx, 0.0, -25.0, 2.0, x1 - x0, d - 300.0)     # 2 cm proud of the roof slab
    pw = min(700.0, x1 - x0 - 560.0)
    pd = min(2000.0, d - 1600.0)
    f.box("pool_basin", "black_marble", cx, 0.0, 0.0, 40.0, pw, pd)
    f.box("pool_water", "water", cx, 0.0, 60.0, 62.0, pw - 40.0, pd - 40.0)
    for sx in (-1.0, 1.0):
        f.box("pool_coping", "stone_trim", cx + sx * (pw / 2.0 + 15.0), 0.0, 40.0, 90.0, 30.0, pd + 60.0)
        f.box("pool_coping", "stone_trim", cx, sx * (pd / 2.0 + 15.0), 40.0, 90.0, pw, 30.0)
    for k in range(6):
        f.cyl("pool_uplight", "uplight", cx - pw / 2.0 + 120.0 + k * (pw - 240.0) / 5.0, 0.0, 42.0, 44.0, 10.0)
    for sx in (-1.0, 1.0):                         # glass rail round the roof edge, the sides full length
        f.box("roof_rail", "rail_glass", 0.0, sx * (d / 2.0 - 170.0), 0.0, 110.0, w - 400.0, 3.0)
        f.box("roof_rail_top", "steel", 0.0, sx * (d / 2.0 - 170.0), 110.0, 115.0, w - 400.0, 8.0)
    for sx in (-1.0, 1.0):                         # and the front and back, between them
        f.box("roof_rail", "rail_glass", sx * (w / 2.0 - 170.0), 0.0, 0.0, 110.0, 3.0, d - 400.0)
        f.box("roof_rail_top", "steel", sx * (w / 2.0 - 170.0), 0.0, 110.0, 115.0, 8.0, d - 400.0)
    for sy in (-1.0, 1.0):                         # cabanas beyond the pool's ends
        cy = sy * (pd / 2.0 + 600.0)
        for sx2, sy2 in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            f.box("cabana_post", "white_panel", cx + sx2 * 140.0, cy + sy2 * 140.0, 0.0, 260.0, 10.0, 10.0)
        f.box("cabana_roof", "umbrella", cx, cy, 260.0, 272.0, 310.0, 310.0)
        f.box("cabana_curtain", "umbrella", cx - 150.0, cy, 20.0, 260.0, 3.0, 300.0)
        f.box("cabana_bed", "white_panel", cx, cy, 0.0, 45.0, 220.0, 200.0)
        f.box("cabana_cushion", "umbrella", cx, cy, 45.0, 60.0, 210.0, 190.0)
    for k in range(4):                             # loungers along the front rail
        ly = -900.0 + k * 600.0
        f.box("lounger", "white_panel", x1 - 140.0, ly, 0.0, 40.0, 190.0, 70.0)
        f.boxc("lounger_back", "white_panel", x1 - 210.0, ly, 60.0, 8.0, 70.0, 60.0, roll=-40.0)
    for (px, py) in ((x0 + 250.0, -d / 2.0 + 600.0), (x0 + 250.0, d / 2.0 - 600.0),
                     (x1 - 350.0, -d / 2.0 + 700.0), (x1 - 350.0, d / 2.0 - 700.0)):
        f.cyl("palm_planter", "planter", px, py, -2.0, 60.0, 80.0)
        f.cyl("palm_planter_lip", "planter", px, py, 60.0, 68.0, 88.0)
        palm(f, rng, px, py, 68.0, rng.uniform(650.0, 820.0), uplight=False)
    f.light("pool_light_a", cx, 0.0, 220.0, 900.0, 1800.0, (215, 230, 255))
    f.light("pool_light_b", cx, -1000.0, 180.0, 500.0, 1200.0)


def build_resort(b, clear, rng, block, name):
    """A casino-free resort on the Strip: an entry court paved to the block line with a round fountain, a drive and a
    lit porte-cochere, a two-level white podium (a lit lobby, a spa, a restaurant and shops), a rooftop pool terrace,
    and a slender tower with balcony rings and a lit crown."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    floors = rng.randint(26, 32)
    pod_h = 1700.0
    pw, pd, pcx = 4200.0, 5600.0, -1100.0
    wx, wy = f.world(pcx, 0.0)
    est = floors * 330.0 + 900.0
    s = find_lot(clear, [(wx, wy)], pw, pd, pod_h + est, fy, f"resort podium and tower on {block}")
    if s is None:
        SKIPPED.append(f"resort on {block}")
        return False
    pf = site_frame(b, s)
    plinth(pf, s)
    claim_site(clear, s)
    lobby = 780.0
    # podium: a lit lobby across the drive face, a spa and a restaurant round the sides, a white upper level
    pf.box("pod_core", "white_panel", -300.0, 0.0, 0.0, lobby, pw - 600.0, pd)
    front = pf.sub(pw / 2.0, 0.0, 0.0)
    for i in range(9):
        u0 = -pd / 2.0 + 120.0 + (pd - 240.0) * i / 9 + 25.0
        u1 = u0 + (pd - 240.0) / 9 - 50.0
        interior = "int_lobby" if 3 <= i <= 5 else ("int_lounge" if i < 3 else "int_cafe")
        shopfront(front, rng, u0, u1, 0.0, lobby - 40.0, interior=interior, frame="mullion_light", recess=40.0,
                  room=560.0, door_at=(u0 + u1) / 2.0 if i in (4, 7) else None)
    for i in range(10):
        front.box("pod_pier", "white_panel", 8.0, -pd / 2.0 + 120.0 + (pd - 240.0) * i / 9, 0.0, lobby, 16.0, 55.0)
    for side, kind in ((1.0, "int_jewel"), (-1.0, "int_cafe")):
        sf = pf.sub(0.0, side * pd / 2.0, side * 90.0)
        for i in range(4):
            u0 = -pw / 2.0 + 150.0 + (pw - 300.0) * i / 4 + 25.0
            u1 = u0 + (pw - 300.0) / 4 - 50.0
            shopfront(sf, rng, u0, u1, 0.0, lobby - 60.0, interior=kind, frame="mullion_light", recess=40.0,
                      room=300.0, lift=0.6)
    pf.box("pod_upper", "white_panel", 0.0, 0.0, lobby, pod_h, pw, pd)
    for ox, oy, sgn, L in ((pw / 2.0, 0.0, 0.0, pd), (-pw / 2.0, 0.0, 180.0, pd),
                           (0.0, pd / 2.0, 90.0, pw), (0.0, -pd / 2.0, -90.0, pw)):
        uf = pf.sub(ox, oy, sgn)
        uf.box("pod_light_line", "glow_strip", 3.0, 0.0, lobby + 30.0, lobby + 50.0, 4.0, L)
        uf.box("pod_light_line", "glow_strip", 3.0, 0.0, pod_h - 60.0, pod_h - 40.0, 4.0, L)
        curtain_wall(uf, rng, -L / 2.0 + 300.0, L / 2.0 - 300.0, lobby + 120.0, pod_h - 120.0, pod_h - lobby - 240.0,
                     300.0, glass="window_dark", lit="window_lit", lit_share=0.4, mull="mullion_light",
                     spandrel="white_panel", depth=0.0)
    front.text("resort_podium_name", name, 14.0, 0.0, lobby + (pod_h - lobby) / 2.0, 150.0, (255, 246, 230))
    pf.box("pod_roof", "roof", 0.0, 0.0, pod_h, pod_h + 25.0, pw - 40.0, pd - 40.0)
    pf.box("pod_parapet", "white_panel", pw / 2.0 - 10.0, 0.0, pod_h + 25.0, pod_h + 140.0, 20.0, pd)
    for sx in (-1.0, 1.0):
        topiary(Frame(b, *pf.world(pw / 2.0, 0.0), s["base"], fy + 90.0), sx * 1700.0, -60.0, 0.0, kind=0, size=1.2)
    tower_x = -500.0
    tower_h = resort_tower(Frame(b, *pf.world(tower_x, 0.0), s["base"] + pod_h + 25.0, fy), rng, 0.0, floors, name)
    pool_deck(Frame(b, pf.ox, pf.oy, s["base"] + pod_h + 25.0, fy), rng, pw, pd, tower_x, 1050.0)
    log(f"  resort '{name}' on {block}: {floors} floors, tower top about {(pod_h + tower_h) / 100:.0f} m, "
        f"ground {s['mn']:.0f}..{s['mx']:.0f}")
    entry_steps(pf, clear, s, 1000.0, 0.0, f"resort entry steps on {block}")
    # the drive between the podium and the entry plaza, and the plaza out to the block line (paved before the
    # porte-cochere and the fountain, so their claims never punch holes in it)
    pave_strip(b, clear, f, 1200.0, 2400.0, -PAVE_LINE, PAVE_LINE, mk="drive", tile=300.0)
    pave_strip(b, clear, f, 2400.0, PAVE_LINE, -PAVE_LINE, PAVE_LINE, mk="pavers_light")
    pc = Frame(b, *pf.world(pw / 2.0, 0.0), s["base"], fy + 90.0)
    if porte_cochere_clear(clear, pc, s["base"], RIM, 1450.0, 2600.0, 700.0, block):
        gz = clear.ground(*pc.world(0.0, -1425.0))
        canopy(pc, 0.0, 0.0, 620.0, 1450.0, 2600.0, posts=True, edge="mullion_light",
               post_z0=(gz - s["base"]) if gz is not None else -40.0)
        pc.box("pc_fascia_glow", "crown_glow", 0.0, -1452.0, 640.0, 650.0, 2600.0, 3.0)
        pc.light("porte_light", 0.0, -800.0, 560.0, 900.0, 1800.0)
        pc.text("porte_name", name, 0.0, -1456.0, 685.0, 70.0, (255, 246, 230), yaw=-90.0)
    # the entry plaza to the block line: a round fountain on the axis, palms in planters, benches, the pylon
    z = spot_ok(clear, f, 3300.0, 0.0, 460.0, 460.0, 700.0, f"resort fountain {block}")
    if z is not None:
        ff = Frame(b, *f.world(3300.0, 0.0), z, fy)
        ff.cyl("rf_basin", "stone_trim", 0.0, 0.0, -10.0, 55.0, 440.0)
        ff.cyl("rf_water", "water", 0.0, 0.0, 40.0, 50.0, 420.0)
        ff.cyl("rf_bowl", "stone_trim", 0.0, 0.0, 40.0, 160.0, 45.0)
        for k in range(14):
            x, y = rel(0.0, 0.0, k * 360.0 / 14.0, 290.0, 0.0)
            ff.cyl("rf_jet", "jet", x, y, 50.0, 50.0 + (380.0 if k % 2 else 260.0), 3.2)
            ff.cyl("rf_uplight", "uplight", x * 1.15, y * 1.15, 48.0, 50.0, 11.0)
        ff.cyl("rf_jet", "jet", 0.0, 0.0, 160.0, 720.0, 6.0)
        ff.light("rf_light", 0.0, 0.0, 140.0, 650.0, 1300.0, (215, 230, 255))
    marquee_pylon(b, clear, f, LINE - 350.0, -1700.0, name, block)
    for ly in (-LINE + 500.0, -2600.0, -1600.0, 1600.0, 2600.0, LINE - 500.0):
        for lx in (2600.0, LINE - 250.0):
            z = spot_ok(clear, f, lx, ly, 70.0, 70.0, 1200.0, f"plaza palm {block}")
            if z is not None:
                pf2 = Frame(b, *f.world(lx, ly), z, fy)
                pf2.cyl("palm_planter", "planter", 0.0, 0.0, -2.0, 60.0, 90.0)
                pf2.cyl("palm_planter_lip", "planter", 0.0, 0.0, 60.0, 70.0, 98.0)
                palm(pf2, rng, 0.0, 0.0, 70.0, rng.uniform(900.0, 1150.0))
    for ly in (-900.0, 900.0):
        z = spot_ok(clear, f, 2700.0, ly, 40.0, 100.0, 100.0, f"plaza bench {block}")
        if z is not None:
            bench(Frame(b, *f.world(2700.0, ly), z, fy + 180.0), 0.0, 0.0, 0.0, 0.0)   # faces the fountain
    for k, ly in enumerate((-700.0, 0.0, 700.0)):  # cars in the drive under the porte-cochere
        z = spot_ok(clear, f, 1750.0, ly, 110.0, 260.0, 160.0, f"drive car {block}")
        if z is not None:
            car(Frame(b, *f.world(1750.0, ly), z, fy), 0.0, 0.0, 0.0, 90.0 if k % 2 else -90.0,
                rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
    grounds(b, clear, rng, f, block, 1200.0)
    return True


# ------------------------------------------------------------------ empty blocks, run
def block_is_empty(clear, block):
    """(True, "") when no building stands in the block: the block square is clear from just above its lowest ground
    to 25 m up. The square is sampled out to the block line, where any building has to leave the sidewalk (EDGE_KEEP),
    so a building covering the middle can never pass for empty ground. Paving, lawns and street furniture along the
    block line are surfaces. (False, what is in the way) otherwise; never a guess.
    Fix 120: job 34's sidewalk railing posts stand ~15 cm outside the block line, inside the old 50 cm
    clearance margin, so railed blocks read as occupied. The test runs with no margin past the block line and
    ignores oroadx_ pieces outright, so only buildings make a block occupied."""
    x0, x1, y0, y1 = OP.block(block)
    zs = []
    for fx in (0.0, 0.5, 1.0):
        for fy in (0.0, 0.5, 1.0):
            z = clear.ground(x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy)
            if z is None:
                return False, "no ground in the block"
            zs.append(z)
    lo = min(zs)
    # from just above the ground (so even a low pool coping or a bare plinth counts) to 25 m up
    z0, z1 = lo + 10.0, lo + 2500.0
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
    for name, r in CC.PROTECTED.items():
        if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
            return False, f"protected: {name}"
    if not clear.allow_water:
        for w in CC.WATER:
            if q[0] < w[1] and w[0] < q[1] and q[2] < w[3] and w[2] < q[3]:
                return False, "protected: bay water"
    for i in clear._hits(q, 0.0):
        who = clear.boxes[i][1]
        if who.startswith("oroadx_"):
            continue
        return False, who
    return True, ""


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)} (kept for jobs 64 and 65: {', '.join(DP.STRIP_ARENA_BLOCKS)}, "
        f"{DP.STRIP_THEATER_BLOCK}); boulevard y {BLVD_Y[0]:.0f}..{BLVD_Y[1]:.0f}")
    clear = CC.Clearance(own_prefix=P, log=log)
    empties = []
    for bl in blocks:
        empty, why = block_is_empty(clear, bl)
        log(f"{bl}: {'empty, fill it' if empty else 'has something in it (' + why + '), leave it'}")
        if empty:
            empties.append(bl)
    front = sorted((bl for bl in empties if on_boulevard(bl)), key=OP.seed)
    back = sorted((bl for bl in empties if not on_boulevard(bl)), key=OP.seed)
    order = front + back
    log(f"skipped lots to fill: {', '.join(order) or 'none'}")
    if not order:
        log("nothing to fill: every block of the Strip already has a building")
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed(k + "-names")).shuffle(names[k])
    batch = Batch()
    resort_left = True
    name_i = {"resort": 0, "hotel_fountain": 0, "marquee_mall": 0}
    for block in order:
        rng = random.Random(OP.seed(block + "-infill"))
        local = Batch()
        if resort_left:
            use = "resort"
        elif name_i["hotel_fountain"] <= name_i["marquee_mall"]:
            use = "hotel_fountain"
        else:
            use = "marquee_mall"
        try:
            if use == "resort":
                name = names["resort"][name_i[use] % len(names["resort"])]
                ok = build_resort(local, clear, rng, block, name)
            elif use == "hotel_fountain":
                name = names["hotel"][name_i[use] % len(names["hotel"])]
                ok = build_hotel(local, clear, rng, block, name, ("arc", "steps")[name_i[use] % 2])
            else:
                name = names["mall"][name_i[use] % len(names["mall"])]
                ok = build_mall(local, clear, rng, block, name)
            name_i[use] += 1
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(use)
            if use == "resort":
                resort_left = False
            log(f"{use} on {block}: built")
        else:
            SKIPPED.append(f"{use} {block}")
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
