"""r2_hillside_life_r: Hillside life, ring 2 northwest (job 147 of the office swarm).

SWARM.md job table, row 147, word for word:
"Hillside life: terrace lighting, infinity-edge pool furniture, lookout telescopes, stone stairs and rails between
terraces"

SWARM.md, "Ring 2 life (143-150, Dec 13)", the intro that binds this job, word for word:
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress around
them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and moving cars
(149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

Re-issued Dec 13 12:50 UTC (the earlier claim never handed in). There was no draft on main to start from, so this is
written fresh from origin/main.

What it builds (label prefix hlsl_, folder City/Ring2/Hillside/Life; existing materials and engine shapes only, no new
assets). The Hillside is E-I x N6-N7 (ring 2 northwest), built by r2_hillside.py (job 117): terraced villas with
infinity pools, a lookout lounge, a hill hotel, vineyard terraces and a terraced park. This job reads what is there at
run time and dresses it, block by block, staying inside the block:
  - terrace lighting: a slim lit blade on the outer edge of every terrace cap (every villa level, the hotel wings,
    the vineyard bands, the park terraces), warm and shadowless, a real light on a quarter of them; plus band lamp
    posts and stone-and-glow path bollards along each block's 15 m band, and one festoon run of warm bulbs between
    two dark posts where the span is clear;
  - infinity-edge pool furniture: by each hilx_ pool (the villa and hotel pools), a pair of cream loungers with a
    rolled towel, a stone side table with a warm lantern, a cream parasol beside it, and a stone planter with clipped
    olive-green planting at a pool corner;
  - lookout telescopes: brass-and-dark-metal viewing telescopes on the lookout's glass drum floor, aimed out at the
    view, and lit bollards round the terrace rim;
  - stone stairs and rails between terraces: where the ground drops along a block's band, a granite flight with stone
    cheek walls and steel handrails (up to two flights per block), and a stepped stone parapet with a steel top rail
    along the outer band edge (viewpoint rails), with a bench facing the view.

Invented names only, no real brands, no people. Whites, pale stone, granite, glass, dark metal, brass, warm light;
no browns on furniture (cream and sage only for cloth). Repeated parts are instanced (one InstancedStaticMeshComponent
per part, mesh and material); lights never cast shadows.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with hlsl_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- Every piece is checked with one city_clear.Clearance (own prefix hlsl_) before it is placed and claimed after; a
  spot with no land, only water, a roof or something in the way is skipped and logged.
- Everything stays inside its district's blocks (outskirts_plan.DISTRICTS_RING2), off the streets.
- The row's "needs" reads 11, but every sibling life job needs its district job (117 here): the script dresses the
  hilx_ pieces when they are there and the band when they are not, so it is safe either way.
- No people, no real brands.

Run in the live editor (PC session only, after job 117 r2_hillside):
    py "Scripts/r2_hillside_life_r.py"
Log: r2_hillside_life_r.txt next to this script.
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

P = "hlsl_"
FOLDER = "City/Ring2/Hillside/Life"
THEME = "hillside"

# Existing materials only, first choice first (all checked under unreal/Content on this branch). A key with nothing
# loadable stops the run before anything is destroyed (RULES checklist item 8). No browns on furniture.
SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
MATS = {
    "stone": [PLZ + "M_PLZ_Stone", RB + "M_RBT_Limestone"],
    "stone_light": [PLZ + "M_PLZ_White", SF + "M_SF_PaleStone"],
    "granite": [RB + "M_RB_PathGranite", PLZ + "M_PLZ_Concrete"],
    "dark_metal": [SF + "M_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "M_SF_BrassGold", RB + "M_RB_LightMetal"],
    "glass": [SF + "M_SF_Glass", RB + "M_RB_Glass"],
    "glow": [LX + "M_Lifex_LampGlow", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", LX + "M_Lifex_LampGlow"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "leaf": [LX + "M_Lifex_LeafB", LX + "M_Lifex_LeafA"],
    "planter": [LX + "M_Lifex_PlanterStone", PLZ + "M_PLZ_Stone"],
    "soil": [PLZ + "M_PLZ_Soil", PLZ + "M_PLZ_Shrub"],
    "cushion": [LX + "M_Lifex_UmbCream", LX + "M_Lifex_TableTop"],
    "towel": [LX + "M_Lifex_UmbCream", LX + "M_Lifex_TableTop"],
    "canopy": [LX + "M_Lifex_UmbCream", LX + "M_Lifex_UmbSage"],
    "wire": [LX + "M_Lifex_Wire", SF + "M_SF_BlackMetal"],
}

# ================================================================== shared kit
LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"light": 0}   # keeps every light actor's label unique
M = {}               # material key -> loaded existing material (load_materials)
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RAD = 3650.0           # radial distance from the block centre of the band props (inside the 15 m band)
VIEW_R = 4200.0        # viewpoint parapet: 300 cm inside the block line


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


NO_SHADOW = ("glow", "lit", "water", "bulb", "uplight", "lens", "lantern", "glass")   # never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values()) + len(self.lights)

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
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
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


def rod_between(b, label, mk, p0, p1, r):
    """A cylinder from p0 to p1 (world points), used for wires and handrails on a slope. A cylinder's axis is its
    local z, and Unreal's up at pitch p is (-sin p, cos p): pitch = atan2(-dz, horizontal) follows the slope."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1.0:
        return
    horiz = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(-dz, horiz)) if horiz > 1e-6 else 0.0
    b.cyl(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0, ln, r, yaw, pitch, 0.0)


# ------------------------------------------------------------------ ground, spots
WATER_HIT_KEYS = ("water", "pond", "pool", "fountain", "jet", "river")
# hilx_ ground-level surfaces life may stand on (plinth caps, terraces, floors, lawns, paths, decks, the lookout disc).
ALLOWED_HILX_GROUND = ("plinth", "terrace", "floor", "lawn", "path", "deck", "disc", "pave", "step")


def ground_hit(clear, x, y, z_top=60000.0):
    """(z, actor) of what clear.ground(x, y) would stand on, with the hit actor kept so the caller can reject roofs
    and water by label. Mirrors Clearance.ground's HLOD and mid-obstacle skips."""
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
        if a.get_class().get_name().startswith(CC._HLOD_CLASSES) or "HLOD" in label \
                or clear._obstacle_top(x, y, z):
            ignore.append(a)
            continue
        return z, a
    return None, None


def quiet_ground(clear, x, y, z_top=60000.0):
    """Ground z, or None over water or on a hilx_ building roof/structure (never logged: sampling only)."""
    z, actor = ground_hit(clear, x, y, z_top)
    if z is None:
        return None
    label = actor.get_actor_label() if actor is not None else ""
    low = label.lower()
    if any(k in low for k in WATER_HIT_KEYS):
        return None
    if label.startswith("hilx_") and not any(a in low for a in ALLOWED_HILX_GROUND):
        return None
    return z


def safe_ground(clear, x, y, what, z_top=60000.0):
    """quiet_ground with a logged skip (fix 156's rule: never dress a roof or a pool surface)."""
    z = quiet_ground(clear, x, y, z_top)
    if z is None:
        log(f"skip {what}: no ground (or a roof/water surface)")
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def spot_ok(clear, f, lx, ly, hx, hy, h, what, sink=5.0, drop=None):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None.
    sink is how far the check reaches into the surface it stands on: 5 cm keeps a thin deck cap out of the check.
    drop, when given, is the most the ground may vary across the footprint (cm), so nothing floats on a hillside."""
    wx, wy = f.world(lx, ly)
    z = safe_ground(clear, wx, wy, what)
    if z is None:
        return None
    if drop is not None:
        zs = [z]
        for sx in (-hx, hx):
            for sy in (-hy, hy):
                gz = quiet_ground(clear, *f.world(lx + sx, ly + sy))
                if gz is None:
                    log(f"skip {what}: no ground at a corner")
                    return None
                zs.append(gz)
        if max(zs) - min(zs) > drop:
            log(f"skip {what}: ground varies {max(zs) - min(zs):.0f} cm across it")
            return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - sink, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - sink, z + h)
    return z


def place(b, clear, sf, lx, ly, hx, hy, h, what, build, sink=5.0, drop=None):
    """Place one piece at a local spot on sf if it is clear; returns True when it was built."""
    z = spot_ok(clear, sf, lx, ly, hx, hy, h, what, sink, drop)
    if z is None:
        return False
    wx, wy = sf.world(lx, ly)
    build(Frame(b, wx, wy, z, sf.yaw))
    return True


def block_centre(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def in_block(block, x, y, pad=0.0):
    x0, x1, y0, y1 = OP.block(block)
    return x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad


# ------------------------------------------------------------------ finders
def find_instances(key, prefix="hilx_"):
    """Every ISM instance of the district's actors whose label names key: x, y, z (centre), sizes in cm, yaw."""
    out = []
    for a in ea.get_all_level_actors():
        label = a.get_actor_label()
        if not label.startswith(prefix) or key not in label:
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                out.append({"x": t.translation.x, "y": t.translation.y, "z": t.translation.z,
                            "sx": t.scale3d.x * 100.0, "sy": t.scale3d.y * 100.0, "sz": t.scale3d.z * 100.0,
                            "yaw": t.rotation.yaw, "label": label})
    return out


def find_pools():
    """Every hilx_ pool, read from its water box: centre, yaw and the pool's world size (water + coping)."""
    out = []
    for p in find_instances("pool_water"):
        out.append({"x": p["x"], "y": p["y"], "yaw": p["yaw"],
                    "w": p["sx"] + 70.0, "d": p["sy"] + 70.0})
    log(f"hilx_ pools found: {len(out)}")
    return out


def find_lookout():
    """The lookout's floor disc(s): centre and radius."""
    out = []
    for p in find_instances("lookout_floor"):
        out.append({"x": p["x"], "y": p["y"], "r": p["sx"] / 2.0 + 40.0})
    log(f"hilx_ lookout floors found: {len(out)}")
    return out


# ------------------------------------------------------------------ small pieces
def lounger(f, lx, ly, z0, yaw):
    """A poolside chaise: dark frame, cream pad and back, a rolled towel. It faces local +x."""
    lf = f.sub(lx, ly, yaw, z0)
    for ry in (-25.0, 25.0):
        lf.box("lounger_rail", "dark_metal", 0.0, ry, 26.0, 32.0, 150.0, 5.0)
    lf.box("lounger_pad", "cushion", -10.0, 0.0, 31.0, 40.0, 158.0, 58.0)
    lf.boxc("lounger_back", "cushion", -88.0, 0.0, 62.0, 7.0, 58.0, 66.0, pitch=32.0)
    for sx in (-68.0, 66.0):
        for sy in (-25.0, 25.0):
            lf.box("lounger_leg", "dark_metal", sx, sy, -2.0, 28.0, 4.0, 4.0)
    lf.rod("lounger_towel", "towel", 24.0, 0.0, 45.0, 44.0, 8.0, roll=90.0)
    bump("loungers")


def side_table(f, lx, ly, z0):
    """A stone side table with a warm lantern on it."""
    g = f.sub(lx, ly, 0.0, z0)
    g.cyl("side_top", "stone_light", 0.0, 0.0, 46.0, 50.0, 28.0)
    g.cyl("side_stem", "dark_metal", 0.0, 0.0, 2.0, 47.0, 3.0)
    g.cyl("side_foot", "dark_metal", 0.0, 0.0, -1.0, 2.0, 18.0)
    g.cyl("side_lantern", "bulb", -18.0, 0.0, 49.0, 66.0, 9.0)
    bump("side tables")


def parasol(f, lx, ly, z0, h=230.0):
    """A market parasol: dark pole, four cream panels, brass finial. Its foot starts 2 cm in the ground."""
    g = f.sub(lx, ly, 0.0, z0)
    g.cyl("parasol_pole", "dark_metal", 0.0, 0.0, -2.0, h, 3.0)
    g.cyl("parasol_hub", "dark_metal", 0.0, 0.0, h - 16.0, h + 2.0, 14.0)
    for k in range(4):
        a = k * 90.0
        cx, cy = rel(0.0, 0.0, a, 75.0, 0.0)
        g.box("parasol_canopy", "canopy", cx, cy, h - 12.0, h - 4.0, 150.0, 110.0, yaw=a, pitch=-12.0)
    g.cyl("parasol_finial", "brass", 0.0, 0.0, h, h + 16.0, 4.0)
    bump("parasols")


def planter_pot(f, rng, lx, ly, z0):
    """A stone pot with soil and clipped olive-green planting (no browns)."""
    g = f.sub(lx, ly, 0.0, z0)
    g.cyl("pot_body", "planter", 0.0, 0.0, -1.0, 60.0, 34.0)
    g.cyl("pot_cap", "stone_light", 0.0, 0.0, 59.0, 64.0, 38.0)
    g.cyl("pot_soil", "soil", 0.0, 0.0, 63.0, 67.0, 30.0)
    for k in range(5):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.0, 20.0)
        px, py = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(18.0, 34.0)
        g.ell("pot_leaf", "leaf", px, py, 80.0 + rng.uniform(0.0, 25.0), sc, sc * 0.9, sc * 0.7, yaw=a)
    bump("planters")


def bollard(f, lx, ly, z0, light=False):
    """A stone-footed path bollard with a lit band and a dark cap."""
    f.box("bollard_base", "stone", lx, ly, z0 - 1.0, z0 + 8.0, 34.0, 34.0)
    f.cyl("bollard_post", "dark_metal", lx, ly, z0 + 6.0, z0 + 88.0, 5.0)
    f.cyl("bollard_band", "uplight", lx, ly, z0 + 70.0, z0 + 80.0, 5.4)
    f.cone("bollard_cap", "dark_metal", lx, ly, z0 + 87.0, z0 + 104.0, 7.0)
    if light:
        f.light("bollard_light", lx, ly, z0 + 76.0, 35.0, 320.0)
    bump("bollards")


def lamp_post(f, lx, ly, z0, h=400.0, light=True):
    """A slim terrace lamp: stepped dark base, pole, brass collar, warm lantern with a dark frame and cap."""
    f.box("lamp_plate", "dark_metal", lx, ly, z0 - 2.0, z0 + 3.0, 40.0, 40.0)
    f.cyl("lamp_base", "dark_metal", lx, ly, z0 + 2.0, z0 + 36.0, 14.0)
    f.cyl("lamp_base", "dark_metal", lx, ly, z0 + 35.0, z0 + 52.0, 9.0)
    f.cyl("lamp_pole", "dark_metal", lx, ly, z0 + 50.0, z0 + h - 52.0, 5.5)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 54.0, z0 + h - 46.0, 7.5)
    f.box("lamp_lantern", "bulb", lx, ly, z0 + h - 47.0, z0 + h + 10.0, 26.0, 26.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lamp_frame", "dark_metal", lx + sx * 12.0, ly + sy * 12.0, z0 + h - 46.0, z0 + h + 10.0, 3.0, 3.0)
    f.box("lamp_cap", "dark_metal", lx, ly, z0 + h + 9.0, z0 + h + 18.0, 34.0, 34.0)
    f.cone("lamp_finial", "dark_metal", lx, ly, z0 + h + 17.0, z0 + h + 32.0, 6.0)
    if light:
        f.light("lamp_light", lx, ly, z0 + h - 8.0, 55.0, 1300.0)
    bump("lamps")


def uplight(f, lx, ly, z0, yaw=0.0, light=False):
    """A terrace-edge light blade: dark foot, lit lens, a slim vertical glow blade and a pool of light on the cap."""
    g = f.sub(lx, ly, yaw, z0)
    g.box("uplight_base", "dark_metal", 0.0, 0.0, -1.0, 6.0, 26.0, 22.0)
    g.cyl("uplight_lens", "uplight", 0.0, 0.0, 5.0, 10.0, 7.0)
    g.box("uplight_blade", "glow", 0.0, 0.0, 9.0, 92.0, 3.0, 16.0)
    g.ell("uplight_pool", "glow", 0.0, 0.0, 3.5, 26.0, 26.0, 1.2)
    if light:
        g.light("uplight_light", 0.0, 0.0, 55.0, 90.0, 520.0)
    bump("terrace lights")


def telescope(f, lx, ly, z0, yaw=0.0):
    """A viewing telescope: stone foot, dark pedestal, brass collar, fork, brass tube, eyepiece and finder."""
    g = f.sub(lx, ly, yaw, z0)
    g.cyl("tele_foot", "stone", 0.0, 0.0, -2.0, 10.0, 30.0)
    g.cyl("tele_pedestal", "dark_metal", 0.0, 0.0, 8.0, 104.0, 11.0)
    g.cyl("tele_collar", "brass", 0.0, 0.0, 103.0, 116.0, 14.0)
    for sy in (-1.0, 1.0):
        g.box("tele_fork", "dark_metal", 0.0, sy * 13.0, 115.0, 150.0, 8.0, 6.0)
    g.rod("tele_tube", "brass", 0.0, 0.0, 140.0, 170.0, 9.0, pitch=78.0)
    g.rod("tele_lens", "glass", 85.0, 0.0, 158.0, 8.0, 10.0, pitch=78.0)
    g.rod("tele_eyepiece", "dark_metal", -80.0, 0.0, 120.0, 26.0, 5.0, pitch=78.0)
    g.rod("tele_finder", "dark_metal", 5.0, 0.0, 150.0, 80.0, 3.0, pitch=78.0)
    g.box("tele_plaque", "brass", -12.5, 0.0, 90.0, 102.0, 2.0, 14.0)
    bump("telescopes")


def bench(f, lx, ly, z0, yaw):
    """A modern park bench: dark steel frame, cream seat and back. It faces local +x."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-85.0, 85.0):
        bf.box("bench_leg", "dark_metal", 0.0, sy, -2.0, 44.0, 50.0, 8.0)
        bf.box("bench_arm", "dark_metal", -8.0, sy, 49.0, 58.0, 60.0, 6.0)
    bf.box("bench_seat", "cushion", 0.0, 0.0, 42.0, 50.0, 58.0, 190.0)
    bf.box("bench_back", "cushion", -30.0, 0.0, 49.0, 96.0, 8.0, 190.0)
    bump("benches")


def festoon(b, clear, x0, y0, x1, y1, h=300.0, bulbs=8, what="festoon"):
    """Two dark posts with a sagging wire of warm bulbs between them, only where both posts and the span are clear."""
    za = safe_ground(clear, x0, y0, what + " post a")
    zb = safe_ground(clear, x1, y1, what + " post b")
    if za is None or zb is None or abs(za - zb) > 250.0:
        return False
    ta, tb = za + h, zb + h
    pts = []
    for k in range(bulbs + 2):
        t = k / (bulbs + 1.0)
        pz = ta + (tb - ta) * t - (45.0 * math.sin(math.pi * t) if 0 < k < bulbs + 1 else 0.0)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, pz))
    for i in range(5):                        # the span at wire height must be clear, or the wire runs through a wall
        t = i / 4.0
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        pz = ta + (tb - ta) * t
        gz = quiet_ground(clear, px, py)
        if gz is None or gz > pz - 40.0:      # the ground itself is not an obstacle box: keep the wire over it
            return False
        if not clear.is_clear(px - 30.0, px + 30.0, py - 30.0, py + 30.0, pz - 60.0, pz + 20.0, margin=0.0,
                              what=what + " span"):
            return False
    for px, py, z in ((x0, y0, za), (x1, y1, zb)):
        if not clear.is_clear(px - 25.0, px + 25.0, py - 25.0, py + 25.0, z - 5.0, z + h + 20.0, margin=10.0,
                              what=what + " post"):
            return False
    clear.claim(x0 - 25.0, x0 + 25.0, y0 - 25.0, y0 + 25.0, za - 5.0, za + h + 20.0)
    clear.claim(x1 - 25.0, x1 + 25.0, y1 - 25.0, y1 + 25.0, zb - 5.0, zb + h + 20.0)
    f = Frame(b, 0.0, 0.0, 0.0)
    for px, py, z in ((x0, y0, za), (x1, y1, zb)):
        f.cyl("festoon_post", "dark_metal", px, py, z - 2.0, z + h, 5.0)
        f.cyl("festoon_post", "dark_metal", px, py, z - 2.0, z + 10.0, 9.0)
    for p0, p1 in zip(pts, pts[1:]):
        rod_between(b, "festoon_wire", "wire", p0, p1, 1.5)
    for px, py, pz in pts[1:-1]:
        b.ell("festoon_bulb", "bulb", px, py, pz - 8.0, 7.0, 7.0, 9.0)
    bump("festoons")
    return True


# ------------------------------------------------------------------ dressing the district's pieces
def terrace_lighting(b, clear, rng, block, caps):
    """A lit blade on the outward edge of every terrace cap in this block (one real light in four)."""
    n = 0
    for cap in caps:
        if not in_block(block, cap["x"], cap["y"]):
            continue
        top = cap["z"] + cap["sz"] / 2.0
        off = min(300.0, max(60.0, cap["sy"] / 4.0))
        for i, ly in enumerate((-off, off)):
            px, py = rel(cap["x"], cap["y"], cap["yaw"], cap["sx"] / 2.0 - 110.0, ly)
            f = Frame(b, px, py, top, cap["yaw"])
            z = spot_ok(clear, f, 0.0, 0.0, 22.0, 22.0, 160.0, f"terrace light {block} {i}", sink=1.0, drop=8.0)
            if z is None:
                continue
            uplight(Frame(b, px, py, z, cap["yaw"]), 0.0, 0.0, 0.0, 0.0, light=(rng.random() < 0.25))
            n += 1
    return n


def place_lounger_pair(b, clear, px, py, yaw, what):
    """Two loungers with a side table between them, facing local +x (checked and claimed as one group)."""
    z = spot_ok(clear, Frame(b, px, py, 0.0, yaw), 0.0, 0.0, 160.0, 120.0, 200.0, what, drop=25.0)
    if z is None:
        return False
    f = Frame(b, px, py, z, yaw)
    lounger(f, 0.0, -78.0, 0.0, 0.0)
    lounger(f, 0.0, 78.0, 0.0, 0.0)
    side_table(f, -120.0, 0.0, 0.0)
    bump("lounger pairs")
    return True


def dress_pool(b, clear, rng, pool, block):
    """Loungers, a parasol, a lantern table and a planter round one infinity-edge pool, on its deck."""
    hx, hy = pool["w"] / 2.0, pool["d"] / 2.0
    made = 0
    sides = ((0.0, hy + 180.0, 270.0), (0.0, -hy - 180.0, 90.0),
             (hx + 180.0, 0.0, 180.0), (-hx - 180.0, 0.0, 0.0))
    for dx, dy, face in sides:
        px, py = rel(pool["x"], pool["y"], pool["yaw"], dx, dy)
        yaw = pool["yaw"] + face
        if not place_lounger_pair(b, clear, px, py, yaw, f"pool loungers {block}"):
            continue
        made += 1
        sx, sy = rel(px, py, yaw, 0.0, 210.0)
        place(b, clear, Frame(b, sx, sy, 0.0, yaw), 0.0, 0.0, 50.0, 50.0, 250.0,
              f"pool parasol {block}", lambda f: parasol(f, 0.0, 0.0, 0.0), drop=25.0)
        break
    if made:
        for off in (250.0, -250.0):
            qx, qy = rel(px, py, yaw, 0.0, off)
            if place(b, clear, Frame(b, qx, qy, 0.0, yaw), 0.0, 0.0, 55.0, 55.0, 90.0,
                     f"pool planter {block}", lambda f: planter_pot(f, rng, 0.0, 0.0, 0.0), drop=25.0):
                break
    return made


def dress_lookout(b, clear, rng, block, lo):
    """Telescopes on the lookout floor aimed at the view, and lit bollards round the drum."""
    made = 0
    for ang in (0.0, -22.0, 22.0, 180.0, 158.0, 202.0):
        if made >= 2:
            break
        px, py = rel(lo["x"], lo["y"], ang, lo["r"] - 650.0, 0.0)
        f = Frame(b, px, py, 0.0, ang)
        z = spot_ok(clear, f, 0.0, 0.0, 100.0, 60.0, 150.0, f"lookout telescope {block}", sink=2.0, drop=20.0)
        if z is None:
            continue
        telescope(Frame(b, px, py, z, ang), 0.0, 0.0, 0.0, 0.0)
        made += 1
    for k in range(6):
        ang = k * 60.0 + 30.0
        px, py = rel(lo["x"], lo["y"], ang, lo["r"] - 300.0, 0.0)
        f = Frame(b, px, py, 0.0, ang + 180.0)
        z = spot_ok(clear, f, 0.0, 0.0, 25.0, 25.0, 120.0, f"lookout bollard {block}", sink=2.0, drop=20.0)
        if z is None:
            continue
        bollard(Frame(b, px, py, z, ang + 180.0), 0.0, 0.0, 0.0, light=(k % 2 == 0))
    return made


# ------------------------------------------------------------------ band, rails, stairs
def band_life(b, clear, rng, block):
    """Lamps, bollards, a festoon run and a bench along the block's band (inside the block line)."""
    cx, cy = block_centre(block)
    for k in range(4):
        sf = Frame(b, cx, cy, 0.0, k * 90.0)
        u = -900.0 if k % 2 else 900.0
        place(b, clear, sf, RAD, u, 45.0, 45.0, 440.0, f"band lamp {block} {k}",
              lambda f: lamp_post(f, 0.0, 0.0, 0.0, h=rng.choice((360.0, 400.0, 440.0)), light=(k % 2 == 0)),
              drop=45.0)
    for k in range(4):
        sf = Frame(b, cx, cy, 0.0, k * 90.0)
        for u in (-1500.0, 1500.0):
            place(b, clear, sf, RAD - 150.0, u, 22.0, 22.0, 110.0, f"band bollard {block} {k}",
                  lambda f: bollard(f, 0.0, 0.0, 0.0), drop=35.0)
    side = rng.choice((0, 90, 180, 270))
    sf = Frame(b, cx, cy, 0.0, side)
    x0, y0 = sf.world(RAD, -1200.0)
    x1, y1 = sf.world(RAD, 1200.0)
    festoon(b, clear, x0, y0, x1, y1, what=f"festoon {block}")
    for k in (1, 3):
        sf = Frame(b, cx, cy, 0.0, k * 90.0)
        place(b, clear, sf, RAD - 200.0, 0.0, 80.0, 120.0, 120.0, f"band bench {block}",
              lambda f: bench(f, 0.0, 0.0, 0.0, 0.0), drop=40.0)


def rail_segment(f):
    """One 140 cm run of viewpoint parapet: stone wall, cap, three steel posts and a top rail."""
    f.box("view_parapet", "stone", 0.0, 0.0, -2.0, 44.0, 140.0, 22.0)
    f.box("view_parapet_cap", "stone_light", 0.0, 0.0, 43.0, 52.0, 150.0, 32.0)
    for k in range(3):
        f.box("view_post", "dark_metal", -50.0 + k * 50.0, 0.0, 51.0, 110.0, 6.0, 6.0)
    f.box("view_rail", "steel", 0.0, 0.0, 109.0, 118.0, 146.0, 5.0)


def viewpoint_rails(b, clear, rng, block):
    """A stepped stone-and-steel parapet along the outer band edge on two sides, with a bench facing the view."""
    cx, cy = block_centre(block)
    made = 0
    sides = rng.sample((0, 90, 180, 270), 2)
    for k in sides:
        sf = Frame(b, cx, cy, 0.0, k * 90.0)
        for u in (-450.0, -270.0, -90.0, 90.0, 270.0, 450.0):
            if place(b, clear, sf, VIEW_R, u, 80.0, 45.0, 130.0, f"view rail {block}",
                     rail_segment, drop=45.0):
                made += 1
    sf = Frame(b, cx, cy, 0.0, sides[0])
    place(b, clear, sf, VIEW_R - 300.0, 0.0, 80.0, 120.0, 120.0, f"view bench {block}",
          lambda f: bench(f, 0.0, 0.0, 0.0, 0.0), drop=40.0)
    return made


def try_flight(b, clear, p0, p1, width, what):
    """A granite stair flight from p0 (top) down to p1 (bottom) with cheek walls and steel handrails.
    Returns the tread count, or 0 when the drop is not a stair or the run is not clear."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    drop = z0 - z1
    run = math.hypot(x1 - x0, y1 - y0)
    if run < 120.0 or drop < 40.0 or drop > run * 0.75:
        return 0
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    nx, ny = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    for tt in (0.25, 0.5, 0.75):              # the ground must follow the stair line, or treads bury or float
        gx, gy = x0 + (x1 - x0) * tt, y0 + (y1 - y0) * tt
        gz = quiet_ground(clear, gx, gy)
        if gz is None or abs((z0 + (z1 - z0) * tt) - gz) > 60.0:
            return 0
        for ss in (-1.0, 1.0):                # and be level across the width, or the flight stands on air at one side
            sz = quiet_ground(clear, gx + ss * 130.0 * nx, gy + ss * 130.0 * ny)
            if sz is None or abs((z0 + (z1 - z0) * tt) - sz) > 70.0:
                return 0
    bx0, bx1, by0, by1 = rect_bounds(mx, my, run, width + 80.0, yaw)
    if not clear.is_clear(bx0, bx1, by0, by1, z1 - 25.0, z0 + 130.0, margin=0.0, what=what):
        return 0
    clear.claim(bx0, bx1, by0, by1, z1 - 25.0, z0 + 130.0)
    g = Frame(b, x0, y0, z0, yaw)
    n = max(2, int(math.ceil(drop / 17.0)))
    tread = run / n
    riser = drop / (n + 1.0)
    posts = {-1.0: [], 1.0: []}
    for k in range(n):
        x = (k + 0.5) * tread
        top = -(k + 1) * riser
        g.box("stair_tread", "granite", x, 0.0, top - 8.0, top, tread, width)
        for sy in (-1.0, 1.0):
            g.box("stair_cheek", "stone", x, sy * (width / 2.0 + 15.0), top - 20.0, top + 22.0, tread, 30.0)
        if k % 2 == 0:
            for sy in (-1.0, 1.0):
                g.box("stair_post", "dark_metal", x, sy * (width / 2.0 + 15.0), top + 20.0, top + 84.0, 5.0, 5.0)
                wx, wy = g.world(x, sy * (width / 2.0 + 15.0))
                posts[sy].append((wx, wy, z0 + top + 84.0))
    for sy in (-1.0, 1.0):
        for a, c in zip(posts[sy], posts[sy][1:]):
            rod_between(b, "stair_rail", "steel", a, c, 3.0)
    bump("stair treads", n)
    bump("stair flights")
    return n


def terrace_stairs(b, clear, block):
    """Up to two stone flights in the band where the ground drops (sampled along each side, best drop first)."""
    cx, cy = block_centre(block)
    flights = 0
    for k in range(4):
        if flights >= 2:
            break
        sf = Frame(b, cx, cy, 0.0, k * 90.0)
        samples = []
        for i in range(-6, 7):
            u = i * 350.0
            wx, wy = sf.world(RAD - 250.0, u)
            samples.append((wx, wy, quiet_ground(clear, wx, wy)))
        best = None
        for i in range(len(samples)):
            for j in range(i + 1, min(i + 5, len(samples))):
                za, zb = samples[i][2], samples[j][2]
                if za is None or zb is None:
                    continue
                drop = za - zb
                run = math.hypot(samples[j][0] - samples[i][0], samples[j][1] - samples[i][1])
                if drop < 50.0 or drop > run * 0.75:
                    continue
                if best is None or drop > best[0]:
                    best = (drop, i, j)
        if best is not None:
            _, i, j = best
            if try_flight(b, clear, samples[i], samples[j], 260.0, f"terrace stairs {block} side {k}"):
                flights += 1
    if not flights:
        log(f"no stair flight found in {block} (band ground too flat, too steep or not clear)")
    return flights


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    log(f"district '{THEME}': {len(blocks)} blocks: {', '.join(sorted(blocks))}")

    pools = find_pools()
    lookouts = find_lookout()
    caps = find_instances("terrace_cap")
    log(f"hilx_ terrace caps found: {len(caps)}")

    batch = Batch()
    dressed = 0
    for block in sorted(blocks):
        rng = random.Random(OP.seed(block + "-hlsl"))
        local = Batch()
        snap = dict(COUNT)
        try:
            terrace_lighting(local, clear, rng, block, caps)
            for pool in pools:
                if in_block(block, pool["x"], pool["y"]):
                    dress_pool(local, clear, rng, pool, block)
            for lo in lookouts:
                if in_block(block, lo["x"], lo["y"]):
                    dress_lookout(local, clear, rng, block, lo)
            terrace_stairs(local, clear, block)
            viewpoint_rails(local, clear, rng, block)
            band_life(local, clear, rng, block)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{block} (error)")
            continue
        if local.count():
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
