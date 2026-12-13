"""r3_fashion_life: Fashion Row street life, ring 3 west-north (job 352 of the office swarm).

SWARM.md job table, row 352, word for word:
"| 352 | `r3_fashion_life` | Fashion Row street life: valet stands, lit planters, cafe terraces, a runway plaza
with seating, luxury cars at the kerb | `fshl_` | `City/Ring3/Fashion/Life` | 194 | open |"

SWARM.md, "Ring 3 life (349-359, Dec 13): add-only", word for word (the parts that bind this job):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the buildings 190-198
put up, loaded with places to hang out (Ryan's utopia rule). Read that district's script first (`r3_lakeside.py`
etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around them, never
through them. Stand everything on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot
and log it (ring 3's landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep kerbs,
crossings and building doors clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3`
(357-359 cover all of ring 3). Invented names only, no real brands, no people, no browns on furniture. 359
`r3_seams` works like 187 `r2_seams`: new pieces only, matching `ring3_roads_r.py`/`ring2_roads.py`. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family)."

What it builds (label prefix fshl_, folder City/Ring3/Fashion/Life, engine shapes and existing materials only):
- The Fashion Row district is blocks J-K x N1-N7 (outskirts_plan.DISTRICTS_RING3["fashion"]), already built by
  r3_fashion.py (prefix fshx_). That script puts a street wall / flagship / hotel / gallery / park / garage on
  every block and paves the 15 m forecourt band. This script dresses the same blocks with street life, found
  around its buildings at run time with city_clear.Clearance:
  * lit planters along the shopfronts: a carved stone planter with a glowing reveal under its lip, warm uplight
    lenses at its foot and clipped topiary, a cone, a small tree or flowers on top.
  * cafe terraces on the forecourt: a stone terrace pad with a low planted rail, three bistro tables with chairs
    and market umbrellas, a glowing patio heater, a lit menu board and the cafe's invented name on a lit panel.
  * valet stands at the flagship and design-hotel entrances: a stone podium with a lit VALET sign, a bell, a key
    cabinet with hooks and fobs, stanchions with a rope, a house flag, and a luxury car waiting at the kerb.
  * a runway plaza with seating in one boutique block's court: a raised black catwalk with a white inlay edge and
    LED skirt, steps at the entry, a lit backdrop carrying the house name, two lighting trusses with spot heads,
    festoon spans, stepped bleachers with seat pads and a hedge screen on both sides, and lit planters at the
    corners.
  * luxury cars at the kerb: detailed saloons parked in the parking lane along the Fashion Row streets, in the
    same paints and with the same look as the district's cars.
- Everything stands on clear.ground(x, y), is checked with Clearance.is_clear() before it is placed and claimed
  after; anything not clear (or with no ground, water, or too steep) is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fshl_, and nothing else. It never
  moves, hides or deletes anything it did not make; it hides nothing (this job lists no hide-not-delete actors).
- Every piece stays inside the Fashion Row district's blocks (a district-bounds guard on every checked box).
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
- Real point lights are few and cast no shadows; bulbs, lanterns and wires are emissive.

Run in the live editor (PC session only, after job 194 r3_fashion):
    py "Scripts/r3_fashion_life.py"
Log: r3_fashion_life.txt next to this script.

Dec 13 photoreal pass (job 454 `pass_r3_fashion_life`, same prefix `fshl_`, same folder
`City/Ring3/Fashion/Life`, edits this script in place: real thickness and materials, lit glass, no browns,
no people). Nothing moves except the runway backdrop (rebuilt on its correct axes, see below), the menu
board legs (under the board, see below) and sub-centimetre seating/glow tweaks; every other footprint,
height and top is unchanged. What changed:
- runway backdrop: the frame, glow and band were built thin in x and 1140-1200 cm long in y, a fin floating
  35 cm over the catwalk centreline with the house name edge-on to it (every other end piece, the truss
  posts and the entry portal are thin in y and wide in x). Rebuilt thin in y at y 1096-1104 and 1140-1160
  cm wide in x between its two posts, glow 0.5 cm proud of the frame face, band backed into the frame, and
  the house name and sub-line recentred on the glow face 0.5 cm proud of it.
- cafe menu board: both legs stood 15 cm sideways of the board's yawed corners, so the board floated with
  nothing under it. The legs now stand in a sub-frame yawed with the board at its local (0, +-30), tops
  buried 4 cm into the board and passing through its edge bar.
- runway LED skirt: both strips floated 0.5 cm off the catwalk face; they now sit backed on the face, 1 cm
  proud.
- runway end band: its top and bottom faces sat coplanar with the catwalk top and the white inlay ends
  (220 x 6 cm flicker face); it now overlaps 0.6 cm into them and stands 0.5 cm proud.
- runway spot heads: the housings floated 12 cm under the truss beam and the lens tops butt-jointed the
  housing bottoms; each housing now runs up 1 cm into the beam and each lens overlaps 0.5 cm into its
  housing.
- bleacher seats and pads: both butt-jointed their tier tops (large coplanar seats); each now overlaps
  0.5 cm into the piece below.
- terrace rail hedges and runway back hedges: butt-jointed their walls at z 30/90; each now overlaps
  0.5 cm into its wall.
- patio heater: the glowing emitter cylinder sat fully inside the solid head, invisible; it is now a band
  0.6 cm proud of the head surface.
- valet key hooks and fobs: hook backs sat exactly on the cabinet face (coplanar); both now sit 0.25 cm
  inside it with no shared face between hook, fob and cabinet.
- fashion banner cloth: hung tangent to the pole surface; now overlaps 0.5 cm into the pole.
- planter flowers: hovered 2 cm over the soil with no stems; now sit tangent on the soil.
- luxury cars: the glasshouse butt-jointed the body top; it now overlaps 0.5 cm. Added a recessed grille
  0.5 cm proud of the nose, door-top mirror arms with housings, and twin exhaust tips past the tail.
- lit planters: the clearance claim rose to 300 cm so the ornamental tree crowns (top ~280 cm) stay inside
  their own claim.
Palette check: stone, pale stone, white trim, black and dark metal, brushed steel, cream/navy umbrellas,
warm/amber bulbs, lit counter/window glow, car paints and glass only; soil and leaf greens read dark
neutral; bark stays near-black; no brown facades, awnings or furniture, no people, no brands.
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

P = "fshl_"
FOLDER = "City/Ring3/Fashion/Life"
THEME = "fashion"

WATER_Z = -3750.0        # bay water surface: ground this close to it is water, not land
WATER_TOL = 5.0
HALF = 3000.0           # half a 90 m block (the block's buildable square in r3_fashion: 90 m less EDGE_KEEP each side)
BLOCK_HALF = 4500.0     # half a block to the block line (HALF + outskirts_plan.EDGE_KEEP)
SIDEWALK = 500.0        # the street's sidewalk, from the block line out to the kerb
KERB = BLOCK_HALF + SIDEWALK     # kerb face, 5000 from the block centre
PARK_LANE = KERB + 130.0         # a parked car's centre, in the parking lane (34 cm gap to the kerb)
RIM = 150.0                     # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0                   # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0            # a plinth starts this far under the lowest ground, so nothing floats (cm)

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PL = "/Game/City/Plazas/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PL + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "stone_white": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "stone_trim": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "plinth": [PL + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", PL + "M_PLZ_Stone"],
    "crown_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_CrownGlow"],
    "sign_warm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/RealBuildings/M_RB_CrownGlow"],
    "vitrine_glow": ["/Game/City/StreetLife/M_Lifex_CounterGlow", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "umbrella_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_UmbCream"],
    "pavers_light": ["/Game/Bay/ParkDetail/MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pavers_inlay": [LX + "M_Lifex_PaverInlay", "/Game/City/RealBuildings/M_RB_Pavers"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "bark": [LX + "MI_Lifex_BarkDark", PL + "M_PLZ_Trunk"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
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

# Invented names only (never a real fashion house or cafe). Each pool is shuffled per run and never repeats.
NAMES = {
    "cafe": ["Cafe Lumen", "The Velvet Cup", "Maison Brume", "Perla", "The Ivory Spoon", "Ondine",
             "Atelier Noir", "Ciel", "The Gilded Bean", "Vesper", "Cafe Miroir", "The White Seam"],
    "runway": ["MAISON VELOURA", "ATELIER LUMEN", "ODE STUDIO", "NOIR ESSENTIEL"],
}
NAME_STEMS = ["Aurelle", "Belvane", "Corvane", "Dusane", "Ellmere", "Favelle", "Giselle", "Harvelle", "Ivane",
              "Jovelle", "Kestrel", "Lavelle", "Mirelle", "Novelle", "Oriane", "Perelle", "Quivelle", "Roselle",
              "Sovelle", "Tivelle", "Umbrelle", "Vianne", "Wavelle", "Xavelle", "Ysolde", "Zavelle", "Alouette",
              "Briselle", "Calvane", "Dorelle", "Emelle", "Farone", "Gavrelle", "Honelle", "Ivelle"]
NAME_PATTERNS = {
    "cafe": ["Cafe {s}", "{s} & Co", "Maison {s}", "The {s} Cup", "{s} Patisserie"],
    "runway": ["MAISON {s}", "ATELIER {s}", "{s} & {t}"],
}

# ================================================================== shared kit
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

DISTRICT = None       # (x0, x1, y0, y1) of the Fashion Row blocks, set in run()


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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "vitrine", "lens", "screen")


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

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder stretched from world point p0 to world point p1 (wire spans, ropes)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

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
        self.q, self.texts, self.lights = {}, [], [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_district(x0, x1, y0, y1):
    """True when the box is inside the Fashion Row district's blocks (never in a street outside it)."""
    return (DISTRICT is not None and x0 >= DISTRICT[0] and x1 <= DISTRICT[1]
            and y0 >= DISTRICT[2] and y1 <= DISTRICT[3])


def place_frame(b, clear, f, lx, ly, yaw, hx, hy, h, what, max_slope=15.0, margin=10.0):
    """Ground z under a footprint at f(lx, ly) turned yaw, when it is flat enough, inside the district and clear
    up to h above it (checked and claimed). Returns a Frame at that z, or None (logged)."""
    wx, wy = f.world(lx, ly)
    zs = []
    for ox, oy in ((0.0, 0.0), (-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
        x, y = rel(wx, wy, yaw, ox, oy)
        z = clear.ground(x, y)
        if z is None or abs(z - WATER_Z) <= WATER_TOL:
            log(f"skip {what}: no ground or water")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log(f"skip {what}: ground varies {span:.0f} cm")
        return None
    zt = max(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2.0 * hx, 2.0 * hy, yaw)
    if not in_district(x0, x1, y0, y1):
        log(f"skip {what}: outside Fashion Row")
        return None
    if not clear.is_clear(x0, x1, y0, y1, zt + 1.0, zt + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, zt, zt + h)
    return Frame(b, wx, wy, zt, yaw)


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground
    or is water (ring 3 is unchecked: the landscape may not reach it)."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None or abs(z - WATER_Z) <= WATER_TOL:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on land that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no land (no ground or water)"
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


def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging cable with warm bulbs between two world points (hangs overhead; no clearance needed)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        b.seg("festoon_wire", "wire", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        b.cyl("festoon_holder", "black", p[0], p[1], p[2] - 2.75, 4.5, 1.5)
        b.ell("festoon_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


# ================================================================== small props
def bistro_chair(ff):
    """A bistro chair facing +x of its frame: seat, back and four legs."""
    ff.box("ch_seat", "chair", 0.0, 0.0, 43.0, 46.0, 46.0, 42.0)
    ff.box("ch_back", "chair", -20.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "mullion_light", -21.0, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-18.0, -17.0), (-18.0, 17.0), (18.0, -17.0), (18.0, 17.0)):
        ff.box("ch_leg", "black", dx, dy, 0.0, 43.5, 2.5, 2.5)  # 0.5 into the seat: never floating


def bistro_table(ff, rng, chairs=2, umbrella=None):
    """A round cafe table with chairs facing it and, if umbrella, a square market umbrella over it."""
    ff.cyl("ct_top", "stone_trim", 0.0, 0.0, 69.5, 73.5, 38.0)   # 0.5 into the steel rim: no seat, no gap
    ff.cyl("ct_edge", "steel", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        bistro_chair(cf)
    if umbrella:
        ff.cyl("umb_pole", "black", 0.0, 0.0, 73.0, 245.0, 2.2)   # foot buried 0.5 in the top: never floating
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
            ff.boxc("umb_panel", umbrella, cx, cy, 236.0, 132.0, 170.0, 2.0, yaw=a, pitch=-13.0)
        ff.cyl("umb_finial", "black", 0.0, 0.0, 243.0, 258.0, 3.5)
    bump("cafe tables")


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m: shaped body, glasshouse, wheels with rims, lit lamps."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)          # bonnet
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)                      # boot deck
    cf.box("car_glass", "car_glass", -25.0, 0.0, 77.5, 128.0, 230.0, 168.0)  # 0.5 into the body: no seat
    cf.box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    cf.box("car_grille", "black", 249.25, 0.0, 34.0, 52.0, 2.5, 120.0)        # backed on the nose, 0.5 proud
    for sy in (-1.0, 1.0):
        cf.box("car_mirror_arm", "black", 81.0, sy * 93.0, 77.5, 86.0, 6.0, 10.0)  # feet 0.5 into the door top
        cf.box("car_mirror", paint, 81.0, sy * 102.0, 80.0, 92.0, 8.0, 12.0)       # overlaps the arm
        cf.rod("car_exhaust", "steel", -251.0, sy * 60.0, 30.0, 6.0, 4.0, pitch=90.0)  # tips 4 cm past the tail
    cf.box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


def planter_shape(pf, rng, kind, s=1.0):
    """A lit planter built at the origin of an already grounded and claimed frame pf."""
    pf.box("planter_base", "plinth", 0.0, 0.0, -20.0, 14.0, 140.0 * s, 140.0 * s)
    pf.box("planter_base_cap", "plinth_cap", 0.0, 0.0, 13.5, 18.0, 146.0 * s, 146.0 * s)
    pf.box("planter_body", "planter", 0.0, 0.0, 17.5, 58.0, 120.0 * s, 120.0 * s)
    pf.box("planter_band", "vitrine_glow", 0.0, 0.0, 57.5, 61.5, 124.0 * s, 124.0 * s)   # glowing reveal
    pf.box("planter_lip", "stone_trim", 0.0, 0.0, 61.0, 74.0, 134.0 * s, 134.0 * s)
    pf.box("planter_soil", "soil", 0.0, 0.0, 68.0, 72.0, 108.0 * s, 108.0 * s)
    for sx in (-1.0, 1.0):
        pf.cyl("planter_lens", "bulb_warm", sx * 74.0 * s, 0.0, 0.0, 5.0, 4.0)
    top = 72.0
    if kind == 0:                       # clipped box ball
        pf.ell("planter_topiary", "box_leaf", 0.0, 0.0, top + 46.0, 50.0 * s, 50.0 * s, 46.0 * s)
    elif kind == 1:                     # cone topiary
        pf.cone("planter_topiary", "box_leaf", 0.0, 0.0, top - 6.0, top + 150.0 * s, 40.0 * s)
    elif kind == 2:                     # a slim ornamental tree
        pf.cyl("planter_trunk", "bark", 0.0, 0.0, top - 4.0, top + 96.0, 5.0)
        for k in range(4):
            a = k * 90.0 + 20.0
            dx, dy = rel(0.0, 0.0, a, 24.0, 0.0)
            pf.ell("planter_crown", "leaf", dx, dy, top + 150.0 + k * 10.0, 34.0, 34.0, 28.0)
    else:                               # flowers and a low shrub
        pf.ell("planter_shrub", "box_leaf", 0.0, 0.0, top + 22.0, 40.0, 40.0, 24.0)
        for k in range(8):
            a = k * 45.0 + rng.uniform(-12.0, 12.0)
            dx, dy = rel(0.0, 0.0, a, rng.uniform(10.0, 44.0), 0.0)
            pf.ell("planter_flower", "flower_white" if k % 2 else "flower_gold", dx, dy, top + 6.0,  # feet on the soil
                   8.0, 8.0, 6.0)


def lit_planter(b, clear, rng, f, lx, ly, what):
    """A lit planter on the ground at f(lx, ly): checked, claimed and built. True when placed."""
    pf = place_frame(b, clear, f, lx, ly, f.yaw, 80.0, 80.0, 300.0, what, max_slope=15.0)  # 300: tree crowns stay claimed
    if pf is None:
        return False
    planter_shape(pf, rng, rng.randrange(4))
    bump("lit planters")
    return True


def hedge_rail(pf, x0, x1, y0, y1):
    """A low stone kerb with a clipped hedge on top, from one corner of a rectangle to the other (a terrace rail)."""
    ln_x, ln_y = abs(x1 - x0), abs(y1 - y0)
    if ln_x >= ln_y:
        ly = (y0 + y1) / 2.0
        pf.box("rail_wall", "stone_light", (x0 + x1) / 2.0, ly, 0.0, 30.0, ln_x, 26.0)
        pf.box("rail_hedge", "box_leaf", (x0 + x1) / 2.0, ly, 29.5, 56.0, ln_x - 10.0, 30.0)  # 0.5 into the wall
    else:
        lx = (x0 + x1) / 2.0
        pf.box("rail_wall", "stone_light", lx, (y0 + y1) / 2.0, 0.0, 30.0, 26.0, ln_y)
        pf.box("rail_hedge", "box_leaf", lx, (y0 + y1) / 2.0, 29.5, 56.0, 30.0, ln_y - 10.0)  # 0.5 into the wall


def cafe_terrace(b, clear, rng, f, lx, ly, name, tag, what):
    """A cafe terrace: stone pad, planted rail (open at the street), bistro tables with umbrellas, a heater,
    a menu board and the cafe's name on a lit panel. True when placed."""
    tf = place_frame(b, clear, f, lx, ly, f.yaw, 330.0, 480.0, 340.0, what, max_slope=15.0)
    if tf is None:
        return False
    tf.box("ter_pad", "pavers_light", 0.0, 0.0, -20.0, 2.0, 650.0, 950.0)
    tf.box("ter_edge", "pavers_inlay", 300.0, 0.0, 1.5, 4.0, 60.0, 950.0)      # a band along the street edge
    hedge_rail(tf, -250.0, -250.0, -450.0, 450.0)
    hedge_rail(tf, -250.0, 250.0, 450.0, 450.0)
    hedge_rail(tf, -250.0, 250.0, -450.0, -450.0)
    for k, u in enumerate((-280.0, 0.0, 280.0)):
        tumb = rng.choice(("umbrella", "umbrella_navy", None))
        bistro_table(tf.sub(30.0, u, rng.choice((0.0, 180.0)), z=2.0), rng, chairs=rng.choice((2, 2, 3)),
                     umbrella=tumb)
    tf.cyl("heater_post", "black", -180.0, 380.0, 0.0, 205.0, 3.5)
    tf.cyl("heater_head", "black", -180.0, 380.0, 200.0, 224.0, 20.0)
    tf.cyl("heater_glow", "vitrine_glow", -180.0, 380.0, 206.0, 220.0, 20.6)  # a lit band proud of the head
    tf.cone("heater_cap", "black", -180.0, 380.0, 224.0, 238.0, 22.0)
    # menu board at the entrance, facing the street
    tf.box("menu_board", "black", 250.0, -380.0, 40.0, 130.0, 4.0, 70.0, yaw=-15.0)
    tf.box("menu_edge", "stone_trim", 252.0, -380.0, 38.0, 42.0, 5.0, 76.0, yaw=-15.0)
    legf = tf.sub(250.0, -380.0, -15.0)   # yawed with the board: both legs stand under it, never beside it
    legf.box("menu_leg", "black", 0.0, 30.0, 0.0, 44.0, 3.0, 3.0)    # tops 4 cm into the board, through its edge bar
    legf.box("menu_leg", "black", 0.0, -30.0, 0.0, 44.0, 3.0, 3.0)
    tf.text(f"menu_text_{tag}", "MENU", 254.0, -380.0, 88.0, 9.0, (255, 238, 212), yaw=-15.0)
    # the cafe name on a lit panel over the back rail
    for sy in (-1.0, 1.0):
        tf.cyl("cafe_sign_post", "black", -240.0, sy * 320.0, 0.0, 250.0, 3.5)
    tf.box("cafe_sign", "black", -240.0, 0.0, 200.0, 244.0, 5.0, 640.0)
    tf.box("cafe_sign_glow", "sign_warm", -237.5, 0.0, 206.0, 238.0, 1.0, 610.0)
    tf.text(f"cafe_text_{tag}", name, -235.0, 0.0, 222.0, 11.0, (255, 242, 220))
    bump("cafe terraces")


def valet_stand(b, clear, rng, f, lx, ly, what):
    """A valet station: stone podium with a lit VALET sign, bell, key cabinet, stanchions and rope, a house flag.
    True when placed (the waiting car is parked separately at the kerb)."""
    vf = place_frame(b, clear, f, lx, ly, f.yaw, 140.0, 130.0, 350.0, what, max_slope=12.0)
    if vf is None:
        return False
    vf.box("valet_pad", "pavers_inlay", 0.0, 0.0, -20.0, 2.0, 280.0, 260.0)
    vf.box("valet_desk", "stone", 40.0, 0.0, 0.0, 96.0, 90.0, 150.0)
    vf.box("valet_desk_top", "stone_trim", 40.0, 0.0, 95.5, 101.0, 96.0, 158.0)
    vf.box("valet_desk_glow", "vitrine_glow", 85.5, 0.0, 28.0, 32.0, 1.0, 120.0)     # on the front face, 0.5 proud
    vf.ell("valet_bell", "mullion_light", 40.0, 42.0, 105.5, 9.0, 9.0, 5.0)
    for sy in (-1.0, 1.0):
        vf.cyl("valet_sign_post", "steel", 10.0, sy * 82.0, 0.0, 300.0, 4.0)
    vf.box("valet_sign", "black", 10.0, 0.0, 218.0, 270.0, 9.0, 190.0)
    vf.box("valet_sign_glow", "sign_warm", 14.8, 0.0, 224.0, 264.0, 1.0, 176.0)
    vf.text(f"valet_text_{int(vf.ox)}_{int(vf.oy)}", "VALET", 16.0, 0.0, 244.0, 15.0, (255, 240, 214))
    # key cabinet behind the podium
    vf.box("valet_cab", "dark_metal", -70.0, -10.0, 0.0, 150.0, 40.0, 110.0)
    vf.box("valet_cab_top", "stone_trim", -70.0, -10.0, 149.5, 153.0, 44.0, 114.0)
    for i in range(4):
        for j in range(3):
            y = -14.0 + j * 32.0
            zb = 26.0 + i * 28.0
            vf.box("valet_hook", "mullion_light", -48.75, y, zb, zb + 2.0, 2.0, 6.0)  # back 0.25 into the cabinet face
            vf.box("valet_fob", "black", -48.75, y, zb - 8.0, zb + 1.0, 1.0, 5.0)      # inside the hook's slab, hangs below it
    # stanchions and a rope
    for sy in (-1.0, 1.0):
        vf.cyl("valet_stanchion", "steel", 105.0, sy * 95.0, 0.0, 96.0, 4.5)
        vf.ell("valet_stanchion_cap", "mullion_light", 105.0, sy * 95.0, 100.0, 7.0, 7.0, 6.0)
    vf.rod("valet_rope", "black", 105.0, 0.0, 88.0, 190.0, 1.2, roll=90.0)
    # house flag
    vf.cyl("valet_flag_pole", "steel", -110.0, 70.0, 0.0, 330.0, 3.0)
    vf.box("valet_flag", "black", -110.0, 105.0, 238.0, 312.0, 2.0, 64.0)
    vf.box("valet_flag_mark", "stone_trim", -108.5, 105.0, 266.0, 284.0, 2.0, 24.0)
    vf.light(f"valet_light_{int(vf.ox)}_{int(vf.oy)}", 20.0, 0.0, 300.0, 260.0, 600.0, (255, 216, 176))
    bump("valet stands")
    return True


def fashion_banner(b, clear, f, lx, ly, what):
    """A tall banner pole with a vertical black-and-white fashion banner (no brand, a geometric mark)."""
    bf = place_frame(b, clear, f, lx, ly, f.yaw, 30.0, 45.0, 620.0, what, max_slope=12.0)  # 45: the cloth spans y +-40
    if bf is None:
        return False
    bf.cyl("banner_base", "stone_light", 0.0, 0.0, -20.0, 8.0, 18.0)
    bf.cyl("banner_pole", "steel", 0.0, 0.0, 0.0, 600.0, 4.0)
    bf.ell("banner_finial", "mullion_light", 0.0, 0.0, 606.0, 6.0, 6.0, 8.0)
    bf.box("banner_cloth", "black", 4.5, 0.0, 180.0, 540.0, 2.0, 80.0)  # back 0.5 into the pole
    bf.box("banner_band", "stone_trim", 5.9, 0.0, 500.0, 516.0, 1.0, 80.0)  # backed on the cloth, 0.9 proud
    bf.box("banner_mark", "stone_trim", 5.9, 0.0, 330.0, 430.0, 1.0, 38.0)
    bf.box("banner_mark", "stone_trim", 5.9, -20.0, 360.0, 400.0, 1.0, 38.0)
    bf.box("banner_arm", "steel", 0.0, 0.0, 536.0, 540.0, 30.0, 3.0)
    bump("banners")
    return True


# ================================================================== runway plaza
def runway_plaza(b, clear, rng, block, house):
    """A runway show court in a boutique block's interior: catwalk, bleachers, trusses, backdrop, festoon,
    corner planters. True when the site was clear and the plaza built."""
    cx, cy = block_inner(block)
    fy = front_yaw(block)
    s = find_lot(clear, [(cx, cy)], 1800.0, 2600.0, 800.0, fy, f"runway plaza on {block}", slope=400.0)
    if s is None:
        return False
    f = site_frame(b, s)
    plinth(f, s)
    claim_site(clear, s, 10.0)
    # catwalk: a 2.4 m black platform, white inlay edge, LED skirt, steps at the entry (-y) end
    f.box("rw_body", "black", 0.0, 0.0, 0.0, 40.0, 240.0, 2000.0)
    f.box("rw_top", "black", 0.0, 0.0, 39.5, 45.0, 220.0, 1980.0)
    for sx in (-1.0, 1.0):
        f.box("rw_inlay", "stone_trim", sx * 104.0, 0.0, 44.8, 45.4, 12.0, 1980.0)
        f.box("rw_led", "crown_glow", sx * 120.5, 0.0, 20.0, 24.0, 1.0, 2000.0)  # backed on the face, 1 proud
    f.box("rw_end", "stone_trim", 0.0, 990.0, 44.8, 45.9, 220.0, 12.0)  # overlaps top and inlay, 0.5 proud
    for k in range(2):                      # two treads; the court floor is the third
        z = 45.0 - (k + 1) * 15.0
        f.box("rw_step", "stone_white", 0.0, -1000.0 - k * 34.0 - 17.0, 0.0, z, 220.0, 34.0)
    # backdrop with the house name, facing the seating (-y)
    for sx in (-1.0, 1.0):
        f.cyl("rw_bd_post", "steel", sx * 640.0, 1100.0, 0.0, 540.0, 6.0)
    # thin in y and wide in x like every other end piece: spans between its posts, faces the seating (-y)
    f.box("rw_bd_frame", "stone_white", 0.0, 1100.0, 80.0, 520.0, 1200.0, 8.0)
    f.box("rw_bd_glow", "crown_glow", 0.0, 1096.0, 110.0, 490.0, 1140.0, 1.0)  # backed on the frame, 0.5 proud
    f.box("rw_bd_band", "black", 0.0, 1095.5, 80.0, 130.0, 1160.0, 1.5)        # backed into the frame over the glow
    f.text(f"rw_name_{int(cx)}_{int(cy)}", house, 0.0, 1095.0, 330.0, 19.0, (255, 246, 230), yaw=-90.0)
    f.text(f"rw_sub_{int(cx)}_{int(cy)}", "S/S COLLECTION", 0.0, 1095.0, 180.0, 10.0, (255, 236, 206), yaw=-90.0)
    # trusses with spot heads, and festoon between them
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("rw_truss_post", "steel", sx * 260.0, sy * 1000.0, 0.0, 620.0, 5.0)
            f.box("rw_truss_foot", "black", sx * 260.0, sy * 1000.0, 0.0, 6.0, 36.0, 36.0)
        f.rod("rw_truss_beam", "steel", sx * 260.0, 0.0, 620.0, 2000.0, 4.0, roll=90.0)
        for k in range(-4, 5):
            f.box("rw_spot_body", "black", sx * 260.0, k * 220.0, 592.0, 617.0, 16.0, 24.0)  # up 1 cm into the beam
            f.box("rw_spot_lens", "bulb_warm", sx * 253.0, k * 220.0, 587.5, 592.5, 4.0, 12.0)  # 0.5 into the housing
    for k in range(-2, 3):
        p0, p1 = f.world(-260.0, k * 400.0), f.world(260.0, k * 400.0)
        festoon(b, p0[0], p0[1], s["base"] + 610.0, p1[0], p1[1], s["base"] + 610.0, sag=40.0, step=170.0)
    # bleachers both sides: three tiers with seat pads, a hedge screen behind
    for sx in (-1.0, 1.0):
        for t in range(3):
            z = (t + 1) * 35.0
            lx = sx * (360.0 + t * 120.0)
            f.box("rw_tier", "stone_white", lx, 0.0, 0.0, z, 120.0, 2000.0)
            f.box("rw_seat", "black", lx, 0.0, z - 0.5, z + 8.0, 104.0, 2000.0)  # 0.5 into the tier
            for k in range(5):
                f.box("rw_seat_pad", "chair", lx, -800.0 + k * 400.0, z + 7.5, z + 15.0, 96.0, 360.0)  # 0.5 into the seat
        f.box("rw_back_wall", "stone_white", sx * 690.0, 0.0, 0.0, 90.0, 20.0, 2020.0)
        f.box("rw_back_hedge", "box_leaf", sx * 690.0, 0.0, 89.5, 130.0, 28.0, 1980.0)  # 0.5 into the wall
        f.box("rw_end_wall", "stone_white", sx * 450.0, 1010.0, 0.0, 130.0, 240.0, 22.0)
        f.box("rw_end_wall", "stone_white", sx * 450.0, -1010.0, 0.0, 130.0, 240.0, 22.0)
    # entry portal behind the steps
    for sx in (-1.0, 1.0):
        f.cyl("rw_gate_post", "steel", sx * 400.0, -1200.0, 0.0, 300.0, 5.0)
    f.box("rw_gate_beam", "black", 0.0, -1200.0, 270.0, 300.0, 820.0, 8.0)
    f.text(f"rw_gate_{int(cx)}_{int(cy)}", "COUTURE COURT", 0.0, -1206.0, 285.0, 12.0, (255, 242, 220), yaw=-90.0)
    # corner planters
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            planter_shape(f.sub(sx * 750.0, sy * 1150.0), rng, rng.randrange(4), s=0.9)
    f.light("rw_light_a", 0.0, 0.0, 560.0, 900.0, 1800.0, (255, 238, 214))
    f.light("rw_light_b", 0.0, -900.0, 480.0, 600.0, 1300.0, (255, 226, 190))
    bump("runway plazas")
    log(f"runway plaza on {block}: catwalk, bleachers, trusses, backdrop {house}, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return True


# ================================================================== blocks
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def side_yaws(fy):
    return {"front": fy, "left": fy + 90.0, "back": fy + 180.0, "right": fy - 90.0}


def district_uses(blocks):
    """The same whole-block use split r3_fashion.py makes (same seeds), so this script knows which block is what."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses)), counts


def park_car(b, clear, rng, f, lx, ly, paint, what):
    """A luxury saloon parked in the parking lane at f(lx, ly), its long axis along the street. True when placed."""
    cf = Frame(b, *f.world(lx, ly), 0.0, f.yaw - 90.0)
    zs = []
    for ox in (-250.0, 250.0):
        for oy in (-90.0, 90.0):
            x, y = rel(cf.ox, cf.oy, cf.yaw, ox, oy)
            z = clear.ground(x, y)
            if z is None or abs(z - WATER_Z) <= WATER_TOL:
                log(f"skip {what}: no ground or water under a wheel")
                return False
            zs.append(z)
    if max(zs) - min(zs) > 12.0:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm under the car")
        return False
    z = max(zs) - 2.0
    x0, x1, y0, y1 = rect_bounds(cf.ox, cf.oy, 540.0, 240.0, cf.yaw)
    if not in_district(x0, x1, y0, y1):
        log(f"skip {what}: outside Fashion Row")
        return False
    if not clear.is_clear(x0, x1, y0, y1, z - 5.0, z + 150.0, margin=5.0, what=what):
        return False
    clear.claim(x0, x1, y0, y1, z - 5.0, z + 150.0)
    car(Frame(b, cf.ox, cf.oy, z, cf.yaw), 0.0, 0.0, 0.0, 0.0, paint)
    bump("kerb cars")
    return True


def dress_kerb(b, clear, rng, f, block, side):
    """Luxury cars parked along this side's kerb, a few per side, clear of crossings and the entrance."""
    entry = side == "front"
    paints = ("paint_nero", "paint_perla", "paint_argento", "paint_notte")
    n = 0
    for k in range(-3, 4):
        if n >= (3 if entry else 2):
            break
        u = k * 760.0 + rng.uniform(-50.0, 50.0)
        if entry and abs(u) < 950.0:
            continue
        if park_car(b, clear, rng, f, PARK_LANE, u, rng.choice(paints), f"kerb car {side} {block} {n + 1}"):
            n += 1


def dress_side(b, clear, rng, block, side, yaw, use):
    """One side of a block: valet at a flagship or hotel entrance, lit planters, a cafe terrace, kerb cars."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    entry = side == "front"
    if entry and use in ("flagship_store", "design_hotel"):
        u = rng.choice((-460.0, 460.0))
        if valet_stand(b, clear, rng, f, 4830.0, u, f"valet {side} {block}"):
            park_car(b, clear, rng, f, PARK_LANE, 0.0, rng.choice(("paint_nero", "paint_notte")),
                     f"valet car {block}")
    n = 0
    for k in range(-5, 6):
        if n >= 2:
            break
        u = k * 480.0 + rng.uniform(-35.0, 35.0)
        if entry and abs(u) < 760.0:
            continue
        if lit_planter(b, clear, rng, f, 3350.0, u, f"lit planter {side} {block}"):
            n += 1
    if side in ("front", "back"):
        for u in (rng.uniform(-2200.0, -1500.0), 0.0, rng.uniform(1500.0, 2200.0)):
            if entry and abs(u) < 1000.0:
                continue
            if cafe_terrace(b, clear, rng, f, 3800.0, u, next_cafe_name(), f"{block}_{side}",
                            f"cafe terrace {side} {block}"):
                break
    if entry or rng.random() < 0.2:
        u = rng.choice((-1.0, 1.0)) * rng.uniform(1200.0, 2600.0) if entry else rng.uniform(-2600.0, 2600.0)
        fashion_banner(b, clear, f, 4720.0, u, f"banner {side} {block}")
    dress_kerb(b, clear, rng, f, block, side)


def dress_block(b, clear, rng, block, use, runway=False):
    """One block: all four sides dressed, then the runway plaza (one boutique block) or a court cafe."""
    fy = front_yaw(block)
    sides = list(side_yaws(fy).items())
    rng.shuffle(sides)
    for side, yaw in sides:
        dress_side(b, clear, rng, block, side, yaw, use)
    if runway:
        runway_plaza(b, clear, rng, block, HOUSE_POOL.pop())
    elif use == "boutique_row":
        # the court behind the boutiques gets a cafe terrace of its own (there is no street wall gap here)
        f = Frame(b, *block_inner(block), 0.0, fy)
        if cafe_terrace(b, clear, rng, f, 0.0, 0.0, next_cafe_name(), f"{block}_court", f"court cafe {block}"):
            for sx in (-700.0, 700.0):
                lit_planter(b, clear, rng, f, sx, 700.0, f"court planter {block}")


# ------------------------------------------------------------------ names
class NamePool(list):
    """A kind's shuffled names that never run dry: after the hand-written list, names are made from NAME_STEMS and
    the kind's patterns (seeded, so a re-run names the same). `used` is shared, so no name repeats in the district."""

    def __init__(self, kind, names, used):
        super().__init__(names)
        self.kind, self.used = kind, used
        self.rng = random.Random(OP.seed(kind + "-life-names"))

    def __bool__(self):
        return True

    def pop(self, *a):
        while list.__len__(self):
            n = list.pop(self, *a)
            if n not in self.used:
                self.used.add(n)
                return n
        pats = NAME_PATTERNS.get(self.kind, ["{s} & {t}"])
        for k in range(1000):
            s, t = self.rng.sample(NAME_STEMS, 2)
            n = self.rng.choice(pats).format(s=s, t=t)
            if k >= 500:
                n = f"{n} No. {k - 498}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError(f"no free {self.kind} name")


CAFE_POOL = None
HOUSE_POOL = None


def next_cafe_name():
    return CAFE_POOL.pop()


# ------------------------------------------------------------------ run
def district_bounds():
    rs = [OP.block(bl) for bl in DP.theme_blocks(THEME)]
    return (min(r[0] for r in rs), max(r[1] for r in rs), min(r[2] for r in rs), max(r[3] for r in rs))


def run():
    global DISTRICT, CAFE_POOL, HOUSE_POOL
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    DISTRICT = district_bounds()
    log(f"Fashion Row district bounds: {DISTRICT}")
    used = set()
    CAFE_POOL = NamePool("cafe", list(NAMES["cafe"]), used)
    HOUSE_POOL = NamePool("runway", list(NAMES["runway"]), used)
    random.Random(OP.seed(THEME + "-life")).shuffle(CAFE_POOL)
    random.Random(OP.seed(THEME + "-runway")).shuffle(HOUSE_POOL)
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    uses, counts = district_uses(blocks)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    centre = DP.DISTRICTS[THEME]["centre"]
    boutique = [bl for bl in blocks if uses[bl] == "boutique_row"]
    runway_block = min(boutique, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                          block_inner(bl)[1] - centre[1])) if boutique else None
    log(f"runway plaza block: {runway_block}")
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        rng = random.Random(OP.seed(block) + 352)
        local = Batch()
        try:
            dress_block(local, clear, rng, block, uses[block], runway=(block == runway_block))
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({uses[block]}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{uses[block]} {block} (error)")
            continue
        batch.merge(local)
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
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
