"""Photoreal pass `pass_r2_techpark_life` on `r2_techpark_life.py` (job 146 of the office swarm, pass job 183).

SWARM.md job table, row 183, word for word:
"Photoreal pass on r2_techpark_life.py (job 146), edits that script"

SWARM.md job table, row 146, word for word:
"Tech Park life: courtyard seating, scooter docks, glass bus shelters, lit wayfinding totems, outdoor work pods"

SWARM.md, "Ring 2 life (143-150, Dec 13)", word for word (the section that binds this job):
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around
them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and moving cars
(149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

What it builds (label prefix `tcpl_`, folder `City/Ring2/TechPark/Life`; engine shapes and existing project meshes
and materials only, no new assets, no new materials). On the Tech Park blocks (`district_plan.theme_blocks("techpark")`, columns H and I,
rows N5..N1), inside the block lines (`LINE_KEEP` inside, so job 112's streets, sidewalks, kerbs and lamps stay clear
and nothing touches asphalt), dressing round job 116's buildings (found at run time by `Clearance`, never built
through):
  courtyard seating: a cafe set (round pale-stone table on a black pedestal, three upholstered chairs facing it, a
      cream market umbrella, a planted box) and a lounge set (two deep lounge chairs facing a low stone coffee table,
      a side planter), under a run of warm string lights, two per block;
  scooter docks: a paved dock with painted bays, five shared e-scooters (black deck, lit LED strip, steel stem, wheels
      with light rims, front basket) and a dark-metal charging kiosk with a lit screen and an invented operator name,
      one per block;
  glass bus shelters: a steel-framed shelter with a glass back and sides, a metal roof with a lit soffit, a pale
      bench, a lit route panel and a double-sided lit ad panel with an invented ad, a bin, one per block;
  lit wayfinding totems: slim dark-metal pylons with a lit white face carrying the park name, an arrow line per
      destination and a small map, a warm accent strip and a base uplight, two per block;
  outdoor work pods: a glass-and-steel one-person pod with a stone floor, a desk, a monitor, a task chair, a power
      bollard, a whiteboard, a planted roof with roof plant, an outside availability sign and a planter, one per block.

Fix job 163 (`fix_r2_techpark_life`, Dec 13, edited in place): the scooter dock bay/edge markings are 0.6 cm thick (the
0.4 cm paint was dropped by Batch.box, which skips anything under 0.5 cm); the bus shelter's ad assembly sits inside the
+y glass side wall instead of running through it; the shelter bin and the work pod's planter also moved clear of their
glass side walls (same overlap, found on the bug pass). Nothing else was moved.

Photoreal pass (job 183 `pass_r2_techpark_life`, Dec 13, edits this script in place, same prefix `tcpl_`, same folder
`City/Ring2/TechPark/Life`: real meshes instead of engine cubes, real thickness and materials, lit glass, no browns,
no people). Nothing the base job places is moved except the plainly-wrong mounts below (logged). What changed:
- real meshes: the e-scooter wheels are the Traffic kit's real tyre and rim meshes now (`SM_Traf_Tyre_std`,
  `SM_Traf_Rim_std` at unit scale with `M_Traf_Tyre` / `M_Traf_Rim_std`, the gardens-pass convention) instead of
  plain cylinders; `Batch`/`Frame` grow a `mesh()` helper that instances any project mesh. Everything else stays
  box-built: no kit mesh exists for the chairs, tables, shelters, totems or pods.
- real thickness and materials: unchanged (every parapet-like rim already breaks material, every sign face already
  stands proud of its frame, glass sits inset in posts with bottom channels and top mullions).
- lit glass: unchanged (shelter, pod and kiosk interiors carry warm point lights and glowing soffits/screens, so the
  plain glazing reads lit at night; totem and kiosk faces are emissive; no new shadow-casting lights).
- no browns: the palette stays pale stone, cool greys, black metal, steel, glass and planting green (stone-white
  scooter fenders, cream umbrellas, dark neutral soil; no wood, terracotta or bronze anywhere).
Moves (plainly wrong, fixed and logged here):
- umbrella finial floated 4 cm above the canopy apex (250..264 over an apex at 246): it now runs 244..258, mounted
  into the canopy.
- shelter ad texts floated 1 mm off their colour faces (10.4 over a face at 10.3, a flicker at distance): they now
  sit at +-10.9, 0.6 cm proud.
- totem map back sat exactly coplanar with the lit face outer (both at 17.0): the map now sits at 17.2 with its path,
  water and dot details shifted out the same 0.2 cm.
- work-pod sign frame floated 3 cm off the front glass with no mount (152..160 over a glass face at 149): the whole
  assembly now butt-mounts on the glass (frame 149..157, face 156.8..158.2, text 0.8 proud, dot 0.8 proud).
- work-pod sign text floated 1.8 cm off its face: it now sits 0.8 cm proud like the other lettering.
- work-pod glass walls and door jambs floated 2 cm over the stone floor (8..292 over a floor top at 6, with no channel
  to read as a shadow gap): they now start at 6, butt on the floor like the posts.
- work-pod task-chair legs floated 2 cm (2..16) while its casters touched the floor: they now run 0..16, meeting the
  chair post like the cafe chairs meet theirs.
- work-pod lit soffit floated between the glass walls, reaching none of them: four slim black hangers now tie it
  to the roof band above (butt both ends), so the ceiling reads suspended, not floating.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with `tcpl_`, and nothing else. It never
  moves, rotates, rescales, re-materials, hides or edits any existing actor. Its "Removes" is nothing and its hide
  list is empty: it hides nothing.
- Every feature's footprint is checked with `city_clear.Clearance` before anything is placed and claimed after. A
  spot with no ground, with ground varying too much under a pad, or in the way is skipped and logged. Every small
  part stands on the ground traced under it (or on a pad that buries the ground variation).
- Pieces stay `LINE_KEEP` (60 cm) inside the block line and inside the Tech Park district's own blocks. The front
  entrance band of each block (the side facing the district centre) is kept clear, so building doors stay usable.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 116 `r2_techpark` and job 112 `ring2_roads`):
    py "Scripts/r2_techpark_life.py"
Log: r2_techpark_life.txt next to this script.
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

P = "tcpl_"
FOLDER = "City/Ring2/TechPark/Life"
THEME = "techpark"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PL = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
RF = "/Game/City/Rooftops/"
PK = "/Game/Bay/ParkDetail/"
SG = "/Game/City/Signage/"
FN = "/Game/City/Furniture/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "pavers": [RB + "M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "pave_light": [PK + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "pale": [SF + "MI_SF_PaleStone", PL + "M_PLZ_White"],
    "white": [PL + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "granite": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "concrete": [PL + "M_PLZ_Concrete", RF + "M_Roof_Concrete"],
    "darkstone": [PL + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "darkmetal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass", RF + "M_Roof_Glass"],
    "glowwhite": [SG + "M_SGN_GlowWhite", LX + "M_Lifex_BulbWarm"],
    "glowwarm": [SG + "M_SGN_GlowWarm", RB + "M_RB_Lantern"],
    "glowcool": [SG + "M_SGN_GlowCool", SF + "MI_SF_Panel_upper"],
    "panel": [SG + "M_SGN_Panel", SF + "MI_SF_BlackStone"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "lens": [LX + "M_Lifex_UplightLens", SG + "M_SGN_GlowWarm"],
    "wire": [LX + "M_Lifex_Wire", SF + "MI_SF_BlackMetal"],
    "tabletop": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "fabric": [FN + "M_Furn_White", SF + "MI_SF_IntCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PL + "M_PLZ_Soil"],
    "shrub": [PK + "MI_ParkX_Leaf_shrub_a", PL + "M_PLZ_Shrub"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "roofgreen": [RF + "M_Roof_Green", PK + "MI_ParkX_Grass"],
    "roofmetal": [RF + "M_Roof_Metal", RB + "M_RB_LightMetal"],
    "tyre": [TR + "M_Traf_Tyre", SF + "MI_SF_BlackMetal"],
    "rim_std": [TR + "M_Traf_Rim_std"],
    "rim": [TR + "M_Traf_Rim_lux", LX + "M_Lifex_BrushedSteel"],
    "screen": [SG + "M_SGN_GlowCool", SF + "MI_SF_GlassUpper"],
    "paint_white": [TR + "M_Traf_Paint_perla", SF + "MI_SF_PaleStone"],
}

# Invented names only (never a real business or brand).
DOCK_BRANDS = ["Merrow Motion", "Quill Rides", "Pace Nine"]
SHELTER_ADS = ["ALTITUDE COFFEE", "STUDIO NINE", "THE LONG WATER", "NORTHLINE TRANSIT", "MERIDIAN ATHLETIC"]
ROUTES = ["H1 · LOOP", "I2 · LINK", "R2 · RING", "N4 · GATE"]
POD_NAMES = ["Focus Pod", "Quiet Room", "Studio Pod", "Call Pod"]
TOTEM_DESTS = [("MERIDIAN GREEN", "FOOD HALL"), ("TRANSIT PLAZA", "LAB COURT"), ("THE LONG WATER", "CAFE ROW"),
               ("NORTH GATE", "WORK PODS")]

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
# Real Traffic-kit meshes (shared with street_traffic.py and r2_traffic.py): the e-scooter wheels below are these
# at unit scale, not engine cylinders. The 100 cm bounding box at scale 1 takes raw scales, unlike box/cyl.
SCOOT_TYRE = TR + "SM_Traf_Tyre_std"
SCOOT_RIM = TR + "SM_Traf_Rim_std"

RIM = 150.0            # a pad's stone base runs this far past its footprint on every side (cm)
LINE_KEEP = 60.0       # every piece stays this far inside the block line (streets, kerbs, lamps stay clear)
HALF = 3000.0          # a block's buildable half square (90 m less EDGE_KEEP each side, over 2)
LINE = HALF + OP.EDGE_KEEP - LINE_KEEP   # local x of the block line, less LINE_KEEP (4440)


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


NO_SHADOW = ("glow", "bulb", "lens", "wire", "screen")   # emissive and hair-thin pieces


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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cone centred on x, y, z, its axis along local z before the turn (base at the bottom)."""
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def seg(self, label, mk, p0, p1, r):
        """A z-up, 100 cm tall, 50 cm radius cylinder mesh stretched from p0 (its bottom) to p1 (its top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2, yaw,
                                        pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def mesh(self, label, mesh_path, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """An instance of a real project mesh (a scooter wheel): sx/sy/sz are raw scales (the mesh's own size
        times the scale), unlike box/cyl which take centimetres."""
        if mesh_path is None:
            return
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def rod2(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, r):
        """A rod between two local points (z measured from oz)."""
        self.b.seg(label, mk, self.world(lx0, ly0) + (self.oz + z0,),
                   self.world(lx1, ly1) + (self.oz + z1,), r)

    def mesh(self, label, mesh_path, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """An instance of a real project mesh at a local spot, turned with the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh_path, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground and spots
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
    """The side of the block facing the district centre (copied from r2_techpark)."""
    cx, cy = block_centre(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def pad(clear, f, lx, ly, w, d, h, what, slope=100.0):
    """Ground over a w x d pad (local, in frame f): (base, top) when every 3x3 sample has ground varying by no
    more than slope and the box is clear (then claimed). The pad's stone base buries the variation, its top is the
    frame the pieces stand on."""
    zs = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            wx, wy = f.world(lx + i * w / 2.0, ly + j * d / 2.0)
            z = clear.ground(wx, wy)
            if z is None:
                log(f"skip {what}: no ground under the pad")
                return None
            zs.append(z)
    if max(zs) - min(zs) > slope:
        log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm over the pad")
        return None
    cx, cy = f.world(lx, ly)
    base, top = min(zs) - 16.0, max(zs) + 2.0
    x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, base, top + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, base, top + h)
    return base, top


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed)."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        log(f"skip {what}: no ground")
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def planter_box(f, lx, ly, z0, length, width=44.0, h=40.0, flowers="flower_white"):
    """A stone planter with soil and clipped planting, long axis local y."""
    f.box("plnt_body", "planter", lx, ly, z0, z0 + h, width, length)
    f.box("plnt_rim", "granite", lx, ly, z0 + h, z0 + h + 4.0, width + 8.0, length + 8.0)
    f.box("plnt_soil", "soil", lx, ly, z0 + h - 7.0, z0 + h + 1.0, width - 12.0, length - 12.0)
    n = max(2, int(length / 65.0))
    for i in range(n):
        y = ly - length / 2.0 + 34.0 + (length - 68.0) * i / max(1, n - 1)
        f.ell("plnt_shrub", "shrub", lx, y, z0 + h + 15.0, width * 0.30, 24.0, 19.0)
        if i % 2 == 0:
            f.ell("plnt_flower", flowers, lx, y + 14.0, z0 + h + 8.0, 13.0, 11.0, 8.0)
    bump("planters")


def chair(f, lx, ly, z0, yaw, mk="fabric"):
    """An upholstered cafe chair facing local +x (its back behind it)."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", mk, 0.0, 0.0, 44.0, 51.0, 44.0, 44.0)
    cf.box("chair_seat_edge", "black", 0.0, 0.0, 40.0, 44.0, 45.0, 45.0)
    cf.box("chair_back", mk, -21.0, 0.0, 51.0, 92.0, 5.0, 40.0, pitch=-7.0)
    cf.box("chair_back_bar", "black", -24.0, 0.0, 88.0, 93.0, 3.0, 44.0)
    for dx, dy in ((-18.0, -19.0), (-18.0, 19.0), (18.0, -19.0), (18.0, 19.0)):
        cf.box("chair_leg", "black", dx, dy, 0.0, 40.0, 3.0, 3.0)
    cf.box("chair_stretcher", "black", 0.0, 0.0, 12.0, 15.0, 3.0, 38.0)
    bump("chairs")


def bistro(f, lx, ly, z0, rng, n=3, umb=True):
    """A round pale-stone cafe table on a black pedestal, chairs facing it and a cream market umbrella."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("cafe_stem", "black", 0.0, 0.0, 2.0, 70.0, 3.2)
    tf.cyl("cafe_foot", "black", 0.0, 0.0, 0.0, 2.0, 26.0)
    tf.cyl("cafe_top", "tabletop", 0.0, 0.0, 70.0, 76.0, 42.0)
    tf.cyl("cafe_edge", "black", 0.0, 0.0, 68.0, 70.0, 43.0)
    for k in range(n):
        a = 360.0 * k / n + 15.0
        x, y = rel(0.0, 0.0, a, 76.0, 0.0)
        chair(tf, x, y, 0.0, a + 180.0)
    if umb:
        tf.cyl("umb_pole", "black", 0.0, 0.0, 76.0, 252.0, 2.6)
        tf.cone("umb_canopy", "umbrella", 0.0, 0.0, 212.0, 246.0, 132.0)
        for k in range(8):
            a = k * 45.0
            rx, ry = rel(0.0, 0.0, a, 128.0, 0.0)
            tf.rod2("umb_rib", "steel", 0.0, 0.0, 247.0, rx, ry, 214.0, 1.2)
        tf.cyl("umb_finial", "black", 0.0, 0.0, 244.0, 258.0, 4.0)   # photoreal: was 250..264, floating 4 cm
        # over the canopy apex (246); now mounted 2 cm into it
    bump("cafe sets")


def lounge_chair(f, lx, ly, z0, yaw):
    """A deep lounge chair facing local +x: pale cushions in a black frame with arms."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("lng_seat", "fabric", 0.0, 0.0, 28.0, 46.0, 66.0, 66.0)
    cf.box("lng_base", "black", 0.0, 0.0, 14.0, 28.0, 60.0, 60.0)
    cf.box("lng_back", "fabric", -30.0, 0.0, 46.0, 92.0, 12.0, 66.0, pitch=-14.0)
    cf.box("lng_back_frame", "black", -34.0, 0.0, 40.0, 94.0, 4.0, 70.0, pitch=-14.0)
    for sy in (-1.0, 1.0):
        cf.box("lng_arm", "black", 0.0, sy * 35.0, 40.0, 52.0, 64.0, 6.0)
        cf.box("lng_arm_pad", "fabric", 0.0, sy * 35.0, 52.0, 56.0, 60.0, 6.0)
    for dx in (-24.0, 24.0):
        for dy in (-26.0, 26.0):
            cf.box("lng_leg", "black", dx, dy, 0.0, 14.0, 4.0, 4.0)
    bump("lounge chairs")


def lounge_set(f, lx, ly, z0):
    """Two lounge chairs facing each other over a low stone coffee table."""
    lf = f.sub(lx, ly, 0.0, z0)
    lf.box("lng_table_top", "tabletop", 0.0, 0.0, 34.0, 40.0, 70.0, 140.0)
    lf.box("lng_table_base", "black", 0.0, 0.0, 2.0, 34.0, 22.0, 118.0)
    lf.box("lng_table_foot", "black", 0.0, 0.0, 0.0, 2.0, 34.0, 128.0)
    lf.box("lng_table_tray", "steel", 0.0, 0.0, 40.0, 42.0, 40.0, 60.0)
    lounge_chair(lf, 0.0, 118.0, 0.0, -90.0)
    lounge_chair(lf, 0.0, -118.0, 0.0, 90.0)
    bump("lounge sets")


def string_run(b, f, ax, ay, bx, by, z):
    """A warm catenary of bulbs between two thin black posts (the caller has already claimed the ground)."""
    for (lx, ly) in ((ax, ay), (bx, by)):
        f.cyl("str_post", "black", lx, ly, z, z + 250.0, 4.0)
        f.cyl("str_cap", "black", lx, ly, z + 250.0, z + 256.0, 7.0)
    p0, p1 = f.world(ax, ay) + (f.oz + z + 248.0,), f.world(bx, by) + (f.oz + z + 248.0,)
    n, sag = 11, 46.0
    pts = [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
            p0[2] + (p1[2] - p0[2]) * t - sag * 4.0 * t * (1.0 - t)) for t in [k / n for k in range(n + 1)]]
    for j in range(n):
        b.seg("str_wire", "wire", pts[j], pts[j + 1], 0.8)
        if j:
            x, y, zz = pts[j]
            b.ell("str_bulb", "bulb", x, y, zz - 6.0, 3.2, 3.2, 4.4)
            b.cyl("str_socket", "black", x, y, zz - 1.0, 3.0, 1.3)
    bump("string runs")


def litter_bin(f, lx, ly, z0):
    f.cyl("bin_body", "black", lx, ly, z0 - 2.0, z0 + 86.0, 32.0)
    f.cyl("bin_rim", "steel", lx, ly, z0 + 84.0, z0 + 92.0, 34.0)
    f.box("bin_slot", "panel", lx, ly + 29.0, z0 + 52.0, z0 + 72.0, 4.0, 28.0)
    f.cyl("bin_foot", "steel", lx, ly, z0 - 3.0, z0 - 1.0, 22.0)
    bump("bins")


def bollard(f, lx, ly, z0, h=90.0):
    """A short lit bollard."""
    f.cyl("bol_body", "darkmetal", lx, ly, z0 - 2.0, z0 + h, 7.0)
    f.cyl("bol_band", "glowwarm", lx, ly, z0 + h - 10.0, z0 + h - 4.0, 7.4)
    f.cyl("bol_cap", "steel", lx, ly, z0 + h, z0 + h + 3.0, 8.0)
    bump("bollards")


# ------------------------------------------------------------------ courtyard seating
def seating_group(b, clear, f, lx, ly, yaw, kind, block, rng):
    """A cafe set or lounge set on a stone pad with a planter, lit bollards and a short string-light run.
    kind 0 cafe, 1 lounge."""
    if kind == 0:
        w, d, h = 400.0, 400.0, 300.0
    else:
        w, d, h = 340.0, 420.0, 300.0
    sx, sy = f.world(lx, ly)
    fyaw = f.yaw + yaw
    got = pad(clear, Frame(b, sx, sy, 0.0, fyaw), 0.0, 0.0, w, d, h, f"seating {block}")
    if got is None:
        return False
    base, top = got
    sf = Frame(b, sx, sy, top, fyaw)
    sf.box("seat_pad", "pave_light", 0.0, 0.0, base - top, 0.0, w, d)
    for s in (-1.0, 1.0):
        sf.box("seat_edge", "darkstone", 0.0, s * (d / 2.0 - 9.0), base - top, 0.5, w, 18.0)
        sf.box("seat_edge", "darkstone", s * (w / 2.0 - 9.0), 0.0, base - top, 0.5, 18.0, d - 36.0)
    if kind == 0:
        bistro(sf, 0.0, 0.0, 0.0, rng, n=3, umb=True)
    else:
        lounge_set(sf, 0.0, -30.0, 0.0)
    planter_box(sf, -155.0, 0.0, 0.0, length=250.0, width=40.0, flowers="flower_white")
    bollard(sf, -165.0, 170.0, 0.0)
    bollard(sf, -165.0, -170.0, 0.0)
    string_run(b, sf, 170.0, -160.0, 170.0, 160.0, 0.0)
    bump("seating groups")
    return True


# ------------------------------------------------------------------ scooter dock
def scooter(f, lx, ly, z0, paint):
    """A shared e-scooter standing on its kickstand, front toward local +x."""
    cf = f.sub(lx, ly, 0.0, z0)
    cf.box("scoot_deck", "black", 0.0, 0.0, 14.0, 19.0, 92.0, 20.0)
    cf.box("scoot_deck_top", "darkmetal", 0.0, 0.0, 19.0, 21.0, 86.0, 15.0)
    cf.box("scoot_led", "glowwhite", 6.0, 0.0, 21.0, 22.0, 66.0, 2.0)
    for dx in (-42.0, 42.0):
        # photoreal: real Traffic-kit wheel meshes (100 cm bounding box at scale 1, so raw scales for a 26 cm
        # wheel 5 cm wide), not engine cylinders; same footprint, axle and ground contact as before
        cf.mesh("scoot_tyre", SCOOT_TYRE, "tyre", dx, 0.0, 13.0, sx=0.26, sy=0.05, sz=0.26)
        cf.mesh("scoot_rim", SCOOT_RIM, "rim_std", dx, 0.0, 13.0, sx=0.26, sy=0.05, sz=0.26)
    cf.box("scoot_fender_f", paint, 43.0, 0.0, 25.0, 29.0, 22.0, 13.0)
    cf.box("scoot_fender_r", paint, -43.0, 0.0, 24.0, 27.0, 18.0, 12.0)
    cf.b.seg("scoot_stem", "steel", cf.world(34.0, 0.0) + (cf.oz + 18.0,),
             cf.world(45.0, 0.0) + (cf.oz + 116.0,), 5.0)
    cf.box("scoot_bar", "black", 45.0, 0.0, 113.0, 118.0, 5.0, 46.0)
    for sy in (-1.0, 1.0):
        cf.box("scoot_grip", "black", 45.0, sy * 18.0, 113.0, 118.0, 5.0, 11.0)
    cf.box("scoot_head", "glowwarm", 46.0, 0.0, 96.0, 104.0, 3.0, 10.0)
    cf.box("scoot_screen", "screen", 46.5, 0.0, 104.0, 112.0, 1.0, 7.0)
    cf.box("scoot_basket", "darkmetal", 54.0, 0.0, 62.0, 68.0, 16.0, 26.0)
    for sy in (-1.0, 1.0):
        cf.box("scoot_basket_side", "darkmetal", 54.0, sy * 13.0, 62.0, 88.0, 16.0, 1.5)
    cf.box("scoot_basket_side", "darkmetal", 62.0, 0.0, 62.0, 88.0, 1.5, 26.0)
    cf.b.seg("scoot_stand", "black", cf.world(-6.0, 8.0) + (cf.oz + 14.0,),
             cf.world(-18.0, 17.0) + (cf.oz + 0.5,), 3.0)
    bump("scooters")


def scooter_dock(b, clear, f, lx, ly, yaw, brand, block):
    """A paved dock with painted bays, five standing e-scooters and a lit charging kiosk."""
    w, d, h = 220.0, 620.0, 240.0
    sx, sy = f.world(lx, ly)
    fyaw = f.yaw + yaw
    got = pad(clear, Frame(b, sx, sy, 0.0, fyaw), 0.0, 0.0, w, d, h, f"scooter dock {block}")
    if got is None:
        return False
    base, top = got
    sf = Frame(b, sx, sy, top, fyaw)
    sf.box("dock_pad", "pavers", 0.0, 0.0, base - top, 0.0, w, d)
    for s in (-1.0, 1.0):
        # 0.6 cm, not 0.4: Batch.box drops anything under 0.5 cm, so 0.4 cm markings never appeared (fix job 163)
        sf.box("dock_edge", "paint_white", 0.0, s * (d / 2.0 - 8.0), 0.0, 0.6, w, 16.0)
    for i in range(6):
        sf.box("dock_bay", "paint_white", 0.0, -d / 2.0 + 60.0 + i * 100.0, 0.0, 0.6, w - 40.0, 3.0)
    for i in range(5):
        scooter(sf, 0.0, -200.0 + i * 100.0, 0.0, ("white", "pale", "white")[i % 3])
    kf = sf.sub(0.0, 265.0)
    kf.box("dock_kiosk_base", "granite", 0.0, 0.0, 0.0, 8.0, 46.0, 86.0)
    kf.box("dock_kiosk", "darkmetal", 0.0, 0.0, 8.0, 170.0, 34.0, 76.0)
    kf.box("dock_kiosk_screen", "screen", 17.5, 0.0, 100.0, 150.0, 1.4, 60.0)
    kf.box("dock_kiosk_band", "glowwarm", 17.5, 0.0, 92.0, 96.0, 1.4, 60.0)
    kf.box("dock_kiosk_cap", "steel", 0.0, 0.0, 170.0, 176.0, 42.0, 84.0)
    kf.text("dock_kiosk_text", brand, 18.5, 0.0, 158.0, 7.0, (240, 244, 248), yaw=0.0)
    kf.text("dock_kiosk_sub", "E-SCOOTERS", 18.5, 0.0, 70.0, 5.0, (235, 240, 245), yaw=0.0)
    kf.light("dock_kiosk_light", 20.0, 0.0, 120.0, 120.0, 420.0, (200, 225, 255))
    litter_bin(sf, 70.0, -270.0, 0.0)
    bump("scooter docks")
    return True


# ------------------------------------------------------------------ glass bus shelter
def bus_shelter(b, clear, f, lx, ly, yaw, route, ad, block):
    """A steel-framed glass shelter with a metal roof, lit soffit, bench, route panel, lit ad panel and a bin."""
    w, d, h = 300.0, 640.0, 330.0
    sx, sy = f.world(lx, ly)
    fyaw = f.yaw + yaw
    got = pad(clear, Frame(b, sx, sy, 0.0, fyaw), 0.0, 0.0, w, d, h, f"bus shelter {block}")
    if got is None:
        return False
    base, top = got
    sf = Frame(b, sx, sy, top, fyaw)
    sf.box("sh_pad", "pavers", 0.0, 0.0, base - top, 0.0, w, d)
    for s in (-1.0, 1.0):
        sf.box("sh_pad_edge", "darkstone", 0.0, s * (d / 2.0 - 9.0), base - top, 0.5, w, 18.0)
        sf.box("sh_pad_edge", "darkstone", s * (w / 2.0 - 9.0), 0.0, base - top, 0.5, 18.0, d - 36.0)
    # posts
    for px in (-115.0, 115.0):
        for py in (-290.0, 290.0):
            sf.box("sh_post", "black", px, py, 0.0, 272.0, 7.0, 7.0)
    # glass back and sides (thin, inset in the posts) with a bottom channel
    sf.box("sh_glass_back", "glass", -113.0, 0.0, 10.0, 244.0, 2.0, d - 70.0)
    sf.box("sh_glass_channel", "black", -113.0, 0.0, 0.0, 10.0, 4.0, d - 66.0)
    for py in (-290.0, 290.0):
        sf.box("sh_glass_side", "glass", 0.0, py, 10.0, 244.0, w - 70.0, 2.0)
        sf.box("sh_glass_channel", "black", 0.0, py, 0.0, 10.0, w - 66.0, 4.0)
    for py in (-290.0, 290.0):
        sf.box("sh_mullion", "black", 0.0, py - 1.0, 244.0, 250.0, w - 66.0, 5.0)
    sf.box("sh_mullion_back", "black", -114.0, 0.0, 244.0, 250.0, 5.0, d - 66.0)
    sf.box("sh_mullion_mid", "black", -113.0, 0.0, 24.0, 248.0, 3.0, 5.0)
    # roof
    sf.box("sh_roof", "roofmetal", 0.0, 0.0, 272.0, 284.0, w + 30.0, d + 30.0)
    sf.box("sh_roof_band", "white", 0.0, 0.0, 266.0, 272.0, w + 20.0, d + 20.0)
    sf.box("sh_soffit", "glowwhite", -40.0, 0.0, 262.0, 266.0, 150.0, d - 120.0)
    # bench (slatted, faces +x, outward)
    for k in range(4):
        sf.box("sh_bench_slat", "pale", -73.0 + k * 10.5, 0.0, 44.0, 50.0, 9.0, 380.0)
    for py in (-160.0, 160.0):
        sf.box("sh_bench_leg", "black", -55.0, py, 0.0, 44.0, 6.0, 8.0)
    for k in range(4):
        sf.box("sh_bench_back", "pale", -78.0, 0.0, 52.0 + k * 11.5, 62.0 + k * 11.5, 4.0, 380.0, pitch=-6.0)
    # route panel on its own post
    sf.box("sh_route_post", "black", -100.0, -230.0, 0.0, 82.0, 8.0, 8.0)
    sf.box("sh_route_frame", "black", -100.0, -230.0, 80.0, 220.0, 8.0, 60.0)
    sf.box("sh_route_panel", "glowwhite", -95.8, -230.0, 88.0, 212.0, 1.6, 50.0)
    sf.text("sh_route_text", route, -94.5, -230.0, 190.0, 10.0, (28, 34, 44), yaw=0.0)
    sf.text("sh_route_sub", "NEXT 4 MIN", -94.5, -230.0, 165.0, 7.5, (40, 46, 56), yaw=0.0)
    # ad panel (double-sided) on a stone base, kept inside the +y glass side wall (glass at y 290, base 116 deep)
    ad_y = 225.0
    sf.box("sh_ad_base", "granite", 0.0, ad_y, 0.0, 12.0, 20.0, 116.0)
    sf.box("sh_ad_frame", "black", 0.0, ad_y, 12.0, 224.0, 16.0, 110.0)
    for s in (-1.0, 1.0):
        sf.box("sh_ad_face", "glowwhite", s * 9.2, ad_y, 20.0, 220.0, 1.2, 100.0)
        sf.box("sh_ad_color", "glowcool" if s > 0 else "glowwarm", s * 9.9, ad_y, 52.0, 210.0, 0.8, 92.0)
        # photoreal: was s * 10.4, 1 mm off the colour face (outer 10.3); now 0.6 cm proud, no flicker
        sf.text("sh_ad_text", ad, s * 10.9, ad_y, 178.0, 9.5, (245, 248, 250), yaw=0.0 if s > 0 else 180.0)
        sf.text("sh_ad_sub", "MERIDIAN TECH PARK", s * 10.9, ad_y, 112.0, 6.5, (30, 36, 44),
                yaw=0.0 if s > 0 else 180.0)
    # inside the -y glass side wall (y -290): a bin at -275 with its 32 cm body reached -307 through the glass
    litter_bin(sf, 0.0, -250.0, 0.0)
    sf.light("sh_light", -20.0, 0.0, 250.0, 260.0, 900.0, (235, 230, 215))
    bump("bus shelters")
    return True


# ------------------------------------------------------------------ wayfinding totem
def wayfinding(b, clear, f, lx, ly, yaw, title, dests, block):
    """A slim dark-metal totem with a lit face, the park name, two arrow lines and a small map."""
    h = 340.0
    sx, sy = f.world(lx, ly)
    fyaw = f.yaw + yaw
    z = spot_ok(clear, Frame(b, sx, sy, 0.0, fyaw), 0.0, 0.0, 50.0, 55.0, h, f"wayfinding {block}")
    if z is None:
        return False
    tf = Frame(b, sx, sy, z, fyaw)
    tf.box("tot_base", "granite", 0.0, 0.0, -6.0, 6.0, 90.0, 100.0)
    tf.box("tot_body", "darkmetal", 0.0, 0.0, 6.0, 300.0, 28.0, 76.0)
    tf.box("tot_body_fin", "steel", 0.0, 0.0, 300.0, 308.0, 34.0, 84.0)
    tf.box("tot_strip", "glowwarm", 0.0, 0.0, 308.0, 312.0, 18.0, 60.0)
    tf.box("tot_face_frame", "black", 14.5, 0.0, 36.0, 286.0, 3.0, 70.0)
    tf.box("tot_face", "glowwhite", 16.0, 0.0, 40.0, 282.0, 1.2, 64.0)
    words = title.split()
    tf.text("tot_title", words[0], 17.2, 0.0, 262.0, 9.0, (24, 30, 40), yaw=0.0)
    tf.text("tot_sub", " ".join(words[1:]), 17.2, 0.0, 245.0, 6.0, (40, 46, 56), yaw=0.0)
    tf.box("tot_rule", "black", 17.0, 0.0, 234.0, 235.0, 0.6, 60.0)
    tf.text("tot_dest0", dests[0] + "  >", 17.2, 0.0, 215.0, 6.5, (32, 38, 48), yaw=0.0)
    tf.text("tot_dest1", "<  " + dests[1], 17.2, 0.0, 196.0, 6.5, (32, 38, 48), yaw=0.0)
    # photoreal: the map sat at 17.0, its back exactly coplanar with the lit face outer (16.6); the map and its
    # details now sit 0.2 cm further out, so no two faces share a plane
    tf.box("tot_map", "concrete", 17.2, 0.0, 80.0, 170.0, 0.8, 56.0)
    tf.box("tot_map_path", "white", 17.8, 0.0, 96.0, 154.0, 0.6, 4.0)
    tf.box("tot_map_path", "white", 17.8, -12.0, 120.0, 123.0, 0.6, 26.0)
    tf.box("tot_map_water", "glowcool", 17.8, 14.0, 132.0, 148.0, 0.6, 10.0)
    tf.box("tot_map_dot", "glowwarm", 17.9, 0.0, 120.0, 124.0, 0.5, 5.0)
    tf.cyl("tot_uplight", "lens", 24.0, 0.0, 6.0, 8.0, 7.0)
    bump("wayfinding totems")
    return True


# ------------------------------------------------------------------ outdoor work pod
def work_pod(b, clear, f, lx, ly, yaw, name, block):
    """A glass-and-steel one-person work pod with a desk, monitor, chair, power, planted roof and a sign."""
    w, d, h = 420.0, 480.0, 420.0
    sx, sy = f.world(lx, ly)
    fyaw = f.yaw + yaw
    got = pad(clear, Frame(b, sx, sy, 0.0, fyaw), 0.0, 0.0, w, d, h, f"work pod {block}")
    if got is None:
        return False
    base, top = got
    pf = Frame(b, sx, sy, top, fyaw)
    pf.box("pod_pad", "pavers", 0.0, 0.0, base - top, 0.0, w, d)
    for s in (-1.0, 1.0):
        pf.box("pod_pad_edge", "darkstone", 0.0, s * (d / 2.0 - 9.0), base - top, 0.5, w, 18.0)
        pf.box("pod_pad_edge", "darkstone", s * (w / 2.0 - 9.0), 0.0, base - top, 0.5, 18.0, d - 36.0)
    pf.box("pod_floor", "pave_light", 0.0, 0.0, 0.0, 6.0, 330.0, 390.0)
    # corner posts
    for px in (-150.0, 150.0):
        for py in (-185.0, 185.0):
            pf.box("pod_post", "black", px, py, 6.0, 306.0, 8.0, 8.0)
    # glass: back wall and two sides, front with a door gap (butt on the floor top at 6, like the posts)
    pf.box("pod_glass_back", "glass", -148.0, 0.0, 6.0, 292.0, 2.0, 362.0)
    for py in (-185.0, 185.0):
        pf.box("pod_glass_side", "glass", 0.0, py, 6.0, 292.0, 292.0, 2.0)
    for s in (-1.0, 1.0):
        pf.box("pod_glass_front", "glass", 148.0, s * 110.5, 6.0, 292.0, 2.0, 141.0)
        pf.box("pod_door_jamb", "black", 148.0, s * 40.0, 6.0, 292.0, 4.0, 4.0)
    pf.box("pod_door_header", "black", 148.0, 0.0, 292.0, 296.0, 4.0, 80.0)
    pf.box("pod_mullion_back", "black", -148.0, 0.0, 20.0, 292.0, 4.0, 4.0)
    for px in (-75.0, 0.0, 75.0):
        pf.box("pod_mullion_side", "black", px, 185.0, 20.0, 292.0, 4.0, 4.0)
        pf.box("pod_mullion_side", "black", px, -185.0, 20.0, 292.0, 4.0, 4.0)
    # roof and planted tray
    pf.box("pod_roof", "roofmetal", 0.0, 0.0, 306.0, 316.0, 340.0, 400.0)
    pf.box("pod_roof_band", "white", 0.0, 0.0, 302.0, 306.0, 360.0, 420.0)
    pf.box("pod_roof_tray", "roofgreen", -20.0, 0.0, 316.0, 322.0, 220.0, 300.0)
    for i in range(3):
        pf.ell("pod_roof_shrub", "shrub", -70.0 + i * 60.0, -80.0 + i * 80.0, 336.0, 34.0, 30.0, 22.0)
    pf.box("pod_roof_unit", "roofmetal", 95.0, 130.0, 322.0, 350.0, 66.0, 56.0)
    pf.box("pod_roof_unit_louvre", "darkmetal", 95.0, 158.2, 328.0, 344.0, 50.0, 2.0)
    # interior: desk against the back wall, monitor facing the chair
    pf.box("pod_desk_top", "tabletop", -92.0, 20.0, 74.0, 79.0, 66.0, 170.0)
    for py in (-50.0, 90.0):
        pf.box("pod_desk_leg", "black", -92.0, py, 6.0, 74.0, 5.0, 5.0)
    pf.box("pod_monitor_stand", "black", -116.0, 20.0, 79.0, 96.0, 10.0, 20.0)
    pf.box("pod_monitor", "black", -116.0, 20.0, 96.0, 136.0, 3.0, 70.0)
    pf.box("pod_screen", "screen", -114.2, 20.0, 100.0, 132.0, 0.8, 62.0)
    pf.box("pod_keyboard", "darkmetal", -76.0, 20.0, 79.0, 81.0, 18.0, 44.0)
    # task chair facing the desk (faces -x), on the pod floor
    cf = pf.sub(-20.0, 20.0, 180.0, 6.0)
    cf.box("pod_chair_seat", "fabric", 0.0, 0.0, 44.0, 52.0, 44.0, 44.0)
    cf.box("pod_chair_back", "fabric", -20.0, 0.0, 52.0, 96.0, 5.0, 40.0, pitch=-8.0)
    cf.cyl("pod_chair_post", "black", 0.0, 0.0, 16.0, 44.0, 3.0)
    for dy in (-1.0, 1.0):
        cf.box("pod_chair_leg", "black", 0.0, dy * 16.0, 0.0, 16.0, 4.0, 4.0)   # was 2..16, floating 2 cm
        # while the casters touched the floor; now butt on the floor, meeting the post
    cf.rod("pod_chair_wheel", "black", 0.0, 0.0, 4.0, 6.0, 4.0, roll=90.0)
    # power bollard and whiteboard
    pf.box("pod_power", "darkmetal", 105.0, 150.0, 6.0, 96.0, 16.0, 16.0)
    pf.box("pod_power_led", "glowwarm", 105.0, 158.2, 76.0, 90.0, 12.0, 1.0)
    pf.box("pod_board", "glowwhite", -144.6, 60.0, 150.0, 220.0, 1.4, 120.0)
    pf.box("pod_board_frame", "black", -145.8, 60.0, 146.0, 224.0, 1.6, 126.0)
    pf.box("pod_soffit", "glowwhite", 0.0, 0.0, 292.0, 296.0, 260.0, 330.0)
    for hx in (-100.0, 100.0):   # photoreal: the lit ceiling floated between the walls (was the only unmounted
        for hy in (-130.0, 130.0):   # piece in the pod); four slim hangers tie it to the roof band above, butt both ends
            pf.box("pod_soffit_hanger", "black", hx, hy, 296.0, 302.0, 3.0, 3.0)
    # outside sign over the door: butt-mounted on the front glass (face at 149), not floating 3 cm off it
    # (photoreal: the frame ran 152..160 with no mount); face 1.2 proud of the frame, text 0.8 proud of the face
    pf.box("pod_sign_frame", "black", 153.0, 0.0, 232.0, 272.0, 8.0, 130.0)
    pf.box("pod_sign_face", "glowwhite", 157.5, 0.0, 236.0, 268.0, 1.4, 122.0)
    pf.text("pod_sign_text", name, 159.0, 0.0, 258.0, 9.0, (28, 34, 44), yaw=0.0)
    pf.box("pod_sign_dot", "glowwarm", 158.5, 46.0, 246.0, 254.0, 1.0, 8.0)
    pf.box("pod_threshold", "granite", 160.0, 0.0, 0.0, 6.5, 20.0, 80.0)
    # inside the -y glass side wall (y -185): at ly -140 the 100 cm planter ran -190..-90 through the glass
    planter_box(pf, 80.0, -120.0, 6.0, length=100.0, width=40.0, flowers="flower_white")
    pf.light("pod_light", 0.0, 0.0, 270.0, 220.0, 700.0, (240, 235, 220))
    bump("work pods")
    return True


# ------------------------------------------------------------------ per-block build
def candidates(rng, radii, alongs, reach, front_gap=1000.0, limit=16):
    """Shuffled (lx, ly, side yaw) spots round a block: sides turned to the block's own front, the front
    entrance band left clear, and nothing whose footprint could pass the block line (LINE). At most `limit`
    spots are tried, so a dense block can't churn through hundreds of ground traces."""
    out = []
    for side in (0.0, 90.0, 180.0, -90.0):
        for r in radii:
            for u in alongs:
                if side == 0.0 and abs(u) < front_gap:
                    continue
                if abs(u) < 500.0:            # a walk out of the block runs on every side's centre line
                    continue
                x, y = rel(0.0, 0.0, side, r, u)
                if max(abs(x), abs(y)) + reach > LINE:
                    continue
                out.append((x, y, side))
    rng.shuffle(out)
    return out[:limit]


def build_block(b, clear, rng, block, i):
    """One block's life layer: a work pod, a shelter, a scooter dock, two totems and two seating groups."""
    cx, cy = block_centre(block)
    fy = front_yaw(block)
    f = Frame(b, cx, cy, 0.0, fy)
    n = 0
    name = POD_NAMES[i % len(POD_NAMES)]

    for lx, ly, side in candidates(rng, (2500.0, 3000.0, 2200.0, 3400.0, 3900.0, 3700.0),
                                  (-1800.0, 0.0, 1800.0, 900.0, -900.0), reach=360.0):
        if work_pod(b, clear, f, lx, ly, side, name, block):
            n += 1
            break
    for lx, ly, side in candidates(rng, (3900.0, 4050.0, 3700.0, 3500.0),
                                  (-2700.0, -1800.0, -900.0, 900.0, 1800.0, 2700.0), reach=300.0):
        if bus_shelter(b, clear, f, lx, ly, side, ROUTES[i % len(ROUTES)], SHELTER_ADS[i % len(SHELTER_ADS)], block):
            n += 1
            break
    for lx, ly, side in candidates(rng, (3900.0, 3700.0, 4050.0, 3500.0),
                                  (-2500.0, -1500.0, -500.0, 500.0, 1500.0, 2500.0), reach=260.0):
        if scooter_dock(b, clear, f, lx, ly, side, DOCK_BRANDS[i % len(DOCK_BRANDS)], block):
            n += 1
            break
    t0, t1 = TOTEM_DESTS[i % len(TOTEM_DESTS)]
    k = 0
    for lx, ly, side in candidates(rng, (4050.0, 3850.0, 3650.0, 4200.0), (-3600.0, 3600.0, -2800.0, 2800.0,
                                                                          -1200.0, 1200.0), reach=60.0):
        if k >= 2:
            break
        if wayfinding(b, clear, f, lx, ly, side, "MERIDIAN TECH PARK", (t0, t1) if k == 0 else (t1, t0), block):
            k += 1
            n += 1
    for kind in (0, 1):
        for lx, ly, side in candidates(rng, (2200.0, 2800.0, 3300.0, 1800.0, 3600.0),
                                      (-1500.0, 0.0, 1500.0, 700.0, -700.0), reach=360.0, front_gap=600.0):
            if seating_group(b, clear, f, lx, ly, side, kind, block, rng):
                n += 1
                break
    log(f"{block}: {n} features")
    return n


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    blocks = DP.theme_blocks(THEME)
    log(f"blocks: {', '.join(blocks)}")
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for i, block in enumerate(blocks):
        rng = random.Random(OP.seed("life-" + block))
        local = Batch()
        try:
            build_block(local, clear, rng, block, i)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if local.count() > 0 or local.texts or local.lights:
            batch.merge(local)
            log(f"{block}: built")
        else:
            SKIPPED.append(block)
            log(f"{block}: nothing clear, block left empty")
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
