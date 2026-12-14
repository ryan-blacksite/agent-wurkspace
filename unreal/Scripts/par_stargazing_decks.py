"""par_stargazing_decks: stargazing decks on the high hills (job 566).

SWARM.md job table, row 566, word for word:
"| 566 | `par_stargazing_decks` | Stargazing decks on the high hills: a wide timber deck, reclining loungers, telescopes on stands, low path lights, a small bar | `psgx_` | `City/Paradise/StargazingDecks` |  | open |"

SWARM.md, "### Utopia nights out (550-569, Dec 13): add-only", word for word (the part
that governs this job): "Still Ryan's utopia rule, in new places only. Additions only,
your own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, never inside
another job's footprint, and keep clear of every earlier paradise and hangout job's
pieces (read their prefixes at run time). 551, 562 and 569 sit on sand only and never
cut a beach from 318-323. 553 joins the apartment pool decks and never moves them. 554
stays on the canal banks and promenades. 555 keeps the boulevard's road and kerbs;
pieces go on pavements and the median only. Every RULES.md pass holds (bug pass,
cleanup pass, photoreal bar, cross-check by another AI family). No final pass."

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix psgx_, folder City/Paradise/StargazingDecks; engine shapes,
real project kit meshes and existing materials only, no new assets): up to 3 stargazing
decks on high hill slopes, each a wide deck on a stone plinth with a glass view rail, five
reclining loungers angled at the sky, three brass telescopes on tripods aimed upward, a
small bar with a canopy, stools and a lit back bar, low bollard path lights round the
deck and the entry gate, festoon lights over the back half, shrub planters, gate
piers, a lit invented-name sign, and two warm night lights. Every deck faces the water
below and the city beyond, so the sky above the view is fully open (no pergola over
the loungers, no palms on the deck).
Photoreal pass (job 609, pass_par_stargazing_decks): same prefix, folder and placements.
What changed:
- Real kit meshes where the project has one: the loungers are SM_Pskx_LoungeFrame /
  SM_Pskx_LoungeFabric, the bar stools SM_Pskx_StoolMetal / StoolSeat / StoolBack, the
  counter SM_Pskx_BarBody / BarFins / BarTop, the back bar SM_Pskx_BackFrame / BackShelf /
  BackStrip, the corner planters SM_Pskx_PlanterStone / PlanterCope / PlanterSoil with real
  SM_ext_shrub plants, the bottles SM_Pskx_Bottle and the festoon bulbs SM_Hbcx_Bulb. Each
  kit mesh gets its kit material (no empty slots).
- Bugs: the telescope tube was pitched 52 deg, which is a 38 deg elevation, while its bell,
  eyepiece and finder were placed on a 52 deg slope, so they floated off the tube; the tube is
  now pitched 38 deg (52 deg elevation) and every part sits on its axis. The two view-corner
  planters overlapped the outer telescopes and the path bollards, and the festoon poles
  overlapped the back planters: the planters, poles and bollards are re-spaced so nothing
  overlaps. The bar stools stood 44 cm off the counter and floated over its edge; they now
  tuck under the top's overhang. The back parapet caps ran into the side caps at both corners
  (coplanar tops); the back runs stop short of them. The gate bollards and gate piers started
  7 cm inside the deck; they now stand on it.
- Look: the brown M_RBT_Deck boards are now dark grey composite deck boards with a pale
  stone border (no browns); the glass view rail is real glass panels between steel posts,
  with a stainless top rail and a warm LED cove under it, instead of one glass sheet running
  through its posts; the bar has glassware, pendant lights, a menu card and a lit back-bar;
  the telescopes are tripods with a dew shield, objective glass, focuser, finder and a lit
  chart; the sign gets a brass frame and a lit glass panel behind its lettering; the
  festoon carries real bulbs on catenary wires.

Where (found at run time, nothing guessed in advance):
- Ship-channel slopes: both sides of the north-east sea channel city_ocean.py cut
  (heading HC 40 deg), at angular offsets 62 and 68 deg off the centreline -- outside
  the mansion band (14/18/22), the beach coves (15-22), the cliff bars (16/20/24),
  the hilltop lookouts (27/33), the olive terraces (38/44), the hot springs (39/45)
  and the sunset swings (50/56) -- at radii 48000..66000 cm, tried first.
- Bay far-coast hills: radial spokes every 20 deg starting at -10 deg (outside 32 deg
  of the channel heading, the shipping lane) at radii 68000 and 76000 cm, tried next,
  up to 3 decks in total. Built centres keep 12 km apart.
- Every candidate must pass, in order: River Walk keep-out at centre and all four
  deck corners (rw_keepout.py), outside the port search box (district_plan.PORT_SEARCH,
  3 km margin), dry traced ground at every deck sample, ground spread at most 600 cm,
  the deck at least 400 cm over the water (high-hill guard), a real outlook (ground
  15 m past the front rail at least 150 cm below the deck at two of three sample
  lines, so the deck looks out over open air, not into a hill), and a real clear
  footprint (city_clear.Clearance, which is also what keeps every earlier paradise
  and hangout job's pieces untouched: the scan covers all actors whatever their
  prefix, and anything in the way fails the check). Anything failing a test is skipped
  and logged.
- The whole reach lies inside city_clear's bay-water plan rectangle, so the Clearance
  is made with allow_water=True (the par_hilltop_lookouts / par_sunset_swings
  precedent: the shore hills are dry land inside that rectangle). The dry-ground and
  outlook sampling above is the real water guard.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with
  psgx_, and nothing else. It never moves, hides, re-materials or deletes anything
  it did not make. Its "Removes" is nothing; it hides nothing.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is
  placed for that site and claimed afterwards. Repeated parts are instanced (one ISM
  actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only
  (`clear.ground`), never a guessed height. No people, no real brands, invented names
  only, no browns on furniture. Point lights cast no shadows (at most 150 lights per
  job; this script places 2 per deck).

Run in the live editor (PC session only):
    py "Scripts/par_stargazing_decks.py"
Log: par_stargazing_decks.txt next to this script.
Model: SubQ Savant 1.4 Free (photoreal pass 609; base script by Muse Spark)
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

P = "psgx_"
FOLDER = "City/Paradise/StargazingDecks"

WATER_Z = -3750.0
HC = 40.0                       # ship-channel heading, degrees (city_ocean.py)
CHANNEL_OFFS = (62.0, 68.0)     # deg off the centreline, each side: outside 373/383/395/413/421 bands
CHANNEL_RADII = (48000.0, 54000.0, 60000.0, 66000.0)
BAY_HEADINGS = tuple(float(h) for h in range(-10, 171, 20) if abs(h - HC) > 32.0)
BAY_RADII = (68000.0, 76000.0)
PORT_PAD = 3000.0                # margin round district_plan.PORT_SEARCH
MAXB = 3                        # at most three stargazing decks; the brief is plural decks, not a hillside of them
MIN_SEP = 12000.0               # built centres keep 12 km apart

TLX = 900.0                     # deck half-depth (lx, +lx faces the water view)
TLY = 700.0                     # deck half-width (ly)
MAX_RANGE = 600.0               # max traced-ground spread under a deck the plinth can step into
FOUND_BELOW = 100.0            # foundation walls start this far under the lowest traced ground
MIN_OVER_WATER = 400.0          # high-hill guard: the deck must stand this far over the water
DROP_PAST_RAIL = 150.0          # outlook guard: ground 15 m past the front rail this far under the deck

NAMES = ["LYRA DECK", "VEGA VIEW", "ORION REST", "NOVA HILL", "ASTRA SKY"]

# Existing materials only, first choice first. A key with no loadable path stops the run before anything
# is destroyed (RULES checklist item 8). All paths below were checked under unreal/Content on this branch.
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "sign": ["/Game/City/RealBuildings/M_RBT_PavilionGlow"],
    "deck": ["/Game/City/Paradise/SkyPools/M_Pskx_DeckDark", "/Game/City/Plazas/M_PLZ_DarkMetal"],
    "deckstone": ["/Game/City/Paradise/SkyPools/M_Pskx_DeckStone", "/Game/City/Plazas/M_PLZ_Stone"],
    "rainglass": ["/Game/City/Paradise/SkyPools/M_Pskx_Glass", "/Game/City/Storefronts/M_SF_Glass"],
    "led": ["/Game/City/Paradise/SkyPools/M_Pskx_GlowWarm", "/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "bottleblue": ["/Game/City/Paradise/SkyPools/M_Pskx_BottleBlue"],
    "bottlegreen": ["/Game/City/Paradise/SkyPools/M_Pskx_BottleGreen"],
    "bottleclear": ["/Game/City/Paradise/SkyPools/M_Pskx_BottleClear"],
    "steelkit": ["/Game/City/Paradise/SkyPools/M_Pskx_Steel"],
    "fabrickit": ["/Game/City/Paradise/SkyPools/M_Pskx_Fabric"],
    "darkkit": ["/Game/City/Paradise/SkyPools/M_Pskx_DarkMetal"],
    "stonekit": ["/Game/City/Paradise/SkyPools/M_Pskx_WhiteStone"],
    "planterkit": ["/Game/City/Paradise/SkyPools/M_Pskx_PlanterStone"],
    "soilkit": ["/Game/City/Paradise/SkyPools/M_Pskx_Soil"],
    "glowkit": ["/Game/City/Paradise/SkyPools/M_Pskx_GlowWarm"],
}

# Real project kit meshes (existing assets only). Each mesh has one material slot and every
# builder passes the kit material for it (no empty slots). All paths checked under unreal/Content
# on this branch.
MESH = {
    "lounge_frame": "/Game/City/Paradise/SkyPools/SM_Pskx_LoungeFrame",
    "lounge_fabric": "/Game/City/Paradise/SkyPools/SM_Pskx_LoungeFabric",
    "stool_metal": "/Game/City/Paradise/SkyPools/SM_Pskx_StoolMetal",
    "stool_seat": "/Game/City/Paradise/SkyPools/SM_Pskx_StoolSeat",
    "stool_back": "/Game/City/Paradise/SkyPools/SM_Pskx_StoolBack",
    "bar_body": "/Game/City/Paradise/SkyPools/SM_Pskx_BarBody",
    "bar_fins": "/Game/City/Paradise/SkyPools/SM_Pskx_BarFins",
    "bar_top": "/Game/City/Paradise/SkyPools/SM_Pskx_BarTop",
    "back_frame": "/Game/City/Paradise/SkyPools/SM_Pskx_BackFrame",
    "back_shelf": "/Game/City/Paradise/SkyPools/SM_Pskx_BackShelf",
    "back_strip": "/Game/City/Paradise/SkyPools/SM_Pskx_BackStrip",
    "planter_stone": "/Game/City/Paradise/SkyPools/SM_Pskx_PlanterStone",
    "planter_cope": "/Game/City/Paradise/SkyPools/SM_Pskx_PlanterCope",
    "planter_soil": "/Game/City/Paradise/SkyPools/SM_Pskx_PlanterSoil",
    "stable_stem": "/Game/City/Paradise/SkyPools/SM_Pskx_StableStem",
    "stable_top": "/Game/City/Paradise/SkyPools/SM_Pskx_StableTop",
    "bottle": "/Game/City/Paradise/SkyPools/SM_Pskx_Bottle",
    "bulb": "/Game/City/Hangout/BeachClub/SM_Hbcx_Bulb",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}

TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

M = {}
MS = {}
LOG = []
COUNT = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"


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


def load_meshes():
    """Real project kit meshes, existing only. A missing mesh stops the run before anything is destroyed
    (RULES checklist item 8), the same as a missing material."""
    missing = [f"{key} {path}" for key, path in MESH.items() if not eal.does_asset_exist(path)]
    if missing:
        raise RuntimeError(f"required kit mesh missing: {', '.join(missing)}")
    for key, path in MESH.items():
        sm = unreal.load_asset(path)
        if sm is None:
            raise RuntimeError(f"kit mesh did not load: {key} {path}")
        MS[key] = sm
    log(f"meshes: {len(MS)} existing kit meshes loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mesh is a loaded StaticMesh (or a path); mat None keeps the mesh's own material slots."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load")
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


NO_SHADOW = ("glow", "water", "bulb", "sign", "warm", "glass", "led")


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

    def mesh(self, label, key, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        """A real kit mesh (MS[key]) at (x, y, z), its pivot at the mesh's own origin. mk None keeps
        the mesh's own materials."""
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        if min(s, sy, sz) < 0.01:
            return
        self._put(label, MS[key], mk, xform(x, y, z, yaw, pitch, roll, s, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], str(kv[0][1]), kv[0][2] or "")):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            mname = mesh.get_name() if not isinstance(mesh, str) else mesh.rsplit("/", 1)[-1]
            ism_actor(f"{label}_{(mk or 'own')}_{mname}", mesh,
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

    def strut(self, label, mk, p0, p1, r):
        """A cylinder between two local points (a tripod leg, a brace): its axis runs p0 -> p1.
        A cylinder's axis is +Z: at pitch p it points (-sin p cos yaw, -sin p sin yaw, cos p),
        so the pitch is negative for a strut that rises toward +x/+y."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        if length < 1.0 or r < 0.3:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / length))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.rod(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                 (p0[2] + p1[2]) / 2.0, length, r, yaw=yaw, pitch=pitch)

    def mesh(self, label, key, mk, lx, ly, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, mk, x, y, z, self.yaw + yaw, pitch, roll, s, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, zc, intensity, radius, rgb)


# ------------------------------------------------------------------ sites
def candidates():
    """(x, y, yaw, desc) for every deck site: channel slopes first (radii out), then bay spokes.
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


def outlook_ok(clear, ox, oy, yaw, deck):
    """True when the ground 15 m past the front rail drops at least DROP_PAST_RAIL under the deck
    on at least two of three sample lines, so the deck looks out over open air, not into a hill."""
    good = 0
    for ly in (-350.0, 0.0, 350.0):
        x, y = rel(ox, oy, yaw, TLX + 1500.0, ly)
        z = clear.ground(x, y)
        if z is not None and deck - z >= DROP_PAST_RAIL:
            good += 1
    return good >= 2


# ------------------------------------------------------------------ builders
def parapet(f, tag, lx0, lx1, ly, ztop, h=55.0):
    """A low stone parapet along local x at (ly): a dark plinth course, the stone wall and a
    limestone cap. The plinth is proud of the wall, so the base reads a shadow line."""
    ln = abs(lx1 - lx0)
    mid = (lx0 + lx1) / 2.0
    f.box(f"{tag}_plinth", "darkstone", mid, ly, ztop, ztop + 6.0, ln, 26.0)
    f.box(f"{tag}_par", "stone", mid, ly, ztop + 6.0, ztop + h, ln, 22.0)
    f.box(f"{tag}_cap", "limestone", mid, ly, ztop + h, ztop + h + 8.0, ln, 30.0)


def parapet_y(f, tag, lx, ly0, ly1, ztop, h=55.0):
    """A low stone parapet along local y at (lx): plinth course, wall and cap."""
    ln = abs(ly1 - ly0)
    mid = (ly0 + ly1) / 2.0
    f.box(f"{tag}_plinth", "darkstone", lx, mid, ztop, ztop + 6.0, 26.0, ln)
    f.box(f"{tag}_par", "stone", lx, mid, ztop + 6.0, ztop + h, 22.0, ln)
    f.box(f"{tag}_cap", "limestone", lx, mid, ztop + h, ztop + h + 8.0, 30.0, ln)


def glass_rail_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """A glass view balustrade along local y at (lx): a steel shoe, steel posts on it, one real
    glass panel between each pair of posts, a stainless top rail and a warm LED cove under it."""
    ln = abs(ly1 - ly0)
    mid = (ly0 + ly1) / 2.0
    n = max(1, int(round(ln / step)))
    f.box(f"{tag}_shoe", "steel", lx, mid, ztop, ztop + 12.0, 12.0, ln)
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop + 18.0, ztop + 96.0, 7.0, 7.0)
        f.box(f"{tag}_postfoot", "darkmetal", lx, ly, ztop + 12.0, ztop + 18.0, 10.0, 10.0)
    for i in range(n):
        a = ly0 + (ly1 - ly0) * i / n
        c = ly0 + (ly1 - ly0) * (i + 1) / n
        f.box(f"{tag}_pane", "rainglass", lx, (a + c) / 2.0, ztop + 18.0, ztop + 92.0,
              3.0, abs(c - a) - 9.0)
    f.box(f"{tag}_top", "steel", lx, mid, ztop + 96.0, ztop + 102.0, 10.0, ln)
    f.box(f"{tag}_led", "led", lx - 2.0, mid, ztop + 92.0, ztop + 96.0, 3.0, ln - 10.0)


def recliner(f, tag, lx, ly, ztop, yaw=0.0):
    """A real chaise lounger (kit frame and mattress), head at the back (-lx), foot toward the
    view (+lx), with a folded throw over the foot. Faces local +x turned yaw."""
    f.mesh(f"{tag}_frame", "lounge_frame", "steelkit", lx, ly, ztop, yaw=yaw)
    f.mesh(f"{tag}_pad", "lounge_fabric", "fabrickit", lx, ly, ztop, yaw=yaw)
    f.box(f"{tag}_throw", "navy", lx + 57.0, ly, ztop + 39.0, ztop + 45.0, 40.0, 56.0)
    f.box(f"{tag}_throw_fold", "cream", lx + 57.0, ly, ztop + 45.0, ztop + 48.0, 36.0, 52.0)


def side_table(f, tag, lx, ly, ztop):
    """A small round side table between two loungers: kit stone top on a kit steel stem, with a
    bottle and a tumbler on it."""
    f.mesh(f"{tag}_stem", "stable_stem", "darkkit", lx, ly, ztop)
    f.mesh(f"{tag}_top", "stable_top", "stonekit", lx, ly, ztop)
    f.mesh(f"{tag}_bottle", "bottle", "bottleblue", lx + 8.0, ly - 8.0, ztop + 57.0, s=0.8)
    f.cyl(f"{tag}_glass", "glass", lx - 10.0, ly + 8.0, ztop + 57.0, ztop + 66.0, 3.6)


def telescope(f, tag, lx, ly, ztop):
    """A brass telescope on a black tripod, its tube 52 deg up toward the view.
    A cylinder's axis at pitch p runs sin(p) horizontally and cos(p) vertically, so the
    elevation is 90 - p: pitch 38 is the 52 deg aim. Every accessory is placed on that axis
    (d = (cos 52, sin 52) = (0.616, 0.788) in local x, z), never beside it."""
    hub = ztop + 120.0
    for k in range(3):
        a = math.radians(90.0 + 120.0 * k)
        fx, fy = lx + 62.0 * math.cos(a), ly + 62.0 * math.sin(a)
        f.cyl(f"{tag}_foot", "blackmetal", fx, fy, ztop, ztop + 5.0, 7.0)
        f.strut(f"{tag}_leg", "blackmetal", (fx, fy, ztop + 5.0), (lx, ly, hub), 3.2)
    f.cyl(f"{tag}_hub", "blackmetal", lx, ly, hub - 6.0, hub + 8.0, 10.0)
    for s in (-1.0, 1.0):
        f.box(f"{tag}_fork", "blackmetal", lx, ly + s * 16.0, hub + 8.0, hub + 75.0, 6.0, 9.0)
    f.rod(f"{tag}_axle", "steel", lx, ly, hub + 55.0, 42.0, 2.6, roll=90.0)
    tc = ztop + 175.0
    f.rod(f"{tag}_tube", "brass", lx, ly, tc, 88.0, 9.5, pitch=38.0)
    f.rod(f"{tag}_dew", "brass", lx + 32.6, ly, tc + 41.8, 18.0, 11.5, pitch=38.0)
    f.rod(f"{tag}_lens", "glass", lx + 38.65, ly, tc + 49.45, 1.5, 10.0, pitch=38.0)
    f.rod(f"{tag}_eye", "blackmetal", lx - 30.8, ly, tc - 39.4, 12.0, 4.5, pitch=38.0)
    f.rod(f"{tag}_focus", "steel", lx - 26.0, ly + 5.0, tc - 33.2, 9.0, 2.4, roll=90.0)
    # finder scope above the tube (12.5 cm is the tube radius plus the finder's), on two clamps
    f.rod(f"{tag}_finder", "blackmetal", lx - 4.1, ly, tc + 15.9, 30.0, 3.0, pitch=38.0)
    f.rod(f"{tag}_finder_lens", "glass", lx + 5.2, ly, tc + 27.7, 1.5, 3.2, pitch=38.0)
    for fm in (-6.0, 8.0):
        f.box(f"{tag}_finder_clamp", "blackmetal", lx + fm * 0.616 - 8.865, ly,
              tc + fm * 0.788 + 6.93 - 2.0, tc + fm * 0.788 + 6.93 + 2.0, 4.0, 6.0)
    # a lit star-chart plaque on the hub front, facing the loungers (+x)
    f.box(f"{tag}_chart", "sign", lx + 10.5, ly, hub - 6.0, hub + 10.0, 2.0, 40.0)
    f.box(f"{tag}_chart_led", "led", lx + 11.6, ly, hub - 4.0, hub, 1.0, 32.0)


def planter_shrub(f, tag, lx, ly, ztop, s=1.0, yaw=0.0):
    """A square stone planter (kit stone, coping and soil) with a real strap-leaf shrub on the
    soil. s scales the whole plan (the 95 cm planter at s 1 is 95 cm square, 58 cm tall)."""
    f.mesh(f"{tag}_pot", "planter_stone", "planterkit", lx, ly, ztop, yaw=yaw, s=s)
    f.mesh(f"{tag}_cope", "planter_cope", "stonekit", lx, ly, ztop, yaw=yaw, s=s)
    f.mesh(f"{tag}_soil", "planter_soil", "soilkit", lx, ly, ztop, yaw=yaw, s=s)
    f.mesh(f"{tag}_shrub", "shrub", None, lx, ly, ztop + 54.0 * s, yaw=yaw + 20.0, s=1.1)


def bollard(f, tag, lx, ly, ztop):
    """A low path light: a steel base, a dark slim post, a steel collar, a warm lens and a cap."""
    f.cyl(f"{tag}_base", "steel", lx, ly, ztop, ztop + 3.0, 9.0)
    f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop + 3.0, ztop + 58.0, 5.0)
    f.cyl(f"{tag}_collar", "steel", lx, ly, ztop + 58.0, ztop + 63.0, 6.5)
    f.cyl(f"{tag}_lens", "led", lx, ly, ztop + 63.0, ztop + 69.0, 5.2)
    f.cyl(f"{tag}_cap", "blackmetal", lx, ly, ztop + 69.0, ztop + 72.0, 6.5)


def festoon(f, tag, corners, ztop):
    """Slim dark poles at the corners with sagging catenary wires between consecutive pairs
    (an open run) and a real kit bulb hanging from every other wire point."""
    for (lx, ly) in corners:
        f.cyl(f"{tag}_pole_base", "steel", lx, ly, ztop, ztop + 6.0, 9.0)
        f.cyl(f"{tag}_pole", "blackmetal", lx, ly, ztop + 6.0, ztop + 300.0, 4.5)
        f.cyl(f"{tag}_pole_cap", "steel", lx, ly, ztop + 300.0, ztop + 306.0, 5.5)
    for k in range(len(corners) - 1):
        p0, p1 = corners[k], corners[k + 1]
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(6, int(span / 45.0))
        prev = None
        for i in range(n + 1):
            t = i / float(n)
            sag = 80.0 * 4.0 * t * (1.0 - t)
            p = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, ztop + 300.0 - sag)
            if prev is not None:
                mx, my, mz = (prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0, (prev[2] + p[2]) / 2.0
                ln = math.hypot(p[0] - prev[0], p[1] - prev[1])
                ang = math.degrees(math.atan2(p[1] - prev[1], p[0] - prev[0]))
                f.box(f"{tag}_wire", "blackmetal", mx, my, mz - 1.2, mz + 1.2, ln + 3.0, 1.6, yaw=ang)
            if 0 < i < n:
                f.cyl(f"{tag}_socket", "blackmetal", p[0], p[1], p[2] - 4.0, p[2] - 1.2, 1.8)
                f.mesh(f"{tag}_bulb", "bulb", "bulb", p[0], p[1], p[2] - 10.6, s=1.1)
            prev = p


def build_shell(b, f, tag, zlo, f0):
    """The stone plinth: foundation ring walls down past the lowest ground, slab with a dark
    fascia, grey composite deck boards inside a pale stone border, parapets on the back and
    sides, a glass view rail on the city side (+lx). Returns the deck top."""
    w, d = TLX * 2.0, TLY * 2.0
    # foundation ring from the buried bottom up to the slab underside; the side walls butt the
    # front/back ones at the corners instead of filling the same space twice
    f.box(f"{tag}_found_f", "stone", TLX, 0.0, zlo, f0 - 30.0, 120.0, d)
    f.box(f"{tag}_found_b", "stone", -TLX, 0.0, zlo, f0 - 30.0, 120.0, d)
    f.box(f"{tag}_found_l", "stone", 0.0, TLY, zlo, f0 - 30.0, w - 120.0, 120.0)
    f.box(f"{tag}_found_r", "stone", 0.0, -TLY, zlo, f0 - 30.0, w - 120.0, 120.0)
    f.box(f"{tag}_slab", "concrete", 0.0, 0.0, f0 - 30.0, f0 + 2.0, w, d)
    # dark fascia band just outside the slab edge, flush with its underside
    for (bx, by, sx, sy) in ((TLX + 4.0, 0.0, 8.0, d), (-TLX - 4.0, 0.0, 8.0, d),
                            (0.0, TLY + 4.0, w, 8.0), (0.0, -TLY - 4.0, w, 8.0)):
        f.box(f"{tag}_fascia", "darkmetal", bx, by, f0 - 30.0, f0, sx, sy)
    deck = f0 + 7.0
    # grey composite deck planks over the slab, inset inside the stone border: 14 cm boards
    # running along x with 1 cm open joints and staggered end joints; the border butts the field
    # edge to edge, so both walking surfaces are the same height with no shared ground
    bw = 26.0
    bx0, bx1, by0, by1 = -TLX + bw, TLX - bw, -TLY + bw, TLY - bw
    plank = 14.0
    rows = max(1, int(round((by1 - by0) / (plank + 1.0))))
    for j in range(rows):
        py = by0 + (j + 0.5) * (by1 - by0) / rows
        seg = 600.0
        x = bx0 - (j % 3) * (seg / 3.0)
        while x < bx1:
            xa, xb = max(bx0, x), min(bx1, x + seg - 1.0)
            if xb - xa > 5.0:
                f.boxc(f"{tag}_board", "deck", (xa + xb) / 2.0, py,
                       f0 + 4.5, xb - xa, (by1 - by0) / rows - 1.0, 5.0)
            x += seg
    # pale stone border strips butted edge to edge round the field
    f.box(f"{tag}_bord_n", "deckstone", 0.0, TLY - bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_s", "deckstone", 0.0, -TLY + bw / 2.0, f0 + 2.0, deck, w, bw)
    f.box(f"{tag}_bord_e", "deckstone", TLX - bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    f.box(f"{tag}_bord_w", "deckstone", -TLX + bw / 2.0, 0.0, f0 + 2.0, deck, bw, d - 2 * bw)
    # parapets on the two side edges; the back edge gets two runs leaving a gate gap at ly
    # +-310; the back runs stop short of the side caps so no two tops are coplanar at a corner
    parapet(f, f"{tag}_side_n", -TLX + 13.0, TLX - 13.0, TLY - 13.0, deck)
    parapet(f, f"{tag}_side_s", -TLX + 13.0, TLX - 13.0, -TLY + 13.0, deck)
    parapet_y(f, f"{tag}_back_n", -TLX + 13.0, 310.0, TLY - 40.0, deck)
    parapet_y(f, f"{tag}_back_s", -TLX + 13.0, -TLY + 40.0, -310.0, deck)
    # glass view rail on the city edge (+lx), stopping short of the side walls at both ends
    glass_rail_y(f, f"{tag}_view", TLX - 12.0, -TLY + 40.0, TLY - 40.0, deck)
    return deck


def build_loungers(b, f, tag, deck):
    """Five reclining loungers in a row across the view half, all facing the sky over the
    view, with a side table and a drink between each pair."""
    lys = (-420.0, -210.0, 0.0, 210.0, 420.0)
    for k, ly in enumerate(lys):
        recliner(f, f"{tag}_lounge", 180.0, ly, deck)
        if k < len(lys) - 1:
            side_table(f, f"{tag}_stable", 180.0, (ly + lys[k + 1]) / 2.0, deck)


def build_scopes(b, f, tag, deck):
    """Three brass telescopes on tripods along the view rail, aimed up, with a slatted
    stone bench behind them for waiting eyes."""
    for ly in (-430.0, 0.0, 430.0):
        telescope(f, f"{tag}_scope", TLX - 220.0, ly, deck)
    bx = TLX - 480.0
    for k in range(5):     # five stone slats with open joints, not one block
        ly = -130.0 + k * 65.0
        f.box(f"{tag}_bench_top", "stonelight", bx, ly, deck + 42.0, deck + 50.0, 120.0, 60.0)
    for sx in (-50.0, 50.0):
        f.box(f"{tag}_bench_rail", "steel", bx + sx, 0.0, deck + 38.0, deck + 42.0, 8.0, 320.0)
        for sy in (-140.0, 140.0):
            f.box(f"{tag}_bench_leg", "blackmetal", bx + sx, sy, deck, deck + 38.0, 8.0, 8.0)


def build_bar(b, f, tag, deck):
    """A small bar at the back of the deck: a slim steel canopy on four posts with a warm cove
    and pendant lights, a kit counter and back bar, three kit stools, glassware, an ice
    bucket, bottles and a lit back-bar strip."""
    cx, cy = -480.0, -380.0
    # canopy: four posts with steel feet and caps, beams, a dark roof panel and an edge fascia
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            px, py = cx + sx * 210.0, cy + sy * 170.0
            f.box(f"{tag}_post", "blackmetal", px, py, deck + 6.0, deck + 242.0, 14.0, 14.0)
            f.box(f"{tag}_post_foot", "steel", px, py, deck, deck + 6.0, 22.0, 22.0)
            f.box(f"{tag}_post_cap", "steel", px, py, deck + 242.0, deck + 252.0, 18.0, 18.0)
    f.box(f"{tag}_roof", "darkmetal", cx, cy, deck + 260.0, deck + 272.0, 460.0, 380.0)
    for (fx, fy, fsx, fsy) in ((cx, cy + 193.0, 466.0, 6.0), (cx, cy - 193.0, 466.0, 6.0),
                              (cx + 233.0, cy, 6.0, 380.0), (cx - 233.0, cy, 6.0, 380.0)):
        f.box(f"{tag}_roof_fascia", "steel", fx, fy, deck + 260.0, deck + 276.0, fsx, fsy)
    for by in (-170.0, 0.0, 170.0):
        f.box(f"{tag}_roof_beam", "steel", cx, cy + by, deck + 252.0, deck + 260.0, 406.0, 8.0)
    f.box(f"{tag}_cove", "led", cx + 224.0, cy, deck + 252.0, deck + 259.0, 4.0, 360.0)
    # pendant lights over the counter: cord, dark shade, warm kit bulb
    for py in (cy - 100.0, cy, cy + 100.0):
        f.cyl(f"{tag}_pendant_cord", "blackmetal", cx + 80.0, py, deck + 200.0, deck + 252.0, 0.6)
        f.cyl(f"{tag}_pendant_shade", "darkmetal", cx + 80.0, py, deck + 190.0, deck + 200.0, 10.0)
        f.mesh(f"{tag}_pendant_bulb", "bulb", "bulb", cx + 80.0, py, deck + 182.0, s=1.2)
    # counter: real kit body, fins and stone top, 3 m long (the kit is 5 m along y)
    f.mesh(f"{tag}_counter", "bar_body", "darkkit", cx + 80.0, cy, deck, sy=0.6)
    f.mesh(f"{tag}_counter_fins", "bar_fins", "steelkit", cx + 80.0, cy, deck, sy=0.6)
    f.mesh(f"{tag}_counter_top", "bar_top", "stonekit", cx + 80.0, cy, deck, sy=0.6)
    # three kit stools facing the counter
    for j in (-100.0, 0.0, 100.0):
        for key, part, mk in (("stool_metal", "stool_metal", "steelkit"), ("stool_seat", "stool_seat", "fabrickit"),
                              ("stool_back", "stool_back", "darkkit")):
            f.mesh(f"{tag}_{part}", key, mk, cx + 140.0, cy + j, deck, yaw=180.0)
    # back bar: kit frame, shelves and warm strip, 3 m long
    f.mesh(f"{tag}_bb_frame", "back_frame", "darkkit", cx - 160.0, cy, deck, sy=0.608)
    f.mesh(f"{tag}_bb_shelf", "back_shelf", "steelkit", cx - 160.0, cy, deck, sy=0.608)
    f.mesh(f"{tag}_bb_strip", "back_strip", "glowkit", cx - 160.0, cy, deck, sy=0.608)
    # bottles on the three back-bar shelves, kit bottle mesh, bottle-glass materials
    for si, sz in enumerate((62.0, 112.0, 162.0)):
        for j in range(5):
            mk = ("bottleblue", "bottlegreen", "bottleclear")[(j + si) % 3]
            f.mesh(f"{tag}_bottle", "bottle", mk, cx - 160.0, cy - 100.0 + j * 50.0, deck + sz, s=0.9)
    # glassware, a shaker and an ice bucket with a bottle on the counter
    for n, j in enumerate((-110.0, -60.0, 60.0, 110.0)):
        f.cyl(f"{tag}_tumbler", "glass", cx + 70.0, cy + j, deck + 111.0, deck + 120.0, 3.6)
        f.cyl(f"{tag}_tumbler_drink", ("bottleblue", "bottlegreen", "bottleclear")[n % 3],
              cx + 70.0, cy + j, deck + 115.0, deck + 119.0, 3.0)
    f.cyl(f"{tag}_shaker", "steel", cx + 70.0, cy + 125.0, deck + 111.0, deck + 132.0, 4.2)
    f.cyl(f"{tag}_ice_bucket", "steel", cx + 70.0, cy - 125.0, deck + 111.0, deck + 127.0, 12.0)
    f.mesh(f"{tag}_ice_bottle", "bottle", "bottleclear", cx + 70.0, cy - 125.0, deck + 115.0, s=0.9)
    f.box(f"{tag}_menu", "sign", cx + 78.0, cy + 30.0, deck + 111.0, deck + 128.0, 2.0, 16.0, pitch=-12.0)


def build_lights_paths(b, f, tag, deck):
    """Low bollard path lights along both side edges and flanking the entry gate."""
    lx = -TLX + 130.0
    while lx <= TLX - 130.0:
        bollard(f, f"{tag}_path", lx, TLY - 80.0, deck)
        bollard(f, f"{tag}_path", lx, -TLY + 80.0, deck)
        lx += 290.0
    for s in (1.0, -1.0):
        bollard(f, f"{tag}_gate", -TLX + 90.0, s * 250.0, deck)


def build_dressing(b, f, tag, deck, name):
    """Festoon lights over the back half (clear of the telescopes), four corner planters,
    gate piers with lanterns, the lit name sign and two warm night lights."""
    festoon(f, tag, [(-720.0, -620.0), (-720.0, 620.0), (-80.0, 620.0), (-80.0, -620.0)], deck)
    # one kit planter with a real shrub at each deck corner, clear of the loungers, the
    # telescope tripods, the bollards and the festoon poles (see the hand-in note)
    for k, (px, py) in enumerate(((-800.0, 560.0), (-800.0, -560.0), (800.0, 560.0), (800.0, -560.0))):
        planter_shrub(f, f"{tag}_planter", px, py, deck, s=1.0, yaw=90.0 * k)
    # gate piers where the hill path ties in, with a glazed lantern on each
    for s in (1.0, -1.0):
        f.box(f"{tag}_pier", "stone", -866.0, s * 250.0, deck, deck + 210.0, 60.0, 60.0)
        f.box(f"{tag}_pier_cap", "limestone", -866.0, s * 250.0, deck + 210.0, deck + 218.0, 66.0, 66.0)
        f.box(f"{tag}_pier_glow", "rainglass", -866.0, s * 250.0, deck + 218.0, deck + 238.0, 40.0, 40.0)
        f.mesh(f"{tag}_pier_bulb", "bulb", "bulb", -866.0, s * 250.0, deck + 228.0, s=1.5)
        f.box(f"{tag}_pier_lant", "darkmetal", -866.0, s * 250.0, deck + 238.0, deck + 246.0, 46.0, 46.0)
    # sign: a stone blade wall with a lit glass panel in a brass frame, the invented name in front.
    # The wall top (deck+220) stays under the festoon wires where they pass over it (deck+258 there).
    f.box(f"{tag}_signwall", "stone", -620.0, 420.0, deck, deck + 220.0, 16.0, 420.0)
    f.box(f"{tag}_signpanel", "rainglass", -611.0, 420.0, deck + 70.0, deck + 190.0, 2.0, 360.0)
    for fy in (238.0, 602.0):
        f.box(f"{tag}_signframe", "brass", -608.5, fy, deck + 68.0, deck + 192.0, 3.0, 4.0)
    for fz0 in (68.0, 188.0):
        f.box(f"{tag}_signframe", "brass", -608.5, 420.0, deck + fz0, deck + fz0 + 4.0, 3.0, 368.0)
    f.box(f"{tag}_signled", "led", -611.0, 420.0, deck + 66.0, deck + 70.0, 2.0, 360.0)
    f.text(f"{tag}_sign", name, -606.0, 420.0, deck + 130.0, 40.0, (255, 214, 160))
    f.light(f"{tag}_bar_light", -400.0, -380.0, deck + 235.0, 1800.0, 2200.0)
    f.light(f"{tag}_deck_light", 180.0, 0.0, deck + 300.0, 1500.0, 2400.0)


# ------------------------------------------------------------------ run
def main():
    load_materials()
    load_meshes()
    # The whole coast reach sits inside city_clear's bay water rectangle, so allow_water=True (the
    # par_hilltop_lookouts / par_hot_springs / par_sunset_swings precedent). Deck sites still need
    # dry traced ground at every sample; any water under a deck skips the site.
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
            log(f"skip site {desc}: within {MIN_SEP / 1000.0:.0f} km of a built deck")
            continue  # built decks keep 12 km apart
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
        if deck < WATER_Z + MIN_OVER_WATER:
            log(f"skip site {desc} ({name}): deck less than {MIN_OVER_WATER:.0f} cm over the water")
            continue
        if not outlook_ok(clear, x, y, yaw, deck):
            log(f"skip site {desc} ({name}): no outlook past the front rail")
            continue
        zlo = zmin - FOUND_BELOW
        ztop = deck + 600.0
        xs = [cx for (cx, _cy) in corners]
        ys = [cy for (_cx, cy) in corners]
        x0, x1 = min(xs) - 400.0, max(xs) + 400.0
        y0, y1 = min(ys) - 400.0, max(ys) + 400.0
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} deck"):
            continue
        build_shell(b, f, tag, zlo, f0)
        build_loungers(b, f, tag, deck)
        build_scopes(b, f, tag, deck)
        build_bar(b, f, tag, deck)
        build_lights_paths(b, f, tag, deck)
        build_dressing(b, f, tag, deck, name)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        done_xy.append((x, y))
        built += 1
        bump("decks")
        log(f"built {name} at ({x:.0f}, {y:.0f}) facing {yaw:.0f} deg "
            f"({desc}, ground {zmin:.0f}..{zmax:.0f})")
    b.flush()
    log(f"done: {built} decks, {COUNT}")
    if not built:
        log("WARNING: no stargazing deck found a clear hill site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_STARGAZING_DECKS DONE")
