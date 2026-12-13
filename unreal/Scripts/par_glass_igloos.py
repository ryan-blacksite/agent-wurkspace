"""par_glass_igloos: glass igloo lounges on the hilltops (job 824).

SWARM.md job table, row 824, word for word:
"| 824 | `par_glass_igloos` | Glass igloo lounges on the hilltops: clear domes with sofas and fire tables for night views | `pgigx_` | `City/Paradise/GlassIgloos` |  | open |"

SWARM.md, "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)", word for word (the
part that governs this job): "818-837 are add-only hangouts for every family, with the same
rules as 739-758: own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing, invented names, no people, no
real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
The rideable ones (819 wave rider park, 821 sky trams, 826 resort river rapids, 834 dune
buggy park) must be usable by the user. Anything in the bay stays clear of every boat lane.
Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pgigx_, folder City/Paradise/GlassIgloos; engine shapes and
existing materials only, no new assets): up to 3 glass-igloo lounge terraces on hilltops,
each a stone terrace plinth (foundation ring walls, slab, paver field with dark border
strips, parapets on the back and sides, a glass view rail on the city side) carrying TWO
clear glass domes side by side. Each dome is a squashed glass hemisphere on a steel base
ring with twelve steel meridian ribs, two latitude rings and an apex vent cap, entered
through a curved framed glass door following the dome profile at its back, with a stone step. Inside each dome,
on a dark stone hearth disc: a curved six-segment sofa banquette facing the view, two
ottomans, a central fire table (dark pedestal, light stone top, steel fire bowl with
glowing embers and a segmented glass wind guard), a pendant globe light over the fire and
one warm shadowless point light. Around the domes on the terrace: a service counter with
stools and a lit back-bar shelf unit with bottles, a bench, two telescopes with brass
bells at the view rail, a low viewing bench, festoon lights along the back and front edges and the
sides (clear of the domes), low bollard path lights by the gate and the dome doors,
corner planters with clipped shrubs, gate piers, and a stone sign wall with the terrace's
lit invented name facing the entry gate. Every terrace faces the city centre, so the
dome fronts look straight out over the drop at the night city.

Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut (heading
  HC 40 deg), at angular offsets 74 and 81 deg off the centreline -- outside every earlier
  hill band (channel mansions 14/18/22, cliff bars 16/20/24, hilltop lookouts 27/33, olive
  terraces 38/44, cliff restaurants 40/46, hot springs 39/45, sunset swings and rooftop
  tavernas 50/56, stargazing decks 62/68, cliff slides 26/42, luge 30/36/48, sun decks
  30/36, cave bars 19/30/36) -- at radii 48000..66000 cm, tried first.
- Bay far-coast hills: radial spokes every 20 deg starting at -14 deg (outside 32 deg of
  the channel heading, the shipping lane, and offset from the stargazing/swing spokes)
  at radii 70000 and 78000 cm, tried next, up to 3 terraces in total. Built centres keep
  14 km apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four terrace
  corners (rw_keepout.py), outside the port search box (district_plan.PORT_SEARCH, 3 km
  margin), dry traced ground at every terrace sample, ground spread at most 600 cm under
  the terrace, the deck at least 400 cm over the water (hilltop guard), a real outlook
  (ground 15 m past the front rail at least 150 cm below the deck at two of three sample
  lines, so the domes look out over open air, not into a hill), and a real clear footprint
  (city_clear.Clearance, which is also what keeps every earlier paradise and hangout job's
  pieces untouched: the scan covers all actors whatever their prefix, and anything in the
  way fails the check). Anything failing a test is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is
  made with allow_water=True (the par_hilltop_lookouts / par_stargazing_decks precedent:
  the shore hills are dry land inside that rectangle). The dry-ground, height-over-water
  and outlook sampling above is the real water guard; no terrace stands on water.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pgigx_, and
  nothing else. It never moves, hides, re-materials or deletes anything it did not make.
  Its "Removes" is nothing; it hides nothing. Materials are all loaded and checked before
  anything is destroyed, so a missing asset stops the run before anything is removed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed
  for that site and claimed afterwards. Repeated parts are instanced (one ISM actor per
  part and material), so a dome's ribs, rings and sofa segments are instances, not actors.
- Units are centimetres, z is up. Heights come from traced ground only (`clear.ground`),
  never a guessed height. No people, no real brands, invented names only, no browns on
  furniture. Point lights cast no shadows (2 per terrace, 6 at most).

Run in the live editor (PC session only):
    py "Scripts/par_glass_igloos.py"
Log: par_glass_igloos.txt next to this script.
Model: Muse Ember 1.1 Free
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
import district_plan as DP  # noqa: E402 -- import-safe, no Unreal calls
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pgigx_"
FOLDER = "City/Paradise/GlassIgloos"

WATER_Z = -3750.0
HC = 40.0                       # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (74.0, 81.0)     # deg off the centreline, each side: outside every earlier hill band
CHANNEL_RADII = (48000.0, 54000.0, 60000.0, 66000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-14, 181, 20) if abs(h - HC) > 32.0)
BAY_RADII = (70000.0, 78000.0)
PORT_PAD = 3000.0               # margin round district_plan.PORT_SEARCH
MAXB = 3                        # at most three terraces; the brief is plural lounges, not a hillside of them
MIN_SEP = 14000.0               # built centres keep 14 km apart

TLX = 1100.0                    # terrace half-depth (lx, +lx faces the city view)
TLY = 850.0                     # terrace half-width (ly)
MAX_RANGE = 600.0               # max traced-ground spread under a terrace the plinth can step into
FOUND_BELOW = 100.0             # foundation walls start this far under the lowest traced ground
MIN_OVER_WATER = 400.0          # hilltop guard: the deck must stand this far over the water
DROP_PAST_RAIL = 150.0          # outlook guard: ground 15 m past the front rail this far under the deck
CHECK_TOP = 430.0               # clearance box top over the deck (dome vent tops near deck+370)

# The two domes on each terrace: centre lx, centre ly, equator radius, dome height over the deck.
DOMES = ((250.0, 410.0, 370.0, 310.0), (250.0, -430.0, 300.0, 260.0))

NAMES = ["FIORD VIEW", "AURORA IGLOO", "NORD SKY", "KRISTAL REST", "SOLACE DOME"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "domeglass": ["/Game/City/Enterable/M_Enterable_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/City/Rooftops/M_Roof_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
LOG = []
COUNT = {}
MAX_LIGHTS = 12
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
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing assets loaded, none created; text material present")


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


# Glass must not cast a sun shadow into the lounge (or the point light's dome would read dark at noon).
NO_SHADOW = ("glow", "bulb", "glass", "warm")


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

    def bar(self, label, mk, p0, p1, w, h):
        """A straight bar of section w (local y) x h (local z) from world point p0 to p1.
        Positive pitch raises the local +x end (toward p1 when p1 is higher), per the
        Dec 13 fix notes: pitch = atan2(dz, horizontal)."""
        cx, cy, cz, yaw, pitch, ln = aim(p0, p1)
        if ln < 0.5 or min(w, h) < 0.4:
            return
        self._put(label, CUBE, mk, xform(cx, cy, cz, yaw, pitch, 0.0, ln / 100.0, w / 100.0, h / 100.0))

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
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        log(f"  light cap ({MAX_LIGHTS}) reached: {label} skipped, emissive only")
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def aim(p0, p1):
    """Centre, yaw, pitch and length for a bar whose local +x runs from world point p0 to p1."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    hl = math.hypot(dx, dy)
    if hl > 1e-6:
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, hl))
    else:
        yaw = 0.0
        pitch = 90.0 if dz >= 0.0 else -90.0
    return ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
            yaw, pitch, math.sqrt(hl * hl + dz * dz))


class Frame:
    """A local frame: lx forward (toward the city view), ly left, z absolute. Parts take z0..z1."""

    def __init__(self, b, ox, oy, yaw=0.0):
        self.b, self.ox, self.oy, self.yaw = b, ox, oy, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def pt(self, lx, ly, z):
        x, y = self.world(lx, ly)
        return (x, y, z)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def bar(self, label, mk, p0, p1, w, h):
        """A bar between local points p0, p1, each (lx, ly, z absolute)."""
        self.b.bar(label, mk, self.pt(*p0), self.pt(*p1), w, h)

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
def candidates():
    """(x, y, yaw, desc) for every terrace site: channel slopes first (radii out), then bay spokes.
    yaw faces the city centre."""
    out = []
    for r in CHANNEL_RADII:
        for s in (-1.0, 1.0):
            for d in CHANNEL_OFFS:
                a = math.radians(HC + s * d)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(-y, -x))
                out.append((x, y, yaw, f"channel r {r:.0f} off {s * d:+.0f}"))
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head {h:.0f} r {r:.0f}"))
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


def outlook_ok(clear, ox, oy, yaw, deck):
    """True when the ground 15 m past the front rail drops at least DROP_PAST_RAIL under the deck
    on at least two of three sample lines, so the domes look out over open air, not into a hill."""
    good = 0
    for ly in (-350.0, 0.0, 350.0):
        x, y = rel(ox, oy, yaw, TLX + 1500.0, ly)
        z = clear.ground(x, y)
        if z is not None and deck - z >= DROP_PAST_RAIL:
            good += 1
    return good >= 2


# ------------------------------------------------------------------ small builders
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
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A low stone planter with soil and a clipped shrub of three offset leaf masses."""
    r = 72.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 52.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 46.0, ztop + 53.0, r - 8.0)
    f.ell(f"{tag}_bush", "leaf", lx, ly, ztop + 100.0, r * 0.82, r * 0.82, 50.0)
    f.ell(f"{tag}_bush2", "leafb", lx + r * 0.32, ly - r * 0.22, ztop + 84.0, r * 0.5, r * 0.5, 34.0)
    f.ell(f"{tag}_bush3", "leaf", lx - r * 0.28, ly + r * 0.26, ztop + 88.0, r * 0.44, r * 0.44, 30.0)


def bollard(f, tag, lx, ly, ztop):
    """A low path light: a dark bollard with a steel collar and a warm glowing cap."""
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 58.0, 5.5)
    f.cyl(f"{tag}_collar", "steel", lx, ly, ztop + 58.0, ztop + 64.0, 7.0)
    f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 64.0, ztop + 72.0, 13.0, 13.0)


def festoon(f, tag, runs, deck):
    """Dark poles at every run endpoint, with sagging lit wires (bar segments between 3D points)
    along each run. runs is a list of ((lx, ly), (lx, ly)) local pairs."""
    ends = []
    for p0, p1 in runs:
        for p in (p0, p1):
            if p not in ends:
                ends.append(p)
    for (lx, ly) in ends:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, deck, deck + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, deck + 300.0, deck + 308.0, 10.0, 10.0)
    for (p0, p1) in runs:
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 60.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, deck + 300.0 - sag)
            if prev is not None:
                f.bar(f"{tag}_wire", "blackmetal", prev, p, 2.0, 2.0)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 5.5, 4.5, 4.5, 4.5)
            prev = p


def telescope(f, tag, lx, ly, deck):
    """A brass-and-dark telescope on a forked stand at the view rail, tube aimed up toward +lx."""
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, deck, deck + 8.0, 26.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, deck + 8.0, deck + 125.0, 4.5)
    f.box(f"{tag}_hub", "blackmetal", lx, ly, deck + 125.0, deck + 138.0, 10.0, 10.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fork", "blackmetal", lx, ly + s * 14.0, deck + 125.0, deck + 145.0, 6.0, 5.0)
    f.bar(f"{tag}_axle", "steel", (lx, ly - 14.0, deck + 132.0), (lx, ly + 14.0, deck + 132.0), 5.0, 5.0)
    hub = (lx, ly, deck + 132.0)
    elev = math.radians(38.0)
    d = (math.cos(elev), 0.0, math.sin(elev))

    def along(t):
        return (hub[0] + d[0] * t, hub[1] + d[1] * t, hub[2] + d[2] * t)

    f.bar(f"{tag}_tube", "darkmetal", along(-34.0), along(42.0), 17.0, 17.0)
    f.bar(f"{tag}_bell", "brass", along(36.0), along(52.0), 24.0, 24.0)
    f.bar(f"{tag}_eye", "blackmetal", along(-34.0), along(-46.0), 8.0, 8.0)


# ------------------------------------------------------------------ terrace shell
def build_shell(b, f, tag, zlo, f0):
    """The stone terrace: foundation ring walls down past the lowest ground, slab, paver deck,
    dark border strips, parapets on the back and sides, a glass view rail on the city side (+lx).
    Returns the deck top."""
    w, d = TLX * 2.0, TLY * 2.0
    f.box(f"{tag}_found_f", "stone", TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", -TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY, zlo, f0, w - 120.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY, zlo, f0, w - 120.0, 120.0)
    f.box(f"{tag}_found_x1", "stone", 0.0, 0.0, zlo, f0, 100.0, d)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    deck = f0 + 7.0
    # paver field inside the border strips: 110 cm module with 2 cm joints, sunk into the slab
    # so no faces are coplanar
    bw = 26.0
    bx0, bx1, by0, by1 = -TLX + bw, TLX - bw, -TLY + bw, TLY - bw
    nx = max(1, int(round((bx1 - bx0) / 110.0)))
    ny = max(1, int(round((by1 - by0) / 110.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", bx0 + (i + 0.5) * (bx1 - bx0) / nx,
                   by0 + (j + 0.5) * (by1 - by0) / ny,
                   f0 + 4.5, (bx1 - bx0) / nx - 2.0, (by1 - by0) / ny - 2.0, 5.0)
    # dark border strips butted edge to edge round the field
    f.box(f"{tag}_bord_n", "darkstone", 0.0, TLY - bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -TLY + bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_e", "darkstone", TLX - bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -TLX + bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    # a brass trim line along the front lip so the view edge reads finished at night
    f.box(f"{tag}_trim", "brass", TLX - bw / 2.0, 0.0, deck, deck + 3.0, 6.0, d - 2 * bw)
    # parapets on the two side edges, running the full depth; the back edge gets two runs
    # leaving a gate gap at ly +-310, ending at the side walls' inner faces (butt joints,
    # no overlapping tops)
    parapet(f, f"{tag}_side_n", -TLX, TLX, TLY - 12.0, deck)
    parapet(f, f"{tag}_side_s", -TLX, TLX, -TLY + 12.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 12.0, 310.0, TLY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 24.0, -310.0, deck)
    # glass view rail on the city edge (+lx), running into the side parapets at both ends
    # (side walls now run the full depth, so the back corners butt shut with no notch and
    # no overlapping tops: back runs end at the side walls' inner faces)
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 24.0, TLY - 24.0, deck)
    return deck


# ------------------------------------------------------------------ one igloo dome
def build_fire_table(g, tag, deck):
    """The central fire table on the hearth: pedestal, stone top, steel bowl, glowing embers
    mounded above the rim, and a segmented glass wind guard standing on the top."""
    base = deck + 3.0                       # hearth disc top
    g.cyl(f"{tag}_ft_ped", "darkstone", 0.0, 0.0, base, base + 52.0, 48.0)
    g.cyl(f"{tag}_ft_top", "stonelight", 0.0, 0.0, base + 52.0, base + 60.0, 68.0)
    g.cyl(f"{tag}_ft_bowl", "steel", 0.0, 0.0, base + 60.0, base + 72.0, 44.0)
    g.cyl(f"{tag}_ft_embers", "bulb", 0.0, 0.0, base + 68.0, base + 76.0, 36.0)
    for k in range(5):
        a = math.radians(k * 72.0 + 20.0)
        r = 16.0 + (k % 2) * 9.0
        g.ell(f"{tag}_ft_coal", "glow", r * math.cos(a), r * math.sin(a), base + 77.0, 9.0, 8.0, 6.0)
    for k in range(8):
        a = math.radians(k * 45.0 + 22.5)
        g.boxc(f"{tag}_ft_guard", "domeglass", 54.0 * math.cos(a), 54.0 * math.sin(a),
               base + 60.0 + 13.0, 2.0, 38.0, 26.0, yaw=math.degrees(a) + 90.0)
    bump("fire tables")


def build_sofa(g, tag, radius, deck):
    """A curved six-segment banquette on the back half of the dome (facing +lx over the fire),
    with cream seat and back cushions, navy pillows on two segments, and two ottomans."""
    base = deck + 3.0                       # hearth disc top
    seg_len = 2.0 * radius * math.sin(math.radians(12.0)) - 4.0
    for idx, adeg in enumerate((-60.0, -36.0, -12.0, 12.0, 36.0, 60.0)):
        a = math.radians(adeg)
        ux, uy = -math.cos(a), math.sin(a)          # radially outward from the dome centre
        cx, cy = radius * ux, radius * uy
        theta = 180.0 - adeg                        # direction of ux, uy in degrees
        g.box(f"{tag}_sofa_base", "blackmetal", cx, cy, base, base + 30.0, 60.0, seg_len, yaw=theta)
        g.box(f"{tag}_sofa_seat", "cream", cx - 3.0 * ux, cy - 3.0 * uy, base + 30.0, base + 46.0,
              56.0, seg_len - 4.0, yaw=theta)
        g.box(f"{tag}_sofa_back", "blackmetal", cx + 32.0 * ux, cy + 32.0 * uy, base + 26.0, base + 82.0,
              14.0, seg_len, yaw=theta)
        g.box(f"{tag}_sofa_cush", "cream", cx + 24.0 * ux, cy + 24.0 * uy, base + 34.0, base + 78.0,
              8.0, seg_len - 6.0, yaw=theta)
        if idx in (1, 4):
            pa = math.radians(theta + 14.0)
            pr = radius + 8.0
            g.box(f"{tag}_sofa_pillow", "navy", pr * math.cos(pa), pr * math.sin(pa),
                  base + 46.0, base + 82.0, 12.0, 38.0, yaw=theta + 44.0)
    for s in (-1.0, 1.0):
        a = math.radians(50.0 * s)
        ox, oy = (radius - 10.0) * math.cos(a), (radius - 10.0) * math.sin(a)
        g.box(f"{tag}_ott_base", "blackmetal", ox, oy, base, base + 30.0, 52.0, 68.0, yaw=50.0 * s)
        g.box(f"{tag}_ott_cush", "cream", ox, oy, base + 30.0, base + 44.0, 50.0, 66.0, yaw=50.0 * s)
    bump("sofa segments", 6)


def build_dome(b, f, tag, cx, cy, radius, height, deck):
    """One glass igloo: framed glass hemisphere, back entry door, hearth, curved sofa, fire
    table and pendant light. Centre (cx, cy) is in the site frame; g is the dome frame."""
    g = f.sub(cx, cy)
    # glass hemisphere: a squashed ellipsoid centred on the deck, its lower half buried in the
    # terrace slab (the slab is solid under the whole dome footprint, so nothing shows outside)
    g.ell(f"{tag}_glass", "domeglass", 0.0, 0.0, deck, radius, radius, height)
    # steel base ring round the equator, one bar per segment, joints meeting at the points
    ring_pts = []
    for k in range(24):
        a = math.radians(k * 15.0)
        ring_pts.append(((radius + 6.0) * math.cos(a), (radius + 6.0) * math.sin(a), deck + 6.0))
    for k in range(24):
        g.bar(f"{tag}_bring", "steel", ring_pts[k], ring_pts[(k + 1) % 24], 10.0, 14.0)
    # twelve meridian ribs from the base ring up to the apex cap
    for k in range(12):
        th = math.radians(k * 30.0)
        prev = None
        for phi_deg in (0.0, 22.0, 45.0, 68.0, 90.0):
            ph = math.radians(phi_deg)
            pt = ((radius + 7.0) * math.cos(ph) * math.cos(th),
                  (radius + 7.0) * math.cos(ph) * math.sin(th),
                  deck + (height + 7.0) * math.sin(ph))
            if prev is not None:
                g.bar(f"{tag}_rib", "steel", prev, pt, 9.0, 6.0)
            prev = pt
    # two latitude rings strapped round the glass
    for phi_deg in (35.0, 62.0):
        ph = math.radians(phi_deg)
        rr = (radius + 7.0) * math.cos(ph)
        zz = deck + (height + 7.0) * math.sin(ph)
        pts = [(rr * math.cos(math.radians(k * 15.0)), rr * math.sin(math.radians(k * 15.0)), zz)
               for k in range(24)]
        for k in range(24):
            g.bar(f"{tag}_lat", "steel", pts[k], pts[(k + 1) % 24], 6.0, 10.0)
    # apex vent cap and stack
    g.cyl(f"{tag}_cap", "darkmetal", 0.0, 0.0, deck + height - 6.0, deck + height + 24.0, 58.0)
    g.cyl(f"{tag}_vent", "steel", 0.0, 0.0, deck + height + 24.0, deck + height + 52.0, 20.0)
    g.cyl(f"{tag}_ventcap", "darkmetal", 0.0, 0.0, deck + height + 52.0, deck + height + 60.0, 30.0)
    # entry door on the back (-lx), following the dome profile: three pitched glass segments
    # on the ellipsoid surface between segmented side posts and a centre stile, with glazing
    # rails at the joints and the head, outside pull handles on standoffs, a warm strip in
    # the head rail's outer face, and a stone step butted to the posts. A flat door would
    # stand off the curving glass by most of a metre at the top; these segments hug it.
    def back_x(zrel, ly=0.0):
        """Local lx of the dome surface at height zrel over the deck and sideways offset ly."""
        return -math.sqrt(max(radius * radius - ly * ly - (radius * zrel / height) ** 2, 1.0))

    def profile_alpha(zrel, ly=0.0):
        """Tilt (deg from vertical) of the dome profile at height zrel, offset ly."""
        q = abs(back_x(zrel, ly))
        return math.degrees(math.atan((radius * radius * zrel / (height * height)) / q))

    for (za, zb) in ((0.0, 72.0), (72.0, 144.0), (144.0, 205.0)):
        zm = (za + zb) / 2.0
        seglen = math.hypot(back_x(zb) - back_x(za), zb - za) + 6.0
        g.boxc(f"{tag}_doorleaf", "domeglass", back_x(zm), 0.0, deck + zm, 4.0, 132.0, seglen,
               pitch=-profile_alpha(zm))
        g.boxc(f"{tag}_doorstile", "darkmetal", back_x(zm), 0.0, deck + zm, 8.0, 8.0, seglen,
               pitch=-profile_alpha(zm))
        for s in (-1.0, 1.0):
            plen = math.hypot(back_x(zb, s * 72.0) - back_x(za, s * 72.0), zb - za) + 6.0
            g.boxc(f"{tag}_doorpost", "darkmetal", back_x(zm, s * 72.0), s * 72.0, deck + zm,
                   14.0, 14.0, plen, pitch=-profile_alpha(zm, s * 72.0))
    for (zrel, rh) in ((6.0, 12.0), (72.0, 12.0), (144.0, 12.0), (205.0, 14.0)):
        g.boxc(f"{tag}_doorrail", "darkmetal", back_x(zrel), 0.0, deck + zrel, 16.0, 158.0, rh,
               pitch=-profile_alpha(zrel))
    atop = math.radians(profile_alpha(205.0))
    g.boxc(f"{tag}_doorstrip", "bulb", back_x(205.0) - 11.0 * math.cos(atop), 0.0,
           deck + 205.0 + 11.0 * math.sin(atop), 6.0, 130.0, 7.0, pitch=-profile_alpha(205.0))
    for s in (-1.0, 1.0):
        ly = s * 13.0
        grip = [(back_x(zrel, ly) - 10.0, ly, deck + zrel) for zrel in (96.0, 119.0, 142.0)]
        for p0, p1 in zip(grip, grip[1:]):
            g.bar(f"{tag}_doorhandle", "steel", p0, p1, 3.5, 3.5)
        for p in (grip[0], grip[-1]):
            g.bar(f"{tag}_handlemt", "steel", (p[0] + 12.0, p[1], p[2]), p, 3.0, 3.0)
    g.box(f"{tag}_doorstep", "stone", -radius - 48.0, 0.0, deck - 5.0, deck + 1.0, 96.0, 180.0)
    bollard(g, f"{tag}_doorboll", -radius - 150.0, 165.0, deck)
    # hearth disc, sofa banquette, fire table, pendant globe and its warm light
    g.cyl(f"{tag}_hearth", "darkstone", 0.0, 0.0, deck, deck + 3.0, radius - 75.0)
    build_sofa(g, tag, radius * 0.58, deck)
    build_fire_table(g, tag, deck)
    g.cyl(f"{tag}_pend_mount", "steel", 0.0, 0.0, deck + height - 18.0, deck + height - 1.0, 15.0)
    g.cyl(f"{tag}_pend_cord", "blackmetal", 0.0, 0.0, deck + height - 108.0, deck + height - 16.0, 1.2)
    g.ell(f"{tag}_pend_globe", "bulb", 0.0, 0.0, deck + height - 118.0, 12.0, 12.0, 12.0)
    g.light(f"{tag}_light", 0.0, 0.0, deck + height - 118.0, 650.0, 850.0)
    bump("domes")


# ------------------------------------------------------------------ terrace dressing
def build_service_bar(f, tag, deck):
    """A service counter with stools and a lit back-bar shelf unit at the back of the terrace,
    clear of the gate path (gate gap is ly +-310 at the back edge)."""
    cx, cy = -720.0, -430.0
    f.box(f"{tag}_counter", "darkstone", cx, cy, deck, deck + 102.0, 70.0, 320.0)
    f.box(f"{tag}_ctop", "stonelight", cx, cy, deck + 102.0, deck + 110.0, 86.0, 336.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 37.0, cy, deck + 20.0, deck + 26.0, 4.0, 260.0)
    for ly in (-540.0, -430.0, -320.0):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 75.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 75.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 75.0, ly, deck, deck + 8.0, 20.0)
    # back-bar unit behind the counter: posts, dark panel, two lit shelves with bottles
    bx = -850.0
    for ly in (-584.0, -276.0):
        f.box(f"{tag}_bb_post", "blackmetal", bx, ly, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", bx, cy, deck, deck + 230.0, 8.0, 320.0)
    for z in (deck + 70.0, deck + 120.0):
        f.box(f"{tag}_bb_shelf", "stonelight", bx + 22.0, cy, z, z + 5.0, 36.0, 260.0)
        for j in range(5):
            ly = cy - 80.0 + j * 40.0
            mk = ("bulb", "warm", "domeglass")[j % 3]
            f.cyl(f"{tag}_bottle", mk, bx + 22.0, ly, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", bx + 6.0, cy, deck + 208.0, deck + 216.0, 4.0, 290.0)


def build_back_bench(f, tag, deck):
    """A low bench with a back pad at the back-left of the terrace, facing the domes and view."""
    cx, cy = -720.0, 430.0
    for ly in (cy - 110.0, cy + 110.0):
        f.box(f"{tag}_bench_leg", "blackmetal", cx, ly, deck, deck + 42.0, 36.0, 20.0)
    f.box(f"{tag}_bench_seat", "stonelight", cx, cy, deck + 42.0, deck + 50.0, 48.0, 280.0)
    f.box(f"{tag}_bench_back", "blackmetal", cx - 29.0, cy, deck, deck + 90.0, 10.0, 280.0)
    f.box(f"{tag}_bench_pad", "cream", cx - 21.0, cy, deck + 54.0, deck + 86.0, 6.0, 260.0)


def build_front(f, tag, deck):
    """Telescopes at the view rail and a low padded viewing bench between them."""
    telescope(f, f"{tag}_scope_l", 860.0, 320.0, deck)
    telescope(f, f"{tag}_scope_r", 860.0, -320.0, deck)
    for ly in (-120.0, 120.0):
        f.box(f"{tag}_vbench_leg", "blackmetal", 830.0, ly, deck, deck + 42.0, 34.0, 20.0)
    f.box(f"{tag}_vbench_seat", "stonelight", 830.0, 0.0, deck + 42.0, deck + 50.0, 42.0, 300.0)
    f.box(f"{tag}_vbench_pad", "cream", 830.0, 0.0, deck + 50.0, deck + 58.0, 36.0, 280.0)


def build_dressing(f, tag, deck, name):
    """Festoon runs clear of the domes, gate bollards and piers, corner planters, and the
    lit name sign on a stone wall facing the entry gate."""
    festoon(f, tag, [
        ((-930.0, -700.0), (-930.0, 700.0)),
        ((-930.0, 700.0), (-250.0, 700.0)),
        ((-930.0, -700.0), (-250.0, -700.0)),
        ((930.0, -700.0), (930.0, 700.0)),
    ], deck)
    for s in (-1.0, 1.0):
        bollard(f, f"{tag}_gateboll", -950.0, s * 190.0, deck)
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 280.0, deck - 7.0, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 280.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    planter_shrub(f, tag + "_p_bl", -850.0, 620.0, deck, big=True)
    planter_shrub(f, tag + "_p_br", -830.0, -710.0, deck, big=True)
    planter_shrub(f, tag + "_p_fl", 860.0, 620.0, deck)
    planter_shrub(f, tag + "_p_fr", 860.0, -620.0, deck)
    # sign wall inside the back-left, its name facing back through the gate gap (-lx side):
    # the wall spans ly 240..620, clear of the back-left planter and the festoon poles
    f.box(f"{tag}_signwall", "stone", -990.0, 430.0, deck, deck + 215.0, 18.0, 380.0)
    f.box(f"{tag}_signcap", "limestone", -990.0, 430.0, deck + 215.0, deck + 223.0, 26.0, 396.0)
    f.text(f"{tag}_sign", name, -1001.0, 430.0, deck + 128.0, 40.0, (255, 214, 160), yaw=180.0)


def build_site(b, f, tag, zlo, f0, name):
    deck = build_shell(b, f, tag, zlo, f0)
    for i, (cx, cy, radius, height) in enumerate(DOMES):
        build_dome(b, f, f"{tag}d{i}_", cx, cy, radius, height, deck)
    build_service_bar(f, tag, deck)
    build_back_bench(f, tag, deck)
    build_front(f, tag, deck)
    build_dressing(f, tag, deck, name)
    return deck


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole coast/basin reach sits inside city_clear's bay-water plan rectangles, so
    # allow_water=True (the par_hilltop_lookouts / par_stargazing_decks precedent). Sites
    # still need dry traced ground at every sample, height over the water, and an outlook;
    # any water under a terrace skips the site.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = 0
    done_xy = []
    x0p, x1p, y0p, y1p = DP.PORT_SEARCH
    for (x, y, yaw, desc) in candidates():
        if built >= MAXB:
            break
        if any(math.hypot(x - px, y - py) < MIN_SEP for (px, py) in done_xy):
            log(f"skip site {desc}: within {MIN_SEP / 1000.0:.0f} km of a built terrace")
            continue  # built terraces keep 14 km apart
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, yaw)
        # River Walk keep-out at the centre and all four terrace corners
        corners = [rel(x, y, yaw, lx, ly)
                   for (lx, ly) in ((TLX, TLY), (TLX, -TLY), (-TLX, TLY), (-TLX, -TLY))]
        if RWK.rw_keepout(x, y) or any(RWK.rw_keepout(cx, cy) for (cx, cy) in corners):
            log(f"skip site {desc} ({name}): inside the River Walk keep-out")
            continue
        # outside the port search box, 3 km margin
        if x0p - PORT_PAD <= x <= x1p + PORT_PAD and y0p - PORT_PAD <= y <= y1p + PORT_PAD:
            log(f"skip site {desc} ({name}): inside the port search box")
            continue
        # sample the terrace footprint: corners, edge midpoints and centre
        zs, misses = sample_grid(clear, x, y, yaw, -TLX, TLX, -TLY, TLY)
        if misses:
            log(f"skip site {desc} ({name}): {misses}/25 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmax - zmin > MAX_RANGE:
            log(f"skip site {desc} ({name}): too steep "
                f"(range {zmax - zmin:.0f} cm over the terrace)")
            continue
        f0 = zmax + 20.0
        deck = f0 + 7.0
        if deck < WATER_Z + MIN_OVER_WATER:
            log(f"skip site {desc} ({name}): deck less than {MIN_OVER_WATER:.0f} cm over the water")
            continue
        if not outlook_ok(clear, x, y, yaw, deck):
            log(f"skip site {desc} ({name}): no outlook past the front rail")
            continue
        zlo = zmin - FOUND_BELOW
        ztop = deck + CHECK_TOP
        xs = [cx for (cx, _cy) in corners]
        ys = [cy for (_cx, cy) in corners]
        x0, x1 = min(xs) - 400.0, max(xs) + 400.0
        y0, y1 = min(ys) - 400.0, max(ys) + 400.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} terrace"):
            continue
        build_site(b, f, tag, zlo, f0, name)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        done_xy.append((x, y))
        built += 1
        bump("terraces")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"({desc}, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} terraces, {COUNT}")
    if not built:
        log("WARNING: no igloo terrace found a clear hilltop site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_GLASS_IGLOOS DONE")
