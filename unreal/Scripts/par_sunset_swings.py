"""par_sunset_swings: Bali-style giant swings on hill edges with views over the bay (job 421).

SWARM.md job table, row 421, word for word:
"| 421 | `par_sunset_swings` | Bali-style giant swings on hill edges with views over the bay: tall frames, a deck, daybeds and a small bar | `pssx_` | `City/Paradise/SunsetSwings` |  | open |"

SWARM.md, "### Audits and more hangouts (416-423, Dec 13): add-only", word for word (the part that
governs this job): "418-423 follow the hangout rules: additions only, your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log where that
finds nothing usable. Invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, never inside another job's footprint; skip and log instead. 418 sits on sand only and never cuts
a beach built by 318-323. 419, 420 and 422 read blocks from `outskirts_plan.py` and stay off asphalt.
421 keeps clear of the lookouts (373), cliff bars (383), hot springs (395) and olive terraces (413). 423
goes in the big parks, clear of the trails (370), the dome (380), the canopy walks (381) and the tea
gardens (410). Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another
AI family)."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia. Tons of places to
hang out like clubs, bars, pubs, lounges rooftop views (like Athens!)..."

What it builds (label prefix pssx_, folder City/Paradise/SunsetSwings; engine shapes, existing
materials and existing real kit meshes, no new assets): up to 3 sunset swing nests, each a stone-and-
teak deck on a hill edge facing the water with two Bali-style giant swings, a small pergola bar, two
curtained daybeds, a fire pit with loungers, a lounge sofa pair, planters and palms, festoon lights,
a brass telescope at the view rail and a lit invented-name sign. Every nest faces the water below, so
the swings launch out over the drop.

Photoreal pass (job 536, pass_par_sunset_swings, mac pi Quinn, Qwen4-35B-A3B-oQ4e-mtp): same prefix,
folder and placements, raised to the photoreal bar --
  * the two big corner planters now hold real palms (SM_ext_palm scaled from its loaded bounds to
    ~4.2 m above the soil): the brief always promised palms and Frame.palm existed, but no builder
    ever called it; the four small planters keep shrubs.
  * pots are the real lathe-turned SM_Lifex_RoundPlanter (foot z0, top z50, r61 at scale 1, scaled
    to the rim) when it loads; the built stone cylinder is the fallback.
  * shrubs are the real SM_ext_shrub (pivot at the soil) under SM_Lifex_LeafA/B crossed leaf cards
    (the A/B choice and the turn come from the spot, not an rng) over a leaf core; the leaf
    ellipsoid is the fallback.
  * the back-bar bottles are the real CEO bottle meshes (wine, gin, champagne) standing on the
    shelves (pivot at the base), scaled from their loaded bounds to clear the shelf above; the lit
    glass cylinders are the fallback.
  * the view-edge balustrade glass is M_SF_Glass (the loaded-but-unused 'glass' key, with the old
    M_Roof_Glass as its fallback); the festoon bulbs are small spheres, never cubes.
  * the fire-pit coals mound 8 cm above the steel collar (they used to end below its rim and read
    as a sealed pit).
  * the dead glass_rail() builder and the unused 'granite' and 'sign' material keys are removed.
No placement moved, nothing hidden, no other file touched.

Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut (heading HC 40 deg),
  at angular offsets 50 and 56 deg off the centreline -- outside the channel_mansions band (14/18/22),
  the cliff bars (16/20/24), the hilltop lookouts (27/33), the olive terraces (38/44) and the hot
  springs (39/45) -- at radii 44000..64000 cm, tried first.
- Bay far-coast hills: radial spokes every 20 deg from -20 to 180 deg (outside 32 deg of the channel
  heading, the shipping lane) at radii 66000 and 74000 cm, tried next up to 3 nests in total. Built
  centres keep 12 km apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four deck corners
  (rw_keepout.py), outside the port search box (district_plan.PORT_SEARCH, 3 km margin), dry traced
  ground at every deck sample, ground spread at most 600 cm, the front deck at least 250 cm over the
  water, a real view drop (ground 15 m past the front rail at least 200 cm below the front deck at two
  of three sample lines, so the swings launch over open air), and a real clear footprint
  (city_clear.Clearance, which is also what keeps a built lookout, cliff bar, hot spring or olive
  terrace site untouched). Anything failing a test is skipped and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance is made with
  allow_water=True (the par_hilltop_lookouts / par_cliff_bars precedent: the shore hills are dry land
  inside that rectangle). The dry-ground and view-drop sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pssx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. Materials are all loaded and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards. Repeated parts are instanced (one ISM actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only (`clear.ground`), never a
  guessed height. No people, no real brands, invented names only, no browns on furniture. Point lights
  cast no shadows.

Run in the live editor (PC session only):
    py "Scripts/par_sunset_swings.py"
Log: par_sunset_swings.txt next to this script.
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

P = "pssx_"
FOLDER = "City/Paradise/SunsetSwings"

WATER_Z = -3750.0
HC = 40.0                       # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (50.0, 56.0)     # deg off the centreline, each side: outside 373/383/395/413 bands
CHANNEL_RADII = (44000.0, 49000.0, 54000.0, 59000.0, 64000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-20, 181, 20) if abs(h - HC) > 32.0)
BAY_RADII = (66000.0, 74000.0)
PORT_PAD = 3000.0                # margin round district_plan.PORT_SEARCH
MAXB = 3                        # at most three swing nests; the brief is plural nests, not a hillside of them
MIN_SEP = 12000.0               # built centres keep 12 km apart

TLX = 850.0                     # deck half-depth (lx, +lx faces the water)
TLY = 650.0                     # deck half-width (ly)
MAX_RANGE = 600.0               # max traced-ground spread under a deck the plinth can step into
FOUND_BELOW = 100.0             # foundation walls start this far under the lowest traced ground

BEAM_LX = 450.0                 # swing crossbeam line (forward of centre, near the view edge)
BEAM_H = 920.0                  # beam height over the deck
FRAME_LY = 350.0                # A-frames stand at ly +-FRAME_LY
SWING_LY = 170.0                # the two swings hang at ly +-SWING_LY

NAMES = ["SENJA SKY", "ANGIN VIEW", "BAYU NEST", "LANGIT SWING", "SORE HILL"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch.
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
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
    "teak": ["/Game/City/StreetLife/M_Lifex_Teak"],
    "rattan": ["/Game/City/StreetLife/M_Lifex_Rattan"],
    "deckwood": ["/Game/City/RealBuildings/M_RBT_Deck"],
    "wood": ["/Game/City/RealBuildings/M_RB_Wood"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Existing real kit meshes the photoreal pass swaps in (all checked under unreal/Content on this
# branch). A missing mesh is logged once at load and its builder falls back to the built piece.
MESH_PATHS = {
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",          # strap-leaf shrub, ~1 m, pivot at the soil
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",      # crossed leaf cards, ~100 cm across at scale 1
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
    "planter": "/Game/City/StreetLife/SM_Lifex_RoundPlanter",  # lathe pot: foot z0, top z50, r61 at scale 1
    "bottle_wine": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_wine",
    "bottle_gin": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_gin",
    "bottle_champagne": "/Game/FurnitureHQ/kt_furn_ceo/kt_furn_ceo_bottle_champagne",
}
REAL = {}           # mesh key -> loaded StaticMesh (only the ones that exist)
MESH_H = {}         # mesh key -> height in cm at scale 1, read from bounds at load
PALM_H = [950.0]    # SM_ext_palm height at scale 1 (read from its bounds when it loads)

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


def load_real_meshes():
    """The existing real kit meshes the photoreal pass swaps in, loaded before anything is destroyed
    (like the materials). Bounds heights are read here so the palm and the bottles scale to real
    sizes; a missing mesh is logged once and its builder falls back to the built piece."""
    for key, path in MESH_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: real mesh {key} missing ({path}): the built piece is used instead")
            continue
        REAL[key] = sm
        try:
            bb = sm.get_bounding_box()
            MESH_H[key] = max(bb.max.z - bb.min.z, 1.0)
        except Exception as e:  # noqa: BLE001
            log(f"  note: bounds of {key} not read ({e}); scale left conservative")
    try:
        bb = unreal.load_asset(PALM).get_bounding_box()
        PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
    except Exception as e:  # noqa: BLE001
        log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"real meshes: {len(REAL)} of {len(MESH_PATHS)} loaded; palm {PALM_H[0]:.0f} cm at scale 1")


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
    comp.add_instances(transforms, False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "warm")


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

    def mesh(self, label, mesh, x, y, z, yaw=0.0, s=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size and pivot, scale factors about that pivot);
        the mesh keeps its own material slots."""
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        if min(s, sy, sz) < 0.01:
            return
        self._put(label, mesh, None, xform(x, y, z, yaw, 0.0, 0.0, s, sy, sz))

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
    """A local frame: lx forward (toward the water view), ly left, z absolute. Parts take z0..z1."""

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

    def mesh(self, label, mesh, lx, ly, z, yaw=0.0, s=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, x, y, z, self.yaw + yaw, s=s, sy=sy, sz=sz)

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
    """(x, y, yaw, desc) for every swing-nest site: channel slopes first (radii out), then bay spokes.
    yaw faces the water (the city centre for channel sites, the bay for bay sites)."""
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


def view_drop_ok(clear, ox, oy, yaw, deck):
    """True when the ground 15 m past the front rail drops at least 200 cm under the front deck on
    at least two of three sample lines, so the swings launch over open air."""
    good = 0
    for ly in (-SWING_LY, 0.0, SWING_LY):
        x, y = rel(ox, oy, yaw, TLX + 1500.0, ly)
        z = clear.ground(x, y)
        if z is not None and deck - z >= 200.0:
            good += 1
    return good >= 2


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
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 100.0, 4.0, abs(ly1 - ly0))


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


def lounger(f, tag, lx, ly, ztop, yaw=0.0):
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_bed", "cream", 0.0, 0.0, ztop, ztop + 32.0, 185.0, 70.0)
    g.box(f"{tag}_rest", "cream", -72.0, 0.0, ztop + 32.0, ztop + 68.0, 60.0, 70.0, pitch=-28.0)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop, ztop + 12.0, 175.0, 60.0)


def _planter_pot(f, tag, lx, ly, ztop, r):
    """The pot of a planter: the real lathe-turned SM_Lifex_RoundPlanter (foot z0, top z50, r61 at
    scale 1, scaled to the rim radius) when it loads, else the built stone cylinder. Returns the soil
    top z: 2 cm below the real rim, 1 cm proud of the built pot as before."""
    if "planter" in REAL:
        s = r / 61.0
        f.mesh(f"{tag}_pot", MESH_PATHS["planter"], lx, ly, ztop,
               yaw=(lx * 7.0 + ly * 3.0) % 360.0, s=s)
        bump("planters real")
        return ztop + 50.0 * s - 2.0
    f.cyl(f"{tag}_pot", "planter", lx, ly, ztop, ztop + 55.0, r)
    bump("planters built")
    return ztop + 56.0


def leaf_clump(f, tag, lx, ly, zc, rx, ry, rz):
    """A leafy mass about 2*rx wide at (lx, ly, zc): a leaf core with the SM_Lifex_LeafA/B crossed
    leaf cards over it when they load (the A/B choice and the turn come from the spot, not an rng,
    so re-runs place the same cards); the core alone is the fallback."""
    f.ell(f"{tag}_core", "leaf", lx, ly, zc, rx * 0.8, ry * 0.8, rz * 0.8)
    key = "leaf_a" if int(abs(lx * 3.0 + ly * 7.0)) % 2 else "leaf_b"
    other = "leaf_b" if key == "leaf_a" else "leaf_a"
    if key not in REAL and other in REAL:
        key = other
    if key in REAL:
        f.mesh(f"{tag}_cards", MESH_PATHS[key], lx, ly, zc,
               yaw=(lx * 5.0 + ly * 11.0) % 360.0,
               s=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0)
        bump("leaf cards real")
    else:
        bump("leaf cards fallback")


def planter_shrub(f, tag, lx, ly, ztop):
    """A shrub in a stone planter: the real pot when it loads, soil just below the rim, the real
    SM_ext_shrub on the soil (pivot at its base) under a leaf-card crown."""
    soil = _planter_pot(f, tag, lx, ly, ztop, 45.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, soil - 6.0, soil, 37.0)
    if "shrub" in REAL:
        f.mesh(f"{tag}_shrub", MESH_PATHS["shrub"], lx, ly, soil - 2.0,
               yaw=(lx * 7.0 + ly * 3.0) % 360.0, s=0.9)
        bump("shrubs real")
    else:
        f.ell(f"{tag}_bush", "leaf", lx, ly, soil + 32.0, 38.0, 38.0, 30.0)
        f.ell(f"{tag}_bush2", "leafb", lx + 14.0, ly - 9.0, soil + 16.0, 22.0, 22.0, 17.0)
        bump("shrubs built")
    leaf_clump(f, tag, lx, ly, soil + 62.0, 30.0, 30.0, 26.0)


def planter_palm(f, tag, lx, ly, ztop):
    """A tall palm in the big corner planter: the real pot, soil, and SM_ext_palm (pivot at its
    base) scaled from its loaded bounds to about 4.2 m of palm above the soil."""
    soil = _planter_pot(f, tag, lx, ly, ztop, 85.0)
    f.cyl(f"{tag}_soil", "soil", lx, ly, soil - 6.0, soil, 77.0)
    # the trunk base sinks 2 cm into the soil: no coplanar faces where trunk meets soil
    f.palm(f"{tag}_palm", lx, ly, soil - 2.0, s=420.0 / PALM_H[0])


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 125.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


def festoon(f, tag, corners, ztop):
    """Dark poles at corners with sagging lit wires between consecutive pairs (an open run)."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop, ztop + 300.0, 4.5)
        f.box(f"{tag}_cap", "bulb", lx, ly, ztop + 300.0, ztop + 308.0, 10.0, 10.0)
    for k in range(len(corners) - 1):
        p0, p1 = corners[k], corners[k + 1]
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
                # the bulb top meets the wire (no floating bulb), the glass hangs 10.5 cm below it
                f.ell(f"{tag}_bulb", "bulb", p[0], p[1], p[2] - 6.0, 3.5, 3.5, 4.5)
            prev = p


def build_shell(b, f, tag, zlo, f0):
    """The stone terrace: foundation ring walls down past the lowest ground, slab, paver deck, parapets
    on the back and sides, glass rails on the view edge with a launch gap for the swings. Returns deck."""
    w, d = TLX * 2.0, TLY * 2.0
    f.box(f"{tag}_found_f", "stone", TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_b", "stone", -TLX, 0.0, zlo, f0, 120.0, d + 240.0)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY, zlo, f0, w + 240.0, 120.0)
    f.box(f"{tag}_found_x1", "stone", 0.0, 0.0, zlo, f0, 100.0, d)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    deck = f0 + 7.0
    # teak deck boards over the slab, inset inside the border strips so every top butts edge to
    # edge at deck level: 90 cm module with 2 cm joints, sunk into the slab so no faces are coplanar
    bw = 26.0
    bx0, bx1, by0, by1 = -TLX + bw, TLX - bw, -TLY + bw, TLY - bw
    nx = max(1, int(round((bx1 - bx0) / 90.0)))
    ny = max(1, int(round((by1 - by0) / 90.0)))
    for i in range(nx):
        for j in range(ny):
            f.boxc(f"{tag}_board", "deckwood", bx0 + (i + 0.5) * (bx1 - bx0) / nx,
                   by0 + (j + 0.5) * (by1 - by0) / ny,
                   f0 + 4.5, (bx1 - bx0) / nx - 2.0, (by1 - by0) / ny - 2.0, 5.0)
    # dark border strips butted edge to edge round the field
    f.box(f"{tag}_bord_n", "darkstone", 0.0, TLY - bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "darkstone", 0.0, -TLY + bw / 2.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_e", "darkstone", TLX - bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "darkstone", -TLX + bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    # parapets on the two side edges; the back edge gets two runs leaving a gate gap at ly +-310;
    # the back runs start past the side walls' inner faces so no two tops are coplanar over one spot
    parapet(f, f"{tag}_side_n", -TLX + 12.0, TLX - 12.0, TLY - 12.0, deck)
    parapet(f, f"{tag}_side_s", -TLX + 12.0, TLX - 12.0, -TLY + 12.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 12.0, 310.0, TLY - 24.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 12.0, -TLY + 24.0, -310.0, deck)
    # glass rails on the two side edges of the view half, stopping short of the side walls
    glass_rail_y(f, f"{tag}_view_n", TLX - 12.0, 300.0, TLY - 40.0, deck)
    glass_rail_y(f, f"{tag}_view_s", TLX - 12.0, -TLY + 40.0, -300.0, deck)
    # the launch gap between the swings stays open; a low teak lip marks the deck edge there
    f.box(f"{tag}_lip", "teak", TLX - 12.0, 0.0, deck, deck + 12.0, 24.0, 600.0)
    return deck


def build_swings(b, f, tag, deck):
    """Two Bali giant swings: teak A-frames splayed fore-aft, a crossbeam, rope swings with teak seats."""
    beam_z = deck + BEAM_H
    for s in (-1.0, 1.0):
        ly = s * FRAME_LY
        # A-frame legs: bases 110 cm fore and aft of the beam line, meeting at the beam point.
        # Positive pitch raises local +x (fix2_arts_life precedent), so the front leg (base toward
        # +x) takes negative pitch and the back leg takes positive pitch.
        leg_len = math.hypot(BEAM_H, 110.0)
        lean = math.degrees(math.atan2(110.0, BEAM_H))
        f.rod(f"{tag}_leg_f", "teak", BEAM_LX + 55.0, ly, deck + BEAM_H / 2.0, leg_len + 10.0, 16.0,
              pitch=-lean)
        f.rod(f"{tag}_leg_b", "teak", BEAM_LX - 55.0, ly, deck + BEAM_H / 2.0, leg_len + 10.0, 16.0,
              pitch=lean)
        # stone footings under each leg base, sunk into the deck boards
        f.cyl(f"{tag}_foot_f", "stone", BEAM_LX + 110.0, ly, deck, deck + 40.0, 30.0)
        f.cyl(f"{tag}_foot_b", "stone", BEAM_LX - 110.0, ly, deck, deck + 40.0, 30.0)
        # a crossbar between the leg pair halfway up, running along local x
        f.rod(f"{tag}_tie", "teak", BEAM_LX, ly, deck + BEAM_H / 2.0, 260.0, 8.0, pitch=90.0)
        # carved collar rings where the legs meet the beam
        f.cyl(f"{tag}_collar", "darkmetal", BEAM_LX, ly, beam_z - 30.0, beam_z + 30.0, 20.0)
    # the crossbeam runs along local y across both frames, with overhang past each frame
    f.rod(f"{tag}_beam", "teak", BEAM_LX, 0.0, beam_z - 5.0, FRAME_LY * 2.0 + 100.0, 14.0, roll=90.0)
    for s in (-1.0, 1.0):
        sy = s * SWING_LY
        for r in (-24.0, 24.0):
            # rope wrap bands round the beam at each hang point
            f.cyl(f"{tag}_wrap", "rattan", BEAM_LX, sy + r, beam_z - 35.0, beam_z + 25.0, 17.0)
            # the rope: cream, from the beam underside to the seat
            f.cyl(f"{tag}_rope", "cream", BEAM_LX, sy + r, deck + 70.0, beam_z - 19.0, 3.5)
            # a knot ball where the rope meets the seat
            f.ell(f"{tag}_knot", "darkmetal", BEAM_LX, sy + r, deck + 78.0, 6.0, 6.0, 6.0)
        # teak plank seat with a navy cushion, hanging 70 cm over the deck
        f.box(f"{tag}_seat", "teak", BEAM_LX, sy, deck + 62.0, deck + 70.0, 64.0, 52.0)
        f.box(f"{tag}_cush", "navy", BEAM_LX, sy, deck + 70.0, deck + 80.0, 56.0, 44.0)


def build_bar(b, f, tag, deck):
    """A small pergola bar at the back of the deck: counter, rattan stools, lit back bar."""
    cx, cy = -480.0, -330.0
    pergola(f, tag + "_bar", cx, cy, 560.0, 480.0, deck)
    f.box(f"{tag}_counter", "wood", cx + 120.0, cy, deck, deck + 104.0, 70.0, 300.0)
    f.box(f"{tag}_ctop", "stonelight", cx + 120.0, cy, deck + 104.0, deck + 112.0, 84.0, 316.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 159.0, cy, deck + 20.0, deck + 26.0, 4.0, 260.0)
    # three rattan stools in a row along the counter, on its serving side
    for j in (-100.0, 0.0, 100.0):
        f.cyl(f"{tag}_stool_seat", "rattan", cx + 220.0, cy + j, deck + 72.0, deck + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 220.0, cy + j, deck + 8.0, deck + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 220.0, cy + j, deck, deck + 8.0, 20.0)
    # back bar: two posts, a dark back panel, two lit shelves with bottles, a glow strip on top
    f.box(f"{tag}_bb_post_l", "blackmetal", cx - 160.0, cy + 140.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_post_r", "blackmetal", cx - 160.0, cy - 140.0, deck, deck + 230.0, 12.0, 12.0)
    f.box(f"{tag}_bb_back", "darkstone", cx - 166.0, cy, deck, deck + 230.0, 8.0, 304.0)
    bottle_keys = ("bottle_wine", "bottle_gin", "bottle_champagne")
    for z in (deck + 70.0, deck + 120.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 148.0, cy, z, z + 5.0, 40.0, 260.0)
        for j in range(5):
            ly = cy - 100.0 + j * 50.0
            bk = bottle_keys[j % 3]
            if bk in REAL:
                # a real CEO bottle standing on the shelf (pivot at its base), scaled from its
                # loaded bounds to clear the shelf above (the tiers are 50 cm apart)
                s = min(1.0, 40.0 / MESH_H[bk]) if bk in MESH_H else 0.9
                f.mesh(f"{tag}_bottle", MESH_PATHS[bk], cx - 148.0, ly, z + 5.0,
                       yaw=float((j * 67) % 360), s=s)
                bump("bar bottles real")
            else:
                mk = ("bulb", "warm", "glass")[j % 3]
                f.cyl(f"{tag}_bottle", mk, cx - 148.0, ly, z + 5.0, z + 32.0, 5.0)
                bump("bar bottles built")
    f.box(f"{tag}_bb_glow", "glow", cx - 146.0, cy, deck + 218.0, deck + 224.0, 6.0, 260.0)


def build_lounge(b, f, tag, deck):
    """A lounge pergola with two facing sofas and a coffee table."""
    cx, cy = -480.0, 330.0
    pergola(f, tag + "_lounge", cx, cy, 560.0, 480.0, deck)
    sofa(f, tag + "_sofa_a", cx, cy + 150.0, deck, yaw=-90.0)
    sofa(f, tag + "_sofa_b", cx, cy - 150.0, deck, yaw=90.0)
    f.box(f"{tag}_ctab_top", "stonelight", cx, cy, deck + 38.0, deck + 44.0, 110.0, 60.0)
    for sx in (-45.0, 45.0):
        for sy in (-22.0, 22.0):
            f.box(f"{tag}_ctab_leg", "blackmetal", cx + sx, cy + sy, deck, deck + 38.0, 5.0, 5.0)


def build_daybeds(b, f, tag, deck):
    """Two curtained daybeds on the view side, clear of the swing corridor, plus a side table."""
    for k, (lx, ly) in enumerate(((550.0, 450.0), (100.0, 450.0))):
        dt = f"{tag}_db{k}"
        f.box(f"{tag}_plat", "teak", lx, ly, deck, deck + 30.0, 220.0, 160.0)
        f.box(f"{dt}_matt", "cream", lx, ly, deck + 30.0, deck + 48.0, 200.0, 140.0)
        f.box(f"{dt}_pil_a", "navy", lx - 70.0, ly, deck + 48.0, deck + 68.0, 40.0, 60.0, yaw=12.0)
        f.box(f"{dt}_pil_b", "navy", lx + 70.0, ly, deck + 48.0, deck + 68.0, 40.0, 60.0, yaw=-12.0)
        # four canopy posts and a flat canopy top
        for sx in (-100.0, 100.0):
            for sy in (-70.0, 70.0):
                f.box(f"{dt}_post", "teak", lx + sx, ly + sy, deck + 30.0, deck + 250.0, 10.0, 10.0)
        f.box(f"{dt}_canopy", "cream", lx, ly, deck + 250.0, deck + 262.0, 230.0, 170.0)
        # curtains drawn to the back two posts, hanging clear of the mattress
        f.box(f"{dt}_curt_l", "cream", lx - 100.0, ly, deck + 120.0, deck + 250.0, 8.0, 150.0)
        f.box(f"{dt}_curt_r", "cream", lx + 100.0, ly, deck + 120.0, deck + 250.0, 8.0, 150.0)
    # a rattan side table between the daybeds
    f.cyl(f"{tag}_stab_top", "rattan", 325.0, 450.0, deck + 52.0, deck + 58.0, 32.0)
    f.cyl(f"{tag}_stab_post", "teak", 325.0, 450.0, deck, deck + 52.0, 5.0)
    f.cyl(f"{tag}_candle", "bulb", 325.0, 450.0, deck + 58.0, deck + 70.0, 6.0)


def build_fire_corner(b, f, tag, deck):
    """A fire pit with two loungers facing the embers, on the view side clear of the swings."""
    cx, cy = 550.0, -480.0
    f.cyl(f"{tag}_fire", "stone", cx, cy, deck, deck + 48.0, 66.0)
    f.cyl(f"{tag}_rim", "steel", cx, cy, deck + 48.0, deck + 58.0, 68.0)
    # coals mounded 8 cm above the collar: they used to end below the rim top and read as a sealed pit
    f.cyl(f"{tag}_embers", "bulb", cx, cy, deck + 50.0, deck + 66.0, 53.0)
    lounger(f, tag + "_lg_w", 350.0, -480.0, deck)
    lounger(f, tag + "_lg_e", 750.0, -480.0, deck, yaw=180.0)


def build_dressing(b, f, tag, deck, name):
    """Festoon lights over the back half (clear of the swing ropes), palms, planters, gate piers,
    the telescope at the view rail, the lit name sign and warm night lights."""
    festoon(f, tag, [(-820.0, -610.0), (-820.0, 610.0), (-120.0, 610.0), (-120.0, -610.0)], deck)
    # tall palms in the big corner planters, clear of the pergola posts and the festoon poles
    planter_palm(f, tag + "_palm_n", -730.0, 420.0, deck)
    planter_palm(f, tag + "_palm_s", -730.0, -420.0, deck)
    planter_shrub(f, tag + "_g1", -200.0, 585.0, deck)
    planter_shrub(f, tag + "_g2", -200.0, -585.0, deck)
    planter_shrub(f, tag + "_g3", 330.0, 575.0, deck)
    planter_shrub(f, tag + "_g4", 680.0, -565.0, deck)
    # gate piers at the back edge where the hill path ties in (based into the foundation/border
    # below deck level so nothing floats past the deck edge)
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -TLX + 12.0, s * 250.0, deck - 7.0, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", -TLX + 12.0, s * 250.0, deck + 210.0, deck + 220.0, 64.0, 64.0)
    # the telescope near the view rail, clear of the daybeds
    telescope(f, tag, 700.0, 600.0, deck)
    # sign: a stone blade wall flanking the gate path with the lit name facing the deck and the view
    f.box(f"{tag}_signwall", "stone", -700.0, 100.0, deck, deck + 250.0, 16.0, 420.0)
    f.text(f"{tag}_sign", name, -688.0, 100.0, deck + 150.0, 40.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", -480.0, -330.0, deck + 320.0, 1800.0, 2600.0)
    f.light(f"{tag}_lounge_light", -480.0, 330.0, deck + 320.0, 1500.0, 2400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    load_real_meshes()
    # The whole coast reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_cliff_bars precedent). Nest sites still need dry traced ground at
    # every sample; any water under a deck skips the site.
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
            log(f"skip site {desc}: within {MIN_SEP / 1000.0:.0f} km of a built nest")
            continue  # built nests keep 12 km apart
        tag = f"t{built:02d}_"
        name = NAMES[built % len(NAMES)]
        f = Frame(b, x, y, yaw)
        # River Walk keep-out at the centre and all four deck corners
        corners = [rel(x, y, yaw, lx, ly)
                   for (lx, ly) in ((TLX, TLY), (TLX, -TLY), (-TLX, TLY), (-TLX, -TLY))]
        if RWK.rw_keepout(x, y) or any(RWK.rw_keepout(cx, cy) for (cx, cy) in corners):
            log(f"skip site {desc} ({name}): inside the River Walk keep-out")
            continue
        # outside the port search box, 3 km margin
        if x0p - PORT_PAD <= x <= x1p + PORT_PAD and y0p - PORT_PAD <= y <= y1p + PORT_PAD:
            log(f"skip site {desc} ({name}): inside the port search box")
            continue
        # sample the deck footprint: corners, edge midpoints and centre
        zs, misses = sample_grid(clear, x, y, yaw, -TLX, TLX, -TLY, TLY)
        if misses:
            log(f"skip site {desc} ({name}): {misses}/25 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmax - zmin > MAX_RANGE:
            log(f"skip site {desc} ({name}): too steep "
                f"(range {zmax - zmin:.0f} cm over the deck)")
            continue
        f0 = zmax + 20.0
        deck = f0 + 7.0
        if deck < WATER_Z + 250.0:
            log(f"skip site {desc} ({name}): front deck less than 250 cm over the water")
            continue
        if not view_drop_ok(clear, x, y, yaw, deck):
            log(f"skip site {desc} ({name}): no view drop past the front rail")
            continue
        zlo = zmin - FOUND_BELOW
        ztop = deck + BEAM_H + 480.0
        xs = [cx for (cx, _cy) in corners]
        ys = [cy for (_cx, cy) in corners]
        x0, x1 = min(xs) - 400.0, max(xs) + 400.0
        y0, y1 = min(ys) - 400.0, max(ys) + 400.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} nest"):
            continue
        build_shell(b, f, tag, zlo, f0)
        build_swings(b, f, tag, deck)
        build_bar(b, f, tag, deck)
        build_lounge(b, f, tag, deck)
        build_daybeds(b, f, tag, deck)
        build_fire_corner(b, f, tag, deck)
        build_dressing(b, f, tag, deck, name)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        done_xy.append((x, y))
        built += 1
        bump("nests")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"({desc}, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} nests, {COUNT}")
    if not built:
        log("WARNING: no swing nest found a clear hill site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_SUNSET_SWINGS DONE")
