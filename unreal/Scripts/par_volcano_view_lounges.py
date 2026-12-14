"""par_volcano_view_lounges: hillside lava-rock lounges with glowing fire features (job 1108).

SWARM.md job table, row 1108, word for word:
"| 1108 | `par_volcano_view_lounges` | Volcano view lounges: hillside lava-rock lounges with glowing fire features and long views | `pvvlx_` | `City/Paradise/VolcanoLounges` |  | open |"

What it builds (label prefix pvvlx_, folder City/Paradise/VolcanoLounges; engine shapes and
existing materials only, no new assets): up to 4 hillside lounges, each a dark lava-rock
terrace stepped into the slope with a stone foundation ring, paver deck, dark lava borders,
irregular lava-rock outcrops at the corners, a lava-glow fire trench across the middle with
glowing embers and dark logs, two fire bowls, a pergola bar with counter, stools and a lit
back bar, a lounge pergola with facing sofas, a dining set, view loungers, a brass telescope
at a glass view rail, planters and palms, festoon lights, a lit invented-name sign and warm
shadowless night lights. Every lounge faces the city centre across the bay (+lx), so the
view edge and the fire trench look along a long view.

Where (found at run time, nothing guessed in advance): bay far-coast hill spokes every
12 degrees from -36 to 180 degrees at radii 46000..62000 cm from the city centre,
excluding headings within 26 degrees of the ship-channel heading HC 40 degrees (the
shipping lane and the channel coves). Every candidate must pass, in order: River Walk
keep-out at centre and footprint corners (rw_keepout.py), outside the port search box
grown by 3 km, dry traced ground (clear.ground) at every footprint sample, ground range
under the terrace of at most 700 cm (so the plinth can step into the slope), deck at
least 600 cm over the water, and a real long-view drop: ground 12 m past the front rail
at least 250 cm below the deck (or water) at at least two of three sample lines. Built
centres keep 110 m apart. Anything failing a test, or blocked by city_clear.Clearance,
is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pvvlx_,
  and nothing else. Materials are all loaded and checked before anything is destroyed.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is
  made with allow_water=True (the par_hilltop_lookouts / par_cliff_bars precedent: the
  shore hills are dry land inside that rectangle). The dry-ground and view-drop sampling
  above is the real water guard.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is
  placed for that site and claimed afterwards. Repeated parts are instanced (one ISM
  actor per part and material). Units are centimetres, z is up. Deck heights come from
  traced ground only, never a guessed height. No people, no real brands, invented
  names only, no browns on furniture. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_volcano_view_lounges.py"
Log: par_volcano_view_lounges.txt next to this script.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pvvlx_"
FOLDER = "City/Paradise/VolcanoLounges"

WATER_Z = -3750.0
HC = 40.0                     # ship-channel heading, degrees (city_ocean.py)
BAY_HEADINGS = tuple(float(h) for h in range(-36, 181, 12))
BAY_RADII = (46000.0, 52000.0, 58000.0, 62000.0)
CHANNEL_EXCL = 26.0           # deg around HC excluded on the bay spokes
MAXB = 4
MIN_SPACING = 11000.0         # cm between built lounge centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

TLX = 1100.0                  # terrace half-depth (lx, +lx faces the city view)
TLY = 800.0                   # terrace half-width (ly)
MAX_RANGE = 700.0             # max traced-ground range under a terrace the plinth can step into
FOUND_BELOW = 120.0           # foundation walls start this far under the lowest traced ground

NAMES = ["LAVA EDGE", "EMBER PEAK", "KEA LOUNGE", "VOLCANO VIEW", "KILA SKY BAR", "BASALT SKY"]

# Existing materials only, first choice first. A key with no loadable path stops the run
# before anything is destroyed (RULES checklist item 8). All paths below are the ones the
# finished par_hilltop_lookouts.py / par_cliff_bars.py load on this branch: darkstone is
# the lava rock, bulb/glow are the fire glow. No shared material is edited.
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
    """Existing materials only; a key with nothing loadable stops the run before any cleanup."""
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pvvlx_ actor to clean up next run
    a.set_folder_path(FOLDER)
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
    return a


NO_SHADOW = ("glow", "bulb", "sign", "warm")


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
    """A local offset (lx forward toward the city view, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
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
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    """Smallest absolute difference between headings a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def candidates():
    """(x, y, yaw, label) on the far-coast hill ring. yaw faces the tower/bay (the origin)."""
    out = []
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue    # the shipping lane and the channel coves
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.0f} r{r:.0f}"))
    return out


def dry(z):
    """True when a traced ground height is real dry land well over the water."""
    return z is not None and z > WATER_Z + 60.0


def evaluate(clear, cand):
    """Full site test for one candidate. Returns a plan dict, or None (the skip reason is logged)."""
    x, y, yaw, label = cand
    corners = [rel(x, y, yaw, lx, ly) for lx in (-TLX, TLX) for ly in (-TLY, TLY)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    zc = clear.ground(x, y)
    if not dry(zc) or zc <= WATER_Z + 250.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    zs, misses = [], 0
    for lx in (-TLX, -550.0, 0.0, 550.0, TLX):
        for ly in (-TLY, -400.0, 0.0, 400.0, TLY):
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                misses += 1
            else:
                zs.append(z)
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/25 samples water or no ground")
        return None
    zmin, zmax = min(zs), max(zs)
    if zmax - zmin > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): too steep (range {zmax - zmin:.0f} cm over the terrace)")
        return None
    deck = zmax + 20.0
    if deck - WATER_Z < 600.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): deck only {deck - WATER_Z:.0f} cm over the water, no long view")
        return None
    # The long view itself: ground past the front rail must fall away steeply (or reach open water).
    drops = 0
    for ly in (-600.0, 0.0, 600.0):
        sx, sy = rel(x, y, yaw, TLX + 1200.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= deck - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no view drop past the front rail ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "deck": deck, "zlo": zmin - FOUND_BELOW,
            "zmin": zmin, "zmax": zmax, "zc": zc, "drops": drops}


# ------------------------------------------------------------------ builders
def parapet(f, tag, lx0, lx1, ly, ztop, h=55.0):
    """A low lava-rock parapet wall with a limestone cap along local x at (ly)."""
    f.box(f"{tag}_par", "darkstone", (lx0 + lx1) / 2.0, ly, ztop, ztop + h, abs(lx1 - lx0), 24.0)
    f.box(f"{tag}_cap", "limestone", (lx0 + lx1) / 2.0, ly, ztop + h, ztop + h + 8.0, abs(lx1 - lx0), 32.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low lava-rock parapet wall with a limestone cap along local y at (lx)."""
    f.box(f"{tag}_par", "darkstone", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
    f.box(f"{tag}_cap", "limestone", lx, (ly0 + ly1) / 2.0, ztop + h, ztop + h + 8.0, 32.0, abs(ly1 - ly0))


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d lounge area at (cx, cy)."""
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
    """A round white table with four dining chairs facing it."""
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
    """A sun lounger: cushion on a black metal frame with legs, backrest raised toward -lx."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop + 30.0, ztop + 44.0, 185.0, 70.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 21.0, ztop + 30.0, 178.0, 62.0)
    for sx in (-80.0, 80.0):
        for sy in (-26.0, 26.0):
            g.box(f"{tag}_leg", "blackmetal", sx, sy, ztop, ztop + 21.0, 6.0, 6.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 44.0, ztop + 80.0, 60.0, 70.0, pitch=-28.0)


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 52.0, ztop + 58.0, 22.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 52.0, 3.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and an irregular multi-cluster shrub (no single smooth ball)."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly, ztop + 102.0, r * 0.72, r * 0.72, 46.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + 84.0, r * 0.46, r * 0.46, 32.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + 88.0, r * 0.42, r * 0.42, 30.0)


def palm_planter(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 62.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 57.0, ztop + 63.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 58.0, 0.9)


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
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


def rock_cluster(f, tag, lx, ly, ztop, seed=0):
    """An irregular lava-rock outcrop: stacked darkstone boulders of varied size and turn
    (no single smooth ball, no two tops coplanar with a neighbour)."""
    rocks = [
        (0.0, 0.0, 95.0, 120.0, 105.0, 95.0, 18.0 + seed * 7.0),
        (-85.0, 45.0, 70.0, 85.0, 80.0, 70.0, 64.0),
        (80.0, -40.0, 62.0, 78.0, 72.0, 62.0, 121.0),
        (-30.0, -60.0, 52.0, 62.0, 58.0, 52.0, 205.0),
        (35.0, 70.0, 48.0, 58.0, 54.0, 48.0, 268.0),
        (5.0, 5.0, 150.0, 62.0, 58.0, 55.0, 40.0),
    ]
    for (dx, dy, rx, ry, rz, zc_off, yaw) in rocks:
        f.ell(f"{tag}_rock", "darkstone", lx + dx, ly + dy, ztop + zc_off, rx, ry, rz, yaw=yaw)
    bump("lava_rocks", len(rocks))


def fire_bowl(f, tag, lx, ly, ztop):
    """A pedestal lava-rock fire bowl: stone stem and bowl, steel rim, glowing ember bed."""
    f.cyl(f"{tag}_stem", "darkstone", lx, ly, ztop, ztop + 42.0, 34.0)
    f.cyl(f"{tag}_bowl", "darkstone", lx, ly, ztop + 42.0, ztop + 70.0, 62.0)
    f.cyl(f"{tag}_rim", "steel", lx, ly, ztop + 66.0, ztop + 74.0, 64.0)
    f.cyl(f"{tag}_embers", "bulb", lx, ly, ztop + 68.0, ztop + 82.0, 48.0)
    f.box(f"{tag}_log1", "darkstone", lx, ly, ztop + 82.0, ztop + 88.0, 70.0, 10.0, yaw=25.0)
    f.box(f"{tag}_log2", "darkstone", lx, ly, ztop + 82.0, ztop + 88.0, 62.0, 10.0, yaw=-55.0)
    bump("fire_bowls")


def fire_trench(f, tag, lx, ly, ztop):
    """A long glowing fire trench running across the lounge (along ly): lava-rock surround,
    steel rims, a bulb ember channel with dark logs laid across it."""
    f.box(f"{tag}_base", "darkstone", lx, ly, ztop, ztop + 34.0, 150.0, 720.0)
    f.box(f"{tag}_rim_f", "steel", lx + 72.0, ly, ztop + 34.0, ztop + 42.0, 10.0, 736.0)
    f.box(f"{tag}_rim_b", "steel", lx - 72.0, ly, ztop + 34.0, ztop + 42.0, 10.0, 736.0)
    f.box(f"{tag}_rim_l", "steel", lx, ly + 362.0, ztop + 34.0, ztop + 42.0, 140.0, 10.0)
    f.box(f"{tag}_rim_r", "steel", lx, ly - 362.0, ztop + 34.0, ztop + 42.0, 140.0, 10.0)
    f.box(f"{tag}_embers", "bulb", lx, ly, ztop + 26.0, ztop + 38.0, 110.0, 680.0)
    for k in range(5):
        ly_log = ly - 260.0 + k * 130.0
        f.rod(f"{tag}_log", "darkstone", lx, ly_log, ztop + 44.0, 120.0, 6.0, roll=90.0)
    bump("fire_trenches")


def build_shell(f, tag, plan):
    """The lava terrace: foundation ring walls down past the lowest ground, slab, paver
    deck with dark lava borders, lava parapets on three sides and a glass view rail on
    the city side (+lx). Returns the deck top."""
    deck = plan["deck"]
    zlo = plan["zlo"]
    w, d = TLX * 2.0, TLY * 2.0
    f.box(f"{tag}_found_f", "darkstone", TLX, 0.0, zlo, deck - 5.0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "darkstone", -TLX, 0.0, zlo, deck - 5.0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "darkstone", 0.0, TLY, zlo, deck - 5.0, w + 240.0, 120.0)
    f.box(f"{tag}_found_r", "darkstone", 0.0, -TLY, zlo, deck - 5.0, w + 240.0, 120.0)
    f.box(f"{tag}_found_x", "darkstone", 0.0, 0.0, zlo, deck - 5.0, 100.0, d)
    # Slab top 5 cm under the deck (under the pavers), so no faces are coplanar.
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, deck - 35.0, deck - 5.0, w, d)
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", -TLX + (i + 0.5) * w / nx, -TLY + (j + 0.5) * d / ny,
                   deck - 2.5, w / nx - 2.0, d / ny - 2.0, 5.0)
    # Dark lava border strips butted edge to edge round the field.
    bw = 26.0
    f.box(f"{tag}_bord_n", "darkstone", 0.0, TLY - bw / 2.0, deck - 5.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -TLY + bw / 2.0, deck - 5.0, deck, w, bw)
    f.box(f"{tag}_bord_e", "darkstone", TLX - bw / 2.0, 0.0, deck - 5.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -TLX + bw / 2.0, 0.0, deck - 5.0, deck, bw, d - 2 * bw)
    # Lava parapets on the two side edges; the back edge gets two runs leaving a gate gap at ly +-280;
    # the back runs start past the side walls' inner faces so no two tops overlap over one spot.
    parapet(f, f"{tag}_side_n", -TLX + 12.0, TLX - 12.0, TLY - 12.0, deck)
    parapet(f, f"{tag}_side_s", -TLX + 12.0, TLX - 12.0, -TLY + 12.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 12.0, 280.0, TLY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 24.0, -280.0, deck)
    # Glass view rail on the city edge (+lx), stopping short of the side walls at both ends.
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 40.0, TLY - 40.0, deck)
    # A thin glow strip just inside the view rail, so the deck edge reads as a line of fire light.
    f.box(f"{tag}_glowstrip", "glow", TLX - 34.0, 0.0, deck, deck + 6.0, 8.0, 2 * TLY - 120.0)
    return deck


def build_bar_zone(f, tag, deck):
    """Pergola bar at the back-left of the terrace: counter, stools along it, lit back bar."""
    cx, cy = -620.0, -380.0
    pergola(f, tag + "_barpg", cx, cy, 640.0, 520.0, deck)
    f.box(f"{tag}_counter", "blackmetal", cx + 130.0, cy, deck, deck + 104.0, 90.0, 400.0)
    f.box(f"{tag}_ctop", "darkstone", cx + 130.0, cy, deck + 104.0, deck + 112.0, 104.0, 416.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 174.0, cy, deck + 20.0, deck + 26.0, 6.0, 360.0)
    for ly in (cy - 130.0, cy, cy + 130.0):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 230.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 230.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 230.0, ly, deck, deck + 8.0, 20.0)
    # Back bar against the back parapet: posts, three lit shelves with bottles, a glow strip.
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 190.0, cy + 190.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 190.0, cy - 190.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 196.0, cy, deck, deck + 230.0, 8.0, 404.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 178.0, cy, z, z + 5.0, 40.0, 340.0)
        for j in range(7):
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, cx - 178.0, cy - 150.0 + j * 50.0, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", cx - 176.0, cy, deck + 218.0, deck + 224.0, 8.0, 404.0)


def build_lounge_zone(f, tag, deck):
    """Lounge pergola at the back-right: two facing sofas and a coffee table."""
    cx, cy = -620.0, 380.0
    pergola(f, tag + "_loungepg", cx, cy, 640.0, 520.0, deck)
    sofa(f, tag + "_sofa_a", cx - 30.0, cy + 150.0, deck, yaw=-90.0)
    sofa(f, tag + "_sofa_b", cx - 30.0, cy - 150.0, deck, yaw=90.0)
    coffee_table(f, tag, cx - 30.0, cy, deck)


def build_fire_zone(f, tag, deck):
    """The glowing heart of the lounge: fire trench across the middle, two fire bowls
    flanking it, a sofa on each long side facing across the flames, and view loungers."""
    fire_trench(f, tag + "_trench", 420.0, 0.0, deck)
    fire_bowl(f, tag + "_bowl_l", 700.0, -560.0, deck)
    fire_bowl(f, tag + "_bowl_r", 700.0, 560.0, deck)
    sofa(f, tag + "_sofa_w", 180.0, 0.0, deck, yaw=0.0)
    sofa(f, tag + "_sofa_e", 660.0, 0.0, deck, yaw=180.0)
    # View loungers between the trench and the glass rail, heads toward the slope.
    for i, ly in enumerate((-330.0, -110.0, 110.0, 330.0)):
        lounger(f, f"{tag}_vl{i}", 930.0, ly, deck)
    side_table(f, tag + "_st1", 930.0, -220.0, deck)
    side_table(f, tag + "_st2", 930.0, 220.0, deck)


def build_dressing(f, tag, deck, name):
    """Dining set, telescope, lava outcrops, planters, palms, gate piers, sign and festoon."""
    dining_set(f, tag + "_dine", -80.0, -520.0, deck)
    telescope(f, tag + "_scope", 960.0, 480.0, deck)
    # Lava-rock outcrops anchor the four corners; the front pair flanks the fire bowls.
    rock_cluster(f, tag + "_rock_fl", 850.0, -640.0, deck, seed=1)
    rock_cluster(f, tag + "_rock_fr", 850.0, 640.0, deck, seed=2)
    rock_cluster(f, tag + "_rock_bl", -920.0, -700.0, deck, seed=3)
    rock_cluster(f, tag + "_rock_br", -920.0, 700.0, deck, seed=4)
    planter_shrub(f, tag + "_p1", -160.0, 600.0, deck, big=True)
    palm_planter(f, tag + "_palm_a", 180.0, 660.0, deck)
    palm_planter(f, tag + "_palm_b", 180.0, -660.0, deck)
    f.palm(tag + "_palm_c", -350.0, 0.0, deck, 0.85)
    # Lit gate piers at the back gap (the hill path ties in here later).
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "darkstone", -TLX + 12.0, s * 225.0, deck, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 225.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    festoon(f, tag + "_fest", [(-880.0, -580.0), (-880.0, 580.0), (1020.0, 700.0), (1020.0, -700.0)], deck)
    # Sign: a lava blade wall just inside the view rail, lit name facing out over the view (+lx).
    f.box(f"{tag}_signwall", "darkstone", TLX - 52.0, -420.0, deck, deck + 230.0, 20.0, 400.0)
    f.text(f"{tag}_sign", name, TLX - 38.0, -420.0, deck + 135.0, 36.0, (255, 190, 120))


def build_lounge(b, plan, tag, name):
    """Queue one whole volcano lounge for a passed candidate. Nothing spawns until flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    deck = build_shell(f, tag, plan)
    build_bar_zone(f, tag, deck)
    build_lounge_zone(f, tag, deck)
    build_fire_zone(f, tag, deck)
    build_dressing(f, tag, deck, name)
    f.light(f"{tag}_fire_light", 420.0, 0.0, deck + 180.0, 2200.0, 3200.0, (255, 160, 80))
    f.light(f"{tag}_bar_light", -620.0, -380.0, deck + 310.0, 1600.0, 2600.0)
    f.light(f"{tag}_lounge_light", -620.0, 380.0, deck + 310.0, 1400.0, 2400.0)
    f.light(f"{tag}_view_light", 900.0, 0.0, deck + 140.0, 900.0, 2000.0, (255, 180, 110))
    return deck


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True
    # (the par_hilltop_lookouts / par_cliff_bars precedent). Sites still need dry traced
    # ground at every sample and a real view drop; see evaluate().
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    own = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in own:
        ea.destroy_actor(a)
    log(f"removed {len(own)} actors with prefix {P}")

    b = Batch()
    built = 0
    centres = []
    cands = candidates()
    log(f"candidates: {len(cands)} bay hill spokes (channel headings excluded)")

    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        for (bx, by) in centres:
            if math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING:
                log(f"skip {cand[3]} at ({plan['x']:.0f}, {plan['y']:.0f}): within "
                    f"{MIN_SPACING:.0f} cm of a lounge already built this run")
                break
        else:
            tag = f"t{built:02d}_"
            name = NAMES[built % len(NAMES)]
            hx = math.hypot(2 * TLX, 2 * TLY) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
            x0, x1 = plan["x"] - hx, plan["x"] + hx
            y0, y1 = plan["y"] - hx, plan["y"] + hx
            z0, z1 = plan["zlo"], plan["deck"] + 900.0
            if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} volcano lounge ({cand[3]})"):
                continue
            deck = build_lounge(b, plan, tag, name)
            clear.claim(x0, x1, y0, y1, z0, z1)
            centres.append((plan["x"], plan["y"]))
            built += 1
            bump("lounges")
            log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
                f"({cand[3]}; deck {deck:.0f}, {deck - WATER_Z:.0f} cm over the water, "
                f"ground {plan['zmin']:.0f}..{plan['zmax']:.0f}, {plan['drops']}/3 view lines)")

    b.flush()
    log(f"done: {built} volcano lounges, {COUNT}")
    if not built:
        log("WARNING: no hillside site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_VOLCANO_VIEW_LOUNGES DONE")
