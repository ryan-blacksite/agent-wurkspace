"""r2_wellness_life: Wellness Quarter street life, ring 2 north (job 148 of the office swarm).

SWARM.md job table, row 148, word for word:
"Wellness Quarter life: loungers by the outdoor pools, steam vents, reed planting, lanterns, quiet garden benches"

SWARM.md, "Ring 2 life (143-150, Dec 13)", word for word (the part that binds this job):
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around
them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and moving cars
(149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

SWARM.md, "Ring 2: new districts (112-118)", the district this job dresses, word for word:
"118 The Wellness Quarter (`wellness`): thermal baths (stone halls, steaming outdoor pools), spa hotels, timber-free
yoga pavilions in glass and white, garden cafe rows, wellness courts with fountains and planting."

What it builds (label prefix wlnl_, folder City/Ring2/Wellness/Life; engine shapes and existing materials only,
no new assets, no people, no brands, no browns, no wood anywhere). On the wellness district's blocks (cols A-D,
rows N6-N7, from outskirts_plan.DISTRICTS_RING2), around the wlnx_ buildings job 118 put up:
- lounger pairs with side tables and rolled towels on the decks beside the thermal-bath pools (the soak and plunge
  pool water instances are found at run time; nothing is placed by guess);
- round stone steam vents with a low water bed, soft steam plumes and a cool glow beside the pools;
- reed beds in stone borders along the pool terraces, the cafe terraces and the pond edge;
- low warm lantern posts with point lights (no shadows) along paths, terraces and water;
- quiet stone contemplation benches with cream pads facing the pond, the fountain and the gardens.
Every piece is checked with city_clear.Clearance before it is placed and claimed after, so nothing lands inside a
wlnx_ building, on a road, or on another wlnl_ piece. Where job 118 has not run yet (no wlnx_ water found) the run
still dresses the block gaps that are clear. Uses per block match r2_wellness.assign_uses so the dressing fits.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with wlnl_, and nothing else. It never
  moves, hides, deletes, re-materials or rescales anything it did not make. Its "Removes" is nothing, and it
  hides nothing.
- Every piece stands on safe_ground(x, y): clear.ground(x, y) filtered by fix 156, which rejects a hit on
  a wlnx_ building part that is not a ground-level surface (plinth, paving, deck, floor, terrace, runner, lawn,
  path) or on any water surface (pool, pond, fountain, jet). A rejected or missing ground spot is skipped and logged.
- Everything stays inside the wellness district's blocks (block_inner: the block inset by EDGE_KEEP on every side,
  the same line job 118 builds to), so job 112's future streets, sidewalks and lamps stay clear.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).
- Lit and warm at night is part of the look: lantern glow, vent glow, uplights on the specimen reeds.

Run in the live editor (PC session only, after job 118 r2_wellness):
    py "Scripts/r2_wellness_life.py"
Log: r2_wellness_life.txt next to this script.

Dec 13 photoreal pass (job 184 `pass_r2_wellness_life`, same prefix `wlnl_`, same folder
`City/Ring2/Wellness/Life`, edits this script in place: real thickness and materials, no browns, no people).
Nothing moves: every block keeps its dressing, footprint and layout. What changed:
- lanterns: four slim dark-metal glazing bars now frame the glass box, so the light reads through four
  glass faces between slim dark posts standing 0.5 proud of the glass; collar, cap and finial unchanged.
- loungers: dark side frame rails now run between the legs under the pad, so the chaise reads as framed
  furniture instead of a slab on sticks; pad, backrest, towel and table unchanged.
- quiet benches: each stone support now stands on a recessed dark plinth (shadow gap) instead of sitting
  straight on the ground; seat and pad unchanged.
- reed beds: every fourth stem uses the deeper tuft green for tonal variation; heads, tufts and soil unchanged.
- side tables: the stem grew from r3 to r4 (the 52 cm stem read spindly under the 56 cm top).
Materials, palette and lighting are unchanged: already neutral stone/white/dark-metal with warm lantern and
vent glow, greens and cream only, no browns, no wood.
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

P = "wlnl_"
FOLDER = "City/Ring2/Wellness/Life"
THEME = "wellness"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", SF + "MI_SF_StoneLight"],
    "stone_light": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "light_metal": ["/Game/City/RealBuildings/M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "steam": ["/Game/City/Plazas/M_PLZ_Jet", "/Game/City/Signage/M_SGN_GlowWhite"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "reed": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_lime", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "tuft": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/City/Plazas/M_PLZ_LeafA"],
    "seedhead": [LX + "M_Lifex_FlowerWhite", SF + "MI_SF_PaintCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "mat_cream": [SF + "MI_SF_PaintCream", SF + "MI_SF_AwningCream"],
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


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "bulb", "uplight", "lantern", "steam")  # never cast


_light_n = [0]


class Batch:
    """Queues instances by (part label, mesh, material key), plus the lights that go with them. flush() makes one
    ISM actor per queue."""

    def __init__(self):
        self.q = {}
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

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((f"{label}_{_light_n[0]}", x, y, z, intensity, radius, rgb))
        _light_n[0] += 1

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.lights)} lights")
        self.q, self.lights = {}, []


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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ site helpers
def block_inner(name):
    """(cx, cy, w, d) of the buildable square: the block inset by EDGE_KEEP on every side."""
    x0, x1, y0, y1 = OP.block(name)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0, (x1 - x0) - 2 * OP.EDGE_KEEP, (y1 - y0) - 2 * OP.EDGE_KEEP


def assign_uses(blocks):
    """One use per block from THEMES[THEME]: the same order r2_wellness.assign_uses uses, so the dressing fits the
    buildings (recomputed here because r2_wellness.py runs on import and must not be imported)."""
    order = sorted(blocks, key=OP.seed)
    uses = ["thermal_baths", "spa_hotel", "garden_cafe_row", "wellness_court",
            "spa_hotel", "yoga_pavilion", "park", "parking"]
    assert len(order) == len(uses), f"wellness expects {len(uses)} blocks, got {len(order)}: {order}"
    return dict(zip(order, uses))


# job 118's water boxes, by label substring: (width, depth) of the water surface, cm. Checked longest-first so
# "roof_pool_water" wins over "pool_water" and the upper bowl is left alone.
WATER_SIZES = [
    ("roof_pool_water", 904.0, 504.0, "roof"),
    ("fountain_bowl_water", 0.0, 0.0, "skip"),
    ("soak_water", 1204.0, 704.0, "pool"),
    ("plunge_water", 904.0, 704.0, "pool"),
    ("pond_water", 1700.0, 1300.0, "pond"),
    ("fountain_water", 480.0, 480.0, "fountain"),
]


def find_waters():
    """(x, y, w, d, kind) of every wlnx_ pool, pond and fountain water surface in the level, read from the
    instanced water actors job 118 built. Roof pools and bowl spouts are reported so the caller can skip them."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith("wlnx_"):
            continue
        low = label.lower()
        hit = None
        for key, w, d, kind in WATER_SIZES:
            if key in low:
                hit = (w, d, kind)
                break
        if hit is None:
            continue
        w, d, kind = hit
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append((t.translation.x, t.translation.y, w, d, kind, label))
    return out


# Fix 156: Clearance.ground() takes the top of whatever the trace hits, so a roof slab or a pool/pond/fountain
# water surface counts as ground and gap lanterns/benches/reeds can land on hotel roofs or in pools
# (for example gap lantern B-N6 2). Filter the hit by actor label prefix: a hit on a wlnx_ building part that is
# not a ground-level surface, or on any water surface, is rejected and the spot is skipped.
WATER_HIT_KEYS = ("water", "pond", "pool", "fountain", "jet")
# wlnx_ ground-level surfaces life may stand on (plinth caps, paving, decks, floors, runners, lawns, paths).
# Everything else starting with wlnx_ (roofs, crowns, parapets, walls, glass, furniture, planters) is a building
# hit and is rejected, so lanterns never land on hotel roofs.
ALLOWED_WLNX_GROUND = ("plinth", "pave", "deck", "floor", "terrace", "runner", "lawn", "path")


def ground_hit(clear, x, y, z_top=60000.0):
    """(z, actor) of what clear.ground(x, y) would stand on, with the hit actor kept so the caller can reject
    roofs and water by label. Mirrors Clearance.ground's HLOD and mid-obstacle skips."""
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
            return None, None
        t = h.to_tuple()
        if not t[0]:
            return None, None
        z = t[5].z
        a = t[9] if len(t) > 9 else None
        if a is None:
            return z, None
        label = a.get_actor_label()
        if a.get_class().get_name().startswith(CC._SKIP_CLASSES) or "HLOD" in label \
                or clear._obstacle_top(x, y, z):
            ignore.append(a)
            continue
        return z, a
    return None, None


def safe_ground(clear, x, y, what):
    """Ground filtered for fix 156: None (and a logged skip) when the trace hits a building roof/structure or
    any water surface; otherwise the ground z. Ground-level wlnx_ paving/plinth/deck is kept so poolside and
    terrace dressing still places on the baths/cafe/court terraces."""
    gz, actor = ground_hit(clear, x, y)
    if gz is None:
        log(f"skip {what}: no ground")
        return None
    label = actor.get_actor_label() if actor is not None else ""
    low = label.lower()
    if any(k in low for k in WATER_HIT_KEYS):
        log(f"skip {what}: ground is water ({label})")
        return None
    if label.startswith("wlnx_") and not any(a in low for a in ALLOWED_WLNX_GROUND):
        log(f"skip {what}: ground is a building ({label})")
        return None
    return gz


# ------------------------------------------------------------------ the five pieces
def lounger(f, lx, ly, z0, yaw, towel=True):
    """A poolside lounger: a dark-framed reclined chaise in white with a rolled cream towel."""
    lf = f.sub(lx, ly, yaw, z0)
    for ry in (-26.0, 26.0):
        lf.box("lounger_rail", "dark_metal", 0.0, ry, 30.0, 36.0, 140.0, 5.0)
    lf.box("lounger_pad", "white", 0.0, 0.0, 38.0, 46.0, 170.0, 60.0)
    lf.boxc("lounger_back", "white", -95.0, 0.0, 68.0, 70.0, 60.0, 8.0, pitch=28.0)
    for sx, sy in ((-70.0, -26.0), (70.0, -26.0), (-70.0, 26.0), (70.0, 26.0)):
        lf.box("lounger_leg", "dark_metal", sx, sy, 0.0, 38.0, 5.0, 5.0)
    if towel:
        lf.rod("lounger_towel", "mat_cream", 30.0, 0.0, 52.0, 44.0, 9.0, roll=90.0)
    bump("loungers")


def lantern(f, lx, ly, z0, h=260.0, warm=(255, 200, 140)):
    """A low garden lantern: a stone foot, a slim black post, a warm glass box under a stone cap."""
    f.box("lantern_base", "stone", lx, ly, z0 - 2.0, z0 + 30.0, 46.0, 46.0)
    f.cyl("lantern_post", "black", lx, ly, z0 + 28.0, z0 + h - 46.0, 6.0)
    f.box("lantern_collar", "light_metal", lx, ly, z0 + h - 52.0, z0 + h - 42.0, 20.0, 20.0)
    f.box("lantern_glass", "lantern", lx, ly, z0 + h - 42.0, z0 + h - 2.0, 32.0, 32.0)
    for mx in (-14.0, 14.0):                       # glazing bars: the light reads through four glass
        for my in (-14.0, 14.0):                   # faces between slim dark posts, 0.5 proud of the glass
            f.box("lantern_mullion", "dark_metal", lx + mx, ly + my, z0 + h - 42.0, z0 + h - 2.0, 5.0, 5.0)
    f.box("lantern_cap", "stone", lx, ly, z0 + h - 2.0, z0 + h + 8.0, 44.0, 44.0)
    f.ell("lantern_finial", "stone", lx, ly, z0 + h + 12.0, 6.0, 6.0, 6.0)
    f.light("lantern_light", lx, ly, z0 + h - 22.0, 550.0, 750.0, warm)
    bump("lanterns")


def quiet_bench(f, lx, ly, z0, yaw):
    """A quiet contemplation bench: two stone supports, a pale slab, a cream pad. It faces local +x."""
    bf = f.sub(lx, ly, yaw, z0)
    for sx in (-90.0, 90.0):
        bf.box("qbench_plinth", "dark_metal", sx, 0.0, 0.0, 6.0, 18.0, 56.0)
        bf.box("qbench_support", "stone", sx, 0.0, 6.0, 44.0, 22.0, 60.0)
    bf.box("qbench_seat", "stone_light", 0.0, 0.0, 44.0, 56.0, 230.0, 66.0)
    bf.box("qbench_pad", "mat_cream", 0.0, 0.0, 56.5, 62.5, 200.0, 54.0)
    bump("quiet benches")


def reed_bed(f, rng, lx, ly, z0, yaw, w=260.0, d=120.0):
    """A stone-edged reed bed: low stone borders with the soil showing inside, tall reeds with cream seed heads
    and a few low tufts. No brown anywhere: stems and tufts are greens, heads are cream."""
    rf = f.sub(lx, ly, yaw, z0)
    rf.box("reed_edge_n", "planter", 0.0, -d / 2.0 + 8.0, 0.0, 42.0, w, 16.0)
    rf.box("reed_edge_s", "planter", 0.0, d / 2.0 - 8.0, 0.0, 42.0, w, 16.0)
    rf.box("reed_edge_w", "planter", -w / 2.0 + 8.0, 0.0, 0.0, 42.0, 16.0, d - 32.0)
    rf.box("reed_edge_e", "planter", w / 2.0 - 8.0, 0.0, 0.0, 42.0, 16.0, d - 32.0)
    rf.box("reed_soil", "soil", 0.0, 0.0, 34.0, 40.0, w - 32.0, d - 32.0)
    n = max(4, int(w / 30.0))
    for i in range(n):
        px = -w / 2.0 + 24.0 + (w - 48.0) * i / max(1, n - 1) + rng.uniform(-8.0, 8.0)
        py = rng.uniform(-d / 2.0 + 28.0, d / 2.0 - 28.0)
        h = 110.0 + rng.uniform(0.0, 60.0)
        lean = rng.uniform(-5.0, 5.0)
        stem_mk = "tuft" if i % 4 == 1 else "reed"   # tonal variation: every fourth stem a deeper green
        rf.cyl("reed_stem", stem_mk, px, py, 40.0, 40.0 + h, 2.4 + rng.uniform(0.0, 0.8))
        rf.ell("reed_head", "seedhead", px + lean * h / 60.0, py, 40.0 + h + 10.0, 7.0, 7.0, 14.0)
        if i % 3 == 0:
            rf.cone("reed_tuft", "tuft", px + 14.0, py + 10.0, 40.0, 40.0 + 44.0, 18.0)
    f.light("reed_glow", lx, ly, z0 + 60.0, 250.0, 450.0)
    bump("reed beds")


def steam_vent(f, lx, ly, z0):
    """A round thermal steam vent: a ring of stone kerb segments with the water showing inside, and three soft
    steam plumes over a cool glow. The rim is four-plus segments, never a solid slab over the water."""
    f.box("vent_basin", "black", lx, ly, z0 - 2.0, z0 + 16.0, 170.0, 170.0)
    f.box("vent_water", "water", lx, ly, z0 + 16.0, z0 + 22.0, 150.0, 150.0)
    for k in range(8):                          # kerb segments round the basin, butted edge to edge
        a = k * 45.0
        cx, cy = rel(0.0, 0.0, a, 96.0, 0.0)
        f.boxc("vent_kerb", "stone", lx + cx, ly + cy, z0 + 35.0, 78.0, 34.0, 70.0, yaw=a + 90.0)
    for k, (dx, dy) in enumerate(((-30.0, -18.0), (28.0, -24.0), (0.0, 30.0))):
        bx, by = lx + dx, ly + dy
        f.ell("vent_steam", "steam", bx, by, z0 + 90.0, 30.0, 30.0, 70.0)
        f.ell("vent_steam", "steam", bx, by, z0 + 210.0, 40.0, 40.0, 90.0)
        f.ell("vent_steam", "steam", bx, by, z0 + 350.0, 52.0, 52.0, 110.0)
    f.light("vent_glow", lx, ly, z0 + 120.0, 500.0, 700.0, (225, 236, 255))
    bump("steam vents")


# ------------------------------------------------------------------ placement (every spot checked, then claimed)
def place_lounger_pair(b, clear, px, py, yaw, what):
    """Two loungers side by side with a side table between, facing local +x (toward the water)."""
    gz = safe_ground(clear, px, py, what)
    if gz is None:
        return False
    hx = hy = 200.0
    why = clear.blocked_by(px - hx, px + hx, py - hy, py + hy, gz + 5.0, gz + 170.0)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    f = Frame(b, px, py, gz, yaw)
    lounger(f, 0.0, -78.0, 0.0, 0.0)
    lounger(f, 0.0, 78.0, 0.0, 0.0)
    f.box("side_table_top", "table_top", -120.0, 0.0, 52.0, 56.0, 56.0, 56.0)
    f.cyl("side_table_stem", "dark_metal", -120.0, 0.0, 0.0, 52.0, 4.0)
    f.cyl("side_table_foot", "dark_metal", -120.0, 0.0, -1.0, 2.0, 20.0)
    f.rod("table_towel", "mat_cream", -120.0, 0.0, 62.0, 40.0, 8.0, roll=90.0)
    clear.claim(px - hx, px + hx, py - hy, py + hy, gz + 5.0, gz + 170.0)
    bump("lounger pairs")
    return True


def place_vent(b, clear, px, py, what):
    gz = safe_ground(clear, px, py, what)
    if gz is None:
        return False
    why = clear.blocked_by(px - 150.0, px + 150.0, py - 150.0, py + 150.0, gz + 5.0, gz + 520.0)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    steam_vent(Frame(b, px, py, gz), 0.0, 0.0, 0.0)
    clear.claim(px - 150.0, px + 150.0, py - 150.0, py + 150.0, gz + 5.0, gz + 520.0)
    return True


def place_lantern(b, clear, px, py, what, h=260.0):
    gz = safe_ground(clear, px, py, what)
    if gz is None:
        return False
    why = clear.blocked_by(px - 70.0, px + 70.0, py - 70.0, py + 70.0, gz + 5.0, gz + h + 60.0)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    lantern(Frame(b, px, py, gz), 0.0, 0.0, 0.0, h)
    clear.claim(px - 70.0, px + 70.0, py - 70.0, py + 70.0, gz + 5.0, gz + h + 60.0)
    return True


def place_bench(b, clear, px, py, yaw, what):
    gz = safe_ground(clear, px, py, what)
    if gz is None:
        return False
    along, across = (150.0, 90.0) if yaw % 180 == 0 else (90.0, 150.0)
    why = clear.blocked_by(px - along, px + along, py - across, py + across, gz + 5.0, gz + 120.0)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    quiet_bench(Frame(b, px, py, gz), 0.0, 0.0, 0.0, yaw)
    clear.claim(px - along, px + along, py - across, py + across, gz + 5.0, gz + 120.0)
    return True


def place_reeds(b, clear, rng, px, py, yaw, what, w=260.0, d=120.0):
    gz = safe_ground(clear, px, py, what)
    if gz is None:
        return False
    along, across = (w / 2.0 + 40.0, d / 2.0 + 40.0) if yaw % 180 == 0 else (d / 2.0 + 40.0, w / 2.0 + 40.0)
    why = clear.blocked_by(px - along, px + along, py - across, py + across, gz + 5.0, gz + 260.0)
    if why:
        log(f"skip {what}: blocked by {why}")
        return False
    reed_bed(Frame(b, px, py, gz), rng, 0.0, 0.0, 0.0, yaw, w, d)
    clear.claim(px - along, px + along, py - across, py + across, gz + 5.0, gz + 260.0)
    return True


# ------------------------------------------------------------------ dressing around job 118's water
def dress_pool(b, clear, rng, wx, wy, w, d, block):
    """Loungers, a steam vent, lanterns and reeds round a thermal-bath pool (axis-aligned, centre wx, wy)."""
    hx, hy = w / 2.0, d / 2.0
    # lounger pairs off the two long sides, facing the water
    for i, px in enumerate((wx - w / 4.0, wx + w / 4.0)):
        place_lounger_pair(b, clear, px, wy + hy + 300.0, 270.0, f"pool loungers {block} south {i}")
    place_lounger_pair(b, clear, wx, wy - hy - 300.0, 90.0, f"pool loungers {block} north")
    # one steam vent past the east end, reeds past the west end
    if not place_vent(b, clear, wx + hx + 320.0, wy, f"steam vent {block}"):
        place_vent(b, clear, wx - hx - 320.0, wy, f"steam vent {block} west fallback")
    place_reeds(b, clear, rng, wx - hx - 320.0, wy, 0.0, f"pool reeds {block}")
    # lanterns at the four corners
    for i, (sx, sy) in enumerate(((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0))):
        place_lantern(b, clear, wx + sx * (hx + 260.0), wy + sy * (hy + 260.0), f"pool lantern {block} {i}")


def dress_pond(b, clear, rng, wx, wy, w, d, block):
    """Quiet benches facing the water, lanterns and reed beds round the park pond."""
    hx, hy = w / 2.0, d / 2.0
    place_bench(b, clear, wx - 500.0, wy - hy - 320.0, 90.0, f"pond bench {block} south 0")
    place_bench(b, clear, wx + 500.0, wy - hy - 320.0, 90.0, f"pond bench {block} south 1")
    place_bench(b, clear, wx - 500.0, wy + hy + 320.0, 270.0, f"pond bench {block} north 0")
    place_bench(b, clear, wx + 500.0, wy + hy + 320.0, 270.0, f"pond bench {block} north 1")
    place_reeds(b, clear, rng, wx - hx - 320.0, wy, 0.0, f"pond reeds {block} west", w=340.0, d=140.0)
    place_reeds(b, clear, rng, wx + hx + 320.0, wy, 0.0, f"pond reeds {block} east", w=340.0, d=140.0)
    for i, (px, py) in enumerate(((wx - hx - 260.0, wy - hy - 260.0), (wx + hx + 260.0, wy - hy - 260.0),
                                  (wx - hx - 260.0, wy + hy + 260.0), (wx + hx + 260.0, wy + hy + 260.0))):
        place_lantern(b, clear, px, py, f"pond lantern {block} {i}")


def dress_fountain(b, clear, rng, wx, wy, w, d, block):
    """Two more quiet benches, corner lanterns and a reed bed round the wellness-court fountain."""
    hx, hy = w / 2.0, d / 2.0
    place_bench(b, clear, wx - 700.0, wy - hy - 420.0, 90.0, f"court bench {block} 0")
    place_bench(b, clear, wx + 700.0, wy + hy + 420.0, 270.0, f"court bench {block} 1")
    for i, (px, py) in enumerate(((wx - hx - 420.0, wy - hy - 420.0), (wx + hx + 420.0, wy - hy - 420.0),
                                  (wx - hx - 420.0, wy + hy + 420.0), (wx + hx + 420.0, wy + hy + 420.0))):
        place_lantern(b, clear, px, py, f"court lantern {block} {i}")
    place_reeds(b, clear, rng, wx + hx + 620.0, wy, 0.0, f"court reeds {block}")


# ------------------------------------------------------------------ gap dressing per block
GAP_QUOTA = {
    "thermal_baths": (2, 1, 1),
    "spa_hotel": (3, 2, 2),
    "yoga_pavilion": (2, 1, 1),
    "garden_cafe_row": (2, 1, 2),
    "wellness_court": (2, 1, 1),
    "park": (3, 2, 2),
    "parking": (2, 0, 0),
}


def dress_gaps(b, clear, rng, block, use):
    """Lanterns, quiet benches and reed beds in the clear gaps of a block: a jittered grid over the buildable
    square, round-robin by kind, each spot checked and claimed so nothing lands in a wlnx_ building."""
    n_lan, n_bench, n_reed = GAP_QUOTA[use]
    cx, cy, w, d = block_inner(block)
    cands = []
    nx = max(2, int(round(w / 2100.0)))
    ny = max(2, int(round(d / 2100.0)))
    for i in range(nx):
        for j in range(ny):
            px = cx - w / 2.0 + w * (i + 0.5) / nx + rng.uniform(-800.0, 800.0)
            py = cy - d / 2.0 + d * (j + 0.5) / ny + rng.uniform(-800.0, 800.0)
            cands.append((px, py))
    rng.shuffle(cands)
    kinds = ["lantern"] * n_lan + ["bench"] * n_bench + ["reed"] * n_reed
    for k, (px, py) in enumerate(cands):
        if k >= len(kinds):
            break
        kind = kinds[k]
        if kind == "lantern":
            if place_lantern(b, clear, px, py, f"gap lantern {block} {k}"):
                n_lan -= 1
        elif kind == "bench" and n_bench > 0:
            if place_bench(b, clear, px, py, rng.choice((0, 90, 180, 270)), f"gap bench {block} {k}"):
                n_bench -= 1
        elif kind == "reed" and n_reed > 0:
            if place_reeds(b, clear, rng, px, py, rng.choice((0, 90)), f"gap reeds {block} {k}"):
                n_reed -= 1
    # the parking block keeps its lanes clear: lanterns only, along its edges
    if use == "parking":
        for k in range(2):
            px = cx - w / 2.0 + 600.0 + k * (w - 1200.0)
            place_lantern(b, clear, px, cy + d / 2.0 - 600.0, f"parking lantern {block} {k}")


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses = assign_uses(blocks)
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    clear = CC.Clearance(own_prefix=P, log=log)

    waters = find_waters()
    pools = [s for s in waters if s[4] == "pool"]
    ponds = [s for s in waters if s[4] == "pond"]
    fountains = [s for s in waters if s[4] == "fountain"]
    roof = [s for s in waters if s[4] == "roof"]
    log(f"wlnx_ water found: {len(pools)} thermal pools, {len(ponds)} ponds, "
        f"{len(fountains)} court fountains ({len(roof)} roof pools left to the district job)")
    if roof:
        for x, y, w, d, kind, label in roof:
            log(f"  note: roof pool at ({x:.0f}, {y:.0f}) left alone (job 118's roof terrace)")

    batch = Batch()
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block + "-wlnl"))
        local = Batch()
        try:
            if use == "thermal_baths":
                for (wx, wy, w, d, kind, label) in pools:
                    x0, x1, y0, y1 = OP.block(block)
                    if x0 < wx < x1 and y0 < wy < y1:
                        dress_pool(local, clear, rng, wx, wy, w, d, block)
            elif use == "park":
                for (wx, wy, w, d, kind, label) in ponds:
                    x0, x1, y0, y1 = OP.block(block)
                    if x0 < wx < x1 and y0 < wy < y1:
                        dress_pond(local, clear, rng, wx, wy, w, d, block)
            elif use == "wellness_court":
                for (wx, wy, w, d, kind, label) in fountains:
                    x0, x1, y0, y1 = OP.block(block)
                    if x0 < wx < x1 and y0 < wy < y1:
                        dress_fountain(local, clear, rng, wx, wy, w, d, block)
            dress_gaps(local, clear, rng, block, use)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        batch.merge(local)
        bump(use)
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
