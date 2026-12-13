"""park_r3_cinema: parking fix on r3_cinema.py (job 315 of the office swarm).

Base: r3_cinema.py from main (job 197; fix job 263 applied). Only the parking block changed.

SWARM.md job table, row 315, word for word:
"| 315 | `park_r3_cinema` | Parking fix on r3_cinema.py (base: main): replace the standalone garage with a hangout plaza; see Parking | `cinx_` | `City/Ring3/Cinema` |  | open |"

SWARM.md, "Parking, beaches and channel mansions (300-324, Dec 13)", word for word:
"- **315 `park_r3_cinema`** (`r3_cinema.py`): **Replace it:** the `parking` block gets a hangout plaza (the
script's park builder plus seating clusters, a cafe or bar kiosk, shade and lights, utopia rule), no garage.
Base on main after fix 263."

SWARM.md top, Ryan's parking rule (Dec 13), word for word:
"One thing I am noticing is random parking structures way away from anything that would need it. No parking
downtown though. Parking has to be wise, not random... Oh, don't worry, up on the hill 3 miles away is a
parking structure." "A district script's `parking` use becomes a hangout plaza unless the district is a hub.
Jobs 300-317."

What this script is: r3_cinema.py from main with only its parking block changed: the `parking` use no
longer builds the four-deck open garage; it builds the script's own park (build_park: Starlight Garden,
cross paths, lawns, hedges, trees, benches, fountain, brass star plaques) as a hangout plaza, its
north-east quadrant lawn laid as a paved terrace instead, with hangout extras on the terrace -- a terrace
bar kiosk with an invented name (stone body, glass serving front, bottle shelves, brass-fascia canopy on
posts, lit sign band and soffit glow, stools), a pergola-shaded lounge cluster round a stone fire pit
(four benches facing the fire, rafters overhead, festoon lights), cafe tables with market umbrellas,
planter beds and topiary flanking the kiosk, terrace lamp posts with festoon strings round the terrace.
Every extra is checked clear before it is built and claimed; a kiosk or pergola spot with no ground, or
that is blocked, is tried at fallback spots and then skipped and logged, never forced. Everything else in
the district (grand cinemas, studio backlot, rooftop cinema, cafe row, film lofts, the park) is unchanged
from r3_cinema.py, and the garage builder is gone, so no garage is built on any block. On merge, move this
file over `r3_cinema.py` (the fix-job precedent, SWARM.md jobs 119-131) so the district has one builder;
until then running it after `r3_cinema.py` gives the same result, as both destroy only cinx_ actors first
and rebuild the district.

SWARM.md, "Ring 3: new districts (190-198)", word for word (the parts that bind this job):
"A third ring round ring 2, laid out in `outskirts_plan.py` (`COLS_RING3`, `ROWS_RING3`, `RING3_AVENUES`,
`RING3_CROSS_STREETS`, `DISTRICTS_RING3`) with themes in `district_plan.THEMES` and centres in
`district_plan.DISTRICTS`. Nobody has checked that the landscape reaches ring 3: where `clear.ground(x, y)`
finds nothing, or only water, skip that spot and log it (a district with nothing to stand on logs that and
ends cleanly). Every other rule of 112-118 holds: follow the ground, plinths from the lowest ground,
`SLOPE_*`, `EDGE_KEEP`, `outskirts_plan.seed(block)`, additions only, no people, no real brands, invented
names, no browns on facades."
"- **197 The Cinema Quarter (`cinema`):** grand cinemas with bulb-lit marquees, a studio backlot of facade set
streets behind a gate, a rooftop cinema with a screen and loungers, cinema cafe rows, film lofts."

What it builds (label prefix cinx_, folder City/Ring3/Cinema; engine shapes and existing materials only,
no new assets). The blocks are district_plan.theme_blocks("cinema"): A-D x S9-S10, eight 90 m blocks.
Each theme use gets at least one block (district_plan.THEMES["cinema"] shares, seeded shuffle so a
re-run gives the same district):
  grand_cinema x2:   a grand picture palace: tall finned facade, glass lobby with a lit interior, ticket
      booth, poster cases, a bulb-lit marquee canopy over the sidewalk and a vertical blade sign with the
      cinema's invented name in lit letters.
  studio_backlot x1: a walled studio lot behind a gate arch: two facing rows of false-front set facades
      (varied styles) with visible timber bracing on their backs, a central lane, light rigs and scaffold
      towers, a water tower in the corner.
  rooftop_cinema x1: a five-storey loft slab with industrial windows whose roof is an open-air cinema: a big
      screen wall, a projector hut, rows of loungers, a bar kiosk, festoon lights on poles, a planted edge.
  cinema_cafe_row x1: two-storey cafe units with awnings, lit shopfronts, outdoor tables with umbrellas,
      menu boards, planters and festoon lights.
  film_lofts x1:     a six-storey film loft block: big industrial grid windows (warm lit), balconies with
      dark rails, a ground-floor screening-lounge lobby with a sign, a roof terrace with a pergola.
  park x1:           Starlight Garden: cross paths, lawns, clipped hedges, trees, benches, a small fountain,
      brass star plaques along the main walk.
  parking x1 (job 315): no garage. The block gets the park above as a hangout plaza, its north-east
      quadrant lawn laid as a paved terrace with the kiosk, pergola lounge, cafe tables, planters, festoon
      lights and lamps described at the top of this file.
Every building sits on a stone plinth from under the lowest ground of its footprint to a base above the
highest, so nothing floats or sinks. Buildings stay EDGE_KEEP (15 m) inside the block line. A spot with no
ground, with water, or steeper than OP.SLOPE_BUILD is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with cinx_, and nothing else. It
  never moves, hides or deletes anything it did not make. Its "Removes" is nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after.
- Repeated parts are instanced (one InstancedStaticMeshComponent actor per part, mesh and material).
- No people, no real brands, invented names only, no browns on facades or furniture.

Run in the live editor (PC session only, after job 190 ring3_roads); Bridget moves this over
`r3_cinema.py` at merge (the way earlier fix jobs were handed in as `fix_<name>.py` copies):
    py "Scripts/park_r3_cinema.py"
Log: park_r3_cinema.txt next to this script.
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

P = "cinx_"
FOLDER = "City/Ring3/Cinema"
THEME = "cinema"

SF = "/Game/City/Storefronts/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "M_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_light": [SF + "M_SF_StoneLight", "/Game/City/RealBuildings/M_RBT_Limestone"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone", SF + "M_SF_StoneLight"],
    "render": ["/Game/City/RealBuildings/M_RBT_Render", SF + "M_SF_StoneLight"],
    "dark_stone": ["/Game/City/RealBuildings/M_RB_DarkStone", SF + "M_SF_BlackStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete", "/Game/City/Rooftops/M_Roof_Concrete"],
    "plinth": ["/Game/City/Plazas/M_PLZ_Stone", SF + "M_SF_Stone"],
    "plinth_cap": ["/Game/City/RealBuildings/M_RB_PathGranite", "/Game/City/Plazas/M_PLZ_White"],
    "marble": ["/Game/City/Plazas/M_PLZ_White", SF + "M_SF_StoneLight"],
    "glass": ["/Game/City/RealBuildings/M_RB_Glass", SF + "M_SF_Glass"],
    "shop_glass": [SF + "M_SF_Glass", "/Game/City/Shops/M_SHOP_Glass"],
    "lobby_glass": ["/Game/City/RealBuildings/M_RB_LobbyGlass", SF + "M_SF_Glass"],
    "warm_glass": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "M_SF_Glass"],
    "window_lit": ["/Game/City/Shops/M_SHOP_WarmGlass", SF + "M_SF_DimBlinds"],
    "window_dim": [SF + "M_SF_DimBlinds", SF + "M_SF_DimCurtain"],
    "window_dark": ["/Game/City/Rooftops/M_Roof_Glass", SF + "M_SF_GlassUpper"],
    "interior": [SF + "M_SF_InteriorFloor", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "int_dark": [SF + "M_SF_IntDark", SF + "M_SF_Black"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight",
                    "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "neon": [SF + "M_SF_TextNeon", "/Game/City/Signage/M_SGN_GlowWarm"],
    "glow_warm": ["/Game/City/Signage/M_SGN_GlowWarm", "/Game/City/RealBuildings/M_RB_Lantern"],
    "glow_white": ["/Game/City/Signage/M_SGN_GlowWhite", "/Game/City/RealBuildings/M_RB_DownlightDim"],
    "marquee_face": ["/Game/City/Signage/M_SGN_Panel", SF + "M_SF_StoneLight"],
    "screen": ["/Game/City/Rooftops/M_Roof_White", "/Game/City/Plazas/M_PLZ_White"],
    "black": [LX + "M_Lifex_Black", SF + "M_SF_Black"],
    "dark_metal": [SF + "M_SF_BlackMetal", "/Game/City/Shops/M_SHOP_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "M_SF_BrassGold"],
    "roof_dark": ["/Game/City/Rooftops/M_Roof_DarkMetal", "/Game/City/Rooftops/M_Roof_Black"],
    "roof_concrete": ["/Game/City/Rooftops/M_Roof_Concrete", "/Game/City/Plazas/M_PLZ_Concrete"],
    "awning_red": [SF + "M_SF_AwningRed", LX + "M_Lifex_AwningRed"],
    "awning_cream": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "awning_teal": [LX + "M_Lifex_AwningTeal", SF + "M_SF_AwningRed"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "M_SF_AwningTerra"],
    "pavers": [LX + "M_Lifex_PaverField", "/Game/City/RealBuildings/M_RB_Pavers"],
    "pavers_light": ["/Game/City/RealBuildings/M_RB_Pavers", LX + "M_Lifex_PaverField"],
    "shop_stone": ["/Game/City/Shops/M_SHOP_Stone", SF + "M_SF_Stone"],
    "lawn": ["/Game/Bay/ParkDetail/MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [LX + "M_Lifex_LeafA", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "leaf2": [LX + "M_Lifex_Leaf", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "shrub": ["/Game/City/Plazas/M_PLZ_Shrub", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "bark": [LX + "M_Lifex_Bark", "/Game/Bay/ParkDetail/MI_ParkX_BarkDark"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "M_SF_Stone"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "bench_wood": [LX + "M_Lifex_BenchWood"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "M_SF_StoneLight"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "timber_grey": ["/Game/City/Rooftops/M_Roof_Grey", "/Game/City/Plazas/M_PLZ_Concrete"],
}

CINEMA_NAMES = ["LUMEN PALACE", "THE SILVER REEL", "STARLIGHT GRAND", "THE GILDED REEL"]
STUDIO_NAMES = ["MERIDIAN BACKLOT"]
CAFE_NAMES = ["CAFFE LUMIERE", "REEL & RYE", "THE PROJECTOR ROOM", "TAKE FIVE CAFE"]
LOFT_NAMES = ["THE FILM LOFTS", "KINO HOUSE"]
PARK_NAMES = ["STARLIGHT GARDEN"]

# ================================================================== shared kit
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

RIM = 150.0
Z_STEP = 20.0
PLINTH_BELOW = 100.0

FLOOR = 400.0          # commercial floor to floor
LOFT_FLOOR = 360.0     # loft residential floor to floor


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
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


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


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
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "bulb", "neon", "water", "screen", "wire", "sign")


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

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ball(self, label, mk, x, y, z, r):
        if r < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, r / 50.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def rod(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        self.cyl(label, mk, x, y, z, length, r, yaw, pitch, roll)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def relabel(self, tag):
        """Prefix this block's sign and light labels so two blocks never share an actor label."""
        self.texts = [(tag + t[0],) + t[1:] for t in self.texts]
        self.lights = [(tag + li[0],) + li[1:] for li in self.lights]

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

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ball(self, label, mk, lx, ly, zc, r):
        x, y = self.world(lx, ly)
        self.b.ball(label, mk, x, y, self.oz + zc, r)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        # NOTE: order is size, rgb, yaw (Batch.text takes yaw, size, rgb instead).
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, lots, plinths
def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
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


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def pave_tiles(b, clear, f, x0, x1, y0, y1, mk="pavers", tile=300.0):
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
            pitch = math.degrees(math.atan2(pts["xp"] - pts["xm"], tx))
            roll = -math.degrees(math.atan2(pts["yp"] - pts["ym"], ty))
            zj = ((i * 7 + j * 13) % 5) * 0.12
            b.box(f"pave_{mk}", mk, wx, wy, pts["c"] - 11.0 + zj, tx + 4.0, ty + 4.0, 24.0, f.yaw, pitch, roll)
            n += 1
    bump("paving tiles", n)
    return n


def spot_ok(clear, f, lx, ly, hx, hy, h, what):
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
    r0 = 13.0 + h / 110.0
    f.cyl("tree_trunk", bark, lx, ly, z0 - 20.0, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", bark, lx, ly, z0 + h * 0.34 - 2.0, z0 + h * 0.55, r0 * 0.72)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-25.0, 25.0)
        ln = h * 0.30
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", bark, lx + dx, ly + dy, z0 + h * 0.52, ln, r0 * 0.38, yaw=a, pitch=-55.0)
    crown = h * 0.33
    for _ in range(9):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(0.15, 0.62) * crown
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        s = crown * rng.uniform(0.42, 0.62)
        f.ell("tree_crown", leaf, lx + dx, ly + dy, z0 + h * rng.uniform(0.62, 0.9),
              s, s * rng.uniform(0.85, 1.1), s * 0.72, yaw=a)
    f.ell("tree_crown", leaf, lx, ly, z0 + h * 0.93, crown * 0.55, crown * 0.55, crown * 0.42)
    if grate:
        f.box("tree_grate", "dark_metal", lx, ly, z0 - 1.0, z0 + 1.5, 150.0, 150.0)
    bump("trees")


def bench(f, lx, ly, z0, yaw):
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_back", "bench_wood", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 38.0, z0 + h - 40.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 42.0, z0 + h - 34.0, 8.0)
    f.box("lamp_head", "glow_warm", lx, ly, z0 + h - 34.0, z0 + h + 18.0, 30.0, 30.0)
    f.box("lamp_cap", "black", lx, ly, z0 + h + 18.0, z0 + h + 28.0, 34.0, 34.0)
    bump("lamps")


def cafe_set(f, rng, lx, ly, z0, umbrella="umbrella"):
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-10.0, 10.0)
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        cf = f.sub(cx, cy, a + 180.0, z0)
        cf.box("chair_seat", "black", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "black", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(lx, ly, a, 72.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 152.0, 212.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def awning(ff, u, width, z_top, mk, proj=150.0, slope=20.0):
    p = math.radians(slope)
    ln = proj / math.cos(p)
    ff.boxc("awning", mk, proj / 2.0, u, z_top - math.tan(p) * proj / 2.0, ln, width, 2.0, pitch=-slope)
    zf = z_top - math.tan(p) * proj
    ff.box("awning_valance", mk, proj, u, zf - 28.0, zf, 2.0, width)
    for s in (-1.0, 1.0):
        ff.boxc("awning_arm", "black", proj / 2.0, u + s * (width / 2.0 - 6.0),
                z_top - math.tan(p) * proj / 2.0 - 14.0, ln, 2.5, 2.5, pitch=-slope)


def poster_case(ff, u, z0, w=120.0, h=170.0):
    """A lit poster case on an unrotated frame whose frontage runs along x (out is -y)."""
    ff.box("poster_frame", "dark_metal", u, 2.0, z0, z0 + h, w + 12.0, 8.0)
    ff.box("poster_glow", "glow_warm", u, -1.0, z0 + 6.0, z0 + h - 6.0, w, 3.0)
    ff.box("poster_cap", "dark_metal", u, 2.0, z0 + h, z0 + h + 8.0, w + 16.0, 10.0)
    bump("poster cases")


def festoon(f, x0, y0, z0, x1, y1, z1, sag=60.0, step=150.0):
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    ln = math.hypot(dx, dy, dz)
    n = max(2, int(ln / step) + 1)
    px, py, pz = None, None, None
    for i in range(n):
        t = i / (n - 1.0)
        x = x0 + dx * t
        y = y0 + dy * t
        z = z0 + dz * t - sag * 4.0 * t * (1.0 - t)
        f.ball("fest_bulb", "bulb_warm", x - f.ox, y - f.oy, z - f.oz, 4.0)
        if px is not None:
            mx, my, mz = (px + x) / 2.0, (py + y) / 2.0, (pz + z) / 2.0
            seg = math.hypot(x - px, y - py, z - pz)
            yaw = math.degrees(math.atan2(y - py, x - px))
            # A z-axis cylinder needs ~90 degrees of pitch to lie along the span.
            pitch = 90.0 - math.degrees(math.atan2(z - pz, math.hypot(x - px, y - py)))
            f.b.cyl("fest_wire", "black", mx, my, mz, seg, 1.2, yaw, pitch, 0.0)
        px, py, pz = x, y, z
    bump("festoon bulbs", n)


def marquee_bulbs(f, lx, ly, zc, w, d, step=60.0, r=4.0):
    nx = max(2, int(w / step) + 1)
    ny = max(2, int(d / step) + 1)
    n = 0
    for i in range(nx):
        for j in [0, ny - 1]:
            f.ball("marq_bulb", "bulb_warm", lx - w / 2.0 + w * i / (nx - 1.0),
                   ly - d / 2.0 + d * j / max(1, ny - 1), zc, r)
            n += 1
    for j in range(1, ny - 1):
        for i in [0, nx - 1]:
            f.ball("marq_bulb", "bulb_warm", lx - w / 2.0 + w * i / max(1, nx - 1),
                   ly - d / 2.0 + d * j / (ny - 1.0), zc, r)
            n += 1
    bump("marquee bulbs", n)


# ================================================================== block use assignment
USES = (["grand_cinema"] * 2 + ["studio_backlot"] + ["rooftop_cinema"] + ["cinema_cafe_row"]
        + ["film_lofts"] + ["park"] + ["parking"])


def assign_uses(blocks):
    rng = random.Random(sum(OP.seed(b) for b in blocks) % (2 ** 31))
    order = sorted(blocks)
    rng.shuffle(order)
    uses = sorted(USES)
    rng.shuffle(uses)
    return dict(zip(order, uses))


# ================================================================== builders
def build_grand_cinema(b, clear, rng, block, name):
    """A grand picture palace: finned facade, lit lobby, ticket booth, bulb marquee, blade sign."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d, h = 5600.0, 4200.0, 1900.0
    yaw = 0.0 if rng.random() < 0.5 else 90.0
    # A few fallback spots: a single tree at the block centre must not kill a whole palace. Only
    # sideways or backward shifts, so the forecourt never slides past the block line.
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy + 800.0)]
    s = find_lot(clear, spots, w, d, h + 2600.0, yaw, f"{block} grand cinema {name}")
    if s is None:
        SKIPPED.append(block)
        return
    f = site_frame(b, s)
    plinth(f, s)
    # Auditorium mass behind, lower lobby front along local -y.
    f.box("hall_body", "stone_light", 0.0, 600.0, 0.0, 1500.0, w, d - 1200.0)
    f.box("hall_parapet", "stone", 0.0, 600.0, 1500.0, 1580.0, w + 40.0, d - 1200.0 + 40.0)
    # Upper block over the lobby, overlapping the hall (its top lands inside the parapet slab's band).
    f.box("front_block", "stone_light", 0.0, -d / 2.0 + 950.0, 800.0, 1560.0, w - 400.0, 1100.0)
    for i in range(9):  # vertical fins on the hall flanks
        lx = -w / 2.0 + 400.0 + (w - 800.0) * i / 8.0
        f.box("hall_fin", "dark_stone", lx, 600.0 + (d - 1200.0) / 2.0 - 60.0, 0.0, 1700.0, 60.0, 120.0)
        f.box("hall_fin", "dark_stone", lx, 600.0 - (d - 1200.0) / 2.0 + 60.0, 0.0, 1700.0, 60.0, 120.0)
    f.box("hall_crown", "glow_warm", 0.0, 600.0, 1700.0, 1760.0, w - 600.0, 60.0)
    # Lobby front: tall glass between stone piers, lit room behind.
    fw = w - 800.0
    f.box("lobby_room", "warm_glass", 0.0, -d / 2.0 + 500.0, 0.0, 700.0, fw, 900.0)
    f.box("lobby_floor", "interior", 0.0, -d / 2.0 + 500.0, -2.0, 2.0, fw, 900.0)
    f.box("lobby_ceiling", "soffit_glow", 0.0, -d / 2.0 + 500.0, 696.0, 702.0, fw, 900.0)
    f.light("lobby_light", 0.0, -d / 2.0 + 500.0, 600.0, 700.0, 2200.0)
    npiers = 7
    for i in range(npiers + 1):
        u = -fw / 2.0 + fw * i / npiers
        f.box("lobby_pier", "stone", u, -d / 2.0 + 60.0, 0.0, 800.0, 90.0, 120.0)
    f.box("lobby_fascia", "stone", 0.0, -d / 2.0 + 60.0, 800.0, 980.0, fw + 90.0, 120.0)
    f.box("lobby_glass", "lobby_glass", 0.0, -d / 2.0 + 60.0, 40.0, 780.0, fw - 90.0 * npiers / 3.0, 8.0)
    for i in range(3):  # doors
        u = -160.0 + i * 160.0
        f.box("lobby_door", "lobby_glass", u, -d / 2.0 + 58.0, 6.0, 420.0, 110.0, 3.0)
        f.box("door_pull", "brass", u + 30.0, -d / 2.0 + 55.0, 120.0, 220.0, 3.0, 4.0)
    # Poster cases along the lobby front.
    for i in range(4):
        u = -fw / 2.0 + 500.0 + i * ((fw - 1000.0) / 3.0)
        ff = f.sub(u, -d / 2.0 + 60.0, 0.0)
        poster_case(ff, 0.0, 60.0)
    # Marquee, forecourt, blade sign and ticket booth (fix 263a): their check boxes overlap each other
    # (the marquee band crosses the forecourt strip, the blade pole stands in the marquee, and the booth
    # stands in both), so claiming any one of them first made the next part's is_clear() reject this
    # cinema's own claim. Check every overlapping part first, queue the pieces that pass, and claim
    # their combined footprint once at the end of the section. All boxes are rotation-safe and centred
    # on the site (s["cx"], s["cy"]), not the block centre: the marquee, forecourt and booth are local
    # -y bands turned by the site yaw, so they stay on the building even at a fallback spot.
    mw, md = fw - 200.0, 520.0
    my = -d / 2.0 - 200.0
    mwx, mwy = rel(s["cx"], s["cy"], s["yaw"], 0.0, my)
    mbx0, mbx1, mby0, mby1 = rect_bounds(mwx, mwy, mw + 200.0, md + 300.0, s["yaw"])
    scx, scy = rel(s["cx"], s["cy"], s["yaw"], 0.0, -d / 2.0 - 1140.0)
    fx0, fx1, fy0, fy1 = rect_bounds(scx, scy, w + 2 * RIM, 2400.0, s["yaw"])
    # Blade sign tower: stands past the plinth edge in the marquee band, so probe its ground and stand
    # the pole on that. The blade is a wide panel parallel to the facade (text runs along it).
    bx = mw / 2.0 - 160.0
    wbx, wby = f.world(bx, my)
    blz = clear.ground(wbx, wby)
    # Rotation-aware box for the 900-long blade panel.
    bbx0, bbx1, bby0, bby1 = rect_bounds(wbx, wby, 1000.0, 200.0, s["yaw"])
    # Ticket booth in front of the lobby, stood on its own probed ground.
    twx, twy = f.world(0.0, -d / 2.0 - 620.0)
    gz0 = clear.ground(twx, twy)
    tbx0, tbx1, tby0, tby1 = rect_bounds(twx, twy, 600.0, 600.0, s["yaw"])
    # Every is_clear() for these four overlapping parts runs before any claim among them.
    marq_ok = clear.is_clear(mbx0, mbx1, mby0, mby1, s["base"], s["base"] + 1000.0, margin=50.0,
                             what=f"{block} marquee band")
    if not marq_ok:
        log(f"  {block}: marquee band blocked, hall only (no marquee)")
    fore = clear.is_clear(fx0, fx1, fy0, fy1, s["mn"] - PLINTH_BELOW, s["base"] + 1000.0, margin=50.0,
                          what=f"{block} cinema forecourt")
    if not fore:
        log(f"  {block}: forecourt blocked, hall only (no blade, booth or paving)")
    blade_ok = (fore and blz is not None
                and clear.is_clear(bbx0, bbx1, bby0, bby1, blz - 30.0,
                                   s["base"] + 2600.0, margin=10.0, what=f"{block} blade sign"))
    booth_ok = (fore and gz0 is not None
                and clear.is_clear(tbx0, tbx1, tby0, tby1, gz0 - 30.0, gz0 + 500.0, margin=10.0,
                                   what=f"{block} ticket booth"))
    if marq_ok:
        f.box("marq_slab", "dark_metal", 0.0, my, 560.0, 600.0, mw, md)
        f.box("marq_soffit", "glow_warm", 0.0, my, 556.0, 560.0, mw - 30.0, md - 30.0)
        f.box("marq_fascia", "marquee_face", 0.0, my - md / 2.0 + 2.0, 560.0, 720.0, mw, 6.0)
        f.text("marq_name", name, 0.0, my - md / 2.0 - 4.0, 640.0, 90.0, (255, 240, 210), -90.0)
        for sx in (-1.0, 1.0):  # side fascia boards with changeable letters
            f.box("marq_side", "marquee_face", sx * (mw / 2.0 - 2.0), my, 560.0, 680.0, 6.0, md)
            f.text("marq_side_txt", "NOW SHOWING", sx * (mw / 2.0 + 4.0), my, 620.0, 40.0, (255, 240, 210),
                   sx * 90.0)
        for sx in (-1.0, 1.0):
            # Inner hangers rise from the marquee slab to the lobby fascia behind it.
            f.cyl("marq_rod", "dark_metal", sx * (mw / 2.0 - 60.0), my + md / 2.0 - 60.0, 600.0, 980.0, 5.0)
            # Diagonal ties from the marquee's front corners back up to the fascia (a y-long tilt is a roll).
            tie_dy = (my + md / 2.0 - 60.0) - (my - md / 2.0 + 20.0)
            tie_dz = 950.0 - 600.0
            tie_ln = math.hypot(tie_dy, tie_dz)
            f.rod("marq_tie", "dark_metal", sx * (mw / 2.0 - 60.0), my - md / 2.0 + 20.0 + tie_dy / 2.0,
                  600.0 + tie_dz / 2.0, tie_ln, 4.0, yaw=0.0,
                  roll=math.degrees(math.atan2(tie_dz, tie_dy)))
        marquee_bulbs(f, 0.0, my, 552.0, mw - 40.0, md - 40.0)
        f.light("marq_light", 0.0, my, 500.0, 900.0, 2600.0)
    if blade_ok:
        # The pole passes through the marquee slab (where the marquee was built) at its corner.
        f.box("blade_pole", "dark_metal", bx, my, blz - f.oz, 2600.0, 60.0, 60.0)
        f.box("blade", "marquee_face", bx, my, 1500.0, 2500.0, 900.0, 90.0)
        f.text("blade_name", name, bx, my - 49.0, 2000.0, 95.0, (255, 214, 150), -90.0)
        f.text("blade_name_b", name, bx, my + 49.0, 2000.0, 95.0, (255, 214, 150), 90.0)
        # Bulb ring round the blade's top edge.
        marquee_bulbs(f, bx, my, 2500.0, 900.0, 90.0, step=110.0)
        f.box("blade_cap", "neon", bx, my, 2500.0, 2560.0, 920.0, 110.0)
    else:
        log(f"  {block}: blade sign spot not clear, skipped")
    if booth_ok:
        bf = f.sub(0.0, -d / 2.0 - 620.0, z=gz0 - f.oz)
        bf.box("booth", "shop_stone", 0.0, 0.0, 0.0, 260.0, 300.0, 200.0)
        bf.box("booth_glass", "shop_glass", 0.0, -102.0, 110.0, 240.0, 260.0, 4.0)
        bf.box("booth_roof", "dark_metal", 0.0, 0.0, 260.0, 290.0, 340.0, 240.0)
        bf.box("booth_sign", "neon", 0.0, -60.0, 290.0, 350.0, 200.0, 8.0)
        bf.text("booth_txt", "TICKETS", 0.0, -66.0, 320.0, 42.0, (255, 240, 210), -90.0)
        bump("ticket booths")
    elif fore:
        log(f"  {block}: ticket booth spot not clear, skipped")
    # Forecourt paving and lamps, only where the strip checked clear (tiles self-check anyway). Both
    # still run before the combined claim below, so the cinema's own claim cannot reject its own
    # paving tiles or lamp spots; each lamp spot keeps its own spot_ok() claim.
    if fore:
        pave_tiles(b, clear, f, -w / 2.0 - 1400.0, w / 2.0 + 1400.0, -d / 2.0 - 2380.0, -d / 2.0 - 20.0)
        for sx in (-1.0, 1.0):
            for j in range(3):
                lx = sx * (w / 2.0 + 900.0)
                ly = -d / 2.0 - 1200.0 + j * 500.0
                z = spot_ok(clear, f, lx, ly, 60.0, 60.0, 480.0, f"{block} forecourt lamp")
                if z is not None:
                    lamp_post(f, lx, ly, z - f.oz)
    # Claim the combined footprint of the overlapping parts that were built, once, after every check
    # above: the union of the marquee band, forecourt strip, blade sign and ticket booth boxes.
    claimed = []
    if marq_ok:
        claimed.append((mbx0, mbx1, mby0, mby1, s["base"], s["base"] + 1000.0))
    if fore:
        claimed.append((fx0, fx1, fy0, fy1, s["mn"] - PLINTH_BELOW, s["base"] + 1000.0))
    if blade_ok:
        claimed.append((bbx0, bbx1, bby0, bby1, blz - 30.0, s["base"] + 2600.0))
    if booth_ok:
        claimed.append((tbx0, tbx1, tby0, tby1, gz0 - 30.0, gz0 + 500.0))
    if claimed:
        clear.claim(min(p[0] for p in claimed), max(p[1] for p in claimed),
                    min(p[2] for p in claimed), max(p[3] for p in claimed),
                    min(p[4] for p in claimed), max(p[5] for p in claimed))
    claim_site(clear, s, 20.0)
    bump("grand cinemas")
    log(f"  {block}: grand cinema {name}")


def build_backlot(b, clear, rng, block, name):
    """A gated studio lot: gate arch, two facing set-facade rows with braced backs, lane, rigs."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d, h = 6000.0, 5600.0, 1800.0
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy - 800.0), (cx, cy + 800.0)]
    s = find_lot(clear, spots, w, d, h, 0.0, f"{block} backlot {name}")
    if s is None:
        SKIPPED.append(block)
        return
    f = site_frame(b, s)
    plinth(f, s)
    # Perimeter wall with a gate arch on the -y side.
    for sx in (-1.0, 1.0):
        f.box("lot_wall", "stone", sx * (w / 2.0 - 60.0), 0.0, 0.0, 320.0, 120.0, d)
    f.box("lot_wall_b", "stone", 0.0, d / 2.0 - 60.0, 0.0, 320.0, w, 120.0)
    for sx in (-1.0, 1.0):
        f.box("lot_wall_f", "stone", sx * (w / 4.0 + 450.0), -d / 2.0 + 60.0, 0.0, 320.0, w / 2.0 - 900.0, 120.0)
    for sx in (-1.0, 1.0):  # gate piers and arch
        f.box("gate_pier", "dark_stone", sx * 450.0, -d / 2.0 + 60.0, 0.0, 700.0, 120.0, 120.0)
        f.ball("gate_ball", "stone", sx * 450.0, -d / 2.0 + 60.0, 730.0, 45.0)
    f.box("gate_beam", "dark_stone", 0.0, -d / 2.0 + 60.0, 620.0, 700.0, 1020.0, 120.0)
    f.text("gate_name", name, 0.0, -d / 2.0 - 6.0, 660.0, 56.0, (255, 214, 150), -90.0)
    f.box("gate_sign", "neon", 0.0, -d / 2.0 + 2.0, 600.0, 616.0, 900.0, 6.0)
    # Two facing set streets along local x, fronts facing the lane (y = +-700).
    styles = [("render", "window_dark"), ("stone_light", "window_lit"), ("dark_stone", "window_dim"),
              ("limestone", "window_lit"), ("render", "window_dim")]
    for side in (-1.0, 1.0):
        lane_y = side * 700.0
        back_y = side * 1900.0
        x = -w / 2.0 + 700.0
        k = 0
        while x < w / 2.0 - 700.0:
            fw = rng.uniform(700.0, 1100.0)
            fh = rng.uniform(700.0, 1100.0)
            wall_mk, win_mk = styles[(k + (0 if side < 0 else 2)) % len(styles)]
            fx = x + fw / 2.0
            # False front: thin panel wall with windows, cornice, door.
            f.box("set_front", wall_mk, fx, lane_y + side * 20.0, 0.0, fh, fw, 40.0)
            f.box("set_cornice", "stone", fx, lane_y + side * 20.0, fh, fh + 40.0, fw + 30.0, 60.0)
            nw = max(1, int(fw / 260.0))
            for i in range(nw):
                u = fx - fw / 2.0 + 130.0 + (fw - 260.0) * i / max(1, nw - 1)
                # Set proud of the lane-side face so it reads, half-embedded in the panel.
                f.box("set_win", win_mk, u, lane_y - side * 3.0, 250.0, 550.0, 130.0, 6.0)
            f.box("set_door", "dark_metal", fx + fw / 4.0, lane_y - side * 3.0, 0.0, 320.0, 110.0, 6.0)
            # Braced back: posts and one diagonal strut each to a rear sill. The strut runs along
            # local y, so it tilts with roll (about the x axis): the back end sits lower.
            for px in (fx - fw / 2.0 + 60.0, fx + fw / 2.0 - 60.0):
                f.box("set_post", "timber_grey", px, (lane_y + back_y) / 2.0, 0.0, fh - 60.0, 24.0, 24.0)
                dy = abs(back_y - lane_y - side * 40.0)
                dz = fh - 120.0
                ln = math.hypot(dy, dz)
                my = (lane_y + side * 40.0 + back_y) / 2.0
                f.boxc("set_strut", "timber_grey", px, my, dz / 2.0 + 15.0, 14.0, ln, 14.0, yaw=0.0,
                       roll=-side * math.degrees(math.atan2(dz, dy)))
            f.box("set_sill", "timber_grey", fx, back_y, 0.0, 30.0, fw, 30.0)
            x += fw + rng.uniform(120.0, 300.0)
            k += 1
            bump("set facades")
    pave_tiles(b, clear, f, -w / 2.0 + 400.0, w / 2.0 - 400.0, -900.0, 900.0, mk="pavers_light")
    # Light rigs and scaffold towers along the lane.
    for i, lx in enumerate((-1800.0, 0.0, 1800.0)):
        for side in (-1.0, 1.0):
            ly = side * 1100.0
            f.cyl("rig_pole", "dark_metal", lx, ly, 0.0, 900.0, 8.0)
            f.box("rig_head", "glow_white", lx, ly - side * 30.0, 860.0, 940.0, 120.0, 40.0)
    # Two open scaffold towers (corner posts, rails, top frame) flanking the lane.
    for sx in (-1.0, 1.0):
        px = sx * (w / 2.0 - 500.0)
        py = -sx * 1500.0
        for ox in (-140.0, 140.0):
            for oy in (-140.0, 140.0):
                f.box("scaffold_post", "steel", px + ox, py + oy, 0.0, 1200.0, 16.0, 16.0)
        f.box("scaffold_top", "steel", px, py, 1200.0, 1230.0, 320.0, 320.0)
        for hz in (400.0, 800.0):
            f.box("scaffold_rail", "steel", px, py - 140.0, hz, hz + 12.0, 300.0, 12.0)
            f.box("scaffold_rail", "steel", px, py + 140.0, hz, hz + 12.0, 300.0, 12.0)
    # Water tower in the corner.
    f.box("wt_tank", "stone_light", w / 2.0 - 800.0, d / 2.0 - 800.0, 900.0, 1500.0, 500.0, 500.0)
    f.box("wt_roof", "roof_dark", w / 2.0 - 800.0, d / 2.0 - 800.0, 1500.0, 1620.0, 560.0, 560.0)
    for dx in (-180.0, 180.0):
        for dy in (-180.0, 180.0):
            f.box("wt_leg", "timber_grey", w / 2.0 - 800.0 + dx, d / 2.0 - 800.0 + dy, 0.0, 900.0, 30.0, 30.0)
    f.text("wt_name", "MERIDIAN", w / 2.0 - 800.0 + 256.0, d / 2.0 - 800.0, 1200.0, 60.0, (240, 240, 240),
           90.0)
    claim_site(clear, s, 20.0)
    log(f"  {block}: studio backlot {name}")


def build_rooftop(b, clear, rng, block, name):
    """A five-storey loft slab with an open-air cinema on its roof."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d = 4800.0, 3600.0
    decks = 5
    h = decks * LOFT_FLOOR + 500.0
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy - 800.0), (cx, cy + 800.0)]
    s = find_lot(clear, spots, w, d, h + 1200.0, 0.0, f"{block} rooftop cinema {name}")
    if s is None:
        SKIPPED.append(block)
        return
    f = site_frame(b, s)
    plinth(f, s)
    top = decks * LOFT_FLOOR
    for k in range(decks):
        z0 = k * LOFT_FLOOR
        f.box("slab", "concrete", 0.0, 0.0, z0, z0 + 40.0, w, d)
        # Window layout for this floor (fix 263b): the front/back walls are built round these openings
        # themselves -- a sill band below the panes, a header band above them and piers between them,
        # all in the same 60 cm wall plane -- instead of one solid wall through the panes, which hid
        # every window inside opaque render. The panes keep their original centres and size and now
        # sit in the openings, butted edge to edge by the masonry around them.
        nw = max(2, int(w / 420.0))
        win_w = 240.0
        win_xs = [-w / 2.0 + 300.0 + (w - 600.0) * i / max(1, nw - 1) for i in range(nw)]
        win_z0, win_z1 = z0 + 110.0, z0 + LOFT_FLOOR - 70.0
        wall_z0, wall_z1 = z0 + 40.0, z0 + LOFT_FLOOR
        for sx in (-1.0, 1.0):
            f.box("wall", "render", sx * (w / 2.0 - 30.0), 0.0, z0 + 40.0, z0 + LOFT_FLOOR, 60.0, d)
        for side in (-1.0, 1.0):
            wy = side * (d / 2.0 - 30.0)
            f.box("wall_sill", "render", 0.0, wy, wall_z0, win_z0, w, 60.0)
            f.box("wall_head", "render", 0.0, wy, win_z1, wall_z1, w, 60.0)
            pier_x0 = -w / 2.0
            for u in win_xs:
                pier_x1 = u - win_w / 2.0
                if pier_x1 - pier_x0 > 0.5:
                    f.box("wall_pier", "render", (pier_x0 + pier_x1) / 2.0, wy, win_z0, win_z1,
                          pier_x1 - pier_x0, 60.0)
                pier_x0 = u + win_w / 2.0
            if w / 2.0 - pier_x0 > 0.5:
                f.box("wall_pier", "render", (pier_x0 + w / 2.0) / 2.0, wy, win_z0, win_z1,
                      w / 2.0 - pier_x0, 60.0)
            # Dark room backing behind the glass so gaps between windows read as interior, not void.
            f.box("wall_back", "int_dark", 0.0, side * (d / 2.0 - 150.0), z0 + 40.0, z0 + LOFT_FLOOR,
                  w - 200.0, 20.0)
            for i, u in enumerate(win_xs):
                f.box("loft_win", "window_lit" if (i + k) % 3 else "window_dim",
                      u, wy, win_z0, win_z1, win_w, 8.0)
                if k > 0:
                    f.box("loft_rail", "dark_metal", u, side * (d / 2.0 + 40.0), z0 + 40.0, z0 + 150.0, 260.0, 6.0)
                    f.box("loft_deck", "concrete", u, side * (d / 2.0 + 70.0), z0 + 40.0, z0 + 60.0, 260.0, 140.0)
    # Ground lobby with the cinema name.
    f.box("lobby_room", "warm_glass", 0.0, -d / 2.0 + 400.0, 40.0, 380.0, w - 800.0, 700.0)
    f.box("lobby_sign", "neon", 0.0, -d / 2.0 + 40.0, 420.0, 480.0, w / 2.0, 8.0)
    f.text("lobby_name", name, 0.0, -d / 2.0 + 30.0, 450.0, 60.0, (255, 240, 210), -90.0)
    # Roof deck: screen wall at the +x end, loungers facing it.
    f.box("roof_deck", "roof_concrete", 0.0, 0.0, top, top + 30.0, w, d)
    f.box("roof_edge", "dark_metal", 0.0, d / 2.0 - 20.0, top + 30.0, top + 140.0, w, 12.0)
    f.box("roof_edge", "dark_metal", 0.0, -d / 2.0 + 20.0, top + 30.0, top + 140.0, w, 12.0)
    f.box("roof_edge", "dark_metal", -w / 2.0 + 20.0, 0.0, top + 30.0, top + 140.0, 12.0, d)
    sx0 = w / 2.0 - 500.0
    f.box("screen_wall", "screen", sx0, 0.0, top + 30.0, top + 930.0, 40.0, 2200.0)
    f.box("screen_frame", "dark_metal", sx0 + 30.0, 0.0, top + 30.0, top + 930.0, 30.0, 2280.0)
    for sz in (-1.0, 1.0):
        f.box("screen_leg", "dark_metal", sx0 + 50.0, sz * 900.0, top, top + 930.0, 60.0, 60.0)
    f.box("screen_glow", "glow_white", sx0 - 21.0, 0.0, top + 100.0, top + 860.0, 2.0, 2100.0)
    # Projector hut at the -x end.
    f.box("proj_hut", "dark_metal", -w / 2.0 + 500.0, 0.0, top + 30.0, top + 330.0, 400.0, 400.0)
    f.box("proj_glass", "glow_warm", -w / 2.0 + 500.0 + 202.0, 0.0, top + 150.0, top + 250.0, 4.0, 200.0)
    f.box("proj_beam", "glow_white", -w / 2.0 + 700.0, 0.0, top + 200.0, top + 260.0, 300.0, 60.0)
    # Lounger rows: seat plus tilted back, facing +x.
    for r in range(4):
        ly = -900.0 + r * 600.0
        for c in range(6):
            lx = -w / 2.0 + 1100.0 + c * 480.0
            f.box("lounge_seat", "dark_metal", lx, ly, top + 30.0, top + 75.0, 200.0, 90.0)
            f.boxc("lounge_back", "dark_metal", lx - 110.0, ly, top + 110.0, 200.0, 90.0, 45.0, pitch=-28.0)
            f.box("lounge_pad", "awning_teal", lx, ly, top + 75.0, top + 90.0, 190.0, 80.0)
    bump("roof loungers", 24)
    # Bar kiosk and festoon poles.
    f.box("kiosk", "shop_stone", -w / 2.0 + 500.0, -d / 2.0 + 500.0, top + 30.0, top + 330.0, 500.0, 300.0)
    f.box("kiosk_top", "dark_metal", -w / 2.0 + 500.0, -d / 2.0 + 500.0, top + 330.0, top + 360.0, 560.0, 360.0)
    f.text("kiosk_txt", "ROOFTOP BAR", -w / 2.0 + 500.0, -d / 2.0 + 500.0 - 156.0, top + 200.0, 44.0,
           (255, 240, 210), -90.0)
    f.light("roof_bar_light", -w / 2.0 + 500.0, -d / 2.0 + 500.0, top + 420.0, 500.0, 1500.0)
    poles = [(-w / 2.0 + 300.0, -d / 2.0 + 300.0), (-w / 2.0 + 300.0, d / 2.0 - 300.0),
             (w / 2.0 - 300.0, -d / 2.0 + 300.0), (w / 2.0 - 300.0, d / 2.0 - 300.0)]
    for px, py in poles:
        f.cyl("fest_pole", "dark_metal", px, py, top + 30.0, top + 430.0, 6.0)
    wx0, wy0 = f.world(poles[0][0], poles[0][1])
    wx1, wy1 = f.world(poles[1][0], poles[1][1])
    wx2, wy2 = f.world(poles[2][0], poles[2][1])
    wx3, wy3 = f.world(poles[3][0], poles[3][1])
    festoon(f, wx0, wy0, f.oz + top + 430.0, wx1, wy1, f.oz + top + 430.0)
    festoon(f, wx2, wy2, f.oz + top + 430.0, wx3, wy3, f.oz + top + 430.0)
    festoon(f, wx0, wy0, f.oz + top + 430.0, wx2, wy2, f.oz + top + 430.0)
    # Planted edge: planter boxes with clipped shrubs along both long roof edges.
    for i in range(6):
        lx = -w / 2.0 + 500.0 + i * ((w - 1000.0) / 5.0)
        for sy in (-1.0, 1.0):
            f.box("roof_planter", "planter", lx, sy * (d / 2.0 - 350.0), top + 30.0, top + 90.0, 200.0,
                  100.0)
            f.ell("roof_shrub", "shrub", lx, sy * (d / 2.0 - 350.0), top + 130.0, 80.0, 40.0, 40.0)
    claim_site(clear, s, 20.0)
    log(f"  {block}: rooftop cinema {name}")


def build_cafe_row(b, clear, rng, block, names):
    """Two-storey cafe units with awnings, lit shopfronts, terraces and festoon lights.

    The frontage runs along local x and faces -y (the terrace side); shop rooms reach +y into the row.
    """
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d = 6000.0, 3000.0
    h = 2 * FLOOR + 300.0
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy - 800.0), (cx, cy + 800.0)]
    s = find_lot(clear, spots, w, d, h, 0.0, f"{block} cafe row")
    if s is None:
        SKIPPED.append(block)
        return
    f = site_frame(b, s)
    plinth(f, s)
    # Row body: front face at y = -400, terrace in front of it.
    f.box("row_body", "render", 0.0, 400.0, 0.0, 2 * FLOOR, w, 1600.0)
    f.box("row_cornice", "stone_light", 0.0, 400.0, 2 * FLOOR, 2 * FLOOR + 60.0, w + 40.0, 1640.0)
    f.box("row_parapet", "render", 0.0, 400.0, 2 * FLOOR + 60.0, 2 * FLOOR + 220.0, w, 1600.0)
    nunits = 4
    uw = w / nunits
    for i in range(nunits):
        ux = -w / 2.0 + uw * (i + 0.5)
        amk = ["awning_red", "awning_cream", "awning_teal", "awning_red"][i % 4]
        # Ground shopfront on the front face (y = -400): riser, glass, lit room behind.
        f.box("cafe_riser", "dark_metal", ux, -400.0, 0.0, 60.0, uw - 120.0, 10.0)
        f.box("cafe_glass", "shop_glass", ux, -410.0, 60.0, 360.0, uw - 140.0, 3.0)
        f.box("cafe_room", "warm_glass", ux, -80.0, 0.0, 380.0, uw - 140.0, 620.0)
        f.box("cafe_floor", "interior", ux, -80.0, -2.0, 2.0, uw - 140.0, 640.0)
        f.box("cafe_ceiling", "soffit_glow", ux, -80.0, 376.0, 382.0, uw - 140.0, 640.0)
        nframes = max(2, int((uw - 140.0) / 220.0))
        for k in range(nframes + 1):
            u = ux - (uw - 140.0) / 2.0 + (uw - 140.0) * k / nframes
            f.box("cafe_mull", "dark_metal", u, -408.0, 60.0, 360.0, 7.0, 7.0)
        f.box("cafe_door", "lobby_glass", ux + uw / 2.0 - 340.0, -408.0, 6.0, 340.0, 110.0, 4.0)
        f.box("door_pull", "brass", ux + uw / 2.0 - 300.0, -404.0, 120.0, 220.0, 4.0, 3.0)
        # Sloped awning over the glass, projecting toward -y (a y-long panel tilts with roll).
        f.boxc("cafe_awning", amk, ux, -485.0, 383.0, uw - 200.0, 178.0, 2.0, roll=10.0)
        f.box("cafe_valance", amk, ux, -570.0, 339.0, 367.0, uw - 200.0, 2.0)
        f.box("cafe_sign_bg", "dark_metal", ux, -394.0, 430.0, 510.0, min(uw - 160.0, 560.0), 8.0)
        f.text("cafe_sign", names[i % len(names)], ux, -400.0, 470.0, 52.0, (255, 240, 210), -90.0)
        # Upper windows with sills and flower boxes on the front face.
        for k, u in enumerate((ux - (uw - 260.0) / 2.0, ux + (uw - 260.0) / 2.0)):
            f.box("up_win", "window_lit" if (i + k) % 2 else "window_dim", u, -400.0, FLOOR + 80.0,
                  FLOOR + 300.0, 150.0, 4.0)
            f.box("up_sill", "stone_light", u, -408.0, FLOOR + 64.0, FLOOR + 80.0, 190.0, 20.0)
            f.box("up_box", "planter", u, -414.0, FLOOR + 20.0, FLOOR + 60.0, 170.0, 24.0)
            f.ell("up_flower", "flower_red" if k % 2 else "flower_white", u, -414.0, FLOOR + 78.0, 60.0,
                  12.0, 10.0)
        # A-frame menu board and planter boxes at the unit's street edge.
        mbx = ux + uw / 2.0 - 80.0
        f.boxc("menu_a", "dark_metal", mbx, -700.0, 60.0, 90.0, 6.0, 120.0, roll=12.0)
        f.boxc("menu_b", "dark_metal", mbx, -686.0, 60.0, 90.0, 6.0, 120.0, roll=-12.0)
        f.boxc("menu_face", "marquee_face", mbx, -706.0, 72.0, 70.0, 2.0, 90.0, roll=12.0)
        for px in (ux - uw / 2.0 + 110.0, ux + uw / 2.0 - 110.0):
            f.box("cafe_planter", "planter", px, -620.0, 0.0, 45.0, 120.0, 60.0)
            f.ell("cafe_shrub", "shrub", px, -620.0, 75.0, 50.0, 25.0, 30.0)
        # Terrace tables in front.
        for t in range(2):
            tx = ux - uw / 4.0 + t * uw / 2.0
            tz = spot_ok(clear, f, tx, -950.0, 130.0, 130.0, 270.0, f"{block} cafe table")
            if tz is not None:
                cafe_set(f, rng, tx, -950.0, tz - f.oz)
    # Festoon poles along the terrace, each stood on its own probed ground.
    pole_tops = []
    for i in range(6):
        lx = -w / 2.0 + 300.0 + (w - 600.0) * i / 5.0
        wx, wy = f.world(lx, -1400.0)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        if not clear.is_clear(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz - 10.0, gz + 430.0,
                               margin=10.0, what=f"{block} festoon pole"):
            continue
        clear.claim(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz - 10.0, gz + 430.0)
        f.cyl("fest_pole", "dark_metal", lx, -1400.0, gz - f.oz, gz - f.oz + 430.0, 6.0)
        pole_tops.append((wx, wy, gz + 430.0))
    for i in range(len(pole_tops) - 1):
        festoon(f, pole_tops[i][0], pole_tops[i][1], pole_tops[i][2],
                pole_tops[i + 1][0], pole_tops[i + 1][1], pole_tops[i + 1][2])
    pave_tiles(b, clear, f, -w / 2.0 - 600.0, w / 2.0 + 600.0, -1600.0, -450.0)
    claim_site(clear, s, 20.0)
    bump("cafe rows")
    log(f"  {block}: cinema cafe row")


def build_lofts(b, clear, rng, block, name):
    """A six-storey film loft block: industrial grid windows, balconies, screening lobby, roof pergola."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d = 4200.0, 3200.0
    decks = 6
    h = decks * LOFT_FLOOR
    spots = [(cx, cy), (cx - 800.0, cy), (cx + 800.0, cy), (cx, cy - 800.0), (cx, cy + 800.0)]
    s = find_lot(clear, spots, w, d, h + 600.0, 0.0, f"{block} film lofts {name}")
    if s is None:
        SKIPPED.append(block)
        return
    f = site_frame(b, s)
    plinth(f, s)
    top = decks * LOFT_FLOOR
    f.box("loft_base", "dark_stone", 0.0, 0.0, 0.0, 120.0, w, d)
    for k in range(decks):
        z0 = k * LOFT_FLOOR + 120.0
        for sx in (-1.0, 1.0):
            f.box("loft_pier", "render", sx * (w / 2.0 - 40.0), 0.0, z0, z0 + LOFT_FLOOR, 80.0, d)
            f.box("loft_spandrel", "dark_stone", 0.0, sx * (d / 2.0 - 40.0), z0 + LOFT_FLOOR - 90.0,
                  z0 + LOFT_FLOOR, w, 80.0)
            # Dark room backing behind the front/back glass.
            f.box("loft_back", "int_dark", 0.0, sx * (d / 2.0 - 160.0), z0 + 30.0, z0 + LOFT_FLOOR - 90.0,
                  w - 200.0, 20.0)
        nw = 8
        for side in (-1.0, 1.0):
            for i in range(nw):
                u = -w / 2.0 + 350.0 + (w - 700.0) * i / (nw - 1.0)
                lit = "window_lit" if (i * 3 + k * 2) % 4 < 2 else "window_dim"
                f.box("loft_glass", lit, u, side * (d / 2.0 - 40.0), z0 + 30.0, z0 + LOFT_FLOOR - 110.0,
                      260.0, 6.0)
                f.box("loft_mull", "dark_metal", u, side * (d / 2.0 - 40.0), z0 + 30.0,
                      z0 + LOFT_FLOOR - 110.0, 8.0, 8.0)
                f.box("loft_mull", "dark_metal", u, side * (d / 2.0 - 40.0),
                      z0 + (LOFT_FLOOR - 80.0) / 2.0, z0 + (LOFT_FLOOR - 80.0) / 2.0 + 8.0, 260.0, 8.0)
                if k > 0:
                    f.box("loft_balco", "concrete", u, side * (d / 2.0 + 60.0), z0, z0 + 40.0, 300.0, 240.0)
                    for bi in range(7):
                        bu = u - 140.0 + 280.0 * bi / 6.0
                        f.box("loft_baluster", "dark_metal", bu, side * (d / 2.0 + 176.0), z0 + 40.0,
                              z0 + 140.0, 4.0, 4.0)
                    f.box("loft_rail", "dark_metal", u, side * (d / 2.0 + 176.0), z0 + 140.0, z0 + 150.0,
                          300.0, 8.0)
    # Ground screening-lounge lobby.
    f.box("screen_room", "warm_glass", 0.0, -d / 2.0 + 500.0, 120.0, 460.0, w - 700.0, 700.0)
    f.box("screen_sign_bg", "dark_metal", 0.0, -d / 2.0 + 40.0, 500.0, 590.0, 900.0, 10.0)
    f.text("screen_sign", name, 0.0, -d / 2.0 + 30.0, 545.0, 58.0, (255, 240, 210), -90.0)
    f.box("screen_door", "lobby_glass", -300.0, -d / 2.0 + 36.0, 126.0, 460.0, 200.0, 4.0)
    f.box("screen_door", "lobby_glass", 300.0, -d / 2.0 + 36.0, 126.0, 460.0, 200.0, 4.0)
    # Roof terrace with pergola and planters.
    f.box("roof_slab", "roof_concrete", 0.0, 0.0, top + 120.0, top + 150.0, w, d)
    f.box("roof_parapet", "render", 0.0, 0.0, top + 150.0, top + 260.0, w + 30.0, d + 30.0)
    for px in (-w / 4.0, w / 4.0):
        for pz in (-400.0, 400.0):
            f.box("perg_post", "dark_metal", px - 300.0, pz, top + 150.0, top + 450.0, 16.0, 16.0)
            f.box("perg_post", "dark_metal", px + 300.0, pz, top + 150.0, top + 450.0, 16.0, 16.0)
        for bxi in range(7):
            f.box("perg_beam", "dark_metal", px - 300.0 + bxi * 100.0, 0.0, top + 450.0, top + 470.0,
                  12.0, 900.0)
    for i in range(4):
        lx = -w / 2.0 + 500.0 + i * ((w - 1000.0) / 3.0)
        f.box("roof_planter", "planter", lx, d / 2.0 - 400.0, top + 150.0, top + 210.0, 220.0, 120.0)
        f.ell("roof_shrub", "shrub", lx, d / 2.0 - 400.0, top + 260.0, 90.0, 50.0, 50.0)
    claim_site(clear, s, 20.0)
    log(f"  {block}: film lofts {name}")


def build_park(b, clear, rng, block, name):
    """Starlight Garden: cross paths, lawns, hedges, trees, benches, fountain, star plaques."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d = 6000.0, 6000.0
    gs = sample_ground(clear, cx, cy, w, d)
    if gs is None:
        log(f"skip {block} park {name}: no ground")
        SKIPPED.append(block)
        return
    if gs[1] - gs[0] > OP.SLOPE_BUILD:
        log(f"skip {block} park {name}: ground varies more than {OP.SLOPE_BUILD:.0f} cm")
        SKIPPED.append(block)
        return
    mn, mx = gs
    base = mx + Z_STEP
    x0b, x1b, y0b, y1b = rect_bounds(cx, cy, w, d, 0.0)
    if not clear.is_clear(x0b, x1b, y0b, y1b, mn - PLINTH_BELOW, base + 900.0, margin=50.0,
                           what=f"{block} park {name}"):
        SKIPPED.append(block)
        return
    s = {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": 900.0, "yaw": 0.0}
    f = site_frame(b, s)
    # Lawn as ground-following grass tiles in the four quadrants (the cross stays clear for paths,
    # so no two surfaces overlap and flicker).
    pave_tiles(b, clear, f, -w / 2.0, -300.0, -d / 2.0, -300.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, 300.0, w / 2.0, -d / 2.0, -300.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, -w / 2.0, -300.0, 300.0, d / 2.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, 300.0, w / 2.0, 300.0, d / 2.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -300.0, 300.0)
    pave_tiles(b, clear, f, -300.0, 300.0, -d / 2.0, d / 2.0)

    def hedge_at(lx, ly, sx, sy):
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if gz is None:
            return
        if not clear.is_clear(wx - sx / 2.0, wx + sx / 2.0, wy - sy / 2.0, wy + sy / 2.0, gz - 10.0,
                               gz + 120.0, margin=10.0, what=f"{block} park hedge"):
            return
        clear.claim(wx - sx / 2.0, wx + sx / 2.0, wy - sy / 2.0, wy + sy / 2.0, gz - 10.0, gz + 120.0)
        f.box("hedge", "shrub", lx, ly, gz - f.oz - 10.0, gz - f.oz + 90.0, sx, sy)
        bump("hedges")
    # Hedges round the four lawns, each stood on its own probed ground: a path-side edge and an
    # outer edge per quadrant, so none sits on the paving.
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            hx, hy = qx * w / 4.0, qy * d / 4.0
            hedge_at(qx * 340.0, hy, 80.0, d / 2.0 - 500.0)
            hedge_at(qx * 2900.0, hy, 80.0, d / 2.0 - 500.0)
            hedge_at(hx, qy * 340.0, w / 2.0 - 500.0, 80.0)
            hedge_at(hx, qy * 2900.0, w / 2.0 - 500.0, 80.0)
    # Trees, benches, lamps on the lawns.
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            hx, hy = qx * w / 4.0, qy * d / 4.0
            tz = spot_ok(clear, f, hx, hy, 120.0, 120.0, 900.0, f"{block} park tree")
            if tz is not None:
                tree(f, rng, hx, hy, tz - f.oz, rng.uniform(600.0, 800.0),
                     leaf="leaf" if (qx + qy) > 0 else "leaf2")
            for off in (-700.0, 700.0):
                bz = spot_ok(clear, f, hx + off, hy + d / 4.0 - 500.0, 110.0, 60.0, 120.0,
                             f"{block} park bench")
                if bz is not None:
                    bench(f, hx + off, hy + d / 4.0 - 500.0, bz - f.oz, 180.0 if qy > 0 else 0.0)
            lz = spot_ok(clear, f, hx - 700.0, hy - d / 4.0 + 500.0, 60.0, 60.0, 480.0,
                         f"{block} park lamp")
            if lz is not None:
                lamp_post(f, hx - 700.0, hy - d / 4.0 + 500.0, lz - f.oz)
    # Central fountain, stood on its own probed ground.
    wcx, wcy = f.world(0.0, 0.0)
    cgz = clear.ground(wcx, wcy)
    if cgz is not None and clear.is_clear(wcx - 600.0, wcx + 600.0, wcy - 600.0, wcy + 600.0, cgz - 30.0,
                                          cgz + 560.0, margin=10.0, what=f"{block} park fountain"):
        clear.claim(wcx - 600.0, wcx + 600.0, wcy - 600.0, wcy + 600.0, cgz - 30.0, cgz + 560.0)
        cf = f.sub(0.0, 0.0, z=cgz - f.oz)
        cf.cyl("fount_base", "stone", 0.0, 0.0, -10.0, 90.0, 420.0)
        cf.cyl("fount_rim", "stone_light", 0.0, 0.0, 90.0, 140.0, 460.0)
        cf.cyl("fount_water", "water", 0.0, 0.0, 60.0, 92.0, 400.0)
        cf.cyl("fount_ped", "stone", 0.0, 0.0, 90.0, 260.0, 60.0)
        cf.cyl("fount_bowl", "stone_light", 0.0, 0.0, 260.0, 320.0, 180.0)
        cf.cyl("fount_jet", "water", 0.0, 0.0, 320.0, 520.0, 30.0)
        bump("fountains")
    else:
        log(f"  {block}: fountain spot not clear, skipped")
    # Brass star plaques along the main walk, each on its probed ground (clear of the fountain).
    nstars = 0
    for i in range(-4, 5):
        sx = i * 600.0 + 200.0
        if abs(sx) < 700.0:
            continue
        wx, wy = f.world(sx, 0.0)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        b.box("star", "brass", wx, wy, gz + 3.0, 110.0, 110.0, 5.0)
        nstars += 1
    bump("star plaques", nstars)
    # Park sign, stood on its own probed ground.
    wsx, wsy = f.world(-w / 2.0 + 200.0, -500.0)
    sgz = clear.ground(wsx, wsy)
    if sgz is not None and clear.is_clear(wsx - 400.0, wsx + 400.0, wsy - 100.0, wsy + 100.0, sgz - 10.0,
                                          sgz + 420.0, margin=10.0, what=f"{block} park sign"):
        clear.claim(wsx - 400.0, wsx + 400.0, wsy - 100.0, wsy + 100.0, sgz - 10.0, sgz + 420.0)
        sf = f.sub(-w / 2.0 + 200.0, -500.0, z=sgz - f.oz)
        sf.box("park_sign_bg", "dark_stone", 0.0, 0.0, 240.0, 380.0, 700.0, 30.0)
        sf.text("park_sign", name, 0.0, 18.0, 310.0, 64.0, (255, 240, 210), 90.0)
    claim_site(clear, s, 20.0)
    log(f"  {block}: park {name}")


def build_parking(b, clear, rng, block):
    """Starlight Terrace (job 315): no garage. The block gets the Starlight Garden park as a hangout
    plaza: cross paths, lawns in three quadrants, hedges, trees, benches, fountain, star plaques. The
    north-east quadrant lawn is laid as a paved terrace instead, with a terrace bar kiosk, a
    pergola-shaded lounge cluster round a fire pit, cafe tables with umbrellas, planter beds, topiary,
    terrace lamps and festoon strings."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, d = 6000.0, 6000.0
    gs = sample_ground(clear, cx, cy, w, d)
    if gs is None:
        log(f"skip {block} hangout plaza: no ground")
        SKIPPED.append(block)
        return
    if gs[1] - gs[0] > OP.SLOPE_BUILD:
        log(f"skip {block} hangout plaza: ground varies more than {OP.SLOPE_BUILD:.0f} cm")
        SKIPPED.append(block)
        return
    mn, mx = gs
    base = mx + Z_STEP
    x0b, x1b, y0b, y1b = rect_bounds(cx, cy, w, d, 0.0)
    if not clear.is_clear(x0b, x1b, y0b, y1b, mn - PLINTH_BELOW, base + 900.0, margin=50.0,
                           what=f"{block} hangout plaza"):
        SKIPPED.append(block)
        return
    s = {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": 900.0, "yaw": 0.0}
    f = site_frame(b, s)
    # Lawns as ground-following grass tiles in three quadrants; the north-east quadrant is a paved
    # terrace instead (the cross stays clear for paths, so no two surfaces overlap and flicker).
    pave_tiles(b, clear, f, -w / 2.0, -300.0, -d / 2.0, -300.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, 300.0, w / 2.0, -d / 2.0, -300.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, -w / 2.0, -300.0, 300.0, d / 2.0, mk="lawn", tile=400.0)
    pave_tiles(b, clear, f, 300.0, w / 2.0, 300.0, d / 2.0)
    pave_tiles(b, clear, f, -w / 2.0, w / 2.0, -300.0, 300.0)
    pave_tiles(b, clear, f, -300.0, 300.0, -d / 2.0, d / 2.0)

    def hedge_at(lx, ly, sx, sy):
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if gz is None:
            return
        if not clear.is_clear(wx - sx / 2.0, wx + sx / 2.0, wy - sy / 2.0, wy + sy / 2.0, gz - 10.0,
                               gz + 120.0, margin=10.0, what=f"{block} plaza hedge"):
            return
        clear.claim(wx - sx / 2.0, wx + sx / 2.0, wy - sy / 2.0, wy + sy / 2.0, gz - 10.0, gz + 120.0)
        f.box("hedge", "shrub", lx, ly, gz - f.oz - 10.0, gz - f.oz + 90.0, sx, sy)
        bump("hedges")
    # Hedges round the lawns and the terrace, each stood on its own probed ground.
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            hx, hy = qx * w / 4.0, qy * d / 4.0
            hedge_at(qx * 340.0, hy, 80.0, d / 2.0 - 500.0)
            hedge_at(qx * 2900.0, hy, 80.0, d / 2.0 - 500.0)
            hedge_at(hx, qy * 340.0, w / 2.0 - 500.0, 80.0)
            hedge_at(hx, qy * 2900.0, w / 2.0 - 500.0, 80.0)
    # Trees, benches, lamps on the lawns (the terrace quadrant has its own furniture below).
    for qx in (-1.0, 1.0):
        for qy in (-1.0, 1.0):
            if qx > 0.0 and qy > 0.0:
                continue
            hx, hy = qx * w / 4.0, qy * d / 4.0
            tz = spot_ok(clear, f, hx, hy, 120.0, 120.0, 900.0, f"{block} plaza tree")
            if tz is not None:
                tree(f, rng, hx, hy, tz - f.oz, rng.uniform(600.0, 800.0),
                     leaf="leaf" if (qx + qy) > 0 else "leaf2")
            for off in (-700.0, 700.0):
                bz = spot_ok(clear, f, hx + off, hy + d / 4.0 - 500.0, 110.0, 60.0, 120.0,
                             f"{block} plaza bench")
                if bz is not None:
                    bench(f, hx + off, hy + d / 4.0 - 500.0, bz - f.oz, 180.0 if qy > 0 else 0.0)
            lz = spot_ok(clear, f, hx - 700.0, hy - d / 4.0 + 500.0, 60.0, 60.0, 480.0,
                         f"{block} plaza lamp")
            if lz is not None:
                lamp_post(f, hx - 700.0, hy - d / 4.0 + 500.0, lz - f.oz)
    # Central fountain, stood on its own probed ground.
    wcx, wcy = f.world(0.0, 0.0)
    cgz = clear.ground(wcx, wcy)
    if cgz is not None and clear.is_clear(wcx - 600.0, wcx + 600.0, wcy - 600.0, wcy + 600.0, cgz - 30.0,
                                          cgz + 560.0, margin=10.0, what=f"{block} plaza fountain"):
        clear.claim(wcx - 600.0, wcx + 600.0, wcy - 600.0, wcy + 600.0, cgz - 30.0, cgz + 560.0)
        cf = f.sub(0.0, 0.0, z=cgz - f.oz)
        cf.cyl("fount_base", "stone", 0.0, 0.0, -10.0, 90.0, 420.0)
        cf.cyl("fount_rim", "stone_light", 0.0, 0.0, 90.0, 140.0, 460.0)
        cf.cyl("fount_water", "water", 0.0, 0.0, 60.0, 92.0, 400.0)
        cf.cyl("fount_ped", "stone", 0.0, 0.0, 90.0, 260.0, 60.0)
        cf.cyl("fount_bowl", "stone_light", 0.0, 0.0, 260.0, 320.0, 180.0)
        cf.cyl("fount_jet", "water", 0.0, 0.0, 320.0, 520.0, 30.0)
        bump("fountains")
    else:
        log(f"  {block}: fountain spot not clear, skipped")
    # Terrace bar kiosk on the terrace's north edge, facing the terrace. A deep stone pad skirts
    # uneven ground; the whole kiosk (plus stool room in front) is checked and claimed first.
    kname = "REEL & RYE"
    kiosk = None
    for kx, ky in ((1500.0, 2350.0), (900.0, 2350.0), (2100.0, 2350.0), (1500.0, 1900.0)):
        kwx, kwy = f.world(kx, ky)
        kgs = sample_ground(clear, kwx, kwy, 640.0, 580.0)
        if kgs is None or kgs[1] - kgs[0] > 25.0:
            continue
        if not clear.is_clear(kwx - 320.0, kwx + 320.0, kwy - 360.0, kwy + 220.0, kgs[0] - 30.0,
                              kgs[1] + 620.0, margin=10.0, what=f"{block} terrace kiosk"):
            continue
        clear.claim(kwx - 320.0, kwx + 320.0, kwy - 360.0, kwy + 220.0, kgs[0] - 30.0, kgs[1] + 620.0)
        kiosk = (kx, ky, kgs[1])
        break
    if kiosk is None:
        log(f"  {block}: terrace kiosk spot not clear, skipped")
    else:
        kx, ky, kgz = kiosk
        kf = f.sub(kx, ky, 0.0, kgz - f.oz)
        kf.box("kiosk_pad", "plinth", 0.0, 0.0, -30.0, 2.0, 640.0, 440.0)
        kf.box("kiosk_body", "shop_stone", 0.0, 120.0, 2.0, 240.0, 500.0, 120.0)
        kf.box("kiosk_room", "warm_glass", 0.0, -20.0, 40.0, 220.0, 420.0, 160.0)
        kf.box("kiosk_back", "int_dark", 0.0, 56.0, 40.0, 220.0, 420.0, 12.0)
        kf.box("kiosk_counter", "marble", 0.0, -130.0, 232.0, 244.0, 540.0, 60.0)
        kf.box("kiosk_front", "shop_glass", 0.0, -104.0, 60.0, 228.0, 440.0, 4.0)
        for sz in (120.0, 180.0):
            kf.box("kiosk_shelf", "dark_metal", 0.0, -20.0, sz - 2.0, sz + 2.0, 400.0, 24.0)
            for i in range(8):
                kf.box("kiosk_bottle", "neon" if i % 2 else "glow_warm", -175.0 + i * 50.0, -20.0,
                       sz + 2.0, sz + 28.0, 9.0, 9.0)
        bump("kiosk bottles", 16)
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                kf.cyl("kiosk_post", "dark_metal", sx * 290.0, sy * 190.0, 2.0, 560.0, 6.0)
        kf.box("kiosk_roof", "dark_metal", 0.0, 0.0, 560.0, 582.0, 660.0, 460.0)
        kf.box("kiosk_soffit", "soffit_glow", 0.0, 0.0, 556.0, 560.0, 620.0, 420.0)
        kf.box("kiosk_fascia", "brass", 0.0, -228.0, 560.0, 600.0, 660.0, 4.0)
        kf.box("kiosk_sign", "neon", 0.0, -232.0, 500.0, 544.0, 480.0, 4.0)
        kf.text("kiosk_name", kname, 0.0, -236.0, 522.0, 44.0, (255, 240, 210), -90.0)
        kf.light("kiosk_light", 0.0, -60.0, 500.0, 600.0, 1600.0)
        for i in range(3):
            kf.cyl("stool_seat", "black", -160.0 + i * 160.0, -300.0, 66.0, 74.0, 22.0)
            kf.cyl("stool_stem", "black", -160.0 + i * 160.0, -300.0, 2.0, 66.0, 3.0)
        bump("terrace kiosks")
    # Pergola-shaded lounge cluster round a fire pit. Each post stands on its own probed ground up
    # to a common top; the whole cluster is checked first and claimed after it is built.
    perg = None
    for px, py in ((1500.0, 1000.0), (900.0, 1000.0), (2100.0, 1000.0)):
        pwx, pwy = f.world(px, py)
        pgs = sample_ground(clear, pwx, pwy, 1100.0, 900.0)
        if pgs is None or pgs[1] - pgs[0] > 50.0:
            continue
        if not clear.is_clear(pwx - 550.0, pwx + 550.0, pwy - 450.0, pwy + 450.0, pgs[0] - 20.0,
                              pgs[1] + 500.0, margin=10.0, what=f"{block} pergola lounge"):
            continue
        perg = (px, py, pgs[1])
        break
    if perg is None:
        log(f"  {block}: pergola lounge spot not clear, skipped")
    else:
        px, py, pgz = perg
        posts = {}
        posts_ok = True
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                wx, wy = f.world(px + sx * 450.0, py + sy * 350.0)
                gz = clear.ground(wx, wy)
                if gz is None or clear.blocked_by(wx - 30.0, wx + 30.0, wy - 30.0, wy + 30.0,
                                                  gz - 10.0, gz + 400.0, margin=10.0) is not None:
                    posts_ok = False
                    break
                posts[(sx, sy)] = gz
            if not posts_ok:
                break
        if not posts_ok or len(posts) < 4:
            log(f"  {block}: pergola post spot not clear, skipped")
        else:
            for (sx, sy), gz in posts.items():
                wx, wy = f.world(px + sx * 450.0, py + sy * 350.0)
                clear.claim(wx - 30.0, wx + 30.0, wy - 30.0, wy + 30.0, gz - 10.0, gz + 400.0)
            ptop = max(posts.values())
            pf = f.sub(px, py, 0.0, ptop - f.oz)
            for (sx, sy), gz in posts.items():
                pf.box("perg_post", "dark_metal", sx * 450.0, sy * 350.0, gz - ptop - 10.0,
                       380.0, 16.0, 16.0)
            for i in range(9):
                pf.box("perg_beam", "dark_metal", -450.0 + i * 112.5, 0.0, 380.0, 392.0, 12.0, 780.0)
            for sy in (-1.0, 1.0):
                pf.box("perg_rail", "dark_metal", 0.0, sy * 350.0, 340.0, 352.0, 940.0, 12.0)
            wfx, wfy = f.world(px, py)
            fgz = clear.ground(wfx, wfy)
            if fgz is not None and clear.is_clear(wfx - 130.0, wfx + 130.0, wfy - 130.0, wfy + 130.0,
                                                  fgz - 10.0, fgz + 120.0, margin=10.0,
                                                  what=f"{block} fire pit"):
                clear.claim(wfx - 130.0, wfx + 130.0, wfy - 130.0, wfy + 130.0, fgz - 10.0, fgz + 120.0)
                ff = f.sub(px, py, 0.0, fgz - f.oz)
                ff.cyl("fire_ring", "stone", 0.0, 0.0, -10.0, 55.0, 120.0)
                ff.cyl("fire_coals", "int_dark", 0.0, 0.0, 10.0, 32.0, 100.0)
                ff.cyl("fire_glow", "glow_warm", 0.0, 0.0, 32.0, 58.0, 85.0)
                ff.light("fire_light", 0.0, 0.0, 150.0, 700.0, 1400.0, (255, 170, 90))
                bump("fire pits")
            for k in range(4):
                a = math.radians(k * 90.0 + 45.0)
                bxl, byl = px + 480.0 * math.cos(a), py + 480.0 * math.sin(a)
                yaw = math.degrees(math.atan2(-(py - byl), -(px - bxl)))
                bz = spot_ok(clear, f, bxl, byl, 110.0, 60.0, 120.0, f"{block} fire bench")
                if bz is not None:
                    bench(f, bxl, byl, bz - f.oz, yaw)
            ax, ay = pf.world(-450.0, -350.0)
            ex, ey = pf.world(450.0, 350.0)
            festoon(f, ax, ay, ptop + 380.0, ex, ey, ptop + 380.0)
            pwx, pwy = f.world(px, py)
            clear.claim(pwx - 550.0, pwx + 550.0, pwy - 450.0, pwy + 450.0, pgz - 20.0, pgz + 500.0)
            bump("pergola lounges")
    # Cafe tables with umbrellas on the terrace.
    for tx, ty in ((650.0, 1750.0), (2350.0, 1750.0)):
        tz = spot_ok(clear, f, tx, ty, 130.0, 130.0, 270.0, f"{block} terrace table")
        if tz is not None:
            cafe_set(f, rng, tx, ty, tz - f.oz)
    # Planter beds along the terrace's south edge, each on its own probed ground.
    for plx in (950.0, 2050.0):
        wx, wy = f.world(plx, 450.0)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        if not clear.is_clear(wx - 310.0, wx + 310.0, wy - 50.0, wy + 50.0, gz - 10.0, gz + 120.0,
                              margin=10.0, what=f"{block} terrace planter"):
            log(f"  {block}: terrace planter spot not clear, skipped")
            continue
        clear.claim(wx - 310.0, wx + 310.0, wy - 50.0, wy + 50.0, gz - 10.0, gz + 120.0)
        f.box("terr_planter", "planter", plx, 450.0, gz - f.oz - 2.0, gz - f.oz + 45.0, 600.0, 80.0)
        for i in range(8):
            f.ell("terr_shrub", "shrub", plx - 262.0 + i * 75.0, 450.0, gz - f.oz + 72.0, 38.0, 28.0, 34.0)
            if i % 2 == 0:
                f.ell("terr_bloom", "flower_red" if i % 4 == 0 else "flower_white",
                      plx - 244.0 + i * 75.0, 450.0 - 26.0, gz - f.oz + 52.0, 14.0, 12.0, 8.0)
        bump("planter beds")
    # Clipped topiary balls flanking the kiosk front.
    for lx, ly in ((1050.0, 2050.0), (1950.0, 2050.0)):
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        if not clear.is_clear(wx - 60.0, wx + 60.0, wy - 60.0, wy + 60.0, gz - 10.0, gz + 280.0,
                              margin=10.0, what=f"{block} terrace topiary"):
            log(f"  {block}: terrace topiary spot not clear, skipped")
            continue
        clear.claim(wx - 60.0, wx + 60.0, wy - 60.0, wy + 60.0, gz - 10.0, gz + 280.0)
        f.box("top_base", "planter", lx, ly, gz - f.oz - 2.0, gz - f.oz + 12.0, 96.0, 96.0)
        f.box("top_body", "planter", lx, ly, gz - f.oz + 12.0, gz - f.oz + 72.0, 80.0, 80.0)
        f.cyl("top_stem", "bark", lx, ly, gz - f.oz + 72.0, gz - f.oz + 120.0, 3.0)
        f.ell("top_ball", "shrub", lx, ly, gz - f.oz + 168.0, 50.0, 50.0, 55.0)
        f.ell("top_ball", "shrub", lx, ly, gz - f.oz + 248.0, 34.0, 34.0, 36.0)
        bump("topiaries")
    # Terrace lamp posts.
    for lx, ly in ((450.0, 1100.0), (2550.0, 1100.0)):
        lz = spot_ok(clear, f, lx, ly, 60.0, 60.0, 480.0, f"{block} terrace lamp")
        if lz is not None:
            lamp_post(f, lx, ly, lz - f.oz)
    # Festoon poles at the terrace corners, each stood on its own probed ground, with strings round
    # the terrace.
    pole_tops = []
    for lx, ly in ((500.0, 500.0), (2500.0, 500.0), (500.0, 2700.0), (2500.0, 2700.0)):
        wx, wy = f.world(lx, ly)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        if not clear.is_clear(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz - 10.0, gz + 430.0,
                              margin=10.0, what=f"{block} terrace festoon pole"):
            continue
        clear.claim(wx - 40.0, wx + 40.0, wy - 40.0, wy + 40.0, gz - 10.0, gz + 430.0)
        f.cyl("fest_pole", "dark_metal", lx, ly, gz - f.oz, gz - f.oz + 430.0, 6.0)
        pole_tops.append((wx, wy, gz + 430.0))
    if len(pole_tops) == 4:
        for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
            festoon(f, pole_tops[i][0], pole_tops[i][1], pole_tops[i][2],
                    pole_tops[j][0], pole_tops[j][1], pole_tops[j][2])
    else:
        log(f"  {block}: {4 - len(pole_tops)} terrace festoon poles skipped")
    # Brass star plaques along the main walk, each on its probed ground (clear of the fountain).
    nstars = 0
    for i in range(-4, 5):
        sx = i * 600.0 + 200.0
        if abs(sx) < 700.0:
            continue
        wx, wy = f.world(sx, 0.0)
        gz = clear.ground(wx, wy)
        if gz is None:
            continue
        b.box("star", "brass", wx, wy, gz + 3.0, 110.0, 110.0, 5.0)
        nstars += 1
    bump("star plaques", nstars)
    # Plaza sign, stood on its own probed ground.
    wsx, wsy = f.world(-w / 2.0 + 200.0, -500.0)
    sgz = clear.ground(wsx, wsy)
    if sgz is not None and clear.is_clear(wsx - 400.0, wsx + 400.0, wsy - 100.0, wsy + 100.0, sgz - 10.0,
                                          sgz + 420.0, margin=10.0, what=f"{block} plaza sign"):
        clear.claim(wsx - 400.0, wsx + 400.0, wsy - 100.0, wsy + 100.0, sgz - 10.0, sgz + 420.0)
        sf = f.sub(-w / 2.0 + 200.0, -500.0, z=sgz - f.oz)
        sf.box("plaza_sign_bg", "dark_stone", 0.0, 0.0, 240.0, 380.0, 700.0, 30.0)
        sf.text("plaza_sign", PARK_NAMES[0], 0.0, 18.0, 310.0, 64.0, (255, 240, 210), 90.0)
    claim_site(clear, s, 20.0)
    log(f"  {block}: hangout plaza (no garage)")


# ================================================================== main
def main():
    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    removed = 0
    for a in ea.get_all_level_actors():
        try:
            if a.get_actor_label().startswith(P):
                ea.destroy_actor(a)
                removed += 1
        except Exception:  # noqa: BLE001
            continue
    log(f"removed {removed} old {P}* actors")

    master = Batch()
    blocks = DP.theme_blocks(THEME)
    log(f"cinema blocks: {', '.join(sorted(blocks))}")
    uses = assign_uses(blocks)
    for bname in sorted(uses):
        log(f"  {bname}: {uses[bname]}")
    rng = random.Random(197)
    name_i = {"grand": 0, "loft": 0}

    for bname in sorted(blocks):
        use = uses[bname]
        bb = Batch()
        try:
            if use == "grand_cinema":
                nm = CINEMA_NAMES[name_i["grand"] % len(CINEMA_NAMES)]
                name_i["grand"] += 1
                build_grand_cinema(bb, clear, rng, bname, nm)
            elif use == "studio_backlot":
                build_backlot(bb, clear, rng, bname, STUDIO_NAMES[0])
            elif use == "rooftop_cinema":
                build_rooftop(bb, clear, rng, bname, "STARLIGHT ROOFTOP")
            elif use == "cinema_cafe_row":
                build_cafe_row(bb, clear, rng, bname, CAFE_NAMES)
            elif use == "film_lofts":
                nm = LOFT_NAMES[name_i["loft"] % len(LOFT_NAMES)]
                name_i["loft"] += 1
                build_lofts(bb, clear, rng, bname, nm)
            elif use == "park":
                build_park(bb, clear, rng, bname, PARK_NAMES[0])
            elif use == "parking":
                build_parking(bb, clear, rng, bname)
        except Exception as e:  # noqa: BLE001
            log(f"ERROR building {bname} ({use}): {e}\n{traceback.format_exc()}")
            SKIPPED.append(f"{bname} ({use}): {e}")
            continue
        if bb.count() or bb.texts or bb.lights:
            bb.relabel(bname + "_")
            master.merge(bb)
        else:
            log(f"  {bname}: nothing built (skipped)")
    master.flush()
    log(f"done. counts: {COUNT}; skipped: {SKIPPED or 'none'}")


try:
    main()
except Exception:  # noqa: BLE001
    log("FATAL:\n" + traceback.format_exc())
finally:
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
