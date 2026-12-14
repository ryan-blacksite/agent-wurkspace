"""par_greek_windmill_bars: white Greek windmills turned into hilltop bars (job 1113).

SWARM.md job table, row 1113, word for word:
"| 1113 | `par_greek_windmill_bars` | Windmill bars: white Greek windmills turned into hilltop bars with sunset terraces | `pgwbx_` | `City/Paradise/WindmillBars` |  | open |"

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)... just add that stuff in
everywhere." And the Dec 14 gate at the top of SWARM.md / RULES.md: additions only, own prefix and
folder, keep out of the tower and the office, no save/delete/shell calls beyond removing this job's
own actors at the start of its own run, `python -m py_compile` before hand-in.

What it builds (label prefix pgwbx_, folder City/Paradise/WindmillBars; engine shapes and existing
project materials only, no new assets): up to 4 hilltop windmill bars. Each one is a whitewashed
Greek windmill - a stone skirt, three tapering drums with limestone bands, a dark conical roof with
a brass finial, a blue door with a navy frame, warm windows with navy frames and Aegean-blue
shutters, and four lattice sails (spar, canvas panel and rungs) on a hub axle facing the view -
turned into a bar: a pergola bar with counter, stools, back shelves of bottles and a lit invented
name on one side of the tower, a pergola lounge with facing sofas on the other, and a sunset
terrace in front with two parasol dining sets, a fire-pit corner with loungers, a row of sunset
loungers, a brass telescope at the glass rail, olive pots, cypresses, planters, path lights and
festoon lights. The terrace is a paved slab on foundation walls with white parapets capped in blue,
a glass view rail and a gated back edge with lit piers. Every site faces the city centre, so the
sails and the sunset terrace look over the bay/city. Point lights cast no shadows.

Where (found at run time, nothing guessed in advance): bay far-coast hill spokes every 15 deg at
radii 54000..90000 cm (inner rings first, headings within 30 deg of the ship channel excluded),
plus both ship-channel slopes at 95 and 103 deg off the centreline (outside the earlier channel
bands) at radii 52000..66000 cm. Every candidate must pass, in order: River Walk keep-out at the
centre and all four footprint corners (rw_keepout.py), outside the port search box, dry traced
ground at every footprint and foundation-ring sample, ground range under the terrace at most
650 cm, the deck at least 250 cm over the water, a real fall-away view 18 m past the front rail on
at least two of three sample lines, and at least 320 m from every site already built this run. The
footprint is then checked with city_clear.Clearance.is_clear and claimed; anything failing a test,
or blocked by an earlier job's pieces, is skipped and logged. Parts of the reach lie inside
city_clear's bay-water plan rectangle, so the Clearance is made with allow_water=True (the
par_hilltop_lookouts / par_athens_terrace_tavernas precedent: the shore hills are dry land inside
that rectangle, and the dry-ground sampling above is the real water guard).

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pgwbx_, and nothing
  else. It never moves, hides, re-materials or renames anything it did not make. Its "Removes" is
  nothing; it hides nothing. All materials are loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part, mesh and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never
  a guessed height. No people, no real brands, invented names only, no browns on furniture.

Run in the live editor (PC session only):
    py "Scripts/par_greek_windmill_bars.py"
Log: par_greek_windmill_bars.txt next to this script.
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "pgwbx_"
FOLDER = "City/Paradise/WindmillBars"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (95.0, 103.0)  # deg off the channel centreline, each side (outside the earlier bands)
CHANNEL_RADII = (52000.0, 58000.0, 66000.0)
BAY_HEADINGS = tuple(-7.5 + 15.0 * k for k in range(13))   # -7.5 .. 172.5 deg
BAY_RADII = (54000.0, 60000.0, 70000.0, 80000.0, 90000.0)   # inner rings first
CHANNEL_EXCL = 30.0          # deg around HC excluded on the bay spokes (shipping lane + margin)
MAXB = 4
MIN_SPACING = 32000.0        # cm between built windmill centres (footprint is 26 x 20 m)
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

TLX = 1300.0                 # terrace half-depth (lx, +lx faces the view/city)
TLY = 1000.0                 # terrace half-width (ly)
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground
MAX_RANGE = 650.0            # max traced-ground range under a terrace the plinth can step into
TCX = -450.0                 # windmill tower centre, local lx (toward the back of the terrace)

NAMES = ["MYLOI SKY BAR", "ANEMOS BAR", "ELIA WINDMILL", "PETRA SKY BAR",
         "THALASSA MYLOS", "KATO ROOFTOP"]

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). All paths below are the ones the finished
# par_hilltop_lookouts.py / par_athens_terrace_tavernas.py scripts already load in the editor.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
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
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
}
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
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only; a key with nothing loadable stops the run before any destroy."""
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
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pgwbx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "warm", "glow")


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

    def cone(self, label, mk, x, y, z0, z1, r):
        """An engine cone: base radius r at z0 rising to its point at z1 (roofs, parasol canopies)."""
        if min(r, z1 - z0) < 0.5:
            return
        self._put(label, CONE, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                         r / 50.0, r / 50.0, (z1 - z0) / 100.0))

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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pgwbx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Signs")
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
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pgwbx_ actor to clean up next run
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward toward the view, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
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

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, z0, z1, r)

    def ybar(self, label, mk, lx, ly0, lz0, ly1, lz1, w, h):
        """A box bar in a fixed-lx y-z plane: local y runs along the bar, roll turns it
        (the par_ferris_wheel.py convention: roll = atan2(dz, dy) for a unit box)."""
        dy, dz = ly1 - ly0, lz1 - lz0
        ln = math.hypot(dy, dz)
        if ln < 0.5:
            return
        x, y = self.world(lx, (ly0 + ly1) / 2.0)
        self.b.box(label, mk, x, y, (lz0 + lz1) / 2.0, w, ln, h, self.yaw, 0.0,
                   math.degrees(math.atan2(dz, dy)))

    def ybar_round(self, label, mk, lx, ly0, lz0, ly1, lz1, r):
        """Round tube in a fixed-lx y-z plane: cylinder local +z onto (0, dy, dz) with roll only
        (roll = atan2(-dy, dz); the par_ferris_wheel.py convention)."""
        dy, dz = ly1 - ly0, lz1 - lz0
        ln = math.hypot(dy, dz)
        if ln < 1.0 or r < 0.4:
            return
        x, y = self.world(lx, (ly0 + ly1) / 2.0)
        self.b.cyl(label, mk, x, y, (lz0 + lz1) / 2.0, ln, r, self.yaw, 0.0,
                   math.degrees(math.atan2(-dy, dz)))

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    """Smallest absolute difference between headings a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def candidates():
    """(x, y, yaw, label): channel slopes first, then bay spokes, inner radii first.
    yaw faces the city centre (the origin), so +lx looks over the bay at the city."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in CHANNEL_RADII:
        for side in (-1.0, 1.0):
            for doff in CHANNEL_OFFS:
                a = math.radians(HC + side * doff)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
                out.append((x, y, yaw, f"channel r{r:.0f} off{side * doff:+.0f}"))
    for r in BAY_RADII:
        for h in BAY_HEADINGS:
            if ang_diff(h, HC) < CHANNEL_EXCL:
                continue    # the shipping lane
            a = math.radians(h)
            x, y = r * math.cos(a), r * math.sin(a)
            yaw = math.degrees(math.atan2(-y, -x))
            out.append((x, y, yaw, f"bay head{h:+.1f} r{r:.0f}"))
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
    zs = []
    for lx in (-TLX, -700.0, -100.0, 500.0, 1100.0, TLX):
        for ly in (-TLY, -500.0, 0.0, 500.0, TLY):
            z = clear.ground(*rel(x, y, yaw, lx, ly))
            if not dry(z):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): sample at lx {lx:.0f} ly {ly:.0f} "
                    f"is water or no ground ({z})")
                return None
            zs.append(z)
    # The foundation walls stand just outside the sampled footprint, so trace that ring too:
    # its lowest ground sets zlo, and no foundation wall floats on a slope.
    for lx in (-1400.0, -700.0, 0.0, 700.0, 1400.0):
        for ly in (-1100.0, 1100.0):
            z = clear.ground(*rel(x, y, yaw, lx, ly))
            if not dry(z):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): foundation-ring sample at lx {lx:.0f} "
                    f"ly {ly:.0f} is water or no ground ({z})")
                return None
            zs.append(z)
    for ly in (-1000.0, -500.0, 0.0, 500.0, 1000.0):
        for lx in (-1400.0, 1400.0):
            z = clear.ground(*rel(x, y, yaw, lx, ly))
            if not dry(z):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): foundation-ring sample at lx {lx:.0f} "
                    f"ly {ly:.0f} is water or no ground ({z})")
                return None
            zs.append(z)
    zmin, zmax = min(zs), max(zs)
    if zmax - zmin > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground range {zmax - zmin:.0f} cm over the "
            f"terrace is too steep for the plinth")
        return None
    f0 = zmax + 20.0
    if f0 - WATER_Z < 250.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): deck only {f0 - WATER_Z:.0f} cm over the water")
        return None
    views = 0
    for ly in (-700.0, 0.0, 700.0):
        z = clear.ground(*rel(x, y, yaw, TLX + 1800.0, ly))
        if z is None or z <= WATER_Z + 120.0 or z <= f0 - 200.0:
            views += 1
    if views < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no fall-away view past the front rail "
            f"({views}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "f0": f0, "zlo": zmin - FOUND_BELOW,
            "ztop": f0 + 1350.0, "zmin": zmin, "zmax": zmax}


# ------------------------------------------------------------------ shared small builders
def parapet(f, tag, lx0, lx1, ly, ztop, h=55.0):
    """A low white parapet with a blue cap along local x at (ly)."""
    f.box(f"{tag}_par", "white", (lx0 + lx1) / 2.0, ly, ztop, ztop + h, abs(lx1 - lx0), 24.0)
    f.box(f"{tag}_cap", "blue", (lx0 + lx1) / 2.0, ly, ztop + h, ztop + h + 8.0, abs(lx1 - lx0), 32.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low white parapet with a blue cap along local y at (lx)."""
    f.box(f"{tag}_par", "white", lx, (ly0 + ly1) / 2.0, ztop, ztop + h, 24.0, abs(ly1 - ly0))
    f.box(f"{tag}_cap", "blue", lx, (ly0 + ly1) / 2.0, ztop + h, ztop + h + 8.0, 32.0, abs(ly1 - ly0))


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 100.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx - 6.0, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0,
          abs(ly1 - ly0))


def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area at (cx, cy); a warm bulb
    strip under the front (+lx) beam. Side beams stop at the front/back beams' inner faces."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)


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


def dining_set(f, tag, lx, ly, ztop, parasol_mk=None):
    """A round white table with four chairs facing it; optional parasol with a cone canopy."""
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
    if parasol_mk is not None:
        f.cyl(f"{tag}_ppole", "blackmetal", lx, ly, ztop, ztop + 250.0, 3.5)
        f.cone(f"{tag}_canopy", parasol_mk, lx, ly, ztop + 238.0, ztop + 262.0, 195.0)
        f.cyl(f"{tag}_pfinial", "steel", lx, ly, ztop + 262.0, ztop + 274.0, 4.0)
    bump("dining sets")


def stool(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_seat", "cream", lx, ly, ztop + 72.0, ztop + 80.0, 21.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 72.0, 3.5)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 20.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop, ztop + 32.0, 185.0, 70.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 32.0, ztop + 68.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop, ztop + 12.0, 175.0, 60.0)


def planter_shrub(f, tag, lx, ly, ztop, big=False):
    """A stone planter with soil and an irregular three-cluster shrub (no single smooth ball)."""
    r = 85.0 if big else 58.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 50.0, ztop + 56.0, r - 8.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly, ztop + 102.0, r * 0.72, r * 0.72, 46.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + r * 0.42, ly - r * 0.3, ztop + 84.0, r * 0.46, r * 0.46, 32.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - r * 0.38, ly + r * 0.34, ztop + 88.0, r * 0.42, r * 0.42, 30.0)


def olive_tree(f, tag, lx, ly, z0):
    """A potted olive: stone pot, two leaning limbs in the x-z plane, and a loose crown of leaf masses."""
    f.cyl(f"{tag}_pot", "planter", lx, ly, z0, z0 + 70.0, 95.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + 64.0, z0 + 71.0, 85.0)
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0 + 60.0, z0 + 210.0, 16.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 35.0, ly, z0 + 235.0, 150.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx - 35.0, ly + 10.0, z0 + 235.0, 150.0, 8.0, yaw=180.0, pitch=38.0)
    f.ell(f"{tag}_crown_a", "leaf", lx + 20.0, ly, z0 + 330.0, 105.0, 100.0, 62.0)
    f.ell(f"{tag}_crown_b", "leafb", lx - 55.0, ly + 35.0, z0 + 285.0, 70.0, 66.0, 44.0)
    f.ell(f"{tag}_crown_c", "leaf", lx + 45.0, ly - 55.0, z0 + 295.0, 64.0, 60.0, 40.0)
    bump("olives")


def cypress(f, tag, lx, ly, z0, h=850.0):
    """A slim dark cypress: short trunk and a tapering column of overlapping leaf masses."""
    f.cyl(f"{tag}_trunk", "bark", lx, ly, z0, z0 + h * 0.16, 8.0)
    for i in range(7):
        t = i / 6.0
        zc = z0 + h * 0.14 + t * (h * 0.82)
        r = (1.0 - 0.72 * t) * h * 0.085
        f.ell(f"{tag}_leaf", "leaf" if i % 2 == 0 else "leafb", lx, ly, zc, r, r, h * 0.13)
    bump("cypresses")


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 140.0, 4.0)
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
            sag = 55.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.box(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 12.0, p[2] - 4.0, 7.0, 7.0)
            prev = p


def path_light(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop, ztop + 85.0, 4.0)
    f.box(f"{tag}_lamp", "bulb", lx, ly, ztop + 85.0, ztop + 99.0, 14.0, 14.0)


# ------------------------------------------------------------------ terrace shell
def build_shell(f, tag, zlo, f0):
    """Foundation walls, slab and paver deck, blue-capped parapets on three sides, glass rail on
    the view edge (+lx), and a gated back edge with lit piers. Returns the deck top."""
    w, d = 2.0 * TLX, 2.0 * TLY
    f.box(f"{tag}_found_f", "stone", TLX + 60.0, 0.0, zlo, f0 - 5.0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", -TLX - 60.0, 0.0, zlo, f0 - 5.0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY + 60.0, zlo, f0 - 5.0, w, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY - 60.0, zlo, f0 - 5.0, w, 120.0)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    deck = f0 + 4.5
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    for i in range(nx):
        for j in range(ny):
            mk = "granite" if (i * 3 + j * 5) % 7 == 0 else "stonelight"
            f.boxc(f"{tag}_paver", mk, -TLX + (i + 0.5) * w / nx, -TLY + (j + 0.5) * d / ny,
                   f0 + 2.0, w / nx - 2.0, d / ny - 2.0, 5.0)
    # dark border strips butted edge to edge round the field, tops level with the pavers
    bw = 26.0
    f.box(f"{tag}_bord_n", "darkstone", 0.0, TLY - bw / 2.0, f0 + 1.5, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -TLY + bw / 2.0, f0 + 1.5, deck, w, bw)
    f.box(f"{tag}_bord_e", "darkstone", TLX - bw / 2.0, 0.0, f0 + 1.5, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -TLX + bw / 2.0, 0.0, f0 + 1.5, deck, bw, d - 2 * bw)
    parapet(f, f"{tag}_side_n", -TLX + 12.0, TLX - 12.0, TLY - 12.0, deck)
    parapet(f, f"{tag}_side_s", -TLX + 12.0, TLX - 12.0, -TLY + 12.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 12.0, 260.0, TLY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 24.0, -260.0, deck)
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 40.0, TLY - 40.0, deck)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 250.0, deck, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 250.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    return deck


# ------------------------------------------------------------------ the windmill
def front_window(f, tag, face_lx, ly, zc, w, h):
    """A warm-glass window on a +lx face: pane proud of the face, navy frame, blue shutters."""
    f.box(f"{tag}_pane", "warm", face_lx + 3.0, ly, zc - h / 2.0, zc + h / 2.0, 6.0, w)
    f.box(f"{tag}_fbar_t", "navy", face_lx + 4.0, ly, zc + h / 2.0, zc + h / 2.0 + 8.0, 8.0, w + 16.0)
    f.box(f"{tag}_fbar_b", "navy", face_lx + 4.0, ly, zc - h / 2.0 - 8.0, zc - h / 2.0, 8.0, w + 16.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", face_lx + 4.0, ly + s * (w / 2.0 + 4.0),
              zc - h / 2.0, zc + h / 2.0, 8.0, 8.0)
        f.box(f"{tag}_shutter", "blue", face_lx + 2.5, ly + s * (w / 2.0 + 32.0),
              zc - h / 2.0 - 4.0, zc + h / 2.0 + 4.0, 5.0, 40.0)


def side_window(f, tag, side, face_ly, lx, zc, w, h):
    """A warm-glass window on a +/-ly face of the tower, navy frame and blue shutters."""
    f.box(f"{tag}_pane", "warm", lx, face_ly + side * 3.0, zc - h / 2.0, zc + h / 2.0, w, 6.0)
    f.box(f"{tag}_fbar_t", "navy", lx, face_ly + side * 4.0, zc + h / 2.0, zc + h / 2.0 + 8.0, w + 16.0, 8.0)
    f.box(f"{tag}_fbar_b", "navy", lx, face_ly + side * 4.0, zc - h / 2.0 - 8.0, zc - h / 2.0, w + 16.0, 8.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", lx + s * (w / 2.0 + 4.0), face_ly + side * 4.0,
              zc - h / 2.0, zc + h / 2.0, 8.0, 8.0)
        f.box(f"{tag}_shutter", "blue", lx + s * (w / 2.0 + 24.0), face_ly + side * 2.5,
              zc - h / 2.0 - 4.0, zc + h / 2.0 + 4.0, 32.0, 5.0)


def sail(f, tag, hub_lx, hub_ly, hub_z):
    """One lattice sail from the hub: spar tube, cream canvas panel offset to one side of the
    spar, three rungs joining spar to panel edge, and a lit tip."""
    for k in range(4):
        th = math.radians(45.0 + 90.0 * k)
        dy, dz = math.cos(th), math.sin(th)          # direction in the (ly, z) sail plane
        ty, tz = -dz, dy                              # tangent, panel offset direction
        tly, tz_ = hub_ly + dy * 640.0, hub_z + dz * 640.0
        f.ybar_round(f"{tag}_spar", "darkmetal", hub_lx,
                     hub_ly + dy * 40.0, hub_z + dz * 40.0, tly, tz_, 7.0)
        ply = hub_ly + dy * 410.0 + ty * 95.0
        pz = hub_z + dz * 410.0 + tz * 95.0
        f.boxc(f"{tag}_panel", "cream", hub_lx, ply, pz, 6.0, 460.0, 160.0,
               roll=math.degrees(math.atan2(dz, dy)))
        for s in (200.0, 410.0, 600.0):
            f.ybar_round(f"{tag}_rung", "darkmetal", hub_lx,
                         hub_ly + dy * s, hub_z + dz * s,
                         hub_ly + dy * s + ty * 168.0, hub_z + dz * s + tz * 168.0, 3.5)
        f.ell(f"{tag}_tip", "bulb", hub_lx, tly, tz_, 10.0, 10.0, 10.0)


def build_windmill(f, tag, deck):
    """The white Greek windmill: stone skirt, three tapering drums, conical roof, blue door,
    shuttered windows, and four lattice sails on a hub axle. Tower centre TCX, ly 0."""
    cx = TCX
    f.cyl(f"{tag}_skirt", "stone", cx, 0.0, deck, deck + 80.0, 365.0)
    f.cyl(f"{tag}_drum1", "white", cx, 0.0, deck + 80.0, deck + 380.0, 340.0)
    f.cyl(f"{tag}_band1", "limestone", cx, 0.0, deck + 365.0, deck + 395.0, 350.0)
    f.cyl(f"{tag}_drum2", "white", cx, 0.0, deck + 380.0, deck + 680.0, 300.0)
    f.cyl(f"{tag}_band2", "limestone", cx, 0.0, deck + 665.0, deck + 695.0, 310.0)
    f.cyl(f"{tag}_drum3", "white", cx, 0.0, deck + 680.0, deck + 950.0, 260.0)
    f.cyl(f"{tag}_cornice", "limestone", cx, 0.0, deck + 950.0, deck + 985.0, 288.0)
    f.cone(f"{tag}_roof", "darkstone", cx, 0.0, deck + 970.0, deck + 1250.0, 325.0)
    f.cyl(f"{tag}_finialrod", "brass", cx, 0.0, deck + 1240.0, deck + 1300.0, 8.0)
    f.ell(f"{tag}_finial", "brass", cx, 0.0, deck + 1312.0, 26.0, 26.0, 26.0)
    # blue door on the front (+lx) face of drum 1 (face lx = cx + 340)
    face = cx + 340.0
    f.box(f"{tag}_door", "blue", face + 4.0, 0.0, deck + 18.0, deck + 228.0, 8.0, 112.0)
    f.box(f"{tag}_doorft", "navy", face + 5.0, 0.0, deck + 228.0, deck + 240.0, 10.0, 132.0)
    f.box(f"{tag}_transom", "warm", face + 3.0, 0.0, deck + 240.0, deck + 272.0, 6.0, 112.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_doorfv", "navy", face + 5.0, s * 66.0, deck + 18.0, deck + 228.0, 10.0, 10.0)
        # wall lanterns flanking the door, their backs on the curved face at ly +-85
        f.box(f"{tag}_lantback", "blackmetal", cx + 331.0, s * 85.0, deck + 232.0, deck + 268.0, 10.0, 16.0)
        f.box(f"{tag}_lantbulb", "bulb", cx + 338.0, s * 85.0, deck + 240.0, deck + 260.0, 10.0, 12.0)
    f.box(f"{tag}_handle", "steel", face + 14.0, 42.0, deck + 100.0, deck + 108.0, 14.0, 6.0)
    f.box(f"{tag}_step", "stone", face + 42.0, 0.0, deck, deck + 18.0, 64.0, 170.0)
    f.box(f"{tag}_mat", "blue", face + 42.0, 0.0, deck + 18.0, deck + 21.0, 44.0, 120.0)
    # windows: front of drums 2 and 3, both sides of drum 2, rear of drum 1
    front_window(f, f"{tag}_winf2", cx + 300.0, 0.0, deck + 540.0, 104.0, 124.0)
    front_window(f, f"{tag}_winf3", cx + 260.0, 0.0, deck + 730.0, 80.0, 96.0)
    side_window(f, f"{tag}_winl", 1.0, 300.0, cx, deck + 540.0, 100.0, 120.0)
    side_window(f, f"{tag}_winr", -1.0, -300.0, cx, deck + 540.0, 100.0, 120.0)
    f.box(f"{tag}_winrear", "warm", cx - 343.0, 0.0, deck + 205.0, deck + 315.0, 6.0, 90.0)
    f.box(f"{tag}_winrearft", "navy", cx - 346.0, 0.0, deck + 315.0, deck + 323.0, 8.0, 106.0)
    f.box(f"{tag}_winrearfb", "navy", cx - 346.0, 0.0, deck + 197.0, deck + 205.0, 8.0, 106.0)
    # hub axle out of drum 3's front face, brass hub disc and cap, then the four sails
    hub_z = deck + 840.0
    f.rod(f"{tag}_axle", "darkmetal", cx + 280.0, 0.0, hub_z, 220.0, 26.0, pitch=90.0)
    sail(f, tag, cx + 380.0, 0.0, hub_z)
    f.rod(f"{tag}_hubdisc", "brass", cx + 375.0, 0.0, hub_z, 30.0, 48.0, pitch=90.0)
    f.ell(f"{tag}_hubcap", "brass", cx + 405.0, 0.0, hub_z, 30.0, 30.0, 30.0)
    bump("windmills")


# ------------------------------------------------------------------ bar, lounge, sunset terrace
def build_bar(f, tag, deck, name):
    """Pergola bar on the +ly side of the tower: counter and stools facing the tower, back
    shelves of bottles behind it, and the lit name hanging under the front beam."""
    cx, cy = TCX, 680.0
    pergola(f, tag + "_barpg", cx, cy, 620.0, 560.0, deck)
    f.box(f"{tag}_counter", "blackmetal", cx + 120.0, cy, deck, deck + 104.0, 90.0, 420.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 120.0, cy, deck + 104.0, deck + 112.0, 104.0, 436.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 164.0, cy, deck + 20.0, deck + 26.0, 4.0, 380.0)
    for ly in (cy - 140.0, cy, cy + 140.0):
        stool(f, tag, cx + 225.0, ly, deck)
    # back bar west of the counter: posts, dark back panel, two lit shelves of bottles
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 190.0, cy - 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 190.0, cy + 200.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 196.0, cy, deck, deck + 230.0, 8.0, 424.0)
    for z in (deck + 70.0, deck + 120.0, deck + 170.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 178.0, cy, z, z + 5.0, 40.0, 360.0)
        for j in range(7):
            ly = cy - 150.0 + j * 50.0
            mk = ("bottle", "warm", "glass", "bulb")[j % 4]
            f.cyl(f"{tag}_bottle", mk, cx - 178.0, ly, z + 5.0, z + 32.0, 5.0)
    f.box(f"{tag}_bb_glow", "glow", cx - 176.0, cy, deck + 218.0, deck + 224.0, 6.0, 360.0)
    # hanging sign board under the front (+lx) pergola beam, name facing the terrace
    bx = cx + 322.0
    f.box(f"{tag}_signboard", "navy", bx, cy, deck + 212.0, deck + 262.0, 8.0, 430.0)
    for hy in (-160.0, 160.0):
        f.cyl(f"{tag}_signhanger", "darkmetal", bx - 4.0, cy + hy, deck + 258.0, deck + 284.0, 3.0)
    f.text(f"{tag}_sign", name, bx + 10.0, cy, deck + 237.0, 34.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", cx + 40.0, cy, deck + 320.0, 1800.0, 2600.0)
    bump("bars")


def build_lounge(f, tag, deck):
    """Pergola lounge on the -ly side of the tower: two facing sofas and a coffee table."""
    cx, cy = TCX, -680.0
    pergola(f, tag + "_lngpg", cx, cy, 620.0, 560.0, deck)
    sofa(f, tag + "_sofa_a", cx - 40.0, cy + 150.0, deck, yaw=-90.0)
    sofa(f, tag + "_sofa_b", cx - 40.0, cy - 150.0, deck, yaw=90.0)
    coffee_table(f, tag, cx - 40.0, cy, deck)
    f.light(f"{tag}_lounge_light", cx, cy, deck + 320.0, 1500.0, 2400.0)


def build_fire_corner(f, tag, deck):
    """Fire-pit corner on the front terrace with four loungers facing the embers."""
    cx, cy = 300.0, -650.0
    f.cyl(f"{tag}_fire", "stone", cx, cy, deck, deck + 48.0, 68.0)
    f.cyl(f"{tag}_embers", "bulb", cx, cy, deck + 40.0, deck + 62.0, 55.0)
    f.cyl(f"{tag}_rim", "steel", cx, cy, deck + 48.0, deck + 58.0, 70.0)
    lounger(f, tag + "_lg_n", cx, cy + 210.0, deck, yaw=-90.0)
    lounger(f, tag + "_lg_s", cx, cy - 210.0, deck, yaw=90.0)
    lounger(f, tag + "_lg_e", cx + 210.0, cy, deck, yaw=180.0)
    lounger(f, tag + "_lg_w", cx - 210.0, cy, deck)
    f.light(f"{tag}_fire_light", cx, cy, deck + 130.0, 1200.0, 1800.0, (255, 170, 90))
    bump("fire pits")


def build_front_terrace(f, tag, deck):
    """Sunset terrace in front of the tower: parasol dining sets, sunset loungers facing the
    view, a telescope at the rail, olives flanking the door, cypresses and planters."""
    dining_set(f, tag + "_din_n", 650.0, 450.0, deck, parasol_mk="cream")
    dining_set(f, tag + "_din_s", 650.0, -450.0, deck, parasol_mk="blue")
    build_fire_corner(f, tag, deck)
    for k, ly in enumerate((-250.0, 0.0, 250.0)):
        lounger(f, f"{tag}_sun{k}", 950.0, ly, deck)
    telescope(f, tag, 1080.0, 520.0, deck)
    olive_tree(f, tag + "_olive_l", 80.0, 520.0, deck)
    olive_tree(f, tag + "_olive_r", 80.0, -520.0, deck)
    cypress(f, tag + "_cyp_l", -1050.0, 880.0, deck)
    cypress(f, tag + "_cyp_r", -1050.0, -880.0, deck)
    planter_shrub(f, tag + "_pl1", 1000.0, 850.0, deck, big=True)
    planter_shrub(f, tag + "_pl2", 1000.0, -850.0, deck, big=True)
    planter_shrub(f, tag + "_pl3", -1150.0, 420.0, deck)
    planter_shrub(f, tag + "_pl4", -1150.0, -420.0, deck)
    for (lx, ly) in ((250.0, 180.0), (250.0, -180.0), (650.0, 180.0), (650.0, -180.0),
                     (-1150.0, 300.0), (-1150.0, -300.0)):
        path_light(f, tag, lx, ly, deck)


def build_dressing(f, tag, deck):
    """Festoon loop over the whole terrace and a warm light over the tower door."""
    festoon(f, tag, [(-1150.0, -850.0), (1150.0, -850.0), (1150.0, 850.0), (-1150.0, 850.0)], deck)
    f.light(f"{tag}_door_light", TCX + 430.0, 0.0, deck + 280.0, 900.0, 1600.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # Parts of the reach sit inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_athens_terrace_tavernas precedent). Sites still need dry traced
    # ground at every sample; any water under a terrace skips the site.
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
    for cand in candidates():
        if built >= MAXB:
            break
        plan = evaluate(clear, cand)
        if plan is None:
            continue
        x, y = plan["x"], plan["y"]
        if any(math.hypot(x - cx0, y - cy0) < MIN_SPACING for (cx0, cy0) in centres):
            log(f"skip {plan['label']} at ({x:.0f}, {y:.0f}): too close to a windmill built this run")
            continue
        tag = f"w{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, plan["yaw"])
        x0, x1, y0, y1 = x - 1850.0, x + 1850.0, y - 1850.0, y + 1850.0
        if not clear.is_clear(x0, x1, y0, y1, plan["zlo"], plan["ztop"], 50.0,
                              what=f"{tag} {name} windmill bar"):
            continue
        deck = build_shell(f, tag, plan["zlo"], plan["f0"])
        build_windmill(f, tag, deck)
        build_bar(f, tag, deck, name)
        build_lounge(f, tag, deck)
        build_front_terrace(f, tag, deck)
        build_dressing(f, tag, deck)
        clear.claim(x0, x1, y0, y1, plan["zlo"], plan["ztop"])
        centres.append((x, y))
        built += 1
        bump("windmill bars")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {plan['yaw']:.0f} deg "
            f"({plan['label']}, ground {plan['zmin']:.0f}..{plan['zmax']:.0f})")
    b.flush()
    log(f"done: {built} windmill bars, {COUNT}")
    if not built:
        log("WARNING: no windmill site passed the ground/view/clearance tests this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_GREEK_WINDMILL_BARS DONE")
