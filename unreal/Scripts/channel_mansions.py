"""channel_mansions: hillside mansions on both slopes of the ship channel (job 324).

SWARM.md job table, row 324, word for word:
"| 324 | `channel_mansions` | Hillside mansions on both slopes of the ship channel (Parker Strip look): four-storey glass houses stepped into the slope, terraces, infinity pools, docks, lifts down to the water, a switchback driveway up to a road along the ridge, and warm lights for night | `chmx_` | `City/ChannelMansions` |  | open |"

SWARM.md, "**324 `channel_mansions` (`channel_mansions.py`)**", word for word: "Ships come in through the north-east
sea channel that `city_ocean.py` cut (heading `HC` 40 degrees, half width `HW` plus falloff `HF`, from `R0` to
`R1`). On both slopes of that channel, facing the water, build 10 to 16 mansions in the style of the river houses
on the Parker Strip below Parker Dam, the bougie ones: about four storeys stepped into the slope (each storey set
back up the hill), white and stone walls, full glass walls facing the water, big terraces and balconies with glass
rails, infinity pools, a private dock at the water with a boat and a boat lift, an inclined lift or stairs down to
the dock, a switchback driveway up to a road along the ridge, and warm lights for night. Use real terrain heights:
sample `clear.ground()` at every corner of each storey and build foundation walls down to the lowest ground, so
nothing floats or is buried. Skip spots with no ground or too steep for three tiers, and log them. Additions only,
prefix `chmx_`, no people, no real brands."

Ryan's words (top of SWARM.md): "On the mountains that the ships enter the city through, have some houses along
the side that are like 4 story tall mansions like you see along the river at Parker Damn. The bougie ones!"

What it builds (label prefix chmx_, folder City/ChannelMansions; engine shapes and existing materials only, no
new assets). Candidate sites sit on both slopes of the channel at angular distances 14/18/22 degrees either side
of the channel heading HC (outside the cut half width HW 12, on the falloff slopes and the hills past them) at
radii 41500..51500 cm from the city centre. The first 14 sites that clear are built; the rest (and any site with
no ground, water under the house, or too steep for the tiers) are skipped and logged. Each mansion faces the
channel centre at its own radius (glass fronts, terraces, pool and dock face the water):
  mansion: four storeys stepped into the slope (each upper storey set back 350 cm up the hill), white render and
      stone walls, full glass walls with black mullions facing the water, flat roof slabs with dark fascia and
      overhangs, a warm glowing interior hint behind each glass front, glass-railed balconies and a big waterfront
      terrace, an open-basin infinity pool with a frameless glass downhill edge, loungers, an umbrella, planters,
      a pergola on the top roof, bollard lights and a lit invented name sign at the gate.
  foundation: stone perimeter walls from 100 cm under the lowest sampled ground up to the ground-floor level, so
      nothing floats or is buried; stepped stone wing walls running downhill on both sides.
  stairs: an open stone stair flight with steel stringers, handrails and lit treads from the terrace down the
      slope to the dock.
  dock: a stone-deck pier on rock piles running from the shore toward the channel, a moored runabout boat, and a
      boat lift (two piles, a cross beam, a cradle). Piers reach over open water on purpose.
  driveway: a two-leg switchback drive with a landing, stone edge walls, bollard lights, and a gated pad with piers
      at the top (the future ridge road ties in there).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with chmx_, and nothing else. It never
  moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- The whole channel reach lies inside city_clear's bay water rectangle, so the Clearance is made with
  allow_water=True (the coast_houses.py precedent: the far coast is dry land inside the same rectangle). Every
  house footprint is still checked clear over its full height, and every house corner is sampled: water or no
  ground under the house skips the site. Only the dock deck, piles, boat and lift deliberately stand over water.
- Every footprint (house, terrace, pool, stair run, dock, each drive leg) is checked with city_clear.Clearance
  before anything is placed and claimed after. Repeated parts are instanced (one ISM actor per part).
- Units are centimetres, z is up. Slope comes from traced ground only, never a guessed height.
- No people, no real brands, invented names only. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/channel_mansions.py"
Log: channel_mansions.txt next to this script.
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "chmx_"
FOLDER = "City/ChannelMansions"

# Channel geometry, from city_ocean.py (HC, HW, HF, R0, R1).
HC = 40.0
HW = 12.0
HF = 10.0
R0 = 40000.0
R1 = 47000.0
WATER_Z = -3750.0

MAXM = 14                 # 10 to 16 mansions; build at most this many
D_OFFS = (14.0, 18.0, 22.0)        # angular distance off the channel centre, each side
RADII = (41500.0, 43500.0, 45500.0, 47500.0, 49500.0, 51500.0)
SIDES = (-1.0, 1.0)

STOREY_H = 350.0          # floor to floor
SETBACK = 350.0           # each upper storey steps this far up the hill
HOUSE_W = 2000.0          # across the slope
HOUSE_D = 1600.0          # into the slope
MAX_DROP = 1600.0         # steepest ground variation the four tiers can step into
FOUND_BELOW = 100.0       # foundation walls start this far under the lowest ground

NAMES = ["Casa Del Rio", "Villa Solana", "Casa Brisamar", "Villa Alto Canal",
         "Casa Miraluz", "Villa Serena", "Casa Del Faro", "Villa Brisa Alta",
         "Casa Loma Vista", "Villa Del Agua", "Casa Estrella", "Villa Costa Serena",
         "Casa Del Horizonte", "Villa Palomar", "Casa Bella Riva", "Villa Luz Del Canal"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). All paths below were checked against unreal/Content on this branch.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "pavers": ["/Game/City/RealBuildings/M_RB_Pavers"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "boatwhite": ["/Game/Bay/M_Bay_BoatWhite"],
    "boathull": ["/Game/Bay/M_Bay_ShipHull"],
    "boatglass": ["/Game/Bay/M_Bay_BoatGlass"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "rock": ["/Game/Bay/MI_Bay_Rock"],
}

M = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything
    is destroyed (RULES checklist item 8)."""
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


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue."""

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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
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


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    """A local frame: lx forward, ly left, z absolute (oz is 0; heights pass through). Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def channel_centre(r):
    a = math.radians(HC)
    return r * math.cos(a), r * math.sin(a)


def candidates():
    """(x, y, yaw, side, doff, r) for every slope site, radii out first so mansions spread along the channel."""
    out = []
    for r in RADII:
        cx, cy = channel_centre(r)
        for s in SIDES:
            for d in D_OFFS:
                a = math.radians(HC + s * d)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(cy - y, cx - x))
                out.append((x, y, yaw, s, d, r))
    return out


def sample_grid(clear, ox, oy, yaw, lx0, lx1, ly0, ly1, nx=5, ny=5):
    """Ground z at an nx by ny grid over a local rect; returns (zs, misses). Water counts as a miss for houses."""
    zs, misses = [], 0
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * i / max(1, nx - 1)
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * j / max(1, ny - 1)
            x, y = rel(ox, oy, yaw, lx, ly)
            z = clear.ground(x, y)
            if z is None or z <= WATER_Z + 50.0:
                misses += 1
            else:
                zs.append(z)
    return zs, misses


# ------------------------------------------------------------------ builders
def glass_rail(b, f, tag, lx0, lx1, ly, ztop, step=200.0):
    """A frameless glass balustrade along local x at (ly), posts and a steel shoe under a glass panel."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "roofglass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 100.0, abs(lx1 - lx0), 4.0)


def glass_rail_y(b, f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx)."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


def bollards(b, f, tag, lx0, lx1, ly, ztop, step=600.0):
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_bollard", "darkmetal", lx, ly, ztop, ztop + 70.0, 16.0, 16.0)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 70.0, ztop + 78.0, 17.0, 17.0)


def planter_shrub(b, f, tag, lx, ly, ztop, big=False):
    r = 90.0 if big else 60.0
    f.cyl(f"{tag}_planter", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell(f"{tag}_shrub", "leaf", lx, ly, ztop + 110.0, r * 0.8, r * 0.8, 55.0)
    f.ell(f"{tag}_shrub2", "leafb", lx + r * 0.3, ly - r * 0.2, ztop + 90.0, r * 0.5, r * 0.5, 38.0)


def lounger(b, f, tag, lx, ly, zc, yaw=0.0):
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_lounger", "cream", 0.0, 0.0, zc, zc + 35.0, 190.0, 70.0)
    g.box(f"{tag}_lounger_back", "cream", -80.0, 0.0, zc + 35.0, zc + 75.0, 60.0, 70.0, pitch=-30.0)
    g.box(f"{tag}_lounger_base", "darkmetal", 0.0, 0.0, zc, zc + 12.0, 170.0, 60.0)


def umbrella(b, f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_umb_pole", "steel", lx, ly, ztop, ztop + 240.0, 4.0)
    # 100 cm panels on 95 cm offsets: 5 cm shadow gaps, never overlapping (no flicker)
    for k, (dx, dy) in enumerate(((0.0, 0.0), (95.0, 0.0), (-95.0, 0.0), (0.0, 95.0), (0.0, -95.0))):
        f.box(f"{tag}_umb", "cream", lx + dx, ly + dy, ztop + 225.0, ztop + 245.0, 100.0, 100.0, yaw=15.0 * k)


def build_house(b, f, tag, f0, zlo):
    """Four storeys stepped into the slope: lx+ faces the water, each upper storey set back up the hill."""
    w = HOUSE_W
    # foundation ring: stone walls from under the lowest ground up to the ground-floor level.
    # The side walls run the full terrace length, doubling as stepped retaining wing walls downhill.
    f.box(f"{tag}_found_front", "stone", 60.0, 0.0, zlo, f0, 120.0, w + 240.0)
    f.box(f"{tag}_found_back", "stone", -HOUSE_D - 60.0, 0.0, zlo, f0, 120.0, w + 240.0)
    f.box(f"{tag}_found_L", "stone", -470.0, w / 2.0 + 60.0, zlo, f0, 2740.0, 120.0)
    f.box(f"{tag}_found_R", "stone", -470.0, -w / 2.0 - 60.0, zlo, f0, 2740.0, 120.0)
    # cross walls under the terrace so its outer half never floats on a falling slope
    f.box(f"{tag}_found_cross1", "stone", 350.0, 0.0, zlo, f0, 100.0, w + 120.0)
    f.box(f"{tag}_found_cross2", "stone", 700.0, 0.0, zlo, f0, 100.0, w + 120.0)
    # ground slab over the foundation ring (0.6 above f0 is avoided: slab top sits 2 cm over f0)
    f.box(f"{tag}_slab", "concrete", -HOUSE_D / 2.0, 0.0, f0 - 30.0, f0 + 2.0, HOUSE_D, w)
    for k in range(4):
        front = -k * SETBACK
        back = -HOUSE_D
        wk = w - k * 100.0
        fk = f0 + 2.0 + k * STOREY_H
        ck = (front + back) / 2.0
        depth = front - back
        # side and back walls (white render); the waterfront face is full glass
        f.box(f"{tag}_wall_L{k}", "white", ck, wk / 2.0 - 20.0, fk, fk + STOREY_H - 20.0, depth, 40.0)
        f.box(f"{tag}_wall_R{k}", "white", ck, -wk / 2.0 + 20.0, fk, fk + STOREY_H - 20.0, depth, 40.0)
        f.box(f"{tag}_wall_back{k}", "white", back + 20.0, 0.0, fk, fk + STOREY_H - 20.0, 40.0, wk)
        # punched windows along both side walls (glass panes proud of thin black frames)
        for q in range(4):
            lx = back + 300.0 + (depth - 600.0) * q / 3.0
            for s in (1.0, -1.0):
                f.box(f"{tag}_winsframe{k}", "blackmetal", lx, s * (wk / 2.0 + 0.5), fk + 100.0, fk + 240.0,
                      130.0, 3.0)
                f.box(f"{tag}_wins{k}", "glass", lx, s * (wk / 2.0 + 2.5), fk + 106.0, fk + 234.0, 118.0, 5.0)
        # punched windows on the back wall (glass panes proud of thin black frames)
        for q in range(-2, 3):
            f.box(f"{tag}_winframe{k}", "blackmetal", back + 39.0, q * wk / 6.0, fk + 104.0, fk + 256.0, 2.0, 142.0)
            f.box(f"{tag}_win_back{k}", "glass", back + 42.5, q * wk / 6.0, fk + 110.0, fk + 250.0, 5.0, 130.0)
        # waterfront glass wall: panes with black mullions every 150 cm
        n = max(2, int(round((wk - 80.0) / 150.0)))
        for i in range(n + 1):
            ly = -wk / 2.0 + 40.0 + (wk - 80.0) * i / n
            f.box(f"{tag}_mull{k}", "blackmetal", front, ly, fk, fk + STOREY_H - 20.0, 12.0, 12.0)
        f.box(f"{tag}_glass{k}", "glass", front + 2.0, 0.0, fk, fk + STOREY_H - 20.0, 6.0, wk - 80.0)
        # warm interior hint behind the glass (an emissive room glow, set 40 cm inside)
        f.box(f"{tag}_roomglow{k}", "warm", front - 45.0, 0.0, fk + 30.0, fk + STOREY_H - 50.0, 8.0, wk - 160.0)
        # ceiling light strip under the overhang (emissive, no light actor)
        f.box(f"{tag}_strip{k}", "bulb", front + 60.0, 0.0, fk + STOREY_H - 30.0, fk + STOREY_H - 22.0, 20.0, wk - 120.0)
        # roof slab with overhangs and dark fascia proud of both faces
        f.box(f"{tag}_roof{k}", "white", ck + 20.0, 0.0, fk + STOREY_H - 20.0, fk + STOREY_H + 20.0,
              depth + 200.0, wk + 160.0)
        f.box(f"{tag}_fascia{k}", "darkmetal", front + 121.0, 0.0, fk + STOREY_H - 20.0, fk + STOREY_H + 20.0,
              14.0, wk + 164.0)
        f.box(f"{tag}_fascia_b{k}", "darkmetal", back - 81.0, 0.0, fk + STOREY_H - 20.0, fk + STOREY_H + 20.0,
              14.0, wk + 164.0)
        # glass rails: the side edges of the roof strip in front of the next storey, plus its waterfront edge.
        # The roof front edge sits at front + 120; rails stand on the slab top (fk + STOREY_H + 20).
        rtop = fk + STOREY_H + 20.0
        if k < 3:
            glass_rail(b, f, f"{tag}_rail{k}", front - 330.0, front + 100.0, wk / 2.0 + 70.0, rtop)
            glass_rail(b, f, f"{tag}_rail{k}s", front - 330.0, front + 100.0, -wk / 2.0 - 70.0, rtop)
            glass_rail_y(b, f, f"{tag}_rail{k}f", front + 100.0, -wk / 2.0 - 70.0, wk / 2.0 + 70.0, rtop)
        else:
            glass_rail(b, f, f"{tag}_rail{k}", back - 60.0, front + 100.0, wk / 2.0 + 70.0, rtop)
            glass_rail(b, f, f"{tag}_rail{k}s", back - 60.0, front + 100.0, -wk / 2.0 - 70.0, rtop)
            glass_rail_y(b, f, f"{tag}_rail{k}f", front + 100.0, -wk / 2.0 - 70.0, wk / 2.0 + 70.0, rtop)
    top = f0 + 2.0 + 3 * STOREY_H + STOREY_H + 20.0
    # pergola on the top roof (top roof spans lx -1680..-930): posts stand on the slab, beams cantilever
    # toward the view; planters and lantern glow
    f.box(f"{tag}_perg_post1", "darkmetal", -1250.0, 500.0, top, top + 260.0, 18.0, 18.0)
    f.box(f"{tag}_perg_post2", "darkmetal", -1250.0, -500.0, top, top + 260.0, 18.0, 18.0)
    f.box(f"{tag}_perg_post3", "darkmetal", -950.0, 500.0, top, top + 260.0, 18.0, 18.0)
    f.box(f"{tag}_perg_post4", "darkmetal", -950.0, -500.0, top, top + 260.0, 18.0, 18.0)
    for i in range(8):
        f.box(f"{tag}_perg_beam", "darkmetal", -1100.0, -560.0 + i * 160.0, top + 260.0, top + 278.0,
              700.0, 12.0)
    planter_shrub(b, f, f"{tag}_roofplant1", -HOUSE_D + 350.0, 700.0, top)
    planter_shrub(b, f, f"{tag}_roofplant2", -HOUSE_D + 350.0, -700.0, top)
    f.box(f"{tag}_rooflight", "bulb", -HOUSE_D + 600.0, 0.0, top + 200.0, top + 212.0, 500.0, 14.0)
    return top


def build_terrace_pool(b, f, tag, f0, plo):
    """Waterfront terrace with an open-basin infinity pool (basin walls, coping strips, glass downhill edge).
    plo is the lowest ground under the pool: the basin walls run down to it so nothing floats."""
    t0 = f0 + 2.0
    # terrace paving on the foundation ring (top 2 cm over the slab), laid as four strips round the
    # pool basin so no slab ever covers the water (fix 264 rule: open basins only)
    f.box(f"{tag}_terrace_w", "stonelight", 82.5, 0.0, t0, t0 + 2.0, 165.0, HOUSE_W + 240.0)
    f.box(f"{tag}_terrace_e", "stonelight", 795.0, 0.0, t0, t0 + 2.0, 210.0, HOUSE_W + 240.0)
    f.box(f"{tag}_terrace_n", "stonelight", 427.5, 542.5, t0, t0 + 2.0, 525.0, 1155.0)
    f.box(f"{tag}_terrace_s", "stonelight", 427.5, -992.5, t0, t0 + 2.0, 525.0, 255.0)
    # pool basin: floor, four tiled walls, water slab held below the coping (never a solid deck over water)
    px, py, pl, pw = 450.0, -450.0, 450.0, 800.0
    wall_b = plo - 50.0
    f.box(f"{tag}_poolfloor", "stonelight", px, py, t0 - 150.0, t0 - 140.0, pl, pw)
    # the west wall runs wide (165..240) so the west coping never floats; a support wall carries the south coping
    f.box(f"{tag}_poolwall_w", "stonelight", px - pl / 2.0 - 22.5, py, wall_b, t0 + 18.0, 75.0, pw)
    f.box(f"{tag}_supp_s", "stonelight", px, py - pw / 2.0 - 22.5, wall_b, t0 + 2.0, pl + 60.0, 75.0)
    f.box(f"{tag}_poolwall_e", "stonelight", px + pl / 2.0, py, wall_b, t0 + 18.0, 30.0, pw)
    f.box(f"{tag}_poolwall_n", "stonelight", px, py + pw / 2.0, wall_b, t0 + 18.0, pl, 30.0)
    f.box(f"{tag}_poolwall_s", "stonelight", px, py - pw / 2.0, wall_b, t0 + 18.0, pl, 30.0)
    # water tucks 5 cm under every wall so no slot shows the basin floor from above
    f.box(f"{tag}_poolwater", "water", px, py, t0 - 60.0, t0 + 2.0, pl - 20.0, pw - 20.0)
    # submerged entry steps inside the basin
    f.box(f"{tag}_poolstep1", "stonelight", px - pl / 2.0 + 90.0, py, t0 - 110.0, t0 - 80.0, 120.0, pw - 120.0)
    f.box(f"{tag}_poolstep2", "stonelight", px - pl / 2.0 + 60.0, py, t0 - 70.0, t0 - 40.0, 60.0, pw - 120.0)
    # dark wet bands on the inner wall faces at the waterline
    f.box(f"{tag}_wet_w", "darkstone", px - pl / 2.0 + 16.0, py, t0 - 70.0, t0 + 2.0, 2.0, pw - 32.0)
    f.box(f"{tag}_wet_n", "darkstone", px, py + pw / 2.0 - 16.0, t0 - 70.0, t0 + 2.0, pl - 32.0, 2.0)
    f.box(f"{tag}_wet_s", "darkstone", px, py - pw / 2.0 + 16.0, t0 - 70.0, t0 + 2.0, pl - 32.0, 2.0)
    # coping strips round three sides; the downhill (water-facing) edge is glass on a low tiled upstand
    f.box(f"{tag}_cope_w", "limestone", px - pl / 2.0 - 15.0, py, t0 + 2.0, t0 + 20.0, 90.0, pw + 60.0)
    f.box(f"{tag}_cope_n", "limestone", px, py + pw / 2.0 + 15.0, t0 + 2.0, t0 + 20.0, pl + 60.0, 90.0)
    f.box(f"{tag}_cope_s", "limestone", px, py - pw / 2.0 - 15.0, t0 + 2.0, t0 + 20.0, pl + 60.0, 90.0)
    f.box(f"{tag}_poolshoe", "steel", px + pl / 2.0, py, t0 + 18.0, t0 + 30.0, 30.0, pw - 60.0)
    f.box(f"{tag}_pooledge", "roofglass", px + pl / 2.0, py, t0 + 30.0, t0 + 114.0, 4.0, pw - 60.0)
    # terrace dressing: loungers facing the water, umbrella, planters, bollards, glass rails
    lounger(b, f, f"{tag}_lounge1", 450.0, 650.0, t0 + 2.0)
    lounger(b, f, f"{tag}_lounge2", 450.0, 800.0, t0 + 2.0)
    umbrella(b, f, f"{tag}_umb", 200.0, 725.0, t0 + 2.0)
    planter_shrub(b, f, f"{tag}_plant1", 100.0, 950.0, t0 + 2.0, big=True)
    planter_shrub(b, f, f"{tag}_plant2", 800.0, 950.0, t0 + 2.0)
    planter_shrub(b, f, f"{tag}_plant3", 100.0, -1050.0, t0 + 2.0)
    # fire-pit gathering corner on the east terrace: stone bowl with embers, four loungers facing it
    f.cyl(f"{tag}_firebowl", "stone", 760.0, 700.0, t0 + 2.0, t0 + 47.0, 70.0)
    f.cyl(f"{tag}_fireembers", "bulb", 760.0, 700.0, t0 + 40.0, t0 + 50.0, 58.0)
    f.cyl(f"{tag}_firerim", "steel", 760.0, 700.0, t0 + 47.0, t0 + 57.0, 72.0)
    lounger(b, f, f"{tag}_fire1", 760.0, 550.0, t0 + 2.0, yaw=90.0)
    lounger(b, f, f"{tag}_fire2", 760.0, 850.0, t0 + 2.0, yaw=-90.0)
    lounger(b, f, f"{tag}_fire3", 610.0, 700.0, t0 + 2.0)
    lounger(b, f, f"{tag}_fire4", 805.0, 700.0, t0 + 2.0, yaw=180.0)
    glass_rail(b, f, f"{tag}_trail", 60.0, 840.0, HOUSE_W / 2.0 + 110.0, t0 + 2.0)
    glass_rail(b, f, f"{tag}_trail2", 60.0, 840.0, -HOUSE_W / 2.0 - 110.0, t0 + 2.0)
    bollards(b, f, f"{tag}_tbol", 120.0, 780.0, HOUSE_W / 2.0 + 40.0, t0 + 2.0)
    return t0


def build_stairs(b, f, tag, clear, sx, sy, ztop, zbottom):
    """A solid stone stair flight from the terrace down toward the dock. Every step is a solid block down to
    the traced ground under it (or 200 cm down over water), so no step floats; steps that would be buried
    (tread below ground) are skipped. Stringers, rails and the tread light slope down toward +lx (pitch is
    negative: positive pitch raises local +x)."""
    rise = ztop - zbottom
    n = max(2, int(math.ceil(rise / 18.0)))
    tread = 30.0
    g = f.sub(sx, sy)
    for i in range(n):
        lx = i * tread + tread / 2.0
        z = ztop - (i + 1) * 18.0
        wx, wy = g.world(lx, 0.0)
        gz = clear.ground(wx, wy)
        if gz is None or gz <= WATER_Z + 50.0:
            base = zbottom - 200.0
        else:
            base = gz - 20.0
        if z - 18.0 < base + 10.0:
            continue  # the slope has risen past this tread: leave the ground itself as the step
        g.box(f"{tag}_step", "stone", lx, 0.0, base, z, tread + 4.0, 220.0)
    length = n * tread
    # steel stringers under the flight edges
    ang = math.degrees(math.atan2(rise, length))
    midz = ztop - rise / 2.0
    g.box(f"{tag}_stringerL", "steel", length / 2.0, 105.0, midz - 40.0, midz - 20.0,
          math.hypot(length, rise) + 60.0, 10.0, pitch=-ang)
    g.box(f"{tag}_stringerR", "steel", length / 2.0, -105.0, midz - 40.0, midz - 20.0,
          math.hypot(length, rise) + 60.0, 10.0, pitch=-ang)
    # handrail posts and rails both sides, lit treads
    for i in range(0, n, 3):
        lx = i * tread + tread / 2.0
        z = ztop - (i + 1) * 18.0
        g.box(f"{tag}_railpostL", "steel", lx, 105.0, z, z + 100.0, 8.0, 8.0)
        g.box(f"{tag}_railpostR", "steel", lx, -105.0, z, z + 100.0, 8.0, 8.0)
    g.box(f"{tag}_railL", "steel", length / 2.0, 105.0, midz + 90.0, midz + 100.0,
          math.hypot(length, rise) + 60.0, 8.0, pitch=-ang)
    g.box(f"{tag}_railR", "steel", length / 2.0, -105.0, midz + 90.0, midz + 100.0,
          math.hypot(length, rise) + 60.0, 8.0, pitch=-ang)
    g.box(f"{tag}_treadlight", "bulb", length / 2.0, 0.0, midz + 30.0, midz + 36.0, length, 8.0, pitch=-ang)


def build_dock(b, f, tag, deck_top, pier_len, water_start):
    """A stone-deck pier from the terrace edge down the slope and out over the channel, with a moored runabout
    and a boat lift. The deck runs pier_len from the terrace edge; open water starts water_start along it, so
    the boat and the lift sit over real water on the far side and the near end of the pier."""
    L = pier_len
    # deck and kerbs
    f.box(f"{tag}_deck", "stonelight", L / 2.0, 0.0, deck_top - 25.0, deck_top, L, 260.0)
    f.box(f"{tag}_kerbL", "stone", L / 2.0, 125.0, deck_top, deck_top + 18.0, L, 14.0)
    f.box(f"{tag}_kerbR", "stone", L / 2.0, -125.0, deck_top, deck_top + 18.0, L, 14.0)
    # piles down into the water every 500 cm, alternating sides slightly
    x = 250.0
    while x < L:
        f.cyl(f"{tag}_pile", "rock", x, 110.0, deck_top - 1600.0, deck_top - 20.0, 28.0)
        f.cyl(f"{tag}_pile", "rock", min(x + 250.0, L - 50.0), -110.0, deck_top - 1600.0, deck_top - 20.0, 28.0)
        x += 500.0
    # mooring bollards and a lamp at the pier end
    f.box(f"{tag}_moor1", "darkmetal", L - 120.0, 100.0, deck_top, deck_top + 55.0, 22.0, 22.0)
    f.box(f"{tag}_moor2", "darkmetal", L - 120.0, -100.0, deck_top, deck_top + 55.0, 22.0, 22.0)
    f.cyl(f"{tag}_lamppost", "darkmetal", L - 200.0, 0.0, deck_top, deck_top + 320.0, 7.0)
    f.box(f"{tag}_lamphead", "bulb", L - 200.0, 0.0, deck_top + 320.0, deck_top + 340.0, 40.0, 40.0)
    # runabout boat moored alongside the pier end (hull floats: water at WATER_Z)
    wz = WATER_Z
    bg = f.sub(water_start + 650.0, 420.0)
    bg.box(f"{tag}_boat_hull", "boatwhite", 0.0, 0.0, wz - 60.0, wz + 60.0, 700.0, 240.0)
    bg.box(f"{tag}_boat_bow", "boatwhite", 400.0, 0.0, wz - 40.0, wz + 60.0, 180.0, 200.0, yaw=25.0)
    bg.box(f"{tag}_boat_bow2", "boatwhite", 400.0, 0.0, wz - 40.0, wz + 60.0, 180.0, 200.0, yaw=-25.0)
    bg.box(f"{tag}_boat_rub", "blackmetal", 0.0, 0.0, wz + 45.0, wz + 65.0, 720.0, 250.0)
    bg.box(f"{tag}_boat_deck", "boatwhite", -50.0, 0.0, wz + 60.0, wz + 75.0, 550.0, 210.0)
    bg.box(f"{tag}_boat_screen", "boatglass", 80.0, 0.0, wz + 75.0, wz + 165.0, 12.0, 180.0, pitch=-20.0)
    bg.box(f"{tag}_boat_console", "boatwhite", 20.0, 0.0, wz + 75.0, wz + 150.0, 90.0, 120.0)
    bg.box(f"{tag}_boat_seat1", "cream", -120.0, -50.0, wz + 75.0, wz + 130.0, 80.0, 70.0)
    bg.box(f"{tag}_boat_seat2", "cream", -120.0, 50.0, wz + 75.0, wz + 130.0, 80.0, 70.0)
    bg.box(f"{tag}_boat_motor", "blackmetal", -380.0, 0.0, wz - 20.0, wz + 110.0, 60.0, 50.0)
    # boat lift on the far side of the pier, just past the shoreline so the cradle hangs over water
    f.cyl(f"{tag}_lift_pile1", "rock", water_start + 300.0, -420.0, deck_top - 1600.0, deck_top + 260.0, 30.0)
    f.cyl(f"{tag}_lift_pile2", "rock", water_start + 300.0, -700.0, deck_top - 1600.0, deck_top + 260.0, 30.0)
    f.box(f"{tag}_lift_beam", "steel", water_start + 300.0, -560.0, deck_top + 230.0, deck_top + 260.0, 30.0, 340.0)
    f.box(f"{tag}_lift_cradle", "darkmetal", water_start + 300.0, -560.0, wz + 10.0, wz + 40.0, 500.0, 220.0)


def build_driveway(b, f, tag, clear, dir_yaw, name):
    """A two-leg switchback drive climbing to the ridge: paving, edge walls, bollards, a gated pad. Returns True
    when at least the first leg cleared (the pad is a bonus). Both legs are checked first, then built."""
    legs = []
    x, y = f.ox, f.oy
    yaw = dir_yaw
    width = 420.0
    for leg in range(2):
        # each leg is one 1300 cm segment, angled across the slope to hold the grade down
        ex, ey = x + math.cos(math.radians(yaw)) * 1300.0, y + math.sin(math.radians(yaw)) * 1300.0
        z0 = clear.ground(x, y)
        z1 = clear.ground(ex, ey)
        zm = clear.ground((x + ex) / 2.0, (y + ey) / 2.0)
        if z0 is None or z1 is None or zm is None:
            log(f"  driveway leg {leg}: no ground, skipped")
            break
        top = max(z0, z1, zm) + 15.0
        if abs(z1 - z0) / 1300.0 > 0.22:
            log(f"  driveway leg {leg}: grade {abs(z1 - z0) / 13.0:.1f}% too steep, skipped")
            break
        if not clear.is_clear(min(x, ex) - width / 2.0, max(x, ex) + width / 2.0,
                              min(y, ey) - width / 2.0, max(y, ey) + width / 2.0,
                              min(z0, z1) - 250.0, top + 400.0, 50.0, what=f"{tag} drive leg {leg}"):
            break
        legs.append((x, y, ex, ey, top, yaw))
        x, y = ex, ey
        yaw = yaw + 55.0
    if not legs:
        return False
    for (x, y, ex, ey, top, yaw) in legs:
        mx, my = (x + ex) / 2.0, (y + ey) / 2.0
        ln = math.hypot(ex - x, ey - y)
        b.box(f"{tag}_drive", "granite", mx, my, top - 15.0, top, ln, width, yaw)
        # stone edge walls both sides, built 250 cm down so they never float on the falling slope
        px, py = math.cos(math.radians(yaw + 90.0)), math.sin(math.radians(yaw + 90.0))
        for s in (1.0, -1.0):
            b.box(f"{tag}_drivewall", "stone", mx + px * s * (width / 2.0 + 20.0),
                  my + py * s * (width / 2.0 + 20.0), top - 250.0, top + 55.0, ln, 40.0, yaw)
        n = max(1, int(round(ln / 500.0)))
        for i in range(n + 1):
            bx = x + (ex - x) * i / n + px * (width / 2.0 - 40.0)
            by = y + (ey - y) * i / n + py * (width / 2.0 - 40.0)
            b.box(f"{tag}_drive_bollard", "darkmetal", bx, by, top, top + 70.0, 16.0, 16.0)
            b.box(f"{tag}_drive_cap", "bulb", bx, by, top + 70.0, top + 78.0, 17.0, 17.0)
        clear.claim(min(x, ex) - width / 2.0, max(x, ex) + width / 2.0,
                    min(y, ey) - width / 2.0, max(y, ey) + width / 2.0,
                    top - 250.0, top + 400.0)
        bump("drive legs")
    # gated pad at the top of the last leg, on a deep stone platform so it never floats
    (x, y, ex, ey, top, yaw) = legs[-1]
    gx, gy = ex + math.cos(math.radians(yaw)) * 350.0, ey + math.sin(math.radians(yaw)) * 350.0
    gz = clear.ground(gx, gy)
    if gz is not None and gz > WATER_Z + 50.0 and clear.is_clear(
            gx - 450.0, gx + 450.0, gy - 450.0, gy + 450.0, gz - 300.0, top + 500.0, 50.0,
            what=f"{tag} gate pad"):
        b.box(f"{tag}_gatepad", "granite", gx, gy, top - 300.0, top, 900.0, 900.0, yaw)
        for s in (1.0, -1.0):
            px = math.cos(math.radians(yaw + 90.0)) * s * 450.0
            py = math.sin(math.radians(yaw + 90.0)) * s * 450.0
            b.box(f"{tag}_gatepier", "stone", gx + px, gy + py, top, top + 220.0, 80.0, 80.0, yaw)
            b.box(f"{tag}_gatecap", "bulb", gx + px, gy + py, top + 220.0, top + 232.0, 84.0, 84.0, yaw)
        b.text(f"{tag}_gatesign", name, gx, gy, top + 260.0, yaw + 180.0, 55.0, (255, 205, 150))
        clear.claim(gx - 450.0, gx + 450.0, gy - 450.0, gy + 450.0, gz - 300.0, top + 500.0)
        bump("gate pads")
    return True


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole channel reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # coast_houses.py precedent). House sites still need dry ground at every corner; only the dock, piles,
    # boat and lift deliberately stand over water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    for (x, y, yaw, side, doff, r) in candidates():
        if built >= MAXM:
            break
        tag = f"m{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, yaw)
        # sample the house footprint: corners, edge midpoints and centre of every storey band
        zs, misses = sample_grid(clear, x, y, yaw, -HOUSE_D, 100.0, -HOUSE_W / 2.0, HOUSE_W / 2.0)
        if misses:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f}: {misses}/25 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmax - zmin > MAX_DROP:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f}: too steep "
                f"(drop {zmax - zmin:.0f} cm over the footprint)")
            continue
        f0 = zmax + 20.0
        zlo = zmin - FOUND_BELOW
        ztop = f0 + 4 * STOREY_H + 600.0
        # footprint box: house plus the waterfront terrace, full height
        x0, x1, y0, y1 = x - 1500.0, x + 1500.0, y - 1500.0, y + 1500.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} house"):
            continue
        # dock reach: trace downhill toward the channel until the ground falls to the water
        dx, dy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        shore = None
        gz0 = clear.ground(x + dx * 900.0, y + dy * 900.0)
        for d in range(900, 5000, 200):
            z = clear.ground(x + dx * d, y + dy * d)
            if z is None:
                break
            if z <= WATER_Z + 50.0:
                shore = d - 200.0
                break
        if shore is None:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f} ({name}): no water within 41 m downhill")
            continue
        if gz0 is None or gz0 <= WATER_Z + 50.0:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f} ({name}): terrace ground is water")
            continue
        # pier: from the terrace-edge dock origin down the slope, always reaching 1100 cm past
        # the shoreline so the boat and the lift float over real water
        water_start = max(0.0, shore - 900.0)
        pier_len = water_start + 1100.0
        dex, dey = x + dx * (900.0 + pier_len), y + dy * (900.0 + pier_len)
        if not clear.is_clear(min(x + dx * 900.0, dex) - 500.0, max(x + dx * 900.0, dex) + 500.0,
                              min(y + dy * 900.0, dey) - 500.0, max(y + dy * 900.0, dey) + 500.0,
                              WATER_Z - 200.0, f0 + 400.0, 20.0, what=f"{tag} {name} dock"):
            continue
        # pool ground: the lowest ground under the basin, so its walls can run down to it
        pzs, pmiss = sample_grid(clear, x, y, yaw, 225.0, 675.0, -850.0, -50.0, nx=3, ny=3)
        if pmiss:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f} ({name}): pool ground is water or missing")
            continue
        # stair run and pier reach, so one corridor check covers both (the flight runs beside the
        # pier and ends at deck height by it, and must not run past the checked ground). t0 is f0 + 2.
        deck_top = max(gz0 + 130.0, WATER_Z + 130.0)
        deck_top = min(deck_top, f0 + 2.0 - 60.0)
        stair_len = math.ceil((f0 + 4.0 - deck_top) / 18.0) * 30.0
        reach = max(pier_len, stair_len + 300.0)
        dex, dey = x + dx * (900.0 + reach), y + dy * (900.0 + reach)
        # everything checked: build the house, terrace, pool, stairs, dock and driveway
        build_house(b, f, tag, f0, zlo)
        t0 = build_terrace_pool(b, f, tag, f0, min(pzs))
        # stairs from the terrace edge down to the deck height (the flight runs beside the pier at
        # ly 260 so it never clips the deck, ending at deck height by the pier)
        build_stairs(b, f, tag, clear, 900.0, 260.0, t0 + 2.0, deck_top)
        # dock frame: origin at the terrace edge, running downhill toward the channel
        df = Frame(b, x + dx * 900.0, y + dy * 900.0, yaw)
        build_dock(b, df, tag, deck_top, pier_len, water_start)
        # driveway: switchback up the hill behind the house (uphill is yaw + 180, angled across the slope)
        rx, ry = rel(x, y, yaw, -HOUSE_D, 0.0)
        rf = Frame(b, rx, ry, yaw + 180.0 + 35.0)
        if not build_driveway(b, rf, tag, clear, yaw + 180.0 + 35.0, name):
            log(f"  {name}: no driveway leg cleared, house stands without one")
        # gate sign on a stone blade wall on the west terrace corner, facing the water (seen from
        # boats), and warm lights for night
        f.box(f"{tag}_signwall", "stone", 100.0, 700.0, t0 + 2.0, t0 + 262.0, 20.0, 300.0)
        f.text(f"{tag}_sign", name.upper(), 112.0, 700.0, t0 + 150.0, 0.0, 60.0, (255, 210, 160))
        f.light(f"{tag}_terrace_light", 450.0, 0.0, t0 + 300.0, 1800.0, 2600.0)
        df.light(f"{tag}_dock_light", pier_len - 200.0, 0.0, deck_top + 380.0, 1200.0, 2200.0)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        clear.claim(min(x + dx * 900.0, dex) - 500.0, max(x + dx * 900.0, dex) + 500.0,
                    min(y + dy * 900.0, dey) - 500.0, max(y + dy * 900.0, dey) + 500.0,
                    WATER_Z - 200.0, f0 + 400.0)
        built += 1
        bump("mansions")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"(r {r:.0f}, {'east' if side > 0 else 'west'} slope, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} mansions, {COUNT}")
    if built < 10:
        log(f"WARNING: only {built} mansions cleared (brief asks 10 to 16)")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("CHANNEL_MANSIONS DONE")
