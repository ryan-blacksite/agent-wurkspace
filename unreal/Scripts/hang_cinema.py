"""hang_cinema: hangout layer in the Cinema Quarter, ring 3 south (job 288 of the office swarm).

SWARM.md job table, row 288, word for word:
"| 288 | `hang_cinema` | Hangout layer (add-only): Cinema Quarter: a rooftop cocktail bar, cafe patios, an outdoor
screening lawn with loungers | `hcnx_` | `City/Hangout/Cinema` | 197, 263 (PC order) | open |"

SWARM.md, "**288 `hang_cinema`** (`hang_cinema.py`): Cinema Quarter: a rooftop cocktail bar, cafe patios, an
outdoor screening lawn with loungers.", word for word.

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", word for word (the parts that bind this job):
"Rules for every hangout job:
- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find
  space with `city_clear.Clearance(own_prefix="<prefix>")`: empty lots, plaza edges, wide sidewalks (keep at least
  3 m of clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line
  and the River Walk walkways. A district with no room logs that and ends cleanly.
- **Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
  dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
  shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit
  name sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine
  cubes, no people, no real brands, no browns on facades.
- **Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free
  roof at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and
  hatches, and put a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area).
- Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
  view. Log each place and where it went.
- Self-review passes per `RULES.md` before handing in. No final pass (Ryan's hold)."

Ryan's utopia rule (top of SWARM.md, Dec 13), in short: the city is a utopia loaded with places to hang out and talk,
added on top of what is built; never tear out, move or swap a built building for it.

What it builds (label prefix hcnx_, folder City/Hangout/Cinema; engine shapes and existing materials only, no new
assets, nothing hidden, nothing removed but its own hcnx_ actors). All on the Cinema Quarter blocks
(district_plan.theme_blocks("cinema"): outskirts_plan "cinema", columns A-D, rows S9-S10, eight 90 m blocks).
Every place is found at run time: candidate spots inside a block are generated on a lattice that keeps each
footprint at least 12 m inside the block line (so streets, sidewalks and the 3 m walking width stay clear), each
spot is checked with city_clear.Clearance (ground traced, slope limited, footprint and full height clear) and
claimed before the next place is searched. In order:
  1. an outdoor screening lawn (the largest clear ground, tried at three sizes down to 24 x 18 m): a real grass
     lawn on a stone plinth with a paved apron, a framed screen wall with a glowing face and the place's name on
     its top beam, rows of loungers facing the screen with side tables, a projector booth with a lit lens at the
     back, a snack kiosk, planter beds along the sides, festoon poles and string lights over the lawn.
  2. two cinema lounge bars (tried at two sizes): a finned bar counter with stone top and footrail, a back-bar
     with three bottle shelves under a slatted pergola, stools, a fire-pit lounge, bistro tables, planters and
     string lights, the name lit on the pergola beam.
  3. three cafe patios: a pergola coffee counter with espresso machine, pastry case and cup shelves, bistro
     tables with umbrellas, planters, string lights and the name on the pergola beam.
  4. a premiere terrace: a bulb-edged marquee canopy on slim posts with sofas and a drinks counter under it, lit
     poster cases on planter bases at the front corners, bistro tables, string lights and the name on the fascia.
  5. up to two rooftop places (flat roofs at least 15 m up and 12 m x 12 m, found with Clearance.ground() traces
     the way city_rooftops.py does, the deck box checked with a 4 m margin so it stays clear of rooftop plant,
     stairs and hatches): a rooftop cocktail bar and a rooftop screening lounge, each with a paver deck, glass
     rail with one access gap, planting, string lights and a lit name sign. Never on Ryan's tower (protected
     area; the quarter is far south of it).
A place whose spot cannot be found is logged and skipped; a district with no room ends cleanly.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hcnx_, and nothing else. It never
  moves, rotates, rescales, re-materials, hides or deletes any actor it did not make. Its "Removes" is nothing and
  it hides nothing.
- Every footprint passes Clearance.is_clear(...) before placement (footprint, plinth rim and full height, at the
  place's real yaw) and is claimed after. Ground comes from Clearance.ground(). A spot with no ground, ground that
  varies more than the place's slope limit, or anything in the way is skipped and logged.
- Every ground place sits on a stone plinth from under the lowest ground of its footprint and rim to a base above
  the highest, with entrance steps down at the back face when the ground falls away; everything inside a plinth
  stands on it. Roof decks sit 0.5 cm above the roof slab they touch; no two new surfaces share a height over the
  same ground.
- Every piece stays inside its block, at least 12 m inside the block line, so streets, sidewalks, crossings, doors
  and the tram line are never touched.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part and material). Lights cast no
  shadows. No people, no real brands, no browns: whites, light greys, glass, brushed and black metal, brass trim;
  colour only in fabric, cushions, bottles and flowers, and the lawn.
- A place whose builder fails is logged with its traceback and its queued pieces are dropped; other places build.

Run in the live editor (PC session only, after jobs 197 and 263 in the PC order):
    py "Scripts/hang_cinema.py"
Log: hang_cinema.txt next to this script.

Photoreal pass (job pass_hang_cinema, different family from the hang_cinema author): edits this script in
place, same prefix and folder, every place kept where it was unless the note below says moved. Bug fixes:
the third lounger row on the two smaller lawns stood past the apron on bare cap (rows adapt to the lawn size and sit at lawn/apron height); the lounge pergola's back and side
posts stood outside the paving (paving grown, pergola narrowed to land on it); the cafe sofa pair sat half off the
paving edge (moved in); the poster cases were solid dark slabs with the glow and art buried inside (rebuilt as a
back panel with a proud lightbox and applied art film); the cafe/lounge/rooftop name boards floated 3 cm off their
beams (mounts set 3 cm deeper, backs flush); the back-bar light strip floated 7 cm under the top (raised to 1 cm
under it); the premiere bench faced the street (turned to the marquee); the cafe/lounge clearance heights did not
cover the festoon pole tops (360/380 raised to 400); the roof claim/check (360) did not cover the pole tops (420).
Upgrades to the photoreal bar: a base shoe under every glass rail (was an open slit); deck edge trims on all four
roof deck sides (was two); a warm light strip under every bar counter front edge; speaker stacks flanking the
screen on the screening lawn; marquee lettering set onto the fascia face. No footprint moved between blocks, no
other job's actors touched, nothing hidden, re-run safe.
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

P = "hcnx_"
FOLDER = "City/Hangout/Cinema"
THEME = "cinema"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first (each path checked under unreal/Content/). A key with no loadable
# path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "stone_cream": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth": [SF + "MI_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "deck": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "fire": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "table_top": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "awning_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "awning_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_AwningTeal"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "palm_bark": ["/Game/Materials/Exterior/M_Ext_PalmBark", LX + "MI_Lifex_BarkDark"],
    "palm_ring": [LX + "MI_Lifex_BarkDark", "/Game/Materials/Exterior/M_Ext_PalmBark"],
    "frond": [LX + "M_Lifex_LeafA", LX + "M_Lifex_LeafB"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "white_panel": ["/Game/City/Plazas/M_PLZ_White", "/Game/City/Rooftops/M_Roof_White"],
    "linen_chalk": ["/Game/Art/Gallery/Materials/MI_Linen_chalk", "/Game/City/Furniture/M_Furn_White"],
    "linen_navy": ["/Game/Art/Gallery/Materials/MI_Linen_navy", LX + "M_Lifex_UmbNavy"],
    "linen_sage": ["/Game/Art/Gallery/Materials/MI_Linen_sage", LX + "M_Lifex_UmbSage"],
    "linen_teal": ["/Game/Art/Gallery/Materials/MI_Linen_teal", LX + "M_Lifex_AwningTeal"],
    "bottle_amber": [LX + "M_Lifex_FruitYellow", "/Game/City/Signage/M_SGN_GlowWarm"],
    "bottle_green": [LX + "M_Lifex_FruitGreen", LX + "M_Lifex_LeafA"],
    "bottle_clear": [SF + "MI_SF_Panel_upper", "/Game/City/Shops/M_SHOP_WarmGlass"],
    "screen": ["/Game/City/Rooftops/M_Roof_White", "/Game/City/Plazas/M_PLZ_White"],
    "screen_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
}

SOFA = ("linen_chalk", "linen_navy", "linen_sage", "linen_teal")
NAMES = {
    "screen": ["Moonlight Screening Lawn", "The Starlight Lawn Cinema"],
    "cafe": ["Caffe Lumiere Patio", "The Projector Room Cafe", "Reel & Rye Patio", "Take Five Terrace"],
    "lounge": ["The Silver Reel Lounge", "Velvet Screen Bar", "The Marquee Lounge"],
    "premiere": ["Opening Night Terrace", "Starlight Premiere Patio"],
    "roofbar": ["The Marquee Sky Bar"],
    "roofscreen": ["Azure Screen Lounge"],
}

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
INSET = 1200.0         # every footprint stays this far inside its block line (sidewalk + walking width clear)
ROOF_DECK = (1500.0, 1300.0)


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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "neon", "screen")   # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A place builds into its own Batch, merged only if it succeeds."""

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


# ------------------------------------------------------------------ ground, sites, plinths
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def half_extents(w, d, yaw):
    r = math.radians(yaw)
    return (abs(math.cos(r)) * w + abs(math.sin(r)) * d) / 2.0, (abs(math.sin(r)) * w + abs(math.cos(r)) * d) / 2.0


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=4):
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


def find_site(clear, spots, w, d, h, what, slope, max_tries):
    """The first spot (cx, cy, yaw, block) where a w x d footprint (turned yaw) and its plinth rim stand on ground
    that varies by no more than slope and nothing is in the way up to h above the base. None (logged) if none of
    the first max_tries spots fits."""
    reasons = {}
    tries = 0
    for (cx, cy, yaw, block) in spots:
        if tries >= max_tries:
            break
        tries += 1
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
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h,
                        "yaw": yaw, "block": block}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
    log(f"skip {what}: tried {tries} spots: {detail}")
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


def entrance_steps(f, clear, s, what="entrance steps"):
    """Steps from the back (-x) plinth edge down to the ground behind, when the base stands more than 25 cm above
    it. Treads 34 cm deep, risers up to 17 cm; the flight's box is checked clear and claimed first."""
    edge = -(s["w"] / 2.0 + RIM)
    wx, wy = f.world(edge - 150.0, 0.0)
    gz = clear.ground(wx, wy)
    if gz is None:
        log(f"  {what}: no ground behind the plinth, not joined")
        return 0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 30:
        log(f"  {what}: ground falls {drop:.0f} cm behind, more than 30 risers; not joined, skipped")
        SKIPPED.append(what)
        return 0
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    zlo = gz
    for k in range(5):
        x, y = f.world(edge - run * k / 4.0 - 40.0, 0.0)
        g = clear.ground(x, y)
        if g is not None:
            zlo = min(zlo, g)
    cx, cy = f.world(edge - run / 2.0 - 2.0, 0.0)
    x0, x1, y0, y1 = rect_bounds(cx, cy, run + 40.0, 220.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, zlo - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base; the last one is the ground
        lx = edge - 34.0 * k - 17.0
        f.box("step", "plinth_cap", lx, 0.0, zlo - s["base"] - 30.0, -rise * (k + 1), 34.0, 180.0)
    clear.claim(x0, x1, y0, y1, zlo - 30.0, s["base"])
    bump("step flights")
    return n


def gen_spots(blocks, w, d, kind):
    """Candidate centres (cx, cy, yaw, block) inside each block for a w x d footprint, on a 6 m lattice, keeping
    the footprint and its plinth rim at least INSET inside the block line. The front (+x local) faces the nearest
    block edge. Sorted by the kind's preference (corner-nearest for cafes, most interior otherwise), with a seeded
    shuffle breaking ties, so a re-run picks the same spots."""
    rng = random.Random(OP.seed("hang_cinema-" + kind))
    spots = []
    step = 600.0
    for block in blocks:
        x0, x1, y0, y1 = OP.block(block)
        reach = max(w, d) / 2.0 + RIM + INSET
        cx = x0 + reach
        while cx <= x1 - reach:
            cy = y0 + reach
            while cy <= y1 - reach:
                edges = ((x1 - cx, 0.0), (y1 - cy, 90.0), (cx - x0, 180.0), (cy - y0, 270.0))   # east, north, west, south
                edge_dist, yaw = min(edges)
                hx, hy = half_extents(w + 2 * RIM, d + 2 * RIM, yaw)
                if cx - hx >= x0 + INSET and cx + hx <= x1 - INSET and cy - hy >= y0 + INSET and cy + hy <= y1 - INSET:
                    corner_dist = min(math.hypot(cx - px, cy - py)
                                      for px in (x0, x1) for py in (y0, y1))
                    spots.append((cx, cy, yaw, block, edge_dist, corner_dist, rng.random()))
                cy += step
            cx += step
    if kind in ("cafe", "premiere"):
        spots.sort(key=lambda s: (int(s[5] // 1200.0), s[6]))
    else:                                   # screen and lounge: most interior first
        spots.sort(key=lambda s: (-int(s[4] // 1200.0), s[6]))
    return [(s[0], s[1], s[2], s[3]) for s in spots]


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A small street or garden tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0 + rng.uniform(-8, 8))
    crown = h * 0.33
    for i in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        zc = z0 + h * rng.uniform(0.62, 0.9)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, zc, s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, -1.0, 1.5, 150.0, 150.0)
    bump("trees")


def palm(f, rng, lx, ly, z0, h, uplight=True):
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
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 70.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge. The length runs along local x."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats (their own batch key), cast end frames. Faces local -x."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "steel", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "steel", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def bistro_set(f, rng, lx, ly, z0, umbrella_mk="umbrella", chairs=2, yaw0=0.0):
    """A round cafe table with bistro chairs facing it and, if umbrella_mk, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = yaw0 + k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella_mk:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella_mk, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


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


def coffee_table(f, lx, ly, z0, yaw):
    """A low stone coffee table, 120 x 60, 38 cm high. Its long side runs along local x."""
    tf = f.sub(lx, ly, yaw, z0)
    tf.box("ctop", "table_top", 0.0, 0.0, 34.0, 38.0, 120.0, 60.0)
    for dx in (-48.0, 48.0):
        for dy in (-20.0, 20.0):
            tf.box("ctable_leg", "black", dx, dy, 0.0, 34.0, 5.0, 5.0)
    bump("coffee tables")


def side_table(f, lx, ly, z0, r=28.0, h=52.0):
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
    """A row of back-bar bottles on a shelf along ly: small cylinders in amber, green and clear glass, steel necks."""
    mats = ("bottle_amber", "bottle_green", "bottle_clear")
    for i in range(n):
        u = -width / 2.0 + width * (i + 0.5) / n + rng.uniform(-4.0, 4.0)
        f.cyl("bottle", mats[i % 3], lx, ly + u, z0, z0 + 26.0, 4.2)
        f.cyl("bottle_neck", "steel", lx, ly + u, z0 + 26.0, z0 + 33.0, 1.6)
    bump("bottles", n)


def bar_counter(f, cx, cy, width, z0):
    """A bar counter running along local y at (cx, cy), served from +x: dark-metals body with vertical fins proud
    of the front (+x) face, a stone top overhanging both faces, a steel footrail."""
    f.box("bar_body", "dark_metal", cx, cy, z0, z0 + 104.0, 68.0, width)
    f.box("bar_kick", "black", cx, cy, z0, z0 + 10.0, 58.0, width - 12.0)
    y = cy - width / 2.0 + 22.0
    while y <= cy + width / 2.0 - 22.0:
        f.box("bar_fin", "steel", cx + 36.0, y, z0 + 12.0, z0 + 98.0, 5.0, 5.0)
        y += 17.0
    f.box("bar_top", "stone_cream", cx, cy, z0 + 104.0, z0 + 112.0, 92.0, width + 12.0)
    f.box("bar_glowline", "glow_warm", cx + 35.0, cy, z0 + 90.0, z0 + 94.0, 2.0, width - 20.0)
    f.rod("bar_footrail", "steel", cx + 56.0, cy, z0 + 26.0, width - 80.0, 3.0, roll=90.0)
    bump("bar counters")


def back_bar(f, rng, cx, cy, width, z0):
    """A back-bar unit running along local y at (cx, cy), front facing +x: end panels, back panel, top, three
    bottle shelves with lit bottles and a warm strip under the top."""
    for sy in (-1.0, 1.0):
        f.box("back_end", "dark_metal", cx, cy + sy * (width / 2.0 - 6.0), z0, z0 + 212.0, 40.0, 12.0)
    f.box("back_panel", "dark_metal", cx - 17.0, cy, z0, z0 + 212.0, 6.0, width)
    f.box("back_top", "dark_metal", cx, cy, z0 + 206.0, z0 + 214.0, 44.0, width + 4.0)
    f.box("back_strip", "glow_warm", cx + 17.0, cy, z0 + 202.0, z0 + 205.0, 3.0, width - 20.0)
    for sz in (62.0, 112.0, 162.0):
        f.box("back_shelf", "black", cx, cy, z0 + sz, z0 + sz + 4.0, 34.0, width - 16.0)
        bottles(f, rng, cx, cy, z0 + sz + 4.0, width - 60.0, max(5, int(width // 75.0)))
    bump("back bars")


def pergola(f, x0, x1, y0, y1, z0, h=290.0):
    """A slatted pergola over the rectangle x0..x1, y0..y1 at deck z0: four posts, edge beams and slats across
    the short direction with gaps between."""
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
    """A festoon string between two points (lx, ly, z) in frame f: short wire segments on a sagging curve and a
    warm globe bulb every other joint."""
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


def bollard(f, lx, ly, z0):
    """A black path bollard with a glowing head band."""
    f.cyl("bollard", "black", lx, ly, z0 - 1.0, z0 + 70.0, 9.0)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + 70.0, z0 + 84.0, 9.0)
    f.cyl("bollard_cap", "black", lx, ly, z0 + 84.0, z0 + 90.0, 10.0)
    bump("bollards")


def fire_pit(f, rng, lx, ly, z0):
    """A round stone fire pit with a warm glow and four low sofas round it, backs outward, facing the fire."""
    f.cyl("firepit", "stone_white", lx, ly, z0, z0 + 40.0, 70.0)
    f.cyl("firepit_glow", "fire", lx, ly, z0 + 40.0, z0 + 44.0, 48.0)
    f.light("fire_light", lx, ly, z0 + 95.0, 260.0, 520.0, (255, 170, 110))
    for k in range(4):
        a = k * 90.0 + 45.0
        sx, sy = rel(lx, ly, a, 215.0, 0.0)
        sofa(f, sx, sy, z0, a + 180.0, rng.choice(SOFA), width=190.0)
    bump("fire pits")


def lounger(f, lx, ly, z0, yaw, mk):
    """A sun lounger: a low white frame, a cushion with a raised back, facing local +x of its turn."""
    lf = f.sub(lx, ly, yaw, z0)
    lf.box("lounger_frame", "white_panel", 0.0, 0.0, 18.0, 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            lf.box("lounger_leg", "steel", dx, dy, 0.0, 18.0, 4.0, 4.0)
    lf.box("lounger_cushion", mk, 25.0, 0.0, 30.0, 38.0, 130.0, 64.0)
    lf.boxc("lounger_back", mk, -62.0, 0.0, 52.0, 60.0, 64.0, 8.0, pitch=40.0)
    bump("loungers")


def glass_rail(f, lx0, lx1, ly0, ly1, z0, gap=None):
    """A glass panel rail with a dark base shoe, glass panels and a steel top rail along one straight edge
    from (lx0, ly0) to (lx1, ly1) at deck z0. gap, if given, is (lo, hi) along the edge's length to leave open
    (an entrance or roof access)."""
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
        f.boxc("rail_shoe", "dark_metal", mx, my, z0 + 5.0, seg_len, 8.0, 10.0, yaw=yaw)
        f.boxc("rail_glass", "glass", mx, my, z0 + 57.0, seg_len, 3.0, 104.0, yaw=yaw)
        f.boxc("rail_top", "steel", mx, my, z0 + 112.0, seg_len, 7.0, 6.0, yaw=yaw)
        np_ = max(2, int(seg_len // 450.0) + 1)
        for i in range(np_):
            t = a + seg_len * i / (np_ - 1.0)
            px, py = lx0 + (lx1 - lx0) * t / length, ly0 + (ly1 - ly0) * t / length
            f.cyl("rail_post", "steel", px, py, z0, z0 + 112.0, 3.5)
    bump("glass rail runs")


def name_sign(f, label, name, lx, ly, z0, z1, width, size=44.0, board_mk="dark_metal", facing_yaw=0.0):
    """A lit name board on a fascia facing local +x (turned facing_yaw more): a dark board with a brass edge and
    light lettering. lx, ly is the face it mounts on; z0..z1 are frame-local heights (the sub-frame keeps z 0)."""
    sf = f.sub(lx, ly, yaw=facing_yaw)
    sf.box(label + "_board", board_mk, 6.0, 0.0, z0, z1, 6.0, width)
    sf.box(label + "_edge", "brass", 10.0, 0.0, z1 - 2.0, z1, 3.0, width)
    sf.text(label + "_text", name, 12.0, 0.0, (z0 + z1) / 2.0, size, (255, 238, 205))
    bump("name signs")


def screen_wall(f, cx, cy, z0, width, height, name=None):
    """An outdoor screen wall at (cx, cy) facing local -x (the audience side): two posts, a top beam, diagonal
    braces, a dark frame and a glowing white face inset from it. The name, if given, goes on the top beam facing
    the audience."""
    for sy in (-1.0, 1.0):
        py = cy + sy * (width / 2.0 - 60.0)
        f.box("screen_post", "dark_metal", cx, py, z0, z0 + height, 34.0, 34.0)
        f.box("screen_foot", "dark_metal", cx, py, z0, z0 + 24.0, 170.0, 90.0)
        # diagonal brace from the post (upper, at the post face) down-back to the ground behind the screen
        top_z = z0 + height * 0.62
        foot_x = cx + 250.0
        bln = math.hypot(foot_x - cx, top_z - z0)
        bpitch = -math.degrees(math.atan2(top_z - z0, foot_x - cx))
        f.boxc("screen_brace", "dark_metal", (cx + foot_x) / 2.0, py, (top_z + z0) / 2.0, bln, 14.0, 14.0, pitch=bpitch)
    f.box("screen_beam", "dark_metal", cx, cy, z0 + height - 26.0, z0 + height, 30.0, width)
    f.box("screen_frame", "black", cx - 4.0, cy, z0 + 110.0, z0 + height - 30.0, 14.0, width - 60.0)
    f.box("screen_face", "screen", cx - 13.0, cy, z0 + 130.0, z0 + height - 50.0, 4.0, width - 110.0)
    # (no glow slab: an opaque box behind the face could never be seen; the face itself is the lit surface)
    if name:
        pw = min(width - 200.0, 900.0)
        sz = max(30.0, min(52.0, (pw - 24.0) / max(1, len(name) * 0.55)))
        name_sign(f, "screen_name", name, cx - 12.0, cy, z0 + height - 64.0, z0 + height - 8.0,
                  pw, size=sz, facing_yaw=180.0)
    f.light("screen_light", cx - 260.0, cy, z0 + height - 160.0, 420.0, 1400.0, (230, 240, 255))
    bump("screen walls")


# ------------------------------------------------------------------ ground places
def build_screen_lawn(b, clear, s, rng, name):
    """An outdoor screening lawn on its plinth (site w = depth front-to-back, screen at the front +x, entrance at
    the back -x): grass lawn with a paved apron at the screen, lounger rows facing the screen, a projector booth,
    a snack kiosk, planter beds, festoon string lights and the name on the screen beam."""
    f = site_frame(b, s)
    plinth(f, s)
    entrance_steps(f, clear, s, "screening lawn steps")
    w, d = s["w"], s["d"]
    lawn_x1 = w / 2.0 - 850.0
    f.box("lawn", "lawn", (-w / 2.0 + 250.0 + lawn_x1) / 2.0, 0.0, 0.5, 6.0, lawn_x1 - (-w / 2.0 + 250.0), d - 500.0)
    f.box("apron", "pavers", (lawn_x1 + w / 2.0 - 200.0) / 2.0, 0.0, 0.5, 5.0,
          (w / 2.0 - 200.0) - lawn_x1, d - 500.0)
    screen_wall(f, w / 2.0 - 420.0, 0.0, 5.0, min(d - 500.0, 2100.0), 640.0, name)
    # speaker stacks flanking the screen, standing on the apron (top 5.0): a planter base, a dark cab, two
    # driver rings with steel rims facing the audience (-x)
    spk_w = min(d - 500.0, 2100.0)
    for sy in (-1.0, 1.0):
        py = sy * (spk_w / 2.0 - 150.0)
        px = w / 2.0 - 420.0
        f.box("speaker_base", "planter", px, py, 5.0, 45.0, 90.0, 90.0)
        f.box("speaker_cab", "black", px, py, 45.0, 200.0, 70.0, 70.0)
        for dz, dr in ((150.0, 26.0), (95.0, 20.0)):
            f.rod("speaker_ring", "black", px - 36.0, py, dz, 8.0, dr, yaw=0.0, pitch=90.0)
            f.rod("speaker_rim", "steel", px - 40.0, py, dz, 3.0, dr + 2.0, yaw=0.0, pitch=90.0)
    # projector booth at the back centre, lens facing the screen (+x)
    bx = -w / 2.0 + 480.0
    f.box("proj_booth", "dark_metal", bx, 0.0, 0.5, 250.0, 280.0, 440.0)
    f.box("proj_roof", "black", bx, 0.0, 250.0, 272.0, 320.0, 480.0)
    f.box("proj_lens", "glow_warm", bx + 143.0, 0.0, 150.0, 210.0, 4.0, 120.0)
    f.box("proj_window", "glass", bx + 143.0, 0.0, 88.0, 140.0, 4.0, 260.0)
    f.light("proj_light", bx + 60.0, 0.0, 300.0, 180.0, 800.0)
    # lounger rows facing the screen: two rows on the smaller lawns, three where the lawn fits them. A row
    # on the grass sits at lawn height (6.0), a row past the lawn edge on the apron (5.0); nothing stands on the
    # bare cap.
    rows = 3 if w >= 2900.0 else 2
    lx0 = -w / 2.0 + 1150.0 if rows == 3 else -w / 2.0 + 950.0
    cols = max(2, int((d - 1300.0) // 430.0) + 1)
    for r in range(rows):
        lx = lx0 + r * 720.0
        rz = 6.0 if lx <= lawn_x1 - 100.0 else 5.0
        for c in range(cols):
            ly = -d / 2.0 + 650.0 + c * 430.0 + r * 60.0
            lounger(f, lx, ly, rz, 0.0, rng.choice(SOFA))
        side_table(f, lx, -d / 2.0 + 430.0, rz)
        side_table(f, lx, d / 2.0 - 430.0, rz)
    # snack kiosk at the back-left corner: counter, canopy on four posts, popcorn machine, sign
    kx, ky = -w / 2.0 + 420.0, -d / 2.0 + 430.0
    f.box("kiosk_counter", "stone_cream", kx, ky, 0.5, 104.0, 150.0, 420.0)
    f.box("kiosk_top", "table_top", kx, ky, 104.0, 112.0, 176.0, 446.0)
    for dx in (-80.0, 80.0):
        for dy in (-210.0, 210.0):
            f.box("kiosk_post", "dark_metal", kx + dx, ky + dy, 0.5, 260.0, 10.0, 10.0)
    f.box("kiosk_roof", "awning_navy", kx, ky, 260.0, 270.0, 230.0, 500.0)
    f.box("popcorn", "steel", kx - 30.0, ky - 120.0, 112.0, 162.0, 54.0, 70.0)
    f.box("popcorn_glass", "glow_warm", kx - 30.0, ky - 120.0, 118.0, 156.0, 58.0, 60.0)
    f.box("kiosk_sign", "dark_metal", kx + 88.0, ky, 218.0, 258.0, 5.0, 380.0)
    f.text("kiosk_text", "SNACKS", kx + 94.0, ky, 238.0, 36.0, (255, 238, 205))
    f.light("kiosk_light", kx + 40.0, ky, 230.0, 220.0, 700.0)
    # planter beds along both sides, festoon poles at the lawn corners and strings over the audience
    bed_len = w - 1400.0
    for sy in (-1.0, 1.0):
        planter_bed(f, rng, -100.0, sy * (d / 2.0 - 210.0), 0.5, bed_len, 150.0)
    poles = []
    for px in (-w / 2.0 + 950.0, lawn_x1 - 150.0):
        for py in (-d / 2.0 + 350.0, d / 2.0 - 350.0):
            poles.append(festoon_pole(f, px, py, 6.0))
    string_lights(f, poles[0], poles[3], sag=70.0)
    string_lights(f, poles[1], poles[2], sag=70.0)
    string_lights(f, poles[0], poles[1], sag=60.0)
    string_lights(f, poles[2], poles[3], sag=60.0)
    # two palms in stone planters flanking the screen apron, the planters standing on the lawn (top 6.0)
    for sy in (-1.0, 1.0):
        px_, py_ = lawn_x1 - 500.0, sy * (d / 2.0 - 430.0)
        f.box("palm_planter", "planter", px_, py_, 6.0, 54.0, 130.0, 130.0)
        f.box("palm_soil", "soil", px_, py_, 48.0, 56.0, 112.0, 112.0)
        palm(f, rng, px_, py_, 56.0, 620.0)
    for by in (-300.0, 0.0, 300.0):
        bollard(f, -w / 2.0 - 60.0, by, 0.5)
    bump("screening lawns")
    log(f"  screening lawn '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


def build_cafe_patio(b, clear, s, rng, name):
    """A cafe patio on its plinth (pergola at the back -x, patio at the front +x): a pergola coffee counter with
    espresso machine and pastry case, bistro tables with umbrellas, a sofa cluster (or bench on the smallest
    size), a small tree, planters, string lights and the name on the pergola beam."""
    f = site_frame(b, s)
    plinth(f, s)
    entrance_steps(f, clear, s, "cafe patio steps")
    w, d = s["w"], s["d"]
    f.box("patio_pave", "pavers", 0.0, 0.0, 0.5, 5.0, w - 200.0, d - 200.0)
    # pergola over the back half, coffee counter under it facing +x
    px0, px1 = -w / 2.0 + 200.0, -w / 2.0 + 200.0 + min(750.0, w * 0.45)
    py0, py1 = -d / 2.0 + 250.0, d / 2.0 - 250.0
    pergola(f, px0, px1, py0, py1, 5.0, h=300.0)
    name_sign(f, "cafe_name", name, px1 - 2.0, 0.0, 248.0, 302.0, min(d - 500.0, 900.0), size=42.0)
    f.box("cafe_counter", "stone_cream", px0 + 180.0, 0.0, 5.0, 109.0, 62.0, d - 640.0)
    f.box("cafe_counter_top", "table_top", px0 + 180.0, 0.0, 109.0, 117.0, 78.0, d - 610.0)
    f.box("espresso", "steel", px0 + 165.0, -d / 4.0, 117.0, 157.0, 46.0, 90.0)
    for dy in (-24.0, 0.0, 24.0):
        f.cyl("espresso_knob", "black", px0 + 165.0, -d / 4.0 + dy, 157.0, 163.0, 4.0)
    f.box("pastry_case", "glass", px0 + 185.0, d / 4.0, 117.0, 147.0, 40.0, 120.0)
    f.box("pastry_shelf", "table_top", px0 + 185.0, d / 4.0, 123.0, 126.0, 34.0, 110.0)
    # back shelf unit behind the counter with cup rows
    sx = px0 + 60.0
    for sy in (-1.0, 1.0):
        f.box("cup_post", "dark_metal", sx, sy * (d / 2.0 - 420.0), 5.0, 205.0, 30.0, 8.0)
    for k in range(2):
        f.box("cup_shelf", "dark_metal", sx, 0.0, 120.0 + k * 55.0, 124.0 + k * 55.0, 34.0, d - 840.0)
        for i in range(5):
            f.cyl("cup", "white_panel", sx, -(d - 840.0) / 2.0 + 40.0 + i * ((d - 920.0) / 4.0 if d > 920.0 else 40.0),
                  124.0 + k * 55.0, 136.0 + k * 55.0, 6.0)
    for ly in (-d / 4.0, 0.0, d / 4.0):
        f.cyl("pendant_rod", "black", px0 + 300.0, ly, 255.0, 300.0, 2.0)
        f.ell("pendant_globe", "bulb", px0 + 300.0, ly, 243.0, 10.0, 10.0, 12.0)
    f.light("cafe_light", px0 + 300.0, 0.0, 235.0, 500.0, 800.0)
    # patio: bistro tables with umbrellas in the front half; a sofa cluster on the big sizes, a bench on the small
    umb = ("umbrella", "awning_teal", "awning_navy")
    tx = px1 + 300.0
    for i, ty in enumerate((-d / 2.0 + 450.0, d / 2.0 - 450.0)):
        bistro_set(f, rng, tx, ty, 5.0, umbrella_mk=umb[i % 2], chairs=2, yaw0=rng.uniform(0.0, 90.0))
    if w >= 1600.0:
        sofa(f, w / 2.0 - 230.0, -d / 2.0 + 400.0, 5.0, 90.0, rng.choice(SOFA), width=190.0)
        coffee_table(f, w / 2.0 - 230.0, -d / 2.0 + 530.0, 5.0, 90.0)
        tree(f, rng, w / 2.0 - 320.0, 0.0, 5.0, 520.0)
    else:
        bench(f, w / 2.0 - 350.0, 0.0, 5.0, 0.0)
        tree(f, rng, tx - 550.0, -(d / 2.0 - 330.0), 5.0, 520.0)
    # side beds run along the patio's right half, right-aligned inside the paving with 200 cm to spare
    blen = min(700.0, w - 800.0)
    bx = w / 2.0 - 200.0 - blen / 2.0
    planter_bed(f, rng, bx, -d / 2.0 + 230.0, 5.0, blen, 150.0)
    planter_bed(f, rng, bx, d / 2.0 - 230.0, 5.0, blen, 150.0)
    # menu board by the entrance, topiary pair flanking the steps
    f.box("menu_board", "dark_metal", -w / 2.0 + 430.0, d / 2.0 - 430.0, 60.0, 150.0, 6.0, 90.0)
    for mz in (78.0, 100.0, 122.0):
        f.box("menu_line", "table_top", -w / 2.0 + 434.0, d / 2.0 - 430.0, mz, mz + 4.0, 3.0, 64.0)
    f.box("menu_foot", "black", -w / 2.0 + 430.0, d / 2.0 - 430.0, 5.0, 60.0, 30.0, 6.0)
    topiary(f, -w / 2.0 + 320.0, -260.0, 5.0, kind=0)
    topiary(f, -w / 2.0 + 320.0, 260.0, 5.0, kind=1)
    p0 = festoon_pole(f, px1 + 40.0, py0 + 30.0, 5.0)
    p1 = festoon_pole(f, px1 + 40.0, py1 - 30.0, 5.0)
    p2 = festoon_pole(f, w / 2.0 - 350.0, d / 2.0 - 350.0, 5.0)
    p3 = festoon_pole(f, w / 2.0 - 350.0, -d / 2.0 + 350.0, 5.0)
    string_lights(f, p0, p3)
    string_lights(f, p1, p2)
    string_lights(f, p2, p3)
    bollard(f, w / 2.0 - 250.0, -d / 2.0 + 250.0, 5.0)
    bollard(f, w / 2.0 - 250.0, d / 2.0 - 250.0, 5.0)
    bump("cafe patios")
    log(f"  cafe patio '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


def build_lounge_bar(b, clear, s, rng, name):
    """A cinema lounge bar on its plinth (bar at the back -x under a pergola, served from +x, lounge in front):
    finned counter, back-bar with bottles, stools, a fire-pit lounge, bistro tables, planters, string lights."""
    f = site_frame(b, s)
    plinth(f, s)
    entrance_steps(f, clear, s, "lounge bar steps")
    w, d = s["w"], s["d"]
    f.box("lounge_pave", "pavers", 0.0, 0.0, 0.5, 5.0, w - 200.0, d - 200.0)
    bar_w = min(d - 600.0, 1100.0)
    back_x = -w / 2.0 + 280.0
    counter_x = back_x + 270.0
    pergola(f, back_x - 120.0, counter_x + 260.0, -bar_w / 2.0 - 170.0, bar_w / 2.0 + 170.0, 5.0, h=310.0)
    back_bar(f, rng, back_x, 0.0, bar_w, 5.0)
    bar_counter(f, counter_x, 0.0, bar_w, 5.0)
    n_stools = max(4, int(bar_w // 130.0))
    for i in range(n_stools):
        sy = -bar_w / 2.0 + 90.0 + i * (bar_w - 180.0) / max(1, n_stools - 1)
        bar_stool(f, counter_x + 125.0, sy, 5.0)
    name_sign(f, "lounge_name", name, counter_x + 258.0, 0.0, 256.0, 310.0, min(bar_w, 900.0), size=44.0)
    f.light("bar_light", counter_x + 60.0, 0.0, 280.0, 600.0, 900.0)
    # fire-pit lounge centre-front, backs outward, clear of the stools and side planters
    fire_pit(f, rng, counter_x + 560.0, 0.0, 5.0)
    # bistro tables at the front corners, planters along the side edges
    bistro_set(f, rng, w / 2.0 - 300.0, d / 2.0 - 480.0, 5.0, umbrella_mk="awning_teal", chairs=2, yaw0=20.0)
    bistro_set(f, rng, w / 2.0 - 300.0, -(d / 2.0 - 480.0), 5.0, umbrella_mk=None, chairs=3, yaw0=70.0)
    planter_bed(f, rng, 100.0, -d / 2.0 + 230.0, 5.0, w - 900.0, 150.0)
    planter_bed(f, rng, 100.0, d / 2.0 - 230.0, 5.0, w - 900.0, 150.0)
    topiary(f, -w / 2.0 + 340.0, -300.0, 5.0, kind=2)
    topiary(f, -w / 2.0 + 340.0, 300.0, 5.0, kind=0)
    p0 = festoon_pole(f, counter_x + 300.0, -bar_w / 2.0 - 170.0, 5.0)
    p1 = festoon_pole(f, counter_x + 300.0, bar_w / 2.0 + 170.0, 5.0)
    p2 = festoon_pole(f, w / 2.0 - 320.0, d / 2.0 - 320.0, 5.0)
    p3 = festoon_pole(f, w / 2.0 - 320.0, -d / 2.0 + 320.0, 5.0)
    string_lights(f, p0, p3)
    string_lights(f, p1, p2)
    string_lights(f, p0, p1, sag=45.0)
    bump("lounge bars")
    log(f"  lounge bar '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


def build_premiere(b, clear, s, rng, name):
    """A premiere terrace on its plinth (marquee canopy at the back -x, patio in front): bulb-edged canopy on slim
    posts with sofas and a drinks counter under it, lit poster cases on planter bases, bistro tables, festoon
    string lights and the name on the marquee fascia."""
    f = site_frame(b, s)
    plinth(f, s)
    entrance_steps(f, clear, s, "premiere terrace steps")
    w, d = s["w"], s["d"]
    f.box("prem_pave", "pavers", 0.0, 0.0, 0.5, 5.0, w - 400.0, d - 400.0)
    # marquee canopy over the back third
    mx0, mx1 = -w / 2.0 + 200.0, -w / 2.0 + 200.0 + min(800.0, w * 0.42)
    my0, my1 = -d / 2.0 + 300.0, d / 2.0 - 300.0
    for px in (mx0 + 40.0, mx1 - 40.0):
        for py in (my0 + 40.0, my1 - 40.0):
            f.box("marq_post", "dark_metal", px, py, 5.0, 340.0, 16.0, 16.0)
    f.box("marq_slab", "dark_metal", (mx0 + mx1) / 2.0, 0.0, 350.0, 382.0, mx1 - mx0 + 60.0, my1 - my0 + 60.0)
    f.box("marq_soffit", "glow_warm", (mx0 + mx1) / 2.0, 0.0, 344.0, 350.0, mx1 - mx0 - 20.0, my1 - my0 - 20.0)
    f.box("marq_fascia", "white_panel", mx1 + 16.0, 0.0, 322.0, 382.0, 6.0, my1 - my0 + 40.0)
    f.text("marq_name", name, mx1 + 21.0, 0.0, 352.0, 54.0, (42, 46, 54))
    nb = max(4, int((my1 - my0) // 110.0))
    for i in range(nb + 1):
        by = my0 + (my1 - my0) * i / nb
        f.ell("marq_bulb", "bulb", mx1 + 22.0, by, 318.0, 6.0, 6.0, 6.0)
    f.light("marq_light", (mx0 + mx1) / 2.0, 0.0, 310.0, 650.0, 1000.0)
    # drinks counter and bottle shelf under the canopy, sofas facing each other across coffee tables
    bar_counter(f, mx0 + 190.0, 0.0, min(my1 - my0 - 400.0, 800.0), 5.0)
    back_bar(f, rng, mx0 + 60.0, 0.0, min(my1 - my0 - 400.0, 800.0), 5.0)
    sofa(f, mx1 - 260.0, -d / 4.0, 5.0, 0.0, rng.choice(SOFA), width=210.0)
    sofa(f, mx1 - 260.0, d / 4.0, 5.0, 0.0, rng.choice(SOFA), width=210.0)
    coffee_table(f, mx1 - 120.0, -d / 4.0, 5.0, 0.0)
    coffee_table(f, mx1 - 120.0, d / 4.0, 5.0, 0.0)
    # lit poster cases facing the entrance (-x) at the front corners: a low planter base, a dark back
    # panel, a glowing lightbox proud of the panel and the poster art applied on the lightbox face
    pw = 170.0
    for sy in (-1.0, 1.0):
        py = sy * 240.0
        px = w / 2.0 - 420.0
        f.box("poster_base", "planter", px, py, 5.0, 55.0, 60.0, pw + 40.0)
        f.box("poster_frame", "dark_metal", px - 26.0, py, 55.0, 245.0, 8.0, pw)
        f.box("poster_glow", "glow_warm", px - 32.0, py, 67.0, 233.0, 4.0, pw - 24.0)
        f.box("poster_art", rng.choice(("linen_teal", "linen_navy", "awning_cream")), px - 35.0, py, 91.0, 209.0,
              2.0, pw - 60.0)
    # front patio: bistro tables, planters, festoon strings, topiary at the entrance corners
    bistro_set(f, rng, w / 2.0 - 650.0, -280.0, 5.0, umbrella_mk="umbrella", chairs=2, yaw0=10.0)
    bistro_set(f, rng, w / 2.0 - 650.0, 280.0, 5.0, umbrella_mk="awning_navy", chairs=2, yaw0=80.0)
    planter_bed(f, rng, w / 2.0 - 260.0 - 275.0, -d / 2.0 + 230.0, 5.0, 550.0, 150.0)
    planter_bed(f, rng, w / 2.0 - 260.0 - 275.0, d / 2.0 - 230.0, 5.0, 550.0, 150.0)
    topiary(f, -w / 2.0 + 330.0, -280.0, 5.0, kind=1)
    topiary(f, -w / 2.0 + 330.0, 280.0, 5.0, kind=0)
    p0 = festoon_pole(f, mx1 + 30.0, my0 + 40.0, 5.0)
    p1 = festoon_pole(f, mx1 + 30.0, my1 - 40.0, 5.0)
    p2 = festoon_pole(f, w / 2.0 - 330.0, d / 2.0 - 330.0, 5.0)
    p3 = festoon_pole(f, w / 2.0 - 330.0, -d / 2.0 + 330.0, 5.0)
    string_lights(f, p0, p3)
    string_lights(f, p1, p2)
    string_lights(f, p2, p3)
    bench(f, w / 2.0 - 420.0, 0.0, 5.0, 0.0)
    bump("premiere terraces")
    log(f"  premiere terrace '{name}' on {s['block']} at ({s['cx']:.0f},{s['cy']:.0f}) yaw {s['yaw']:.0f}")


# ------------------------------------------------------------------ rooftop places
def build_roof_place(b, x, y, z_roof, yaw, rng, name, kind):
    """One rooftop place on a paver deck at (x, y) over the roof surf at z_roof: glass rail round the deck with
    one access gap on the back (-x) edge, planting, festoon strings. kind 'roofbar' adds a pergola cocktail bar
    and a fire-pit lounge; kind 'roofscreen' adds a screen wall with loungers facing it and a drinks counter."""
    f = Frame(b, x, y, z_roof, yaw)
    w, d = ROOF_DECK
    f.box("roof_deck", "deck", 0.0, 0.0, 0.5, 6.0, w, d)
    f.box("deck_trim", "dark_metal", 0.0, -d / 2.0 + 14.0, 6.0, 8.0, w, 28.0)
    f.box("deck_trim", "dark_metal", 0.0, d / 2.0 - 14.0, 6.0, 8.0, w, 28.0)
    f.box("deck_trim", "dark_metal", -w / 2.0 + 14.0, 0.0, 6.0, 8.0, 28.0, d - 56.0)
    f.box("deck_trim", "dark_metal", w / 2.0 - 14.0, 0.0, 6.0, 8.0, 28.0, d - 56.0)
    ex, ey = w / 2.0 - 70.0, d / 2.0 - 70.0
    glass_rail(f, -ex, ex, -ey, -ey, 6.0)
    glass_rail(f, -ex, ex, ey, ey, 6.0)
    glass_rail(f, ex, ex, -ey, ey, 6.0)
    glass_rail(f, -ex, -ex, -ey, ey, 6.0, gap=(ey - 70.0, ey + 70.0))
    topiary(f, ex - 180.0, -ey + 180.0, 6.0, kind=0)
    topiary(f, ex - 180.0, ey - 180.0, 6.0, kind=1)
    if kind == "roofbar":
        bar_w = 760.0
        pergola(f, -w / 2.0 + 260.0, -w / 2.0 + 260.0 + 560.0, -bar_w / 2.0 - 190.0, bar_w / 2.0 + 190.0, 6.0, h=300.0)
        back_bar(f, rng, -w / 2.0 + 420.0, 0.0, bar_w, 6.0)
        bar_counter(f, -w / 2.0 + 680.0, 0.0, bar_w, 6.0)
        for i in range(6):
            bar_stool(f, -w / 2.0 + 680.0 + 125.0, -bar_w / 2.0 + 90.0 + i * (bar_w - 180.0) / 5.0, 6.0)
        name_sign(f, "roof_name", name, -w / 2.0 + 818.0, 0.0, 246.0, 300.0, min(bar_w, 800.0), size=44.0)
        f.light("roofbar_light", -w / 2.0 + 760.0, 0.0, 270.0, 600.0, 900.0)
        fire_pit(f, rng, 380.0, 0.0, 6.0)
        bistro_set(f, rng, 300.0, -420.0, 6.0, umbrella_mk="awning_teal", chairs=2, yaw0=30.0)
        bistro_set(f, rng, 300.0, 420.0, 6.0, umbrella_mk="umbrella", chairs=2, yaw0=100.0)
    else:               # roofscreen
        screen_wall(f, w / 2.0 - 300.0, 0.0, 6.0, d - 650.0, 560.0, name)
        for (lx, ly) in ((180.0, -380.0), (180.0, 0.0), (180.0, 380.0), (-160.0, -380.0), (-160.0, 380.0)):
            lounger(f, lx, ly, 6.0, 0.0, rng.choice(SOFA))
        side_table(f, 180.0, -190.0, 6.0)
        side_table(f, 180.0, 190.0, 6.0)
        # small drinks counter at the back centre with stools and a bottle shelf
        bar_counter(f, -w / 2.0 + 520.0, 0.0, 520.0, 6.0)
        back_bar(f, rng, -w / 2.0 + 280.0, 0.0, 520.0, 6.0)
        for i in range(4):
            bar_stool(f, -w / 2.0 + 520.0 + 125.0, -180.0 + i * 120.0, 6.0)
        sofa(f, -w / 2.0 + 200.0, -330.0, 6.0, 90.0, rng.choice(SOFA), width=190.0)
        sofa(f, -w / 2.0 + 200.0, 330.0, 6.0, 270.0, rng.choice(SOFA), width=190.0)
        f.light("roofscreen_light", -w / 2.0 + 620.0, 0.0, 260.0, 420.0, 800.0)
    poles = []
    for px in (-w / 2.0 + 380.0, w / 2.0 - 380.0):
        for py in (-d / 2.0 + 300.0, d / 2.0 - 300.0):
            poles.append(festoon_pole(f, px, py, 6.0))
    string_lights(f, poles[0], poles[3], sag=65.0)
    string_lights(f, poles[1], poles[2], sag=65.0)
    bump("rooftop places")
    log(f"  rooftop {kind} '{name}' at ({x:.0f},{y:.0f},{z_roof:.0f})")


def find_roofs(clear, blocks):
    """Flat-roof candidate points (z, x, y, block) on the district blocks: Clearance.ground() traces on a 5 m
    lattice (the city_rooftops.py way), flat within 12 cm over 8 neighbours at 6.5 m, and at least 15 m above the
    lowest ground sampled round the block. Sorted highest first, seeded tie-break."""
    rng = random.Random(OP.seed("hang_cinema-roofs"))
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
                if z is not None and z >= gmin + 1500.0:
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


def place_roofs(b, clear, blocks, names):
    """Try each roof candidate for a deck (1500 x 1300): the box checked with a 4 m margin (clear of rooftop
    plant, stairs and hatches), the roof flat under the whole deck, then claimed. At most two, on different
    blocks at least 80 m apart: first a rooftop cocktail bar, then a rooftop screening lounge."""
    cand = find_roofs(clear, blocks)
    w, d = ROOF_DECK
    placed = []
    kinds = ["roofbar", "roofscreen"]
    for (z, x, y, block, _r) in cand:
        if len(placed) >= len(kinds):
            break
        if any(pb == block or math.hypot(x - px, y - py) < 8000.0 for (pb, px, py) in placed):
            continue
        yaw = 0.0
        x0, x1, y0, y1 = rect_bounds(x, y, w, d, yaw)
        if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 420.0, margin=400.0,
                              what=f"roof place on {block} at ({x:.0f},{y:.0f},{z:.0f})"):
            continue
        flat = True
        for (ox, oy) in ((0.0, 0.0), (-w / 2.0 + 80.0, -d / 2.0 + 80.0), (-w / 2.0 + 80.0, d / 2.0 - 80.0),
                         (w / 2.0 - 80.0, -d / 2.0 + 80.0), (w / 2.0 - 80.0, d / 2.0 - 80.0),
                         (-w / 2.0 + 80.0, 0.0), (w / 2.0 - 80.0, 0.0), (0.0, -d / 2.0 + 80.0), (0.0, d / 2.0 - 80.0)):
            zn = clear.ground(x + ox, y + oy)
            if zn is None or abs(zn - z) > 12.0:
                flat = False
                break
        if not flat:
            log(f"  roof place on {block} at ({x:.0f},{y:.0f}): roof not flat under the whole deck, skipped")
            continue
        kind = kinds[len(placed)]
        local = Batch()
        rng = random.Random(OP.seed(f"roof-{kind}-{block}-{x:.0f}-{y:.0f}"))
        nm = names[kind].pop() if names.get(kind) else ("The Marquee Sky Bar" if kind == "roofbar" else "Azure Screen Lounge")
        try:
            build_roof_place(local, x, y, z, yaw, rng, nm, kind)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED rooftop {kind} on {block}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"rooftop {kind} {block} (error)")
            clear.claim(x0, x1, y0, y1, z + 1.0, z + 420.0)
            continue
        b.merge(local)
        clear.claim(x0, x1, y0, y1, z + 1.0, z + 420.0)
        placed.append((block, x, y))
    if not placed:
        log("rooftop places: no flat free roof at least 12 x 12 m and 15 m up found, none built")
    return len(placed)


# ------------------------------------------------------------------ run
BUILDERS = {
    "screen": build_screen_lawn,
    "cafe": build_cafe_patio,
    "lounge": build_lounge_bar,
    "premiere": build_premiere,
}
SIZES = {
    "screen": [(3400.0, 2600.0, 850.0, 200.0), (2900.0, 2200.0, 850.0, 200.0), (2400.0, 1800.0, 850.0, 250.0)],
    "cafe": [(1700.0, 1300.0, 400.0, 250.0), (1500.0, 1150.0, 400.0, 250.0), (1300.0, 1000.0, 400.0, 300.0)],
    "lounge": [(2100.0, 1600.0, 400.0, 250.0), (1800.0, 1400.0, 400.0, 250.0)],
    "premiere": [(1900.0, 1500.0, 420.0, 250.0), (1600.0, 1250.0, 420.0, 250.0)],
}


def build_place(kind, b, clear, blocks, names):
    """Find and build one place of the given kind into batch b (its own Batch first, merged on success).
    Returns True when built. Sizes fall back in steps; every failed search is logged by find_site."""
    max_tries = 260 if kind == "screen" else 170
    for (w, d, h, slope) in SIZES[kind]:
        spots = gen_spots(blocks, w, d, kind)
        s = find_site(clear, spots, w, d, h, f"{kind} {w / 100:.0f} x {d / 100:.0f} m", slope, max_tries)
        if s is None:
            continue
        local = Batch()
        rng = random.Random(OP.seed(f"hang-{kind}-{s['block']}-{s['cx']:.0f}-{s['cy']:.0f}"))
        nm = names.pop() if names else {"screen": "Moonlight Screening Lawn", "cafe": "Caffe Lumiere Patio",
                                        "lounge": "The Silver Reel Lounge", "premiere": "Opening Night Terrace"}[kind]
        try:
            BUILDERS[kind](local, clear, s, rng, nm)
            claim_site(clear, s)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED {kind} '{nm}' on {s['block']}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} {nm} (error)")
            clear.claim(*rect_bounds(s["cx"], s["cy"], s["w"] + 2 * RIM, s["d"] + 2 * RIM, s["yaw"]),
                        s["mn"] - PLINTH_BELOW, s["base"] + s["h"])
            return False
        b.merge(local)
        return True
    SKIPPED.append(f"{kind} (no clear spot)")
    return False


def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    names = {k: list(v) for k, v in NAMES.items()}
    for k in names:
        random.Random(OP.seed("hang-names-" + k)).shuffle(names[k])
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    # the screening lawn first (the largest footprint is the hardest to fit), then lounges, cafes and the premiere
    plan = ["screen", "lounge", "cafe", "premiere", "cafe", "lounge", "cafe"]
    for kind in plan:
        try:
            ok = build_place(kind, batch, clear, blocks, names[kind])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED searching for a {kind}: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{kind} (search error)")
            ok = False
        if not ok:
            log(f"no {kind} built this round (see skip lines above)")
    try:
        place_roofs(batch, clear, blocks, names)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED rooftop place search: {e}\n{traceback.format_exc()[-1500:]}")
        SKIPPED.append("rooftop places (error)")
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
