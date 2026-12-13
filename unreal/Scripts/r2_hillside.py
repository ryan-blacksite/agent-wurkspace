"""r2_hillside: Hillside, the ring 2 northwest district (job 117 of the office swarm).

SWARM.md job table, row 117, word for word:
"Hillside: terraced villas up the hills, a lookout lounge, a hill hotel, vineyard terraces"

SWARM.md, "Ring 2: new districts (112-118)", word for word (the parts that bind this job):
"The city's second ring, laid out in `outskirts_plan.py` (`COLS_RING2`, `ROWS_RING2`, `RING2_AVENUES`,
`RING2_CROSS_STREETS`, `DISTRICTS_RING2`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`."
"**113-118 districts:** build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `out_north.py` builds Uptown (read it first; same quality bar)."

SWARM.md, job 117 theme, word for word:
"- **117 Hillside (`hillside`):** villas stepping up the hills on retaining walls (white, glass, flat roofs,
pools on their terraces), a lookout lounge on the highest buildable lot, a hill hotel, vineyard terraces in
rows on the slopes. This is the one district where steeper lots are the point: terrace them with walls rather
than skipping, up to 2x `SLOPE_BUILD`."

What it builds (label prefix hilx_, folder City/Ring2/Hillside; engine shapes and existing materials only,
no new assets). The blocks are district_plan.theme_blocks("hillside") (E-I x N6-N7, ten blocks). Each block
gets one use from district_plan.THEMES["hillside"], assigned deterministically with outskirts_plan.seed():
  villa_terrace (5 blocks): two white terraced villas per block, each stepping down the slope on
      stone retaining walls: an upper living level (white render, full-height glass front with dark mullions,
      flat roof slab with dark fascia), a middle terrace with an infinity pool (pale coping, water below
      the coping top) and a pergola, a lower planted garden terrace, stone steps between levels, glass rails,
      warm lit windows and an invented villa name sign. Nothing floats: every terrace is a stone plinth from
      under the lowest ground beneath it.
  lookout_lounge (1 block, the highest-ground block): a round glass lookout lounge on a stone terrace disc:
      glass drum with dark posts and mullions, flat round roof with overhang, a bar counter with a glowing
      back shelf, table-and-stool groups, perimeter glass rail, festoon string lights on dark posts, olive
      trees in stone planters and a lit name sign. Faces the bay (+x).
  hill_hotel (1 block): a stepped 4-storey hill hotel in three wings following the contour: white render
      with glass bands and lit windows, ground-floor lobby glass with canopy, a forecourt terrace with pool,
      pergola and sign one step down, rooftop bar terrace with pergola and glass rail, cypress pairs.
  vineyard_terrace (2 blocks): contour terraces held by stone retaining walls with cap courses: rows of vine
      trellises (dark posts, wire lines, leaf-cluster rows with colour variation), a glass tasting pavilion
      on its own podium with counter and sign, low lamp posts on every other row.
  park (1 block): a terraced garden: lawns edged with clipped hedges, granite paths, a round stone fountain
      (basin, jet cone, water sheet), stone benches, viewpoint terrace with glass rail, olives and cypress.
Invented names only, no real brands. Whites, pale stone, glass, dark metal, warm light; green planting; no
browns on facades (bark trunks and soil beds only).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hilx_, and nothing else. It
  never moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after. A spot
  with no ground (or only water) is skipped and logged. Ground variation up to 2x OP.SLOPE_BUILD (1200 cm)
  is terraced with retaining walls; anything steeper is skipped and logged.
- Buildings stay EDGE_KEEP (15 m) inside the block line so ring 2 streets and lamps stay clear.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).
- No people, no real brands.

Fix job 134 (Dec 13, review findings): the vineyard sign's text arguments now match Frame.text's order
(size, rgb, yaw) instead of passing 70.0 as the colour and the colour tuple as the yaw (which raised on every
run and lost both vineyard blocks); the villa glazing is built on a sub-frame at y 1000 with the band's bottom
at z 0, so it covers the living level's front (z 0-640) instead of floating at z 1000; the lookout drum glass
(and the perimeter glass rail, the same tangent defect) is turned to the tangent 90 + a instead of 90 - a.
Also from the bug pass: the lookout planters' second soil slab sat at the same top as planter_box's own, so
one of the two coplanar faces is gone (no flicker).

Fix job 153 (Dec 13, second fix on this script): on flat or gentle lots the lower villa terrace was forced
220 cm under the middle one, so its platform box inverted and was dropped, leaving the garden level buried
with nothing under it. Each villa terrace top is now set from the ground under that terrace (local max +
Z_STEP), never above the base and never above the terrace above it. The hill hotel's forecourt overlapped
the upper wing's platform (dy 1850 inside the wing's 600..2000 rim); it now sits clear of it at dy 2400
(its rim tucks 100 cm under the wing rim for a clean step, no gap), with its own height from the ground
under it and its own clearance check and claim, and the forecourt steps now span the real grade change.

Fix job 158 (Dec 13, third fix on this script): the hill hotel forecourt is skipped when any ground sample
under it is None (it used to be built at a guessed height over nothing), and when the ground under it rises
above its deck (it used to be clamped to -10 cm and buried under the terrain). Its deck height still comes
from the highest ground under it + Z_STEP, a step below the wing terrace.

Photoreal pass (job 174, pass_r2_hillside, Dec 13): edits this script in place (same prefix hilx_, same
folder). Nothing is moved except two signs, both logged at run time: the tasting-pavilion letters floated
26 cm off the east glass at a skewed yaw (now 8 cm proud of that glass, facing +x, sized to fit the posts)
and the hotel forecourt sign faced away from the lobby approach (now faces it, yaw 270). No brown material
is loaded any more: bench_wood now resolves to brushed steel and light metal, deck to path granite and stone
(pergola beams/rails use black_metal and the lookout floor uses granite directly), and the unused bronze key
is gone. Detail is added on top of every building where it stands: a stone canopy with a lit cove over each
villa's glass front, a lit ceiling disc and radial roof ribs on the lookout drum, dark fins between the hotel
window columns, a lit pelmet on the hotel lobby glass, a full guard rail round the hotel rooftop bar, glass
mullions and a lit ceiling in the tasting pavilion, and a coping-stone ring on the park fountain. The hotel
inter-wing retaining walls now sit centred in their 200 cm platform gaps (they left a 170 cm open trench) and
the villa inter-terrace walls close their slots. No people, and no new shadow-casting lights (emissive meshes
only; the existing point lights are unchanged).

Fix job 179 (fix_pass_r2_hillside, Dec 13, review finding): the lookout's lit ceiling (z 390-395, r 1590) sat
inside the solid lookout_head disc (z 374-396, r 1630), so it was never seen. It is now dropped just under the
head's underside (z 368-373, r 1590, 1 cm clear of the head at 374), still inside the glass drum and the post
ring, so it reads as a lit ceiling from the lounge floor. Nothing else moved.

Run in the live editor (PC session only, after job 112 ring2_roads):
    py "Scripts/r2_hillside.py"
Log: r2_hillside.txt next to this script.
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

P = "hilx_"
FOLDER = "City/Ring2/Hillside"
THEME = "hillside"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). All paths below were checked against unreal/Content on this branch.
MATS = {
    "render": ["/Game/City/RealBuildings/M_RBT_Render", "/Game/City/Plazas/M_PLZ_White"],
    "white": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone", "/Game/City/RealBuildings/M_RBT_Limestone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Rooftops/M_Roof_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "shop_glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "window_lit": ["/Game/City/Storefronts/M_SF_Panel_upper", "/Game/City/RealBuildings/M_RBT_PavilionGlow"],
    "window_dim": ["/Game/City/Storefronts/M_SF_DimCurtain", "/Game/City/Storefronts/M_SF_DimBlinds"],
    "black": ["/Game/City/Storefronts/M_SF_Black", "/Game/City/Rooftops/M_Roof_Black"],
    "black_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Storefronts/M_SF_Black"],
    "deck": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "roof": ["/Game/City/Storefronts/M_SF_Roof", "/Game/City/Rooftops/M_Roof_Grey"],
    "lawn": ["/Game/City/RealBuildings/M_RBT_Lawn", "/Game/City/Plazas/M_PLZ_Soil"],
    "soil": ["/Game/City/Plazas/M_PLZ_Soil", "/Game/City/Plazas/M_PLZ_Concrete"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf", "/Game/City/Plazas/M_PLZ_Shrub"],
    "leaf_b": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "vine": ["/Game/City/StreetLife/M_Lifex_LeafB", "/Game/City/StreetLife/M_Lifex_Leaf"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark", "/Game/City/StreetLife/M_Lifex_WoodDark"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone", "/Game/City/Plazas/M_PLZ_Stone"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/City/Rooftops/M_Roof_Glass"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm", "/Game/City/StreetLife/M_Lifex_LampGlow"],
    "bench_wood": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "sign_glow": ["/Game/City/RealBuildings/M_RBT_PavilionGlow", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "wire": ["/Game/City/StreetLife/M_Lifex_Wire", "/Game/City/Storefronts/M_SF_BlackMetal"],
}

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
HILL_SLOPE = 1200.0    # 2x OP.SLOPE_BUILD: terraced with walls rather than skipped (job 117's rule)

VILLA_NAMES = ["Casa Miralto", "Villa Serena", "Casa Belvedere", "Villa Lumen", "Casa Terralta",
               "Villa Olivar", "Casa Cielo", "Villa Prado", "Casa Lumbra", "Villa Verde Alto",
               "Casa Solana", "Villa Cresta"]
HOTEL_NAMES = ["Monte Alto House"]
LOUNGE_NAMES = ["The Highline"]
PAVILION_NAMES = ["Alto Vines Tasting Room"]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything
    is destroyed (RULES checklist item 8)."""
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


NO_SHADOW = ("glow", "lit", "water", "bulb", "sign")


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


def find_lot(clear, spots, w, d, h, yaw, what, slope=HILL_SLOPE):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that
    varies by no more than slope (2x SLOPE_BUILD on the hills: terraced, not skipped) and nothing is in the
    way up to h above the base. None (logged) if none."""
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


def terrace_platform(f, s, top, mk="limestone", cap="plinth_cap"):
    """One terrace platform: a stone slab from under the lowest ground up to top (an absolute z offset from the
    site base, negative down-slope), with a proud cap course. Returns nothing; walls go on the caller."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("terrace", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], top - 6.0, w, d)
    f.box("terrace_cap", cap, 0.0, 0.0, top - 6.0, top + 0.5, w + 8.0, d + 8.0)


def retaining_wall(f, lx, length, z_bot, z_top, yaw=0.0, th=60.0):
    """A stone retaining wall face along local x at local y = lx, centred on the wall line: the caller passes
    the wall line via a sub-frame. Built proud with a cap course. th covers wide platform gaps (hotel wings)."""
    if z_top - z_bot < 20.0:
        return
    f.box("retaining", "plinth", 0.0, lx, z_bot, z_top - 8.0, length, th, yaw=yaw)
    f.box("retaining_cap", "plinth_cap", 0.0, lx, z_top - 8.0, z_top, length + 12.0, th + 16.0, yaw=yaw)


def steps_between(f, clear, lx, width, y0, y1, z0, z1, what="steps"):
    """Straight stone steps from (lx, y0, z0) to (lx, y1, z1) in the frame. Treads 34 cm, risers up to 17 cm."""
    run = abs(y1 - y0)
    drop = abs(z1 - z0)
    if drop < 25.0 or run < 34.0:
        return 0
    n = max(2, int(math.ceil(drop / 17.0)))
    n = min(n, int(run / 34.0) + 1)
    if n < 2:
        return 0
    for k in range(n):
        t = (k + 0.5) / n
        ly = y0 + (y1 - y0) * t
        zt = z0 + (z1 - z0) * t
        f.box("step", "plinth_cap", lx, ly, zt - 14.0, zt, width, run / n + 2.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "plinth", lx + sx * (width / 2.0 + 20.0), (y0 + y1) / 2.0,
              min(z0, z1) - 40.0, max(z0, z1) + 8.0, 40.0, run + 40.0)
    bump("step flights")
    return n


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=False):
    """A garden tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0)
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        sc = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, sc, sc * rng.uniform(0.85, 1.1), sc * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "black_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def cypress(f, lx, ly, z0, h):
    """A columnar cypress: a tight dark-green cone stack on a short trunk."""
    f.cyl("cypress_trunk", "bark", lx, ly, z0 - 10.0, z0 + h * 0.12, 9.0)
    f.cone("cypress_crown", "leaf", lx, ly, z0 + h * 0.05, z0 + h, h * 0.16)
    f.cone("cypress_crown", "vine", lx, ly, z0 + h * 0.35, z0 + h * 1.02, h * 0.11)
    bump("cypress")


def olive(f, rng, lx, ly, z0, h=420.0):
    """A small olive: short gnarled trunk, wide silvery crown."""
    f.cyl("olive_trunk", "bark", lx, ly, z0 - 10.0, z0 + h * 0.4, 16.0)
    for _ in range(7):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 120.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(70.0, 120.0)
        f.ell("olive_crown", "leaf_b", lx + dx, ly + dy, z0 + h * rng.uniform(0.55, 0.8), sc, sc * 0.9, sc * 0.6, yaw=a)
    bump("olives")


def hedge(f, lx, ly, z0, length, yaw=0.0, h=70.0, depth=60.0):
    f.box("hedge", "shrub", lx, ly, z0, z0 + h, length, depth, yaw=yaw)
    f.box("hedge_top", "leaf", lx, ly, z0 + h, z0 + h + 12.0, length - 6.0, depth - 6.0, yaw=yaw)
    bump("hedges")


def planter_box(f, lx, ly, z0, length, width=70.0, h=55.0):
    f.box("planter", "planter", lx, ly, z0, z0 + h, length, width)
    f.box("planter_soil", "soil", lx, ly, z0 + h - 14.0, z0 + h - 2.0, length - 12.0, width - 12.0)
    bump("planters")


def bench(f, lx, ly, z0, yaw):
    g = f.sub(lx, ly, yaw)
    g.box("bench_seat", "bench_wood", 0.0, 0.0, z0 + 44.0, z0 + 52.0, 180.0, 55.0)
    g.box("bench_back", "bench_wood", 0.0, -30.0, z0 + 52.0, z0 + 100.0, 180.0, 10.0)
    for sx in (-70.0, 70.0):
        g.box("bench_leg", "black_metal", sx, 0.0, z0, z0 + 44.0, 10.0, 50.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_pole", "black_metal", lx, ly, z0, z0 + h, 7.0)
    f.box("lamp_base", "black_metal", lx, ly, z0, z0 + 30.0, 40.0, 40.0)
    f.box("lamp_head", "black_metal", lx, ly, z0 + h, z0 + h + 18.0, 60.0, 30.0)
    f.box("lamp_lens", "bulb", lx, ly, z0 + h - 2.0, z0 + h + 2.0, 48.0, 22.0)
    f.light("lamp_light", lx, ly, z0 + h - 10.0, 60.0, 1400.0)
    bump("lamps")


def string_posts(f, rng, lx0, lx1, ly, z0, h=320.0, bulbs=7):
    """Two dark posts with a sagging wire of warm bulbs between them (local x from lx0 to lx1 at ly)."""
    for lx in (lx0, lx1):
        f.cyl("festoon_pole", "black_metal", lx, ly, z0, z0 + h, 5.0)
    for k in range(bulbs):
        t = (k + 1.0) / (bulbs + 1.0)
        sag = math.sin(t * math.pi) * -45.0
        f.ell("festoon_bulb", "bulb", lx0 + (lx1 - lx0) * t, ly, z0 + h - 12.0 + sag, 7.0, 7.0, 9.0)
    f.rod("festoon_wire", "wire", (lx0 + lx1) / 2.0, ly, z0 + h - 20.0, abs(lx1 - lx0), 1.6, pitch=90.0)
    bump("festoon runs")


def glass_rail(f, lx, ly, length, z0, h=110.0, yaw=0.0):
    """A frameless-look glass balustrade: glass panels, dark posts every 1.5 m, a slim top rail."""
    g = f.sub(lx, ly, yaw)
    g.box("rail_glass", "glass", 0.0, 0.0, z0, z0 + h, length, 4.0)
    n = max(2, int(length / 150.0) + 1)
    for k in range(n):
        px = -length / 2.0 + k * (length / (n - 1.0))
        g.box("rail_post", "black_metal", px, 0.0, z0, z0 + h, 6.0, 8.0)
    g.box("rail_top", "black_metal", 0.0, 0.0, z0 + h, z0 + h + 7.0, length + 4.0, 12.0)
    bump("rails")


def pergola(f, lx, ly, z0, w, d, h=260.0, yaw=0.0):
    # pergola: dark-metal frame (no browns on the hillside: beams match the posts)
    g = f.sub(lx, ly, yaw)
    for sx in (-w / 2.0 + 15.0, w / 2.0 - 15.0):
        for sy in (-d / 2.0 + 15.0, d / 2.0 - 15.0):
            g.box("pergola_post", "black_metal", sx, sy, z0, z0 + h, 14.0, 14.0)
    for k in range(max(2, int(w / 120.0) + 1)):
        px = -w / 2.0 + k * (w / max(1, int(w / 120.0)))
        g.box("pergola_beam", "black_metal", px, 0.0, z0 + h, z0 + h + 16.0, 12.0, d)
    g.box("pergola_rail", "black_metal", 0.0, -d / 2.0 + 8.0, z0 + h, z0 + h + 16.0, w, 12.0)
    g.box("pergola_rail", "black_metal", 0.0, d / 2.0 - 8.0, z0 + h, z0 + h + 16.0, w, 12.0)
    bump("pergolas")


def pool(f, lx, ly, deck, w, d, yaw=0.0):
    """A raised infinity-edge-look pool on a terrace whose surface is deck: stone shell rising 8 cm above the
    deck, water 1 cm below the pale coping top, coping ring hiding the water edge."""
    g = f.sub(lx, ly, yaw)
    g.box("pool_shell", "concrete", 0.0, 0.0, deck - 130.0, deck + 8.0, w, d)
    g.box("pool_water", "water", 0.0, 0.0, deck + 9.0, deck + 13.0, w - 70.0, d - 70.0)
    g.box("pool_coping_n", "limestone", 0.0, d / 2.0 - 20.0, deck + 8.0, deck + 14.0, w, 44.0)
    g.box("pool_coping_s", "limestone", 0.0, -d / 2.0 + 20.0, deck + 8.0, deck + 14.0, w, 44.0)
    g.box("pool_coping_e", "limestone", w / 2.0 - 20.0, 0.0, deck + 8.0, deck + 14.0, 44.0, d - 88.0)
    g.box("pool_coping_w", "limestone", -w / 2.0 + 20.0, 0.0, deck + 8.0, deck + 14.0, 44.0, d - 88.0)
    bump("pools")


def curtain_band(f, rng, lx, z0, width, h, lit_share=0.45, bay=150.0):
    """A glass band with dark mullions and a mix of lit and dim panes, on the +x face at local x = lx.
    Panes sit 0.5 cm proud of the glass so no two faces are coplanar."""
    f.box("wall_glass", "glass", lx, 0.0, z0, z0 + h, 8.0, width)
    n = max(2, int(width / bay))
    for k in range(n + 1):
        ly = -width / 2.0 + k * (width / n)
        f.box("wall_mullion", "black_metal", lx, ly, z0, z0 + h, 14.0, 12.0)
    f.box("wall_head", "black_metal", lx, 0.0, z0 + h - 10.0, z0 + h, 16.0, width + 8.0)
    f.box("wall_sill", "black_metal", lx, 0.0, z0, z0 + 10.0, 16.0, width + 8.0)
    for k in range(n):
        ly = -width / 2.0 + (k + 0.5) * (width / n)
        mk = "window_lit" if rng.random() < lit_share else "window_dim"
        f.box("wall_pane", mk, lx + 5.5, ly, z0 + 14.0, z0 + h - 14.0, 2.0, width / n - 20.0)


def sign_board(f, name, lx, ly, zc, yaw, zb, size=90.0):
    """A freestanding lit name sign: dark back plate on two posts, text 8 cm proud of the plate so it reads."""
    width = len(name) * size * 0.62 + 60.0
    for sy in (-1.0, 1.0):
        f.box("sign_post", "black_metal", lx, ly + sy * (width / 2.0 - 40.0), zb, zc - size * 0.42, 12.0, 12.0)
    f.box("sign_back", "black_metal", lx, ly, zc - size * 0.42, zc + size * 0.42, 10.0, width, yaw=yaw)
    if yaw == 0.0:
        tx, ty = lx + 8.0, ly
    else:
        tx, ty = rel(lx, ly, yaw, 8.0, 0.0)
    x, y = f.world(tx, ty)
    slug = name.lower().replace(" ", "_")
    f.b.text(f"sign_{slug}", name, x, y, f.oz + zc, f.yaw + yaw, size, (255, 214, 150))
    bump("sign boards")


def vine_row(f, rng, lx, ly, z0, length, yaw=0.0):
    """One vine trellis row along local x: dark posts, two wire lines, leaf clusters with colour variation."""
    g = f.sub(lx, ly, yaw)
    n = max(2, int(length / 300.0) + 1)
    for k in range(n):
        px = -length / 2.0 + k * (length / (n - 1.0))
        g.box("vine_post", "black_metal", px, 0.0, z0, z0 + 190.0, 10.0, 10.0)
    g.rod("vine_wire", "wire", 0.0, 0.0, z0 + 150.0, length, 1.6, pitch=90.0)
    g.rod("vine_wire", "wire", 0.0, 0.0, z0 + 185.0, length, 1.6, pitch=90.0)
    m = int(length / 90.0)
    for k in range(m):
        px = -length / 2.0 + (k + 0.5) * (length / m)
        mk = "vine" if rng.random() < 0.7 else "leaf_b"
        g.ell("vine_leaf", mk, px + rng.uniform(-20.0, 20.0), rng.uniform(-35.0, 35.0),
              z0 + rng.uniform(90.0, 190.0), rng.uniform(35.0, 60.0), rng.uniform(30.0, 50.0),
              rng.uniform(35.0, 55.0))
    bump("vine rows")


# ------------------------------------------------------------------ villa
def build_villa(b, clear, rng, cx, cy, yaw, name, w=1700.0, h=700.0):
    """One terraced villa: living level up-slope, pool terrace mid-slope, garden terrace down-slope.
    Footprint 1700 x 2750 so two fit side by side on a block, each facing the bay (+x)."""
    spots = [(cx, cy)]
    s = find_lot(clear, spots, w, 2800.0, h + 340.0, yaw, f"villa {name}")
    if s is None:
        return False
    claim_site(clear, s)
    f = site_frame(b, s)
    # Fix job 153: each terrace top is set from the ground under that terrace (local max + Z_STEP),
    # never above the base and never above the terrace above it. The old code forced the lower terrace
    # 220 cm under the middle one, so on flat or gentle lots its platform box inverted (top below bottom)
    # and was dropped, leaving the garden buried. The upper terrace stays at the base (the living level
    # stands on it), so only the middle and lower tops come from their own ground.
    bot = s["mn"] - PLINTH_BELOW - s["base"]
    tops = [0.0]
    for dy, dd in ((50.0, 900.0), (-900.0, 900.0)):
        wx, wy = rel(s["cx"], s["cy"], s["yaw"], 0.0, dy)
        gs = sample_ground(clear, wx, wy, w, dd, s["yaw"], n=3)
        top = ((gs[1] + Z_STEP) - s["base"]) if gs is not None else tops[-1]
        tops.append(max(min(top, tops[-1]), bot + 80.0))
    t1, t2 = tops[1], tops[2]
    # full platform plinths under each terrace so nothing floats
    for top, dy, dd in ((0.0, 1000.0, 800.0), (t1, 50.0, 900.0), (t2, -900.0, 900.0)):
        g = f.sub(0.0, dy)
        terrace_platform(g, {"w": w, "d": dd, "mn": s["mn"], "mx": s["mx"], "base": s["base"]}, top)
    # retaining faces between terraces, thick enough to close the platform gaps (no open slots)
    for ly, zt, zb in ((550.0, 0.0, t1), (-425.0, t1, t2)):
        g = f.sub(0.0, ly)
        retaining_wall(g, 0.0, w + 2 * RIM, zb - 6.0, zt, th=140.0)
    # living level: white body, glass front (+x), side fins, flat roof with fascia
    f.box("villa_body", "render", 0.0, 1000.0, 0.0, h - 60.0, w - 400.0, 800.0)
    f.box("villa_plinth_face", "limestone", 0.0, 1000.0, -50.0, 0.5, w - 360.0, 840.0)
    # the glass front is on the living level's +x face (y 1000), from the terrace up to the roof slab (z 0-640):
    # the frame must be moved to y 1000, and curtain_band's fourth argument is the band's bottom height, not a side
    curtain_band(f.sub(0.0, 1000.0), rng, (w - 400.0) / 2.0, 0.0, 800.0, h - 60.0)
    for sy in (-1.0, 1.0):                       # stone side fins, backs touching the body face
        f.box("villa_fin", "limestone", (w - 400.0) / 2.0 + 30.0, 1000.0 + sy * 430.0, 0.0, h - 60.0, 60.0,
              60.0)
        f.box("villa_fin", "limestone", -(w - 400.0) / 2.0 + 30.0, 1000.0 + sy * 430.0, 0.0, h - 60.0,
              60.0, 60.0)
    f.box("villa_roof", "roof", 0.0, 1000.0, h - 60.0, h - 20.0, w - 200.0, 1000.0)
    f.box("villa_fascia", "black_metal", 0.0, 1000.0, h - 90.0, h - 60.0, w - 180.0, 1020.0)
    # photoreal: a stone canopy over the glass front with a lit cove under it (facade depth, dusk read)
    face = (w - 400.0) / 2.0
    f.box("villa_canopy", "limestone", face + 60.0, 1000.0, h - 130.0, h - 114.0, 150.0, 900.0)
    f.box("villa_cove", "sign_glow", face + 62.0, 1000.0, h - 134.0, h - 130.0, 140.0, 880.0)
    # side windows, proud of the body faces so nothing is coplanar
    for k in range(5):
        ly = 1000.0 - 320.0 + k * 160.0
        f.box("villa_side_win", "window_dim", 0.0, ly, 120.0, h - 180.0, w - 380.0, 100.0)
    # middle terrace: pool + pergola + outdoor seating, all seated on the cap (surface t1 + 0.5)
    pool(f, -100.0, 50.0, t1 + 0.5, 800.0, 600.0)
    glass_rail(f, w / 2.0 + 100.0, 50.0, 900.0, t1, yaw=90.0)
    pergola(f, 550.0, 50.0, t1, 560.0, 500.0)
    f.box("daybed", "bench_wood", 550.0 - 120.0, 50.0, t1, t1 + 60.0, 200.0, 110.0)
    f.box("daybed", "bench_wood", 550.0 + 130.0, 50.0, t1, t1 + 60.0, 200.0, 110.0)
    # lower terrace: lawn, hedges, an olive, lamps (surface t2 + 0.5; lawn top t2 + 8)
    g = f.sub(0.0, -900.0)
    g.box("garden_lawn", "lawn", 0.0, 0.0, t2 + 0.5, t2 + 8.0, 1100.0, 700.0)
    hedge(f, 0.0, -900.0 - 330.0, t2 + 8.0, 1100.0)
    hedge(f, 0.0, -900.0 + 330.0, t2 + 8.0, 1100.0)
    olive(f, rng, -w / 2.0 + 300.0, -900.0, t2 + 8.0)
    lamp_post(f, w / 2.0 - 250.0, -900.0 + 250.0, t2)
    lamp_post(f, -w / 2.0 + 250.0, -900.0 - 250.0, t2)
    # steps linking the three levels, down the west side clear of the pool and daybeds
    steps_between(f, clear, -750.0, 200.0, 750.0, 50.0, 0.0, t1, what=f"villa {name} upper steps")
    steps_between(f, clear, -750.0, 200.0, -350.0, -1050.0, t1, t2, what=f"villa {name} lower steps")
    # warm interior light + name sign on the living terrace, in front of the glass
    slug = name.lower().replace(" ", "_")
    f.light(f"villa_glow_{slug}", 0.0, 1000.0, 320.0, 120.0, 2200.0)
    sign_board(f, name, 720.0, 1150.0, 240.0, yaw=0.0, zb=0.0, size=60.0)
    bump("villas")
    return True


def build_villa_block(b, clear, rng, block, names, seq):
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    made = 0
    # two villas side by side across the block, each facing the bay (+x) with a little seeded turn
    for fx in (0.28, 0.72):
        cx, cy = ix0 + (ix1 - ix0) * fx, (iy0 + iy1) / 2.0
        yaw = rng.uniform(-8.0, 8.0)
        name = names.pop() if names else f"Casa Loma {block}-{seq[0]}"
        seq[0] += 1
        if build_villa(b, clear, rng, cx, cy, yaw, name):
            made += 1
    if made == 0:
        log(f"skip block {block} (villa_terrace): no villa sited")
        return False
    # block planting between villas: cypress pairs and a shared bench terrace
    for k in range(4):
        cx = ix0 + (ix1 - ix0) * (0.5 + 0.35 * (1 if k % 2 else -1) * 0.3)
        cy = iy0 + (iy1 - iy0) * (0.15 + 0.23 * k)
        gz = clear.ground(cx, cy)
        if gz is None:
            continue
        if clear.is_clear(cx - 120.0, cx + 120.0, cy - 120.0, cy + 120.0, gz - 30.0, gz + 900.0,
                           what=f"{block} cypress {k}"):
            f2 = Frame(b, cx, cy, gz + 20.0)
            cypress(f2, 0.0, 0.0, 0.0, 620.0)
            clear.claim(cx - 120.0, cx + 120.0, cy - 120.0, cy + 120.0, gz - 30.0, gz + 900.0)
    log(f"block {block} (villa_terrace): {made} villas")
    bump("villa blocks")
    return True


# ------------------------------------------------------------------ lookout lounge
def build_lookout(b, clear, rng, block, name):
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    r = 2100.0
    spots = [(cx + dx, cy + dy) for dx in (-1500.0, 0.0, 1500.0) for dy in (-1500.0, 0.0, 1500.0)]
    s = find_lot(clear, spots, r * 2.4, r * 2.4, 900.0, 0.0, f"lookout {name}")
    if s is None:
        return False
    claim_site(clear, s)
    f = site_frame(b, s)
    # round stone terrace disc (cylinder) on a plinth drum
    f.box("lookout_drum", "plinth", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -8.0, r * 2.0 + 300.0,
          r * 2.0 + 300.0)
    f.cyl("lookout_disc", "granite", 0.0, 0.0, -9.0, 12.0, r + 150.0)
    f.cyl("lookout_disc_trim", "limestone", 0.0, 0.0, 12.0, 25.0, r + 160.0, ry=r + 160.0)
    f.cyl("lookout_floor", "granite", 0.0, 0.0, 25.0, 34.0, r - 40.0)
    # glass drum: posts + glass + head ring + round roof with overhang
    drum_r, wall_h = r - 500.0, 340.0
    n = 18
    for k in range(n):
        a = k * 360.0 / n
        px, py = rel(0.0, 0.0, a, drum_r, 0.0)
        f.box("lookout_post", "black_metal", px, py, 34.0, 34.0 + wall_h, 16.0, 16.0, yaw=-a)
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        px, py = rel(0.0, 0.0, a, drum_r, 0.0)
        seg = 2 * math.pi * drum_r / n - 24.0
        f.box("lookout_glass", "glass", px, py, 34.0, 34.0 + wall_h, seg, 5.0, yaw=a + 90.0)
    f.cyl("lookout_head", "black_metal", 0.0, 0.0, 34.0 + wall_h, 34.0 + wall_h + 22.0, drum_r + 30.0)
    f.cyl("lookout_roof", "roof", 0.0, 0.0, 34.0 + wall_h + 22.0, 34.0 + wall_h + 70.0, drum_r + 260.0)
    # photoreal: a lit ceiling under the roof overhang, and radial ribs on the roof so it is not a plain disc
    # Fix job 179: the ceiling sat at z 390-395 (r 1590), inside the solid lookout_head disc (z 374-396, r 1630),
    # so nobody ever saw it. It is now just under the head's underside (top 373, 1 cm clear of 374), inside the
    # glass drum and the post ring, where it reads as a lit ceiling from the lounge floor.
    f.cyl("lookout_ceiling", "sign_glow", 0.0, 0.0, 34.0 + wall_h - 6.0, 34.0 + wall_h - 1.0, drum_r - 10.0)
    for k in range(18):
        a = k * 20.0 + 10.0
        px, py = rel(0.0, 0.0, a, drum_r + 140.0, 0.0)
        f.box("lookout_rib", "black_metal", px, py, 34.0 + wall_h + 70.0, 34.0 + wall_h + 82.0, 260.0, 10.0,
              yaw=-a)
    f.cyl("lookout_crown", "glow", 0.0, 0.0, 34.0 + wall_h + 70.0, 34.0 + wall_h + 86.0, drum_r - 200.0)
    # bar counter + glowing back shelf in the middle
    f.box("bar_counter", "bench_wood", -260.0, 0.0, 34.0, 34.0 + 110.0, 520.0, 90.0)
    f.box("bar_top", "black", -260.0, 0.0, 34.0 + 110.0, 34.0 + 118.0, 540.0, 110.0)
    f.box("bar_shelf", "sign_glow", -520.0, 0.0, 34.0 + 160.0, 34.0 + 220.0, 40.0, 600.0)
    f.box("bar_back", "black", -560.0, 0.0, 34.0, 34.0 + 260.0, 24.0, 660.0)
    # table + stool groups round the drum
    for k in range(6):
        a = k * 60.0 + 15.0
        px, py = rel(0.0, 0.0, a, drum_r * 0.55, 0.0)
        g = f.sub(px, py, -a)
        g.cyl("lounge_table", "black_metal", 0.0, 0.0, 34.0, 34.0 + 72.0, 8.0)
        g.cyl("lounge_top", "bench_wood", 0.0, 0.0, 34.0 + 72.0, 34.0 + 80.0, 55.0)
        for sa in (0.0, 120.0, 240.0):
            sx, sy = rel(0.0, 0.0, sa, 110.0, 0.0)
            g.cyl("lounge_stool", "bench_wood", sx, sy, 34.0, 34.0 + 48.0, 22.0)
    # perimeter rail, festoon posts, olives in planters, sign + lights
    for k in range(8):
        a = k * 45.0
        px, py = rel(0.0, 0.0, a, r - 120.0, 0.0)
        glass_rail(f, px, py, 900.0, 34.0, yaw=a + 90.0)
    string_posts(f, rng, -900.0, 900.0, -r + 500.0, 34.0)
    string_posts(f, rng, -900.0, 900.0, r - 500.0, 34.0)
    for lx, ly in ((-1200.0, -900.0), (1200.0, 900.0), (1200.0, -900.0), (-1200.0, 900.0)):
        planter_box(f, lx, ly, 34.0, 260.0, 260.0)
        olive(f, rng, lx, ly, 34.0 + 53.0, 380.0)
    # name sign near the terrace edge, posted on the lounge floor (top 34)
    sign_board(f, name, r - 100.0, 0.0, 34.0 + 320.0, yaw=0.0, zb=34.0, size=110.0)
    f.light("lookout_glow", 0.0, 0.0, 420.0, 200.0, 4500.0)
    log(f"block {block} (lookout_lounge): {name} on a {r * 2 / 100:.0f} m disc")
    bump("lookouts")
    return True


# ------------------------------------------------------------------ hill hotel
def build_hotel(b, clear, rng, block, name):
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    w = 4200.0
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy)]
    s = find_lot(clear, spots, w, 4600.0, 1900.0, 0.0, f"hotel {name}")
    if s is None:
        return False
    # Fix job 153: the forecourt used to sit at dy 1850, inside the upper wing's platform (which
    # spans y 600..2000 with its rim). It now sits clear of it at dy 2400 with a 700 cm depth: its rim
    # (1900..2900) tucks 100 cm under the wing rim for a clean step with no gap. Its height comes from
    # the ground under it (a step below the lobby terrace). The forecourt spot is checked BEFORE any
    # claim is made (claims block later checks, and the wing claim overlaps the forecourt rim); it is
    # claimed with the site only when clear.
    fc_dy, fc_w, fc_d = 2400.0, 3600.0, 700.0
    fc_wx, fc_wy = rel(s["cx"], s["cy"], s["yaw"], 0.0, fc_dy)
    fgs = sample_ground(clear, fc_wx, fc_wy, fc_w, fc_d, s["yaw"], n=3)
    top_fc = -30.0
    fc_why = None
    if fgs is None:                             # Fix job 158: any ground sample missing: no forecourt
        fc_why = "no ground under it"
    else:
        top_fc = min((fgs[1] + Z_STEP) - s["base"], -10.0)
        top_fc = max(top_fc, s["mn"] - PLINTH_BELOW - s["base"] + 80.0)
        if fgs[1] > s["base"] + top_fc + 0.5:    # Fix job 158: ground above the deck: don't bury it
            fc_why = f"ground rises {fgs[1] - s['base'] - top_fc - 0.5:.0f} cm above its deck"
    fx0, fx1, fy0, fy1 = rect_bounds(fc_wx, fc_wy, fc_w + 2 * RIM, fc_d + 2 * RIM, s["yaw"])
    if fc_why is None:
        why = clear.blocked_by(fx0, fx1, fy0, fy1, s["mn"] - PLINTH_BELOW, s["base"] + top_fc + 700.0)
        if why is not None:
            fc_why = f"blocked by {why}"
    if fc_why is not None:
        log(f"hotel {name} forecourt skipped: {fc_why}")
    claim_site(clear, s)
    if fc_why is None:
        clear.claim(fx0, fx1, fy0, fy1, s["mn"] - PLINTH_BELOW, s["base"] + top_fc + 700.0)
    f = site_frame(b, s)
    mn = s["mn"] - s["base"]
    drop = max(0.0, -mn)
    step = min(drop * 0.4, 420.0)
    # three wings stepping down-slope (-y), each its own terrace platform
    wings = [(1300.0, 0.0, 4), (0.0, -step, 3), (-1300.0, -step * 2.0, 3)]
    for i, (dy, top, floors) in enumerate(wings):
        g = f.sub(0.0, dy)
        terrace_platform(g, {"w": w, "d": 1100.0, "mn": s["mn"], "mx": s["mx"], "base": s["base"]}, top)
        hh = 380.0 + floors * 340.0
        g.box("hotel_body", "render", 0.0, 0.0, top, top + hh, w - 600.0, 900.0)
        g.box("hotel_base", "limestone", 0.0, 0.0, top - 50.0, top + 40.0, w - 560.0, 940.0)
        for fl in range(floors):                 # glass bands with lit windows per floor
            z0 = top + 380.0 + fl * 340.0
            g.box("hotel_band", "glass", (w - 600.0) / 2.0, 0.0, z0, z0 + 200.0, 8.0, 900.0)
            for k in range(12):
                ly = -410.0 + k * 75.0
                mk = "window_lit" if rng.random() < 0.5 else "window_dim"
                g.box("hotel_win", mk, (w - 600.0) / 2.0 + 6.0, ly, z0 + 30.0, z0 + 180.0, 2.0, 52.0)
        for k in range(11):                      # photoreal: dark fins between the window columns (facade depth)
            g.box("hotel_fin", "black_metal", (w - 600.0) / 2.0 + 2.0, -372.5 + k * 75.0,
                  top + 360.0, top + hh - 160.0, 20.0, 12.0)
        g.box("hotel_roof", "roof", 0.0, 0.0, top + hh, top + hh + 40.0, w - 400.0, 1100.0)
        g.box("hotel_fascia", "black_metal", 0.0, 0.0, top + hh - 30.0, top + hh, w - 380.0, 1120.0)
        if i < 2:                                # retaining face to the next wing down, centred in the
            g2 = f.sub(0.0, dy - 650.0)          # 200 cm platform gap so no open trench shows; 220 thick to butt
            retaining_wall(g2, 0.0, w + 2 * RIM, top - step - 6.0, top, th=220.0)  # into both platforms
    # lobby glass + canopy on the top wing's street face (seated on the platform, no float)
    g = f.sub(0.0, 1300.0)
    g.box("lobby_glass", "shop_glass", (w - 600.0) / 2.0, 0.0, 0.0, 380.0, 10.0, 800.0)
    g.box("lobby_canopy", "black_metal", (w - 600.0) / 2.0 + 200.0, 0.0, 380.0, 410.0, 500.0, 900.0)
    g.box("lobby_soffit", "glow", (w - 600.0) / 2.0 + 200.0, 0.0, 372.0, 380.0, 480.0, 880.0)
    # photoreal: a lit pelmet bar on the lobby glass, under the canopy (proud of the glass, clear of it)
    g.box("lobby_cove", "sign_glow", (w - 600.0) / 2.0 + 14.0, 0.0, 360.0, 368.0, 8.0, 780.0)
    for sy in (-350.0, 350.0):
        g.box("lobby_post", "black_metal", (w - 600.0) / 2.0 + 400.0, sy, 0.0, 380.0, 14.0, 14.0)
    # Forecourt terrace in front of the lobby (see the probe above claim_site): building starts here,
    # so the forecourt is only built when its own spot was clear and claimed. The steps span the real
    # grade change from the wing platform down to the forecourt.
    if fc_why is None:
        g = f.sub(0.0, fc_dy)
        terrace_platform(g, {"w": fc_w, "d": fc_d, "mn": s["mn"], "mx": s["mx"], "base": s["base"]}, top_fc)
        fc_run = min(max(240.0, -top_fc * 4.0), 1270.0)   # longer run for bigger drops (stays on the wing back to y 800)
        steps_between(f, clear, -1500.0, 220.0, 2070.0 - fc_run, 2070.0, 0.0, top_fc,
                      what=f"hotel {name} forecourt steps")
        pool(g, -800.0, 0.0, top_fc + 0.5, 900.0, 600.0)
        pergola(g, 800.0, 0.0, top_fc, 700.0, 600.0)
        glass_rail(g, 1740.0, 0.0, 600.0, top_fc, yaw=90.0)
        # photoreal move (logged): the forecourt sign faced +y, away from guests coming from the lobby;
        # it now faces -y toward the lobby approach.
        sign_board(g, name, 1000.0, 0.0, 200.0, yaw=270.0, zb=top_fc, size=60.0)
        log(f"hotel {name} forecourt sign faces the lobby approach (photoreal move)")
        for k in range(2):
            bench(g, -200.0 + k * 500.0, 280.0, top_fc, 0.0)
            lamp_post(g, -200.0 + k * 500.0, 320.0, top_fc)
            cypress(g, -1650.0, -300.0 + k * 600.0, top_fc, 550.0)
            cypress(g, 1650.0, -300.0 + k * 600.0, top_fc, 550.0)
    # rooftop bar on the top wing: pergola, rail, tables, all seated on the roof slab
    g = f.sub(0.0, 1300.0)
    top_hh = 380.0 + 4 * 340.0
    pergola(g, 0.0, 0.0, top_hh + 40.0, 1400.0, 900.0)
    glass_rail(g, (w - 400.0) / 2.0 - 40.0, 0.0, 1100.0, top_hh + 40.0, yaw=90.0)
    # photoreal: close the other three roof edges so the bar terrace reads as a guarded roof, not one rail
    glass_rail(g, -((w - 400.0) / 2.0 - 40.0), 0.0, 1100.0, top_hh + 40.0, yaw=90.0)
    glass_rail(g, 0.0, 510.0, w - 400.0 - 80.0, top_hh + 40.0)
    glass_rail(g, 0.0, -510.0, w - 400.0 - 80.0, top_hh + 40.0)
    for k in range(4):
        g.cyl("roof_table", "black_metal", -500.0 + k * 330.0, 0.0, top_hh + 40.0, top_hh + 112.0, 8.0)
        g.cyl("roof_top", "bench_wood", -500.0 + k * 330.0, 0.0, top_hh + 112.0, top_hh + 120.0, 55.0)
    f.light("hotel_glow", 0.0, 1300.0, 500.0, 200.0, 5000.0)
    log(f"block {block} (hill_hotel): {name}, 3 stepped wings" +
        (" + forecourt pool" if fc_why is None else ", forecourt skipped"))
    bump("hotels")
    return True


# ------------------------------------------------------------------ vineyard terraces
def build_vineyard(b, clear, rng, block):
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    w, rows = 5200.0, 7
    s = find_lot(clear, [(cx, cy)], w, 5200.0, 700.0, 0.0, f"vineyard {block}")
    if s is None:
        return False
    claim_site(clear, s)
    f = site_frame(b, s)
    mn = s["mn"] - s["base"]
    drop = max(200.0, -mn)
    pitch = 5200.0 / rows
    t0, ly0 = 0.0, 2600.0 - 0.5 * pitch
    for k in range(rows):                        # one terrace per row, stepping down-slope
        ly = 2600.0 - (k + 0.5) * pitch
        top = -(drop * (k + 1.0) / (rows + 1.0))
        band_top = top - 30.0 if k == 0 else top   # the top band sits 30 cm lower; the pavilion podium makes it up
        g = f.sub(0.0, ly)
        terrace_platform(g, {"w": w, "d": pitch - 120.0, "mn": s["mn"], "mx": s["mx"], "base": s["base"]},
                         band_top)
        g2 = f.sub(0.0, ly - pitch / 2.0 + 60.0)
        if k < rows - 1:
            retaining_wall(g2, 0.0, w + 2 * RIM - 200.0, band_top - drop / (rows + 1.0) - 6.0, band_top)
        if k == 0:
            t0, ly0 = top, ly                 # the top band holds the tasting pavilion, not vines
            continue
        vine_row(g, rng, 0.0, 0.0, top, w - 700.0)
        if k % 2 == 0:
            lamp_post(g, w / 2.0 - 400.0, 0.0, top, h=300.0)
    # tasting pavilion on the top band: its own podium 30 cm above the band, glass walls, canopy, sign
    g = f.sub(-w / 2.0 + 900.0, ly0)
    terrace_platform(g, {"w": 1500.0, "d": 1100.0, "mn": s["mn"], "mx": s["mx"], "base": s["base"]}, t0)
    g.box("taste_base", "limestone", 0.0, 0.0, t0 - 200.0, t0 + 60.0, 1100.0, 800.0)
    g.box("taste_glass_n", "shop_glass", 0.0, 380.0, t0 + 60.0, t0 + 360.0, 1000.0, 8.0)
    g.box("taste_glass_s", "shop_glass", 0.0, -380.0, t0 + 60.0, t0 + 360.0, 1000.0, 8.0)
    g.box("taste_glass_e", "shop_glass", 530.0, 0.0, t0 + 60.0, t0 + 360.0, 8.0, 760.0)
    g.box("taste_glass_w", "shop_glass", -530.0, 0.0, t0 + 60.0, t0 + 360.0, 8.0, 760.0)
    for px in (-500.0, 500.0):
        for py in (-380.0, 380.0):
            g.box("taste_post", "black_metal", px, py, t0 + 60.0, t0 + 380.0, 16.0, 16.0)
    g.box("taste_roof", "roof", 0.0, 0.0, t0 + 380.0, t0 + 420.0, 1300.0, 1000.0)
    # photoreal: mullions on the long glass walls (proud of the glass) and a lit ceiling under the roof
    for px in (-250.0, 0.0, 250.0):
        for py in (-380.0, 380.0):
            g.box("taste_mullion", "black_metal", px, py, t0 + 60.0, t0 + 380.0, 12.0, 14.0)
    g.box("taste_ceil", "sign_glow", 0.0, 0.0, t0 + 368.0, t0 + 374.0, 980.0, 740.0)
    g.box("taste_counter", "bench_wood", 0.0, -150.0, t0 + 60.0, t0 + 170.0, 600.0, 80.0)
    # photoreal move (logged): the tasting-room letters floated 26 cm off the east glass at a skewed yaw;
    # they now sit 8 cm proud of that glass, facing +x, sized to fit between the corner posts.
    g.text(f"sign_taste_{block}", PAVILION_NAMES[0], 542.0, 0.0, t0 + 300.0, 60.0, (255, 214, 150), yaw=0.0)
    log(f"vineyard {block} sign seated on the east glass (photoreal move)")
    g.light(f"taste_glow_{block}", 0.0, 0.0, t0 + 340.0, 90.0, 1800.0)
    bump("vineyards")
    log(f"block {block} (vineyard_terrace): {rows - 1} vine terraces + tasting pavilion")
    return True


# ------------------------------------------------------------------ terraced park
def build_park(b, clear, rng, block):
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1, iy0, iy1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP, y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    s = find_lot(clear, [(cx, cy)], 4800.0, 4800.0, 800.0, 0.0, f"park {block}")
    if s is None:
        return False
    claim_site(clear, s)
    f = site_frame(b, s)
    mn = s["mn"] - s["base"]
    drop = max(200.0, -mn)
    top_lo = -min(drop * 0.7, 700.0)
    # two lawn terraces with a retaining wall between (platforms meet under the wall, no gap)
    for top, dy in ((0.0, 1250.0), (top_lo, -1250.0)):
        g = f.sub(0.0, dy)
        terrace_platform(g, {"w": 4800.0, "d": 2500.0, "mn": s["mn"], "mx": s["mx"], "base": s["base"]}, top)
        g.box("park_lawn", "lawn", 0.0, 0.0, top + 0.5, top + 8.0, 4400.0, 1900.0)
        hedge(g, 0.0, 950.0, top + 8.0, 4400.0)
        hedge(g, 0.0, -950.0, top + 8.0, 4400.0)
        hedge(g, 2200.0, 0.0, top + 8.0, 1900.0, yaw=90.0)
        hedge(g, -2200.0, 0.0, top + 8.0, 1900.0, yaw=90.0)
    g = f.sub(0.0, 0.0)
    retaining_wall(g, 0.0, 4800.0 + 2 * RIM - 200.0, top_lo - 6.0, 0.0)
    # granite cross paths on each terrace
    for top, dy in ((0.0, 1250.0), (top_lo, -1250.0)):
        g = f.sub(0.0, dy)
        g.box("park_path", "granite", 0.0, 0.0, top + 8.0, top + 14.0, 4400.0, 260.0)
        g.box("park_path", "granite", 0.0, 0.0, top + 8.0, top + 14.0, 260.0, 1900.0)
    run = max(400.0, -top_lo * 2.0)          # staircase run sized to the drop, down the wall face
    steps_between(f, clear, 900.0, 300.0, -30.0, -30.0 - run, 0.0, top_lo, what=f"park {block} steps")
    # round fountain on the upper lawn: basin, water sheet, jet cone, coping
    g = f.sub(-1100.0, 1250.0)
    g.cyl("fountain_basin", "limestone", 0.0, 0.0, 8.0, 90.0, 480.0)
    g.cyl("fountain_water", "water", 0.0, 0.0, 90.0, 98.0, 420.0)
    # photoreal: a ring of butted granite coping stones on the basin rim (real joints, not a plain edge)
    for k in range(16):
        a = k * 22.5
        px, py = rel(0.0, 0.0, a, 450.0, 0.0)
        g.box("fountain_coping", "granite", px, py, 90.0, 110.0, 170.0, 56.0, yaw=a + 90.0)
    g.cyl("fountain_core", "limestone", 0.0, 0.0, 8.0, 150.0, 60.0)
    g.cone("fountain_jet", "water", 0.0, 0.0, 150.0, 260.0, 90.0)
    # viewpoint terrace with glass rail on the bay side (+x), benches, lamps, trees
    g = f.sub(2000.0, -1250.0)
    g.box("view_deck", "granite", 0.0, 0.0, top_lo, top_lo + 16.0, 700.0, 1600.0)
    glass_rail(g, 350.0, 0.0, 1600.0, top_lo + 16.0, yaw=90.0)
    bench(g, -100.0, 400.0, top_lo + 16.0, 90.0)
    bench(g, -100.0, -400.0, top_lo + 16.0, 90.0)
    for lx, ly in ((-1400.0, 1500.0), (1400.0, 1500.0), (-1400.0, -1500.0)):
        tree(f, rng, lx, 1250.0 + ly * 0.4, 8.0, 650.0, leaf="leaf_b")
    cypress(f, 1800.0, 1250.0 + 700.0, 8.0, 600.0)
    cypress(f, 1800.0, 1250.0 - 700.0, 8.0, 600.0)
    lamp_post(f, 2000.0 - 250.0, -1250.0 + 650.0, top_lo + 16.0)
    lamp_post(f, 2000.0 - 250.0, -1250.0 - 650.0, top_lo + 16.0)
    f.light(f"park_glow_{block}", -1100.0, 1250.0, 320.0, 90.0, 2000.0)
    bump("parks")
    log(f"block {block} (park): terraced garden with fountain + viewpoint")
    return True


# ------------------------------------------------------------------ uses, names, run
def assign_uses(blocks):
    """Whole blocks per THEMES["hillside"] share, largest-remainder, every nonzero use at least one block.
    The lookout takes the highest-ground block; the hotel the flattest of the rest; vineyards the steepest."""
    frac = DP.THEMES[THEME]
    n = len(blocks)
    base = {u: int(f * n) for u, f in frac.items()}
    for u, f in frac.items():
        if f > 0 and base[u] == 0:
            base[u] = 1
    order = sorted(frac, key=lambda u: (frac[u] * n - base[u]), reverse=True)
    while sum(base.values()) < n:
        base[order[0]] += 1
        order = order[1:] + order[:1]
    while sum(base.values()) > n:
        for u in reversed(order):
            if base[u] > 1:
                base[u] -= 1
                break
    survey = []
    for bname in blocks:
        x0, x1, y0, y1 = OP.block(bname)
        gs = sample_ground(clear, (x0 + x1) / 2.0, (y0 + y1) / 2.0, x1 - x0 - 2 * OP.EDGE_KEEP,
                           y1 - y0 - 2 * OP.EDGE_KEEP, 0.0, n=3)
        if gs is None:
            survey.append((bname, None, None))
        else:
            survey.append((bname, gs[1] - gs[0], (gs[0] + gs[1]) / 2.0))
    ranked_high = sorted([s for s in survey if s[2] is not None], key=lambda s: -s[2])
    ranked_flat = sorted([s for s in survey if s[1] is not None], key=lambda s: s[1])
    ranked_steep = sorted([s for s in survey if s[1] is not None], key=lambda s: -s[1])
    uses = {}
    take = set()

    def claim(ranked, u, k):
        c = 0
        for s in ranked:
            if s[0] not in take:
                uses[s[0]] = u
                take.add(s[0])
                c += 1
                if c >= k:
                    break
        return c

    claim(ranked_high, "lookout_lounge", base.get("lookout_lounge", 0))
    claim(ranked_flat, "hill_hotel", base.get("hill_hotel", 0))
    claim(ranked_steep, "vineyard_terrace", base.get("vineyard_terrace", 0))
    rest = [s for s in survey if s[0] not in take]
    rng0 = random.Random(OP.seed(blocks[0]) if blocks else 7)
    rng0.shuffle(rest)
    for s in rest:
        for u in ("villa_terrace", "park"):
            if base.get(u, 0) > sum(1 for v in uses.values() if v == u):
                uses[s[0]] = u
                take.add(s[0])
                break
        else:
            uses[s[0]] = "villa_terrace"
            take.add(s[0])
    for bname in blocks:
        uses.setdefault(bname, "villa_terrace")
    return uses


def name_pools(blocks):
    rng = random.Random(117)
    villas = VILLA_NAMES[:]
    rng.shuffle(villas)
    return {"villas": villas}


def run():
    global clear
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P} (idempotent cleanup, own prefix only)")
    blocks = DP.theme_blocks(THEME)
    log(f"district '{THEME}': {len(blocks)} blocks: {', '.join(sorted(blocks))}")
    pools = name_pools(blocks)
    uses = assign_uses(blocks)
    for bname in sorted(blocks):
        log(f"block {bname}: use {uses[bname]}")
    whole = Batch()
    counts = {}
    seq = [1]
    for bname in sorted(blocks):
        use = uses[bname]
        rng = random.Random(OP.seed(bname))
        b = Batch()
        try:
            if use == "villa_terrace":
                ok = build_villa_block(b, clear, rng, bname, pools["villas"], seq)
            elif use == "lookout_lounge":
                ok = build_lookout(b, clear, rng, bname, LOUNGE_NAMES[0])
            elif use == "hill_hotel":
                ok = build_hotel(b, clear, rng, bname, HOTEL_NAMES[0])
            elif use == "vineyard_terrace":
                ok = build_vineyard(b, clear, rng, bname)
            elif use == "park":
                ok = build_park(b, clear, rng, bname)
            else:
                log(f"block {bname}: unknown use {use!r}, skipped")
                ok = False
        except Exception:  # noqa: BLE001
            log(f"block {bname} ({use}) failed:\n{traceback.format_exc()}")
            ok = False
        if ok:
            whole.merge(b)
            counts[use] = counts.get(use, 0) + 1
            bump(f"blocks {use}")
        else:
            log(f"block {bname} ({use}): left empty, logged above")
    whole.flush()
    log(f"blocks built: {counts}")
    log(f"counts: {COUNT}")
    log(f"clearance skips: {clear.skipped}")
    return True


clear = None


def write_log():
    path = os.path.splitext(__file__)[0] + ".txt"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception:  # noqa: BLE001
    log(traceback.format_exc())
    raise
finally:
    write_log()
