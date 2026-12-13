"""r3_lakeside: Lakeside, ring 3 north (job 191 of the office swarm).

SWARM.md job table, row 191, word for word:
"| 191 | `r3_lakeside` | Lakeside: a big lake with a lit promenade, lakeside restaurants on decks, a boathouse
club, glass lake lofts | `lakx_` | `City/Ring3/Lakeside` | 190 (PC order) | open |"

SWARM.md, "Ring 3: new districts (190-198, Dec 13)", word for word (the parts that bind this job):
"Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)` finds nothing, or only water, skip
that spot and log it (a district with nothing to stand on logs that and ends cleanly). Every other rule of 112-118
holds: follow the ground, plinths from the lowest ground, `SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`,
additions only, no people, no real brands, invented names, no browns on facades."
"191-198 districts: build on `district_plan.theme_blocks("<theme>")` with the uses in
`district_plan.THEMES["<theme>"]`, the way `r2_oldtown.py` builds Old Town (read it first; same quality bar). Each must
read as its own place:"
"- **191 Lakeside (`lakeside`):** one big lake across the `lake` blocks (dark water, stone edge, a lit promenade with
benches and lamps), restaurants on stone and glass decks over the water, a boathouse club, glass lofts."

What it builds (label prefix lakx_, folder City/Ring3/Lakeside; engine shapes and existing materials only, no new
assets). The blocks are district_plan.theme_blocks("lakeside"): A-D x N8-N9, eight 90 m blocks, north-west of the
city. Each block gets one use from district_plan.THEMES["lakeside"] (whole blocks by share, every use at least one,
placed with outskirts_plan.seed), then the lakes are pulled together so at least two share a street, and the
restaurant and boathouse are pulled next to a lake:
  lake:        a big oval lake in a stone basin: rim wall on the ground, a broad stone coping, a dark bed and still
               dark water, a small planted island, a stone overlook out over the water with a glass rail, and a lit
               promenade round it (pavers, lamps, benches, trees, planter beds).
  lakeside_restaurant: a two-storey stone-and-glass restaurant whose dining room looks over a reflecting pool and a
               stone terrace deck built over the water on piles, with tables and umbrellas, a glass rail and steps
               down to the promenade.
  boathouse_club: a boathouse with a boat hall open to the water, a slipway, two moored launches, a dock with
               bollards and lamps, and a glass club lounge above with a balcony over the harbour.
  lake_lofts:  a glass loft tower: lit curtain wall in pale mullions, balcony slabs with glass rails, a lit double
               height lobby with a canopy and a name, a roof terrace with planting.
  park:        a lakeside pocket park: a pond with a jet, cross walks, lawns, specimen trees, flower beds, benches
               and lamps.
  parking:     a 4-5 deck garage hidden in the block, cars on every deck.
Every block except the park (which fills its block with its own walks and lawns) also gets its 15 m promenade band
to the block line (pavers, lamps, trees, benches) so the district walks as one waterfront.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with lakx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed (footprint, plinth rim and full
  height) and claimed after. Paving checks each tile. A spot with no ground (ring 3 is not checked), with water, or
  steeper than OP.SLOPE_BUILD is skipped and logged.
- Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the highest,
  so nothing floats or sinks; every small part stands on the traced ground or on the block's own deck/plinth.
- Buildings stay EDGE_KEEP inside the block line; promenade paving runs to PAVE_KEEP inside it.
- A block whose builder fails is logged with its traceback and its partial pieces are dropped.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).

Run in the live editor (PC session only, after job 190 ring3_roads):
    py "Scripts/r3_lakeside.py"
Log: r3_lakeside.txt next to this script.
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

P = "lakx_"
FOLDER = "City/Ring3/Lakeside"
THEME = "lakeside"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PLZ = "/Game/City/Plazas/"
PD = "/Game/Bay/ParkDetail/"
# Existing materials only. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone"],
    "marble": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black_marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "mullion_light": ["/Game/City/RealBuildings/M_RB_LightMetal"],
    "glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_upper"],
    "window_dim": [SF + "MI_SF_DimCurtain"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass"],
    "shop_glass": [SF + "MI_SF_Glass"],
    "int_rest": [SF + "MI_SF_Panel_restaurant"],
    "int_cream": [SF + "MI_SF_IntCream"],
    "interior_floor": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "wire": [LX + "M_Lifex_Wire"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_Black"],
    "roof_metal": ["/Game/City/Rooftops/M_Roof_Metal"],
    "roof_glass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "pavers": [LX + "M_Lifex_PaverField"],
    "pavers_light": [PD + "MI_ParkX_Pave"],
    "lawn": [PD + "MI_ParkX_Grass"],
    "leaf": [PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "MI_Lifex_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "bench_wood": [LX + "M_Lifex_BenchWood"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "chair": [LX + "M_Lifex_Black"],
    "umbrella": [LX + "M_Lifex_UmbCream"],
    "water": [PLZ + "M_PLZ_Water"],
    "water_bed": [PLZ + "M_PLZ_StoneDark"],
    "jet": [PLZ + "M_PLZ_Jet"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_notte": [TR + "M_Traf_Paint_notte"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
    "boat_white": ["/Game/Bay/M_Bay_BoatWhite"],
    "boat_glass": ["/Game/Bay/M_Bay_BoatGlass"],
}

# Invented names only (never a real business), one pool per kind.
NAMES = {
    "restaurant": ["The Stillwater", "Lakehouse Nine", "The Copper Heron", "Ondine Terrace", "The Blue Larder",
                   "Heron & Vine", "The Quiet Current", "North Shore Kitchen"],
    "boathouse": ["The Keel Club", "Larkspur Boathouse", "The Oar & Orchid", "Stillwater Rowing Club",
                  "The Lantern Dock"],
    "lofts": ["Glasswater Lofts", "The Lakehouse Residences", "Heron Quay", "The Palladian", "Mirrorlake Lofts",
              "The Waterside"],
    "park": ["Heron Park", "Lakeshore Green", "The Willows"],
    "garage": ["Lakeside Garage", "North Quay Parking"],
}
NAME_STEMS = ["Marbeck", "Rosmund", "Haverly", "Deverell", "Brackwell", "Elsmere", "Garrow", "Ivesby", "Jessamy",
              "Lorimer", "Merrow", "Nettlefold", "Oakhurst", "Quenby", "Talmadge", "Wendle", "Ashdown", "Carrick",
              "Dunmore", "Fairleigh", "Halvering", "Pellow", "Seveland", "Tamsin", "Ulvane", "Vossberg", "Westerly"]
NAME_PATTERNS = {
    "restaurant": ["{s} Kitchen", "The {s} Table", "{s} & {t}", "Cafe {s}"],
    "boathouse": ["The {s} Club", "{s} Boathouse", "The {s} Dock"],
    "lofts": ["{s} Lofts", "The {s} Residences", "{s} Quay"],
    "park": ["{s} Park", "{s} Green"],
    "garage": ["{s} Garage", "{s} Parking"],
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

BLOCK = 9000.0
HALF = BLOCK / 2.0                    # the block line
INNER = BLOCK - 2.0 * OP.EDGE_KEEP    # 6000: the buildable square
INNER_HALF = INNER / 2.0              # 3000
PAVE_KEEP = 3.0
PAVE_LINE = HALF - PAVE_KEEP          # pavement edge, just inside job 190's sidewalk
PAVE_T = 12.0                        # a paver tile's top above the traced ground
RIM = 150.0                          # a plinth runs this far past its footprint on every side
Z_STEP = 20.0                        # a plinth top sits this far above the highest ground under it
PLINTH_BELOW = 100.0                  # a plinth starts this far under the lowest ground

DIST = OP.DISTRICTS_RING3[THEME]
COLS = DIST["cols"]
ROWS = DIST["rows"]

LAKE_R = {}          # block -> lake radius actually built (the band starts outside it)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
    for key, paths in MATS.items():
        for path in paths:
            if not eal.does_asset_exist(path):
                continue
            mat = unreal.load_asset(path)
            if mat is not None:
                M[key] = mat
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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire", "sign", "glass")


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


def find_lot(clear, spots, w, d, h, yaw, what, slope=None):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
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


def plinth(f, s, mk="stone", cap="stone_light"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def steps_down(f, clear, s, side_y, width, lx=0.0, what="steps"):
    """Steps from the plinth edge at local y = side_y (the -y or +y face) down to the ground in front, when the
    base stands more than 25 cm above it. Treads 34 cm, risers up to 17 cm."""
    sgn = -1.0 if side_y < 0 else 1.0
    edge = sgn * (s["d"] / 2.0 + RIM)
    x, y = f.world(lx, edge + sgn * 120.0)
    gz = clear.ground(x, y)
    if gz is None:
        return 0
    drop = s["base"] - gz
    if drop < 25.0:
        return 0
    n = int(math.ceil(drop / 17.0))
    if n > 24:
        log(f"  {what}: ground falls {drop:.0f} cm in front; steps capped at 24")
        n = 24
    rise = drop / n
    run = 34.0 * (n - 1)
    if run < 34.0:
        return 0
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, edge + sgn * (run / 2.0 + 2.0)), width + 40.0, run - 4.0, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, gz - 30.0, s["base"], margin=0.0, what=what):
        return 0
    for k in range(n - 1):                    # tread k stands (k + 1) risers below the base
        ly = edge + sgn * (34.0 * k + 17.0)
        f.box("step", "stone_light", lx, ly, gz - s["base"] - 30.0, -rise * (k + 1), width, 34.0)
    for sx in (-1.0, 1.0):                    # cheek walls
        f.box("step_cheek", "stone", lx + sx * (width / 2.0 + 20.0), edge + sgn * run / 2.0, gz - s["base"] - 30.0,
              8.0, 40.0, run)
    clear.claim(x0, x1, y0, y1, gz - 30.0, s["base"])
    bump("step flights")
    return n


# ------------------------------------------------------------------ paving
def pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
    """Paving tiles over a local rectangle of frame f, each tilted to the ground under it, sunk to stay closed."""
    n = 0
    nx = max(1, int(round((x1 - x0) / tile)))
    ny = max(1, int(round((y1 - y0) / tile)))
    tx, ty = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = x0 + tx * (i + 0.5), y0 + ty * (j + 0.5)
            pts = {}
            for key, (ox, oy) in (("c", (0, 0)), ("xp", (tx / 2, 0)), ("xm", (-tx / 2, 0)), ("yp", (0, ty / 2)),
                                  ("ym", (0, -ty / 2))):
                wx, wy = f.world(lx + ox, ly + oy)
                pts[key] = clear.ground(wx, wy)
            if any(v is None for v in pts.values()):
                continue
            if max(pts.values()) - min(pts.values()) > 120.0:
                continue
            wx, wy = f.world(lx, ly)
            bx0, bx1, by0, by1 = rect_bounds(wx, wy, tx, ty, f.yaw)
            if clear.blocked_by(bx0, bx1, by0, by1, pts["c"] - 20.0, pts["c"] + 6.0, margin=0.0):
                continue
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))      # pitch up: local x rises
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))     # roll up: local y falls, so negate
            zj = ((i * 7 + j * 13) % 5) * 0.12      # a hair of height difference so edge overlaps never flicker
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
    """Ground z at a local spot when a box of half sizes hx, hy and height h is clear there (then claimed), else None."""
    wx, wy = f.world(lx, ly)
    z = clear.ground(wx, wy)
    if z is None:
        return None
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2 * hx, 2 * hy, f.yaw)
    if not clear.is_clear(x0, x1, y0, y1, z - 10.0, z + h, margin=10.0, what=what):
        return None
    clear.claim(x0, x1, y0, y1, z - 10.0, z + h)
    return z


# ------------------------------------------------------------------ small parts
def tree(f, rng, lx, ly, z0, h, leaf="leaf", bark="bark", grate=True):
    """A street or park tree: a tapering trunk, four limbs, and a layered crown of overlapping leaf masses."""
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a,
              pitch=-55.0 + rng.uniform(-8, 8))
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
    """A long low stone planter with clipped shrubs and a flower edge."""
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
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_slat", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a fluted pole, a lantern with a warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)   # each chair faces the table
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def car(f, lx, ly, z0, yaw, paint):
    """A low luxury saloon, 5.0 m x 1.95 m x 1.42 m: shaped body, glasshouse, wheels with rims, lit lamps."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)
    cf.box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    cf.box("car_roof", paint, -35.0, 0.0, 126.0, 142.0, 170.0, 160.0)
    cf.box("car_sill", "black", 0.0, 0.0, 16.0, 26.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("cars")


def glass_rail(b, x0, y0, x1, y1, z, h=105.0):
    """A frameless glass balustrade with a steel cap and posts between two world points at height z."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 50.0:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ff = Frame(b, (x0 + x1) / 2.0, (y0 + y1) / 2.0, z, yaw - 90.0)   # local y along the run
    ff.box("rail_glass", "glass", 0.0, 0.0, 0.0, h - 8.0, 1.5, ln)
    ff.box("rail_cap", "steel", 0.0, 0.0, h - 8.0, h, 4.0, ln + 2.0)
    n = max(2, int(ln / 120.0) + 1)
    for i in range(n):
        u = -ln / 2.0 + ln * i / (n - 1)
        ff.cyl("rail_post", "steel", 0.0, u, -2.0, h - 8.0, 2.5)


def launch(f, lx, ly, z, yaw, paint="boat_white"):
    """A moored launch, 7.2 m: white hull, dark waterline, cockpit, raked glass screen, cabin, chrome rails,
    upholstery and a small flag staff, bow to local +x."""
    bf = f.sub(lx, ly, yaw, z)
    bf.box("boat_hull", paint, 0.0, 0.0, 8.0, 52.0, 640.0, 190.0)
    bf.box("boat_hull", paint, 0.0, 0.0, 0.0, 10.0, 560.0, 150.0)
    bf.box("boat_hull", paint, 340.0, 0.0, 12.0, 46.0, 130.0, 120.0, pitch=-6.0)
    bf.box("boat_hull", paint, -330.0, 0.0, 12.0, 48.0, 100.0, 176.0)
    bf.box("boat_stripe", "black", 0.0, 0.0, 46.0, 52.0, 650.0, 192.0)
    bf.box("boat_gunwale", "steel", 0.0, 0.0, 52.0, 58.0, 660.0, 200.0)
    bf.box("boat_cockpit", "black_marble", -60.0, 0.0, 50.0, 54.0, 280.0, 140.0)
    bf.box("boat_seat", "chair", -120.0, 0.0, 54.0, 84.0, 90.0, 130.0)
    bf.boxc("boat_screen", "boat_glass", 120.0, 0.0, 78.0, 3.0, 150.0, 42.0, pitch=-28.0)
    bf.box("boat_cabin", paint, -190.0, 0.0, 58.0, 108.0, 150.0, 140.0)
    bf.box("boat_cabin_glass", "boat_glass", -190.0, 0.0, 78.0, 102.0, 156.0, 146.0)
    for sy in (-92.0, 92.0):
        bf.cyl("boat_rail", "steel", 40.0, sy, 58.0, 110.0, 2.0)
        bf.cyl("boat_rail", "steel", 280.0, sy, 46.0, 80.0, 2.0)
    bf.cyl("boat_flag", "steel", -320.0, 0.0, 48.0, 170.0, 1.8)
    bf.box("boat_flag", "paint_argento", -320.0, 18.0, 158.0, 168.0, 3.0, 34.0)
    bump("boats")


# ------------------------------------------------------------------ water
def lake_basin(b, clear, f, lx, ly, rx, ry, what, n=64, rim_w=70.0, slope=500.0):
    """An oval lake basin in frame f at lx, ly: rim wall segments standing on the traced ground, a broad coping,
    a dark bed and still water at one level above the highest ground under it. Claims its site. Returns the
    levels (dict) or None when there is no ground, too much slope, or something in the way."""
    gs = sample_ground(clear, *f.world(lx, ly), 2 * rx, 2 * ry, f.yaw)
    if gs is None:
        log(f"skip {what}: no ground")
        return None
    mn, mx = gs
    if mx - mn > slope:
        log(f"skip {what}: ground varies {mx - mn:.0f} cm, over {slope:.0f}")
        return None
    water_top = mx + 8.0
    rim_top = mx + 20.0
    coping_top = mx + 24.0
    x0, x1, y0, y1 = rect_bounds(*f.world(lx, ly), 2 * rx + 112.0, 2 * ry + 112.0, f.yaw)
    why = clear.blocked_by(x0, x1, y0, y1, mn - 100.0, coping_top + 60.0)
    if why is not None:
        log(f"skip {what}: blocked by {why}")
        return None
    for k in range(n):
        a = math.radians(360.0 * k / n)
        px, py = lx + math.cos(a) * rx, ly + math.sin(a) * ry
        wx, wy = f.world(px, py)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        tx, ty = -math.sin(a) * rx, math.cos(a) * ry
        yaw = math.degrees(math.atan2(ty, tx))
        seg = 2.0 * math.pi * ((rx + ry) / 2.0) / n + 8.0
        f.box("lake_rim", "stone", px, py, gz - f.oz - 20.0, rim_top - f.oz, seg, rim_w, yaw=yaw)
        f.box("lake_coping", "stone_light", px, py, rim_top - f.oz - 6.0, coping_top - f.oz, seg + 2.0,
              rim_w + 34.0, yaw=yaw)
    f.ell("lake_bed", "water_bed", lx, ly, water_top - 11.0 - f.oz, rx - 14.0, ry - 14.0, 4.0)
    f.ell("lake_water", "water", lx, ly, water_top - 3.0 - f.oz, rx - 28.0, ry - 28.0, 3.0)
    clear.claim(x0, x1, y0, y1, mn - 100.0, coping_top + 10.0)
    bump("lakes")
    return {"rx": rx, "ry": ry, "mn": mn, "mx": mx, "water_top": water_top, "rim_top": rim_top,
            "coping_top": coping_top}


def lake_island(b, f, res, r=520.0):
    """A planted island in the lake: stone ring, soil and grass, a specimen tree."""
    z = res["water_top"]
    n = 28
    for k in range(n):
        a = math.radians(360.0 * k / n)
        x, y = math.cos(a) * r, math.sin(a) * r
        seg = 2.0 * math.pi * r / n + 5.0
        f.box("island_rim", "stone", x, y, z - 10.0 - f.oz, z + 10.0 - f.oz, seg, 60.0, yaw=math.degrees(a) + 90.0)
        f.box("island_cap", "stone_light", x, y, z + 10.0 - f.oz, z + 14.0 - f.oz, seg + 2.0, 80.0,
              yaw=math.degrees(a) + 90.0)
    f.ell("island_soil", "soil", 0.0, 0.0, z + 8.0 - f.oz, r - 30.0, r - 30.0, 4.0)
    f.ell("island_grass", "lawn", 0.0, 0.0, z + 12.0 - f.oz, r - 60.0, r - 60.0, 2.0)
    tree(Frame(b, *f.world(0.0, 0.0), z + 14.0, 0.0), random.Random(OP.seed("lake-island")), 0.0, 0.0, 0.0,
         900.0, grate=False)
    bump("lake islands")


def lake_overlook(b, f, res, a_deg):
    """A stone viewing deck out over the water, butting the coping, on piles, with a glass rail and two benches."""
    a = math.radians(a_deg)
    ux, uy = math.cos(a), math.sin(a)
    tx, ty = -math.sin(a), math.cos(a)
    yaw = math.degrees(math.atan2(ty, tx))
    z = res["coping_top"] - 1.0               # deck top, a hair under the coping so the two never flicker

    def pt(along, side):
        return (ux * (res["rx"] - along) + tx * side, uy * (res["ry"] - along) + ty * side)

    for i in range(3):                         # deck from the coping's inner edge out over the water
        x, y = pt(160.0 + i * 216.0, 0.0)
        f.box("overlook_deck", "stone_light", x, y, z - 30.0 - f.oz, z - f.oz, 216.0, 400.0, yaw=yaw)
    f.box("overlook_edge", "stone", *pt(700.0, 0.0), z - 40.0 - f.oz, z - f.oz, 40.0, 420.0, yaw=yaw)
    for along in (300.0, 640.0):
        for side in (-150.0, 150.0):
            x, y = pt(along, side)
            f.cyl("overlook_pile", "stone", x, y, res["water_top"] - 40.0 - f.oz, z - 30.0 - f.oz, 16.0)
    x0, y0 = f.world(*pt(710.0, -200.0))
    x1, y1 = f.world(*pt(710.0, 200.0))
    glass_rail(b, x0, y0, x1, y1, z)
    for side in (-1.0, 1.0):
        x0, y0 = f.world(*pt(70.0, side * 205.0))
        x1, y1 = f.world(*pt(710.0, side * 205.0))
        glass_rail(b, x0, y0, x1, y1, z)
    for k, along in enumerate((260.0, 500.0)):
        x, y = pt(along, 0.0)
        bench(Frame(b, *f.world(x, y), z, yaw + (0.0 if k else 180.0)), 0.0, 0.0, 0.0, 0.0)
    bump("overlooks")


def water_rect(f, cx, cy, w, d, z_top=10.0):
    """A shallow rectangular pool on a deck/plinth: dark bed, still water and a stone rim round it."""
    f.box("pool_bed", "water_bed", cx, cy, z_top - 10.0, z_top - 6.0, w, d)
    f.box("pool_water", "water", cx, cy, z_top - 5.0, z_top, w - 16.0, d - 16.0)
    for sx in (-1.0, 1.0):
        f.box("pool_rim", "stone_light", cx + sx * (w / 2.0 + 30.0), cy, 0.0, z_top + 6.0, 60.0, d + 120.0)
    for sy in (-1.0, 1.0):
        f.box("pool_rim", "stone_light", cx, cy + sy * (d / 2.0 + 30.0), 0.0, z_top + 6.0, w, 60.0)


# ------------------------------------------------------------------ facades
def glass_wall(ff, u0, u1, z0, z1, bay=180.0, mull="mullion_light", lit=0.45, seed_rng=None):
    """A curtain-wall band on a face frame (x out, y along): lit/dim panes, slim mullions, a transom and rails."""
    rng = seed_rng or random
    wspan = u1 - u0
    n = max(1, int(round(wspan / bay)))
    bw = wspan / n
    for i in range(n):
        u = u0 + bw * (i + 0.5)
        r = rng.random()
        mk = "window_lit" if r < lit else ("window_dim" if r < lit + 0.3 else "window_dark")
        ff.box("cw_glass", mk, 0.0, u, z0 + 12.0, z1 - 12.0, 2.0, bw - 8.0)
        ff.box("cw_mull", mull, 2.0, u - bw / 2.0, z0, z1, 4.5, 7.0)
    ff.box("cw_mull", mull, 2.0, u1, z0, z1, 4.5, 7.0)
    ff.box("cw_rail", mull, 2.0, (u0 + u1) / 2.0, z0, z0 + 9.0, 5.0, wspan)
    ff.box("cw_rail", mull, 2.0, (u0 + u1) / 2.0, z1 - 9.0, z1, 5.0, wspan)
    ff.box("cw_transom", mull, 2.0, (u0 + u1) / 2.0, (z0 + z1) / 2.0 - 3.0, (z0 + z1) / 2.0 + 3.0, 3.5, wspan)


def punched(ff, u0, u1, z0, fh, floors, w=120.0, h=170.0, lit=0.3, seed_rng=None):
    """A regular grid of punched windows with stone sills and lintels on a face frame (x out, y along)."""
    rng = seed_rng or random
    n = max(1, int(round((u1 - u0) / 260.0)))
    for fl in range(floors):
        z = z0 + fl * fh
        for i in range(n):
            u = u0 + (u1 - u0) * (i + 0.5) / n
            r = rng.random()
            mk = "window_lit" if r < lit else ("window_dim" if r < lit + 0.35 else "window_dark")
            ff.box("win_pane", mk, 1.5, u, z, z + h, 3.0, w)
            ff.box("win_mull", "mullion_light", 3.5, u, z, z + h, 3.0, 6.0)
            ff.box("win_sill", "stone_light", 6.0, u, z - 12.0, z - 2.0, 14.0, w + 30.0)
            ff.box("win_lintel", "stone_light", 6.0, u, z + h, z + h + 10.0, 12.0, w + 34.0)


def shop_room(ff, u0, u1, z0, z1, interior="int_cream", frame="black", room=260.0, door_at=None):
    """A lit room behind a glass front on a face frame: stall riser, glass, warm back wall, floor, ceiling glow."""
    w = u1 - u0
    uc = (u0 + u1) / 2.0
    ff.box("sf_riser", frame, 4.0, uc, z0, z0 + 36.0, 8.0, w)
    ff.box("sf_glass", "shop_glass", 0.0, uc, z0 + 36.0, z1 - 8.0, 2.0, w - 8.0)
    ff.box("sf_frame", frame, 3.0, uc, z1 - 10.0, z1, 6.0, w)
    n = max(1, int(round(w / 180.0)))
    for i in range(n + 1):
        ff.box("sf_frame", frame, 3.0, u0 + w * i / n, z0 + 36.0, z1 - 10.0, 6.0, 5.0)
    ff.box("sf_room", interior, -room, uc, z0, z1, 6.0, w)
    ff.box("sf_floor", "interior_floor", -room / 2.0, uc, z0 - 2.0, z0 + 1.0, room, w)
    ff.box("sf_ceiling", "soffit_glow", -room / 2.0, uc, z1 - 2.0, z1 + 4.0, room, w)
    for s in (-1.0, 1.0):
        ff.box("sf_reveal", frame, -14.0, uc + s * (w / 2.0 - 3.0), z0, z1, 26.0, 6.0)
    if door_at is not None:
        dw = 110.0
        for s in (-1.0, 1.0):
            ff.box("sf_door_jamb", frame, 4.0, door_at + s * (dw / 2.0 + 3.0), z0, z1 - 8.0, 6.0, 6.0)
        ff.box("sf_door_head", frame, 4.0, door_at, z1 - 20.0, z1 - 8.0, 6.0, dw + 12.0)
        ff.box("sf_door_glass", "shop_glass", 2.0, door_at, z0 + 6.0, z1 - 22.0, 2.0, dw)
        ff.box("sf_door", "brass", 6.0, door_at, z0 + 95.0, z0 + 100.0, 3.0, 44.0)


def canopy(ff, depth, width, z, edge="steel", soffit="soffit_glow", posts=True, post_z0=0.0):
    """A flat entrance canopy reaching out along local +x of a face frame: slab, lit soffit, metal fascia, posts."""
    ff.box("canopy", "dark_metal", depth / 2.0, 0.0, z, z + 20.0, depth, width)
    ff.box("canopy_soffit", soffit, depth / 2.0, 0.0, z - 1.5, z, depth - 26.0, width - 30.0)
    ff.box("canopy_fascia", edge, depth - 2.0, 0.0, z - 4.0, z + 24.0, 4.0, width + 4.0)
    for s in (-1.0, 1.0):
        ff.box("canopy_fascia", edge, depth / 2.0, s * (width / 2.0 + 2.0), z - 4.0, z + 24.0, depth, 4.0)
        if posts:
            ff.cyl("canopy_post", edge, depth - 25.0, s * (width / 2.0 - 25.0), post_z0 - 5.0, z, 5.0)


# ------------------------------------------------------------------ garage (job 24's look)
def garage(b, clear, rng, cx, cy, yaw, w, d, decks, what, core_mk="stone_white", name=None):
    """A 4-6 deck garage: open decks behind metal screens and rails, a column grid, painted bays with parked
    cars, lit soffits, a ramp along one side and a stone stair core with a lit glass slot. Local x is w."""
    lh = 320.0
    h = decks * lh + 160.0
    s = find_lot(clear, [(cx, cy)], w, d, h, yaw, what)
    if s is None:
        SKIPPED.append(what)
        return None
    f = site_frame(b, s)
    plinth(f, s)
    core = (-w / 2.0 + 300.0, d / 2.0 - 300.0, 300.0)            # stair core centre and half size
    ramp = (w / 2.0 - 200.0, d / 2.0 - 1000.0, 200.0, 600.0)     # ramp centre and half sizes (x, y)

    def free(lx, ly, hx, hy):
        for ox, oy, ax, ay in ((core[0], core[1], core[2], core[2]), ramp):
            if abs(lx - ox) < hx + ax + 20.0 and abs(ly - oy) < hy + ay + 20.0:
                return False
        return True

    for k in range(decks + 1):
        z = k * lh
        f.box("gar_slab", "concrete", 0.0, 0.0, z, z + 30.0, w, d)
        if k:
            for sx in (-1.0, 1.0):
                f.box("gar_screen", "roof_metal", sx * (w / 2.0 - 4.0), 0.0, z + 30.0, z + 140.0, 8.0, d)
                f.box("gar_screen", "roof_metal", 0.0, sx * (d / 2.0 - 4.0), z + 30.0, z + 140.0, w, 8.0)
                f.box("gar_rail", "concrete", sx * (w / 2.0 - 10.0), 0.0, z + 140.0, z + 150.0, 20.0, d)
                f.box("gar_rail", "concrete", 0.0, sx * (d / 2.0 - 10.0), z + 140.0, z + 150.0, w, 20.0)
    nx = max(2, int(w // 750.0))
    ny = max(2, int(d // 1100.0))
    rows = [-d / 2.0 + 550.0 + i * 1100.0 for i in range(ny) if -d / 2.0 + 550.0 + i * 1100.0 < d / 2.0 - 400.0]
    for k in range(decks):
        z = k * lh + 30.0
        for i in range(nx + 1):
            lx = -w / 2.0 + 120.0 + (w - 240.0) * i / nx
            for j in range(ny + 1):
                ly = -d / 2.0 + 120.0 + (d - 240.0) * j / ny
                if free(lx, ly, 25.0, 25.0) and all(abs(ly - r) > 290.0 for r in rows):
                    f.box("gar_column", "concrete", lx, ly, z, (k + 1) * lh, 50.0, 50.0)
        for ly in rows:
            lx = -w / 2.0 + 400.0
            while lx < w / 2.0 - 300.0:
                if free(lx, ly, 100.0, 255.0):
                    if rng.random() < 0.72:
                        car(f, lx, ly, z, 90.0 if (ly < 0) else -90.0,
                            rng.choice(("paint_nero", "paint_perla", "paint_argento", "paint_notte")))
                    f.box("gar_stripe", "stone_light", lx + 140.0, ly, z, z + 0.6, 8.0, 500.0)
                lx += 280.0
        f.box("gar_light", "soffit_glow", 0.0, 0.0, (k + 1) * lh - 3.0, (k + 1) * lh, 40.0, d - 400.0)
    rl = math.hypot(2 * ramp[3], lh)
    f.boxc("gar_ramp", "concrete", ramp[0], ramp[1], lh / 2.0, 2 * ramp[2], rl, 25.0,
           roll=-math.degrees(math.atan2(lh, 2 * ramp[3])))
    f.box("gar_core", core_mk, core[0], core[1], 0.0, h, 2 * core[2], 2 * core[2])
    f.box("gar_core_glass", "window_lit", core[0] + core[2] + 1.0, core[1], 40.0, h - 60.0, 2.0, 140.0)
    if name:
        f.text("garage_name", name, core[0] + core[2] + 2.0, core[1], h - 120.0, 18.0, (240, 240, 240))
    claim_site(clear, s, 20.0)
    bump("garage decks", decks)
    log(f"  {what}: {decks} decks")
    return s


# ------------------------------------------------------------------ lakeside kit
def build_lake(b, clear, rng, block):
    """A big oval lake in a stone basin, a planted island, an overlook and its promenade."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    res = lake_basin(b, clear, f, 0.0, 0.0, 2720.0, 2720.0, f"lake on {block}")
    if res is None:
        return False
    LAKE_R[block] = res["rx"]
    lake_island(b, f, res)
    lake_overlook(b, f, res, 30.0)
    lake_overlook(b, f, res, 210.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, res["rx"] - 150.0, 0.0)
        f.cyl("lake_jet", "jet", x, y, res["water_top"], res["water_top"] + 46.0, 2.2)
    f.light(f"lake_light_{block}", 0.0, 0.0, res["water_top"] + 160.0, 450.0, 2200.0, (215, 232, 255))
    log(f"lake on {block}: {res['rx']:.0f} x {res['ry']:.0f} cm, water {res['water_top']:.0f}, "
        f"ground {res['mn']:.0f}..{res['mx']:.0f}")
    return True


def build_restaurant(b, clear, rng, block, name, yaw):
    """A two-storey stone-and-glass restaurant behind a reflecting pool, with a terrace deck over the water."""
    cx, cy = block_inner(block)
    W, D = 5600.0, 5200.0
    s = find_lot(clear, [(cx, cy)], W, D, 1250.0, yaw, f"lakeside restaurant on {block}")
    if s is None:
        SKIPPED.append(f"restaurant {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    # reflecting pool in front of the dining room, and the terrace deck over its outer half
    water_rect(f, 1450.0, 0.0, 2200.0, 3400.0, z_top=10.0)
    DECK = 52.0
    for i in range(3):
        f.box("deck_slab", "stone_light", 1600.0 + i * 400.0, 0.0, DECK - 20.0, DECK, 400.0, 3480.0)
    f.box("deck_edge", "stone", 2590.0, 0.0, DECK - 34.0, DECK, 40.0, 3500.0)
    for dx in (1500.0, 2500.0):
        for dy in (-1500.0, -500.0, 500.0, 1500.0):
            f.cyl("deck_pile", "stone", dx, dy, 2.0, DECK - 20.0, 16.0)
    # the restaurant: stone shell, glass front over the water, lit interior
    X0, X1 = -2400.0, 300.0
    Y0, Y1 = -1700.0, 1700.0
    FH, TOP = 420.0, 830.0
    f.box("rest_floor", "interior_floor", (X0 + X1) / 2.0, 0.0, 0.5, 5.0, X1 - X0, Y1 - Y0)
    f.box("rest_back", "stone", X0 - 20.0, 0.0, 5.0, TOP, 40.0, Y1 - Y0)
    for sy in (-1.0, 1.0):
        f.box("rest_side", "stone", (X0 + X1) / 2.0, sy * (Y1 - 20.0), 5.0, TOP, X1 - X0, 40.0)
        f.box("rest_side_fin", "stone_light", X1 - 160.0, sy * (Y1 + 8.0), 5.0, TOP + 20.0, 180.0, 34.0)
        punched(f.sub((X0 + X1) / 2.0, sy * Y1, 90.0 * sy), -(X1 - X0) / 2.0 + 120.0, (X1 - X0) / 2.0 - 120.0,
                480.0, FH, 1, h=200.0, lit=0.4, seed_rng=rng)
    punched(f.sub(X0, 0.0, 180.0), -Y1 + 300.0, -420.0, 480.0, FH, 1, h=200.0, lit=0.4, seed_rng=rng)
    punched(f.sub(X0, 0.0, 180.0), 420.0, Y1 - 300.0, 480.0, FH, 1, h=200.0, lit=0.4, seed_rng=rng)
    ff = f.sub(X1, 0.0, 0.0)
    shop_room(ff, Y0 + 60.0, Y1 - 60.0, 5.0, 410.0, interior="int_rest", frame="black", room=520.0,
              door_at=0.0)
    glass_wall(f.sub(X1, 0.0, 0.0), Y0 + 60.0, Y1 - 60.0, FH + 8.0, TOP - 5.0, bay=200.0, lit=0.55, seed_rng=rng)
    f.box("rest_band", "stone_light", X1 - 80.0, 0.0, FH - 10.0, FH + 6.0, 180.0, Y1 - Y0 + 40.0)
    f.box("rest_roof", "concrete", (X0 + X1) / 2.0 + 30.0, 0.0, TOP, TOP + 26.0, X1 - X0 + 420.0, Y1 - Y0 + 160.0)
    f.box("rest_fascia", "black", X1 + 200.0, 0.0, TOP - 30.0, TOP + 26.0, 12.0, Y1 - Y0 + 160.0)
    f.text("rest_name", name, X1 + 210.0, 0.0, TOP - 2.0, 30.0, (255, 238, 205))
    f.box("rest_roof_plant", "roof_metal", -1400.0, 700.0, TOP + 26.0, TOP + 120.0, 500.0, 700.0)
    f.box("rest_roof_plant", "roof_metal", -1400.0, -500.0, TOP + 26.0, TOP + 90.0, 300.0, 400.0)
    f.box("rest_parapet", "stone_light", -2560.0, 0.0, TOP + 26.0, TOP + 60.0, 60.0, Y1 - Y0 + 160.0)
    for sy in (-1.0, 1.0):
        f.box("rest_parapet", "stone_light", (X0 + X1) / 2.0 + 30.0, sy * 1750.0, TOP + 26.0, TOP + 60.0,
              X1 - X0 + 420.0, 60.0)
    # interior: bar, pendants, tables
    f.box("rest_bar", "stone_white", -900.0, 0.0, 5.0, 105.0, 460.0, 900.0)
    f.box("rest_bar_top", "black_marble", -900.0, 0.0, 105.0, 113.0, 500.0, 940.0)
    for k in range(5):
        f.cyl("rest_pendant", "lantern", -500.0 + k * 120.0, 0.0, 330.0, 356.0, 15.0)
    for k in range(6):
        tx = -200.0 + (k % 3) * 210.0
        ty = -900.0 + (k // 3) * 900.0 + 300.0
        f.cyl("rest_table", "table_top", tx, ty, 72.0, 76.0, 34.0)
        f.cyl("rest_table_leg", "black", tx, ty, 5.0, 72.0, 3.0)
    f.light("rest_light", -700.0, 0.0, 340.0, 800.0, 1800.0)
    # entrance on the street side (-x) with a canopy and the name
    bf = f.sub(X0 - 20.0, 0.0, 180.0)
    canopy(bf, 220.0, 560.0, 360.0, edge="brass", posts=False)
    bf.box("rest_door", "window_dark", 24.0, 0.0, 5.0, 330.0, 4.0, 240.0)
    for sy in (-1.0, 1.0):
        bf.cyl("rest_door_handle", "brass", 28.0, sy * 36.0, 120.0, 180.0, 2.5)
    bf.text("rest_door_name", name, 26.0, 0.0, 400.0, 22.0, (255, 238, 205))
    # terrace furniture and planting on the deck
    tf = Frame(b, *f.world(0.0, 0.0), s["base"] + DECK, f.yaw)
    for k in range(5):
        tx = 1750.0 + (k % 2) * 330.0
        ty = -1250.0 + (k // 2) * 700.0 + (k % 2) * 120.0
        bistro_set(tf, rng, tx, ty, 0.0, umbrella="umbrella", chairs=rng.choice((2, 3)))
    for sy in (-1.0, 1.0):
        topiary(tf, 1550.0, sy * 1500.0, 0.0, kind=1, size=0.9)
        planter_bed(tf, rng, 2200.0, sy * 1000.0, 0.0, 500.0, 80.0)
    glass_rail(b, *f.world(2600.0, -1740.0), *f.world(2600.0, -420.0), s["base"] + DECK)
    glass_rail(b, *f.world(2600.0, 420.0), *f.world(2600.0, 1740.0), s["base"] + DECK)
    f.box("deck_step", "stone_light", 2700.0, 0.0, 26.0, DECK, 220.0, 560.0)     # the stair head, off the deck
    f.light("rest_terrace_light", 1900.0, 0.0, DECK + 300.0, 300.0, 1200.0)
    claim_site(clear, s, 30.0)
    sf = Frame(b, s["cx"], s["cy"], s["base"], f.yaw - 90.0)
    steps_down(sf, clear, dict(s, w=s["d"], d=s["w"]), 1.0, 420.0, what=f"restaurant steps {block}")
    log(f"restaurant '{name}' on {block}: stone and glass, dining over the pool, terrace deck, "
        f"ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


def build_boathouse(b, clear, rng, block, name, yaw):
    """A boathouse club: boat hall open to the harbour, slipway, moored launches, a dock, a glass club above."""
    cx, cy = block_inner(block)
    W, D = 5800.0, 5200.0
    s = find_lot(clear, [(cx, cy)], W, D, 1350.0, yaw, f"boathouse club on {block}")
    if s is None:
        SKIPPED.append(f"boathouse {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    water_z = 10.0
    water_rect(f, 1600.0, 0.0, 2200.0, 4200.0, z_top=water_z)
    # building: boat hall at ground, club lounge above, roof deck
    X0, X1 = -2500.0, 400.0
    Y0, Y1 = -1900.0, 1900.0
    HALL, CLUB, TOP = 520.0, 940.0, 990.0
    f.box("bh_floor", "interior_floor", (X0 + X1) / 2.0, 0.0, 0.5, 5.0, X1 - X0, Y1 - Y0)
    f.box("bh_back", "stone", X0 - 20.0, 0.0, 5.0, CLUB, 40.0, Y1 - Y0)
    for sy in (-1.0, 1.0):
        f.box("bh_side", "stone", (X0 + X1) / 2.0, sy * (Y1 - 20.0), 5.0, HALL, X1 - X0, 40.0)
        f.box("bh_side", "stone", (X0 + X1) / 2.0, sy * (Y1 - 20.0), HALL, CLUB, X1 - X0, 40.0)
    # front wall: piers either side of the boat opening, lintel above
    OPEN = 520.0
    for sy in (-1.0, 1.0):
        f.box("bh_front", "stone", X1 - 20.0, sy * ((Y1 + OPEN) / 2.0), 5.0, HALL, 40.0, Y1 - OPEN)
    f.box("bh_lintel", "stone", X1 - 20.0, 0.0, 430.0, HALL, 40.0, 2 * OPEN)
    f.box("bh_hall_dark", "black", X0 + 160.0, 0.0, 5.0, 430.0, 30.0, 2 * OPEN - 40.0)
    f.box("bh_hall_glow", "soffit_glow", X0 + 120.0, 0.0, 420.0, 430.0, 20.0, 2 * OPEN - 60.0)
    # boat hall frame: posts and a beam over the opening
    for sy in (-1.0, 1.0):
        f.box("bh_post", "dark_metal", X1 + 10.0, sy * (OPEN + 20.0), 5.0, 470.0, 40.0, 40.0)
    f.box("bh_beam", "dark_metal", X1 + 10.0, 0.0, 470.0, 505.0, 40.0, 2 * OPEN + 120.0)
    # slipway from the hall down into the water
    run, drop = 1600.0, 60.0
    f.boxc("bh_slipway", "concrete", X1 + run / 2.0, 0.0, (water_z + drop) / 2.0, math.hypot(run, drop), 900.0, 18.0,
           pitch=-math.degrees(math.atan2(drop, run)))
    for sy in (-1.0, 1.0):
        f.boxc("bh_slip_wall", "stone", X1 + run / 2.0, sy * 470.0, (water_z + drop) / 2.0, math.hypot(run, drop),
               60.0, 46.0, pitch=-math.degrees(math.atan2(drop, run)))
    # club lounge above: glass front, balcony over the harbour, bar, tables
    cff = f.sub(X1, 0.0, 0.0)
    glass_wall(cff, Y0 + 60.0, Y1 - 60.0, HALL + 5.0, CLUB - 5.0, bay=190.0, lit=0.6, seed_rng=rng)
    f.box("bh_balcony", "stone_light", X1 + 360.0, 0.0, HALL - 16.0, HALL, 720.0, Y1 - Y0 + 40.0)
    glass_rail(b, *f.world(X1 + 710.0, Y0 - 20.0), *f.world(X1 + 710.0, Y1 + 20.0), s["base"] + HALL)
    for k in range(4):
        bistro_set(Frame(b, *f.world(X1 + 360.0, -1200.0 + k * 800.0), s["base"] + HALL, f.yaw), rng,
                   0.0, 0.0, 0.0, umbrella=None, chairs=2)
    f.box("bh_bar", "stone_white", -1200.0, 0.0, HALL, HALL + 105.0, 420.0, 800.0)
    f.box("bh_bar_top", "black_marble", -1200.0, 0.0, HALL + 105.0, HALL + 112.0, 460.0, 840.0)
    for k in range(4):
        f.cyl("bh_pendant", "lantern", -900.0 + k * 170.0, 0.0, CLUB - 120.0, CLUB - 96.0, 14.0)
    f.light("bh_club_light", -800.0, 0.0, CLUB - 160.0, 700.0, 1600.0)
    f.box("bh_roof", "concrete", (X0 + X1) / 2.0 + 40.0, 0.0, CLUB, TOP, X1 - X0 + 520.0, Y1 - Y0 + 160.0)
    f.box("bh_fascia", "black", X1 + 300.0, 0.0, CLUB - 30.0, TOP, 12.0, Y1 - Y0 + 160.0)
    f.text("bh_name", name, X1 + 310.0, 0.0, CLUB + 8.0, 30.0, (255, 240, 210))
    f.box("bh_roof_plant", "roof_metal", -1700.0, -900.0, TOP, TOP + 90.0, 400.0, 500.0)
    punched(f.sub(X0, 0.0, 180.0), -Y1 + 260.0, Y1 - 260.0, 580.0, 1.0, 1, h=180.0, lit=0.4, seed_rng=rng)
    for sy in (-1.0, 1.0):
        punched(f.sub((X0 + X1) / 2.0, sy * Y1, 90.0 * sy), -(X1 - X0) / 2.0 + 140.0,
                (X1 - X0) / 2.0 - 140.0, 580.0, 1.0, 1, h=180.0, lit=0.35, seed_rng=rng)
    f.box("bh_parapet", "stone_light", -2690.0, 0.0, TOP, TOP + 40.0, 60.0, 3900.0)
    for sy in (-1.0, 1.0):
        f.box("bh_parapet", "stone_light", -1010.0, sy * 1950.0, TOP, TOP + 40.0, 3420.0, 60.0)
    # the dock along the harbour's +y edge: piles, planks, bollards, lamps
    dock_y = 2270.0
    f.box("dock_deck", "stone", 1600.0, dock_y, 18.0, 34.0, 1800.0, 260.0)
    for k in range(5):
        f.cyl("dock_pile", "dark_metal", 900.0 + k * 380.0, dock_y + 110.0, 0.0, 18.0, 12.0)
        f.cyl("dock_bollard", "black", 900.0 + k * 380.0, dock_y - 60.0, 34.0, 70.0, 9.0)
    for k in range(3):
        lamp_post(Frame(b, *f.world(1000.0 + k * 700.0, dock_y + 40.0), s["base"] + 34.0, 0.0), 0.0, 0.0, 0.0,
                  h=330.0)
    # moored launches in the harbour
    wf = Frame(b, *f.world(0.0, 0.0), s["base"] + water_z, 0.0)
    launch(wf, 1500.0, -1100.0, -12.0, 8.0)
    launch(wf, 1700.0, 900.0, -12.0, -12.0)
    f.light("bh_dock_light", 1400.0, 2200.0, 360.0, 260.0, 1000.0)
    claim_site(clear, s, 30.0)
    sf = Frame(b, s["cx"], s["cy"], s["base"], f.yaw + 90.0)
    steps_down(sf, clear, dict(s, w=s["d"], d=s["w"]), 1.0, 500.0, what=f"boathouse steps {block}")
    log(f"boathouse club '{name}' on {block}: boat hall, slipway, dock, 2 launches, glass club, "
        f"ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


def build_lofts(b, clear, rng, block, name, yaw):
    """A glass lake loft tower: lit curtain wall in pale mullions, balconies with glass rails, a lit lobby, roof
    terrace and planting."""
    cx, cy = block_inner(block)
    W, D = 5200.0, 3400.0
    floors = rng.randint(5, 7)
    FH = 330.0
    H = 430.0 + (floors - 1) * FH
    s = find_lot(clear, [(cx, cy)], W, D, H + 300.0, yaw, f"lake lofts on {block}")
    if s is None:
        SKIPPED.append(f"lofts {block}")
        return None
    f = site_frame(b, s)
    plinth(f, s)
    X0, X1 = -W / 2.0, W / 2.0
    Y0, Y1 = -D / 2.0, D / 2.0
    f.box("loft_floor", "interior_floor", 0.0, 0.0, 0.5, 5.0, W, D)
    f.box("loft_core", "concrete", -600.0, 0.0, 5.0, H, 900.0, 900.0)
    f.box("loft_back", "stone_white", X0 + 20.0, 0.0, 5.0, H, 40.0, D)
    for sy in (-1.0, 1.0):
        f.box("loft_side", "stone_light", 0.0, sy * (D / 2.0 - 20.0), 5.0, H, W, 40.0)
    punched(f.sub(X0, 0.0, 180.0), -D / 2.0 + 120.0, D / 2.0 - 120.0, 460.0, FH, floors - 1, lit=0.35, seed_rng=rng)
    for sy in (-1.0, 1.0):
        punched(f.sub(0.0, sy * D / 2.0, 90.0 * sy), -W / 2.0 + 140.0, W / 2.0 - 140.0, 460.0, FH, floors - 1,
                lit=0.3, seed_rng=rng)
    # front (+x): lobby, then a lit glass band per floor with balcony slabs
    ff = f.sub(X1, 0.0, 0.0)
    shop_room(ff, Y0 + 80.0, Y1 - 80.0, 5.0, 430.0, interior="int_cream", frame="steel", room=420.0,
              door_at=0.0)
    canopy(ff, 260.0, 700.0, 400.0, edge="steel", posts=False)
    ff.text(f"loft_name_{block}", name, 16.0, 0.0, 462.0, 22.0, (250, 242, 225))
    for k in range(1, floors):
        z = 430.0 + (k - 1) * FH
        glass_wall(ff, Y0 + 80.0, Y1 - 80.0, z + 16.0, z + FH - 8.0, bay=180.0, lit=0.4, seed_rng=rng)
        f.box("loft_slab", "stone_light", X1 + 60.0, 0.0, z, z + 14.0, 120.0, D + 20.0)
        for sy in (-1.0, 1.0):
            glass_rail(b, *f.world(X1 + 118.0, sy * (D / 2.0 + 10.0)),
                       *f.world(X1 + 118.0, 0.0), s["base"] + z + 14.0)
    f.box("loft_parapet", "stone_light", X1 - 70.0, 0.0, H + 16.0, H + 56.0, 140.0, D - 280.0)
    f.box("loft_parapet", "stone_light", X0 + 70.0, 0.0, H + 16.0, H + 56.0, 140.0, D - 280.0)
    for sy in (-1.0, 1.0):
        f.box("loft_parapet", "stone_light", 0.0, sy * (D / 2.0 - 70.0), H + 16.0, H + 56.0, W - 280.0, 140.0)
    f.box("loft_roof", "roof_dark", 0.0, 0.0, H, H + 16.0, W, D)
    for k in range(5):
        topiary(f, -1800.0 + k * 800.0, 400.0, H + 16.0, kind=k % 3, size=0.7)
    f.box("loft_roof_plant", "roof_metal", -1600.0, -800.0, H + 16.0, H + 90.0, 400.0, 500.0)
    f.box("loft_roof_glass", "roof_glass", 900.0, -600.0, H + 16.0, H + 220.0, 600.0, 600.0)
    f.light(f"loft_lobby_light_{block}", X1 - 300.0, 0.0, 320.0, 500.0, 1200.0)
    f.light(f"loft_roof_light_{block}", 0.0, 0.0, H + 260.0, 320.0, 1400.0, (255, 220, 180))
    claim_site(clear, s, 20.0)
    sf = Frame(b, s["cx"], s["cy"], s["base"], f.yaw - 90.0)
    steps_down(sf, clear, dict(s, w=s["d"], d=s["w"]), 1.0, 500.0, what=f"loft steps {block}")
    log(f"lake lofts '{name}' on {block}: {floors} floors, glass front, balconies, ground {s['mn']:.0f}..{s['mx']:.0f}")
    return s


def build_park(b, clear, rng, block, name):
    """A lakeside pocket park: a pond with a jet, cross walks, lawns, specimen trees, flower beds, benches, lamps."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    pond_site = lake_basin(b, clear, f, 1300.0, 900.0, 1000.0, 720.0, f"park pond on {block}", n=40,
                           slope=350.0)
    if pond_site is not None:
        f.cyl("pond_jet", "jet", 1300.0, 900.0, pond_site["water_top"], pond_site["water_top"] + 90.0, 2.5)
        f.cyl("pond_stem", "marble", 1300.0, 900.0, pond_site["water_top"], pond_site["water_top"] + 40.0, 12.0)
    n_path = pave_strip(b, clear, f, -PAVE_LINE, PAVE_LINE, -260.0, 260.0, mk="pavers_light", tile=260.0)
    n_path += pave_strip(b, clear, f, -260.0, 260.0, -PAVE_LINE, -264.0, mk="pavers_light", tile=260.0)
    n_path += pave_strip(b, clear, f, -260.0, 260.0, 264.0, PAVE_LINE, mk="pavers_light", tile=260.0)
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            x0, x1 = sorted((qx * 280.0, qx * (PAVE_LINE - 300.0)))
            y0, y1 = sorted((qy * 280.0, qy * (PAVE_LINE - 300.0)))
            pave_strip(b, clear, f, x0, x1, y0, y1, mk="lawn", tile=320.0)
    for k in range(10):
        a = k * 36.0
        x, y = rel(0.0, 0.0, a, 3300.0, 0.0)
        z = spot_ok(clear, f, x, y, 140.0, 140.0, 1200.0, f"park tree {block} {k}")
        if z is not None:
            tree(Frame(b, *f.world(x, y), z + PAVE_T, a), rng, 0.0, 0.0, 0.0, rng.uniform(900.0, 1250.0),
                 leaf=rng.choice(("leaf", "leaf2")), grate=False)
    for k in range(6):
        a = k * 60.0 + 30.0
        x, y = rel(0.0, 0.0, a, 2300.0, 0.0)
        z = spot_ok(clear, f, x, y, 110.0, 110.0, 120.0, f"park bench {block} {k}")
        if z is not None:
            bench(Frame(b, *f.world(x, y), z + PAVE_T, a + 180.0), 0.0, 0.0, 0.0, 0.0)
    for k in range(6):
        a = k * 60.0 + 15.0
        x, y = rel(0.0, 0.0, a, 2900.0, 0.0)
        z = spot_ok(clear, f, x, y, 35.0, 35.0, 470.0, f"park lamp {block} {k}")
        if z is not None:
            lamp_post(Frame(b, *f.world(x, y), z + PAVE_T, 0.0), 0.0, 0.0, 0.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 1700.0, 0.0)
        z = spot_ok(clear, f, x, y, 250.0, 90.0, 90.0, f"park bed {block} {k}")
        if z is not None:
            planter_bed(Frame(b, *f.world(x, y), z + PAVE_T, a), rng, 0.0, 0.0, 0.0, 460.0, 90.0,
                        flowers="flower_red" if k % 2 else "flower_white")
    zs = spot_ok(clear, f, 700.0, -4000.0, 190.0, 40.0, 260.0, f"park sign {block}")
    if zs is not None:
        sf = Frame(b, *f.world(700.0, -4000.0), zs + PAVE_T, -90.0)
        for sy in (-1.0, 1.0):
            sf.box("sign_post", "stone", 0.0, sy * 150.0, -10.0, 230.0, 14.0, 14.0)
        sf.box("sign_board", "stone_white", 0.0, 0.0, 180.0, 240.0, 8.0, 340.0)
        sf.text("park_name", name, 8.0, 0.0, 210.0, 14.0, (238, 238, 232))
    log(f"park '{name}' on {block}: {n_path} path tiles, pond {'built' if pond_site else 'skipped'}, "
        f"trees, beds, benches, lamps")
    return pond_site is not None or n_path > 0


def build_parking(b, clear, rng, block, name):
    """A garage in the block, hidden from the promenade by its own screen walls."""
    cx, cy = block_inner(block)
    return garage(b, clear, rng, cx, cy, front_yaw(block), 3000.0, 3000.0, rng.randint(4, 5),
                  f"garage on {block}", name=name)


# ------------------------------------------------------------------ blocks and bands
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def neighbours(block):
    c, r = block.split("-")
    i, j = COLS.index(c), ROWS.index(r)
    out = []
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= i + di < len(COLS) and 0 <= j + dj < len(ROWS):
            out.append(f"{COLS[i + di]}-{ROWS[j + dj]}")
    return out


def toward_yaw(block, other):
    cx, cy = block_inner(block)
    tx, ty = block_inner(other)
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def shore_yaw(block, uses):
    lakes = [n for n in neighbours(block) if uses.get(n) == "lake"]
    if lakes:
        return toward_yaw(block, min(lakes, key=OP.seed))
    return front_yaw(block)


def shore_fix(uses):
    """Pull the lakes together (at least two share a street) and the restaurant and boathouse next to a lake."""
    lakes = [b for b in sorted(uses, key=OP.seed) if uses[b] == "lake"]
    if len(lakes) >= 2 and not any(uses[n] == "lake" for n in neighbours(lakes[0])):
        for n in neighbours(lakes[0]):
            other = next((l for l in lakes[1:] if l != n), None)
            if other is not None:
                uses[n], uses[other] = uses[other], uses[n]
                break
    for kind in ("lakeside_restaurant", "boathouse_club"):
        mine = [b for b in sorted(uses, key=OP.seed) if uses[b] == kind]
        if not mine or any(uses[n] == "lake" for n in neighbours(mine[0])):
            continue
        for lk in [b for b in sorted(uses, key=OP.seed) if uses[b] == "lake"]:
            spot = next((n for n in neighbours(lk) if uses[n] not in ("lake", kind)), None)
            if spot is not None:
                uses[spot], uses[mine[0]] = uses[mine[0]], uses[spot]
                break


def assign_uses(blocks):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district, then pulled together along the shore."""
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
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    shore_fix(out)
    return out, counts


class NamePool(list):
    """A kind's shuffled names that never run dry: once the list is used up, pop() makes a new name from NAME_STEMS
    and the kind's patterns. `used` is shared, so no name repeats anywhere in the district."""

    def __init__(self, kind, names, used):
        super().__init__(names)
        self.kind, self.used = kind, used
        self.rng = random.Random(OP.seed(kind + "-more-names"))

    def pop(self, *a):
        while list.__len__(self):
            n = list.pop(self, *a)
            if n not in self.used:
                self.used.add(n)
                return n
        pats = NAME_PATTERNS.get(self.kind, ["{s} & {t}"])
        for _ in range(1000):
            s, t = self.rng.sample(NAME_STEMS, 2)
            n = self.rng.choice(pats).format(s=s, t=t)
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError(f"no free {self.kind} name")


def name_pools():
    pools, used = {}, set()
    for kind, names in NAMES.items():
        lst = list(names)
        random.Random(OP.seed(kind + "-names")).shuffle(lst)
        pools[kind] = NamePool(kind, lst, used)
    return pools


def band(b, clear, rng, block):
    """The block's promenade band to the block line: pavers, lamps, trees, benches, planter beds."""
    cx, cy = block_inner(block)
    inner = LAKE_R[block] + 100.0 if block in LAKE_R else INNER_HALF + 140.0
    if inner > PAVE_LINE - 900.0:
        inner = INNER_HALF
    f = Frame(b, cx, cy, 0.0, 0.0)
    bands = ((-PAVE_LINE, PAVE_LINE, inner + 4.0, PAVE_LINE), (-PAVE_LINE, PAVE_LINE, -PAVE_LINE, -inner - 4.0),
             (inner + 4.0, PAVE_LINE, -inner, inner), (-PAVE_LINE, -inner - 4.0, -inner, inner))
    for x0, x1, y0, y1 in bands:
        pave_strip(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=280.0)
    r = (inner + PAVE_LINE) / 2.0
    for k in range(12):
        a = k * 30.0 + 15.0
        lx, ly = rel(0.0, 0.0, a, r, 0.0)
        z = spot_ok(clear, f, lx, ly, 35.0, 35.0, 470.0, f"promenade lamp {block} {k}")
        if z is not None:
            lamp_post(Frame(b, *f.world(lx, ly), z + PAVE_T, 0.0), 0.0, 0.0, 0.0)
    for k in range(8):
        a = k * 45.0 + 22.5
        lx, ly = rel(0.0, 0.0, a, r - 360.0, 0.0)
        z = spot_ok(clear, f, lx, ly, 130.0, 130.0, 1150.0, f"promenade tree {block} {k}")
        if z is not None:
            tree(Frame(b, *f.world(lx, ly), z + PAVE_T, a), rng, 0.0, 0.0, 0.0, rng.uniform(800.0, 1050.0))
    for k in range(4):
        a = k * 90.0 + 45.0
        lx, ly = rel(0.0, 0.0, a, r - 620.0, 0.0)
        sf = f.sub(lx, ly, a + 180.0)
        z = spot_ok(clear, sf, 0.0, 0.0, 110.0, 35.0, 120.0, f"promenade bench {block} {k}")
        if z is not None:
            bench(sf, 0.0, 0.0, z + PAVE_T, 0.0)
    for k in range(4):
        a = k * 90.0 + 20.0
        lx, ly = rel(0.0, 0.0, a, r + 320.0, 0.0)
        sf = f.sub(lx, ly, a + 90.0)
        z = spot_ok(clear, sf, 0.0, 0.0, 300.0, 45.0, 120.0, f"promenade bed {block} {k}")
        if z is not None:
            planter_bed(sf, rng, 0.0, 0.0, z + PAVE_T, 560.0, 70.0)


def build_block(b, clear, rng, block, use, uses, pools):
    """One block by its use, then its promenade band. Returns True when the main use was built."""
    if use == "lake":
        ok = build_lake(b, clear, rng, block)
    elif use == "lakeside_restaurant":
        ok = build_restaurant(b, clear, rng, block, pools["restaurant"].pop(), shore_yaw(block, uses)) is not None
    elif use == "boathouse_club":
        ok = build_boathouse(b, clear, rng, block, pools["boathouse"].pop(), shore_yaw(block, uses)) is not None
    elif use == "lake_lofts":
        ok = build_lofts(b, clear, rng, block, pools["lofts"].pop(), shore_yaw(block, uses)) is not None
    elif use == "park":
        ok = build_park(b, clear, rng, block, pools["park"].pop())
    elif use == "parking":
        ok = build_parking(b, clear, rng, block, pools["garage"].pop()) is not None
    else:
        raise ValueError(f"unknown use {use!r} on {block}")
    if ok and use != "park":         # the park fills its block with its own walks and lawns
        band(b, clear, rng, block)
    return ok


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    pools = name_pools()
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        use = uses[block]
        rng = random.Random(OP.seed(block))
        local = Batch()
        before = dict(COUNT)
        try:
            ok = build_block(local, clear, rng, block, use, uses, pools)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(before)     # the log counts only what was kept
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if ok:
            batch.merge(local)
            bump(use)
        else:
            SKIPPED.append(f"{use} {block} (nothing fitted)")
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
