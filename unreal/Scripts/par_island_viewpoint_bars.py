"""par_island_viewpoint_bars: island viewpoint bars (SWARM job 1041).

SWARM.md job table, row 1041, word for word:
"| 1041 | `par_island_viewpoint_bars` | Island viewpoint bars: hilltop bars with wraparound decks looking over the city and the sea | `pivbx_` | `City/Paradise/ViewpointBars` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pivbx_, folder City/Paradise/ViewpointBars; engine shapes and existing
materials only, no new assets): up to 4 hilltop viewpoint bars on the coast-hill slopes flanking the
ship channel (city_ocean.py heading HC 40 deg). Each is a glass bar pavilion (curtain glass on all four
sides, counter and back bar with lit bottles inside, roof sign blades on the city and sea faces) with a
deck that wraps right around it: cocktail tables and a brass telescope on the city-side deck, a fire-pit
lounge on one side deck, a dining set on the other, loungers and a sea-facing telescope on the back
deck, glass rails on every edge, festoon lights, palms and planters, warm night lights. The front
(+lx) faces the city centre, so guests look over the city one way and over the sea the other.
Where: channel angular offsets 24 and 36 deg, radii 48000..66000 cm from the city centre. That band sits
outside the channel cut itself and clear of the channel_mansions houses (14/18/22 deg), the beach_channel
coves (15-22 deg) and the par_hilltop_lookouts terraces (27/33 deg). Candidate sites are tried
radii-first; the first 4 that are dry, gentle enough and clear are built, the rest (water or no ground
under the terrace, too steep for the plinth, in the River Walk keep-out, or blocked) are skipped and
logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pivbx_, and nothing else.
  It never moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- The whole channel reach lies inside city_clear's bay water rectangle, so the Clearance is made with
  allow_water=True (the coast_houses.py / channel_mansions.py / par_hilltop_lookouts.py precedent: the
  shore hills are dry land inside that rectangle). Every terrace footprint still needs dry traced ground
  at every sample; any water under a terrace skips the site.
- Every footprint is checked with city_clear.Clearance and the River Walk keep-out (rw_keepout.py)
  before anything is placed and claimed after. Units are centimetres, z is up. Slope comes from traced
  ground only, never a guessed height.
- No people, no real brands, invented names only. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_island_viewpoint_bars.py"
Log: par_island_viewpoint_bars.txt next to this script.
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
import rw_keepout as RWK  # noqa: E402

P = "pivbx_"
FOLDER = "City/Paradise/ViewpointBars"

# Siting, in the ship-channel frame (city_ocean.py: HC 40 deg, cut half width HW 12 + falloff HF 10).
HC = 40.0
WATER_Z = -3750.0
D_OFFS = (24.0, 36.0)          # outside the channel cut, clear of mansions/coves (to 22) and lookouts (27/33)
RADII = (48000.0, 54000.0, 60000.0, 66000.0)
SIDES = (-1.0, 1.0)
MAXB = 4                       # at most four bars; the brief is plural bars, not a hillside of them

TLX = 1100.0                   # terrace half-depth (lx, +lx faces the city)
TLY = 950.0                    # terrace half-width (ly)
PX = 500.0                     # bar pavilion half-depth: deck ring is TLX-PX deep at front and back
PY = 420.0                     # bar pavilion half-width: deck ring is TLY-PY wide at the sides
MAX_RANGE = 900.0              # max traced-ground range under a terrace the plinth can step into
FOUND_BELOW = 100.0            # foundation walls start this far under the lowest traced ground

NAMES = ["THALASSA SKY BAR", "ORAMA VIEWPOINT", "NISOS WRAP BAR", "KORFI TERRACE", "ASTERIA DECK", "VELA SKY BAR"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch
# (same proven set as par_hilltop_lookouts.py).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "roofglass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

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
    """Existing materials only, first choice first. A key with nothing loadable stops the run before
    anything is destroyed (RULES checklist item 8)."""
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
    for path in (PALM, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm and text material present")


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
    if mat is not None:
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            base = _m.get_base_material()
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


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in (mk or "") for w in NO_SHADOW)
            ism_actor(f"{label}_{(mk or 'own')}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk is not None else None, ts, shadow)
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
    try:
        c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
    except Exception as e:  # noqa: BLE001
        log(f"  text material not set for {label}: {e}")
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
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
    """A local frame: lx forward (toward the city view), ly left, z absolute. Parts take z0..z1."""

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

    def palm(self, label, lx, ly, z, s=0.9):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None,
                    xform(x, y, z, self.yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ sites
def candidates():
    """(x, y, yaw, side, doff, r) for every bar site, radii out first. yaw faces the city centre."""
    out = []
    for r in RADII:
        for s in SIDES:
            for d in D_OFFS:
                a = math.radians(HC + s * d)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(-y, -x))
                out.append((x, y, yaw, s, d, r))
    return out


def sample_grid(clear, ox, oy, yaw, lx0, lx1, ly0, ly1, nx=5, ny=5):
    """Ground z at an nx by ny grid over a local rect; returns (zs, misses). Water and the River Walk
    keep-out count as misses."""
    zs, misses = [], 0
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * i / max(1, nx - 1)
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * j / max(1, ny - 1)
            x, y = rel(ox, oy, yaw, lx, ly)
            if RWK.rw_keepout(x, y):
                misses += 1
                continue
            z = clear.ground(x, y)
            if z is None or z <= WATER_Z + 60.0:
                misses += 1
            else:
                zs.append(z)
    return zs, misses


# ------------------------------------------------------------------ small pieces
def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


def glass_rail_x(f, tag, ly, lx0, lx1, ztop, step=200.0):
    """A frameless glass balustrade along local x at (ly): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "roofglass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 100.0, abs(lx1 - lx0), 4.0)


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy throw pillow, facing local +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_seat", "cream", 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    g.box(f"{tag}_cush_l", "cream", -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_cush_r", "cream", -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_pillow", "navy", -20.0, 60.0, ztop + 54.0, ztop + 86.0, 16.0, 34.0, yaw=18.0)


def coffee_table(f, tag, lx, ly, ztop):
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 38.0, ztop + 44.0, 110.0, 60.0)
    for sx in (-45.0, 45.0):
        for sy in (-22.0, 22.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)


def dining_set(f, tag, lx, ly, ztop):
    """A round white table with four dining chairs."""
    f.cyl(f"{tag}_top", "white", lx, ly, ztop + 70.0, ztop + 76.0, 65.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 50.0, ztop + 96.0, 6.0, 46.0)
        for sx in (88.0, 122.0):
            for sy in (-18.0, 18.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop, ztop + 32.0, 185.0, 70.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 32.0, ztop + 68.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop, ztop + 12.0, 175.0, 60.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell(f"{tag}_bush", "leaf", lx, ly, ztop + 105.0, r * 0.85, r * 0.85, 52.0)
    f.ell(f"{tag}_bush2", "leafb", lx + r * 0.3, ly - r * 0.2, ztop + 88.0, r * 0.5, r * 0.5, 34.0)


def telescope(f, tag, lx, ly, ztop, sign=1.0):
    """A brass coin telescope; sign +1 aims along +lx (the city), -1 along -lx (the sea)."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 125.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=sign * 32.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 300.0, ztop + 308.0, 10.0, 10.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def cocktail_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_top", "white", lx, ly, ztop + 100.0, ztop + 107.0, 46.0)
    f.cyl(f"{tag}_ped", "steel", lx, ly, ztop + 8.0, ztop + 100.0, 5.0)
    f.cyl(f"{tag}_foot", "steel", lx, ly, ztop, ztop + 8.0, 26.0)
    f.cyl(f"{tag}_glass", "warm", lx + 14.0, ly + 8.0, ztop + 107.0, ztop + 122.0, 4.0)


def bar_stool(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_seat", "cream", lx, ly, ztop + 72.0, ztop + 80.0, 21.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 72.0, 3.5)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 20.0)


def fire_pit(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_bowl", "stone", lx, ly, ztop, ztop + 44.0, 66.0)
    f.cyl(f"{tag}_embers", "bulb", lx, ly, ztop + 36.0, ztop + 58.0, 52.0)
    f.cyl(f"{tag}_rim", "steel", lx, ly, ztop + 44.0, ztop + 54.0, 68.0)
    f.light(f"{tag}_light", lx, ly, ztop + 160.0, 900.0, 1800.0, (255, 160, 90))


# ------------------------------------------------------------------ builders
def build_shell(b, f, tag, zlo, f0):
    """The hilltop terrace that the wraparound deck stands on: foundation ring walls down past the
    lowest ground, slab, paver deck, dark borders, and a glass rail on every edge (the back rail
    leaves a gate gap at ly +-310). Returns the deck top."""
    w, d = TLX * 2.0, TLY * 2.0
    f.box(f"{tag}_found_f", "stone", TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", -TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_x1", "stone", 0.0, 0.0, zlo, f0, 100.0, d)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    deck = f0 + 7.0
    # paver field, 110 cm module with 2 cm joints, sunk into the slab so no faces are coplanar
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", -TLX + (i + 0.5) * w / nx, -TLY + (j + 0.5) * d / ny,
                   f0 + 2.0, w / nx - 2.0, d / ny - 2.0, 5.0)
    # dark border strips butted edge to edge round the field
    bw = 26.0
    f.box(f"{tag}_bord_n", "darkstone", 0.0, TLY - bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -TLY + bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_e", "darkstone", TLX - bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -TLX + bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    # glass rails right round the deck (the wraparound), stopping short of the corners; the back
    # rail leaves the gate gap, and steel corner posts close the four corners
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 40.0, TLY - 40.0, deck)
    glass_rail_y(f, f"{tag}_back_n", -TLX + 12.0, 310.0, TLY - 40.0, deck)
    glass_rail_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 40.0, -310.0, deck)
    glass_rail_x(f, f"{tag}_side_n", TLY - 12.0, -TLX + 40.0, TLX - 40.0, deck)
    glass_rail_x(f, f"{tag}_side_s", -TLY + 12.0, -TLX + 40.0, TLX - 40.0, deck)
    for sx in (1.0, -1.0):
        for sy in (1.0, -1.0):
            f.box(f"{tag}_cpost", "steel", sx * (TLX - 12.0), sy * (TLY - 12.0), deck, deck + 104.0, 10.0, 10.0)
    # gate piers at the back edge (the path up the hill ties in here later)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 250.0, deck, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 250.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    return deck


def build_pavilion(b, f, tag, deck, name):
    """The glass bar pavilion at the centre of the deck: corner columns, curtain glass on all four
    sides (door gaps in both side walls), header band, roof slab with lit sign blades facing the
    city and the sea, counter with stools facing the view, back bar with lit bottles, pendants."""
    dt = deck
    # corner columns and header band
    for sx in (-PX, PX):
        for sy in (-PY, PY):
            f.box(f"{tag}_col", "blackmetal", sx, sy, dt, dt + 320.0, 18.0, 18.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_head_fb", "blackmetal", s * PX, 0.0, dt + 296.0, dt + 320.0, 18.0, 2 * PY + 18.0)
        f.box(f"{tag}_head_sb", "blackmetal", 0.0, s * PY, dt + 296.0, dt + 320.0, 2 * PX - 18.0, 18.0)
    # curtain glass front (+lx, city) and back (-lx, sea), steel mullions and sills
    for s in (1.0, -1.0):
        f.box(f"{tag}_glass_fb", "glass", s * PX, 0.0, dt + 10.0, dt + 296.0, 4.0, 2 * PY - 18.0)
        f.box(f"{tag}_sill_fb", "steel", s * PX, 0.0, dt, dt + 10.0, 10.0, 2 * PY - 18.0)
        for ly in (-336.0, -168.0, 0.0, 168.0, 336.0):
            f.box(f"{tag}_mull", "steel", s * PX, ly, dt, dt + 296.0, 6.0, 6.0)
    # side walls: two glass runs each leaving a door gap at the centre, glass lintel above the door
    for s in (1.0, -1.0):
        ly = s * PY
        for (a, b2) in ((-PX + 9.0, -70.0), (70.0, PX - 9.0)):
            f.box(f"{tag}_glass_sb", "glass", (a + b2) / 2.0, ly, dt + 10.0, dt + 296.0, b2 - a, 4.0)
            f.box(f"{tag}_sill_sb", "steel", (a + b2) / 2.0, ly, dt, dt + 10.0, b2 - a, 10.0)
        f.box(f"{tag}_lintel_glass", "glass", 0.0, ly, dt + 232.0, dt + 296.0, 140.0, 4.0)
        f.box(f"{tag}_lintel_steel", "steel", 0.0, ly, dt + 224.0, dt + 232.0, 150.0, 10.0)
        for lx in (-390.0, -210.0, 210.0, 390.0):
            f.box(f"{tag}_mull_sb", "steel", lx, ly, dt, dt + 296.0, 6.0, 6.0)
    # roof slab with sign blades standing on it, front facing the city, back facing the sea
    f.box(f"{tag}_roof", "white", 0.0, 0.0, dt + 320.0, dt + 338.0, 2 * PX + 120.0, 2 * PY + 120.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_signblade", "blackmetal", s * (PX + 30.0), 0.0, dt + 338.0, dt + 394.0, 14.0, 600.0)
        f.box(f"{tag}_signcap", "brass", s * (PX + 30.0), 0.0, dt + 394.0, dt + 400.0, 16.0, 604.0)
        yaw = 0.0 if s > 0 else 180.0
        f.text(f"{tag}_sign", name, s * (PX + 38.0), 0.0, dt + 366.0, 42.0, (255, 214, 160), yaw=yaw)
    # bar counter facing the view: stools on the view side, brass edge, foot rail
    f.box(f"{tag}_counter", "blackmetal", 140.0, 0.0, dt, dt + 102.0, 80.0, 520.0)
    f.box(f"{tag}_ctop", "stonelight", 140.0, 0.0, dt + 102.0, dt + 110.0, 96.0, 540.0)
    f.box(f"{tag}_cedge", "brass", 191.0, 0.0, dt + 102.0, dt + 110.0, 6.0, 540.0)
    f.box(f"{tag}_cstrip", "bulb", 181.0, 0.0, dt + 24.0, dt + 30.0, 4.0, 460.0)
    f.box(f"{tag}_footrail", "steel", 208.0, 0.0, dt + 20.0, dt + 25.0, 5.0, 460.0)
    for ly in (-160.0, 0.0, 160.0):
        f.box(f"{tag}_footbrk", "steel", 196.0, ly, dt + 18.0, dt + 23.0, 24.0, 5.0)
    for ly in (-180.0, -60.0, 60.0, 180.0):
        bar_stool(f, tag + "_stool", 238.0, ly, dt)
    for j in range(4):
        f.cyl(f"{tag}_cglass", "warm", 130.0 + j * 14.0, -90.0 + j * 60.0, dt + 110.0, dt + 126.0, 4.0)
    # back bar along the sea wall: panel, posts, three lit shelves with bottles, glow strip
    f.box(f"{tag}_bb_back", "darkstone", -PX + 22.0, 0.0, dt, dt + 232.0, 8.0, 520.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_bb_post", "blackmetal", -PX + 45.0, s * 250.0, dt, dt + 232.0, 12.0, 12.0)
    for z in (dt + 70.0, dt + 120.0, dt + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", -PX + 48.0, 0.0, z, z + 5.0, 44.0, 440.0)
        for j in range(7):
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, -PX + 48.0, -180.0 + j * 60.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", -PX + 40.0, 0.0, dt + 220.0, dt + 226.0, 6.0, 440.0)
    # pendant lights over the counter
    for ly in (-170.0, 0.0, 170.0):
        f.cyl(f"{tag}_pend_wire", "blackmetal", 140.0, ly, dt + 252.0, dt + 296.0, 1.5)
        f.cyl(f"{tag}_pend_shade", "blackmetal", 140.0, ly, dt + 240.0, dt + 252.0, 9.0)
        f.cyl(f"{tag}_pend_bulb", "bulb", 140.0, ly, dt + 230.0, dt + 240.0, 6.0)
    f.light(f"{tag}_bar_light", 0.0, 0.0, dt + 280.0, 1600.0, 2400.0)


def build_deck_ring(b, f, tag, deck):
    """Furniture on the deck that wraps the pavilion: cocktail tables and the city telescope on the
    front deck, a fire-pit lounge on the north side deck, a dining set on the south side deck,
    loungers and the sea telescope on the back deck."""
    dt = deck
    # front (city) deck
    for s in (1.0, -1.0):
        cocktail_table(f, f"{tag}_cock", 800.0, s * 560.0, dt)
        bar_stool(f, f"{tag}_cstool", 712.0, s * 560.0, dt)
        bar_stool(f, f"{tag}_cstool", 888.0, s * 560.0, dt)
        planter_shrub(f, f"{tag}_fp", 620.0, s * 640.0, dt, big=True)
    telescope(f, tag + "_scope_city", 990.0, 0.0, dt, sign=1.0)
    # north side deck: fire-pit lounge, two sofas facing the embers
    fire_pit(f, tag + "_fire", 100.0, 685.0, dt)
    sofa(f, tag + "_sofa_a", -200.0, 685.0, dt, yaw=0.0)
    sofa(f, tag + "_sofa_b", 400.0, 685.0, dt, yaw=180.0)
    coffee_table(f, tag, -60.0, 685.0, dt)
    # south side deck: dining set by the sea rail
    dining_set(f, tag, 0.0, -685.0, dt)
    # back (sea) deck: loungers head to the pavilion, feet to the sea, and the sea telescope
    lounger(f, tag + "_lg_n", -800.0, 480.0, dt, yaw=180.0)
    lounger(f, tag + "_lg_s", -800.0, -480.0, dt, yaw=180.0)
    telescope(f, tag + "_scope_sea", -990.0, 0.0, dt, sign=-1.0)
    planter_shrub(f, tag + "_bp1", -650.0, 640.0, dt)
    planter_shrub(f, tag + "_bp2", -650.0, -640.0, dt)


def build_dressing(b, f, tag, deck):
    """Festoon lights round the deck, palms at the front corners, corner shrubs, deck lights."""
    festoon(f, tag, [(-900.0, -750.0), (-900.0, 750.0), (900.0, 750.0), (900.0, -750.0)], deck)
    f.palm(tag + "_palm_n", 930.0, 780.0, deck, 0.8)
    f.palm(tag + "_palm_s", 930.0, -780.0, deck, 0.8)
    planter_shrub(f, tag + "_g1", -850.0, 650.0, deck, big=True)
    planter_shrub(f, tag + "_g2", -850.0, -650.0, deck, big=True)
    f.light(f"{tag}_front_light", 800.0, 0.0, deck + 260.0, 1200.0, 2200.0)
    f.light(f"{tag}_back_light", -800.0, 0.0, deck + 220.0, 800.0, 1600.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole channel reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # coast_houses.py / channel_mansions.py / par_hilltop_lookouts.py precedent). Bar sites still need
    # dry traced ground at every sample; any water under a terrace skips the site.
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
        if built >= MAXB:
            break
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, yaw)
        # sample the terrace footprint: corners, edge midpoints and centre
        zs, misses = sample_grid(clear, x, y, yaw, -TLX, TLX, -TLY, TLY)
        if misses:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f}: {misses}/25 samples water, no ground, or in the River Walk keep-out")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmax - zmin > MAX_RANGE:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f} ({name}): too steep "
                f"(range {zmax - zmin:.0f} cm over the terrace)")
            continue
        f0 = zmax + 20.0
        zlo = zmin - FOUND_BELOW
        ztop = f0 + 800.0
        x0, x1, y0, y1 = x - 1700.0, x + 1700.0, y - 1700.0, y + 1700.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} viewpoint bar"):
            continue
        deck = build_shell(b, f, tag, zlo, f0)
        build_pavilion(b, f, tag, deck, name)
        build_deck_ring(b, f, tag, deck)
        build_dressing(b, f, tag, deck)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        built += 1
        bump("bars")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"(r {r:.0f}, {'east' if side > 0 else 'west'} slope, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} viewpoint bars, {COUNT}")
    if not built:
        log("WARNING: no viewpoint bar found a clear hill site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_ISLAND_VIEWPOINT_BARS DONE")
