"""out_north: Uptown, the north district past the north edge of the grid (job 35 of the office swarm).

SWARM.md job 35, word for word:
"Uptown: lux towers, lounges, cigar and jazz, fine pubs (north district)"

Ryan (Dec 11): "Get all those agents working on shit in the city. I want to blast the fuck out of it to make it grow.
Don't tear anything down. Just add new shit where needed. Outskirts of the city to expand the city."

SWARM.md, "The city direction" (Dec 12): "Uptown: the classy end of nightlife, an older and richer crowd. Lounges,
cigar and jazz, fine pubs, luxury residential towers above. The north district (35)."

What it builds (label prefix onorx_, folder City/Outskirts/North; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("uptown") (A-N3 .. D-N5, twelve blocks). Each block gets one use
from district_plan.THEMES["uptown"]: lux_tower 35 percent, lounge_row 25, fine_pub 15, park 15, parking 10, whole
blocks, and every use gets at least one block.
  lux_tower   a two-storey stone podium with a glass street level (lounges behind it), a lit front canopy, and a slim
              18-26 storey glass tower above: white stone floor bands, corner terraces with glass rails, a lit crown,
              roof plant and trees on the podium roof.
  lounge_row  a low row of six units along the street front: warm lit or dark glass shopfronts, dark awnings, hanging
              lit signs, a glass upper floor, a roof with trees.
  fine_pub    a two-storey cigar room, jazz club, pub or wine room (one of four looks, chosen per block).
  park        a lawn with two crossing paths, a pond, trees, benches and lamps.
  parking     a four to six deck garage with cars on every deck.
Every unit, room and pub gets an invented name, written in the log (the signs are plain lit panels for now). Look:
whites, greys, glass, metal, dark grey and black. Warm light only in windows and signs. No browns.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with onorx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every spot is checked with city_clear.Clearance before anything is placed (footprint, plinth and full height).
  A lot is skipped, and logged, when it has no ground, when the ground under it varies by more than OP.SLOPE_BUILD,
  or when something is in the way. A placed lot is claimed, so the same run never overlaps itself.
- Every building sits on a stone plinth that runs from the lowest ground under its footprint (plus a rim) up to a
  base above the highest, so nothing floats or sinks.
- Each building's footprint and plinth stay EDGE_KEEP in from the block line. Its canopies, awnings and signs may
  reach a few metres further out, but never past the block line, so the street, its sidewalks and job 34's lamps stay
  clear. Only the block's own lot is built on.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped, not built.

Run in the live editor (PC session only, after job 34 out_roads):
    py "Scripts/out_north.py"
Log: out_north.txt next to this script.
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

P = "onorx_"
FOLDER = "City/Outskirts/North"
THEME = "uptown"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

RIM = 150.0            # the plinth runs this far past the footprint on every side (cm)
Z_STEP = 20.0          # the base sits this far above the highest ground under the plinth (cm)
PLINTH_BELOW = 100.0   # the plinth goes this far under the lowest ground, so nothing floats (cm)
CLAIM_MARGIN = 600.0   # a claimed box reaches this far past the footprint, for awnings and canopies (cm)
DECK = 330.0           # car park storey height (cm)

# Existing materials only, first choice first. A key with no loadable path stops the run (RULES item 8).
MATS = {
    "white_stone": ["/Game/Bay/MI_Bay_StoneWhite", "/Game/Bay/MI_Bay_ConcreteWhite"],
    "panel_white": ["/Game/Bay/ReskinDetail/MI_Reskx_PanelWhite", "/Game/Bay/MI_Bay_StoneWhite"],
    "panel_grey": ["/Game/Bay/ReskinDetail/MI_Reskx_PanelGrey", "/Game/Bay/MI_Bay_GridGray"],
    "concrete": ["/Game/Bay/MI_Bay_Concrete", "/Game/City/Grid/MI_Grid_BaseCourse"],
    "stone": ["/Game/Bay/MI_Bay_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_dark": ["/Game/City/RealBuildings/M_RB_DarkStone", "/Game/City/Plazas/M_PLZ_StoneDark"],
    "glass_dark": ["/Game/Bay/MI_Bay_DarkGlass", "/Game/City/Enterable/M_Enterable_Glass"],
    "glass_silver": ["/Game/Bay/MI_Bay_GlassSilver", "/Game/Bay/MI_Bay_GlassGray"],
    "lit_window": ["/Game/City/Shops/M_SHOP_WarmGlass", "/Game/City/Storefronts/M_SF_Glass"],
    "black": ["/Game/City/Shops/M_SHOP_Black", "/Game/City/Furniture/M_Furn_Black"],
    "dark_metal": ["/Game/City/Furniture/M_Furn_DarkMetal", "/Game/City/Shops/M_SHOP_DarkMetal"],
    "steel": ["/Game/City/Furniture/M_Furn_Metal", "/Game/City/Plazas/M_PLZ_Steel"],
    "awning_dark": ["/Game/City/Shops/M_SHOP_AwningDark", "/Game/City/Signage/M_SGN_AwningDark"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/Shops/M_SHOP_Glow"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/Shops/M_SHOP_Glow"],
    "lawn": ["/Game/Bay/MI_Bay_Lawn", "/Game/Bay/ParkDetail/MI_ParkX_Grass"],
    "pavers": ["/Game/City/Grid/MI_Grid_Pavers", "/Game/Bay/MI_Bay_PaveLight"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane", "/Game/City/Plazas/M_PLZ_LeafA"],
    "car_white": ["/Game/Bay/CarsDetail/M_CarsDetail_Paint_w", "/Game/Bay/M_Bay_car_w"],
    "car_black": ["/Game/Bay/CarsDetail/M_CarsDetail_Paint_k", "/Game/Bay/M_Bay_car_k"],
    "car_glass": ["/Game/Bay/CarsDetail/M_Bay_CarGlass"],
    "tyre": ["/Game/Bay/CarsDetail/M_CarsDetail_Tyre"],
    "roof_grey": ["/Game/City/Rooftops/M_Roof_Grey", "/Game/City/Rooftops/M_Roof_Concrete"],
}

# Invented names only (never a real business). Units and rooms take them in order, per run.
NAMES = {
    "unit": ["Marlowe Room", "Hollis & Wren", "Ember Hall", "Tilden House", "The Quiet Parlour", "Sable Lane",
             "Ashcombe Bar", "Corvane", "The Long Table", "Northgate Cocktail Room", "Ormsby Dining", "Fenwick Lounge"],
    "cigar": ["Halden Cigar Room", "The Varne Smoking Room", "Calloway & Son Cigar Lounge"],
    "jazz": ["Silverquay Jazz House", "The Dim Ember", "Cobalt Keys"],
    "pub": ["Harrow & Finch", "The Gilt Tankard", "Brindley Public House"],
    "wine": ["Vellum Wine Rooms", "Calder & Rowe", "The Ivory Cellar"],
}
PUB_LOOKS = {   # body, glass, sign and awning materials for the four fine-pub looks
    "cigar": {"body": "stone_dark", "glass": "glass_dark", "sign": "glow_warm", "awning": "awning_dark",
              "upper": "glass_silver"},
    "jazz": {"body": "black", "glass": "lit_window", "sign": "glow_white", "awning": "black", "upper": "glass_dark"},
    "pub": {"body": "panel_white", "glass": "lit_window", "sign": "glow_warm", "awning": "awning_dark",
            "upper": "glass_silver"},
    "wine": {"body": "stone_dark", "glass": "lit_window", "sign": "glow_warm", "awning": "dark_metal",
             "upper": "glass_silver"},
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}          # key -> loaded material, filled by load_materials()
POOL = {}       # kind -> names still to hand out this run
POOL_ROUND = {}  # kind -> how many times the list has been used up (a second round gets " II", " III")
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
                if i:
                    log(f"material {key}: first choice missing, using {path}")
                break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")


def take_name(kind):
    """The next invented name of this kind. Once a list runs out it starts again with a numeral, so no name repeats."""
    if not POOL.get(kind):
        POOL_ROUND[kind] = POOL_ROUND.get(kind, 0) + 1
        POOL[kind] = list(NAMES[kind])
        random.Random(OP.seed(kind + "-names")).shuffle(POOL[kind])
    name = POOL[kind].pop()
    rnd = POOL_ROUND[kind]
    return name if rnd == 1 else f"{name} {'I' * rnd}"


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, mesh, mat, transforms):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent), as tower_city_bay does."""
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
    comp.set_editor_property("cast_shadow", True)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    for m_ in comp.get_materials():                                   # Map Check: flag ISM use on the base material
        if m_ is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                m_.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (label, mesh, material key); each queue becomes one ISM actor at the end."""

    def __init__(self):
        self.q = {}

    def _put(self, label, mesh, mk, t):
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0):
        if min(sx, sy, sz) < 1.0:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z0, z1, r):
        h = z1 - z0
        if r < 1.0 or h < 1.0:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 1.0:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        self.q = {}


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: +x and +y in the plan, z up from oz (the base of the building)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0):
        x, y = rel(self.ox, self.oy, self.yaw, lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = rel(self.ox, self.oy, self.yaw, lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, label, mk, lx, ly, lz, rx, ry, rz):
        x, y = rel(self.ox, self.oy, self.yaw, lx, ly)
        self.b.ell(label, mk, x, y, self.oz + lz, rx, ry, rz, self.yaw)

    def sub(self, lx, ly, yaw, z=0.0):
        """A frame at a local spot, turned yaw degrees more (for cars and benches)."""
        x, y = rel(self.ox, self.oy, self.yaw, lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def plinth(f, s):
    """The stone plinth under the lot: from the lowest ground (less PLINTH_BELOW) up to the base."""
    f.box("plinth", "stone", 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], 0.0, s["w"] + 2 * RIM, s["d"] + 2 * RIM)


# ------------------------------------------------------------------ small parts (all in a Frame)
def tree(f, rng, lx, ly, z0, h):
    f.cyl("tree_trunk", "dark_metal", lx, ly, z0, z0 + h * 0.6, 16.0 + h / 120.0)
    for i in range(3):
        f.ell("tree_crown", "leaf", lx + rng.uniform(-90.0, 90.0), ly + rng.uniform(-90.0, 90.0),
              z0 + h * (0.55 + 0.14 * i), rng.uniform(120.0, 170.0), rng.uniform(120.0, 170.0),
              rng.uniform(100.0, 140.0))


def lamp(f, lx, ly, h=430.0):
    f.cyl("lamp_pole", "dark_metal", lx, ly, 0.0, h, 9.0)
    f.ell("lamp_head", "glow_white", lx, ly, h + 20.0, 26.0, 26.0, 26.0)


def bench(f, lx, ly, yaw):
    bf = f.sub(lx, ly, yaw)
    bf.box("bench_seat", "concrete", 0.0, 0.0, 40.0, 60.0, 1600.0, 440.0)
    bf.box("bench_back", "black", 0.0, 200.0, 60.0, 460.0, 1600.0, 60.0)
    for dx in (-650.0, 650.0):
        bf.box("bench_leg", "black", dx, 0.0, 0.0, 40.0, 60.0, 440.0)


def car(f, lx, ly, yaw, paint):
    cf = f.sub(lx, ly, yaw)
    cf.box("car_body", paint, 0.0, 0.0, 30.0, 100.0, 440.0, 180.0)
    cf.box("car_cabin", "car_glass", -30.0, 0.0, 100.0, 140.0, 240.0, 160.0)
    for dx in (-150.0, 150.0):
        for dy in (-90.0, 90.0):
            cf.box("car_wheel", "tyre", dx, dy, 0.0, 70.0, 70.0, 40.0)


# ------------------------------------------------------------------ lots
def lot_candidates(block, w, d):
    """Centre spots for a w x d footprint (plus its plinth rim) inside the block's inner square, centre first."""
    x0, x1, y0, y1 = OP.block(block)
    ix0, ix1 = x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP
    iy0, iy1 = y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP
    cx, cy = (ix0 + ix1) / 2.0, (iy0 + iy1) / 2.0
    mx = (ix1 - ix0 - (w + 2 * RIM)) / 2.0
    my = (iy1 - iy0 - (d + 2 * RIM)) / 2.0
    if mx < 0 or my < 0:
        return []
    offs = [(0.0, 0.0), (mx, my), (-mx, my), (mx, -my), (-mx, -my), (0.0, my), (0.0, -my), (mx, 0.0), (-mx, 0.0)]
    return [(cx + dx, cy + dy) for dx, dy in offs]


def sample_ground(clear, cx, cy, w, d):
    """(lowest, highest) ground over a 5 x 5 grid across w x d, or None if any sample has no ground."""
    zs = []
    for i in range(5):
        for j in range(5):
            z = clear.ground(cx + (i / 4.0 - 0.5) * w, cy + (j / 4.0 - 0.5) * d)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, block, w, d, h, use):
    """The first clear, flat-enough spot for a w x d building up to h tall, or None (logged with the reasons)."""
    reasons = {}
    for cx, cy in lot_candidates(block, w, d):
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM)
        if gs is None:
            why = "no ground"
        elif gs[1] - gs[0] > OP.SLOPE_BUILD:
            why = f"ground varies more than {OP.SLOPE_BUILD:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            why = clear.blocked_by(cx - w / 2.0 - RIM, cx + w / 2.0 + RIM, cy - d / 2.0 - RIM, cy + d / 2.0 + RIM,
                                   mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot in the block"
    log(f"skip {use} on {block}: {detail}")
    SKIPPED.append(f"{use} {block}")
    return None


def claim_site(clear, s):
    m = CLAIM_MARGIN
    clear.claim(s["cx"] - s["w"] / 2.0 - m, s["cx"] + s["w"] / 2.0 + m,
                s["cy"] - s["d"] / 2.0 - m, s["cy"] + s["d"] / 2.0 + m,
                s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


# ------------------------------------------------------------------ builders: each returns its site, or None
def build_lux_tower(clear, batch, block, rng):
    floors = rng.randint(18, 26)
    fh = 340.0
    pw, pd, ph = 5000.0, 4000.0, 1100.0        # podium: two storeys of lounges under the tower
    tw, td = 2800.0, 3000.0                    # slim tower, set toward the back of the podium
    tx, ty = 0.0, 350.0
    top = ph + floors * fh
    h = top + 900.0                            # to the top of the crown and roof plant
    s = find_lot(clear, block, pw, pd, h, "lux tower")
    if s is None:
        return None
    f = Frame(batch, s["cx"], s["cy"], s["base"])
    plinth(f, s)
    # podium: stone above, a glass skin at street level (the lounges are behind it), a lit band over it
    f.box("lux_podium", "white_stone", 0.0, 0.0, 0.0, ph, pw, pd)
    f.box("lux_lounge_glass", "glass_dark", 0.0, 0.0, 60.0, 530.0, pw + 20.0, pd + 20.0)
    f.box("lux_lounge_lit", "lit_window", 0.0, 0.0, 530.0, 560.0, pw + 40.0, pd + 40.0)
    f.box("lux_lobby_lit", "lit_window", 0.0, -pd / 2.0 - 14.0, 80.0, 400.0, 2400.0, 8.0)
    f.box("lux_canopy", "awning_dark", 0.0, -pd / 2.0 - 20.0 - 300.0, 400.0, 430.0, 1600.0, 600.0)
    # tower: glass with a white stone band every floor
    f.box("lux_tower", "glass_silver", tx, ty, ph, top, tw, td)
    for k in range(1, floors):
        z = ph + k * fh
        f.box("lux_band", "white_stone", tx, ty, z - 30.0, z + 30.0, tw + 40.0, td + 40.0)
    # corner terraces every sixth floor, cantilevered out to the south-east, with glass rails
    ex, ey = tx + tw / 2.0 + 300.0, ty - td / 2.0 + 300.0
    for k in range(6, floors, 6):
        z = ph + k * fh
        f.box("lux_terrace", "concrete", ex, ey, z - 40.0, z, 900.0, 900.0)
        f.box("lux_rail", "glass_dark", ex + 450.0, ey, z, z + 100.0, 20.0, 900.0)
        f.box("lux_rail", "glass_dark", ex, ey - 450.0, z, z + 100.0, 900.0, 20.0)
    # crown: a set-back glass floor with a lit ring, and roof plant
    f.box("lux_crown", "glass_dark", tx, ty, top, top + fh, tw - 300.0, td - 300.0)
    f.box("lux_crown_lit", "glow_warm", tx, ty, top + fh, top + fh + 50.0, tw - 240.0, td - 240.0)
    f.box("lux_plant", "steel", tx - 400.0, ty - 300.0, top + fh + 50.0, top + fh + 350.0, 900.0, 700.0)
    # trees on the podium roof, clear of the terraces
    for lx, ly in ((-1900.0, -1200.0), (-1900.0, 1200.0), (1900.0, 1300.0), (-1900.0, 0.0)):
        tree(f, rng, lx, ly, ph, 900.0 + rng.uniform(0.0, 250.0))
    log(f"lux tower on {block}: {floors} floors, ground {s['mn']:.0f}..{s['mx']:.0f}, base {s['base']:.0f}")
    return s


def build_lounge_row(clear, batch, block, rng):
    L, D = 5400.0, 2600.0
    h1, h2 = 450.0, 380.0
    H = h1 + h2
    s = find_lot(clear, block, L, D, H + 900.0, "lounge row")
    if s is None:
        return None
    f = Frame(batch, s["cx"], s["cy"], s["base"])
    plinth(f, s)
    f.box("lr_body", "panel_white", 0.0, 0.0, 0.0, H, L, D)
    f.box("lr_roof", "roof_grey", 0.0, 0.0, H, H + 60.0, L + 60.0, D + 60.0)
    n = 6
    u = (L - 200.0) / n
    units = []
    for i in range(n + 1):                    # piers between the units
        px = -L / 2.0 + 100.0 + u * i
        f.box("lr_pier", "panel_grey", px, -D / 2.0 - 20.0, 0.0, h1, 90.0, 40.0)
    for i in range(n):
        cx = -L / 2.0 + 100.0 + u * (i + 0.5)
        glass = "lit_window" if rng.random() < 0.6 else "glass_dark"
        f.box("lr_shopfront", glass, cx, -D / 2.0 - 10.0, 40.0, h1 - 50.0, u - 160.0, 20.0)
        f.box("lr_awning", "awning_dark", cx, -D / 2.0 - 250.0, 370.0, 400.0, u - 120.0, 460.0)
        f.box("lr_sign", "glow_warm", cx, -D / 2.0 - 486.0, 335.0, 362.0, u * 0.5, 16.0)
        units.append(take_name("unit"))
    f.box("lr_spandrel", "panel_white", 0.0, -D / 2.0 - 10.0, h1, h1 + 60.0, L - 300.0, 20.0)
    f.box("lr_upper_glass", "glass_silver", 0.0, -D / 2.0 - 10.0, h1 + 60.0, H - 60.0, L - 300.0, 20.0)
    for lx in (-1800.0, 0.0, 1800.0):
        tree(f, rng, lx, 0.0, H + 60.0, 600.0)
    log(f"lounge row on {block}: units {', '.join(units)}")
    return s


def build_fine_pub(clear, batch, block, rng):
    W, D = 3000.0, 2600.0
    h1, h2 = 420.0, 380.0
    H = h1 + h2
    kind = rng.choice(sorted(PUB_LOOKS))
    look = PUB_LOOKS[kind]
    s = find_lot(clear, block, W, D, H + 600.0, f"fine pub ({kind})")
    if s is None:
        return None
    f = Frame(batch, s["cx"], s["cy"], s["base"])
    plinth(f, s)
    f.box("pub_body", look["body"], 0.0, 0.0, 0.0, H, W, D)
    f.box("pub_roof", "black", 0.0, 0.0, H, H + 60.0, W + 60.0, D + 60.0)
    f.box("pub_glass", look["glass"], 0.0, -D / 2.0 - 10.0, 40.0, h1 - 40.0, W - 500.0, 20.0)
    f.box("pub_awning", look["awning"], 0.0, -D / 2.0 - 270.0, 380.0, 410.0, W - 300.0, 520.0)
    f.box("pub_sign", look["sign"], 0.0, -D / 2.0 - 530.0 - 8.0, 345.0, 378.0, W * 0.5, 16.0)
    for lx in (-800.0, 800.0):
        f.box("pub_upper", look["upper"], lx, -D / 2.0 - 10.0, h1 + 80.0, H - 80.0, 700.0, 20.0)
    name = take_name(kind)
    log(f"fine pub ({kind}) on {block}: {name}")
    return s


def build_park(clear, batch, block, rng):
    w = d = 5400.0
    s = find_lot(clear, block, w, d, 600.0, "park")
    if s is None:
        return None
    f = Frame(batch, s["cx"], s["cy"], s["base"])
    plinth(f, s)
    f.box("pk_lawn", "lawn", 0.0, 0.0, 0.0, 6.0, 5200.0, 5200.0)
    f.box("pk_path_v", "pavers", 0.0, 0.0, 6.0, 10.0, 240.0, 5200.0)
    f.box("pk_path_h", "pavers", 0.0, 0.0, 6.0, 12.0, 5200.0, 240.0)
    pond = (1300.0, -1000.0)
    f.cyl("pk_pond_plate", "stone", pond[0], pond[1], 6.0, 9.0, 880.0)     # a stone coping, 3 cm proud of the lawn
    f.cyl("pk_pond", "water", pond[0], pond[1], 9.0, 12.0, 800.0)          # the water, inside the coping
    benches = [(-1500.0, 800.0, 0.0), (-1500.0, -800.0, 0.0), (1500.0, 1600.0, 90.0), (-700.0, -1700.0, 90.0)]
    for bx, by, yaw in benches:
        bench(f, bx, by, yaw)
    lamps = [(-2350.0, -2350.0), (2350.0, 2350.0), (-2350.0, 2350.0), (2350.0, -2350.0)]
    for lx, ly in lamps:
        lamp(f, lx, ly)
    placed = []
    tries = 0
    while len(placed) < 16 and tries < 400:
        tries += 1
        tx, ty = rng.uniform(-2450.0, 2450.0), rng.uniform(-2450.0, 2450.0)
        if abs(tx) < 220.0 or abs(ty) < 220.0:
            continue
        if math.hypot(tx - pond[0], ty - pond[1]) < 1000.0:
            continue
        if any(math.hypot(tx - bx, ty - by) < 300.0 for bx, by, _ in benches):
            continue
        if any(math.hypot(tx - lx, ty - ly) < 250.0 for lx, ly in lamps):
            continue
        if any(math.hypot(tx - px, ty - py) < 380.0 for px, py in placed):
            continue
        placed.append((tx, ty))
        tree(f, rng, tx, ty, 0.0, rng.uniform(900.0, 1300.0))
    log(f"park on {block}: {len(placed)} trees, {len(benches)} benches, a pond, {len(lamps)} lamps")
    return s


def build_garage(clear, batch, block, rng):
    w, d = 4000.0, 3200.0
    decks = rng.randint(4, 6)
    h = decks * DECK + 400.0
    s = find_lot(clear, block, w, d, h, "garage")
    if s is None:
        return None
    f = Frame(batch, s["cx"], s["cy"], s["base"])
    plinth(f, s)
    for k in range(decks + 1):
        f.box("gar_slab", "concrete", 0.0, 0.0, k * DECK, k * DECK + 40.0, w, d)
        for ly in (-d / 2.0 + 20.0, d / 2.0 - 20.0):   # front and back screens, one per storey
            f.box("gar_screen", "panel_grey", 0.0, ly, k * DECK + 40.0, k * DECK + 150.0, w, 40.0)
    for k in range(decks):
        for lx in (-1800.0, -600.0, 600.0, 1800.0):
            for ly in (-1200.0, 0.0, 1200.0):
                f.box("gar_column", "panel_grey", lx, ly, k * DECK + 40.0, (k + 1) * DECK, 60.0, 60.0)
    for k in range(decks):
        df = Frame(batch, s["cx"], s["cy"], s["base"] + k * DECK + 40.0)
        for ly in (-700.0, 700.0):
            for lx in (-975.0, -325.0, 325.0, 975.0):
                car(df, lx, ly, 90.0, "car_white" if rng.random() < 0.5 else "car_black")
    log(f"garage on {block}: {decks} decks, {decks * 8} cars")
    return s


BUILDERS = {
    "lux_tower": build_lux_tower,
    "lounge_row": build_lounge_row,
    "fine_pub": build_fine_pub,
    "park": build_park,
    "parking": build_garage,
}


# ------------------------------------------------------------------ uses per block
def assign_uses(blocks):
    """Whole blocks per use from THEMES (largest remainders, each use at least one block), shuffled by a fixed seed."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    if not exact or n == 0:
        raise RuntimeError(f"THEMES[{THEME!r}] or the block list is empty")
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    by_rem = sorted(exact, key=lambda k: exact[k] - math.floor(exact[k]), reverse=True)
    rest = n - sum(counts.values())
    while rest > 0:
        for k in by_rem:
            if rest > 0:
                counts[k] += 1
                rest -= 1
    while rest < 0:
        moved = False
        for k in reversed(by_rem):
            if rest < 0 and counts[k] > 1:
                counts[k] -= 1
                rest += 1
                moved = True
        if not moved:
            break
    if rest != 0:
        raise RuntimeError(f"cannot fit THEMES[{THEME!r}] to {n} blocks")
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    order = sorted(blocks, key=OP.seed)
    return dict(zip(order, uses))


# ------------------------------------------------------------------ run
def run():
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    load_materials()
    blocks = DP.theme_blocks(THEME)
    uses = assign_uses(blocks)
    log("uses: " + ", ".join(f"{b}={uses[b]}" for b in blocks))
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in blocks:
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        try:
            site = BUILDERS[use](clear, local, block, rng)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if site is None:
            continue
        batch.merge(local)
        claim_site(clear, site)
        COUNT[use] = COUNT.get(use, 0) + 1
    batch.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing")
        + f" (total {sum(COUNT.values())}); skipped: " + (", ".join(SKIPPED) or "none"))


def write_log():
    with open(os.path.join(HERE, "out_north.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
write_log()
