"""par_rooftop_tiki_lounges: rooftop tiki lounges on the resort hotels (job 831 of the office swarm).

SWARM.md job table, row 831, word for word:
"| 831 | `par_rooftop_tiki_lounges` | Rooftop tiki lounges on the resort hotels: thatch-look umbrellas in grey,
a tiki bar, plunge pool, palms | `prtkx_` | `City/Paradise/RooftopTiki` |  | open |"

Governing text (SWARM.md, "Passes on 752-789 and paradise layer 8 (797-837, Dec 13)"), word for word:
"818-837 are add-only hangouts for every family, with the same rules as 739-758: own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that finds
nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's tower, clear of
every earlier job's pieces. ... Anything in the bay stays clear of every boat lane. Every RULES.md pass
holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to hang
out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas + Miami + bougie Chicago +
Rodeo drive + Hawaii paradise ... all loaded with places to hang out and enjoy the ambiance of that place
while talking to others. This is a virtual world!"

What it builds (label prefix prtkx_, folder City/Paradise/RooftopTiki, existing materials and the real
palm/leaf-card meshes only, nothing created and nothing saved): up to five rooftop tiki lounges, one per
resort-hotel roof, at least 80 m apart. Each venue (deck 24x17 m down to 14x12 m, either orientation):
- a pale paver deck on a dark sub-slab with a dark border course (top z 12, border top z 15: no two
  surfaces share a height) inside a glass balustrade with a gate gap on the back (-lx) edge;
- a tiki bar along the back edge: a grey thatch-clad counter (dark body, grey vertical slats, pale stone
  top, brass footrail, warm LED strip under the overhang), four back stools facing it, a back bar behind
  (panel, three lit shelves with bottles, warm strips), taps, glasses and an ice bucket on the top, kegs and
  an ice chest in the bartender's gap;
- a grey thatch roof over the bar: four carved posts (grey poles with brass bands and stone capitals),
  beams, two sloped grey thatch planes with course battens, an eave fringe, a ridge roll, a lit
  invented-name sign facing the deck and a festoon string of warm bulbs under the front beam;
- a raised plunge pool toward the front: tiled basin floor, perimeter walls (never a solid deck over the
  water), pale coping butted round the corners, entry steps descending into open water, a submerged bench,
  a ladder, underwater light lenses and wet-edge bands at the waterline;
- two grey thatch-look umbrellas (cone canopy, dark fringe band, finial): one over the view loungers'
  side table, one through the cocktail table;
- a fire bowl lounge (stone bowl, ember bed, flame cones, four stools facing the fire), a high cocktail
  table with two stools, two view loungers with a side table and towel stack, two tiki statues facing the
  pool, four tiki torches (grey shaft bands, brass cups, emissive flames), two gate lanterns, and two
  planters with real palms (SM_ext_palm scaled to about 4.3 m) and leaf-card shrubs (NE corner
  and the SW corner by the gate);
- two shadowless warm point lights (bar light, fire light). No people, no real brands, invented names
  only, no browns on furniture (grey thatch, slate/navy cushions, black metal, steel, pale stone; brass
  only in small fittings, as the earlier rooftop jobs do). No slides, so no Rides JSONs are needed.

Where (found at run time, nothing guessed): resort hotel roofs only, in the same three areas
par_rooftop_cinema_pools.py (job 781, "Pool cinemas on resort roofs") searches: the Lagoon Resort
(ring 3 resort blocks, r3_resort's rsrx_ hotels), the Strip (ring 1 south blocks, out_south's osoux_
fountain hotels) and the Neighborhoods (ring 1 southwest blocks, out_southwest's oswx_ resort
apartments). On a 10 m lattice over those blocks it traces down past World Partition HLOD stand-ins and
hidden actors (the city_rooftops.py way) and keeps flat expanses on a host building's own roof surface at
least 15 m over its block's street, grown into rectangles with a mostly-flat interior. Garage slabs, mall
roofs, pools, terraces and plant/furniture surfaces are not candidates. A venue spot is taken only when a
dense trace grid over its footprint lands on that one roof surface at one height, Clearance.is_clear
passes over the footprint, no rooftop plant/hatch sits within 4 m (low parapets and rails may sit
closer), no piece from an earlier rooftop-dressing job sits within 2 m, no earlier venue of this job is
within 80 m, and the venue's own furniture plan (layout_venue's rectangles) has no overlapping pieces and
stays inside the rail line. One venue per roof rectangle. Everything that does not validate is skipped
and logged; a run with no qualifying roof ends cleanly and builds nothing.

Safety: additions only. The only actors ever destroyed are prtkx_* from a previous run of this script,
and that happens only after every material and mesh has loaded, so a missing asset leaves an old build
standing. Nothing existing is moved, hidden, re-materialled or deleted; nothing is hidden by this job.

Run in the live editor (PC session only):
    py "Scripts/par_rooftop_tiki_lounges.py"
Log: par_rooftop_tiki_lounges.txt next to this script. Safe to re-run (destroys only prtkx_* first).
Units are centimetres, z is up.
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
import outskirts_plan as OP  # noqa: E402

P = "prtkx_"
FOLDER = "City/Paradise/RooftopTiki"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PLZ = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
RO = "/Game/City/Rooftops/"
HT = "/Game/City/Hangout/Downtown/"

# Existing materials only, first choice first. A key with nothing loadable stops the run before anything
# is destroyed (RULES checklist item 8). Every path below was checked under unreal/Content/ on this branch.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "paving": [PLZ + "M_PLZ_Stone", SF + "MI_SF_Stone"],
    "deck_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Black"],
    "white": [PLZ + "M_PLZ_White", SF + "MI_SF_PaleStone"],
    "tile": [HT + "M_Hrtx_PoolTile", PLZ + "M_PLZ_White"],
    "water": [PLZ + "M_PLZ_Water"],
    "waterline": [PLZ + "M_PLZ_StoneDark"],
    "glass": [SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "thatch": [RO + "M_Roof_Grey", HT + "M_Hrtx_FabricSlate"],          # the grey thatch (job row: "in grey")
    "thatch_dark": [PLZ + "M_PLZ_StoneDark", RO + "M_Roof_Black"],
    "cushion": [HT + "M_Hrtx_FabricSlate", LX + "M_Lifex_UmbNavy"],
    "cream": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "table_top": [LX + "M_Lifex_TableTop", PLZ + "M_PLZ_White"],
    "stone_mid": [PLZ + "M_PLZ_Concrete", SF + "MI_SF_Stone"],
    "glow": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "flame": ["/Game/Materials/CEO/M_CEO_Flame", LX + "M_Lifex_Candle"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "bottle": [SF + "MI_SF_Bottle"],
    "leaf": [LX + "M_Lifex_LeafA"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"        # real palm, pivot at the base (~9.5 m at scale 1)
LEAF = "/Game/City/StreetLife/SM_Lifex_LeafA"     # leaf-card cluster mesh for the planter shrubs

LOG = []
COUNT = {}
SKIPPED = []
M = {}
PALM_OK = [False]
PALM_H = [950.0]      # palm height at scale 1, read from its bounds when it loads
LEAF_OK = [False]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"

# Venue sizes (cm), deck (along lx by ly): largest first. The smallest deck is 14 x 12 m.
SIZES = [(2400.0, 1700.0), (2100.0, 1500.0), (1800.0, 1350.0), (1600.0, 1200.0), (1400.0, 1200.0)]
INSET = 75.0              # venue inset from the discovered roof rectangle edge
RAIL_IN = 32.0            # every furniture rectangle must stay this far inside the deck edge (the rail line)
PLANT_KEEP = 400.0        # keep-out around rooftop plant, hatches and kiosks (4 m rule)
ALLOW_NEAR = ("parapet", "roof_edge", "railing", "rail_", "cornice", "balustrade", "coping", "pod_roof",
              "roof_roof", "tw_roof", "htl_roof", "mall_roof", "roof_deck")
MIN_STREET_UP = 1500.0    # a roof must stand 15 m above its block's street
FLAT_TOL = 25.0           # neighbouring traces count as the same roof within this (cm)
ROOF_STEP = 1000.0        # roof scan lattice (10 m)
ROOF_GROW = 200.0         # roof rectangle growth step
ROOF_MAX_STEPS = 24       # up to 48 m from a seed
CHECK_H = 550.0           # clearance height over the roof (palm crowns top out at deck + ~500)
MAX_VENUES = 5
MIN_SEP = 8000.0          # venues at least 80 m apart
MAX_LIGHTS = 10           # two real lights per venue, five venues at most

# Resort areas to search: (area name, outskirts_plan district key, host building prefixes), as job 781.
AREAS = [
    ("Lagoon Resort", "resort", ("rsrx_",)),
    ("the Strip", "south", ("osoux_",)),
    ("the Neighborhoods", "southwest", ("oswx_",)),
]
# Host surfaces that are never a bare roof to build on: garage slabs, mall roofs, pools, terraces and
# furniture/plant pieces. Checked as substrings of the label core after the host prefix.
ROOF_EXCLUDE = ("garage", "gar_", "mall", "pool", "water", "terrace", "cabana", "pergola", "plant",
                "grille", "parapet", "rail", "sign", "vent", "hvac", "car_", "palm", "tree", "topiary",
                "lounger", "chair", "table", "stool", "screen", "awning", "canopy", "slide", "fountain",
                "lake", "_bar", "bar_", "mast", "antenna")
# Earlier jobs that dress roofs: a venue never lands within 2 m of one of their pieces.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "paqx_", "pirx_", "pgkx_", "pbwx_", "padx_", "pbfx_", "pbsx_", "pbvx_",
    "plhx_", "pawx_", "prgx_", "prcx_", "prkx_", "pinfx_", "pdjx_", "prhtx_", "prtx_", "pprcx_",
    "prbqx_", "prcpx_", "prmgx_", "prtnx_", "prghx_", "psobx_", "pjrfx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
)
NAMES = ["MANU TIKI SKYBAR", "KEHAU TIKI ROOF", "NALU ROOF TIKI", "HONU TIKI LOUNGE", "MAKAI TIKI ROOF"]


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. Raises before anything is destroyed when a key has
    nothing loadable (every path was checked under unreal/Content/ on this branch)."""
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if eal.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")
    PALM_OK[0] = eal.does_asset_exist(PALM)
    if PALM_OK[0]:
        try:
            bb = unreal.load_asset(PALM).get_bounding_box()
            PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
        except Exception as e:  # noqa: BLE001
            log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm at scale 1")
        log(f"palm mesh: {PALM} ({PALM_H[0]:.0f} cm tall at scale 1)")
    else:
        log(f"  WARNING: palm mesh missing ({PALM}): planters get leaf-card shrubs only")
    LEAF_OK[0] = eal.does_asset_exist(LEAF)
    if not LEAF_OK[0]:
        log(f"  note: leaf-card mesh missing ({LEAF}): shrubs would be plain ellipsoids")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
_used_labels = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh not loadable: {mesh}")
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a prtkx_ actor to clean up next run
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
    if mat is not None:            # None keeps the real palm mesh's own slot materials
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "lantern", "water", "glass", "bottle", "flame", "wire")


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:             # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z0, z1, r, ry=None):
        """A cylinder centred on x, y between z0 and z1, its axis along local z."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or z1 - z0 < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0,
                                         r / 50.0, ry / 50.0, (z1 - z0) / 100.0))

    def rod(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if min(r, length) < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh_path, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        if min(abs(sx), abs(sy), abs(sz)) < 0.001:
            return
        self._put(label, mesh_path, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, size, rgb, yaw=0.0):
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
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []
        return n


def give_label(label):
    """A unique actor label with our prefix (a re-run destroys all prtkx_ actors first)."""
    lab = P + label
    k = 2
    while lab in _used_labels:
        lab = P + f"{label}_{k}"
        k += 1
    _used_labels.add(lab)
    return lab


def text_now(label, text, x, y, z, yaw, size, rgb):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(give_label(label))   # first: a failure below leaves a prtkx_ actor to clean up next run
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
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    bump("signs")


LIGHT_COUNT = [0]


def light_now(label, x, y, z, intensity, radius, rgb):
    if LIGHT_COUNT[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(give_label(label))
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
    LIGHT_COUNT[0] += 1
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: origin (ox, oy, oz), +lx toward yaw. box()/cyl() take local z0..z1 heights."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + z0, self.oz + z1, r, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.rod(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r, pitch=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh_path, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh_path, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, size, rgb, self.yaw + yaw)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def seg(self, label, mk, p0, p1, r):
        """A rod between two local points (festoon wire / brace convention)."""
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        mz = (p0[2] + p1[2]) / 2.0
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        d = math.sqrt(dx * dx + dy * dy + dz * dz)
        if d < 1.0:
            return
        self.rod(label, mk, mx, my, mz, d, r,
                 yaw=math.degrees(math.atan2(dy, dx)), pitch=math.degrees(math.asin(max(-1.0, min(1.0, dz / d)))))


# ------------------------------------------------------------------ venue layout (pure maths, no unreal)
# Every centre and size of one venue, derived from the deck size W x D alone. layout_venue() and
# venue_rects() read the same numbers the builders build from, so the plan check cannot drift from the
# build. Local frame: lx along the deck (+lx toward the view/pool end), ly across, z from the deck top.
def layout_venue(W, D):
    HW, HD = W / 2.0, D / 2.0
    bar_cy = 0.05 * D
    bar_len = 0.52 * D
    counter_cx = -HW + 330.0
    lay = {
        "W": W, "D": D, "HW": HW, "HD": HD,
        "bar_cy": bar_cy, "bar_len": bar_len,
        "counter_cx": counter_cx,
        "back_cx": counter_cx - 150.0,
        "stool_cx": counter_cx + 150.0,
        "stool_lys": [bar_cy + f * bar_len for f in (-0.34, -0.115, 0.115, 0.34)],
        "keg_ly0": bar_cy - bar_len / 2.0 + 85.0,
        "chest_ly": bar_cy - bar_len / 2.0 + 215.0,
        "keg_cx": counter_cx - 82.0,
        "sign_w": min(620.0, bar_len * 0.85),
        "gate_cy": -HD + 240.0,
        "pool_cx": 0.12 * W, "pool_cy": 0.14 * D,
        "pool_L": min(0.42 * W, 950.0), "pool_W": min(0.38 * D, 620.0),
    }
    lay["pool_x0"] = lay["pool_cx"] - lay["pool_L"] / 2.0
    lay["pool_x1"] = lay["pool_cx"] + lay["pool_L"] / 2.0
    lay["pool_y0"] = lay["pool_cy"] - lay["pool_W"] / 2.0
    lay["pool_y1"] = lay["pool_cy"] + lay["pool_W"] / 2.0
    lay["loung_ly"] = lay["pool_y1"] + 95.0
    lay["loung_lxs"] = [lay["pool_cx"] - 160.0, lay["pool_cx"] + 60.0]
    lay["side_table"] = (lay["pool_cx"] + 200.0, lay["loung_ly"])   # grey thatch umbrella stands here too
    lay["cocktail"] = (lay["pool_cx"] - 260.0, lay["pool_y0"] - 180.0)  # umbrella pole through its centre
    lay["fire"] = (HW - 330.0, -HD + 330.0)
    lay["palm_sw"] = (-HW + 260.0, -HD + 115.0)   # small planter in the south-west corner, by the gate
    lay["palm_ne"] = (HW - 127.0, HD - 127.0)     # corner planter, hard against the rail lines
    lay["statues"] = [(lay["pool_x1"] + 110.0, lay["pool_y0"] + 70.0),
                      (lay["pool_x1"] + 110.0, lay["pool_y1"] - 110.0)]
    lay["torches"] = [(-HW + 420.0, -HD + 130.0), (HW - 150.0, -HD + 130.0),
                      (-HW + 150.0, HD - 150.0), (0.0, -HD + 130.0)]
    lay["lanterns"] = [(-HW + 120.0, lay["gate_cy"] - 160.0), (-HW + 120.0, lay["gate_cy"] + 160.0)]
    return lay


def venue_rects(lay):
    """Plan rectangles (name, lx0, lx1, ly0, ly1) of every piece that stands on the deck. Airspace pieces
    (bar roof, sign, umbrella canopies) are excluded on purpose: they hang over the deck by design."""
    out = []

    def R(name, cx, cy, hx, hy):
        out.append((name, cx - hx, cx + hx, cy - hy, cy + hy))

    R("bar counter", lay["counter_cx"], lay["bar_cy"], 47.0, lay["bar_len"] / 2.0)
    R("back bar", lay["back_cx"] + 12.0, lay["bar_cy"], 24.0, lay["bar_len"] / 2.0)
    R("keg", lay["keg_cx"], lay["keg_ly0"], 22.0, 22.0)
    R("keg", lay["keg_cx"], lay["keg_ly0"] + 52.0, 22.0, 22.0)
    R("ice chest", lay["keg_cx"], lay["chest_ly"], 30.0, 48.0)
    for i, ly in enumerate(lay["stool_lys"]):
        R(f"bar stool {i}", lay["stool_cx"], ly, 26.0, 26.0)
    for sx in (-62.0, 62.0):
        for sy in (-1.0, 1.0):
            R("bar roof post", lay["counter_cx"] + sx, lay["bar_cy"] + sy * (lay["bar_len"] / 2.0 + 30.0), 10.0, 10.0)
    # the coping overhangs the basin walls by 20 cm in x and 12 cm in y, so the rect is the coping outline
    R("plunge pool", lay["pool_cx"], lay["pool_cy"], lay["pool_L"] / 2.0 + 20.0, lay["pool_W"] / 2.0 + 12.0)
    for i, lx in enumerate(lay["loung_lxs"]):
        R(f"lounger {i}", lx, lay["loung_ly"], 95.0, 33.0)
    R("side table+umbrella", lay["side_table"][0], lay["side_table"][1], 26.0, 26.0)
    R("cocktail table+umbrella", lay["cocktail"][0], lay["cocktail"][1], 45.0, 45.0)
    for s in (-1.0, 1.0):
        R("cocktail stool", lay["cocktail"][0] + s * 95.0, lay["cocktail"][1], 26.0, 26.0)
    R("fire bowl", lay["fire"][0], lay["fire"][1], 72.0, 72.0)
    for k in range(4):
        a = math.radians(45.0 + 90.0 * k)
        R(f"fire stool {k}", lay["fire"][0] + 210.0 * math.cos(a), lay["fire"][1] + 210.0 * math.sin(a), 26.0, 26.0)
    R("palm planter SW", lay["palm_sw"][0], lay["palm_sw"][1], 75.0, 75.0)
    R("palm planter NE", lay["palm_ne"][0], lay["palm_ne"][1], 85.0, 85.0)
    for i, (lx, ly) in enumerate(lay["statues"]):
        R(f"tiki statue {i}", lx, ly, 28.0, 24.0)
    for i, (lx, ly) in enumerate(lay["torches"]):
        R(f"tiki torch {i}", lx, ly, 16.0, 16.0)
    for i, (lx, ly) in enumerate(lay["lanterns"]):
        R(f"gate lantern {i}", lx, ly, 26.0, 26.0)
    return out


def plan_ok(lay, name):
    """No two furniture rectangles overlap by more than half a centimetre, and every one stays inside the
    rail line. Returns (ok, why)."""
    HW, HD = lay["HW"], lay["HD"]
    rects = venue_rects(lay)
    for (nm, x0, x1, y0, y1) in rects:
        if x0 < -HW + RAIL_IN or x1 > HW - RAIL_IN or y0 < -HD + RAIL_IN or y1 > HD - RAIL_IN:
            return False, f"'{name}': {nm} at ({x0:.0f}..{x1:.0f}, {y0:.0f}..{y1:.0f}) crosses the rail line"
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            (na, ax0, ax1, ay0, ay1), (nb, bx0, bx1, by0, by1) = rects[i], rects[j]
            if min(ax1, bx1) - max(ax0, bx0) > 0.5 and min(ay1, by1) - max(ay0, by0) > 0.5:
                return False, f"'{name}': {na} overlaps {nb}"
    return True, ""


# ------------------------------------------------------------------ shared part builders (z from the frame base)
def leaf_puffs(f, lx, ly, zc, r, seed=0, n=7):
    """A clipped shrub: a leaf-material core with leaf-card clusters round it (the cinema_pools pattern)."""
    rng = random.Random(seed)
    f.ell("shrub_core", "leaf", lx, ly, zc, r * 0.8, r * 0.8, r * 0.72)
    if LEAF_OK[0]:
        for _ in range(n):
            a = rng.uniform(0.0, 360.0)
            b = math.acos(rng.uniform(-1.0, 1.0))
            rr = r * rng.uniform(0.8, 1.0)
            px = rr * math.sin(b) * math.cos(math.radians(a))
            py = rr * math.sin(b) * math.sin(math.radians(a))
            pz = rr * math.cos(b) * 0.72
            s = rng.uniform(0.5, 0.7)
            f.mesh("shrub_leaf", LEAF, "leaf", lx + px, ly + py, zc + pz,
                   yaw=rng.uniform(0.0, 360.0), pitch=rng.uniform(-24.0, 24.0), roll=rng.uniform(-24.0, 24.0),
                   sx=s, sy=s, sz=s * 0.9)
        bump("shrub leaf cards", n)
    bump("shrubs")


def palm_planter(f, lx, ly, seed=0, size=170.0):
    """A square stone planter (walled ring round visible soil) with a real palm and shrub puffs."""
    pf = f.sub(lx, ly)
    hw = size / 2.0
    pf.box("planter_base", "stone_mid", 0.0, 0.0, 0.0, 14.0, size, size)
    for sy in (-1.0, 1.0):
        pf.box("planter_wall", "planter", 0.0, sy * (hw - 8.0), 14.0, 62.0, size, 16.0)
        pf.box("planter_wall", "planter", sy * (hw - 8.0), 0.0, 14.0, 62.0, 16.0, size - 32.0)
    pf.box("planter_soil", "soil", 0.0, 0.0, 52.0, 58.0, size - 32.0, size - 32.0)
    if PALM_OK[0]:
        s = 430.0 / PALM_H[0]
        pf.mesh("palm", PALM, None, 0.0, 0.0, 58.0, yaw=float((seed * 37) % 360), sx=s, sy=s, sz=s)
        pf.cyl("palm_uplight", "glow", 0.0, 0.0, 58.0, 63.0, 17.0)
        bump("palms real")
    else:
        leaf_puffs(pf, 0.0, 0.0, 110.0, 55.0, seed=seed)
    off = hw - 33.0
    for sx, sy in ((-off, -off), (off, -off), (-off, off), (off, off)):
        leaf_puffs(pf, sx, sy, 86.0, 30.0, seed=seed + int(sx + sy))
    bump("palm planters")


def tiki_torch(f, lx, ly):
    """A tiki torch: dark base, grey shaft with brass bands, brass cup, emissive flame. No light actor."""
    tf = f.sub(lx, ly)
    tf.cyl("torch_base", "dark", 0.0, 0.0, 0.0, 9.0, 13.0)
    tf.cyl("torch_shaft", "thatch_dark", 0.0, 0.0, 9.0, 150.0, 3.0)
    for z in (50.0, 100.0):
        tf.cyl("torch_band", "brass", 0.0, 0.0, z, z + 6.0, 4.2)
    tf.cyl("torch_cup", "brass", 0.0, 0.0, 150.0, 163.0, 7.0)
    tf.cone("torch_flame", "flame", 0.0, 0.0, 163.0, 203.0, 5.0)
    tf.ell("torch_ember", "bulb_amber", 0.0, 0.0, 176.0, 2.5, 2.5, 8.0)
    bump("tiki torches")


def lantern_post(f, lx, ly, h=300.0):
    """A slim gate lantern: black post, warm glass head, cap and finial. Emissive only, no light actor."""
    lf = f.sub(lx, ly)
    lf.cyl("lamp_base", "black", 0.0, 0.0, 0.0, 18.0, 15.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 18.0, h - 48.0, 4.5)
    lf.box("lamp_glow", "lantern", 0.0, 0.0, h - 42.0, h + 14.0, 19.0, 19.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lf.box("lamp_post", "black", sx * 11.0, sy * 11.0, h - 42.0, h + 14.0, 4.0, 4.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 34.0, 46.0, 46.0)
    lf.ell("lamp_finial", "brass", 0.0, 0.0, h + 41.0, 6.0, 6.0, 6.0)
    bump("gate lanterns")


def grey_thatch_umbrella(f, lx, ly):
    """A thatch-look umbrella in grey: dark pole and base, grey cone canopy with a dark fringe band and a
    brass finial. The pole stands at (lx, ly); the canopy centre is the pole."""
    uf = f.sub(lx, ly)
    uf.cyl("umb_base", "dark", 0.0, 0.0, 0.0, 7.0, 26.0)
    uf.cyl("umb_pole", "dark", 0.0, 0.0, 7.0, 258.0, 3.5)
    uf.cone("umb_canopy", "thatch", 0.0, 0.0, 228.0, 284.0, 160.0)
    uf.cyl("umb_fringe", "thatch_dark", 0.0, 0.0, 214.0, 229.0, 160.0)
    uf.cyl("umb_course", "thatch_dark", 0.0, 0.0, 245.0, 249.0, 106.0)
    uf.cyl("umb_course", "thatch_dark", 0.0, 0.0, 263.0, 267.0, 54.0)
    uf.ell("umb_finial", "brass", 0.0, 0.0, 290.0, 6.0, 6.0, 7.0)
    bump("grey thatch umbrellas")


def back_stool(f, lx, ly, yaw):
    """A bar/fire/cocktail stool facing local +lx of its turn: slate seat, low back on the -lx side."""
    sf = f.sub(lx, ly, yaw)
    sf.cyl("stool_base", "dark", 0.0, 0.0, 0.0, 6.0, 19.0)
    sf.cyl("stool_post", "steel", 0.0, 0.0, 6.0, 66.0, 3.5)
    sf.cyl("stool_seat", "cushion", 0.0, 0.0, 66.0, 75.0, 21.0)
    sf.box("stool_back", "dark", -20.0, 0.0, 75.0, 104.0, 5.0, 40.0)
    for dy in (-14.0, 14.0):
        sf.box("stool_upright", "black", -18.0, dy, 72.0, 78.0, 4.0, 4.0)
    bump("stools")


def deck_lounger(f, lx, ly, yaw=0.0, mk="cream"):
    """A view lounger facing local +lx (head and raised back at -lx): legs, dark frame, pad, pillow."""
    lf = f.sub(lx, ly, yaw)
    for dx in (-80.0, 80.0):
        for dy in (-27.0, 27.0):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 14.0, 5.0, 5.0)
    lf.box("lounger_frame", "black", 0.0, 0.0, 14.0, 22.0, 190.0, 66.0)
    lf.box("lounger_pad", mk, 18.0, 0.0, 22.0, 34.0, 150.0, 60.0)
    lf.box("lounger_back", mk, -76.0, 0.0, 22.0, 56.0, 12.0, 58.0)
    lf.box("lounger_back", mk, -66.0, 0.0, 56.0, 80.0, 12.0, 50.0)
    lf.box("lounger_back", mk, -56.0, 0.0, 80.0, 100.0, 12.0, 42.0)
    lf.box("lounger_pillow", "white", -38.0, 0.0, 34.0, 45.0, 34.0, 44.0)
    bump("deck loungers")


def side_table(f, lx, ly, umbrella=False):
    tf = f.sub(lx, ly)
    tf.cyl("side_top", "table_top", 0.0, 0.0, 48.0, 53.0, 26.0)
    tf.cyl("side_stem", "black", 0.0, 0.0, 5.0, 48.0, 3.0)
    tf.cyl("side_foot", "brass", 0.0, 0.0, 0.0, 5.0, 17.0)
    tf.box("side_towel", "white", 0.0, 0.0, 53.0, 61.0, 38.0, 52.0)
    tf.cyl("side_glass", "glow", 13.0, -11.0, 53.0, 62.0, 3.0)
    if umbrella:
        grey_thatch_umbrella(f, lx, ly)
    bump("side tables")


def cocktail_table(f, lx, ly):
    """A high round cocktail table with two stools facing it and a grey thatch umbrella through its centre."""
    tf = f.sub(lx, ly)
    tf.cyl("cocktail_base", "black", 0.0, 0.0, 0.0, 8.0, 24.0)
    tf.cyl("cocktail_post", "dark", 0.0, 0.0, 8.0, 100.0, 4.0)
    tf.cyl("cocktail_top", "table_top", 0.0, 0.0, 100.0, 107.0, 45.0)
    tf.cyl("cocktail_glass", "glow", 16.0, -10.0, 107.0, 116.0, 3.2)
    tf.cyl("cocktail_glass", "glow", -14.0, 12.0, 107.0, 116.0, 3.2)
    back_stool(f, lx - 95.0, ly, 0.0)
    back_stool(f, lx + 95.0, ly, 180.0)
    grey_thatch_umbrella(f, lx, ly)
    bump("cocktail tables")


def fire_bowl(f, lx, ly):
    """A round stone fire bowl with an ember bed and flames, four stools facing the fire, one warm light."""
    ff = f.sub(lx, ly)
    ff.cyl("fire_outer", "stone_mid", 0.0, 0.0, 0.0, 26.0, 70.0)
    ff.cyl("fire_rim", "stone", 0.0, 0.0, 26.0, 33.0, 64.0)
    ff.cyl("fire_inner", "black", 0.0, 0.0, 33.0, 36.0, 52.0)
    ff.ell("fire_ember", "bulb_amber", 0.0, 0.0, 40.0, 38.0, 38.0, 10.0)
    for k in range(5):
        a = math.radians(k * 72.0 + 20.0)
        fx, fy = 24.0 * math.cos(a), 24.0 * math.sin(a)
        hh = 58.0 + (k * 29) % 22
        ff.cone("fire_flame", "flame", fx, fy, 38.0, 38.0 + hh, 9.0)
    ff.ell("fire_glow", "glow", 0.0, 0.0, 44.0, 46.0, 46.0, 16.0)
    ff.light("fire_light", 0.0, 0.0, 130.0, 520.0, 1200.0, (255, 172, 96))
    for k in range(4):
        a = 45.0 + 90.0 * k
        sx, sy = rel(lx, ly, a, 210.0, 0.0)
        back_stool(f, sx, sy, a + 180.0)     # the sitter faces the fire
    bump("fire bowls")


def tiki_statue(f, lx, ly):
    """A carved stone tiki facing local +lx of its turn: body, collar, head, brow, eyes, nose, bared
    mouth with teeth, and a dark headdress cone. Shallow dark inlay, not slabs stuck on the face."""
    sf = f.sub(lx, ly, 180.0)        # face the pool (-lx in the venue frame)
    sf.box("tiki_body", "stone", 0.0, 0.0, 0.0, 105.0, 36.0, 36.0)
    sf.box("tiki_collar", "brass", 0.0, 0.0, 100.0, 108.0, 42.0, 42.0)
    sf.box("tiki_head", "stone", 0.0, 0.0, 108.0, 172.0, 46.0, 40.0)
    sf.box("tiki_brow", "stone", 26.0, 0.0, 150.0, 160.0, 8.0, 32.0)
    for s in (-1.0, 1.0):
        sf.box("tiki_eye", "black", 24.0, s * 10.0, 138.0, 146.0, 3.0, 9.0)
    sf.box("tiki_nose", "stone", 26.0, 0.0, 128.0, 140.0, 8.0, 7.0)
    sf.box("tiki_mouth", "black", 23.0, 0.0, 114.0, 122.0, 4.0, 26.0)
    for k in range(5):
        sf.box("tiki_teeth", "white", 25.0, -10.0 + 5.0 * k, 116.0, 121.0, 3.0, 3.0)
    sf.cone("tiki_headdress", "thatch_dark", 0.0, 0.0, 172.0, 200.0, 20.0)
    sf.ell("tiki_finial", "brass", 0.0, 0.0, 204.0, 5.0, 5.0, 5.0)
    bump("tiki statues")


def festoon_ly(f, lx, ly0, ly1, z, sag=40.0):
    """A sagging festoon string along ly at fixed lx: wire segments and warm bulbs."""
    span = abs(ly1 - ly0)
    n = max(6, int(span / 60.0))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((lx, ly0 + (ly1 - ly0) * t, z - sag * math.sin(math.pi * t)))
    for a, b in zip(pts[:-1], pts[1:]):
        f.seg("festoon_wire", "wire", a, b, 0.7)
    for i, p in enumerate(pts[1:-1]):
        f.ell("festoon_bulb", "bulb" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.4, 3.4, 4.6)
        bump("festoon bulbs")


# ------------------------------------------------------------------ the tiki bar and its grey thatch roof
def carved_post(f, lx, ly, h=300.0):
    """A carved roof post: grey pole with brass bands and a pale stone capital."""
    pf = f.sub(lx, ly)
    pf.cyl("roof_post", "thatch", 0.0, 0.0, 0.0, h, 9.0)
    for k in range(3):
        pf.cyl("roof_post_band", "brass", 0.0, 0.0, 55.0 + 80.0 * k, 63.0 + 80.0 * k, 10.5)
    pf.box("roof_post_cap", "stone", 0.0, 0.0, h, h + 12.0, 26.0, 26.0)
    bump("carved posts")


def build_bar(f, lay, name):
    """The tiki bar: grey-clad counter with footrail and LED strip, stools facing it, back bar with lit
    bottle shelves, kegs and an ice chest in the bartender's gap, and the grey thatch roof over it all."""
    cx, cy, ln = lay["counter_cx"], lay["bar_cy"], lay["bar_len"]
    # counter: dark body, grey vertical slats on the customer face (+lx), pale top with overhang
    f.box("counter_plinth", "black", cx, cy, 0.0, 9.0, 62.0, ln - 8.0)
    f.box("counter_body", "dark", cx, cy, 9.0, 100.0, 70.0, ln)
    sy = -ln / 2.0 + 13.0
    while sy <= ln / 2.0 - 13.0:
        f.box("counter_slat", "thatch", cx + 36.5, cy + sy, 9.0, 96.0, 3.0, 16.0)
        sy += 26.0
    f.box("counter_top", "table_top", cx, cy, 100.0, 108.0, 94.0, ln + 20.0)
    f.box("counter_led", "glow", cx + 41.0, cy, 96.0, 100.0, 6.0, ln - 20.0)
    f.rod("counter_rail", "brass", cx + 64.0, cy, 28.0, ln - 40.0, 3.0, roll=90.0)
    for by in (-ln / 4.0, 0.0, ln / 4.0):
        f.box("counter_bracket", "brass", cx + 49.0, cy + by, 26.0, 31.0, 28.0, 4.0)
    for ly in lay["stool_lys"]:
        back_stool(f, lay["stool_cx"], ly, 180.0)      # facing the bar (-lx)
    # taps, glasses and an ice bucket on the top
    for k in range(2):
        ty = cy - ln * 0.18 + k * ln * 0.36
        f.cyl("bar_tap", "brass", cx - 10.0, ty, 108.0, 132.0, 3.2)
        f.rod("bar_tap_spout", "brass", cx + 2.0, ty, 132.0, 16.0, 2.0, pitch=90.0)
    for k in range(4):
        f.cyl("bar_glass", "glow", cx + 18.0, cy - ln * 0.28 + k * ln * 0.18, 108.0, 118.0, 3.2)
    f.cyl("bar_bucket", "brass", cx + 24.0, cy + ln * 0.30, 108.0, 132.0, 11.0)
    # back bar: panel behind the bartender's gap, shelves facing +lx with bottles and strips
    bx = lay["back_cx"]
    f.box("back_panel", "dark", bx, cy, 0.0, 212.0, 24.0, ln)
    f.box("back_top", "black", bx, cy, 212.0, 220.0, 30.0, ln + 16.0)
    f.box("back_top_glow", "glow", bx + 8.0, cy, 204.0, 209.0, 4.0, ln - 30.0)
    for sz in (70.0, 135.0, 185.0):
        f.box("back_shelf", "steel", bx + 24.0, cy, sz - 3.0, sz, 24.0, ln - 30.0)
        f.box("back_shelf_strip", "glow", bx + 34.0, cy, sz - 5.5, sz - 3.0, 3.0, ln - 40.0)
        nb = max(4, int((ln - 60.0) / 26.0))
        for i in range(nb):
            by = cy - (ln - 60.0) / 2.0 + (ln - 60.0) * i / max(1, nb - 1)
            bh = 19.0 + ((i * 37 + int(sz)) % 8)
            f.cyl("back_bottle", "bottle", bx + 24.0, by, sz, sz + bh * 0.72, 3.6)
            f.cyl("back_bottle_neck", "bottle", bx + 24.0, by, sz + bh * 0.72, sz + bh, 1.4)
    # kegs and an ice chest in the bartender's gap, against the shelves at the south end
    for dy in (0.0, 52.0):
        f.cyl("keg", "steel", lay["keg_cx"], lay["keg_ly0"] + dy, 0.0, 80.0, 22.0)
        f.cyl("keg_rim", "dark", lay["keg_cx"], lay["keg_ly0"] + dy, 80.0, 86.0, 17.0)
    f.box("ice_chest", "white", lay["keg_cx"], lay["chest_ly"], 0.0, 48.0, 52.0, 96.0)
    f.box("ice_chest_lid", "steel", lay["keg_cx"], lay["chest_ly"], 48.0, 54.0, 58.0, 102.0)
    f.light("bar_light", lay["stool_cx"] + 120.0, cy, 250.0, 560.0, 1300.0, (255, 205, 150))
    bump("tiki bars")

    # ---- grey thatch roof: posts, beams, two pitched planes with battens, fringe, ridge, sign
    for px in (cx - 62.0, cx + 62.0):
        for sy in (-1.0, 1.0):
            carved_post(f, px, cy + sy * (ln / 2.0 + 30.0))
    for px in (cx - 62.0, cx + 62.0):
        f.box("roof_beam", "dark", px, cy, 300.0, 312.0, 12.0, ln + 120.0)
    ang = math.degrees(math.atan2(66.0, 150.0))
    for s in (-1.0, 1.0):
        # east plane (+lx) pitches down toward +lx; west plane mirrors it (positive pitch raises +lx)
        f.box("thatch_plane", "thatch", cx + s * 75.0, cy, 333.0, 345.0, 178.0, ln + 170.0, pitch=-s * ang)
        for u in (0.2, 0.4, 0.6, 0.8):     # thatch course battens, proud of the plane surface
            blx = cx + s * (150.0 - 150.0 * u)
            bz = 306.0 + 66.0 * u + 9.0
            f.box("thatch_batten", "thatch_dark", blx, cy, bz - 2.5, bz + 2.5, 16.0, ln + 160.0, pitch=-s * ang)
        for rx in (-ln / 2.0 - 40.0, -ln / 6.0, ln / 6.0, ln / 2.0 + 40.0):
            f.seg("roof_rafter", "dark", (cx + s * 150.0, cy + rx, 308.0), (cx, cy + rx, 368.0), 4.0)
        f.box("thatch_fringe", "thatch_dark", cx + s * 152.0, cy, 280.0, 304.0, 8.0, ln + 170.0)
    f.rod("roof_ridge", "thatch_dark", cx, cy, 376.0, ln + 180.0, 11.0, roll=90.0)
    # lit name sign hanging under the front eave, facing the deck (+lx)
    sw = lay["sign_w"]
    f.box("bar_sign_panel", "dark", cx + 82.0, cy, 205.0, 262.0, 6.0, sw)
    f.box("bar_sign_trim", "glow", cx + 86.0, cy, 209.0, 214.0, 3.0, sw - 24.0)
    for s in (-1.0, 1.0):
        f.seg("bar_sign_bracket", "dark", (cx + 80.0, cy + s * (sw / 2.0 - 20.0), 262.0),
              (cx + 62.0, cy + s * (ln / 2.0 + 30.0), 306.0), 2.2)
    f.text("bar_sign", name, cx + 88.0, cy, 238.0, 30.0, (255, 226, 180), yaw=0.0)
    for ly in (cy - ln / 4.0, cy, cy + ln / 4.0):     # lanterns under the front beam
        f.cyl("eave_wire", "wire", cx + 62.0, ly, 272.0, 300.0, 0.9)
        f.ell("eave_lantern", "bulb", cx + 62.0, ly, 264.0, 6.0, 6.0, 8.0)
    festoon_ly(f, cx + 62.0, cy - ln / 2.0 - 30.0, cy + ln / 2.0 + 30.0, 296.0, sag=45.0)
    bump("thatch roofs")


# ------------------------------------------------------------------ the plunge pool
def build_pool(f, lay):
    """A raised plunge pool: tiled floor, perimeter walls round open water (never buried in a solid
    deck), butted coping, entry steps, submerged bench, ladder, lenses and wet-edge bands."""
    pcx, pcy = lay["pool_cx"], lay["pool_cy"]
    PL, PW = lay["pool_L"], lay["pool_W"]
    px0, px1 = lay["pool_x0"], lay["pool_x1"]
    py0, py1 = lay["pool_y0"], lay["pool_y1"]
    f.box("pool_floor", "tile", pcx, pcy, 0.0, 8.0, PL, PW)
    for sy in (-1.0, 1.0):
        f.box("pool_wall", "tile", pcx, pcy + sy * (PW / 2.0 - 10.0), 8.0, 62.0, PL, 20.0)
    for sx in (-1.0, 1.0):
        f.box("pool_wall", "tile", pcx + sx * (PL / 2.0 - 10.0), pcy, 8.0, 62.0, 20.0, PW - 40.0)
    # coping butted at the corners: the long runs own the corners, the end runs fit between them
    for sy in (-1.0, 1.0):
        f.box("pool_coping", "white", pcx, pcy + sy * (PW / 2.0 - 10.0), 62.0, 70.0, PL + 40.0, 44.0)
    for sx in (-1.0, 1.0):
        f.box("pool_coping", "white", pcx + sx * (PL / 2.0 - 10.0), pcy, 62.0, 70.0, 44.0, PW - 64.0)
    # entry steps at the west end descending eastward into the water (water top z 60)
    for k, top in enumerate((64.0, 50.0, 36.0)):
        f.box("pool_step", "tile", px0 + 49.0 + k * 58.0, pcy, 8.0, top, 58.0, PW - 40.0)
    wx0 = px0 + 78.0                       # water starts at the first submerged tread's west edge
    f.box("pool_water", "water", (wx0 + px1 - 20.0) / 2.0, pcy, 54.0, 60.0, px1 - 20.0 - wx0, PW - 40.0)
    # submerged bench along the south wall, east of the steps
    bx0 = px0 + 210.0
    f.box("pool_bench", "tile", (bx0 + px1 - 40.0) / 2.0, py0 + 70.0, 8.0, 36.0, px1 - 40.0 - bx0, 100.0)
    # wet-edge bands just above the waterline, on the inner faces
    for sy in (-1.0, 1.0):
        f.box("wet_edge", "waterline", (px0 + 194.0 + px1 - 20.0) / 2.0, pcy + sy * (PW / 2.0 - 18.0),
              60.0, 62.0, px1 - 20.0 - (px0 + 194.0), 4.0)
    f.box("wet_edge", "waterline", px1 - 22.0, pcy, 60.0, 62.0, 4.0, PW - 64.0)
    # underwater light lenses on the north and east inner faces
    for i in range(3):
        lx = px0 + 230.0 + i * max(60.0, (PL - 320.0) / 2.0)
        f.box("pool_lens", "glow", lx, py1 - 22.0, 34.0, 41.0, 18.0, 4.0)
    f.box("pool_lens", "glow", px1 - 22.0, pcy, 34.0, 41.0, 4.0, 18.0)
    # ladder on the east wall: rails from the basin floor over the coping, grips and rungs
    for sy in (-28.0, 28.0):
        f.cyl("ladder_rail", "steel", px1 - 30.0, pcy + sy, 8.0, 80.0, 2.2)
        f.rod("ladder_grip", "steel", px1 - 18.0, pcy + sy, 80.0, 32.0, 2.2, pitch=90.0)
    for rz in (24.0, 40.0, 56.0):
        f.rod("ladder_rung", "steel", px1 - 30.0, pcy, rz, 56.0, 2.0, roll=90.0)
    bump("plunge pools")


# ------------------------------------------------------------------ one whole venue
def rail_round(f, HW, HD, gate_cy, gate_w=170.0):
    """A glass balustrade round the deck, inset 30 from the edge, sitting on the paver top (z 12) inside
    the border course, with a gate gap centred gate_cy on the -lx edge and warm caps at its sides."""
    x0, x1, y0, y1 = -HW + 30.0, HW - 30.0, -HD + 30.0, HD - 30.0
    gw0, gw1 = gate_cy - gate_w / 2.0, gate_cy + gate_w / 2.0
    posts = set()

    def seg(ax, ay, bx, by):
        length = math.hypot(bx - ax, by - ay)
        if length < 20.0:
            return
        n = max(1, int(length / 150.0))
        for i in range(n + 1):
            t = i / float(n)
            posts.add((round(ax + (bx - ax) * t, 1), round(ay + (by - ay) * t, 1)))
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        if abs(bx - ax) >= abs(by - ay):
            f.box("rail_shoe", "steel", mx, my, 12.0, 19.0, length - 10.0, 7.0)
            f.box("rail_glass", "glass", mx, my, 19.0, 112.0, length - 10.0, 2.5)
            f.box("rail_top", "steel", mx, my, 112.0, 119.0, length - 6.0, 7.0)
        else:
            f.box("rail_shoe", "steel", mx, my, 12.0, 19.0, 7.0, length - 10.0)
            f.box("rail_glass", "glass", mx, my, 19.0, 112.0, 2.5, length - 10.0)
            f.box("rail_top", "steel", mx, my, 112.0, 119.0, 7.0, length - 6.0)

    seg(x0, y1, x1, y1)
    seg(x0, y0, x1, y0)
    seg(x1, y0, x1, y1)
    seg(x0, y0, x0, gw0)
    seg(x0, gw1, x0, y1)
    for px, py in sorted(posts):
        f.box("rail_post", "steel", px, py, 12.0, 115.0, 5.0, 5.0)
    for gy in (gw0, gw1):
        f.box("rail_gate_cap", "glow", x0, gy, 115.0, 123.0, 9.0, 9.0)
    bump("glass rails")


def build_venue(b, cx, cy, z, yaw, W, D, name, idx):
    """Queue one whole tiki lounge into batch b (the caller merges or drops it). Frame origin at the
    deck centre on the roof, +lx toward the view/pool end, oz = roof top. Returns True when built."""
    lay = layout_venue(W, D)
    ok, why = plan_ok(lay, name)
    if not ok:
        log(f"  plan check failed for '{name}' ({W:.0f} x {D:.0f}): {why}; venue skipped")
        return False
    f = Frame(b, cx, cy, z, yaw)
    HW, HD = lay["HW"], lay["HD"]
    # deck: dark sub-slab, pale pavers (top z 12), dark border course on top at the edges (top z 15)
    f.box("deck_sub", "deck_dark", 0.0, 0.0, 0.0, 6.0, W, D)
    f.box("deck_pave", "paving", 0.0, 0.0, 6.0, 12.0, W - 4.0, D - 4.0)
    bw = 26.0
    for sy in (-1.0, 1.0):
        f.box("deck_border", "deck_dark", 0.0, sy * (HD - bw / 2.0), 12.0, 15.0, W, bw)
    for sx in (-1.0, 1.0):
        f.box("deck_border", "deck_dark", sx * (HW - bw / 2.0), 0.0, 12.0, 15.0, bw, D - 2.0 * bw)
    g = f.sub(0.0, 0.0, z=12.0)          # furniture stands on the paver tops (border tops sit 3 cm proud)
    build_bar(g, lay, name)
    build_pool(g, lay)
    for lx in lay["loung_lxs"]:
        deck_lounger(g, lx, lay["loung_ly"], mk="navy" if lx == lay["loung_lxs"][0] else "cream")
    side_table(g, lay["side_table"][0], lay["side_table"][1], umbrella=True)
    cocktail_table(g, lay["cocktail"][0], lay["cocktail"][1])
    fire_bowl(g, lay["fire"][0], lay["fire"][1])
    palm_planter(g, lay["palm_sw"][0], lay["palm_sw"][1], seed=83100 + idx * 10 + 1, size=150.0)
    palm_planter(g, lay["palm_ne"][0], lay["palm_ne"][1], seed=83100 + idx * 10 + 2, size=170.0)
    for (lx, ly) in lay["statues"]:
        tiki_statue(g, lx, ly)
    for (lx, ly) in lay["torches"]:
        tiki_torch(g, lx, ly)
    for (lx, ly) in lay["lanterns"]:
        lantern_post(g, lx, ly)
    rail_round(g, HW, HD, lay["gate_cy"])
    bump("tiki lounges")
    return True


# ------------------------------------------------------------------ roof finding (the city_rooftops.py way)
_IGN = []


def hidden_actors():
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def trace_top(x, y, world):
    """Highest hit under x, y, looking past HLOD stand-ins, hidden actors and our own pieces.
    (Roof finding traces from the sky by design, as hang_rooftops.py and city_rooftops.py do: it must
    find roof tops, so the first hit has to be the roof itself, identified by actor label.)"""
    ignore = list(_IGN)
    for _ in range(10):
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is None:
            return t[5].z, ""
        label = actor.get_actor_label()
        cls = actor.get_class().get_name()
        if "HLOD" in label or "HLOD" in cls or label.startswith(P):
            ignore.append(actor)
            continue
        comps = actor.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            ignore.append(actor)
            continue
        return t[5].z, label
    return None, ""


def block_rect(name):
    return OP.block(name)


def street_level(world, x0, x1, y0, y1):
    """Median traced ground just outside the block line (sidewalks and streets); fallback -3800."""
    zs = []
    pts = []
    for i in range(3):
        t = (i + 0.5) / 3.0
        x = x0 + (x1 - x0) * t
        pts += [(x, y0 - 400.0), (x, y1 + 400.0)]
    for i in range(3):
        t = (i + 0.5) / 3.0
        y = y0 + (y1 - y0) * t
        pts += [(x0 - 400.0, y), (x1 + 400.0, y)]
    for x, y in pts:
        z, _lb = trace_top(x, y, world)
        if z is not None:
            zs.append(z)
    if not zs:
        return -3800.0
    zs.sort()
    return zs[len(zs) // 2]


def roof_class(label, prefixes):
    """The host building surface behind a roof hit, or None: a host-prefix actor that is not a garage,
    mall, pool, terrace or other dressed/furniture surface (see ROOF_EXCLUDE)."""
    for p in prefixes:
        if label.startswith(p):
            core = label[len(p):].lower()
            if any(w in core for w in ROOF_EXCLUDE):
                return None
            return label
    return None


def agree(world, cls, z, x, y):
    zz, lb = trace_top(x, y, world)
    return zz is not None and abs(zz - z) <= FLAT_TOL and lb == cls


def expand_rect(world, cls, z, sx, sy):
    """Grow a roof rectangle from a seed while the traces agree; then check the interior is mostly flat roof."""
    x0 = x1 = sx
    y0 = y1 = sy
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, x1 + ROOF_GROW, (y0 + y1) / 2.0):
            x1 += ROOF_GROW
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, x0 - ROOF_GROW, (y0 + y1) / 2.0):
            x0 -= ROOF_GROW
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, (x0 + x1) / 2.0, y1 + ROOF_GROW):
            y1 += ROOF_GROW
        else:
            break
    for _ in range(ROOF_MAX_STEPS):
        if agree(world, cls, z, (x0 + x1) / 2.0, y0 - ROOF_GROW):
            y0 -= ROOF_GROW
        else:
            break
    good = total = 0
    x = x0 + 250.0
    while x <= x1 - 250.0 + 1.0:
        y = y0 + 250.0
        while y <= y1 - 250.0 + 1.0:
            total += 1
            if agree(world, cls, z, x, y):
                good += 1
            y += 500.0
        x += 500.0
    if total and good / total < 0.66:
        return None
    return (x0, x1, y0, y1)


def find_roofs(clear):
    """Every flat resort-hotel roof expanse at least 15 m over its block's street, largest first:
    [(host label, z, rect, block, area name)]."""
    roofs = []
    for area_name, dist_key, prefixes in AREAS:
        blocks = OP.district_blocks(dist_key)
        log(f"{area_name}: {len(blocks)} blocks ({', '.join(blocks)})")
        for block in blocks:
            x0, x1, y0, y1 = block_rect(block)
            street = street_level(clear.world, x0, x1, y0, y1)
            y = y0 + 1500.0 + ROOF_STEP / 2.0
            while y < y1 - 1500.0:
                x = x0 + 1500.0 + ROOF_STEP / 2.0
                while x < x1 - 1500.0:
                    z, lb = trace_top(x, y, clear.world)
                    cls = roof_class(lb, prefixes) if z is not None else None
                    if cls is not None and z >= street + MIN_STREET_UP:
                        if any(r[0] == cls and abs(r[1] - z) <= FLAT_TOL and
                               r[2][0] - ROOF_GROW < x < r[2][1] + ROOF_GROW and
                               r[2][2] - ROOF_GROW < y < r[2][3] + ROOF_GROW for r in roofs):
                            x += ROOF_STEP
                            continue
                        rect = expand_rect(clear.world, cls, z, x, y)
                        if rect is not None and rect[1] - rect[0] >= 800.0 and rect[3] - rect[2] >= 800.0:
                            if not any(r[0] == cls and abs(r[1] - z) <= 100.0 and
                                       r[2][0] < rect[1] and rect[0] < r[2][1] and
                                       r[2][2] < rect[3] and rect[2] < r[2][3] for r in roofs):
                                roofs.append((cls, z, rect, block, area_name))
                                log(f"roof on {block} ({area_name}): {cls} at z {z:.0f}, "
                                    f"{rect[1] - rect[0]:.0f} x {rect[3] - rect[2]:.0f} cm")
                    x += ROOF_STEP
                y += ROOF_STEP
    roofs.sort(key=lambda r: -(r[2][1] - r[2][0]) * (r[2][3] - r[2][2]))
    log(f"roof rectangles at least 15 m up: {len(roofs)}")
    return roofs


# ------------------------------------------------------------------ placement
def plant_blocked(clear, x0, x1, y0, y1, z, h):
    """Any rooftop plant, hatch, kiosk or screen wall within PLANT_KEEP (4 m) of the footprint.
    Low parapets, rails and roof edges may sit closer. Own claims are skipped."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z + 1.0, z + h), max(z + 1.0, z + h))
    for i in clear._hits(q, PLANT_KEEP):  # noqa: SLF001 - the obs_deck/hang_rooftops precedent for roof checks
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if any(k in lb for k in ALLOW_NEAR):
            continue
        return lb
    return None


def dressed_near(clear, x0, x1, y0, y1, z):
    """An earlier rooftop-dressing job's piece within 2 m of the footprint (plan) at venue heights, or None."""
    q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z - 100.0, z + CHECK_H)
    for i in clear._hits(q, 200.0):  # noqa: SLF001
        lb = clear.boxes[i][1]
        if lb.startswith(P):
            continue
        if lb.startswith(DRESSED_PREFIXES):
            return lb
    return None


def roof_holds(world, cls, z, cx, cy, fw, fd):
    """The venue footprint stands wholly on one flat roof: a perimeter ring (inset 60) plus centre."""
    pts = [(cx, cy)]
    nxx = max(2, int(fw / 500.0))
    nyy = max(2, int(fd / 500.0))
    for i in range(nxx + 1):
        t = i / float(nxx)
        pts.append((cx - fw / 2.0 + 60.0 + (fw - 120.0) * t, cy - fd / 2.0 + 60.0))
        pts.append((cx - fw / 2.0 + 60.0 + (fw - 120.0) * t, cy + fd / 2.0 - 60.0))
    for j in range(nyy + 1):
        t = j / float(nyy)
        pts.append((cx - fw / 2.0 + 60.0, cy - fd / 2.0 + 60.0 + (fd - 120.0) * t))
        pts.append((cx + fw / 2.0 - 60.0, cy - fd / 2.0 + 60.0 + (fd - 120.0) * t))
    for (x, y) in pts:
        if not agree(world, cls, z, x, y):
            return False
    return True


PLACED_CENTRES = []


def try_place(clear, b, roof, W, D, yaw, name):
    """First-fit a venue of deck W x D at orientation yaw inside one roof rectangle:
    quiet blocked/plant/dressed checks, dense roof traces, then is_clear, build, claim.
    The venue builds into its own Batch, merged only when its plan check passes."""
    cls, z, rect, block, area_name = roof
    x0, x1, y0, y1 = rect
    fw, fd = (D, W) if int(round(yaw / 90.0)) % 2 else (W, D)
    if x1 - x0 < fw + 2.0 * INSET or y1 - y0 < fd + 2.0 * INSET:
        return False
    ok, why0 = plan_ok(layout_venue(W, D), name)   # position-independent: fail once, not per spot
    if not ok:
        log(f"  plan check failed for '{name}' ({W:.0f} x {D:.0f}): {why0}; size skipped")
        return False
    tried = 0
    reasons = {}
    cy = y0 + fd / 2.0 + INSET
    while cy <= y1 - fd / 2.0 - INSET + 1.0:
        cx = x0 + fw / 2.0 + INSET
        while cx <= x1 - fw / 2.0 - INSET + 1.0:
            tried += 1
            if any(math.hypot(cx - px, cy - py) < MIN_SEP for (px, py) in PLACED_CENTRES):
                reasons["within 80 m of an earlier venue"] = reasons.get("within 80 m of an earlier venue", 0) + 1
                cx += 200.0
                continue
            bx0, bx1 = cx - fw / 2.0, cx + fw / 2.0
            by0, by1 = cy - fd / 2.0, cy + fd / 2.0
            why = clear.blocked_by(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H, margin=50.0)
            if why is None:
                blocker = plant_blocked(clear, bx0, bx1, by0, by1, z, CHECK_H)
                if blocker is not None:
                    why = f"roof plant within 4 m ({blocker})"
            if why is None:
                dressed = dressed_near(clear, bx0, bx1, by0, by1, z)
                if dressed is not None:
                    why = f"earlier rooftop dressing within 2 m ({dressed})"
            if why is None and not roof_holds(clear.world, cls, z, cx, cy, fw, fd):
                why = "roof not flat under the footprint"
            if why is None:
                if clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H, margin=50.0,
                                  what=f"'{name}' on {block}"):
                    tmp = Batch()
                    if build_venue(tmp, cx, cy, z, yaw, W, D, name, len(PLACED_CENTRES)):
                        b.merge(tmp)
                        clear.claim(bx0, bx1, by0, by1, z + 1.0, z + CHECK_H)
                        PLACED_CENTRES.append((cx, cy))
                        log(f"place '{name}' ({W:.0f} x {D:.0f} cm, yaw {yaw:.0f}) on the {block} roof "
                            f"in {area_name} at ({cx:.0f},{cy:.0f},{z:.0f}) on {cls}")
                        bump("venues")
                        return True
                    why = "plan check failed (see above)"
                else:
                    why = "not clear (see above)"
            reasons[why] = reasons.get(why, 0) + 1
            cx += 200.0
        cy += 200.0
    detail = "; ".join(f"{k} ({v})" for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:3])
    log(f"skip '{name}' {W:.0f} x {D:.0f} yaw {yaw:.0f} on {block}: no clear spot "
        f"({tried} spots tried: {detail or 'none in range'})")
    return False


def place_all(clear, b, roofs):
    used = set()
    made = 0
    for name in NAMES:
        if made >= MAX_VENUES:
            break
        placed = False
        for ri, roof in enumerate(roofs):
            if ri in used:
                continue
            _cls, _z, rect, _block, _area = roof
            rw, rd = rect[1] - rect[0], rect[3] - rect[2]
            yaws = [0.0, 90.0] if rw >= rd else [90.0, 0.0]
            for (W, D) in SIZES:
                done = False
                for yaw in yaws:
                    if try_place(clear, b, roof, W, D, yaw, name):
                        used.add(ri)
                        made += 1
                        placed = True
                        done = True
                        break
                if done:
                    break
            if placed:
                break
        if not placed:
            log(f"skip '{name}': no qualifying resort roof left")
            SKIPPED.append(name)
    log(f"tiki lounges: {made} placed")


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    load_materials()          # a missing asset stops the run before anything is destroyed (old build stands)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (nothing else touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")

    roofs = find_roofs(clear)
    if not roofs:
        log("no flat resort hotel roof at least 15 m up in the Lagoon Resort, the Strip or the "
            "Neighborhoods (their district jobs may not be run yet): nothing built")
        return
    b = Batch()
    place_all(clear, b, roofs)
    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped names with no roof: {SKIPPED}")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception:
    log("FAILED")
    log(traceback.format_exc())
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
except Exception:  # noqa: BLE001
    pass
print("PAR_ROOFTOP_TIKI_LOUNGES DONE")
