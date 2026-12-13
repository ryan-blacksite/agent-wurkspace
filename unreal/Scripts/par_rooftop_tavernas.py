"""par_rooftop_tavernas: Athens-style rooftop tavernas on the hill edges (job 556).

SWARM.md job table, row 556, word for word:
"| 556 | `par_rooftop_tavernas` | Athens-style rooftop tavernas on the hill edges: whitewashed walls, blue shutters, vine pergolas, long tables, string lights, views over the bay | `prtx_` | `City/Paradise/RooftopTavernas` |  | open |"

SWARM.md, "### Utopia nights out (550-569, Dec 13): add-only" (the section that governs this job), word for
word: "Ryan (Dec 13): "Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!) ...
just add that stuff in everywhere." Same rules as 418-423: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing
usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, and keep clear of every earlier paradise and hangout job's pieces (read their prefixes
at run time). 551, 562 and 569 sit on sand only and never cut a beach from 318-323. 553 joins the apartment pool
decks from the amenity jobs and never moves them. 554 stays on the canal banks and promenades. 555 keeps the
boulevard's road and kerbs; pieces go on pavements and the median only. Every RULES.md pass holds (bug pass,
cleanup pass, photoreal bar, cross-check by another AI family). No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang out
like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix prtx_, folder City/Paradise/RooftopTavernas; engine shapes and existing materials
only, no new assets): up to 5 rooftop tavernas on hill edges, each a whitewashed taverna building at the back
of a raised stone roof terrace cut into the slope. The building has thick white walls built as pieces round
their openings, a serving hatch in the front wall with a counter, jars, back-bar shelves and pendants inside,
warm glass windows with navy perimeter frames and paired BLUE LOUVERED SHUTTERS proud of the wall on the
front, both sides and the back, a blue back door with a steel handle, a flat roof slab with blue fascia, a
capped parapet, planted roof boxes and a vent. The terrace in front carries a vine pergola over two long
communal tables with benches, place settings, bottles and candles, two apron round tables by the hatch,
two parasol round tables and two bay-facing benches at the front, a telescope at the glass view rail,
potted olives, festoon string lights round the terrace, gate piers at the back opening, and warm shadowless
night lights. The lit invented name sits on the blue fascia facing the terrace and the bay.

Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut (heading HC 40 deg, cut
  half width 12 deg plus 10 deg falloff), at angular offsets 50 and 56 deg off the centreline - outside the
  channel_mansions band (14/18/22 deg), the cliff bars (16/20/24), the hilltop lookouts (27/33) and the
  olive terraces (38/44) - at radii 44000..59000 cm, tried first up to 2 tavernas.
- Bay far-coast hills: radial spokes every 10 deg from -25 to 175 deg (offset from the olive terraces' 15 deg
  spokes and the cliff bars' 12 deg spokes) at radii 46000..60000 cm, excluding headings within 30 deg of the
  channel heading (the shipping lane), tried next up to 5 in total; any shortfall is then filled from the
  remaining channel candidates. Built centres keep 150 m apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four footprint corners
  (rw_keepout.py, a safety belt although 556 is not named in that list), outside the port search box
  (district_plan.PORT_SEARCH grown by 3 km, the par_olive_terraces precedent), dry traced ground at every
  footprint sample, ground range across the terrace at most 650 cm (so the stone plinth can step into the
  slope and nothing floats or is buried), the deck at least 300 cm over the water, and a real view out:
  ground 18 m past the front rail at least 200 cm below the deck (or water) at at least two of three sample
  lines. Anything failing a test, or blocked by city_clear.Clearance (which is also what keeps a built
  lookout, cliff bar, olive terrace or hot spring site untouched), is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_olive_terraces / par_hilltop_lookouts / par_cliff_bars precedent: the shore
  hills are dry land inside that rectangle). The dry-ground and view sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with prtx_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing; it hides
  nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that site and
  claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a guessed
  height. No people, no real brands, invented names only, no browns on furniture. Point lights cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_tavernas.py"
Log: par_rooftop_tavernas.txt next to this script.
Model: Muse Ember 1.1 Free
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
import rw_keepout as RWK  # noqa: E402 -- import-safe: defines rw_keepout(), audits only as __main__

P = "prtx_"
FOLDER = "City/Paradise/RooftopTavernas"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (50.0, 56.0)  # deg off the channel centreline, each side (outside olive terraces at 38/44)
CHANNEL_RADII = (44000.0, 49000.0, 54000.0, 59000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-25, 176, 10))
BAY_RADII = (46000.0, 53000.0, 60000.0)
CHANNEL_EXCL = 30.0          # deg around HC excluded on the bay spokes (12 cut + 10 falloff + margin)
MAXB = 5
MAX_CHANNEL_FIRST = 2
MIN_SPACING = 15000.0        # cm between built taverna centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km

LX0, LX1 = -1350.0, 1350.0   # footprint along the view direction (+lx faces the bay)
LYH = 1300.0                 # footprint half-width along the shore (ly)
SAMPLE_LX = (-1350.0, -900.0, -450.0, 0.0, 450.0, 900.0, 1350.0)
SAMPLE_LY = (-1300.0, -650.0, 0.0, 650.0, 1300.0)
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground
MAX_RANGE = 650.0            # max traced-ground range under a terrace the plinth can step into

NAMES = ["THIRA TAVERNA", "AEGEA ROOFTOP", "SKALA TAVERNA", "OROS ROOFTOP", "LITHOS TAVERNA", "PYRGOS SKY ROOF"]

# Existing materials only. Every path below was checked under unreal/Content on this branch. A key with
# no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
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
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prtx_ actor to clean up next run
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


NO_SHADOW = ("bulb", "warm")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a prtx_ actor to clean up next run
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
    a.set_actor_label(P + label)   # first: a failure below still leaves a prtx_ actor to clean up next run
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
    """A local offset (lx forward toward the bay, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the bay/view), ly left, z absolute. Parts take z0..z1."""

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


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    """Smallest absolute difference between headings a and b, degrees."""
    return abs((a - b + 180.0) % 360.0 - 180.0)


def channel_candidates():
    """(x, y, yaw, label) on both channel slopes. yaw faces the channel centreline at the same radius."""
    out = []
    ax, ay = math.cos(math.radians(HC)), math.sin(math.radians(HC))
    for r in CHANNEL_RADII:
        for side in (-1.0, 1.0):
            for doff in CHANNEL_OFFS:
                a = math.radians(HC + side * doff)
                x, y = r * math.cos(a), r * math.sin(a)
                yaw = math.degrees(math.atan2(ay * r - y, ax * r - x))
                out.append((x, y, yaw, f"channel r{r:.0f} off{side * doff:+.0f}"))
    return out


def bay_candidates():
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
    # River Walk keep-out and the port box first: plain maths, no traces wasted on forbidden ground.
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    # Footprint grid: dry land at every sample, or the site is refused (foundations need ground).
    zs = []
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            sx, sy = rel(x, y, yaw, lx, ly)
            z = clear.ground(sx, sy)
            if not dry(z):
                log(f"skip {label} at ({x:.0f}, {y:.0f}): ground at local ({lx:.0f}, {ly:.0f}) is {z} "
                    f"(water or no ground)")
                return None
            zs.append(z)
    zmin, zmax = min(zs), max(zs)
    if zmax - zmin > MAX_RANGE:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground range {zmax - zmin:.0f} cm over the terrace "
            f"is too steep for one stone plinth")
        return None
    f0 = zmax + 20.0
    deck = f0 + 7.0
    if deck - WATER_Z < 300.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): deck only {deck - WATER_Z:.0f} cm over the water")
        return None
    # The view out: ground past the front rail must fall away toward the bay (or reach open water).
    views = 0
    for ly in (-800.0, 0.0, 800.0):
        sx, sy = rel(x, y, yaw, LX1 + 1800.0, ly)
        z = clear.ground(sx, sy)
        if z is None or z <= WATER_Z + 120.0 or z <= deck - 200.0:
            views += 1
    if views < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no fall-away view past the front rail ({views}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label, "deck": deck, "f0": f0,
            "zlo": zmin - FOUND_BELOW, "zmin": zmin, "zmax": zmax, "views": views}


# ------------------------------------------------------------------ small builders
def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A frameless glass balustrade along local y at (lx): posts, a steel shoe and a glass panel."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "roofglass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))


def potted_olive(f, tag, lx, ly, z0, seed, planter_r=95.0, h=400.0):
    """A potted olive: round stone planter, short gnarled trunk with two leaning limbs, loose silvery crown."""
    rng = random.Random(seed)
    f.cyl(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, planter_r)
    f.cyl(f"{tag}_soil", "soil", lx, ly, z0 + 50.0, z0 + 58.0, planter_r - 8.0)
    gz = z0 + 58.0
    f.cyl(f"{tag}_trunk", "bark", lx, ly, gz - 10.0, gz + h * 0.38, 15.0)
    f.rod(f"{tag}_limb_a", "bark", lx + 20.0, ly, gz + h * 0.38 + 28.0, 120.0, 8.0, pitch=38.0)
    f.rod(f"{tag}_limb_b", "bark", lx, ly - 20.0, gz + h * 0.38 + 28.0, 120.0, 8.0, roll=-38.0)
    for i in range(6):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(15.0, 85.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        sc = rng.uniform(50.0, 90.0)
        mk = "leaf" if i % 2 == 0 else "leafb"
        f.ell(f"{tag}_crown", mk, lx + dx, ly + dy, gz + h * rng.uniform(0.55, 0.82),
              sc, sc * 0.9, sc * 0.55, yaw=a)
    bump("olives")


def shrub_planter(f, tag, lx, ly, z0):
    """A rectangular stone planter with soil (3 cm proud of the rim) and a multi-cluster shrub."""
    f.box(f"{tag}_pot", "planter", lx, ly, z0, z0 + 55.0, 130.0, 320.0)
    f.box(f"{tag}_soil", "soil", lx, ly, z0 + 41.0, z0 + 58.0, 114.0, 304.0)
    f.ell(f"{tag}_bush_a", "leaf", lx, ly - 80.0, z0 + 100.0, 62.0, 72.0, 42.0)
    f.ell(f"{tag}_bush_b", "leafb", lx + 18.0, ly + 70.0, z0 + 92.0, 50.0, 58.0, 34.0)
    f.ell(f"{tag}_bush_c", "leaf", lx - 14.0, ly + 10.0, z0 + 112.0, 44.0, 50.0, 30.0)


def round_dining(f, tag, lx, ly, ztop, parasol=False, site_idx=0):
    """A round stone table, four blue-backed chairs, place settings and an olive bowl; optional parasol."""
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 70.0, ztop + 76.0, 58.0)
    f.cyl(f"{tag}_ped", "blackmetal", lx, ly, ztop, ztop + 70.0, 7.0)
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 30.0)
    for a in (0.0, 90.0, 180.0, 270.0):
        g = f.sub(lx, ly, a)
        # chair centred 105 cm out along the sub-frame's +lx, facing back to the table
        g.box(f"{tag}_seat", "cream", 105.0, 0.0, ztop + 42.0, ztop + 50.0, 46.0, 46.0)
        g.box(f"{tag}_backr", "blackmetal", 126.0, 0.0, ztop + 42.0, ztop + 96.0, 6.0, 46.0)
        g.box(f"{tag}_backpad", "navy", 121.5, 0.0, ztop + 56.0, ztop + 88.0, 4.0, 38.0)
        for sx in (88.0, 122.0):
            for sy in (-17.0, 17.0):
                g.box(f"{tag}_cleg", "blackmetal", sx, sy, ztop, ztop + 42.0, 4.0, 4.0)
    for (px, py) in ((38.0, 0.0), (-38.0, 0.0), (0.0, 38.0), (0.0, -38.0)):
        f.cyl(f"{tag}_plate", "white", lx + px, ly + py, ztop + 76.0, ztop + 78.5, 11.0)
    f.cyl(f"{tag}_bowl", "darkstone", lx, ly, ztop + 76.0, ztop + 83.0, 13.0)
    f.ell(f"{tag}_bowlleaf", "leafb", lx, ly, ztop + 88.0, 15.0, 15.0, 8.0)
    if parasol:
        mk = "cream" if site_idx % 2 == 0 else "navy"
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 238.0, 3.5)
        f.ell(f"{tag}_canopy", mk, lx, ly, ztop + 241.0, 190.0, 190.0, 26.0)
        f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 264.0, ztop + 276.0, 4.0)
    bump("round_tables")


def communal_table(f, tag, lx, ly, ztop):
    """A long communal table with a navy runner, place settings, bottles and cushioned benches on both sides."""
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 72.0, ztop + 80.0, 90.0, 380.0)
    f.box(f"{tag}_runner", "navy", lx, ly, ztop + 80.0, ztop + 82.0, 30.0, 340.0)
    for sx in (-32.0, 32.0):
        for sy in (-160.0, 160.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 72.0, 6.0, 6.0)
    for s in (1.0, -1.0):
        bx = lx + s * 82.0
        f.box(f"{tag}_bench", "cream", bx, ly, ztop + 44.0, ztop + 52.0, 42.0, 340.0)
        f.box(f"{tag}_benchpad", "navy", bx, ly, ztop + 52.0, ztop + 58.0, 36.0, 330.0)
        for sy in (-140.0, 140.0):
            f.box(f"{tag}_bleg", "blackmetal", bx, ly + sy, ztop, ztop + 44.0, 34.0, 8.0)
    for sx in (-28.0, 28.0):
        for sy in (-140.0, -47.0, 47.0, 140.0):
            f.cyl(f"{tag}_plate", "white", lx + sx, ly + sy, ztop + 80.0, ztop + 82.5, 11.0)
    for (bx, by, mk) in ((-10.0, -90.0, "warm"), (10.0, 90.0, "roofglass")):
        f.cyl(f"{tag}_bottle", mk, lx + bx, ly + by, ztop + 82.0, ztop + 106.0, 4.5)
    f.box(f"{tag}_candle", "bulb", lx, ly, ztop + 82.0, ztop + 90.0, 10.0, 10.0)
    bump("communal_tables")


def bench(f, tag, lx, ly, ztop):
    """A simple back bench facing +lx (the bay), for two people."""
    f.box(f"{tag}_seat", "cream", lx, ly, ztop + 44.0, ztop + 52.0, 48.0, 300.0)
    f.box(f"{tag}_pad", "navy", lx, ly, ztop + 52.0, ztop + 58.0, 42.0, 290.0)
    f.box(f"{tag}_back", "blackmetal", lx - 22.0, ly, ztop + 52.0, ztop + 92.0, 5.0, 300.0)
    f.box(f"{tag}_backpad", "navy", lx - 19.0, ly, ztop + 60.0, ztop + 86.0, 3.0, 280.0)
    for sy in (-125.0, 125.0):
        f.box(f"{tag}_leg", "blackmetal", lx, ly + sy, ztop, ztop + 44.0, 44.0, 8.0)


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 125.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (a closed loop)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 320.0, 4.5)
        f.cyl(f"{tag}_cap", "bulb", lx, ly, ztop + 320.0, ztop + 331.0, 5.0)
    for k in range(len(corners)):
        p0, p1 = corners[k], corners[(k + 1) % len(corners)]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(4, int(span / 90.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 50.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 320.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[1] - prev[1], p[0] - prev[0])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.5, mz + 1.5, ln + 4.0, 2.0, yaw=ang)
            if 0 < i < n and i % 2 == 0:
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 8.0, 4.0, 4.0, 5.0)
            prev = p


def vine_pergola(f, tag, cx, cy, w, d, ztop, seed):
    """Four posts, perimeter beams, open slats and a leafy vine canopy over a w (lx) by d (ly) dining area."""
    rng = random.Random(seed)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0,
                  ztop, ztop + 280.0, 14.0, 14.0)
    # beams along ly at the lx ends, sitting on the posts; beams along lx underneath, butted to their inner faces
    for sx in (-1.0, 1.0):
        f.box(f"{tag}_beam_y", "blackmetal", cx + sx * w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 24.0)
    for sy in (-1.0, 1.0):
        f.box(f"{tag}_beam_x", "blackmetal", cx, cy + sy * d / 2.0, ztop + 268.0, ztop + 280.0, w - 12.0, 12.0)
    x = cx - w / 2.0 + 30.0
    while x <= cx + w / 2.0 - 30.0:
        f.box(f"{tag}_slat", "darkmetal", x, cy, ztop + 296.0, ztop + 304.0, 10.0, d + 24.0)
        x += 60.0
    # warm strip under the front (+lx) beam
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 273.0, ztop + 280.0, 6.0, d - 40.0)
    # vine canopy over the slats, with hanging clusters at the two lx ends
    for _ in range(18):
        mk = "leaf" if rng.random() < 0.5 else "leafb"
        f.ell(f"{tag}_vine", mk, rng.uniform(cx - w / 2.0 + 20.0, cx + w / 2.0 - 20.0),
              rng.uniform(cy - d / 2.0 + 20.0, cy + d / 2.0 - 20.0), ztop + rng.uniform(300.0, 318.0),
              rng.uniform(40.0, 75.0), rng.uniform(35.0, 60.0), rng.uniform(14.0, 22.0))
    for sx in (-1.0, 1.0):
        for _ in range(3):
            hx = cx + sx * w / 2.0
            hy = rng.uniform(cy - d / 2.0 + 60.0, cy + d / 2.0 - 60.0)
            f.cyl(f"{tag}_stem", "bark", hx, hy, ztop + 262.0, ztop + 296.0, 1.2)
            f.ell(f"{tag}_hang", "leaf", hx, hy, ztop + 252.0, 22.0, 30.0, 16.0)
    bump("pergolas")


# ------------------------------------------------------------------ the taverna building
def shutter_pair_front(f, tag, deck, lx_face, win_ly0, win_ly1):
    """Paired blue louvered shutters flat on the front wall face beside a window (lx_face is the wall front).

    Shutter panels span from each window edge outward along the wall, the frame verticals butt their inner
    edges, and five louvre bars sit proud of each panel. Panels are 120 cm wide, 130 cm tall (deck+85..215).
    """
    for cy in (win_ly0 - 60.0, win_ly1 + 60.0):
        # panel: centre lx just proud of the wall face, butting the window frame at its inner edge
        f.box(f"{tag}_shut", "blue", lx_face + 3.0, cy, deck + 85.0, deck + 215.0, 6.0, 120.0)
        for zo in (95.0, 120.0, 145.0, 170.0, 195.0):
            f.box(f"{tag}_slat", "navy", lx_face + 9.0, cy, deck + zo, deck + zo + 7.0, 6.0, 100.0)
        bump("shutters")


def front_window(f, tag, deck, ly0, ly1):
    """A warm-glass window in the front wall opening ly0..ly1 (z deck+90..210), framed and shuttered."""
    cy = (ly0 + ly1) / 2.0
    f.box(f"{tag}_pane", "warm", -442.0, cy, deck + 90.0, deck + 210.0, 5.0, ly1 - ly0)
    # navy perimeter frame on the wall front face (lx -430), bars butting at the corners, never over the pane
    f.box(f"{tag}_fbar_t", "navy", -426.0, cy, deck + 210.0, deck + 218.0, 8.0, ly1 - ly0)
    f.box(f"{tag}_fbar_b", "navy", -426.0, cy, deck + 82.0, deck + 90.0, 8.0, ly1 - ly0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", -426.0, cy + s * ((ly1 - ly0) / 2.0 + 4.0),
              deck + 90.0, deck + 210.0, 8.0, 8.0)
    # stone sill under the frame, butted to the wall face
    f.box(f"{tag}_sill", "stonelight", -414.0, cy, deck + 70.0, deck + 82.0, 32.0, (ly1 - ly0) + 32.0)
    shutter_pair_front(f, tag, deck, -430.0, ly0, ly1)


def side_window(f, tag, deck, side, lx0, lx1):
    """A warm-glass window in a side wall (opening lx0..lx1, z deck+100..220) with blue shutters outside.

    The wall centre is at ly = side*868 with its outer face at side*880; frames, sill and shutters sit proud
    of that face and butt each other along lx.
    """
    cx = (lx0 + lx1) / 2.0
    f.box(f"{tag}_pane", "warm", cx, side * 868.0, deck + 100.0, deck + 220.0, lx1 - lx0, 5.0)
    yo = side * 884.0   # frame centre, proud of the outer face at side*880
    f.box(f"{tag}_fbar_t", "navy", cx, yo, deck + 220.0, deck + 228.0, lx1 - lx0, 8.0)
    f.box(f"{tag}_fbar_b", "navy", cx, yo, deck + 92.0, deck + 100.0, lx1 - lx0, 8.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fbar_v", "navy", cx + s * ((lx1 - lx0) / 2.0 + 4.0), yo,
              deck + 100.0, deck + 220.0, 8.0, 8.0)
    f.box(f"{tag}_sill", "stonelight", cx, side * 896.0, deck + 84.0, deck + 92.0, (lx1 - lx0) + 32.0, 32.0)
    for cy in (lx0 - 60.0, lx1 + 60.0):
        f.box(f"{tag}_shut", "blue", cy, side * 883.0, deck + 95.0, deck + 225.0, 120.0, 6.0)
        for zo in (105.0, 130.0, 155.0, 180.0, 205.0):
            f.box(f"{tag}_slat", "navy", cy, side * 889.0, deck + zo, deck + zo + 7.0, 100.0, 6.0)
        bump("shutters")


def build_taverna(f, tag, deck, name):
    """The whitewashed taverna building on the back of the terrace: walls round the openings, hatch,
    counter and shelves inside, flat roof with parapet and planters, blue shutters and doors."""
    # back wall (centre lx -1088, thickness 24, ly -880..880): door opening ly -55..55, window ly 520..680
    for (ly0, ly1) in ((-880.0, -55.0), (55.0, 520.0), (680.0, 880.0)):
        f.box(f"{tag}_bwall", "white", -1088.0, (ly0 + ly1) / 2.0, deck, deck + 320.0, 24.0, ly1 - ly0)
    f.box(f"{tag}_bwall", "white", -1088.0, 0.0, deck + 210.0, deck + 320.0, 24.0, 110.0)      # door lintel
    f.box(f"{tag}_bwall", "white", -1088.0, 600.0, deck, deck + 120.0, 24.0, 160.0)           # below window
    f.box(f"{tag}_bwall", "white", -1088.0, 600.0, deck + 230.0, deck + 320.0, 24.0, 160.0)    # above window
    f.box(f"{tag}_bpane", "warm", -1088.0, 600.0, deck + 120.0, deck + 230.0, 5.0, 160.0)
    f.box(f"{tag}_bdoor", "blue", -1088.0, 0.0, deck, deck + 210.0, 6.0, 110.0)               # blue back door
    f.box(f"{tag}_bhandle", "steel", -1094.0, 38.0, deck + 100.0, deck + 108.0, 6.0, 18.0)
    for cy in (450.0, 750.0):                                                                  # back shutters, outside face lx -1100
        f.box(f"{tag}_bshut", "blue", -1103.0, cy, deck + 115.0, deck + 235.0, 6.0, 120.0)
        for zo in (125.0, 150.0, 175.0, 200.0):
            f.box(f"{tag}_bslat", "navy", -1109.0, cy, deck + zo, deck + zo + 7.0, 6.0, 100.0)
        bump("shutters")
    # side walls (centres ly +-868, thickness 24): runs between the back wall inner face (-1076) and the
    # front wall inner face (-454), so the corners butt instead of overlapping; window lx -800..-560
    for s in (1.0, -1.0):
        for (lx0, lx1) in ((-1076.0, -800.0), (-560.0, -454.0)):
            f.box(f"{tag}_swall", "white", (lx0 + lx1) / 2.0, s * 868.0, deck, deck + 320.0, lx1 - lx0, 24.0)
        f.box(f"{tag}_swall", "white", -680.0, s * 868.0, deck, deck + 100.0, 240.0, 24.0)
        f.box(f"{tag}_swall", "white", -680.0, s * 868.0, deck + 220.0, deck + 320.0, 240.0, 24.0)
        side_window(f, f"{tag}_swin", deck, s, -800.0, -560.0)
    # front wall (centre lx -442, thickness 24, ly -880..880): two windows and a central serving hatch
    for (ly0, ly1) in ((-880.0, -730.0), (-470.0, -320.0), (320.0, 470.0), (730.0, 880.0)):
        f.box(f"{tag}_fwalls", "white", -442.0, (ly0 + ly1) / 2.0, deck, deck + 320.0, 24.0, ly1 - ly0)
    for (ly0, ly1) in ((-730.0, -470.0), (470.0, 730.0)):
        cy = (ly0 + ly1) / 2.0
        f.box(f"{tag}_fwallb", "white", -442.0, cy, deck, deck + 90.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_fwalla", "white", -442.0, cy, deck + 210.0, deck + 320.0, 24.0, ly1 - ly0)
    f.box(f"{tag}_lintel", "white", -442.0, 0.0, deck + 230.0, deck + 320.0, 24.0, 640.0)     # hatch lintel
    front_window(f, f"{tag}_win_a", deck, -730.0, -470.0)
    front_window(f, f"{tag}_win_b", deck, 470.0, 730.0)
    # blue fascia on the lintel front face, lit name just proud of it, facing the terrace (+lx)
    f.box(f"{tag}_fascia", "blue", -426.0, 0.0, deck + 258.0, deck + 302.0, 8.0, 900.0)
    f.text(f"{tag}_sign", name, -418.0, 0.0, deck + 280.0, 36.0, (255, 230, 190))
    # interior seen through the hatch: serving counter with jars, back shelves with bottles, pendants
    f.box(f"{tag}_counter", "darkmetal", -560.0, 0.0, deck, deck + 96.0, 70.0, 750.0)
    f.box(f"{tag}_ctop", "stonelight", -560.0, 0.0, deck + 96.0, deck + 104.0, 86.0, 766.0)
    for j, ly in enumerate((-240.0, -120.0, 0.0, 120.0, 240.0)):
        mk = ("warm", "roofglass", "bulb")[j % 3]
        f.cyl(f"{tag}_jar", mk, -560.0, ly, deck + 104.0, deck + 128.0, 13.0)
    for z in (deck + 150.0, deck + 205.0):
        f.box(f"{tag}_shelf", "stonelight", -1050.0, -400.0, z, z + 6.0, 36.0, 600.0)
        for j in range(6):
            mk = ("warm", "roofglass", "bulb")[j % 3]
            f.cyl(f"{tag}_shelfjar", mk, -1058.0, -600.0 + j * 80.0, z + 6.0, z + 30.0, 9.0)
    f.box(f"{tag}_bbback", "darkstone", -1072.0, -400.0, deck + 140.0, deck + 240.0, 8.0, 620.0)
    for ly in (-160.0, 160.0):
        f.cyl(f"{tag}_pendrod", "blackmetal", -442.0, ly, deck + 214.0, deck + 230.0, 2.0)
        f.ell(f"{tag}_pendbulb", "bulb", -442.0, ly, deck + 207.0, 7.0, 7.0, 8.0)
    # bar stools on the apron in front of the hatch
    for ly in (-200.0, 0.0, 200.0):
        f.cyl(f"{tag}_stool_seat", "cream", -330.0, ly, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", -330.0, ly, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", -330.0, ly, deck, deck + 8.0, 20.0)
    # flat roof: slab with blue front fascia, capped parapet, planted boxes and a vent
    f.box(f"{tag}_proof", "white", -765.0, 0.0, deck + 320.0, deck + 352.0, 694.0, 1784.0)
    f.box(f"{tag}_proofascia", "blue", -414.0, 0.0, deck + 320.0, deck + 352.0, 8.0, 1400.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_rpar_s", "white", -773.0, s * 872.0, deck + 352.0, deck + 402.0, 678.0, 24.0)
        f.box(f"{tag}_rparcap_s", "blue", -773.0, s * 872.0, deck + 402.0, deck + 410.0, 694.0, 32.0)
    f.box(f"{tag}_rpar_f", "white", -422.0, 0.0, deck + 352.0, deck + 402.0, 24.0, 1720.0)
    f.box(f"{tag}_rparcap_f", "blue", -422.0, 0.0, deck + 402.0, deck + 410.0, 32.0, 1712.0)
    f.box(f"{tag}_rpar_b", "white", -1100.0, 0.0, deck + 352.0, deck + 402.0, 24.0, 1720.0)
    f.box(f"{tag}_rparcap_b", "blue", -1100.0, 0.0, deck + 402.0, deck + 410.0, 32.0, 1712.0)
    for ly in (-420.0, 0.0, 420.0):
        shrub_planter(f, f"{tag}_roofpl", -765.0, ly, deck + 352.0)
    f.box(f"{tag}_vent", "white", -1020.0, -650.0, deck + 352.0, deck + 430.0, 90.0, 90.0)
    f.box(f"{tag}_ventcap", "blue", -1020.0, -650.0, deck + 430.0, deck + 438.0, 110.0, 110.0)
    bump("buildings")


def build_shell(f, tag, plan):
    """Foundations, the stone slab and paver deck, side and back parapets with blue caps, gate piers
    at the back opening, and the glass view rail on the front (+lx) edge."""
    deck, f0 = plan["deck"], plan["f0"]
    w, d = LX1 - LX0, 2 * LYH
    f.box(f"{tag}_found_f", "stone", LX1, 0.0, plan["zlo"], f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", LX0, 0.0, plan["zlo"], f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, LYH, plan["zlo"], f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -LYH, plan["zlo"], f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_x", "stone", 0.0, 0.0, plan["zlo"], f0, 100.0, d)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    nx = max(1, int(round(w / 112.0)))
    ny = max(1, int(round(d / 112.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_paver", "stonelight", LX0 + (i + 0.5) * w / nx,
                   -LYH + (j + 0.5) * d / ny, deck - 2.5, w / nx - 2.0, d / ny - 2.0, 5.0)
    # side parapets full length; back parapet in two runs butted to the side walls' inner faces,
    # leaving a 600 cm gate gap (ly -300..300) between the gate piers
    for s in (1.0, -1.0):
        f.box(f"{tag}_par_side", "white", 0.0, s * (LYH - 12.0), deck, deck + 55.0, w, 24.0)
        f.box(f"{tag}_parcap_side", "blue", 0.0, s * (LYH - 12.0), deck + 55.0, deck + 63.0, w, 32.0)
        f.box(f"{tag}_par_back", "white", LX0 + 12.0, s * 818.0, deck, deck + 55.0, 24.0, 916.0)
        f.box(f"{tag}_parcap_back", "blue", LX0 + 16.0, s * 786.0, deck + 55.0, deck + 63.0, 32.0, 972.0)
        f.box(f"{tag}_pier", "stone", LX0 + 30.0, s * 330.0, deck, deck + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 30.0, s * 330.0, deck + 190.0, deck + 200.0, 64.0, 64.0)
    glass_rail_along_y(f, tag + "_rail_front", LX1 - 12.0, -LYH + 40.0, LYH - 40.0, deck)


def build_restaurant(b, tag, plan, name, site_idx):
    """Queue one whole rooftop taverna for a passed candidate."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    deck = plan["deck"]
    build_shell(f, tag, plan)
    build_taverna(f, tag, deck, name)
    # apron: round tables either side of the hatch stools, olives flanking the building
    round_dining(f, tag + "_apron", -180.0, 780.0, deck, parasol=False, site_idx=site_idx)
    round_dining(f, tag + "_apron", -180.0, -780.0, deck, parasol=False, site_idx=site_idx)
    potted_olive(f, tag + "_ol_bld", -600.0, 1080.0, deck, 556000 + site_idx * 100 + 1)
    potted_olive(f, tag + "_ol_bld", -600.0, -1080.0, deck, 556000 + site_idx * 100 + 2)
    # vine pergola over the two long communal tables
    vine_pergola(f, tag + "_pg", 475.0, 0.0, 750.0, 1600.0, deck, 556100 + site_idx)
    communal_table(f, tag + "_comm", 300.0, 0.0, deck)
    communal_table(f, tag + "_comm", 650.0, 0.0, deck)
    potted_olive(f, tag + "_ol_pg", 800.0, 1050.0, deck, 556000 + site_idx * 100 + 3, planter_r=85.0, h=360.0)
    potted_olive(f, tag + "_ol_pg", 800.0, -1050.0, deck, 556000 + site_idx * 100 + 4, planter_r=85.0, h=360.0)
    # front zone: parasol tables, bay-facing benches, telescope at the glass rail
    round_dining(f, tag + "_front", 1100.0, 650.0, deck, parasol=True, site_idx=site_idx)
    round_dining(f, tag + "_front", 1100.0, -650.0, deck, parasol=True, site_idx=site_idx + 1)
    bench(f, tag + "_bench", 1150.0, 1050.0, deck)
    bench(f, tag + "_bench", 1150.0, -1050.0, deck)
    telescope(f, tag + "_scope", 1225.0, 0.0, deck)
    festoon(f, tag + "_fest", [(-1200.0, -1150.0), (-1200.0, 1150.0), (1200.0, 1150.0), (1200.0, -1150.0)], deck)
    f.light(f"{tag}_hatch_light", -380.0, 0.0, deck + 260.0, 1800.0, 2600.0)
    f.light(f"{tag}_front_light", 950.0, 0.0, deck + 300.0, 1500.0, 2800.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangle, so allow_water=True (the
    # par_olive_terraces / par_hilltop_lookouts precedent). Sites still need dry traced ground at every
    # sample and a real fall-away view; see evaluate().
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
    chan = channel_candidates()
    bay = bay_candidates()
    log(f"candidates: {len(chan)} ship-channel, {len(bay)} bay (channel headings excluded)")

    def attempt(cand):
        nonlocal built
        if built >= MAXB:
            return
        plan = evaluate(clear, cand)
        if plan is None:
            return
        for (bx, by) in centres:
            if math.hypot(plan["x"] - bx, plan["y"] - by) < MIN_SPACING:
                log(f"skip {cand[3]} at ({plan['x']:.0f}, {plan['y']:.0f}): within "
                    f"{MIN_SPACING:.0f} cm of a rooftop taverna already built this run")
                return
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 - LX0, 2 * LYH) / 2.0 + 400.0   # rotated footprint bounding box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0, z1 = plan["zlo"], plan["deck"] + 460.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} rooftop taverna ({cand[3]})"):
            return
        build_restaurant(b, tag, plan, name, built)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("tavernas")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; deck {plan['deck']:.0f}, ground {plan['zmin']:.0f}..{plan['zmax']:.0f}, "
            f"{plan['deck'] - WATER_Z:.0f} cm over the water, {plan['views']}/3 view lines)")

    ci = 0
    while ci < len(chan) and built < MAX_CHANNEL_FIRST:
        attempt(chan[ci])
        ci += 1
    log(f"ship-channel phase: {built} taverna(s) built, {ci} candidates tried")
    bi = 0
    while bi < len(bay) and built < MAXB:
        attempt(bay[bi])
        bi += 1
    log(f"bay phase: {built} taverna(s) built, {bi} candidates tried")
    while ci < len(chan) and built < MAXB:
        attempt(chan[ci])
        ci += 1
    log(f"channel fill phase: {built} taverna(s) built, {ci}/{len(chan)} channel candidates tried")

    b.flush()
    log(f"done: {built} rooftop tavernas, {COUNT}")
    if not built:
        log("WARNING: no hill-edge site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_ROOFTOP_TAVERNAS DONE")
