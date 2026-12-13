"""par_hilltop_lookouts: Athens-style lookout terraces on the coast hills (job 373).

SWARM.md job table, row 373, word for word:
"| 373 | `par_hilltop_lookouts` | Athens-style lookout terraces on the coast hills: white stone terraces with rooftop-style bars, pergolas and views of the city | `phlx_` | `City/Paradise/Lookouts` |  | open |"

SWARM.md, "### Paradise hangouts (369-375, Dec 13): add-only", word for word: "More of Ryan's utopia
rule (\"Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with places
to hang out\"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` (on the water's surface for 371-372), invented names,
no people, no real brands, no browns on furniture. Never build on Ryan's tower or inside another job's
footprint; skip and log instead. 369 goes on roofs found the way `city_rooftops.py` finds them, never on
Ryan's tower. 371-372 keep clear of shipping lanes, the port piers and the marina berths; 371's islands
are new land pieces in the bay, kept off the River Walk inlet and keep-out (`rw_keepout.py`). 375 reads
the avenues from `outskirts_plan.py`. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar,
cross-check by another AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix phlx_, folder City/Paradise/Lookouts; engine shapes and existing materials
only, no new assets): up to 5 lookout terraces on the coast hills above the ship channel, each a white
stone terrace with a rooftop-style bar under a pergola, a lounge pergola with sofas, a fire-pit gathering
corner with loungers, a dining set, a brass telescope at the glass view rail, planters and palms, festoon
lights, a lit invented-name sign, and warm night lights. Every terrace faces the city centre across the
bay, so the view edge looks at the city.
Where: the coast-hill slopes on both sides of the ship channel (city_ocean.py heading HC 40 deg), at
angular offsets 27 and 33 deg off the channel centre (above and outside the channel_mansions house band
at 14/18/22 deg and the beach_channel coves at 15-22 deg, and clear of the channel cut itself), at radii
46000..61000 cm from the city centre. Candidate sites are tried radii-first; the first 5 that are dry,
gentle enough and clear are built, the rest (and any site with water or no ground under the terrace,
too steep for the plinth, or blocked) are skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with phlx_, and nothing else.
  It never moves, hides or deletes anything it did not make. Its "Removes" is nothing; it hides nothing.
- The whole channel reach lies inside city_clear's bay water rectangle, so the Clearance is made with
  allow_water=True (the coast_houses.py / channel_mansions.py precedent: the shore hills are dry land
  inside that rectangle). Every terrace footprint still needs dry traced ground at every sample; any
  water under the terrace skips the site.
- Every footprint is checked with city_clear.Clearance before anything is placed and claimed after.
  Units are centimetres, z is up. Slope comes from traced ground only, never a guessed height.
- No people, no real brands, invented names only. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_hilltop_lookouts.py"
Log: par_hilltop_lookouts.txt next to this script.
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

P = "phlx_"
FOLDER = "City/Paradise/Lookouts"

# Siting, in the ship-channel frame (city_ocean.py: HC 40 deg, cut half width HW 12 + falloff HF 10).
HC = 40.0
WATER_Z = -3750.0
D_OFFS = (27.0, 33.0)          # outside the mansions (14/18/22) and beach coves (15-22), clear of the cut
RADII = (46000.0, 51000.0, 56000.0, 61000.0)
SIDES = (-1.0, 1.0)
MAXB = 5                       # at most five terraces; the brief is plural terraces, not a hillside of them

TLX = 950.0                    # terrace half-depth (lx, +lx faces the city)
TLY = 700.0                    # terrace half-width (ly)
MAX_RANGE = 700.0              # max traced-ground range under a terrace the plinth can step into
FOUND_BELOW = 100.0            # foundation walls start this far under the lowest traced ground

NAMES = ["THEA SKY BAR", "AGORA VIEW", "KIMA LOOKOUT", "NISI TERRA", "ELIA ROOFTOP", "PETRA SKY"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch.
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
    """A low white parapet wall with a limestone cap along local x at (ly)."""
    f.box(f"{tag}_par", "white", (lx0 + lx1) / 2.0, ly, ztop, ztop + h, abs(lx1 - lx0), 24.0)
    f.box(f"{tag}_cap", "limestone", (lx0 + lx1) / 2.0, ly, ztop + h, ztop + h + 8.0, abs(lx1 - lx0), 32.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low white parapet wall with a limestone cap along local y at (lx)."""
    f.box(f"{tag}_par", "white", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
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


def stool_row(f, tag, lx0, n, ly, ztop, step=70.0):
    for i in range(n):
        lx = lx0 + i * step
        f.cyl(f"{tag}_seat", "cream", lx, ly, ztop + 72.0, ztop + 80.0, 21.0)
        f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 72.0, 3.5)
        f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 20.0)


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
    """The stone terrace: foundation ring walls down past the lowest ground, slab, paver deck, parapets
    on three sides and a glass view rail on the city side (+lx). Returns the deck top."""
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


def build_bar(b, f, tag, deck):
    """Rooftop-style bar under a pergola at the back of the terrace: counter, stools, lit back bar."""
    cx, cy = -480.0, -330.0
    pergola(f, tag + "_bar", cx, cy, 640.0, 560.0, deck)
    f.box(f"{tag}_counter", "blackmetal", cx + 120.0, cy, deck, deck + 104.0, 90.0, 420.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 120.0, cy, deck + 104.0, deck + 112.0, 104.0, 436.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 164.0, cy, deck + 20.0, deck + 26.0, 4.0, 380.0)
    stool_row(f, tag, cx + 220.0, 3, cy, deck)
    # back bar: two posts, three lit shelves with bottles, glow strip on top
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 190.0, cy + 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 190.0, cy - 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 196.0, cy, deck, deck + 230.0, 8.0, 424.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 178.0, cy, z, z + 5.0, 40.0, 360.0)
        for j in range(7):
            ly = cy - 150.0 + j * 50.0
            mk = ("bulb", "warm", "glass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, cx - 178.0, ly, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", cx - 176.0, cy, deck + 218.0, deck + 224.0, 6.0, 360.0)


def build_lounge(b, f, tag, deck):
    """Lounge pergola with two facing sofas and a coffee table."""
    cx, cy = -480.0, 330.0
    pergola(f, tag + "_lounge", cx, cy, 640.0, 560.0, deck)
    sofa(f, tag + "_sofa_a", cx - 40.0, cy + 150.0, deck, yaw=-90.0)
    sofa(f, tag + "_sofa_b", cx - 40.0, cy - 150.0, deck, yaw=90.0)
    coffee_table(f, tag, cx - 40.0, cy, deck)


def build_fire_corner(b, f, tag, deck):
    """Fire-pit gathering corner with four loungers facing the embers."""
    cx, cy = 480.0, -330.0
    f.cyl(f"{tag}_fire", "stone", cx, cy, deck, deck + 48.0, 68.0)
    f.cyl(f"{tag}_embers", "bulb", cx, cy, deck + 40.0, deck + 62.0, 55.0)
    f.cyl(f"{tag}_rim", "steel", cx, cy, deck + 48.0, deck + 58.0, 70.0)
    lounger(f, tag + "_lg_n", cx, cy + 220.0, deck, yaw=-90.0)
    lounger(f, tag + "_lg_s", cx, cy - 220.0, deck, yaw=90.0)
    lounger(f, tag + "_lg_e", cx + 220.0, cy, deck, yaw=180.0)
    lounger(f, tag + "_lg_w", cx - 220.0, cy, deck)
    planter_shrub(f, tag + "_fp1", cx + 260.0, cy + 470.0, deck, big=True)
    planter_shrub(f, tag + "_fp2", cx + 260.0, cy - 260.0, deck)


def build_dining_view(b, f, tag, deck):
    """Dining set and the brass telescope at the view rail."""
    dining_set(f, tag, 480.0, 330.0, deck)
    telescope(f, tag, 700.0, 0.0, deck)
    planter_shrub(f, tag + "_dv1", 620.0, 560.0, deck)
    planter_shrub(f, tag + "_dv2", 620.0, -560.0, deck)


def build_dressing(b, f, tag, deck, name):
    """Festoon lights, palms, gate piers, sign wall and night lights."""
    festoon(f, tag, [(-820.0, -560.0), (-820.0, 560.0), (820.0, 560.0), (820.0, -560.0)], deck)
    # palms stand freestanding outside the festoon loop, clear of the wires and poles
    f.palm(tag + "_palm_n", -880.0, 600.0, deck, 0.8)
    f.palm(tag + "_palm_s", -880.0, -600.0, deck, 0.8)
    planter_shrub(f, tag + "_g1", -810.0, 420.0, deck, big=True)
    planter_shrub(f, tag + "_g2", -810.0, -420.0, deck, big=True)
    # gate piers at the back edge (the path up the hill ties in here later)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 250.0, deck, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 250.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    # sign: a stone blade wall near the view edge with the lit name facing the city (+lx)
    f.box(f"{tag}_signwall", "stone", 880.0, -400.0, deck, deck + 250.0, 20.0, 520.0)
    f.text(f"{tag}_sign", name, 892.0, -400.0, deck + 150.0, 44.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", -480.0, -330.0, deck + 320.0, 1800.0, 2600.0)
    f.light(f"{tag}_lounge_light", -480.0, 330.0, deck + 320.0, 1500.0, 2400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole channel reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # coast_houses.py / channel_mansions.py precedent). Terrace sites still need dry traced ground at
    # every sample; any water under a terrace skips the site.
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
        if abs(doff) < 24.0:
            continue  # never inside the channel cut or the mansion/beach band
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
        ztop = f0 + 420.0
        x0, x1, y0, y1 = x - 1500.0, x + 1500.0, y - 1500.0, y + 1500.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} terrace"):
            continue
        deck = build_shell(b, f, tag, zlo, f0)
        build_bar(b, f, tag, deck)
        build_lounge(b, f, tag, deck)
        build_fire_corner(b, f, tag, deck)
        build_dining_view(b, f, tag, deck)
        build_dressing(b, f, tag, deck, name)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        built += 1
        bump("terraces")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"(r {r:.0f}, {'east' if side > 0 else 'west'} slope, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} terraces, {COUNT}")
    if not built:
        log("WARNING: no lookout terrace found a clear hill site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_HILLTOP_LOOKOUTS DONE")
