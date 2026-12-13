"""par_rooftop_cinema_pools: pool cinemas on resort roofs (job 781 of the office swarm).

SWARM.md job table, row 781, word for word:
"| 781 | `par_rooftop_cinema_pools` | Pool cinemas on resort roofs: a big screen over a pool with floating
loungers and a bar | `prcpx_` | `City/Paradise/PoolCinemas` |  | open |"

Governing rules (SWARM.md top / hangout layer / apartment amenities, and RULES.md city build-out):
additions only, destroy only your own prefix, `city_clear.Clearance` before every piece, invented names,
no people, no real brands, no browns on furniture, never Ryan's tower, rooftop pools only on flat free
roofs at least 15 m x 15 m found the way `city_rooftops.py` finds roofs, 4 m from rooftop plant, water
that reads as water (city water material, tiled/stone edges, steps and ledges visible, wet-edge band,
never water hidden inside a solid deck). No final pass.

What it builds (label prefix prcpx_, folder City/Paradise/PoolCinemas, existing materials only):
Up to four pool cinemas, one per discovered free roof expanse, at least 80 m apart. Each venue, on a
stone deck (dark sub-slab, pale pavers, dark border) inside a glass balustrade (gate gap on the back
edge): a long raised pool (tiled basin floor, stone walls, pale coping, wet-edge waterline band, the
city's water surface, entry steps at the near end, an underwater bench and wall lights, a ladder) with
eight (or six on the smallest roofs) floating cinema loungers on the water facing the screen, floating
drinks trays between the float rows; a big screen hung over the far end of the pool (posts on the deck
either side of the pool, feet and back braces, a dark backing, a glowing face with an abstract
test-pattern, frame bars, a bottom beam, a top beam and a bulb-lit marquee band with the venue's
invented name, speaker stacks flanking it); a projector post behind the audience aimed over the water;
a deck bar along the back (dark finned counter, stone top with a warm strip under the overhang, brass
footrail, stools, a back-bar with two lit glass shelves of bottles, taps, glasses, an ice bucket and a
menu board); deck loungers with side tables on one side strip, cabanas (or a parasol daybed on narrow
roofs) on the other, back-corner planters with leaf-card topiary, lantern posts, festoon poles with sagging
bulb strings over the back and sides (never across the view to the screen), and two shadowless point
lights per venue (warm bar light, cool screen wash). No slides, so no Rides JSONs are needed.

Where (found at run time, nothing guessed): resort hotel roofs only, in three areas read from
outskirts_plan: the Lagoon Resort (ring 3 resort blocks, r3_resort's rsrx_ hotels), the Strip
(ring 1 south blocks, out_south's osox_ fountain hotels, whose podium roofs are the large flat
expanses here) and the Neighborhoods (ring 1 southwest blocks, out_southwest's oswx_ resort
apartments). On a 10 m lattice over those blocks it traces down the city_rooftops.py way (past HLOD
stand-ins and hidden actors) and keeps flat expanses on a host building's own roof surface at least
15 m over the block's street, grown into rectangles the way amen_cinema.py does. Garage slabs, mall
roofs, pool and terrace surfaces and plant/furniture pieces are not candidates; a host's own roof slab
may be one, and the footprint checks below then keep the venue off whatever sits on it. A venue spot (2600x1900 down
to 1900x1300 cm, either orientation) is taken only when a dense trace grid over its footprint lands on
that one roof surface at one height, `Clearance.is_clear` passes over the footprint with the usual
margin, no rooftop plant/hatch sits within 4 m (low parapets and rails may sit closer), no piece from
an earlier rooftop-dressing job (hang_/amen_/par_/night_/rtopx_ prefixes) sits within 2 m of it, and
no earlier venue of this job is within 80 m. One venue per roof rectangle. Everything that does not
validate is skipped and logged; a run with no qualifying roof ends cleanly and builds nothing.

Safety: additions only. The only actors ever destroyed are prcpx_* from a previous run, and that
happens only after every material has loaded, so a missing asset leaves an old build standing.
Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_cinema_pools.py"
Log: par_rooftop_cinema_pools.txt next to this script. Safe to re-run (destroys only prcpx_* first).
Units are centimetres, z is up.
Model: Muse Ember 1.1 Free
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

P = "prcpx_"
FOLDER = "City/Paradise/PoolCinemas"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (every path below was checked under unreal/Content/ on this branch).
MATS = {
    "stone": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "paving": [PLZ + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "deck_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "tile": ["/Game/City/Hangout/Downtown/M_Hrtx_PoolTile", PLZ + "M_PLZ_White"],
    "water": [PLZ + "M_PLZ_Water", "/Game/City/Paradise/SkyPools/M_Pskx_PoolWater"],
    "waterline": [PLZ + "M_PLZ_StoneDark"],
    "glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_PaleStone"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "table_top": [PLZ + "M_PLZ_White", LX + "M_Lifex_TableTop"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [LX + "M_Lifex_LeafA"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "screen": ["/Game/City/Rooftops/M_Roof_White", PLZ + "M_PLZ_White"],
    "screen_glow": [SG + "M_SGN_GlowWhite", SG + "M_SGN_GlowWarm"],
    "blade": [SG + "M_SGN_Black", LX + "M_Lifex_Black"],
    "bottle": [SF + "MI_SF_Bottle"],
    "backbar": [SF + "MI_SF_BlackStone"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
}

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
LEAF = "/Game/City/StreetLife/SM_Lifex_LeafA"   # the leaf card the city's shrubs are dressed with

# Venue sizes (cm), deck (along screen axis x across): largest first. Every one fits a 19 m class roof.
SIZES = [(2600.0, 1900.0), (2300.0, 1600.0), (2000.0, 1400.0), (1900.0, 1300.0)]
INSET = 75.0              # venue inset from the discovered roof rectangle edge
PLANT_KEEP = 400.0        # keep-out around rooftop plant, hatches, screen walls and kiosks (4 m rule)
ALLOW_NEAR = ("parapet", "roof_edge", "railing", "rail_", "cornice", "balustrade", "coping", "pod_roof",
              "roof_roof", "tw_roof", "htl_roof", "mall_roof")
MIN_STREET_UP = 1500.0    # a roof must stand 15 m above its block's street
FLAT_TOL = 25.0           # neighbouring traces count as the same roof within this (cm)
ROOF_STEP = 1000.0        # roof scan lattice (10 m)
ROOF_GROW = 200.0         # roof rectangle growth step
ROOF_MAX_STEPS = 24       # up to 48 m from a seed
CHECK_H = 1250.0          # clearance height over the roof (screen marquee tops out at deck + 1200)
MAX_VENUES = 4
MIN_SEP = 8000.0          # venues at least 80 m apart
MAX_LIGHTS = 8            # two real lights per venue, four venues at most

# Resort areas to search: (area name, outskirts_plan district key, host building prefixes).
AREAS = [
    ("Lagoon Resort", "resort", ("rsrx_",)),
    ("the Strip", "south", ("osoux_",)),
    ("the Neighborhoods", "southwest", ("oswx_",)),
]
# Host surfaces that are never a bare roof to build on: garage slabs, mall roofs, pools, terraces and
# furniture/plant pieces. Checked as substrings of the label core after the host prefix.
ROOF_EXCLUDE = ("garage", "gar_", "mall", "pool", "water", "terrace", "cabana", "pergola", "plant",
                "grille", "parapet", "rail", "sign", "vent", "hvac", "car_", "palm", "tree", "topiary",
                "lounger", "chair", "table", "stool", "screen", "awning", "canopy", "slide", "fountain",
                "lake", "_bar", "bar_")
# Earlier jobs that dress roofs: a venue never lands within 2 m of one of their pieces.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "prgx_", "prcx_", "prkx_", "pinfx_", "pdjx_", "prhtx_", "prtx_", "pprcx_",
    "pmnsx_", "pfcx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
)
NAMES = ["THE REEL POOL", "AZURE SCREEN CLUB", "FLOAT AND FEATURE", "THE LAGOON REEL"]

def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def slug(name):
    return "".join(ch for ch in name.lower() if ch.isalnum())[:20]


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if eal.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    if not eal.does_asset_exist(LEAF):
        raise RuntimeError(f"leaf mesh not found: {LEAF}")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
_used_labels = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh not loadable: {mesh}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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


NO_SHADOW = ("glow", "bulb", "lantern", "water", "glass", "bottle", "screen_glow", "wire")


class Batch:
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

    def cyl(self, label, mk, x, y, z0, z1, r, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                        r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    def rod(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh_path, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        if min(abs(sx), abs(sy), abs(sz)) < 0.001:
            return
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, size, rgb, yaw=0.0):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
        return n


def give_label(label):
    """A unique actor label with our prefix: repeated part labels get a number."""
    lab = P + label
    k = 2
    while lab in _used_labels:
        lab = P + f"{label}_{k}"
        k += 1
    _used_labels.add(lab)
    return lab


def text_now(label, text, x, y, z, yaw, size, rgb):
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
    a.set_actor_label(give_label(label))
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


LIGHT_COUNT = [0]


def light_now(label, x, y, z, intensity, radius, rgb):
    if LIGHT_COUNT[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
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
    a.set_actor_label(give_label(label))
    a.set_folder_path(FOLDER + "/Lights")
    LIGHT_COUNT[0] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: origin (ox, oy, oz), +lx toward yaw. box() takes local centre, z0..z1 heights
    and full sx/sy sizes (sx along local x)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.rod(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_path, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh_path, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, size, rgb, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def seg(self, label, mk, p0, p1, r):
        """A rod between two local points (festoon wire / screen brace convention)."""
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        mz = (p0[2] + p1[2]) / 2.0
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        if d < 1.0:
            return
        self.rod(label, mk, mx, my, mz, d, r,
                 yaw=math.degrees(math.atan2(dy, dx)), pitch=math.degrees(math.asin(max(-1.0, min(1.0, dz / d)))))


# ------------------------------------------------------------------ shared part builders (z from the frame base)
def leaf_puffs(f, lx, ly, zc, r, n=9, seed=0, squash=0.85, core=True):
    rng = random.Random(seed)
    if core:
        f.ell("topiary_core", "leaf", lx, ly, zc, r * 0.82, r * 0.82, r * 0.82 * squash)
    for _ in range(n):
        a = rng.uniform(0.0, 360.0)
        b = math.acos(rng.uniform(-1.0, 1.0))
        rr = r * rng.uniform(0.85, 1.0)
        px = rr * math.sin(b) * math.cos(math.radians(a))
        py = rr * math.sin(b) * math.sin(math.radians(a))
        pz = rr * math.cos(b) * squash
        s = rng.uniform(0.52, 0.72) * max(0.7, r / 50.0)
        f.mesh("topiary_leaf", LEAF, "leaf", lx + px, ly + py, zc + pz,
               yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-24.0, 24.0), roll=rng.uniform(-24.0, 24.0),
               sx=s, sy=s, sz=s * 0.9)
    bump("topiary leaf cards", n)


def planter_topiary(f, lx, ly, seed=0):
    """A carved stone planter with a soil bed and a clipped leaf-card ball (about 1.9 m tall overall)."""
    pf = f.sub(lx, ly)
    pf.box("planter_base", "planter", 0.0, 0.0, 0.0, 12.0, 186.0, 186.0)
    pf.box("planter_body", "planter", 0.0, 0.0, 12.0, 68.0, 170.0, 170.0)
    pf.box("planter_lip", "planter", 0.0, 0.0, 68.0, 80.0, 182.0, 182.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 76.0, 81.0, 150.0, 150.0)
    leaf_puffs(pf, 0.0, 0.0, 128.0, 52.0, n=9, seed=seed)
    bump("planters")


def lantern_post(f, lx, ly, h=300.0):
    """A black lantern post with a four-pane warm glass head. Emissive only: no light actor."""
    lf = f.sub(lx, ly)
    lf.cyl("lamp_base", "black", 0.0, 0.0, 0.0, 26.0, 15.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 26.0, h - 48.0, 4.5)
    lf.cyl("lamp_collar", "brass", 0.0, 0.0, h - 48.0, h - 42.0, 7.0)
    for q in (-1.0, 1.0):
        lf.box("lamp_glass", "lantern", 0.0, q * 11.0, h - 42.0, h + 14.0, 20.0, 2.0)
        lf.box("lamp_glass", "lantern", q * 11.0, 0.0, h - 42.0, h + 14.0, 2.0, 20.0)
        for q2 in (-1.0, 1.0):
            lf.box("lamp_post", "black", q * 11.0, q2 * 11.0, h - 42.0, h + 14.0, 4.0, 4.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 40.0, 48.0, 48.0)
    lf.ell("lamp_finial", "brass", 0.0, 0.0, h + 47.0, 6.0, 6.0, 6.0)
    bump("lanterns")


def festoon(f, p0, p1, sag=55.0):
    """Warm bulbs along a sagging string between two local points, with the wire they hang from."""
    length = math.sqrt(sum((p1[k] - p0[k]) ** 2 for k in range(3)))
    n = max(4, int(length / 85.0))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t,
                    p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)))
        f.ell("festoon_bulb", "bulb", pts[-1][0], pts[-1][1], pts[-1][2], 3.2, 3.2, 4.2)
    for a, b in zip(pts[:-1], pts[1:]):
        f.seg("festoon_wire", "wire", a, b, 0.6)
    bump("festoon strings")


def festoon_pole(f, lx, ly, h=330.0):
    pf = f.sub(lx, ly)
    pf.cyl("fest_base", "brass", 0.0, 0.0, 0.0, 10.0, 13.0)
    pf.cyl("fest_pole", "black", 0.0, 0.0, 10.0, h, 4.5)
    pf.ell("fest_top", "brass", 0.0, 0.0, h + 4.0, 6.0, 6.0, 6.0)
    bump("festoon poles")


def deck_lounger(f, lx, ly, mk="cream"):
    """A deck cinema lounger facing +lx (head and raised back at -lx): legs, dark frame, pad, pillow."""
    lf = f.sub(lx, ly)
    for dx in (-80.0, 80.0):
        for dy in (-27.0, 27.0):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 14.0, 5.0, 5.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 14.0, 22.0, 190.0, 66.0)
    lf.box("lounger_pad", mk, 18.0, 0.0, 22.0, 34.0, 150.0, 60.0)
    lf.box("lounger_back", mk, -76.0, 0.0, 22.0, 56.0, 12.0, 58.0)
    lf.box("lounger_back", mk, -66.0, 0.0, 56.0, 80.0, 12.0, 50.0)
    lf.box("lounger_back", mk, -56.0, 0.0, 80.0, 100.0, 12.0, 42.0)
    lf.box("lounger_pillow", "white", -38.0, 0.0, 34.0, 45.0, 34.0, 44.0)
    bump("deck loungers")


def float_lounger(f, lx, ly, towel=False):
    """A floating cinema lounger on the water (water top is this frame's z 58): foam float, cushion,
    stepped backrest at the -lx (head) end, facing the screen at +lx, cup well in the rim."""
    lf = f.sub(lx, ly)
    lf.box("float_base", "white", 0.0, 0.0, 50.0, 62.0, 175.0, 82.0)
    lf.box("float_rim", "cream", 0.0, 0.0, 62.0, 66.0, 182.0, 88.0)
    lf.box("float_pad", "teal", 14.0, 0.0, 62.0, 70.0, 156.0, 72.0)
    lf.box("float_back", "teal", -76.0, 0.0, 66.0, 92.0, 12.0, 66.0)
    lf.box("float_back", "teal", -66.0, 0.0, 92.0, 114.0, 12.0, 58.0)
    lf.box("float_back", "teal", -56.0, 0.0, 114.0, 132.0, 12.0, 50.0)
    lf.box("float_cup", "black", 58.0, -40.0, 66.0, 72.0, 14.0, 14.0)
    if towel:
        lf.box("float_towel", "cream", 42.0, -8.0, 70.0, 75.0, 44.0, 22.0)
    bump("float loungers")


def side_table(f, lx, ly):
    tf = f.sub(lx, ly)
    tf.cyl("side_top", "table_top", 0.0, 0.0, 48.0, 52.0, 24.0)
    tf.cyl("side_stem", "black", 0.0, 0.0, 4.0, 48.0, 2.5)
    tf.cyl("side_foot", "brass", 0.0, 0.0, 0.0, 4.0, 16.0)
    tf.cyl("side_glass", "glow", 4.0, 3.0, 52.0, 62.0, 3.0)


def cabana(f, lx, ly, mk="cream"):
    """A curtained poolside cabana opening toward +lx: four white posts, a fabric roof with a front
    valance, a drawn back curtain, half side curtains and a cushioned daybed."""
    cf = f.sub(lx, ly)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.box("cabana_post", "white", sx * 130.0, sy * 120.0, 0.0, 252.0, 10.0, 10.0)
    cf.box("cabana_roof", mk, 0.0, 0.0, 252.0, 264.0, 320.0, 300.0)
    cf.box("cabana_valance", mk, 158.0, 0.0, 226.0, 252.0, 4.0, 300.0)
    cf.box("cabana_curtain", "cream", -146.0, 0.0, 6.0, 246.0, 3.0, 240.0)
    for sy in (-1.0, 1.0):
        cf.box("cabana_curtain", "cream", -58.0, sy * 138.0, 6.0, 246.0, 150.0, 3.0)
    cf.box("daybed_base", "white", 0.0, 0.0, 6.0, 26.0, 210.0, 160.0)
    cf.box("daybed_pad", "navy", 8.0, 0.0, 26.0, 38.0, 196.0, 148.0)
    cf.box("daybed_pillow", "white", -72.0, 0.0, 38.0, 52.0, 36.0, 110.0)
    bump("cabanas")


def parasol_daybed(f, lx, ly):
    """A parasol over a daybed, for the narrower roofs where a cabana will not fit the side strip."""
    pf = f.sub(lx, ly)
    pf.cyl("parasol_post", "dark", -30.0, 0.0, 0.0, 232.0, 3.5)
    pf.cyl("parasol_base", "black", -30.0, 0.0, 0.0, 6.0, 20.0)
    pf.cyl("parasol_top", "cream", -30.0, 0.0, 226.0, 240.0, 130.0)
    pf.ell("parasol_finial", "brass", -30.0, 0.0, 246.0, 5.0, 5.0, 5.0)
    pf.box("daybed_base", "white", 30.0, 0.0, 6.0, 26.0, 190.0, 96.0)
    pf.box("daybed_pad", "teal", 34.0, 0.0, 26.0, 38.0, 178.0, 86.0)
    bump("parasol daybeds")


def pool_ladder(f, lx, ly):
    """A pool ladder by the far wall: two rails rising from the basin floor, grips over the coping."""
    lf = f.sub(lx, ly)
    for sy in (-30.0, 30.0):
        lf.cyl("ladder_post", "steel", 0.0, sy, 8.0, 76.0, 2.2)
        lf.rod("ladder_grip", "steel", 11.0, sy, 76.0, 24.0, 2.2, pitch=90.0)
    for z in (22.0, 38.0, 54.0):
        lf.rod("ladder_rung", "steel", 0.0, 0.0, z, 59.0, 2.0, yaw=90.0, pitch=90.0)


def rail_round(f, x0, x1, y0, y1, gate_cy, gate_w):
    """A glass balustrade round a deck rectangle (local coords), with a gate gap centred gate_cy on the
    -lx edge. Base sits 3 cm over the frame base (on the dark border course)."""
    posts = set()
    gw0, gw1 = gate_cy - gate_w / 2.0, gate_cy + gate_w / 2.0

    def seg(ax, ay, bx, by):
        length = math.hypot(bx - ax, by - ay)
        if length < 20.0:
            return
        n = max(1, int(length / 150.0))
        for i in range(n + 1):
            t = i / float(n)
            posts.add((round(ax + (bx - ax) * t, 1), round(ay + (by - ay) * t, 1)))
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        if abs(bx - ax) >= abs(by - ay):
            f.box("rail_shoe", "steel", mx, my, 3.0, 10.0, length - 10.0, 7.0)
            f.box("rail_glass", "glass", mx, my, 10.0, 100.0, length - 10.0, 2.5)
            f.box("rail_top", "steel", mx, my, 100.0, 107.0, length - 6.0, 7.0)
        else:
            f.box("rail_shoe", "steel", mx, my, 3.0, 10.0, 7.0, length - 10.0)
            f.box("rail_glass", "glass", mx, my, 10.0, 100.0, 2.5, length - 10.0)
            f.box("rail_top", "steel", mx, my, 100.0, 107.0, 7.0, length - 6.0)

    seg(x0, y1, x1, y1)
    seg(x0, y0, x1, y0)
    seg(x1, y0, x1, y1)
    seg(x0, y0, x0, gw0)
    seg(x0, gw1, x0, y1)
    for px, py in sorted(posts):
        f.box("rail_post", "steel", px, py, 3.0, 104.0, 5.0, 5.0)
    for gy in (gw0, gw1):
        f.box("rail_gate_cap", "glow", x0, gy, 104.0, 112.0, 9.0, 9.0)
    bump("glass rails")


# ------------------------------------------------------------------ the venue builder
def build_venue(f, name, W, D):
    """One pool cinema in frame f (origin at deck centre on the roof, +lx toward the screen, oz = roof top).
    All layout derives from the deck size W x D so the same builder serves every roof size."""
    key = slug(name)
    # deck: dark sub-slab, pale pavers, dark border course (top at local z 14; furniture frame g sits there)
    f.box("deck_sub", "deck_dark", 0.0, 0.0, 0.0, 6.0, W, D)
    f.box("deck_pave", "paving", 0.0, 0.0, 6.0, 14.0, W - 4.0, D - 4.0)
    f.box("deck_inlay", "stone", 0.0, 0.0, 14.0, 15.0, W - 140.0, D - 140.0)
    bw = 26.0
    for sy in (-1.0, 1.0):
        f.box("deck_border", "deck_dark", 0.0, sy * (D / 2.0 - bw / 2.0), 14.0, 17.0, W, bw)
    for sx in (-1.0, 1.0):
        f.box("deck_border", "deck_dark", sx * (W / 2.0 - bw / 2.0), 0.0, 14.0, 17.0, bw, D - 2.0 * bw)
    g = f.sub(0.0, 0.0, z=14.0)

    # ---- pool: long axis along lx, centred a little toward the screen
    PL, PW = W * 0.66, D * 0.46
    pcx = W * 0.04
    px0, px1 = pcx - PL / 2.0, pcx + PL / 2.0
    g.box("basin_floor", "tile", pcx, 0.0, 0.0, 8.0, PL, PW)
    for sy in (-1.0, 1.0):
        g.box("basin_wall", "stone", pcx, sy * (PW / 2.0 - 10.0), 8.0, 62.0, PL, 20.0)
    for lx in (px0 + 10.0, px1 - 10.0):
        g.box("basin_wall", "stone", lx, 0.0, 8.0, 62.0, 20.0, PW - 40.0)
    # entry steps at the near end, descending into the water (water top z 58)
    for k in range(3):
        g.box("pool_step", "tile", px0 + 55.0 + k * 75.0, 0.0, 8.0, 50.0 - k * 10.0, 75.0, PW - 40.0)
    # water surface: from the first entry step to the far wall face
    w_x0, w_x1 = px0 + 92.0, px1 - 20.0
    g.box("pool_water", "water", (w_x0 + w_x1) / 2.0, 0.0, 52.0, 58.0, w_x1 - w_x0, PW - 40.0)
    g.box("pool_bench", "tile", (px0 + 340.0 + px1 - 60.0) / 2.0, PW / 2.0 - 72.0, 8.0, 34.0,
          px1 - 60.0 - (px0 + 340.0), 100.0)
    for i in range(3):
        lx = px0 + 420.0 + i * (PL - 560.0) / 2.0
        g.box("pool_light", "glow", lx, -PW / 2.0 + 21.5, 30.0, 37.0, 17.0, 3.0)
    # coping round the top, wet-edge waterline bands butted to the inner wall faces just over the water
    for sy in (-1.0, 1.0):
        g.box("pool_coping", "white", pcx, sy * (PW / 2.0 - 10.0), 62.0, 70.0, PL + 40.0, 44.0)
        g.box("wet_edge", "waterline", pcx + 60.0, sy * (PW / 2.0 - 18.0), 58.5, 60.5, PL - 120.0, 4.0)
    for lx in (px0 + 10.0, px1 - 10.0):
        g.box("pool_coping", "white", lx, 0.0, 62.0, 70.0, 44.0, PW - 64.0)
    g.box("wet_edge", "waterline", px1 - 22.0, 0.0, 58.5, 60.5, 4.0, PW - 64.0)   # far end wall, at the waterline
    pool_ladder(g, px1 - 34.0, 0.0)

    # ---- floating loungers on the water, two rows facing the screen, trays between the rows
    nfloat = 4 if PW >= 850.0 else 3
    row_xs = [px0 + PL * 0.38, px0 + PL * 0.66]
    if nfloat == 1:
        col_ys = [0.0]
    else:
        col_ys = [-PW / 2.0 + 140.0 + (PW - 280.0) * i / (nfloat - 1) for i in range(nfloat)]
    for r_i, rx in enumerate(row_xs):
        for c_i, cy_ in enumerate(col_ys):
            float_lounger(g, rx, cy_, towel=((r_i + c_i) % 2 == 0))
    tray_x = (row_xs[0] + row_xs[1]) / 2.0
    for ty in (-PW * 0.22, PW * 0.22):
        g.box("float_tray", "white", tray_x, ty, 50.0, 56.0, 120.0, 60.0)
        g.cyl("tray_glass", "glow", tray_x - 18.0, ty - 8.0, 56.0, 65.0, 3.0)
        g.cyl("tray_glass", "glow", tray_x + 14.0, ty + 10.0, 56.0, 63.0, 3.0)

    # ---- big screen over the far end of the pool
    SW = PW + 320.0                       # screen width across (ly)
    scx = px1 - 140.0                     # screen centre lx: over the pool's far end
    post_ly = SW / 2.0 + 55.0
    for sy in (-1.0, 1.0):
        py = sy * post_ly
        g.box("screen_post", "dark", scx, py, 0.0, 1080.0, 70.0, 90.0)
        g.box("screen_foot", "dark", scx + 20.0, py, 0.0, 24.0, 240.0, 130.0)
        g.box("screen_footplate", "steel", scx + 20.0, py, 24.0, 30.0, 120.0, 90.0)
        g.seg("screen_brace", "steel", (scx, py, 720.0), (scx + 135.0, py, 26.0), 3.5)
        g.seg("screen_brace", "steel", (scx, py, 300.0), (scx + 135.0, py, 26.0), 3.5)
    g.box("screen_back", "dark", scx + 12.0, 0.0, 300.0, 1040.0, 14.0, SW + 80.0)
    g.box("screen_face", "screen", scx + 3.0, 0.0, 330.0, 1010.0, 4.0, SW - 10.0)
    g.box("screen_lit", "screen_glow", scx + 0.5, 0.0, 350.0, 990.0, 1.5, SW - 90.0)
    # abstract test-pattern on the lit face (front, -lx side): horizon band and soft blocks, no text
    fx = scx - 0.5
    g.box("screen_bar", "white", fx, 0.0, 370.0, 380.0, 1.5, SW - 140.0)
    bw3 = (SW - 200.0) / 3.0
    for i, mk in enumerate(("deck_dark", "glow", "teal")):
        g.box("screen_bar", mk, fx, -(SW - 200.0) / 2.0 + bw3 * (i + 0.5), 380.0, 640.0, 1.5, bw3 - 14.0)
    for i, mk in enumerate(("teal", "white", "deck_dark")):
        g.box("screen_bar", mk, fx, -(SW - 200.0) / 2.0 + bw3 * (i + 0.5), 640.0, 960.0, 1.5, bw3 - 14.0)
    # frame bars proud of the face, bottom beam the panel hangs over the water from, top beam
    for sy in (-1.0, 1.0):
        g.box("screen_framebar", "black", scx - 1.0, sy * (SW / 2.0 - 6.0), 320.0, 1020.0, 6.0, 10.0)
    g.box("screen_framebar", "black", scx - 1.0, 0.0, 320.0, 335.0, 6.0, SW - 2.0)
    g.box("screen_framebar", "black", scx - 1.0, 0.0, 1005.0, 1020.0, 6.0, SW - 2.0)
    g.box("screen_beam_low", "dark", scx + 5.0, 0.0, 255.0, 300.0, 30.0, SW + 170.0)
    g.box("screen_beam_top", "dark", scx + 10.0, 0.0, 1040.0, 1120.0, 36.0, SW + 230.0)
    # marquee band with the invented name and bulbs, on the audience face of the top beam
    g.box("screen_marquee", "blade", scx - 9.0, 0.0, 1120.0, 1200.0, 10.0, SW + 60.0)
    g.box("screen_marquee_glow", "glow", scx - 15.0, 0.0, 1142.0, 1178.0, 2.0, SW + 20.0)
    nb = max(6, int((SW + 40.0) / 55.0))
    for i in range(nb + 1):
        yy = -(SW + 40.0) / 2.0 + (SW + 40.0) * i / nb
        g.ell("marquee_bulb", "bulb", scx - 15.0, yy, 1192.0, 3.4, 3.4, 3.4)
    g.text("screen_name_" + key, name, scx - 17.0, 0.0, 1160.0, 54.0, (255, 236, 205), yaw=180.0)
    g.light("screen_light_" + key, scx - 300.0, 0.0, 620.0, 550.0, 1500.0, (210, 228, 255))
    # speaker stacks flanking the screen, facing the audience (-lx)
    for sy in (-1.0, 1.0):
        sy_ly = sy * (SW / 2.0 + 150.0)
        sf = g.sub(scx - 175.0, sy_ly)
        sf.cyl("spk_base", "black", 0.0, 0.0, 0.0, 8.0, 20.0)
        sf.cyl("spk_pole", "steel", 0.0, 0.0, 8.0, 185.0, 4.0)
        sf.box("spk_cab", "dark", 0.0, 0.0, 185.0, 345.0, 52.0, 72.0)
        sf.box("spk_grille", "black", -28.0, 0.0, 200.0, 330.0, 4.0, 60.0)
        sf.rod("spk_cone", "steel", -32.0, 0.0, 265.0, 6.0, 17.0, pitch=90.0)
    bump("screens over pools")

    # ---- projector post behind the audience, lens toward the screen over the water
    pjx, pjy = -W / 2.0 + 330.0, D * 0.16
    pf = g.sub(pjx, pjy)
    pf.cyl("proj_base", "black", 0.0, 0.0, 0.0, 20.0, 16.0)
    pf.cyl("proj_post", "black", 0.0, 0.0, 20.0, 292.0, 5.0)
    pf.box("proj_body", "dark", 0.0, 0.0, 292.0, 352.0, 72.0, 58.0)
    pf.rod("proj_lens", "glow", 42.0, 0.0, 322.0, 12.0, 9.0, pitch=90.0)
    pf.box("proj_vent", "black", -8.0, 0.0, 352.0, 360.0, 40.0, 30.0)
    bump("projectors")

    # ---- deck bar along the back edge: counter along ly, stools on the pool side, back-bar behind
    bar_cx, bar_cy, bar_len = -W / 2.0 + 240.0, -D * 0.18, D * 0.42
    g.box("bar_kick", "black", bar_cx, bar_cy, 0.0, 12.0, 58.0, bar_len - 20.0)
    g.box("bar_body", "dark", bar_cx, bar_cy, 12.0, 108.0, 70.0, bar_len)
    g.box("bar_glow", "glow", bar_cx + 36.5, bar_cy, 68.0, 98.0, 3.0, bar_len - 30.0)
    fin = -bar_len / 2.0 + 14.0
    while fin <= bar_len / 2.0 - 14.0:
        g.box("bar_fin", "steel", bar_cx + 37.0, bar_cy + fin, 18.0, 104.0, 4.0, 5.0)
        fin += 24.0
    g.box("bar_top", "table_top", bar_cx, bar_cy, 108.0, 116.0, 96.0, bar_len + 24.0)
    g.box("bar_rail", "brass", bar_cx + 64.0, bar_cy, 24.0, 28.0, 4.0, bar_len - 40.0)
    nstool = max(2, int(bar_len / 170.0))
    for i in range(nstool):
        sy_ly = bar_cy - bar_len / 2.0 + 85.0 + (bar_len - 170.0) * i / max(1, nstool - 1)
        sf = g.sub(bar_cx + 108.0, sy_ly)
        sf.cyl("stool_foot", "brass", 0.0, 0.0, 0.0, 8.0, 18.0)
        sf.cyl("stool_stem", "black", 0.0, 0.0, 8.0, 76.0, 3.0)
        sf.cyl("stool_seat", "cream", 0.0, 0.0, 76.0, 84.0, 22.0)
        sf.box("stool_back", "dark", 23.0, 0.0, 84.0, 108.0, 6.0, 44.0)
        for dy in (-14.0, 14.0):
            sf.box("stool_upright", "black", 21.0, dy, 82.0, 88.0, 4.0, 4.0)
    shelf_cx = bar_cx - 150.0
    g.box("back_panel", "backbar", shelf_cx, bar_cy, 0.0, 252.0, 24.0, bar_len)
    g.box("back_top_glow", "glow", shelf_cx, bar_cy, 252.0, 258.0, 28.0, bar_len)
    for sz in (95.0, 175.0):
        g.box("back_shelf", "glass", shelf_cx + 16.0, bar_cy, sz, sz + 3.0, 30.0, bar_len - 30.0)
        g.box("back_strip", "glow", shelf_cx + 30.0, bar_cy, sz - 3.0, sz - 0.5, 2.0, bar_len - 40.0)
        nbott = max(3, int((bar_len - 60.0) / 24.0))
        for i in range(nbott):
            by_ = bar_cy - (bar_len - 60.0) / 2.0 + (bar_len - 60.0) * i / max(1, nbott - 1)
            bh = 24.0 + ((i * 37) % 13)
            g.box("back_bottle", "bottle", shelf_cx + 16.0, by_, sz + 3.0, sz + 3.0 + bh, 7.0, 7.0)
    g.box("menu_board", "blade", shelf_cx + 6.0, bar_cy, 258.0, 332.0, 8.0, min(300.0, bar_len * 0.5))
    g.box("menu_glow", "glow", shelf_cx + 11.0, bar_cy, 270.0, 320.0, 2.0, min(260.0, bar_len * 0.44))
    for i in range(3):
        g.cyl("bar_tap", "brass", bar_cx - 12.0, bar_cy - 90.0 + i * 90.0, 116.0, 138.0, 3.5)
    for i in range(4):
        g.cyl("bar_glass", "glow", bar_cx + 20.0, bar_cy - bar_len * 0.28 + i * (bar_len * 0.18), 116.0, 126.0, 3.0)
    g.cyl("bar_bucket", "brass", bar_cx + 26.0, bar_cy + bar_len * 0.30, 116.0, 140.0, 11.0)
    g.light("bar_light_" + key, bar_cx + 170.0, bar_cy, 300.0, 650.0, 950.0, (255, 205, 150))
    bump("pool bars")
    lantern_off = min(bar_len / 2.0 + 130.0, D / 2.0 - 70.0 - abs(bar_cy))
    for sy in (-1.0, 1.0):
        lantern_post(g, bar_cx + 120.0, bar_cy + sy * lantern_off)

    # ---- side strips: deck loungers facing the screen on +ly, cabanas (or parasols) on -ly
    strip_cy_pos = (PW + D) / 4.0
    if D >= 1500.0:
        lx_list = [-W * 0.16, 0.0, W * 0.18]
    else:
        lx_list = [-W * 0.10, W * 0.14]
    for i, lx in enumerate(lx_list):
        deck_lounger(g, lx, strip_cy_pos, mk="navy" if i == 1 else "cream")
    for i in range(len(lx_list) - 1):
        mx = (lx_list[i] + lx_list[i + 1]) / 2.0
        side_table(g, mx, strip_cy_pos)
        g.box("towel_stack", "white", mx + (90.0 if i % 2 else -90.0), strip_cy_pos, 0.0, 20.0, 42.0, 58.0)
    if D >= 1600.0:
        for lx in (-W * 0.14, W * 0.14):
            cabana(g, lx, -strip_cy_pos)
    elif D >= 1400.0:
        for lx in (-W * 0.05, W * 0.12):
            parasol_daybed(g, lx, -strip_cy_pos)
    else:
        parasol_daybed(g, -W * 0.05, -strip_cy_pos)

    # ---- back corner planters, festoon poles and strings (back span and side spans, clear of the
    # screen view and of the cabanas: the front poles sit inboard of the side strips, well back of the screen)
    for sy in (-1.0, 1.0):
        planter_topiary(g, -W / 2.0 + 560.0, sy * (D / 2.0 - 230.0), seed=int(W + sy * D))
    pole_h = 330.0
    back_lx = -W / 2.0 + 250.0
    front_lx = scx - 700.0 if D >= 1600.0 else scx - 520.0
    back_ly, front_ly = D / 2.0 - 110.0, D / 2.0 - 110.0
    for sy in (-1.0, 1.0):
        festoon_pole(g, back_lx, sy * back_ly, pole_h)
        festoon_pole(g, front_lx, sy * front_ly, pole_h)
    festoon(g, (back_lx, -back_ly, pole_h), (back_lx, back_ly, pole_h), sag=70.0)
    for sy in (-1.0, 1.0):
        festoon(g, (back_lx, sy * back_ly, pole_h), (front_lx, sy * front_ly, pole_h), sag=40.0)

    rail_round(g, -W / 2.0 + 30.0, W / 2.0 - 30.0, -D / 2.0 + 30.0, D / 2.0 - 30.0, D * 0.38, 190.0)
    bump("pool cinemas")


# ------------------------------------------------------------------ roof finding (the city_rooftops.py way)
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_top(x, y, world):
    """Highest hit under x, y, looking past HLOD stand-ins, hidden actors and our own pieces."""
    ignore = list(_IGN)
    for _ in range(10):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        cls = actor.get_class().get_name()
        if "HLOD" in label or "HLOD" in cls or label.startswith(P):
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)
            continue
        return t[5].z, label
    return None, ""


def block_rect(name):
    return OP.block(name)


def street_level(world, x0, x1, y0, y1):
    """Median traced ground just outside the block line (sidewalks and streets); fallback is the grid level."""
    zs = []
    pts = []
    for i in range(3):
        t = (i + 0.5) / 3.0
        x = x0 + (x1 - x0) * t
        pts += [(x, y0 - 400.0), (x, y1 + 400.0)]
    for i in range(3):
        t = (i + 0.5) / 3.0
        y = y0 + (y1 - y0) * t
        pts += [(x0 - 400.0, y), (x1 + 400.0, y)]
    for x, y in pts:
        z, _lb = trace_top(x, y, world)
        if z is not None:
            zs.append(z)
    if not zs:
        return -3800.0
    zs.sort()
    return zs[len(zs) // 2]


def roof_class(label, prefixes):
    """The host building surface behind a roof hit, or None: a host-prefix actor that is not a garage,
    mall, pool, terrace or other dressed/furniture surface (see ROOF_EXCLUDE)."""
    for p in prefixes:
        if label.startswith(p):
            core = label[len(p):].lower()
            if any(w in core for w in ROOF_EXCLUDE):
                return None
            return label
    return None


def agree(world, cls, z, x, y):
    zz, lb = trace_top(x, y, world)
    return zz is not None and abs(zz - z) <= FLAT_TOL and lb == cls


def expand_rect(world, cls, z, sx, sy):
    """Grow a roof rectangle from a seed while the traces agree; then check the interior is mostly flat roof."""
    x0 = x1 = sx
    y0 = y1 = sy
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, x1 + ROOF_GROW, (y0 + y1) / 2.0):
            x1 += ROOF_GROW
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, x0 - ROOF_GROW, (y0 + y1) / 2.0):
            x0 -= ROOF_GROW
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, (x0 + x1) / 2.0, y1 + ROOF_GROW):
            y1 += ROOF_GROW
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, (x0 + x1) / 2.0, y0 - ROOF_GROW):
            y0 -= ROOF_GROW
        else:
            break
    good = total = 0
    x = x0 + 250.0
    while x <= x1 - 250.0 + 1.0:
        y = y0 + 250.0
        while y <= y1 - 250.0 + 1.0:
            total += 1
            if agree(world, cls, z, x, y):
                good += 1
            y += 500.0
        x += 500.0
    if total and good / total < 0.66:
        return None
    return (x0, x1, y0, y1)


def find_roofs(clear):
    """Every flat resort-hotel roof expanse at least 15 m over its block's street, largest first:
    [(host label, z, rect, block, area name)]."""
    roofs = []
    for area_name, dist_key, prefixes in AREAS:
        blocks = OP.district_blocks(dist_key)
        log(f"{area_name}: {len(blocks)} blocks ({', '.join(blocks)})")
        for block in blocks:
            x0, x1, y0, y1 = block_rect(block)
            street = street_level(clear.world, x0, x1, y0, y1)
            y = y0 + 1500.0 + ROOF_STEP / 2.0
            while y < y1 - 1500.0:
                x = x0 + 1500.0 + ROOF_STEP / 2.0
                while x < x1 - 1500.0:
                    z, lb = trace_top(x, y, clear.world)
                    cls = roof_class(lb, prefixes) if z is not None else None
                    if cls is not None and z >= street + MIN_STREET_UP:
                        if any(r[0] == cls and abs(r[1] - z) <= FLAT_TOL and
                               r[2][0] - ROOF_GROW < x < r[2][1] + ROOF_GROW and
                               r[2][2] - ROOF_GROW < y < r[2][3] + ROOF_GROW for r in roofs):
                            x += ROOF_STEP
                            continue
                        rect = expand_rect(clear.world, cls, z, x, y)
                        if rect is not None and rect[1] - rect[0] >= 800.0 and rect[3] - rect[2] >= 800.0:
                            if not any(r[0] == cls and abs(r[1] - z) <= 100.0 and
                                       r[2][0] < rect[1] and rect[0] < r[2][1] and
                                       r[2][2] < rect[3] and rect[2] < r[2][3] for r in roofs):
                                roofs.append((cls, z, rect, block, area_name))
                                log(f"roof on {block} ({area_name}): {cls} at z {z:.0f}, "
                                    f"{rect[1] - rect[0]:.0f} x {rect[3] - rect[2]:.0f} cm")
                    x += ROOF_STEP
                y += ROOF_STEP
    roofs.sort(key=lambda r: -(r[2][1] - r[2][0]) * (r[2][3] - r[2][2]))
    log(f"roof rectangles at least 15 m up: {len(roofs)}")
    return roofs


# ------------------------------------------------------------------ placement
def plant_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, hatch, kiosk or screen wall within PLANT_KEEP (4 m) of the footprint.
    Low parapets, rails and roof edges may sit closer. Own claims are skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z + 1.0, z + h), max(z + 1.0, z + h))
    for i in clear._hits(q, PLANT_KEEP):
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if any(k in lb for k in ALLOW_NEAR):
            continue
        return lb
    return None


def dressed_near(clear, x0, x1, y0, y1, z):
    """An earlier rooftop-dressing job's piece within 2 m of the footprint (plan) at venue heights, or None."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z - 100.0, z + CHECK_H)
    for i in clear._hits(q, 200.0):
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if lb.startswith(DRESSED_PREFIXES):
            return lb
    return None


def roof_holds(world, cls, z, cx, cy, fw, fd):
    """The venue footprint stands wholly on one flat roof: a perimeter ring (inset 60) plus centre."""
    pts = [(cx, cy)]
    nxx = max(2, int(fw / 500.0))
    nyy = max(2, int(fd / 500.0))
    for i in range(nxx + 1):
        t = i / float(nxx)
        pts.append((cx - fw / 2.0 + 60.0 + (fw - 120.0) * t, cy - fd / 2.0 + 60.0))
        pts.append((cx - fw / 2.0 + 60.0 + (fw - 120.0) * t, cy + fd / 2.0 - 60.0))
    for j in range(nyy + 1):
        t = j / float(nyy)
        pts.append((cx - fw / 2.0 + 60.0, cy - fd / 2.0 + 60.0 + (fd - 120.0) * t))
        pts.append((cx + fw / 2.0 - 60.0, cy - fd / 2.0 + 60.0 + (fd - 120.0) * t))
    for (x, y) in pts:
        if not agree(world, cls, z, x, y):
            return False
    return True


PLACED_CENTRES = []


def try_place(clear, b, roof, W, D, yaw, name):
    """First-fit a venue of deck W x D at orientation yaw inside one roof rectangle:
    quiet blocked/plant/dressed checks, dense roof traces, then is_clear, build and claim."""
    cls, z, rect, block, area_name = roof
    x0, x1, y0, y1 = rect
    fw, fd = (D, W) if int(round(yaw / 90.0)) % 2 else (W, D)
    if x1 - x0 < fw + 2.0 * INSET or y1 - y0 < fd + 2.0 * INSET:
        return False
    tried = 0
    reasons = {}
    cy = y0 + fd / 2.0 + INSET
    while cy <= y1 - fd / 2.0 - INSET + 1.0:
        cx = x0 + fw / 2.0 + INSET
        while cx <= x1 - fw / 2.0 - INSET + 1.0:
            tried += 1
            if any(math.hypot(cx - px, cy - py) < MIN_SEP for (px, py) in PLACED_CENTRES):
                reasons["within 80 m of an earlier venue"] = reasons.get("within 80 m of an earlier venue", 0) + 1
                cx += 200.0
                continue
            bx0, bx1 = cx - fw / 2.0, cx + fw / 2.0
            by0, by1 = cy - fd / 2.0, cy + fd / 2.0
            why = clear.blocked_by(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H, margin=50.0)
            if why is None:
                blocker = plant_blocked(clear, bx0, bx1, by0, by1, z, CHECK_H)
                if blocker is not None:
                    why = f"roof plant within 4 m ({blocker})"
            if why is None:
                dressed = dressed_near(clear, bx0, bx1, by0, by1, z)
                if dressed is not None:
                    why = f"earlier rooftop dressing within 2 m ({dressed})"
            if why is None and not roof_holds(clear.world, cls, z, cx, cy, fw, fd):
                why = "roof not flat under the footprint"
            if why is None:
                if clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H, margin=50.0,
                                  what=f"'{name}' on {block}"):
                    f = Frame(b, cx, cy, z, yaw)
                    build_venue(f, name, W, D)
                    clear.claim(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H)
                    PLACED_CENTRES.append((cx, cy))
                    log(f"place '{name}' ({W:.0f} x {D:.0f} cm, yaw {yaw:.0f}) on the {block} roof "
                        f"in {area_name} at ({cx:.0f},{cy:.0f},{z:.0f}) on {cls}")
                    bump("venues")
                    return True
                why = "not clear (see above)"
            reasons[why] = reasons.get(why, 0) + 1
            cx += 200.0
        cy += 200.0
    detail = "; ".join(f"{k} ({v})" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:3])
    log(f"skip '{name}' {W:.0f} x {D:.0f} yaw {yaw:.0f} on {block}: no clear spot "
        f"({tried} spots tried: {detail or 'none in range'})")
    return False


def place_all(clear, b, roofs):
    used = set()
    made = 0
    for name in NAMES:
        if made >= MAX_VENUES:
            break
        placed = False
        for ri, roof in enumerate(roofs):
            if ri in used:
                continue
            _cls, _z, rect, _block, _area = roof
            rw, rd = rect[1] - rect[0], rect[3] - rect[2]
            yaws = [0.0, 90.0] if rw >= rd else [90.0, 0.0]
            for (W, D) in SIZES:
                done = False
                for yaw in yaws:
                    if try_place(clear, b, roof, W, D, yaw, name):
                        used.add(ri)
                        made += 1
                        placed = True
                        done = True
                        break
                if done:
                    break
            if placed:
                break
        if not placed:
            log(f"skip '{name}': no qualifying resort roof left")
            SKIPPED.append(name)
    log(f"pool cinemas: {made} placed")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    roofs = find_roofs(clear)
    if not roofs:
        log("no flat resort hotel roof at least 15 m up in the Lagoon Resort, the Strip or the "
            "Neighborhoods (their district jobs may not be run yet): nothing built")
        return
    b = Batch()
    place_all(clear, b, roofs)
    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped names with no roof: {SKIPPED}")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
