"""r3_lakeside_life: Lakeside street life, ring 3 north (job 349 of the office swarm).

SWARM.md job table, row 349, word for word:
"| 349 | `r3_lakeside_life` | Lakeside street life: lakeside cafe decks with string lights, paddle-boat docks,
lake-view benches, lit jetty lamps, bikes | `lakl_` | `City/Ring3/Lakeside/Life` | 191 | open |"

SWARM.md, "Ring 3 life (349-359, Dec 13): add-only", word for word (the part that binds this job):
"Layer 2 for ring 3, the same way Ring 2 life (143-150) was done: what stands on and between the buildings 190-198 put
up, loaded with places to hang out (Ryan's utopia rule). Read that district's script first (`r3_lakeside.py` etc.)
and match its look; find its buildings at run time with `city_clear.Clearance` and dress around them, never through
them. Stand everything on `clear.ground(x, y)`, and where that finds nothing or only water, skip the spot and log it
(ring 3's landscape is unchecked). Stay off asphalt except parked and moving cars (357); keep kerbs, crossings and
building doors clear. Stay inside your district's blocks from `outskirts_plan.DISTRICTS_RING3` (357-359 cover all of
ring 3). Invented names only, no real brands, no people, no browns on furniture. 359 `r3_seams` works like 187
`r2_seams`: new pieces only, matching `ring3_roads_r.py`/`ring2_roads.py`. Every RULES.md pass holds (bug pass,
cleanup pass, photoreal bar, cross-check by another AI family)."

What it builds (label prefix lakl_, folder City/Ring3/Lakeside/Life; engine shapes and existing materials only, no new
assets, no people, no brands, no browns). The Lakeside district is A-D x N8-N9 (ring 3 north, from
outskirts_plan.DISTRICTS_RING3) and is built by r3_lakeside.py (job 191, prefix lakx_). This job reads what is really
in the level at run time and dresses it:
  - the lakes are found by scanning the lakx_ lake_water instances (never guessed from the plan): each gives its
    centre, water surface height and water radii;
  - big oval lakes (r3_lakeside's 27 m-radius lakes, not the park's small pond) get:
      - a lakeside cafe deck on the promenade band facing the water: a stone platform with a metal edge, a coffee
        kiosk with a lit back bar, a canopy and an invented name, three bistro tables with umbrellas, planter boxes
        and three runs of sagging string lights on black posts, plus a warm shadowless point light;
      - a paddle-boat dock: a plank jetty on dark piles out over the water, bollards and cleats, three lit jetty
        lamps, a step up from the promenade, a rental kiosk with an invented name and three moored paddle boats;
      - lake-view benches round the water, facing it, and a bike rack with painted bikes.
  - the park pond gets lake-view benches too.
  - every block with no water gets a light street dressing: two promenade benches and a bike rack.
Everything is checked with one city_clear.Clearance (own prefix lakl_) before it is placed and claimed after; a spot
with no ground, only water, a slope, or something in the way is skipped and logged.

Photoreal pass (job 456 `pass_r3_lakeside_life`, edits this script in place: same lakl_ prefix, same folder, same
placements unless a piece was plainly wrong, as logged below):
  - benches are built from the real ParkX meshes (SM_ParkX_SlatSeat/SlatBack slats in M_ParkX_BenchSlat on
    SM_ParkX_Bar black frames with arms) instead of steel boxes on solid end panels;
  - planter shrubs are the real SM_ext_shrub mesh on exposed soil (the old stone lip was one solid slab over the
    soil, so the shrubs grew out of stone); the lip is now four rim pieces round the opening;
  - cafe umbrellas are one cone canopy with ribs and a rim ring (the old four panels overlapped each other);
  - bikes have spoked wheels (tyre and rim rings built from tube segments, ten spokes a wheel) and stand in real
    inverted-U staple racks they are aligned with (they used to stand half a gap away from the posts);
  - the paddle-wheel stern is completed (its spokes covered only half the wheel) and gains flat paddles, slatted
    seats and a canopy edge band instead of a black slab on top of the canopy;
  - kiosk glass fronts gain dark mullions and rails, the cafe kiosk a kick plate, brass foot rail, shelf bottles,
    a machine drip tray and cushioned stools; bistro chairs are slatted with back posts instead of solid slabs
    and their tables gain cups; jetty-lamp corner posts stand proud of the glass instead of flush with it, and
    the life ring's white centre sits half a centimetre proud of its face instead of sticking 3 cm out of it.
No placement moves except the bikes lining up with their racks (same rack spots, pad widened to hold the wheels)
and each paddle boat's flagpole moving onto its deck (it floated past the deck edge before).

What it does not do:
- It never touches an actor it did not make: at the start it destroys only actors labelled lakl_*, and it hides
  nothing. Removes: nothing.
- It never edits, moves, rescales or re-materials a lakx_ building or any other job's piece.
- It stays inside the Lakeside district's blocks (A-D x N8-N9): every piece is on a block band or over a lake inside
  its block; nothing lands on a street, kerb or crossing.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material). Lights and lit
  pieces never cast shadows.

Run in the live editor (PC session only, after job 191 r3_lakeside):
    py "Scripts/r3_lakeside_life.py"
Log: r3_lakeside_life.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

P = "lakl_"
FOLDER = "City/Ring3/Lakeside/Life"
THEME = "lakeside"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
RB = "/Game/City/RealBuildings/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_White"],
    "stone_light": [SF + "MI_SF_StoneLight", PLZ + "M_PLZ_White"],
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "marble": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "concrete": [PLZ + "M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_BrushedSteel"],
    "glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper", PLZ + "M_PLZ_Glow"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", RB + "M_RB_Lantern"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
    "pavers": [LX + "M_Lifex_PaverField", PD + "MI_ParkX_Pave"],
    "pavers_light": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "MI_ParkX_Leaf_lime"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Stone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_slat": [PD + "M_ParkX_BenchSlat", PLZ + "M_PLZ_White"],
    "bench_black": [PD + "M_ParkX_BlackMetal", SF + "MI_SF_BlackMetal"],
    "table_top": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "boat_white": ["/Game/Bay/M_Bay_BoatWhite"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "warm": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", PLZ + "M_PLZ_Glow"],
}

# Invented names only (never a real business), one pool per kind.
NAMES = {
    "cafe": ["The Lakeside Perch", "Heron & Oar Coffee", "Stillwater Espresso", "The Jetty Cup",
             "North Shore Roast", "The Lantern Cafe", "Mist & Moor", "The Blue Heron", "Coping Stone Coffee",
             "The Willows Kiosk", "Fenwick & Fern", "The Quiet Current Cafe"],
    "dock": ["Heron Paddle Boats", "The Oar House", "Stillwater Paddles", "The Boat Locker",
             "Larkspur Boats", "The Keel Shed", "Merrow Boat Hire", "The Lantern Dock"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly"]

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

# Real meshes on main for the photoreal pass (paths verified under unreal/Content/ on this branch; load_materials
# re-checks them before anything is destroyed). SlatSeat is 180 long (y) x 9 deep (x) x 4 thick (z), centred;
# SlatBack is 180 x 3 x 8, centred; Bar is a 100 cm chamfered bar, centred, scaled per instance like the cube.
# SM_ext_shrub is a ~1 m strap-leaf shrub whose pivot is at the soil.
SLAT_SEAT = PD + "SM_ParkX_SlatSeat"
SLAT_BACK = PD + "SM_ParkX_SlatBack"
BAR = PD + "SM_ParkX_Bar"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
REAL_MESHES = (SLAT_SEAT, SLAT_BACK, BAR, SHRUB)

BLOCK = 9000.0
HALF = BLOCK / 2.0                    # the block line
PAVE_LINE = HALF - 3.0                # r3_lakeside's pavement edge, just inside job 190's sidewalk


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
    for path in REAL_MESHES:
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"real mesh for the photoreal pass is missing on main: {path}")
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


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run names the same)."""

    def __init__(self):
        self.rng = random.Random(OP.seed("lakl-names"))
        self.pools = {k: list(v) for k, v in NAMES.items()}
        for pool in self.pools.values():
            self.rng.shuffle(pool)
        self.used = set()

    def pop(self, kind):
        while self.pools.get(kind):
            n = self.pools[kind].pop()
            if n not in self.used:
                self.used.add(n)
                return n
        tail = "Cafe" if kind == "cafe" else "Boats"
        for _ in range(1000):
            n = f"The {self.rng.choice(NAME_STEMS)} {tail}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError(f"no free {kind} name")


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use on the base material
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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "glass", "warm")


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

    def put_mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        """A real mesh instance at raw scale (sx, sy, sz are scale factors, not cm)."""
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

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

    def meshc(self, label, mesh, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        """A centred-origin real mesh sized in cm (like boxc, but a real mesh instead of the engine cube)."""
        x, y = self.world(lx, ly)
        self.b.put_mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll,
                        sx / 100.0, sy / 100.0, sz / 100.0)

    def mesh_base(self, label, mesh, mk, lx, ly, z0, scale, yaw=0.0):
        """A real mesh whose pivot is at its base (the shrub), placed at local z0 at a uniform scale."""
        x, y = self.world(lx, ly)
        self.b.put_mesh(label, mesh, mk, x, y, self.oz + z0, self.yaw + yaw, 0.0, 0.0, scale, scale, scale)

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


# ------------------------------------------------------------------ ground and spots
WATER_WORDS = ("water", "pond", "pool", "jet", "fountain")
# lakx_ ground-level surfaces this job may stand on (bands, plinths, decks, terraces, lawns, paths, the lake rim).
ALLOWED_LAKX_GROUND = ("pave", "plinth", "deck", "terrace", "lawn", "path", "floor", "step", "rim", "coping",
                       "island")


def ground_hit(clear, x, y, z_top=60000.0):
    """(z, actor label) of what clear.ground(x, y) would stand on, the hit actor kept so roofs and water can be
    rejected by label. Mirrors Clearance.ground's HLOD and mid-obstacle skips."""
    if clear._ignore is None:
        clear._ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    ignore = list(clear._ignore)
    for _ in range(12):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, z_top),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                   unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        if a is None:
            return z, ""
        label = a.get_actor_label()
        if a.get_class().get_name().startswith(CC._HLOD_CLASSES) or "HLOD" in label \
                or clear._obstacle_top(x, y, z):
            ignore.append(a)
            continue
        return z, label
    return None, ""


def land(clear, x, y):
    """Ground z at x, y, or None when there is no ground, it is water, or it is a lakx_ building roof/structure."""
    z, label = ground_hit(clear, x, y)
    if z is None:
        return None
    low = label.lower()
    if any(w in low for w in WATER_WORDS):
        return None
    if label.startswith("lakx_") and not any(w in low for w in ALLOWED_LAKX_GROUND):
        return None
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def flat_ground(clear, cx, cy, w, d, yaw, max_var=50.0):
    """(lowest, highest) ground over a 3 x 3 grid across a w x d rectangle, or None if any sample has no ground or
    the ground varies more than max_var (a deck must sit flat)."""
    zs = []
    for i in range(3):
        for j in range(3):
            x, y = rel(cx, cy, yaw, (i / 2.0 - 0.5) * w, (j / 2.0 - 0.5) * d)
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    if max(zs) - min(zs) > max_var:
        return None
    return min(zs), max(zs)


def spot_ok(clear, f, lx, ly, hx, hy, h, what, sink=2.0):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None.
    sink is how far the check reaches into the surface it stands on (keeps that surface out of the check)."""
    wx, wy = f.world(lx, ly)
    z = land(clear, wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - sink, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - sink, z + h)
    return z


def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


# ------------------------------------------------------------------ the district's lakes
def find_lakes():
    """Every lake r3_lakeside made, read from its lakx_ lake_water sphere instances: x, y, z (the water's top
    surface), rw/rh (its water radii). Nothing is guessed from the plan; the park's pond is in here too."""
    lakes = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("lakx_") or "lake_water" not in label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            sm = c.static_mesh
            if sm is None or "Sphere" not in sm.get_name():
                continue
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                lakes.append({"x": t.translation.x, "y": t.translation.y,
                              "z": t.translation.z + t.scale3d.z * 50.0,
                              "rw": t.scale3d.x * 50.0, "rh": t.scale3d.y * 50.0})
    uniq = []
    for lk in lakes:
        if all(math.hypot(lk["x"] - o["x"], lk["y"] - o["y"]) > 100.0 for o in uniq):
            uniq.append(lk)
    log(f"lakes found (lakx_ lake_water instances): {len(uniq)}")
    for lk in uniq:
        log(f"  lake at ({lk['x']:.0f}, {lk['y']:.0f}) water {lk['z']:.0f}, radii {lk['rw']:.0f} x {lk['rh']:.0f}")
    return uniq


def in_block(lk, block, pad=600.0):
    x0, x1, y0, y1 = OP.block(block)
    return x0 - pad <= lk["x"] <= x1 + pad and y0 - pad <= lk["y"] <= y1 + pad


# ------------------------------------------------------------------ small parts
def tube(f, label, mk, p0, p1, r):
    """A round member between two local points (lx, ly, z)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 0.5:
        return
    pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    f.rod(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0, ln, r, yaw=yaw,
          pitch=pitch)


def bench(f, lx, ly, z0, yaw):
    """A promenade bench, 1.8 m: real ParkX slats (five seat, two back) on chamfered-bar black frames with arms
    on front posts. Faces local -x: seat front edge at -25.5, back posts behind the back slats at x 26..31.
    Legs sink 2 cm into the ground; the seat rail sits just under the slats (slat underside z 44)."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(5):
        bf.meshc("bench_slat_seat", SLAT_SEAT, "bench_slat", -21.0 + k * 10.5, 0.0, 46.0, 9.0, 180.0, 4.0)
    for k in range(2):
        bf.meshc("bench_slat_back", SLAT_BACK, "bench_slat", 25.0, 0.0, 63.0 + k * 11.0, 3.0, 180.0, 8.0)
    for sy in (-80.0, 80.0):
        bf.meshc("bench_frame", BAR, "bench_black", -20.0, sy, 21.0, 5.0, 6.0, 46.0)    # front leg, to the slats
        bf.meshc("bench_frame", BAR, "bench_black", 28.5, sy, 38.0, 5.0, 6.0, 80.0)    # rear leg up as back post
        bf.meshc("bench_rail", BAR, "bench_black", 1.0, sy, 39.0, 58.0, 4.0, 6.0)      # seat rail under the slats
        bf.meshc("bench_arm_post", BAR, "bench_black", -20.0, sy, 55.0, 4.0, 5.0, 24.0)
        bf.meshc("bench_arm", BAR, "bench_black", 2.0, sy, 68.0, 54.0, 5.0, 4.0)       # armrest, post to back post
    bump("benches")


def jetty_lamp(f, lx, ly, z0, h=280.0):
    """A short lit jetty lamp: anchor plate, slim pole, brass collar, warm glass lantern and a cap."""
    f.box("jlamp_plate", "black", lx, ly, z0 - 2.0, z0 + 4.0, 30.0, 30.0)
    f.cyl("jlamp_pole", "black", lx, ly, z0 + 3.0, z0 + h - 30.0, 5.0)
    f.cyl("jlamp_collar", "brass", lx, ly, z0 + h - 32.0, z0 + h - 26.0, 7.0)
    f.box("jlamp_glass", "lantern", lx, ly, z0 + h - 26.0, z0 + h + 8.0, 24.0, 24.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("jlamp_frame", "black", lx + sx * 12.5, ly + sy * 12.5, z0 + h - 26.0, z0 + h + 8.0, 2.0, 2.0)
    f.cone("jlamp_cap", "black", lx, ly, z0 + h + 6.0, z0 + h + 24.0, 20.0)
    bump("jetty lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with slatted bistro chairs facing it, cups on top and, if umbrella, a round cone
    parasol over it: one canopy (the old four pitched panels overlapped each other), ribs under it, a rim ring."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_apron", "black", lx, ly, z0 + 65.0, z0 + 72.0, 26.0)
    f.cyl("cafe_stem", "black", lx, ly, z0 - 2.0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for dx, dy in ((18.0, 10.0), (-16.0, -12.0)):
        f.cyl("cafe_saucer", "stone_white", lx + dx, ly + dy, z0 + 75.0, z0 + 77.0, 6.5)
        f.cyl("cafe_cup", "stone_white", lx + dx, ly + dy, z0 + 77.0, z0 + 83.0, 4.5)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        for sx in (-13.0, 0.0, 13.0):
            cf.box("chair_seat", "chair", sx, 0.0, 44.0, 47.0, 11.0, 40.0)
        for zc in (60.0, 76.0):
            cf.box("chair_back", "chair", -20.0, 0.0, zc, zc + 11.0, 3.0, 40.0)
        for dy in (-18.0, 18.0):
            cf.box("chair_post", "black", -22.5, dy, 44.0, 87.0, 3.0, 3.0)   # behind the back slats
            cf.box("chair_rail", "black", 0.0, dy, 40.0, 44.0, 38.0, 3.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, -2.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        f.cone("umb_canopy", umbrella, lx, ly, z0 + 226.0, z0 + 264.0, 118.0)
        rim = []
        for k in range(12):
            rim.append(rel(lx, ly, k * 30.0, 116.0, 0.0))
        for k in range(12):
            p0, p1 = rim[k], rim[(k + 1) % 12]
            tube(f, "umb_rim", "black", (p0[0], p0[1], z0 + 226.0), (p1[0], p1[1], z0 + 226.0), 1.0)
        for k in range(6):
            rx, ry = rel(lx, ly, k * 60.0, 112.0, 0.0)
            tube(f, "umb_rib", "black", (lx, ly, z0 + 250.0), (rx, ry, z0 + 228.0), 1.1)
        f.cyl("umb_finial", "black", lx, ly, z0 + 258.0, z0 + 274.0, 3.5)
    bump("cafe tables")


def planter_box(f, rng, lx, ly, z0, w=110.0, d=60.0, h=52.0):
    """A low stone planter: four rim pieces round an open soil bed (not one solid slab over the soil), two real
    SM_ext_shrub shrubs planted on the soil and a flower cluster at their feet."""
    f.box("pl_box", "planter", lx, ly, z0 - 2.0, z0 + h, w, d)
    for sy in (-1.0, 1.0):
        f.box("pl_lip", "stone_light", lx, ly + sy * d / 2.0, z0 + h, z0 + h + 4.0, w + 8.0, 8.0)
    for sx in (-1.0, 1.0):
        f.box("pl_lip", "stone_light", lx + sx * w / 2.0, ly, z0 + h, z0 + h + 4.0, 8.0, d - 8.0)
    f.box("pl_soil", "soil", lx, ly, z0 + h - 4.0, z0 + h + 1.0, w - 8.0, d - 8.0)
    for sx in (-1.0, 1.0):
        f.mesh_base("pl_shrub", SHRUB, "box_leaf", lx + sx * 28.0, ly + rng.uniform(-4.0, 4.0), z0 + h + 1.0,
                    rng.uniform(0.42, 0.55), yaw=rng.uniform(0.0, 360.0))
    f.ell("pl_flower", rng.choice(("flower_white", "flower_red")), lx, ly + d / 2.0 - 10.0, z0 + h + 6.0,
          14.0, 8.0, 6.0)
    bump("planters")


def bike(f, lx, ly, z0, yaw, paint):
    """A city bike on its stand: two spoked wheels (tyre and rim rings of tube segments, ten spokes each),
    a painted diamond frame, bars, seat."""
    bf = f.sub(lx, ly, yaw, z0)
    for dx in (-55.0, 55.0):
        tyre = [(dx + 33.0 * math.cos(2.0 * math.pi * k / 18.0), 0.0,
                 34.0 + 33.0 * math.sin(2.0 * math.pi * k / 18.0)) for k in range(18)]
        for k in range(18):
            tube(bf, "bike_tyre", "tyre", tyre[k], tyre[(k + 1) % 18], 2.6)
        rimpts = [(dx + 28.5 * math.cos(2.0 * math.pi * k / 16.0), 0.0,
                   34.0 + 28.5 * math.sin(2.0 * math.pi * k / 16.0)) for k in range(16)]
        for k in range(16):
            tube(bf, "bike_rim", "steel", rimpts[k], rimpts[(k + 1) % 16], 1.1)
        for k in range(10):
            a = 2.0 * math.pi * k / 10.0
            tube(bf, "bike_spoke", "steel", (dx, 0.0, 34.0),
                 (dx + 27.0 * math.cos(a), 0.0, 34.0 + 27.0 * math.sin(a)), 0.45)
        bf.rod("bike_hub", "black", dx, 0.0, 34.0, 8.0, 3.5, roll=90.0)
    tube(bf, "bike_frame", paint, (-8.0, 0.0, 38.0), (-38.0, 0.0, 90.0), 2.4)     # seat tube
    tube(bf, "bike_frame", paint, (-8.0, 0.0, 38.0), (50.0, 0.0, 78.0), 2.4)      # down tube
    tube(bf, "bike_frame", paint, (-38.0, 0.0, 90.0), (50.0, 0.0, 78.0), 2.4)     # top tube
    tube(bf, "bike_frame", paint, (-55.0, 0.0, 34.0), (-8.0, 0.0, 38.0), 1.8)     # chain stay
    tube(bf, "bike_frame", paint, (-55.0, 0.0, 34.0), (-38.0, 0.0, 90.0), 1.8)    # seat stay
    tube(bf, "bike_frame", paint, (55.0, 0.0, 34.0), (52.0, 0.0, 86.0), 2.0)      # fork
    tube(bf, "bike_frame", paint, (50.0, 0.0, 78.0), (52.0, 0.0, 88.0), 2.6)      # head tube
    tube(bf, "bike_seatpost", "steel", (-38.0, 0.0, 90.0), (-41.0, 0.0, 101.0), 1.6)
    tube(bf, "bike_stem", "steel", (52.0, 0.0, 88.0), (57.0, 0.0, 98.0), 1.6)
    bf.rod("bike_bar", "black", 57.0, 0.0, 99.0, 42.0, 2.0, roll=90.0)
    for sy in (-18.0, 18.0):
        bf.rod("bike_grip", "black", 57.0, sy, 99.0, 9.0, 3.0, roll=90.0)
    bf.box("bike_seat", "black", -42.0, 0.0, 101.0, 105.0, 25.0, 9.0)
    bf.rod("bike_crank", "steel", -8.0, 0.0, 38.0, 2.0, 11.0, roll=90.0)
    for sy in (-12.0, 12.0):
        bf.box("bike_pedal", "black", -8.0, sy, 30.0, 36.0, 8.0, 4.0)
    tube(bf, "bike_stand", "black", (-30.0, 8.0, 0.0), (-44.0, 14.0, 26.0), 1.4)
    bump("bikes")


def bike_rack(b, clear, rng, block, cx, cy, radius, a0):
    """A row of five black steel staple racks on a stone strip, with three painted bikes standing in three of them."""
    paints = ("paint_nero", "paint_perla", "paint_argento")
    n, gap = 5, 95.0
    w = n * gap + 60.0
    for k in range(6):
        a = (a0 + 60.0 + k * 60.0) % 360.0
        px, py = rel(cx, cy, a, radius, 0.0)
        z = land(clear, px, py)
        if z is None:
            continue
        x0, x1, y0, y1 = rect_bounds(px, py, 260.0, w + 120.0, a)
        if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + 130.0, margin=10.0, what=f"bike rack {block}"):
            continue
        clear.claim(x0, x1, y0, y1, z - 10.0, z + 130.0)
        rf = Frame(b, px, py, z, a)
        rf.box("rack_pad", "pavers", 0.0, 0.0, -12.0, 2.0, 190.0, w)
        for i in range(n):
            ly = -(n - 1) * gap / 2.0 + i * gap
            tube(rf, "rack_staple", "black", (-35.0, ly, 2.0), (-35.0, ly, 80.0), 3.2)
            tube(rf, "rack_staple", "black", (-35.0, ly, 80.0), (35.0, ly, 80.0), 3.2)
            tube(rf, "rack_staple", "black", (35.0, ly, 80.0), (35.0, ly, 2.0), 3.2)
        for paint, ly in zip(paints, (-95.0, 0.0, 95.0)):   # each bike stands at its own staple
            bike(rf, 0.0, ly, 2.0, 0.0, paint)
        bump("bike racks")
        return True
    return False


def paddle_boat(f, paint="boat_white"):
    """A pedal boat floating on the lake: two white pontoons with raked bow and stern caps, a deck, two
    slatted bench seats on pedestals, pedals for the front bench, a cream canopy with a black edge band,
    steel rails and a paddle wheel with blades at the stern. f is at the water's top surface, +x the bow."""
    for sy in (-1.0, 1.0):
        f.box("pb_pontoon", paint, -10.0, sy * 62.0, -8.0, 14.0, 240.0, 42.0)
        f.box("pb_pontoon", paint, 145.0, sy * 62.0, -2.0, 16.0, 110.0, 34.0, pitch=28.0)
        f.box("pb_pontoon", paint, -165.0, sy * 62.0, -2.0, 16.0, 110.0, 34.0, pitch=-28.0)
        f.box("pb_rubrail", "black", -10.0, sy * 84.0, 6.0, 10.0, 240.0, 4.0)
    f.box("pb_deck", paint, -10.0, 0.0, 14.0, 20.0, 280.0, 130.0)
    for sx in (-55.0, 40.0):
        f.box("pb_seat_ped", "black", sx, 0.0, 20.0, 36.0, 36.0, 84.0)
        for k in range(3):
            f.box("pb_seat", "black", sx - 13.0 + k * 13.0, 0.0, 36.0, 40.0, 11.0, 104.0)
        for k in range(2):
            f.box("pb_back", "black", sx - 24.0, 0.0, 44.0 + k * 15.0, 54.0 + k * 15.0, 4.0, 104.0, pitch=-8.0)
        for sy in (-1.0, 1.0):
            f.box("pb_back_post", "black", sx - 20.5, sy * 42.0, 40.0, 66.0, 5.0, 5.0)
    f.rod("pb_crank", "steel", 82.0, 0.0, 32.0, 52.0, 2.0, roll=90.0)
    for sy in (-1.0, 1.0):
        f.box("pb_pedal", "black", 82.0, sy * 18.0, 24.0, 40.0, 14.0, 10.0)
        f.box("pb_crank_post", "black", 82.0, sy * 24.0, 20.0, 32.0, 6.0, 6.0)
    for sx in (-90.0, 90.0):
        for sy in (-58.0, 58.0):
            f.cyl("pb_post", "steel", sx, sy, 20.0, 158.0, 2.5)
    f.box("pb_canopy", "umbrella", 0.0, 0.0, 158.0, 165.0, 220.0, 150.0)
    for sy in (-1.0, 1.0):
        f.box("pb_canopy_edge", "black", 0.0, sy * 76.0, 157.0, 166.0, 224.0, 5.0)
    for sx in (-1.0, 1.0):
        f.box("pb_canopy_edge", "black", sx * 111.0, 0.0, 157.0, 166.0, 5.0, 146.0)
    for sy in (-1.0, 1.0):
        tube(f, "pb_rail", "steel", (-150.0, sy * 66.0, 52.0), (110.0, sy * 66.0, 52.0), 1.6)
        for sx in (-140.0, -40.0, 60.0, 100.0):
            f.cyl("pb_rail_post", "steel", sx, sy * 66.0, 20.0, 52.0, 1.6)
    f.rod("pb_wheel", "steel", -175.0, 0.0, 12.0, 8.0, 22.0, roll=90.0)
    for k in range(12):
        a = math.radians(k * 30.0)
        tube(f, "pb_wheel_spoke", "steel", (-175.0, 0.0, 12.0),
             (-175.0 + 20.0 * math.cos(a), 0.0, 12.0 + 20.0 * math.sin(a)), 1.0)
    for k in range(6):
        a = math.radians(k * 60.0 + 15.0)
        f.boxc("pb_wheel_blade", "steel", -175.0 + 13.0 * math.cos(a), 0.0, 12.0 + 13.0 * math.sin(a),
               20.0, 88.0, 2.0, pitch=math.degrees(a))
    f.cyl("pb_flagpole", "steel", 120.0, 0.0, 20.0, 78.0, 1.2)
    f.box("pb_flag", "flower_red", 120.0, 9.0, 64.0, 76.0, 2.0, 16.0)
    bump("paddle boats")


# ------------------------------------------------------------------ string lights
def wire_seg(b, p0, p1, mk="wire", r=0.7):
    """A thin wire between two world points."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
    yaw = math.degrees(math.atan2(dy, dx))
    b.cyl("string_wire", mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0, ln, r,
          yaw=yaw, pitch=pitch)


def string_pole(b, f, lx, ly, h=330.0):
    """One black festoon pole on a deck (its top is f.oz): base plate, slim pole and a cap."""
    x, y = f.world(lx, ly)
    pf = Frame(b, x, y, f.oz, 0.0)
    pf.box("string_base", "black", 0.0, 0.0, -1.0, 5.0, 26.0, 26.0)
    pf.cyl("string_pole", "black", 0.0, 0.0, 4.0, h, 4.5)
    pf.box("string_cap", "black", 0.0, 0.0, h, h + 10.0, 12.0, 12.0)
    bump("string poles")


def string_run(b, f, ax, ay, bx, by, h=330.0, sag=42.0, n=9):
    """A sagging wire of warm bulbs between two pole tops at local (ax, ay) and (bx, by) on a deck (top f.oz)."""
    pa, pb = f.world(ax, ay), f.world(bx, by)
    a = (pa[0], pa[1], f.oz + h)
    c = (pb[0], pb[1], f.oz + h)
    pts = []
    for k in range(n + 1):
        t = k / n
        pts.append((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t,
                    a[2] + (c[2] - a[2]) * t - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        wire_seg(b, pts[j], pts[j + 1])
    for j in range(1, n):
        x, y, z = pts[j]
        b.cyl("string_socket", "black", x, y, z - 2.0, z + 2.0, 1.2)
        b.ell("string_bulb", "bulb", x, y, z - 7.0, 3.6, 3.6, 4.6)
    bump("string runs")


# ------------------------------------------------------------------ the cafe deck
def cafe_kiosk(f, block, name):
    """A coffee kiosk on the deck, facing local -x: counter, glass front, lit back bar, shelves, machine, canopy
    and an invented name above it."""
    f.box("kiosk_body", "stone_white", 145.0, 0.0, 0.0, 100.0, 70.0, 240.0)
    f.box("kiosk_top", "marble", 145.0, 0.0, 100.0, 107.0, 88.0, 256.0)
    f.box("kiosk_back", "stone_white", 180.0, 0.0, 0.0, 236.0, 8.0, 244.0)
    for sy in (-1.0, 1.0):
        f.box("kiosk_side", "stone_white", 145.0, sy * 120.0, 0.0, 236.0, 78.0, 8.0)
    f.box("kiosk_glass", "glass", 108.0, 0.0, 108.0, 228.0, 2.0, 238.0)
    f.box("kiosk_glow", "window_lit", 176.0, 0.0, 112.0, 222.0, 2.0, 228.0)
    for ly in (-79.0, 0.0, 79.0):
        f.box("kiosk_mullion", "dark_metal", 106.5, ly, 108.0, 228.0, 3.0, 5.0)
    f.box("kiosk_mullion", "dark_metal", 106.5, 0.0, 164.0, 170.0, 3.0, 238.0)
    f.box("kiosk_kick", "black", 109.0, 0.0, 0.0, 14.0, 2.0, 240.0)
    tube(f, "kiosk_rail", "steel", (98.0, -110.0, 28.0), (98.0, 110.0, 28.0), 2.2)
    for ly in (-80.0, 0.0, 80.0):
        f.box("kiosk_rail_brk", "black", 103.0, ly, 26.0, 30.0, 14.0, 4.0)
    for sz in (140.0, 178.0, 214.0):
        f.box("kiosk_shelf", "marble", 150.0, 0.0, sz, sz + 4.0, 40.0, 230.0)
    for j, ly in enumerate((-90.0, -45.0, 0.0, 45.0, 90.0)):
        f.cyl("kiosk_bottle", "steel" if j % 2 else "black", 162.0, ly, 144.0, 159.0, 3.0)
        f.cyl("kiosk_bottle", "black" if j % 2 else "steel", 162.0, ly, 182.0, 197.0, 3.0)
    f.box("kiosk_machine", "steel", 140.0, -55.0, 107.0, 152.0, 46.0, 54.0)
    f.box("kiosk_machine_top", "black", 140.0, -55.0, 152.0, 156.0, 40.0, 48.0)
    f.box("kiosk_tray", "black", 118.0, -55.0, 107.0, 110.0, 26.0, 56.0)
    f.box("kiosk_portafilter", "black", 112.0, -55.0, 132.0, 140.0, 10.0, 20.0)
    f.cyl("kiosk_grinder", "black", 140.0, 40.0, 107.0, 140.0, 12.0)
    for k in range(4):
        f.cyl("kiosk_cup", "stone_white", 120.0, -84.0 + k * 26.0, 107.0, 117.0, 5.0)
    f.box("kiosk_canopy", "dark_metal", 130.0, 0.0, 236.0, 246.0, 140.0, 280.0)
    f.box("kiosk_soffit", "warm", 130.0, 0.0, 233.0, 236.0, 120.0, 260.0)
    f.box("kiosk_sign_plate", "black", 106.0, 0.0, 246.0, 272.0, 2.0, 240.0)
    f.text("cafe_name_" + block, name, 104.0, 0.0, 259.0, 16.0, (255, 238, 208), yaw=180.0)
    for sy in (-1.0, 1.0):
        f.cyl("kiosk_stool_leg", "black", 62.0, sy * 55.0, 0.0, 44.0, 3.0)
        f.cyl("kiosk_stool", "marble", 62.0, sy * 55.0, 44.0, 48.0, 16.0)
        f.cyl("kiosk_stool_pad", "black", 62.0, sy * 55.0, 48.0, 52.0, 15.0)
    bump("cafe kiosks")


def cafe_deck(b, clear, rng, block, lake, names):
    """A lakeside cafe deck on the promenade band facing the water, or False (logged) when no spot is clear."""
    for k in range(12):
        a = (OP.seed("lakl-cafe-" + block) % 360 + k * 30.0) % 360.0
        rm = (lake["rw"] + 260.0 + PAVE_LINE) / 2.0
        px, py = rel(lake["x"], lake["y"], a, rm, 0.0)
        g = flat_ground(clear, px, py, 460.0, 660.0, a)
        if g is None:
            continue
        mn, mx = g
        top = mx + 16.0
        x0, x1, y0, y1 = rect_bounds(px, py, 480.0, 680.0, a)
        if not clear.is_clear(x0, x1, y0, y1, mn - 30.0, top + 360.0, margin=20.0,
                              what=f"cafe deck {block}"):
            continue
        clear.claim(x0, x1, y0, y1, mn - 30.0, top + 360.0)
        f = Frame(b, px, py, top, a)
        f.box("cafe_base", "stone", 0.0, 0.0, mn - 25.0 - top, -6.0, 440.0, 640.0)
        f.box("cafe_deck", "stone_light", 0.0, 0.0, -6.0, 0.0, 440.0, 640.0)
        for sx in (-1.0, 1.0):
            f.box("cafe_edge", "dark_metal", sx * 222.0, 0.0, -10.0, -5.0, 6.0, 640.0)
        for sy in (-1.0, 1.0):
            f.box("cafe_edge", "dark_metal", 0.0, sy * 322.0, -10.0, -5.0, 440.0, 6.0)
        cafe_kiosk(f, block, names.pop("cafe"))
        for i, ty in enumerate((-200.0, 0.0, 200.0)):
            bistro_set(f, rng, -95.0, ty, 0.0, umbrella="umbrella" if i != 1 else None, chairs=2)
        for sy in (-1.0, 1.0):
            planter_box(f, rng, 105.0, sy * 165.0, 0.0)
        for lx in (-200.0, 200.0):
            for ly in (-300.0, 300.0):
                string_pole(b, f, lx, ly)
        string_run(b, f, -200.0, -300.0, -200.0, 300.0)
        string_run(b, f, 200.0, -300.0, 200.0, 300.0)
        string_run(b, f, -200.0, 300.0, 200.0, -300.0)
        f.light("cafe_light_" + block, 0.0, 0.0, 300.0, 260.0, 950.0)
        log(f"cafe deck on {block}: at ({px:.0f}, {py:.0f}) yaw {a:.0f}, ground {mn:.0f}..{mx:.0f}, water "
            f"{lake['z']:.0f}")
        return True
    log(f"skip cafe deck {block}: no clear flat spot on the band")
    return False


# ------------------------------------------------------------------ the paddle-boat dock
def paddle_kiosk(f, block, name):
    """A small boat-rental kiosk facing local -x: back and side walls, counter, glass, lit back wall, sign,
    canopy with a warm soffit and a life ring."""
    f.box("pk_back", "stone_white", 40.0, 0.0, 0.0, 240.0, 8.0, 220.0)
    for sy in (-1.0, 1.0):
        f.box("pk_side", "stone_white", 0.0, sy * 106.0, 0.0, 240.0, 88.0, 8.0)
    f.box("pk_floor", "pavers_light", 0.0, 0.0, 0.0, 4.0, 88.0, 212.0)
    f.box("pk_counter", "black", -30.0, 0.0, 90.0, 96.0, 34.0, 200.0)
    f.box("pk_top", "marble", -30.0, 0.0, 96.0, 103.0, 44.0, 212.0)
    f.box("pk_glass", "glass", -32.0, 0.0, 103.0, 190.0, 2.0, 190.0)
    f.box("pk_glow", "window_lit", 35.0, 0.0, 110.0, 200.0, 2.0, 200.0)
    for ly in (-63.0, 0.0, 63.0):
        f.box("pk_mullion", "dark_metal", -33.5, ly, 103.0, 190.0, 3.0, 5.0)
    f.box("pk_mullion", "dark_metal", -33.5, 0.0, 145.0, 151.0, 3.0, 190.0)
    f.box("pk_signboard", "black", -34.0, 0.0, 200.0, 228.0, 6.0, 210.0)
    f.text("dock_name_" + block, name, -38.0, 0.0, 214.0, 14.0, (255, 238, 205), yaw=180.0)
    f.box("pk_canopy", "dark_metal", -10.0, 0.0, 240.0, 250.0, 120.0, 250.0)
    f.box("pk_soffit", "warm", -10.0, 0.0, 237.0, 240.0, 100.0, 230.0)
    f.rod("pk_ring", "flower_red", 0.0, -113.0, 150.0, 6.0, 16.0, roll=90.0)
    f.rod("pk_ring_hole", "stone_white", 0.0, -115.5, 150.0, 2.0, 9.0, roll=90.0)
    bump("paddle kiosks")


def paddle_dock(b, clear, rng, block, lake, names):
    """A paddle-boat dock at the lake edge: jetty on piles out over the water, bollards, jetty lamps, a step from
    the promenade, a rental kiosk and three moored paddle boats. False (logged) when no angle is clear."""
    for k in range(12):
        a = (OP.seed("lakl-dock-" + block) % 360 + 45.0 + k * 30.0) % 360.0
        rm = lake["rw"] - 235.0
        px, py = rel(lake["x"], lake["y"], a, rm, 0.0)
        sx, sy = rel(lake["x"], lake["y"], a, lake["rw"] + 420.0, 0.0)
        gz = land(clear, sx, sy)
        if gz is None or not (lake["z"] - 12.0 <= gz <= lake["z"] + 26.0):
            continue
        x0, x1, y0, y1 = rect_bounds(px, py, 680.0, 320.0, a)
        # the dock floats above the lake rim (a 40 cm wall at the water's edge); its deck starts 26 cm over the water
        if not clear.is_clear(x0, x1, y0, y1, lake["z"] + 26.0, lake["z"] + 350.0, margin=20.0,
                              what=f"paddle dock {block}"):
            continue
        f = Frame(b, px, py, lake["z"], a)
        rise = 42.0 - (gz - lake["z"])
        run = max(60.0, min(120.0, rise * 2.5)) if rise > 3.0 else 0.0
        ramp_ok = False
        if run:
            rx, ry = f.world(323.0 + run / 2.0, 0.0)
            rx0, rx1, ry0, ry1 = rect_bounds(rx, ry, run + 6.0, 260.0, a)
            ramp_ok = clear.is_clear(rx0, rx1, ry0, ry1, gz - 20.0, 43.0, margin=10.0,
                                     what=f"dock ramp {block}")
        boats = []                                  # checked before the dock is claimed: they moor beside it
        for i, lx in enumerate((-380.0, -180.0, 20.0)):
            bx, by = f.world(lx, 280.0)
            bx0, bx1, by0, by1 = rect_bounds(bx, by, 340.0, 190.0, a + 90.0)
            if clear.is_clear(bx0, bx1, by0, by1, lake["z"] - 20.0, lake["z"] + 180.0, margin=10.0,
                              what=f"paddle boat {block} {i}"):
                boats.append((i, bx, by, (bx0, bx1, by0, by1)))
        clear.claim(x0, x1, y0, y1, lake["z"] + 26.0, lake["z"] + 350.0)
        if ramp_ok:
            clear.claim(rx0, rx1, ry0, ry1, gz - 20.0, 43.0)
        for (_, _, _, bxx) in boats:
            clear.claim(bxx[0], bxx[1], bxx[2], bxx[3], lake["z"] - 20.0, lake["z"] + 180.0)
        for i in range(10):
            f.box("dock_plank", "concrete", -293.5 + i * 65.0, 0.0, 34.0, 42.0, 63.0, 300.0)
        for sy2 in (-1.0, 1.0):
            f.box("dock_beam", "dark_metal", 0.0, sy2 * 144.0, 28.0, 36.0, 650.0, 8.0)
        for lx in (-280.0, -130.0, 20.0, 170.0):
            f.box("dock_cross", "dark_metal", lx, 0.0, 28.0, 34.0, 8.0, 292.0)
        for lx in (-280.0, -130.0, 20.0, 170.0):
            for sy2 in (-1.0, 1.0):
                f.cyl("dock_pile", "dark_metal", lx, sy2 * 112.0, -120.0, 28.0, 10.0)
        for lx in (-300.0, -100.0, 100.0, 300.0):
            f.cyl("dock_bollard", "black", lx, 132.0, 42.0, 72.0, 8.0)
            f.ell("dock_bollard_cap", "black", lx, 132.0, 73.0, 9.0, 9.0, 4.0)
            f.box("dock_cleat", "steel", lx, -134.0, 42.0, 47.0, 6.0, 22.0)
        for lx, ly in ((-320.0, -108.0), (30.0, -108.0), (320.0, 108.0)):
            jetty_lamp(f, lx, ly, 42.0, h=270.0)
        if ramp_ok:
            f.boxc("dock_ramp", "stone_light", 323.0 + run / 2.0, 0.0,
                   (gz - lake["z"] + 42.0) / 2.0 - 5.0, math.hypot(run, rise), 240.0, 9.0,
                   pitch=math.degrees(math.atan2(rise, run)))
        f.light("dock_light_" + block, -300.0, 0.0, 200.0, 180.0, 700.0)
        # the rental kiosk on the band beside the dock
        kx, ky = rel(lake["x"], lake["y"], a, lake["rw"] + 560.0, 300.0)
        kf = Frame(b, kx, ky, 0.0, a)
        kz = spot_ok(clear, kf, 0.0, 0.0, 160.0, 130.0, 300.0, f"paddle kiosk {block}")
        if kz is not None:
            paddle_kiosk(Frame(b, kx, ky, kz, a), block, names.pop("dock"))
        else:
            log(f"  paddle kiosk {block}: no clear spot (dock still built)")
        # three paddle boats moored broadside along the water side
        for (i, bx, by, _) in boats:
            paddle_boat(Frame(b, bx, by, lake["z"], a + 90.0),
                        paint=("boat_white", "boat_white", "paint_perla")[i % 3])
        log(f"paddle dock on {block}: at ({px:.0f}, {py:.0f}) yaw {a:.0f}, water {lake['z']:.0f}, shore "
            f"{gz:.0f}, kiosk {'built' if kz is not None else 'skipped'}, {len(boats)} paddle boats")
        return True
    log(f"skip paddle dock {block}: no clear angle at the lake edge")
    return False


# ------------------------------------------------------------------ benches and street dressing
def lake_benches(b, clear, rng, block, lake, n=6):
    """Benches round the water, facing it, on the promenade band. Occupied spots are skipped."""
    placed = 0
    start = OP.seed("lakl-bench-" + block) % 360
    for k in range(n + 4):
        if placed >= n:
            break
        a = (start + k * (360.0 / (n + 4))) % 360.0
        r = lake["rw"] + 360.0
        px, py = rel(lake["x"], lake["y"], a, r, 0.0)
        sf = Frame(b, px, py, 0.0, a)
        z = spot_ok(clear, sf, 0.0, 0.0, 100.0, 120.0, 130.0, f"lake bench {block}")
        if z is not None:
            bench(Frame(b, px, py, z, a), 0.0, 0.0, 0.0, 0.0)
            placed += 1
    return placed


def street_dressing(b, clear, rng, block):
    """Two promenade benches and a bike rack on a block with no water."""
    cx, cy = block_inner(block)
    start = OP.seed("lakl-band-" + block) % 360
    placed = 0
    for k in range(8):
        if placed >= 2:
            break
        a = (start + k * 45.0) % 360.0
        px, py = rel(cx, cy, a, 3720.0, 0.0)
        sf = Frame(b, px, py, 0.0, a)
        z = spot_ok(clear, sf, 0.0, 0.0, 100.0, 120.0, 130.0, f"street bench {block}")
        if z is not None:
            bench(Frame(b, px, py, z, a), 0.0, 0.0, 0.0, 0.0)
            placed += 1
    if not bike_rack(b, clear, rng, block, cx, cy, 3950.0, start):
        log(f"  bike rack {block}: no clear spot")


# ------------------------------------------------------------------ one block
def block_life(b, clear, rng, block, lakes, names):
    """Dress one block: lake life where a lake is, street dressing where there is none. Returns pieces placed."""
    n0 = sum(COUNT.values())
    mine = [lk for lk in lakes if in_block(lk, block)]
    big = [lk for lk in mine if lk["rw"] >= 2000.0]
    ponds = [lk for lk in mine if lk["rw"] < 2000.0]
    for lk in big:
        cafe_deck(b, clear, rng, block, lk, names)
        paddle_dock(b, clear, rng, block, lk, names)
        log(f"lake benches on {block}: {lake_benches(b, clear, rng, block, lk, n=6)}")
    for lk in ponds:
        log(f"pond benches on {block}: {lake_benches(b, clear, rng, block, lk, n=4)}")
    if mine:
        cx, cy = block_inner(block)
        if not bike_rack(b, clear, rng, block, cx, cy, 4200.0, OP.seed("lakl-band-" + block) % 360):
            log(f"  bike rack {block}: no clear spot")
    else:
        street_dressing(b, clear, rng, block)
    return sum(COUNT.values()) - n0


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    lakes = find_lakes()
    names = Names()
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    blocks = OP.district_blocks(THEME)
    dressed = 0
    for block in blocks:
        rng = random.Random(OP.seed("lakl-" + block))
        local = Batch()
        snap = dict(COUNT)
        try:
            n = block_life(local, clear, rng, block, lakes, names)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)      # the log counts only what was kept
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if n:
            batch.merge(local)
            dressed += 1
        else:
            SKIPPED.append(f"{block} (nothing fitted)")
    batch.flush()
    log(f"blocks dressed: {dressed}/{len(blocks)}")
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
