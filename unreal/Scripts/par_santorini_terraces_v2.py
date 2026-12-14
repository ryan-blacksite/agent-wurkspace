"""par_santorini_terraces_v2: Santorini terraces (requeued, SWARM row 1089).

SWARM.md job table, row 1089, word for word:
"| 1089 | `par_santorini_terraces_v2` | Santorini terraces (requeued): whitewashed cliffside terraces with blue domes, cushions and sea views | `pst2x_` | `City/Paradise/SantoriniTerraces2` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)... just add that stuff in
everywhere."

What it builds (label prefix pst2x_, folder City/Paradise/SantoriniTerraces2; engine shapes and existing
project materials only, no new assets): up to 4 stepped cliffside terraces on the ship-channel slopes,
each a whitewashed plinth with a raised back platform reached by white steps, two whitewashed cave
houses with blue doors, warm glass windows and blue shutters (one carrying a big Aegean-blue dome on a
white drum with a brass finial, the other a flat roof terrace with a little blue-domed shrine), a
pergola bar between the houses with counter, stools and lit bottle shelves, a main deck with a pergola
lounge of blue-cushioned sofas, floor-cushion mats and a low table, a plunge pool with white coping
and blue loungers beside it, a parasol dining set, a brass telescope at the glass view rail, parapets
with blue caps, palms and shrub planters, festoon lights, a lit invented-name sign and warm night
lights. No browns on furniture. Point lights cast no shadows. Every terrace faces the city centre
across the channel water, so the view edge looks out over the sea toward the city.
Where: the coast-hill slopes on both sides of the ship channel (city_ocean.py heading HC 40 deg), at
angular offsets 65 and 92 deg off the channel centreline - clear of the cut (12 deg + 10 deg falloff)
and of every earlier channel band (mansions 14/18/22, lookouts 27/33, olive terraces 38/44, cliff
restaurants 40/46, rooftop tavernas 50/56, cliff wine terraces 59/71, glass igloos 74/81, Athens
tavernas 83/89, cliffside cocktail decks 86/98) - at radii 48000..66000 cm from the city centre.
Candidate sites are tried radii-first; the first 4 that are dry, gentle enough, at least 12 m apart
and clear are built, the rest are skipped and logged.
The whole channel reach lies inside city_clear's bay water rectangle, so the Clearance is made with
allow_water=True (the par_hilltop_lookouts.py / par_athens_terrace_tavernas.py precedent: the shore
hills are dry land inside that rectangle). Every terrace footprint still needs dry traced ground at
every sample; any water under a terrace skips the site.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pst2x_, and nothing else.
  It never moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after.
  Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a
  guessed height.
- No people, no real brands, invented names only.

Run in the live editor (PC session only):
    py "Scripts/par_santorini_terraces_v2.py"
Log: par_santorini_terraces_v2.txt next to this script.
Model: Muse Ember 1.1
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

P = "pst2x_"
FOLDER = "City/Paradise/SantoriniTerraces2"

# Siting, in the ship-channel frame (city_ocean.py: HC 40 deg, cut half width HW 12 + falloff HF 10).
HC = 40.0
WATER_Z = -3750.0
D_OFFS = (65.0, 92.0)          # clear of the cut and of every earlier channel band (see docstring)
RADII = (48000.0, 54000.0, 60000.0, 66000.0)
SIDES = (-1.0, 1.0)
MAXB = 4                       # at most four terraces; the brief is terraces, not a hillside of them
MIN_SPACING = 12000.0          # cm between built terrace centres

TLX = 950.0                    # terrace half-depth (lx, +lx faces the view)
TLY = 700.0                    # terrace half-width (ly)
MAX_RANGE = 700.0              # max traced-ground range under a terrace the plinth can step into
FOUND_BELOW = 100.0            # foundation walls start this far under the lowest traced ground
PLAT_TOP = 46.0                # raised back-platform top above the main deck

NAMES = ["KALDERA DOMES", "THIRA WHITE", "ANEMI TERRACE", "PETRA DOMES", "ELIA WHITE", "NISI DOMES"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch
# (the par_hilltop_lookouts.py / par_athens_terrace_tavernas.py material sets).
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
    "blue": ["/Game/City/Storefronts/M_SF_PlasterNavy"],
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
    """A local frame: lx forward (toward the view), ly left, z absolute. Parts take z0..z1."""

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
    """(x, y, yaw, side, doff, r) for every terrace site, radii out first. yaw faces the city centre."""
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
    """Ground z at an nx by ny grid over a local rect; returns (zs, misses). Water counts as a miss."""
    zs, misses = [], 0
    for i in range(nx):
        lx = lx0 + (lx1 - lx0) * i / max(1, nx - 1)
        for j in range(ny):
            ly = ly0 + (ly1 - ly0) * j / max(1, ny - 1)
            x, y = rel(ox, oy, yaw, lx, ly)
            z = clear.ground(x, y)
            if z is None or z <= WATER_Z + 60.0:
                misses += 1
            else:
                zs.append(z)
    return zs, misses


# ------------------------------------------------------------------ builders
def parapet(f, tag, lx0, lx1, ly, ztop, h=55.0):
    """A low white parapet wall with an Aegean-blue cap along local x at (ly)."""
    f.box(f"{tag}_par", "white", (lx0 + lx1) / 2.0, ly, ztop, ztop + h, abs(lx1 - lx0), 24.0)
    f.box(f"{tag}_cap", "blue", (lx0 + lx1) / 2.0, ly, ztop + h, ztop + h + 8.0, abs(lx1 - lx0), 32.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low white parapet wall with an Aegean-blue cap along local y at (lx)."""
    f.box(f"{tag}_par", "white", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
    f.box(f"{tag}_cap", "blue", lx, (ly0 + ly1) / 2.0, ztop + h, ztop + h + 8.0, 32.0, abs(ly1 - ly0))


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy)."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w + 20.0, 12.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w + 20.0, 12.0)
    f.box(f"{tag}_beam_l", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d)
    f.box(f"{tag}_beam_r", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    # a warm strip under the front beam so the pergola glows at night
    f.box(f"{tag}_strip", "bulb", cx, cy + d / 2.0, ztop + 272.0, ztop + 279.0, w - 40.0, 6.0)


def sofa(f, tag, lx, ly, ztop, yaw=0.0, cush="cream"):
    """A two-seat lounge sofa with cushions in the given material and a navy throw pillow, facing local
    +x turned yaw."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_base", "blackmetal", 0.0, 0.0, ztop, ztop + 38.0, 80.0, 210.0)
    g.box(f"{tag}_back", "blackmetal", -37.0, 0.0, ztop + 38.0, ztop + 85.0, 14.0, 210.0)
    g.box(f"{tag}_arm_l", "blackmetal", 0.0, 101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_arm_r", "blackmetal", 0.0, -101.0, ztop + 38.0, ztop + 62.0, 80.0, 12.0)
    g.box(f"{tag}_seat", cush, 2.0, 0.0, ztop + 38.0, ztop + 54.0, 70.0, 196.0)
    g.box(f"{tag}_cush_l", cush, -26.0, 50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
    g.box(f"{tag}_cush_r", cush, -26.0, -50.0, ztop + 42.0, ztop + 78.0, 12.0, 88.0, pitch=-10.0)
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


def lounger(f, tag, lx, ly, ztop, yaw=0.0, bed="cream"):
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", bed, 0.0, 0.0, ztop, ztop + 32.0, 185.0, 70.0)
    g.box(f"{tag}_rest", bed, -72.0, 0.0, ztop + 32.0, ztop + 68.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop, ztop + 12.0, 175.0, 60.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell(f"{tag}_bush", "leaf", lx, ly, ztop + 105.0, r * 0.85, r * 0.85, 52.0)
    f.ell(f"{tag}_bush2", "leafb", lx + r * 0.3, ly - r * 0.2, ztop + 88.0, r * 0.5, r * 0.5, 34.0)


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 125.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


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


def build_shell(b, f, tag, zlo, f0):
    """The whitewashed terrace: foundation ring walls down past the lowest ground, slab, paver deck,
    parapets with blue caps on three sides and a glass view rail on the view side (+lx). Returns the
    main deck top."""
    w, d = TLX * 2.0, TLY * 2.0
    f.box(f"{tag}_found_f", "stone", TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", -TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_x1", "stone", 0.0, 0.0, zlo, f0, 100.0, d)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    deck = f0 + 7.0
    # paver field, 110 cm module with 2 cm joints, sunk 5 into the slab so no faces are coplanar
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
    # parapets on the two side edges; the back edge gets two runs leaving a gate gap at ly +-310;
    # the back runs start past the side walls' inner faces so no two tops are coplanar over one spot
    parapet(f, f"{tag}_side_n", -TLX + 12.0, TLX - 12.0, TLY - 12.0, deck)
    parapet(f, f"{tag}_side_s", -TLX + 12.0, TLX - 12.0, -TLY + 12.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 12.0, 310.0, TLY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 24.0, -310.0, deck)
    # glass view rail on the city edge (+lx), stopping short of the side walls at both ends
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 40.0, TLY - 40.0, deck)
    return deck


def cave_house(f, tag, cx, cy, pz, with_dome):
    """One whitewashed cave house at (cx, cy) on the raised platform (top pz): blue door, warm windows
    with blue shutters, limestone roof slab. with_dome puts a blue dome on a white drum; otherwise a
    flat roof terrace with a little blue-domed shrine in the back corner."""
    f.box(f"{tag}_body", "white", cx, cy, pz, pz + 270.0, 440.0, 440.0)
    rz = pz + 270.0
    f.box(f"{tag}_roof", "limestone", cx, cy, rz, rz + 14.0, 470.0, 470.0)
    rz = rz + 14.0
    fx = cx + 220.0  # front face (+lx)
    # door: dark frame proud of the face, blue panel proud of the frame, steel handle
    f.box(f"{tag}_dframe", "blackmetal", fx + 4.0, cy, pz, pz + 200.0, 8.0, 110.0)
    f.box(f"{tag}_door", "blue", fx + 10.0, cy, pz + 4.0, pz + 192.0, 8.0, 90.0)
    f.box(f"{tag}_handle", "steel", fx + 16.0, cy + 32.0, pz + 96.0, pz + 104.0, 4.0, 6.0)
    # two warm windows flanking the door, each with a blue shutter either side
    for s in (1.0, -1.0):
        wy = cy + s * 130.0
        f.box(f"{tag}_win", "warm", fx + 3.0, wy, pz + 120.0, pz + 210.0, 6.0, 80.0)
        for t in (1.0, -1.0):
            f.box(f"{tag}_shut", "blue", fx + 5.0, wy + t * 54.0, pz + 120.0, pz + 210.0, 6.0, 28.0)
    # one warm window on the outer side face
    out_s = 1.0 if cy > 0 else -1.0
    f.box(f"{tag}_sidewin", "warm", cx, cy + out_s * 223.0, pz + 120.0, pz + 210.0, 90.0, 6.0)
    f.box(f"{tag}_sideshut", "blue", cx - 62.0, cy + out_s * 225.0, pz + 120.0, pz + 210.0, 28.0, 6.0)
    f.box(f"{tag}_sideshut2", "blue", cx + 62.0, cy + out_s * 225.0, pz + 120.0, pz + 210.0, 28.0, 6.0)
    if with_dome:
        dx, dy = cx - 40.0, cy
        f.cyl(f"{tag}_drum", "white", dx, dy, rz, rz + 56.0, 120.0)
        f.ell(f"{tag}_dome", "blue", dx, dy, rz + 56.0, 125.0, 125.0, 105.0)
        f.cyl(f"{tag}_fin", "steel", dx, dy, rz + 150.0, rz + 176.0, 5.0)
        f.ell(f"{tag}_finball", "brass", dx, dy, rz + 189.0, 13.0, 13.0, 13.0)
        planter_shrub(f, tag + "_roofpot", cx + 150.0, cy + out_s * 150.0, rz)
    else:
        # flat roof terrace: low white parapet with blue cap round the slab edge, a shrine, a planter
        f.box(f"{tag}_rp_f", "white", cx + 220.0, cy, rz, rz + 42.0, 16.0, 440.0)
        f.box(f"{tag}_rpc_f", "blue", cx + 220.0, cy, rz + 42.0, rz + 50.0, 24.0, 440.0)
        f.box(f"{tag}_rp_b", "white", cx - 220.0, cy, rz, rz + 42.0, 16.0, 440.0)
        f.box(f"{tag}_rpc_b", "blue", cx - 220.0, cy, rz + 42.0, rz + 50.0, 24.0, 440.0)
        f.box(f"{tag}_rp_l", "white", cx, cy + out_s * 220.0, rz, rz + 42.0, 424.0, 16.0)
        f.box(f"{tag}_rpc_l", "blue", cx, cy + out_s * 220.0, rz + 42.0, rz + 50.0, 424.0, 24.0)
        f.box(f"{tag}_rp_i", "white", cx, cy - out_s * 220.0, rz, rz + 42.0, 424.0, 16.0)
        f.box(f"{tag}_rpc_i", "blue", cx, cy - out_s * 220.0, rz + 42.0, rz + 50.0, 424.0, 24.0)
        sx_, sy_ = cx - 150.0, cy + out_s * 140.0
        f.cyl(f"{tag}_shdrum", "white", sx_, sy_, rz, rz + 46.0, 55.0)
        f.ell(f"{tag}_shdome", "blue", sx_, sy_, rz + 46.0, 60.0, 60.0, 55.0)
        f.ell(f"{tag}_shball", "brass", sx_, sy_, rz + 108.0, 9.0, 9.0, 9.0)
        planter_shrub(f, tag + "_roofpot", cx + 120.0, cy - out_s * 150.0, rz)


def build_houses_bar(f, tag, deck):
    """Raised back platform with white steps, the two cave houses and the pergola bar between them.
    Returns the platform top."""
    pz = deck + PLAT_TOP
    # platform: whitewashed block lx -950..-200, full width, top at pz, stonelight cap slab on top
    f.box(f"{tag}_plat", "white", -575.0, 0.0, deck, pz, 750.0, TLY * 2.0)
    f.box(f"{tag}_platcap", "stonelight", -575.0, 0.0, pz, pz + 6.0, 750.0, TLY * 2.0)
    pz = pz + 6.0
    # two white steps down at the centre of the platform front edge (lx -200), butted edge to edge
    f.box(f"{tag}_step_hi", "white", -140.0, 0.0, deck, deck + 35.0, 120.0, 200.0)
    f.box(f"{tag}_step_lo", "white", -20.0, 0.0, deck, deck + 17.0, 120.0, 200.0)
    cave_house(f, tag + "_ha", -680.0, 400.0, pz, True)
    cave_house(f, tag + "_hb", -680.0, -400.0, pz, False)
    # pergola bar in the gap between the houses, on the platform
    cx, cy = -560.0, 0.0
    pergola(f, tag + "_bar", cx, cy, 500.0, 340.0, pz)
    f.box(f"{tag}_counter", "blackmetal", cx + 130.0, cy, pz, pz + 104.0, 90.0, 300.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 130.0, cy, pz + 104.0, pz + 112.0, 104.0, 316.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 174.0, cy, pz + 20.0, pz + 26.0, 4.0, 260.0)
    for ly in (-120.0, 0.0, 120.0):
        f.cyl(f"{tag}_stool", "blue", cx + 220.0, ly, pz + 72.0, pz + 80.0, 21.0)
        f.cyl(f"{tag}_stoolp", "blackmetal", cx + 220.0, ly, pz + 8.0, pz + 72.0, 3.5)
        f.cyl(f"{tag}_stoolf", "blackmetal", cx + 220.0, ly, pz, pz + 8.0, 20.0)
    # back bar: two posts, three lit shelves with bottles, glow strip on top
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 230.0, cy + 120.0, pz, pz + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 230.0, cy - 120.0, pz, pz + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 236.0, cy, pz, pz + 230.0, 8.0, 260.0)
    for z in (pz + 70.0, pz + 120.0, pz + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 218.0, cy, z, z + 5.0, 40.0, 220.0)
        for j in range(5):
            ly = cy - 100.0 + j * 50.0
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, cx - 218.0, ly, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", cx - 216.0, cy, pz + 218.0, pz + 224.0, 6.0, 220.0)
    planter_shrub(f, tag + "_pp1", -300.0, 600.0, pz, big=True)
    planter_shrub(f, tag + "_pp2", -300.0, -600.0, pz, big=True)
    return pz


def build_lounge(f, tag, deck):
    """Pergola lounge on the main deck, left of centre: two blue-cushioned sofas facing the view, a
    coffee table between them."""
    cx, cy = 300.0, 330.0
    pergola(f, tag + "_lounge", cx, cy, 620.0, 560.0, deck)
    sofa(f, tag + "_sofa_a", cx - 160.0, cy + 150.0, deck, yaw=0.0, cush="blue")
    sofa(f, tag + "_sofa_b", cx - 160.0, cy - 150.0, deck, yaw=0.0, cush="blue")
    coffee_table(f, tag, cx + 60.0, cy, deck)


def build_pool(f, tag, deck):
    """Plunge pool on the main deck, right of centre: white plinth and coping, blue-glass water top
    below the coping, two blue loungers facing the water on its north side."""
    cx, cy = 430.0, -330.0
    f.box(f"{tag}_plinth", "white", cx, cy, deck, deck + 18.0, 600.0, 380.0)
    f.box(f"{tag}_water", "roofglass", cx, cy, deck + 18.0, deck + 26.0, 528.0, 308.0)
    # coping rim: four white bars round the water, tops 8 cm above the water top
    f.box(f"{tag}_cope_w", "white", cx - 282.0, cy, deck + 18.0, deck + 34.0, 36.0, 380.0)
    f.box(f"{tag}_cope_e", "white", cx + 282.0, cy, deck + 18.0, deck + 34.0, 36.0, 380.0)
    f.box(f"{tag}_cope_n", "white", cx, cy + 172.0, deck + 18.0, deck + 34.0, 528.0, 36.0)
    f.box(f"{tag}_cope_s", "white", cx, cy - 172.0, deck + 18.0, deck + 34.0, 528.0, 36.0)
    lounger(f, tag + "_lg1", 330.0, -40.0, deck, yaw=-90.0, bed="blue")
    lounger(f, tag + "_lg2", 530.0, -40.0, deck, yaw=-90.0, bed="blue")
    f.box(f"{tag}_sidetab", "stonelight", 430.0, -40.0, deck + 36.0, deck + 42.0, 40.0, 40.0)
    f.box(f"{tag}_sideleg", "blackmetal", 430.0, -40.0, deck, deck + 36.0, 8.0, 8.0)


def build_dining_cushions(f, tag, deck):
    """Parasol dining set at the front-left of the deck, and floor-cushion mats with a low table and
    lanterns north of the pool loungers."""
    cx, cy = 650.0, 250.0
    dining_set(f, tag, cx, cy, deck)
    f.cyl(f"{tag}_parasol_p", "blackmetal", cx, cy, deck, deck + 230.0, 6.0)
    f.ell(f"{tag}_parasol", "cream", cx, cy, deck + 242.0, 165.0, 165.0, 45.0)
    f.cyl(f"{tag}_parasol_f", "blackmetal", cx, cy, deck + 280.0, deck + 296.0, 4.0)
    # a row of floor-cushion mats north of the pool loungers, a low side table behind them and lanterns
    f.cyl(f"{tag}_lowtab", "stonelight", 410.0, 190.0, deck + 32.0, deck + 38.0, 45.0)
    f.cyl(f"{tag}_lowped", "blackmetal", 410.0, 190.0, deck, deck + 32.0, 6.0)
    cushion_mats = (("blue", 280.0, -8.0), ("cream", 410.0, 5.0), ("navy", 540.0, -5.0))
    for mk, mx, tilt in cushion_mats:
        f.box(f"{tag}_fcush", mk, mx, 95.0, deck + 1.0, deck + 15.0, 120.0, 50.0, yaw=tilt)
    f.box(f"{tag}_lantern_a", "bulb", 70.0, -120.0, deck, deck + 34.0, 18.0, 18.0)
    f.box(f"{tag}_lantern_b", "bulb", 210.0, 130.0, deck, deck + 34.0, 18.0, 18.0)
    telescope(f, tag, 830.0, 40.0, deck)


def build_dressing(b, f, tag, deck, name):
    """Festoon lights, palms, gate piers, sign wall and night lights."""
    # the back festoon poles stand on the main deck just in front of the raised platform, so the
    # wires pass over the steps and under the lounge pergola slats, clear of the houses and domes
    festoon(f, tag, [(-150.0, -560.0), (-150.0, 560.0), (820.0, 560.0), (820.0, -560.0)], deck)
    # palms stand freestanding at the front corners, clear of the festoon wires and poles
    f.palm(tag + "_palm_n", 860.0, 600.0, deck, 0.8)
    f.palm(tag + "_palm_s", 860.0, -600.0, deck, 0.8)
    planter_shrub(f, tag + "_g1", 700.0, 600.0, deck, big=True)
    planter_shrub(f, tag + "_g2", 700.0, -600.0, deck, big=True)
    # gate piers at the back edge (the path up the hill ties in here later)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 250.0, deck, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 250.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    # sign: a stone blade wall near the view edge with the lit name facing the view (+lx)
    f.box(f"{tag}_signwall", "stone", 880.0, -400.0, deck, deck + 250.0, 20.0, 520.0)
    f.text(f"{tag}_sign", name, 892.0, -400.0, deck + 150.0, 44.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", -560.0, 0.0, deck + PLAT_TOP + 330.0, 1800.0, 2600.0)
    f.light(f"{tag}_lounge_light", 300.0, 330.0, deck + 320.0, 1500.0, 2400.0)
    f.light(f"{tag}_pool_light", 430.0, -330.0, deck + 140.0, 900.0, 1800.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole channel reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # par_hilltop_lookouts.py / par_athens_terrace_tavernas.py precedent). Terrace sites still need dry
    # traced ground at every sample; any water under a terrace skips the site.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    centres = []
    for (x, y, yaw, side, doff, r) in candidates():
        if built >= MAXB:
            break
        if abs(doff) < 24.0:
            continue  # never inside the channel cut or an earlier job's band
        if any(math.hypot(x - cx, y - cy) < MIN_SPACING for cx, cy in centres):
            log(f"skip site r {r:.0f} doff {side * doff:+.0f}: too close to a terrace already built")
            continue
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, yaw)
        # sample the terrace footprint: corners, edge midpoints and centre
        zs, misses = sample_grid(clear, x, y, yaw, -TLX, TLX, -TLY, TLY)
        if misses:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f}: {misses}/25 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmax - zmin > MAX_RANGE:
            log(f"skip site r {r:.0f} doff {side * doff:+.0f} ({name}): too steep "
                f"(range {zmax - zmin:.0f} cm over the terrace)")
            continue
        f0 = zmax + 20.0
        zlo = zmin - FOUND_BELOW
        ztop = f0 + 420.0 + PLAT_TOP + 550.0  # clear of the domes and pergolas built on the deck
        x0, x1, y0, y1 = x - 1500.0, x + 1500.0, y - 1500.0, y + 1500.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} terrace"):
            continue
        deck = build_shell(b, f, tag, zlo, f0)
        build_houses_bar(f, tag, deck)
        build_lounge(f, tag, deck)
        build_pool(f, tag, deck)
        build_dining_cushions(f, tag, deck)
        build_dressing(b, f, tag, deck, name)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        centres.append((x, y))
        built += 1
        bump("terraces")
        bump("domes", 2)
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"(r {r:.0f}, {'east' if side > 0 else 'west'} slope, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} terraces, {COUNT}")
    if not built:
        log("WARNING: no Santorini terrace found a clear hill site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_SANTORINI_TERRACES_V2 DONE")
