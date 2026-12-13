"""amen_cinema: Cinema Quarter loft amenities (job 364 of the office swarm).

SWARM.md row 364, word for word:
"Apartment amenities (add-only): Cinema Quarter lofts: a rooftop pool facing an outdoor screen, float-in
cinema loungers, a sky lounge"

Ryan's apartment rule (top of SWARM.md), word for word:
"Apartments can't be normal apartments... they have to be fucking awesome to explore and have absurd
amenities like lagunas/wave pools with beaches and water parks (that the user can actually go on). all the
ridiculous amenities of the top societies in the world. And everything beautiful! LFG"

SWARM.md, "Apartment amenities (290-299, 360-368, Dec 13)", word for word (the parts that bind this job):
- "Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, `Clearance`,
  no people, no real brands, logs, self-review passes, no final pass."
- "Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can
  see under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden
  inside a solid deck."
- "The amenities of the richest places in the world: ... rooftop and cliff-edge infinity pools with glass
  edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits, palms ..."
- "Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way `city_rooftops.py` finds roofs,
  4 m from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."

What it builds (label prefix amcix_, folder City/Amenities/Cinema; existing materials only, nothing created):
The Cinema Quarter is job 197's district (`r3_cinema.py`, prefix cinx_): the ring 3 south blocks
A-D x S9-S10 from `district_plan.theme_blocks("cinema")`, holding grand cinemas, a studio backlot, a
rooftop cinema, cafe rows, film lofts, a park and a parking deck. This job adds amenities on the flat free
roofs of those blocks, discovered at run time with downward traces (the `city_rooftops.py` way):
  1. Rooftop pool facing an outdoor screen (on roofs at least 15 m x 15 m): a stone deck, a 7.2 m x 4.2 m
     basin with submerged steps and a bench under the city's water material, tiled coping, a dark wet-edge
     waterline band, underwater lights and a pool ladder, a glass edge on the view side, a raised spa with
     jets, a lit outdoor screen (dark bezel, white lit face, an abstract test-pattern, a marquee band with
     the invented name), two cinema loungers facing it, a projector post, topiary, lanterns, festoon lights
     and glass rails.
  2. Float-in cinema (on roofs at least 12 m x 12 m): a shallow water basin with coping and entry steps, six
     floating loungers tethered in two rows facing a smaller lit screen, a popcorn-and-drinks cart with a lit
     shelf of bottles, topiary, a lantern, festoon lights and glass rails.
  3. Sky lounge (on roofs at least 12 m x 12 m): a pergola over a lit bar counter with stools and a back-bar
     of shelving and bottles, a lounge set, a fire pit with armchairs, planters, a lantern, a lit invented-name
     sign and glass rails.
Every module keeps 4 m from rooftop plant, screen walls, kiosks, pergola posts and hatches (low parapets and
edge rails may sit closer), stands only on one flat roof (traced at nine points), and is checked with
`city_clear.Clearance` and claimed before the next one. No slides or lazy rivers are built, so no Rides JSONs
and no WurkRide actors are needed. A district with no qualifying roof logs it and ends cleanly.

Photoreal pass (job 435, pass_amen_cinema, same prefix amcix_, same folder, no new footprints: every module
stays on the roof it was placed on):
- Water edges: the wet-edge bands floated 3 cm off the basin walls and shared the water's top face (flicker);
  they now butt the wall and sit 0.5 cm above the surface. Spa water raised to a believable level with a tiled
  waterline, and the jets lowered to break the surface instead of standing 14 cm out of it. Underwater lights
  set into the wall faces, step nosings added, the pool ladders re-seated so they stand on the basin floor with
  their grips over the coping (their rungs used to run inside the wall), the spa ice bucket set on the coping
  centre. The spa moved 20 cm inboard (its coping ran through the rail) and one sky-lounge planter 15 cm
  (its topiary crossed the rail glass).
- Deck and structure: a raised stone border round each deck; the loungers rebuilt on their legs (the old
  legs sank 14 cm into the deck); every screen leg gets a foot plate, the lit face a speaker bar, and the
  marquee bulbs, glow strip and name text are seated on the marquee face.
- Furniture: bar stools tucked under the counter, back-bar shelves butted to the panel, the name-sign blade
  attached to its posts, the popcorn cart body lifted onto real wheels, the fire pit moved 60 cm clear of the
  rail with a glass wind guard, taps moved onto the bar top, the lantern rebuilt as four glass panes between
  corner posts.
- Look: festoon strings now carry their wire; topiary is real leaf-card puffs (SM_Lifex_LeafA) over a core,
  with a soil bed in each planter, instead of smooth spheres and boxes.
- Order: materials load before the old pieces are destroyed, so a missing material never leaves the roof bare.
No actor hidden, nothing moved past its module's claimed footprint, still safe to re-run (destroys only
amcix_*).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with amcix_, and nothing else. It
  never moves, hides or edits anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance(own_prefix="amcix_") before anything is placed and
  claimed after. Blocked or unroofed spots are skipped and logged.
- Everything stays inside the Cinema Quarter's blocks and inside the discovered roof rectangle (1 m inset).
- No people, no real brands, invented names only, no browns on facades or furniture.
- Repeated parts are instanced (one ISM actor per part mesh and material); lights cast no shadows.

Run in the live editor (PC session only, after job 197):
    py "Scripts/amen_cinema.py"
Log: amen_cinema.txt next to this script.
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
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "paving": [SF + "MI_SF_Paving", "/Game/City/Plazas/M_PLZ_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "basin": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "waterline": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Plazas/M_PLZ_Concrete"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet"],
    "deck_dark": ["/Game/City/Plazas/M_PLZ_Black", LX + "M_Lifex_Black"],
    "glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "teal": [LX + "M_Lifex_AwningTeal", SF + "MI_SF_AwningCream"],
    "table_top": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Furniture/M_Furn_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "screen": ["/Game/City/Rooftops/M_Roof_White", "/Game/City/Plazas/M_PLZ_White"],
    "screen_glow": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/Signage/M_SGN_GlowWarm"],
    "blade": ["/Game/City/Signage/M_SGN_Black", LX + "M_Lifex_Black"],
    "bottle": [SF + "MI_SF_Bottle", "/Game/City/Signage/M_SGN_GlowWarm"],
    "backbar": [SF + "MI_SF_BlackStone", SF + "MI_SF_Panel_restaurant"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
LEAF = "/Game/City/StreetLife/SM_Lifex_LeafA"   # the leaf card the city's shrubs are dressed with

# Module sizes (cm): every one fits a 15 m x 15 m roof, the pool rule's minimum.
POOL_W, POOL_D, POOL_H = 1300.0, 1200.0, 700.0
FLOAT_W, FLOAT_D, FLOAT_H = 1300.0, 1100.0, 700.0
LOUNGE_W, LOUNGE_D, LOUNGE_H = 1200.0, 900.0, 700.0
INSET = 100.0             # module inset from the discovered roof edge
PLANT_KEEP = 400.0        # keep-out around rooftop plant, screen walls, kiosks, pergola posts, hatches
ALLOW_NEAR = ("parapet", "roof_edge", "railing", "rail_", "cornice", "balustrade", "coping")
MIN_STREET_UP = 1500.0    # a roof must stand 15 m above its block's street
FLAT_TOL = 25.0          # neighbouring traces count as the same roof within this
ROOF_STEP = 1000.0        # roof scan lattice (10 m)
ROOF_GROW = 200.0        # roof rectangle growth step
ROOF_MAX_STEPS = 20      # up to 40 m from a seed
POOL_MIN_ROOF = 1500.0    # 15 m x 15 m, the rooftop pool rule
ROOF_MIN_ROOF = 1200.0    # 12 m x 12 m for the non-pool modules

POOL_NAMES = ["THE DEEP REEL", "SUNSET CUT", "THE BLUE SCREEN", "PALM & PROJECTOR"]
FLOAT_NAMES = ["FLOAT HOUSE", "REEL CURRENT", "THE DRIFT", "NIGHT TIDE"]
LOUNGE_NAMES = ["THE PROJECTOR LOUNGE", "FRAME & FLAME", "CUT & LIGHT", "THE SKY REEL"]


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
            if unreal.EditorAssetLibrary.does_asset_exist(path):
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
_used_labels = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "water", "jet", "glass", "bottle", "screen_glow")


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
        """One instance of a real project mesh (its own pivot, scaled), for pieces a box can't read as."""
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


def give_label(label):
    """A unique actor label with our prefix: repeated part labels (lamp_light, screen_light) get a number."""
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


def light_now(label, x, y, z, intensity, radius, rgb):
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
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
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


# ------------------------------------------------------------------ shared part builders (z from the deck top)
def rail(f, x0, x1, y0, y1, h=102.0, gap=None):
    """A glass safety rail round a deck rectangle: steel posts, glass panels and a brass top rail.

    gap is an optional (gy0, gy1) opening on the x0 side. Posts are de-duplicated so no two instances share a spot.
    """
    posts = set()

    def seg(ax, ay, bx, by):
        length = math.hypot(bx - ax, by - ay)
        if length < 20.0:
            return
        n = max(1, int(length / 150.0))
        for i in range(n + 1):
            t = i / n
            posts.add((round(ax + (bx - ax) * t, 1), round(ay + (by - ay) * t, 1)))
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        if abs(bx - ax) >= abs(by - ay):
            gy = my + (3.75 if by <= y0 + 1.0 else -3.75)
            f.box("rail_shoe", "steel", mx, gy, 0.0, 6.0, length - 10.0, 6.0)
            f.box("rail_glass", "glass", mx, gy, 6.0, h, length - 10.0, 2.5)
            f.box("rail_top", "brass", mx, my, h, h + 5.0, length - 6.0, 6.0)
        else:
            gx = mx + (3.75 if bx <= x0 + 1.0 else -3.75)
            f.box("rail_shoe", "steel", gx, my, 0.0, 6.0, 6.0, length - 10.0)
            f.box("rail_glass", "glass", gx, my, 6.0, h, 2.5, length - 10.0)
            f.box("rail_top", "brass", mx, my, h, h + 5.0, 6.0, length - 6.0)

    seg(x0, y1, x1, y1)
    seg(x0, y0, x1, y0)
    seg(x1, y0, x1, y1)
    if gap:
        seg(x0, y0, x0, gap[0])
        seg(x0, gap[1], x0, y1)
    else:
        seg(x0, y0, x0, y1)
    for px, py in sorted(posts):
        f.box("rail_post", "steel", px, py, 0.0, h, 5.0, 5.0)
    bump("glass rails")


def leaf_puffs(f, lx, ly, zc, r, n=9, seed=0, squash=0.85, core=True):
    """A leafy mass: a matte core under n leaf-card puffs spread over a sphere (SM_Lifex_LeafA, the same
    card the city's shrubs are dressed with), each card its own yaw with a small pitch and roll."""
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


def deck_border(f, w, d, width=22.0, h=3.0):
    """A low stone kerb round a module deck's edge (a paver border on the base slab, 3 cm proud)."""
    for sy in (-1.0, 1.0):
        f.box("deck_border", "white", 0.0, sy * (d / 2.0 - width / 2.0), 6.0, 6.0 + h, w, width)
    for sx in (-1.0, 1.0):
        f.box("deck_border", "white", sx * (w / 2.0 - width / 2.0), 0.0, 6.0, 6.0 + h,
              width, d - 2.0 * width)


def planter_topiary(f, lx, ly, kind=0, size=1.0, seed=0):
    """A carved stone planter with a soil bed and a clipped topiary: a leaf-card ball, a leaf-card cone
    or a two-ball stack."""
    pf = f.sub(lx, ly)
    s = 80.0 * size
    pf.box("planter_base", "planter", 0.0, 0.0, 0.0, 12.0, s + 16.0, s + 16.0)
    pf.box("planter_body", "planter", 0.0, 0.0, 12.0, 72.0 * size, s, s)
    pf.box("planter_lip", "planter", 0.0, 0.0, 72.0 * size, 82.0 * size, s + 12.0, s + 12.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 82.0 * size, 85.0 * size, s - 16.0, s - 16.0)
    top = 85.0 * size
    if kind == 0:
        leaf_puffs(pf, 0.0, 0.0, top + 44.0 * size, 48.0 * size, n=9, seed=seed)
    elif kind == 1:
        for k, (z0, z1, rr, n) in enumerate(((0.0, 60.0, 40.0, 8), (60.0, 110.0, 28.0, 6),
                                            (110.0, 150.0, 15.0, 5))):
            pf.cyl("topiary_cone", "leaf", 0.0, 0.0, top + z0 * size, top + z1 * size, rr * size)
            leaf_puffs(pf, 0.0, 0.0, top + (z0 + z1) / 2.0 * size, rr * 1.05 * size,
                       n=n, seed=seed + k, squash=0.6, core=False)
    else:
        pf.cyl("topiary_stem", "black", 0.0, 0.0, top, top + 36.0 * size, 3.0)
        leaf_puffs(pf, 0.0, 0.0, top + 36.0 * size, 32.0 * size, n=6, seed=seed)
        leaf_puffs(pf, 0.0, 0.0, top + 112.0 * size, 24.0 * size, n=5, seed=seed + 1)
    bump("planters")


def lantern_post(f, lx, ly, h=420.0, lit=True):
    """A black lantern post: stepped base, pole, a four-pane warm glass lantern between corner posts, cap."""
    lf = f.sub(lx, ly)
    lf.cyl("lamp_base", "black", 0.0, 0.0, 0.0, 40.0, 16.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 40.0, h - 50.0, 6.0)
    lf.cyl("lamp_collar", "brass", 0.0, 0.0, h - 50.0, h - 44.0, 8.0)
    for q in (-1.0, 1.0):
        lf.box("lamp_glass", "lantern", 0.0, q * 13.0, h - 44.0, h + 16.0, 22.0, 2.0)
        lf.box("lamp_glass", "lantern", q * 13.0, 0.0, h - 44.0, h + 16.0, 2.0, 22.0)
        for q2 in (-1.0, 1.0):
            lf.box("lamp_post", "black", q * 13.0, q2 * 13.0, h - 44.0, h + 16.0, 4.0, 4.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 16.0, h + 44.0, 52.0, 52.0)
    lf.ell("lamp_finial", "brass", 0.0, 0.0, h + 51.0, 7.0, 7.0, 7.0)
    if lit:
        lf.light("lamp_light", 0.0, 0.0, h - 10.0, 700.0, 800.0)
    bump("lanterns")


def festoon(f, x0, y0, z0, x1, y1, z1, sag=60.0):
    """Warm bulbs along a sagging string between two points, with the wire they hang from."""
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(length / 80.0))
    pts = []
    for i in range(n + 1):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        z = z0 + (z1 - z0) * t - sag * math.sin(math.pi * t)
        pts.append((x, y, z))
        f.ell("festoon_bulb", "bulb", x, y, z, 3.2, 3.2, 4.2)
    for (ax, ay, az), (bx, by, bz) in zip(pts, pts[1:]):
        d = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
        if d < 1.0:
            continue
        f.rod("festoon_wire", "wire", (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, d, 0.5,
              yaw=math.degrees(math.atan2(by - ay, bx - ax)),
              pitch=math.degrees(math.asin((bz - az) / d)))
    bump("festoon strings")


def lounger(f, lx, ly, yaw=0.0, mk="cream"):
    """A cinema lounger: dark legs and frame on the deck, cream pad, stepped reclining back. Faces +y before yaw."""
    lf = f.sub(lx, ly, yaw)
    for dx in (-26.0, 26.0):
        for dy in (-66.0, 66.0):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 12.0, 4.0, 4.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 12.0, 20.0, 66.0, 164.0)
    lf.box("lounger_pad", mk, 0.0, 0.0, 20.0, 32.0, 60.0, 156.0)
    lf.box("lounger_back", mk, 0.0, -62.0, 32.0, 56.0, 60.0, 10.0)
    lf.box("lounger_back", mk, 0.0, -55.0, 56.0, 80.0, 52.0, 10.0)
    lf.box("lounger_back", mk, 0.0, -48.0, 80.0, 98.0, 44.0, 10.0)
    bump("loungers")


def float_lounger(f, lx, ly, yaw=0.0):
    """A floating cinema lounger in shallow water: white foam float, teal cushion, stepped back, cup well."""
    lf = f.sub(lx, ly, yaw)
    lf.box("float_base", "white", 0.0, 0.0, 20.0, 30.0, 84.0, 168.0)
    lf.box("float_rim", "cream", 0.0, 0.0, 30.0, 34.0, 90.0, 174.0)
    lf.box("float_pad", "teal", 0.0, 0.0, 34.0, 40.0, 74.0, 158.0)
    lf.box("float_back", "teal", 0.0, -58.0, 40.0, 60.0, 74.0, 10.0)
    lf.box("float_back", "teal", 0.0, -50.0, 60.0, 80.0, 64.0, 10.0)
    lf.box("float_back", "teal", 0.0, -43.0, 80.0, 98.0, 54.0, 10.0)
    lf.box("float_cup", "black", 24.0, 46.0, 40.0, 44.0, 12.0, 12.0)
    bump("float loungers")


def chair(f, lx, ly, yaw=0.0):
    """A club armchair, facing +y before yaw."""
    cf = f.sub(lx, ly, yaw)
    cf.box("chair_seat", "cream", 0.0, 0.0, 36.0, 52.0, 46.0, 50.0)
    cf.box("chair_back", "cream", 0.0, -23.0, 52.0, 94.0, 40.0, 7.0)
    for sx in (-24.0, 24.0):
        cf.box("chair_arm", "black", sx, 0.0, 52.0, 64.0, 5.0, 46.0)
    for dx in (-18.0, 18.0):
        for dy in (-18.0, 18.0):
            cf.box("chair_leg", "black", dx, dy, 0.0, 36.0, 3.0, 3.0)
    bump("armchairs")


def sofa(f, lx, ly, yaw=0.0, length=170.0):
    """A low club sofa running along local x and facing +y before yaw."""
    sf = f.sub(lx, ly, yaw)
    sf.box("sofa_base", "cream", 0.0, 0.0, 0.0, 36.0, length, 36.0)
    sf.box("sofa_back", "cream", 0.0, -18.0, 36.0, 98.0, length - 24.0, 12.0)
    for sx in (-1.0, 1.0):
        sf.box("sofa_arm", "cream", sx * (length / 2.0 - 6.0), 0.0, 36.0, 62.0, 12.0, 52.0)
    n = max(2, int(length / 55.0))
    for i in range(n):
        x = -(length - 30.0) / 2.0 + (i + 0.5) * (length - 30.0) / n
        sf.box("sofa_cushion", "teal", x, 8.0, 36.0, 48.0, (length - 30.0) / n - 6.0, 40.0)
    bump("sofas")


def lounge_set(f, lx, ly, yaw=0.0):
    """Two sofas facing each other over a stone coffee table."""
    sf = f.sub(lx, ly, yaw)
    sofa(sf, 0.0, 105.0, 180.0, 150.0)
    sofa(sf, 0.0, -105.0, 0.0, 150.0)
    sf.box("coffee_base", "black", 0.0, 0.0, 0.0, 34.0, 40.0, 60.0)
    sf.box("coffee_top", "table_top", 0.0, 0.0, 34.0, 40.0, 110.0, 60.0)
    sf.cyl("coffee_bowl", "brass", 0.0, 0.0, 40.0, 46.0, 12.0)
    bump("lounge sets")


def side_table(f, lx, ly):
    tf = f.sub(lx, ly)
    tf.cyl("side_top", "table_top", 0.0, 0.0, 48.0, 52.0, 24.0)
    tf.cyl("side_stem", "black", 0.0, 0.0, 4.0, 48.0, 2.5)
    tf.cyl("side_foot", "brass", 0.0, 0.0, 0.0, 4.0, 16.0)


def bar_counter(f, lx, ly, yaw, length):
    """A back-lit bar counter running along local x, stools on its +y side."""
    bf = f.sub(lx, ly, yaw)
    bf.box("bar_kick", "black", 0.0, 0.0, 0.0, 10.0, length - 10.0, 52.0)
    bf.box("bar_body", "black", 0.0, 0.0, 10.0, 108.0, length, 60.0)
    bf.box("bar_glow", "glow", 0.0, 31.0, 70.0, 100.0, length - 20.0, 2.0)
    bf.box("bar_top", "table_top", 0.0, 0.0, 108.0, 116.0, length + 20.0, 80.0)
    bf.rod("bar_rail", "brass", 0.0, 44.0, 24.0, length - 40.0, 1.8, pitch=90.0)
    n = max(2, int(length / 130.0))
    for i in range(n):
        x = -length / 2.0 + 65.0 + (length - 130.0) * i / max(1, n - 1)
        bf.cyl("stool_foot", "brass", x, 60.0, 0.0, 8.0, 18.0)
        bf.cyl("stool_stem", "black", x, 60.0, 8.0, 74.0, 2.5)
        bf.cyl("stool_seat", "cream", x, 60.0, 74.0, 80.0, 22.0)
    bump("bars")


def back_bar(f, lx, ly, yaw, length):
    """A back-bar running along local x: dark panel, two glass shelves of lit bottles, glow strip on top."""
    bf = f.sub(lx, ly, yaw)
    bf.box("back_panel", "backbar", 0.0, 0.0, 0.0, 250.0, length, 24.0)
    bf.box("back_top", "glow", 0.0, 0.0, 250.0, 256.0, length, 26.0)
    for z in (90.0, 170.0):
        bf.box("back_shelf", "glass", 0.0, 22.0, z, z + 3.0, length - 30.0, 20.0)
        n = max(3, int((length - 60.0) / 22.0))
        for i in range(n):
            x = -(n - 1) * 11.0 + i * 22.0
            h = 22.0 + ((i * 37) % 14)
            bf.box("back_bottle", "bottle", x, 22.0, z + 3.0, z + 3.0 + h, 7.0, 7.0)
    bump("back-bars")


def fire_pit(f, lx, ly):
    """A round stone fire bowl with dark coals and a warm ember bed, a panelled glass wind guard on brass
    posts, four armchairs round it."""
    ff = f.sub(lx, ly)
    ff.cyl("fire_ring", "stone", 0.0, 0.0, 0.0, 40.0, 70.0)
    ff.cyl("fire_inner", "black", 0.0, 0.0, 40.0, 44.0, 56.0)
    ff.cyl("fire_ember", "glow", 0.0, 0.0, 44.0, 48.0, 48.0)
    n, r = 8, 52.0
    seg = 2.0 * r * math.sin(math.pi / n) - 1.0
    ap = r * math.cos(math.pi / n)
    for k in range(n):
        a = (k + 0.5) * 360.0 / n
        ff.box("fire_glass", "glass", math.cos(math.radians(a)) * ap, math.sin(math.radians(a)) * ap,
               48.0, 72.0, seg, 2.0, yaw=a + 90.0)
        aj = k * 360.0 / n
        ff.cyl("fire_glass_post", "brass", math.cos(math.radians(aj)) * r, math.sin(math.radians(aj)) * r,
               48.0, 74.0, 1.5)
    for k in range(4):
        a = k * 90.0 + 45.0
        chair(ff, *rel(0.0, 0.0, a, 150.0, 0.0), yaw=a + 90.0)
    bump("fire pits")


def name_sign(f, name, lx, ly, yaw=0.0):
    """A lit sign board: brass posts, black blade, warm glow cap, invented name in warm letters."""
    sf = f.sub(lx, ly, yaw)
    for sy in (-1.0, 1.0):
        sf.cyl("sign_foot", "stone", -7.5, sy * 90.0, 0.0, 4.0, 10.0)
        sf.cyl("sign_post", "brass", -7.5, sy * 90.0, 4.0, 300.0, 3.5)
    sf.box("sign_blade", "blade", 0.0, 0.0, 170.0, 290.0, 8.0, 220.0)
    sf.box("sign_cap", "glow", 0.0, 0.0, 290.0, 296.0, 10.0, 224.0)
    sf.text("sign_" + slug(name), name, 6.0, 0.0, 230.0, 44.0, (255, 214, 170))
    bump("name signs")


def screen_wall(f, cx, cy, width, height, name):
    """A lit outdoor cinema screen facing -x: dark legs and backing, white lit face, abstract test-pattern,
    a marquee band with the invented name and two speaker boxes."""
    sf = f.sub(cx, cy)
    for sy in (-1.0, 1.0):
        sf.box("screen_foot", "steel", 0.0, sy * (width / 2.0 - 20.0), 0.0, 6.0, 44.0, 44.0)
        sf.box("screen_leg", "metal", 0.0, sy * (width / 2.0 - 20.0), 6.0, height, 24.0, 24.0)
    sf.box("screen_back", "metal", 18.0, 0.0, 6.0, height, 12.0, width)
    sf.box("screen_face", "screen", 11.0, 0.0, 38.0, height - 18.0, 2.0, width - 20.0)
    sf.box("screen_lit", "screen_glow", 9.5, 0.0, 44.0, height - 24.0, 1.0, width - 34.0)
    sf.box("screen_speaker_bar", "black", 10.5, 0.0, 20.0, 38.0, 3.0, width - 40.0)
    # abstract test-pattern: a horizon band and a few soft blocks, no text, no brands
    bw = width - 80.0
    sf.box("screen_bar", "white", 8.5, 0.0, 52.0, 62.0, 1.0, bw)
    col = bw / 3.0 - 10.0
    sf.box("screen_bar", "deck_dark", 8.5, -bw / 3.0, 62.0, height - 60.0, 1.0, col)
    sf.box("screen_bar", "glow", 8.5, bw / 3.0, 62.0, height / 2.0, 1.0, col)
    sf.box("screen_bar", "teal", 8.5, 0.0, 62.0, height / 2.5, 1.0, col)
    sf.box("screen_bar", "white", 8.5, bw / 3.0, height / 2.0, height - 60.0, 1.0, col)
    sf.box("screen_bar", "deck_dark", 8.5, 0.0, height - 60.0, height - 52.0, 1.0, bw)
    # marquee band and name
    sf.box("screen_marquee", "blade", 18.0, 0.0, height, height + 42.0, 12.0, width + 60.0)
    sf.box("screen_marquee_glow", "glow", 11.5, 0.0, height + 6.0, height + 36.0, 1.0, width + 20.0)
    nb = max(6, int((width + 40.0) / 40.0))
    for i in range(nb + 1):
        yy = -(width + 40.0) / 2.0 + (width + 40.0) * i / nb
        sf.ell("marquee_bulb", "bulb", 12.0, yy, height + 10.0, 3.2, 3.2, 3.2)
    sf.text("screen_name_" + slug(name), name, 11.5, 0.0, height + 21.0, 40.0, (255, 236, 205), yaw=180.0)
    # speakers on the outward face
    for sy in (-1.0, 1.0):
        sf.box("screen_speaker", "black", -20.0, sy * (width / 2.0 + 50.0), 20.0, 170.0, 22.0, 70.0)
        sf.rod("screen_speaker_cone", "metal", -33.0, sy * (width / 2.0 + 50.0), 95.0, 4.0, 14.0, pitch=90.0)
    sf.light("screen_light", -90.0, 0.0, height / 2.0, 800.0, 1400.0, (215, 232, 255))
    bump("outdoor screens")


def projector(f, lx, ly):
    """A projector on a black post, lens facing +x toward the screen."""
    pf = f.sub(lx, ly)
    pf.cyl("proj_base", "black", 0.0, 0.0, 0.0, 24.0, 14.0)
    pf.cyl("proj_post", "black", 0.0, 0.0, 24.0, 170.0, 5.0)
    pf.box("proj_body", "metal", 0.0, 0.0, 170.0, 210.0, 60.0, 46.0)
    pf.rod("proj_lens", "glow", 35.0, 0.0, 190.0, 10.0, 9.0, pitch=90.0)
    pf.box("proj_vent", "black", -6.0, 0.0, 210.0, 218.0, 40.0, 30.0)
    bump("projectors")


def pool_ladder(f, lx, ly, mk="steel"):
    """A pool ladder standing on the basin floor by the +x wall: two rails, three rungs and a top grip that
    reaches out over the coping."""
    lf = f.sub(lx, ly)
    for sy in (-32.0, 32.0):
        lf.cyl("ladder_post", mk, 0.0, sy, 6.0, 76.0, 2.2)
        lf.rod("ladder_grip", mk, 10.0, sy, 76.0, 20.0, 2.2, pitch=90.0)
    for z in (20.0, 35.0, 50.0):
        lf.rod("ladder_rung", mk, 0.0, 0.0, z, 63.0, 2.0, yaw=90.0, pitch=90.0)


# ------------------------------------------------------------------ the three modules (f: Frame at module centre, oz = roof top)
def build_pool_screen(f, name):
    """A rooftop pool facing a lit outdoor screen: deck, basin with steps and bench under the city's water,
    coping and wet edge, a glass view edge, a raised spa, two cinema loungers, a projector, topiary, lanterns,
    festoon strings, glass rails and a lit invented name on the marquee."""
    key = slug(name)
    f.box("deck", "paving", 0.0, 0.0, 0.0, 6.0, POOL_W, POOL_D)
    f.box("deck_inlay", "granite", 0.0, 0.0, 6.0, 7.5, POOL_W - 80.0, POOL_D - 80.0)
    deck_border(f, POOL_W, POOL_D)
    g = f.sub(0.0, 0.0, z=7.5)
    bx, by, bw, bd = -120.0, -80.0, 720.0, 420.0
    # basin: floor, walls, water, submerged steps and bench
    g.box("basin_floor", "basin", bx, by, 0.0, 6.0, bw, bd)
    for sy in (-1.0, 1.0):
        g.box("basin_wall", "stone", bx, by + sy * (bd / 2.0 - 10.0), 6.0, 56.0, bw, 20.0)
    for ex in (-1.0, 1.0):
        g.box("basin_wall", "stone", bx + ex * (bw / 2.0 - 10.0), by, 6.0, 56.0, 20.0, bd - 40.0)
    g.box("pool_water", "water", -5.0, by, 40.0, 48.0, 470.0, bd - 40.0)
    for k in range(3):
        g.box("pool_step", "basin", bx - bw / 2.0 + 60.0 + k * 80.0, by, 6.0, 38.0 - k * 8.0, 80.0, bd - 40.0)
        g.box("step_nose", "white", bx - bw / 2.0 + 96.0 + k * 80.0, by, 38.0 - k * 8.0, 38.5 - k * 8.0,
              8.0, bd - 40.0)
    g.box("pool_bench", "basin", bx + 140.0, by + bd / 2.0 - 80.0, 6.0, 28.0, bw - 360.0, 90.0)
    # coping, wet edge and waterline
    for sy in (-1.0, 1.0):
        g.box("pool_coping", "white", bx, by + sy * (bd / 2.0 - 10.0), 56.0, 64.0, bw + 40.0, 40.0)
        g.box("wet_edge", "waterline", bx, by + sy * (bd / 2.0 - 25.0), 48.5, 50.0, bw - 40.0, 10.0)
    for ex in (-1.0, 1.0):
        g.box("pool_coping", "white", bx + ex * (bw / 2.0 - 10.0), by, 56.0, 64.0, 40.0, bd - 60.0)
    # underwater lights, a skimmer and the ladder
    for i in range(3):
        g.box("pool_light", "glow", -160.0 + i * 120.0, by - bd / 2.0 + 21.0, 28.0, 34.0, 16.0, 2.0)
    g.box("pool_skimmer", "metal", bx - bw / 2.0 + 5.0, by + bd / 2.0 - 18.0, 64.0, 68.0, 60.0, 26.0)
    pool_ladder(g, bx + bw / 2.0 - 25.0, by)
    # glass edge on the view (-x) side, above the coping
    g.box("edge_glass", "glass", bx - bw / 2.0 - 2.0, by, 64.0, 114.0, 3.0, bd - 20.0)
    for i in range(7):
        g.box("edge_post", "steel", bx - bw / 2.0 - 7.5, by - bd / 2.0 + 20.0 + (bd - 40.0) * i / 6.0, 64.0,
              114.0, 5.0, 5.0)
    g.box("edge_rail", "brass", bx - bw / 2.0 - 7.5, by, 114.0, 119.0, 6.0, bd - 20.0)
    # raised spa with jets
    sx, sy = -380.0, 360.0
    g.box("spa_floor", "basin", sx, sy, 0.0, 6.0, 300.0, 220.0)
    for dyy in (-1.0, 1.0):
        g.box("spa_wall", "stone", sx, sy + dyy * 100.0, 6.0, 100.0, 300.0, 20.0)
    for exx in (-1.0, 1.0):
        g.box("spa_wall", "stone", sx + exx * 140.0, sy, 6.0, 100.0, 20.0, 160.0)
    g.box("spa_water", "water", sx, sy, 86.0, 96.0, 264.0, 184.0)
    g.box("spa_bench", "basin", sx, sy - 50.0, 6.0, 62.0, 220.0, 60.0)
    for dy in (-50.0, 50.0):
        g.cyl("spa_jet", "jet", sx + 50.0, sy + dy, 92.0, 100.0, 4.0)
    for dyy in (-1.0, 1.0):
        g.box("spa_wet", "waterline", sx, sy + dyy * 89.0, 96.5, 98.5, 250.0, 2.0)
    for exx in (-1.0, 1.0):
        g.box("spa_wet", "waterline", sx + exx * 129.0, sy, 96.5, 98.5, 2.0, 150.0)
    for dyy in (-1.0, 1.0):
        g.box("spa_coping", "white", sx, sy + dyy * 105.0, 100.0, 108.0, 320.0, 30.0)
    for exx in (-1.0, 1.0):
        g.box("spa_coping", "white", sx + exx * 145.0, sy, 100.0, 108.0, 30.0, 150.0)
    # loungers facing the screen, with a side table and towels
    for i, y in enumerate((-180.0, 180.0)):
        lounger(g, 390.0, y, yaw=-90.0, mk="teal" if i else "cream")
    side_table(g, 390.0, 0.0)
    g.cyl("drink_glass", "glow", 390.0, 0.0, 52.0, 62.0, 3.0)
    g.cyl("drink_glass", "glow", 380.0, 10.0, 52.0, 60.0, 3.0)
    g.cyl("ice_bucket", "brass", -380.0, 465.0, 108.0, 130.0, 10.0)
    g.box("towel_stack", "white", 500.0, 0.0, 0.0, 22.0, 40.0, 60.0)
    projector(g, -420.0, -440.0)
    planter_topiary(g, 60.0, 440.0, 0)
    planter_topiary(g, -60.0, 440.0, 2)
    lantern_post(g, 150.0, 440.0, lit=True)
    # festoon strings: one from a back pole to the screen's -y corner, one from the lantern to its +y corner
    g.cyl("fest_base", "brass", -520.0, -440.0, 0.0, 10.0, 14.0)
    g.cyl("fest_pole", "black", -520.0, -440.0, 10.0, 360.0, 6.0)
    festoon(g, -520.0, -440.0, 360.0, 510.0, -220.0, 260.0)
    festoon(g, 150.0, 440.0, 464.0, 510.0, 220.0, 260.0, sag=45.0)
    screen_wall(g, 510.0, 0.0, 520.0, 260.0, name)
    g.light("pool_light_" + key, bx, by, 140.0, 700.0, 1000.0, (200, 230, 255))
    rail(g, -550.0, 550.0, -500.0, 500.0, gap=(-100.0, 100.0))
    bump("rooftop pool cinemas")


def build_float_cinema(f, name):
    """A float-in cinema: shallow basin with coping and entry steps, six tethered floating loungers in two
    rows facing a lit screen, a popcorn-and-drinks cart, topiary, a lantern, festoon strings and glass rails."""
    key = slug(name)
    f.box("deck", "paving", 0.0, 0.0, 0.0, 6.0, FLOAT_W, FLOAT_D)
    f.box("deck_inlay", "granite", 0.0, 0.0, 6.0, 7.5, FLOAT_W - 80.0, FLOAT_D - 80.0)
    deck_border(f, FLOAT_W, FLOAT_D)
    g = f.sub(0.0, 0.0, z=7.5)
    bx, by, bw, bd = -60.0, 0.0, 760.0, 560.0
    g.box("basin_floor", "basin", bx, by, 0.0, 6.0, bw, bd)
    for sy in (-1.0, 1.0):
        g.box("basin_wall", "stone", bx, by + sy * (bd / 2.0 - 10.0), 6.0, 36.0, bw, 20.0)
    for ex in (-1.0, 1.0):
        g.box("basin_wall", "stone", bx + ex * (bw / 2.0 - 10.0), by, 6.0, 36.0, 20.0, bd - 40.0)
    g.box("shallow_water", "water", 35.0, by, 18.0, 24.0, 530.0, bd - 40.0)
    for k in range(3):
        g.box("entry_step", "basin", bx - bw / 2.0 + 55.0 + k * 70.0, by, 6.0, 30.0 - k * 8.0, 70.0, bd - 40.0)
    for sy in (-1.0, 1.0):
        g.box("pool_coping", "white", bx, by + sy * (bd / 2.0 - 10.0), 36.0, 44.0, bw + 40.0, 40.0)
        g.box("wet_edge", "waterline", bx, by + sy * (bd / 2.0 - 25.0), 24.5, 26.0, bw - 40.0, 10.0)
    for ex in (-1.0, 1.0):
        g.box("pool_coping", "white", bx + ex * (bw / 2.0 - 10.0), by, 36.0, 44.0, 40.0, bd - 60.0)
    g.box("pool_light", "glow", bx, by - bd / 2.0 + 21.0, 26.0, 31.0, 300.0, 2.0)
    pool_ladder(g, bx + bw / 2.0 - 35.0, by)
    # six floating loungers, two rows of three, facing the screen (+x)
    for row, y in enumerate((-140.0, 140.0)):
        for col, x in enumerate((-140.0, 40.0, 210.0)):
            float_lounger(g, x, y, yaw=-90.0)
            if (row + col) % 2 == 0:
                g.box("float_towel", "cream", x + 20.0, y, 40.0, 44.0, 26.0, 14.0)
    g.box("float_tray", "white", 40.0, 0.0, 20.0, 26.0, 60.0, 40.0)
    g.cyl("tray_glass", "glow", 30.0, 0.0, 26.0, 34.0, 3.0)
    g.cyl("tray_glass", "glow", 50.0, 0.0, 26.0, 34.0, 3.0)
    # popcorn and drinks cart
    cx, cy = -450.0, 365.0
    g.box("cart_body", "white", cx, cy, 16.0, 88.0, 90.0, 140.0)
    g.box("cart_top", "table_top", cx, cy, 88.0, 96.0, 100.0, 150.0)
    g.box("cart_glow", "glow", cx + 46.0, cy, 20.0, 84.0, 2.0, 140.0)
    for dx in (-36.0, 36.0):
        for dy in (-64.0, 64.0):
            g.rod("cart_wheel", "black", cx + dx, cy + dy, 8.0, 4.0, 8.0, pitch=90.0)
    for i in range(4):
        g.box("cart_bottle", "bottle", cx, cy - 60.0 + i * 32.0, 96.0, 128.0, 8.0, 8.0)
    g.box("popcorn_box", "cream", cx, cy + 60.0, 96.0, 140.0, 22.0, 22.0)
    g.ell("popcorn", "glow", cx, cy + 60.0, 148.0, 14.0, 14.0, 8.0)
    planter_topiary(g, 420.0, -370.0, 1)
    lantern_post(g, 430.0, 370.0, lit=True)
    for sy2 in (-1.0, 1.0):
        g.cyl("fest_base", "brass", -530.0, sy2 * 430.0, 0.0, 10.0, 14.0)
        g.cyl("fest_pole", "black", -530.0, sy2 * 430.0, 10.0, 340.0, 6.0)
        festoon(g, -530.0, sy2 * 430.0, 340.0, 510.0, sy2 * 220.0, 240.0)
    screen_wall(g, 510.0, 0.0, 480.0, 240.0, name)
    g.light("float_water_" + key, bx, by, 80.0, 500.0, 800.0, (200, 230, 255))
    rail(g, -550.0, 550.0, -450.0, 450.0, gap=(-100.0, 100.0))
    bump("float-in cinemas")


def build_sky_lounge(f, name):
    """A sky lounge on a roof: pergola over a lit bar with stools and a bottle back-bar, a lounge set, a fire
    pit with armchairs, planters, a lantern, a lit invented-name sign and glass rails."""
    key = slug(name)
    f.box("deck", "paving", 0.0, 0.0, 0.0, 6.0, LOUNGE_W, LOUNGE_D)
    f.box("deck_inlay", "granite", 0.0, 0.0, 6.0, 7.5, LOUNGE_W - 80.0, LOUNGE_D - 80.0)
    deck_border(f, LOUNGE_W, LOUNGE_D)
    g = f.sub(0.0, 0.0, z=7.5)
    # pergola over the bar
    pw, pd, ph = 560.0, 640.0, 320.0
    px, py = -180.0, 0.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            g.box("perg_post", "black", px + sx * (pw / 2.0 - 15.0), py + sy * (pd / 2.0 - 15.0), 8.0, ph,
                  14.0, 14.0)
            g.box("perg_foot", "stone", px + sx * (pw / 2.0 - 15.0), py + sy * (pd / 2.0 - 15.0), 0.0, 8.0,
                  40.0, 40.0)
    g.box("perg_beam", "black", px, py + pd / 2.0 - 15.0, ph, ph + 16.0, pw, 12.0)
    g.box("perg_beam", "black", px, py - pd / 2.0 + 15.0, ph, ph + 16.0, pw, 12.0)
    n = max(3, int(pw / 90.0))
    for i in range(n):
        x = px - pw / 2.0 + pw * i / (n - 1)
        g.box("perg_slat", "black", x, py, ph + 16.0, ph + 22.0, 8.0, pd)
    bar_counter(g, px, 200.0, 0.0, 260.0)
    back_bar(g, px, -180.0, 0.0, 260.0)
    g.box("menu_board", "blade", px + 300.0, -260.0, 120.0, 200.0, 8.0, 80.0)
    g.box("menu_glow", "glow", px + 296.0, -260.0, 130.0, 190.0, 1.0, 64.0)
    for i in range(3):
        g.box("bar_tap", "brass", px - 40.0 + i * 40.0, 225.0, 116.0, 136.0, 8.0, 8.0)
    for i in range(4):
        g.cyl("bar_glass", "glow", -250.0 + i * 40.0, 210.0, 116.0, 126.0, 3.0)
    g.cyl("ice_bucket", "brass", -80.0, 210.0, 116.0, 136.0, 10.0)
    # lounge set and fire pit
    lounge_set(g, 250.0, 180.0, yaw=90.0)
    fire_pit(g, 250.0, -140.0)
    planter_topiary(g, 430.0, 285.0, 2)
    lantern_post(g, 430.0, 60.0, lit=True)
    name_sign(g, name, 60.0, 240.0)
    for sy2 in (-1.0, 1.0):
        g.cyl("string_pole", "black", -480.0, sy2 * 300.0, 0.0, 340.0, 5.0)
    festoon(g, -480.0, 300.0, 340.0, -480.0, -300.0, 340.0)
    g.light("lounge_light_" + key, px, 40.0, 280.0, 800.0, 1000.0)
    rail(g, -500.0, 500.0, -350.0, 350.0, gap=(-90.0, 90.0))
    bump("sky lounges")


# ------------------------------------------------------------------ roof finding (the city_rooftops.py way)
_IGN = []


def hidden_actors():
    """Actors the roof traces look through: every mesh they own is hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_class(label):
    """The Cinema Quarter building part behind a roof hit, or None. Only this district's own cinx_ actors count."""
    return label if label.startswith("cinx_") else None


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
    col, row = name.split("-")
    x0, x1 = OP.ALL_COLS[col]
    y0, y1 = OP.ALL_ROWS[row]
    return x0, x1, y0, y1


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


def agree(world, cls, z, x, y):
    zz, lb = trace_top(x, y, world)
    return zz is not None and abs(zz - z) <= FLAT_TOL and lb == cls


def expand_rect(world, cls, z, sx, sy):
    """Grow a roof rectangle from a seed while the traces agree; then check the interior is mostly flat roof."""
    x0 = x1 = sx
    y0 = y1 = sy
    for _ in range(ROOF_MAX_STEPS):
        nx = x1 + ROOF_GROW
        if agree(world, cls, z, nx, (y0 + y1) / 2.0):
            x1 = nx
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        nx = x0 - ROOF_GROW
        if agree(world, cls, z, nx, (y0 + y1) / 2.0):
            x0 = nx
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        ny = y1 + ROOF_GROW
        if agree(world, cls, z, (x0 + x1) / 2.0, ny):
            y1 = ny
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        ny = y0 - ROOF_GROW
        if agree(world, cls, z, (x0 + x1) / 2.0, ny):
            y0 = ny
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
    """Every flat free Cinema Quarter roof expanse at least 15 m above its block's street: (class, z, rect, block)."""
    roofs = []
    blocks = DP.theme_blocks(THEME)
    log(f"{len(blocks)} Cinema Quarter blocks: {', '.join(blocks)}")
    for block in blocks:
        x0, x1, y0, y1 = block_rect(block)
        street = street_level(clear.world, x0, x1, y0, y1)
        y = y0 + 1500.0 + ROOF_STEP / 2.0
        while y < y1 - 1500.0:
            x = x0 + 1500.0 + ROOF_STEP / 2.0
            while x < x1 - 1500.0:
                z, lb = trace_top(x, y, clear.world)
                cls = roof_class(lb) if z is not None else None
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
                            roofs.append((cls, z, rect, block))
                            log(f"roof on {block}: {cls} at z {z:.0f}, "
                                f"{rect[1] - rect[0]:.0f} x {rect[3] - rect[2]:.0f} cm")
                x += ROOF_STEP
            y += ROOF_STEP
    roofs.sort(key=lambda r: -(r[2][1] - r[2][0]) * (r[2][3] - r[2][2]))
    log(f"roof rectangles at least 15 m up: {len(roofs)}")
    return roofs


# ------------------------------------------------------------------ placement
def plant_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, screen wall, kiosk, pergola post or hatch within PLANT_KEEP (low parapets and edge
    rails are allowed closer). Own claims are skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z + 1.0, z + h), max(z + 1.0, z + h))
    for i in clear._hits(q, PLANT_KEEP):
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if any(k in lb for k in ALLOW_NEAR):
            continue
        return lb
    return None


def roof_holds(world, cls, z, cx, cy, w, d):
    """The module footprint stands wholly on one flat roof: rim (inset 60) and centre all agree."""
    for ix in (-1.0, 0.0, 1.0):
        for iy in (-1.0, 0.0, 1.0):
            if not agree(world, cls, z, cx + ix * (w / 2.0 - 60.0), cy + iy * (d / 2.0 - 60.0)):
                return False
    return True


def try_place(clear, b, roof, w, d, h, builder, name, min_roof):
    """First-fit a module inside the roof rect: flat-roof check, clearance, 4 m plant rule, then build and claim."""
    cls, z, rect, block = roof
    x0, x1, y0, y1 = rect
    if x1 - x0 < max(w + 2.0 * INSET, min_roof) or y1 - y0 < max(d + 2.0 * INSET, min_roof):
        log(f"skip '{name}': roof on {block} is {x1 - x0:.0f} x {y1 - y0:.0f} cm, too small")
        SKIPPED.append(name)
        return False
    tried = 0
    reasons = {}
    cy = y0 + d / 2.0 + INSET
    while cy <= y1 - d / 2.0 - INSET + 1.0:
        cx = x0 + w / 2.0 + INSET
        while cx <= x1 - w / 2.0 - INSET + 1.0:
            tried += 1
            if roof_holds(clear.world, cls, z, cx, cy, w, d):
                bx0, bx1 = cx - w / 2.0, cx + w / 2.0
                by0, by1 = cy - d / 2.0, cy + d / 2.0
                why = clear.blocked_by(bx0, bx1, by0, by1, z + 1.0, z + h, margin=50.0)
                if why is None:
                    blocker = plant_blocked(clear, bx0, bx1, by0, by1, z, h)
                    if blocker is None:
                        if clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + h, margin=50.0,
                                          what=f"{name} on {block}"):
                            f = Frame(b, cx, cy, z)
                            builder(f, name)
                            clear.claim(bx0, bx1, by0, by1, z + 1.0, z + h)
                            log(f"place '{name}' on the {block} roof at ({cx:.0f},{cy:.0f},{z:.0f})")
                            bump("places")
                            return True
                    else:
                        why = f"roof plant within 4 m ({blocker})"
                reasons[why] = reasons.get(why, 0) + 1
            else:
                reasons["roof not flat under the footprint"] = reasons.get("roof not flat under the footprint", 0) + 1
            cx += 200.0
        cy += 200.0
    detail = "; ".join(f"{k} ({v})" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:3])
    log(f"skip '{name}': no room on the {block} roof ({tried} spots tried: {detail or 'no spot'})")
    SKIPPED.append(name)
    return False


def place_all(clear, b, roofs):
    jobs = [
        ("rooftop pool cinema", POOL_NAMES, POOL_W, POOL_D, POOL_H, build_pool_screen, POOL_MIN_ROOF),
        ("float-in cinema", FLOAT_NAMES, FLOAT_W, FLOAT_D, FLOAT_H, build_float_cinema, ROOF_MIN_ROOF),
        ("sky lounge", LOUNGE_NAMES, LOUNGE_W, LOUNGE_D, LOUNGE_H, build_sky_lounge, ROOF_MIN_ROOF),
    ]
    for kind, names, w, d, h, builder, min_roof in jobs:
        made = 0
        used = set()
        for name in names:
            placed = False
            for i, roof in enumerate(roofs):
                if i in used:
                    continue
                if try_place(clear, b, roof, w, d, h, builder, name, min_roof):
                    used.add(i)
                    made += 1
                    placed = True
                    break
            if not placed:
                break
        log(f"{kind}: {made} placed")
        if not made:
            SKIPPED.append(f"{kind} (no qualifying roof)")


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
        log("no flat free Cinema Quarter roof at least 15 m up (job 197 may not be run yet): nothing built")
        log("no slides or lazy rivers built: no Rides JSONs and no WurkRide actors needed")
        return
    b = Batch()
    place_all(clear, b, roofs)
    b.flush()
    log("no slides or lazy rivers built: no Rides JSONs and no WurkRide actors needed")
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped: {SKIPPED}")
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
