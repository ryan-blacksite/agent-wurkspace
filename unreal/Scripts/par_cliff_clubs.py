"""par_cliff_clubs: cliff beach clubs on the hill shores (job 663).

SWARM.md job table, row 663, word for word:
"| 663 | `par_cliff_clubs` | Cliff beach clubs on the hill shores: decks stepped down the cliff, a pool, cabanas, a DJ booth, stairs to a cove | `pclbx_` | `City/Paradise/CliffClubs` |  | open |"

SWARM.md, "### Paradise layer 4 (650-669, Dec 13): add-only", word for word (the part
that governs this job): "Same rules as 630-649: your own prefix and folder,
`city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on
furniture, never Ryan's tower, clear of every earlier job's pieces. 659 and 660 must be
rideable: a continuous track or slope the user can follow, with a walkable start. 655
adds the lounge inside an existing tower's top floor only (never a new tower). 653 builds
on the river's own banks, never in the boat lane. Every RULES.md pass holds. No final
pass." (659/660 rideable, 655 top-floor and 653 river-bank notes do not apply to this
job; the rest does. 630-649 restate the 550-569/573-592 add-only rules: additions only,
own prefix and folder, clearance before every piece, stand on traced ground, skip and
log, invented names, no people, no real brands, no browns, never Ryan's tower, never
inside another job's footprint.)

Ryan's utopia rule (top of SWARM.md): "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like
Athens!)..."

What it builds (label prefix pclbx_, folder City/Paradise/CliffClubs; engine shapes,
existing materials and existing real meshes only, no new assets): up to 4 cliff beach
clubs, each three stone decks stepped down the cliff toward the water:
- top entry deck: gate in a back parapet, DJ booth with decks, speaker stacks and a
  canopy, a dance floor with glow edges, a bar with stools and a lit back bar, festoon
  lights, planters and a lit invented-name sign;
- middle deck: a pool with submerged steps, a bench ledge, underwater lights and a
  glass front edge over the drop, two curtained cabanas with daybeds, loungers with
  umbrellas and side tables;
- low deck: a fire-table lounge, view loungers, a telescope, a water-facing sign, and
  a stone stair head leading down past the front rail to a railed cove landing with a
  swim ladder near the water.
Glass rails guard every open edge; warm shadowless night lights throughout.

Where (found at run time, nothing guessed in advance): the far-coast hill ring round
the bay, radial spokes every 15 deg from -32 deg at radii 44500/50500/56500/62500 cm
(between the 44..62 km bands of cliff bars 383 and the 47..65 km bands of cliff pools
592, on headings offset from their 10/12 deg spokes), facing the bay (the origin).
Headings within 26 deg of the ship-channel heading (HC 40 deg, city_ocean.py) are
excluded. Every candidate must pass, in order: River Walk keep-out at the centre and
all footprint corners (rw_keepout.py), outside the port search box
(district_plan.PORT_SEARCH grown by 3 km), dry traced ground at every deck sample,
tier decks descending toward the water by 45..340 cm a step, the low deck at least
350 cm over the water, a stair line that never rises over the low deck, a real cliff
drop past the stair end (ground at least 250 cm below the low deck, or water/no
ground, on at least two of three lines), then city_clear.Clearance.is_clear with
allow_water=True (the cliff bars/pools precedent: the shore hills are dry land inside
the bay-water plan rectangle; the dry-ground sampling above is the real water guard).
Built centres keep 150 m apart. Anything failing a test is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pclbx_,
  and nothing else. It never moves, hides, re-materials or deletes anything it did not
  make. Its "Removes" is nothing; it hides nothing. Materials and meshes are all loaded
  and checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is
  placed for that site and claimed afterwards. Repeated parts are instanced (one ISM
  actor per part and material).
- Units are centimetres, z is up. Deck heights come from traced ground only
  (`clear.ground`), never a guessed height. No people, no real brands, invented names
  only, no browns (bark and planter soil only, inside planters). Point lights cast no
  shadows.

Run in the live editor (PC session only):
    py "Scripts/par_cliff_clubs.py"
Log: par_cliff_clubs.txt next to this script. Safe to re-run: same sites, same pieces.
Model: Muse Spark (opencode-go/muse-spark).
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

P = "pclbx_"
FOLDER = "City/Paradise/CliffClubs"

WATER_Z = -3750.0
HC = 40.0                    # ship-channel heading, degrees (city_ocean.py)
BAY_HEADINGS = tuple(float(h) for h in range(-32, 179, 15))
BAY_RADII = (44500.0, 50500.0, 56500.0, 62500.0)
CHANNEL_EXCL = 26.0          # deg around HC excluded (12 cut + 10 falloff + margin)
PORT_BOX = (DP.PORT_SEARCH[0] - 3000.0, DP.PORT_SEARCH[1] + 3000.0,
            DP.PORT_SEARCH[2] - 3000.0, DP.PORT_SEARCH[3] + 3000.0)
MAXB = 4
MIN_SPACING = 15000.0        # cm between built club centres

LX0, LX1 = -1200.0, 1200.0   # footprint along the view direction (+lx faces the water)
LYH = 1400.0                 # footprint half-width along the shore (ly)
SAMPLE_LX = (-1200.0, -800.0, -400.0, 0.0, 400.0, 800.0, 1200.0)
SAMPLE_LY = (-1400.0, -700.0, 0.0, 700.0, 1400.0)
TIER_BANDS = ((-1200.0, -800.0, -400.0), (-400.0, 0.0, 400.0), (400.0, 800.0, 1200.0))  # top, mid, low
TIER_EDGES = ((-1200.0, -400.0), (-400.0, 400.0), (400.0, 1200.0))
FOUND_BELOW = 120.0          # foundation walls start this far under the lowest sampled ground
AISLE = 190.0                # half-width of the clear central stair aisle (ly)
STAIR_REACH = 2400.0         # cove-stair + landing reach past the front rail (lx)
POOL = {"cx": 0.0, "cy": -400.0, "sx": 620.0, "sy": 560.0}   # mid-deck pool centre/size (lx, ly)
POOL_FLOOR = -150.0          # basin floor, local to the mid deck top
POOL_WBOT, POOL_WTOP = -34.0, -26.0

NAMES = ["KAVO COVE CLUB", "PETRA TIDE CLUB", "GLYFA COVE", "ALTHEA CLIFF CLUB"]

# Existing materials only, first choice first. Every path below was checked under
# unreal/Content on this branch. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8).
MATS = {
    "limestone": ["/Game/City/RealBuildings/M_RBT_Limestone"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "darkstone": ["/Game/City/RealBuildings/M_RB_DarkStone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "concrete": ["/Game/City/Plazas/M_PLZ_Concrete"],
    "glass": ["/Game/City/Rooftops/M_Roof_Glass"],
    "bottle": ["/Game/City/Storefronts/M_SF_Bottle"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "blackmetal": ["/Game/City/Storefronts/M_SF_BlackMetal"],
    "darkmetal": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/Plazas/M_PLZ_Black"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "cream": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "teal": ["/Game/City/StreetLife/M_Lifex_AwningTeal", "/Game/City/StreetLife/M_Lifex_UmbSage"],
    "water": ["/Game/City/Plazas/M_PLZ_Water"],
    "coollight": ["/Game/City/Signage/M_SGN_GlowCool", "/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
ROUND_PLANTER = "/Game/City/StreetLife/SM_Lifex_RoundPlanter"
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
    """Existing materials and meshes only; anything missing stops the run before any destroy."""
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
    for path in (PALM, SHRUB, ROUND_PLANTER, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    log(f"materials: {len(M)} existing assets loaded, none created; palm, shrub, planter and text present")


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
    a.set_actor_label(P + label)   # first: a failure below still leaves a pclbx_ actor to clean up next run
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


NO_SHADOW = ("glow", "water", "bulb", "cool", "glass", "warm")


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
    """A local offset (lx forward toward the water, ly left) on an object at (ox, oy) turned yaw, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward (toward the water/view), ly left, z absolute. Parts take z0..z1."""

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

    def mesh(self, label, mesh, mk, lx, ly, z, sx=1.0, sy=1.0, sz=1.0, yaw=0.0, pitch=0.0, roll=0.0):
        """One instance of a real mesh at (lx, ly, z); the mesh's own pivot applies."""
        x, y = self.world(lx, ly)
        self.b._put(label, mesh, mk, xform(x, y, z, self.yaw + yaw, pitch, roll, sx, sy, sz))

    def palm(self, label, lx, ly, z, s=0.85, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b._put(label, PALM, None, xform(x, y, z, self.yaw + yaw, 0.0, 0.0, s, s, s))
        bump("palms")

    def shrub(self, label, lx, ly, z, s=0.9):
        """One real SM_ext_shrub at the soil; yaw is deterministic per spot."""
        yaw = float((int(lx * 7) + int(ly * 13)) % 360)
        self.mesh(label, SHRUB, None, lx, ly, z, s, s, s, yaw=yaw)
        bump("shrubs")

    def sub(self, lx, ly, yaw=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.yaw + yaw)


# ------------------------------------------------------------------ site search
def ang_diff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def bay_candidates():
    """(x, y, yaw, label) on the far-coast hill ring. yaw faces the bay (the origin)."""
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
    return z is not None and z > WATER_Z + 60.0


def stair_line_grounds(clear, x, y, yaw, zf):
    """Ground along the cove-stair centre and side lines, lx 1400..lx1+reach step ~185 cm.

    Returns (centre list, ok): ok is False when a line rises to within 40 cm of the low
    deck (the first treads would bury themselves) or the samples are unusable. Water or
    no ground past the rail is fine: the stair stands into the slope or the shore water
    on stone piers.
    """
    centre, sides_ok = [], True
    lx = LX1 + 200.0
    while lx <= LX1 + STAIR_REACH:
        zc = clear.ground(*rel(x, y, yaw, lx, 0.0))
        centre.append((lx, zc))
        for ly in (-150.0, 150.0):
            zs = clear.ground(*rel(x, y, yaw, lx, ly))
            if zs is not None and zs > zf - 40.0:
                sides_ok = False
        if zc is not None and zc > zf - 40.0:
            sides_ok = False
        lx += 185.0
    return centre, sides_ok


def cove_stair_params(line, zf):
    """Size the cove stair from the traced stair line. Returns a dict, or None when the
    cove has no room for a walkable stair (the landing would sit less than 3 m under the
    low deck, or the stair would run past the claimed reach)."""
    dry_line = [z for (_, z) in line if dry(z)]
    end_target = (min(dry_line) + 60.0) if dry_line else (WATER_Z + 260.0)
    drop = zf - end_target
    if drop < 300.0:
        return None
    run = 38.0
    n = int(math.ceil(drop / 19.0))
    riser = drop / n
    x0 = LX1 - 12.0
    endlx = x0 + n * run + 160.0
    if endlx + 200.0 > LX1 + STAIR_REACH:
        return None
    zbots = [(z - 80.0) if dry(z) else (WATER_Z - 50.0) for (_, z) in line]
    return {"n": n, "riser": riser, "run": run, "x0": x0, "drop": drop,
            "endlx": endlx, "endlvl": zf - drop, "end_target": end_target,
            "zbot": min(zbots)}


def evaluate(clear, cand, centres):
    """Full site test for one candidate. Returns a plan dict, or None (skip is logged)."""
    x, y, yaw, label = cand
    corners = [rel(x, y, yaw, lx, ly) for lx in (LX0, LX1 + STAIR_REACH) for ly in (-LYH, LYH)]
    for (cx, cy) in [(x, y)] + corners:
        if RWK.rw_keepout(cx, cy):
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the River Walk keep-out")
            return None
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): inside the port search box")
            return None
    for (bx, by) in centres:
        if math.hypot(x - bx, y - by) < MIN_SPACING:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): within {MIN_SPACING:.0f} cm of a club already built")
            return None
    zc = clear.ground(x, y)
    if not dry(zc):
        log(f"skip {label} at ({x:.0f}, {y:.0f}): centre ground {zc} is water or no ground")
        return None
    samples = {}
    misses = 0
    for lx in SAMPLE_LX:
        for ly in SAMPLE_LY:
            zs = clear.ground(*rel(x, y, yaw, lx, ly))
            samples[(lx, ly)] = zs
            if not dry(zs):
                misses += 1
    if misses:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): {misses}/{len(SAMPLE_LX) * len(SAMPLE_LY)} samples water or no ground")
        return None
    # Tier decks from the ground in each band: 12 cm over the highest traced ground, so no
    # deck is buried, and descending toward the water by a walkable step at each boundary.
    decks, band_min = [], []
    for band in TIER_BANDS:
        zs = [samples[(lx, ly)] for lx in band for ly in SAMPLE_LY]
        band_min.append(min(zs))
        decks.append(max(zs) + 12.0)
    zt, zm, zf = decks
    for nm, d in (("top-to-mid", zt - zm), ("mid-to-low", zm - zf)):
        if not 45.0 <= d <= 340.0:
            log(f"skip {label} at ({x:.0f}, {y:.0f}): {nm} drop {d:.0f} cm is not a walkable terrace step")
            return None
    if zf - WATER_Z < 350.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): low deck only {zf - WATER_Z:.0f} cm over the water, not a cliff")
        return None
    spread = max(samples.values()) - min(s for s in samples.values() if s is not None)
    if spread > 1050.0:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground varies {spread:.0f} cm under the decks, too uneven")
        return None
    # The cove stair line must fall away, never rise toward the low deck, and the
    # cove must have room for a walkable stair down to a landing.
    stair, stair_ok = stair_line_grounds(clear, x, y, yaw, zf)
    if not stair_ok:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): ground rises toward the low deck on the cove-stair line")
        return None
    cove = cove_stair_params(stair, zf)
    if cove is None:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): the cove has no room for a walkable stair to a landing")
        return None
    # The cliff itself: ground past the stair end must fall away steeply (or be water).
    drops = 0
    for ly in (-400.0, 0.0, 400.0):
        sx, sy = rel(x, y, yaw, LX1 + STAIR_REACH + 1200.0, ly)
        zs = clear.ground(sx, sy)
        if zs is None or zs <= WATER_Z + 120.0 or zs <= zf - 250.0:
            drops += 1
    if drops < 2:
        log(f"skip {label} at ({x:.0f}, {y:.0f}): no cliff drop past the cove stair ({drops}/3 lines fall away)")
        return None
    return {"x": x, "y": y, "yaw": yaw, "label": label,
            "zt": zt, "zm": zm, "zf": zf,
            "zlo": min(band_min) - FOUND_BELOW, "band_min": band_min,
            "stair": stair, "cove": cove, "drops": drops}


# ------------------------------------------------------------------ shell
def glass_rail_along_x(f, tag, lx0, lx1, ly, ztop, step=200.0):
    """Frameless glass balustrade along local x at (ly): steel shoe, glass, dark posts, top clamp."""
    n = max(1, int(round((lx1 - lx0) / step)))
    for i in range(n + 1):
        lx = lx0 + (lx1 - lx0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", (lx0 + lx1) / 2.0, ly, ztop, ztop + 12.0, abs(lx1 - lx0), 10.0)
    f.box(f"{tag}_glass", "glass", (lx0 + lx1) / 2.0, ly, ztop + 12.0, ztop + 105.0, abs(lx1 - lx0), 4.0)
    f.box(f"{tag}_clamp", "blackmetal", (lx0 + lx1) / 2.0, ly, ztop + 105.0, ztop + 112.0, abs(lx1 - lx0), 12.0)


def glass_rail_along_y(f, tag, lx, ly0, ly1, ztop, step=200.0):
    """Frameless glass balustrade along local y at (lx)."""
    n = max(1, int(round((ly1 - ly0) / step)))
    for i in range(n + 1):
        ly = ly0 + (ly1 - ly0) * i / n
        f.box(f"{tag}_post", "steel", lx, ly, ztop, ztop + 108.0, 8.0, 8.0)
    f.box(f"{tag}_shoe", "steel", lx, (ly0 + ly1) / 2.0, ztop, ztop + 12.0, 10.0, abs(ly1 - ly0))
    f.box(f"{tag}_glass", "glass", lx, (ly0 + ly1) / 2.0, ztop + 12.0, ztop + 105.0, 4.0, abs(ly1 - ly0))
    f.box(f"{tag}_clamp", "blackmetal", lx, (ly0 + ly1) / 2.0, ztop + 105.0, ztop + 112.0, 12.0, abs(ly1 - ly0))


def deck_slabs(f, tag, lx0, lx1, deck, zlo, hole=None):
    """Plinth, granite cap course and individual pavers with joints showing the slab.
    With hole=(hx0, hx1, hy): four strips round the opening (the plinth and cap run
    under the basin walls, so no slot shows); every strip butts edge to edge."""
    if hole is None:
        strips = [(lx0, lx1, -LYH, LYH)]
        caps = [(lx0 - 4.0, lx1 + 4.0, -LYH - 4.0, LYH + 4.0)]
    else:
        hx0, hx1, hy = hole
        strips = [(lx0, hx0, -LYH, LYH), (hx1, lx1, -LYH, LYH),
                  (hx0, hx1, hy, LYH), (hx0, hx1, -LYH, -hy)]
        caps = [(lx0 - 4.0, hx0, -LYH - 4.0, LYH + 4.0), (hx1, lx1 + 4.0, -LYH - 4.0, LYH + 4.0),
                (hx0, hx1, hy, LYH + 4.0), (hx0, hx1, -LYH - 4.0, -hy)]
    for (sx0, sx1, sy0, sy1) in strips:
        f.box(f"{tag}_plinth", "stone", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, zlo, deck - 30.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in caps:
        f.box(f"{tag}_cap", "granite", (sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, deck - 30.0, deck - 5.0, sx1 - sx0, sy1 - sy0)
    for (sx0, sx1, sy0, sy1) in strips:
        nx = max(1, int(round((sx1 - sx0) / 114.0)))
        ny = max(1, int(round((sy1 - sy0) / 112.0)))
        for i in range(nx):
            for j in range(ny):
                f.boxc(f"{tag}_paver", "stonelight", sx0 + (i + 0.5) * (sx1 - sx0) / nx,
                       sy0 + (j + 0.5) * (sy1 - sy0) / ny, deck - 2.5,
                       (sx1 - sx0) / nx - 2.0, (sy1 - sy0) / ny - 2.0, 5.0)


def ashlar_face(f, tag, axis, fixed, direction, a0, a1, z0, z1):
    """Ashlar stone facing: coursed blocks lapped into the face and proud of it."""
    n = 0
    row = 0
    z = z0
    while z < z1 - 20.0:
        top = min(z + 62.0, z1)
        bh = min(58.0, top - z - 4.0)
        if bh >= 20.0:
            off = (row % 3) * 56.0
            a = a0 - off
            while a < a1:
                b = min(a + 168.0, a1)
                if b - a >= 36.0:
                    ac = (a + b) / 2.0
                    if axis == "x":
                        f.box(f"{tag}_ashlar", "stonelight", fixed + direction * 0.5, ac, z + 2.0, z + 2.0 + bh,
                              5.0, b - a - 3.0)
                    else:
                        f.box(f"{tag}_ashlar", "stonelight", ac, fixed + direction * 0.5, z + 2.0, z + 2.0 + bh,
                              b - a - 3.0, 5.0)
                    n += 1
                a += 168.0
        z = top
        row += 1
    return n


def stairs(f, tag, boundary, z_hi, z_lo):
    """Stone steps in the central aisle from the upper tier deck down into the lower tier."""
    drop = z_hi - z_lo
    n = max(2, int(math.ceil(drop / 18.0)) - 1)
    riser = drop / (n + 1.0)
    run = 34.0
    for i in range(n):
        top = z_hi - (i + 1) * riser
        lx = boundary + (i + 0.5) * run
        f.box(f"{tag}_tread", "stonelight", lx, 0.0, z_lo, top, run, 332.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_cheek", "stone", lx, s * 172.0, z_lo, top + 42.0, run, 12.0)
            # handrail: posts on the cheek plus a steel top rail following the slope
            f.box(f"{tag}_hrail_post", "steel", lx, s * 166.0, top + 42.0, top + 132.0, 6.0, 6.0)
    slope = math.degrees(math.atan2(drop, n * run))
    for s in (1.0, -1.0):
        ln = math.hypot(n * run, drop)
        f.boxc(f"{tag}_hrail", "steel", boundary + n * run / 2.0, s * 166.0,
               (z_hi + z_lo) / 2.0 + 132.0, ln, 6.0, 6.0, pitch=-slope)


def build_shell(f, tag, plan):
    """Foundations, stepped slabs and paver decks, riser walls, tier stairs, rails, parapet."""
    zt, zm, zf = plan["zt"], plan["zm"], plan["zf"]
    decks = (zt, zm, zf)
    # Foundation walls run 10 cm behind the plinth faces (the ashlar laps into the
    # plinth and stands proud of it), so no two faces are coplanar.
    f.box(f"{tag}_found_front", "stone", LX1 - 70.0, 0.0, plan["band_min"][2] - FOUND_BELOW, zf - 5.0, 120.0,
          2 * LYH + 240.0)
    f.box(f"{tag}_found_back", "stone", LX0 + 70.0, 0.0, plan["band_min"][0] - FOUND_BELOW, zt - 5.0, 120.0,
          2 * LYH + 240.0)
    side_runs = ((-1140.0, -400.0), (-400.0, 400.0), (400.0, 1140.0))
    for k, (lx0, lx1) in enumerate(side_runs):
        for s in (1.0, -1.0):
            f.box(f"{tag}_found_side", "stone", (lx0 + lx1) / 2.0, s * (LYH - 70.0),
                  plan["band_min"][k] - FOUND_BELOW, decks[k] - 5.0, lx1 - lx0, 120.0)
    for k, (lx0, lx1) in enumerate(TIER_EDGES):
        # The upper slabs stop 20 cm short of their front edge, where the riser wall
        # stands, so no two visible faces are coplanar at the tier boundary. The mid
        # tier leaves a shaft for the pool basin (the plinth and cap run under its walls).
        lx1e = lx1 - 20.0 if k < 2 else lx1
        hole = (POOL["cx"] - 300.0, POOL["cx"] + 300.0, 270.0) if k == 1 else None
        deck_slabs(f, f"{tag}_t{k}", lx0, lx1e, decks[k],
                   plan["zlo"] if k == 2 else plan["band_min"][k] - FOUND_BELOW, hole=hole)
    n_ash = ashlar_face(f, tag + "_ashf", "x", LX1, 1.0, -LYH, LYH, plan["band_min"][2] - FOUND_BELOW, zf - 30.0)
    for s in (1.0, -1.0):
        n_ash += ashlar_face(f, tag + "_ashs", "y", s * LYH, s, LX0, LX1,
                             plan["band_min"][0] - FOUND_BELOW, zt - 30.0)
    bump("ashlar blocks", n_ash)
    # Riser walls between tiers, stopped at the central stair aisle; tops under the pavers.
    for (boundary, z_hi, z_lo) in ((-400.0, zt, zm), (400.0, zm, zf)):
        for s in (1.0, -1.0):
            lo = AISLE if s > 0 else -LYH
            hi = LYH if s > 0 else -AISLE
            f.box(f"{tag}_riser", "stone", boundary - 10.0, (lo + hi) / 2.0, z_lo, z_hi - 5.0, 20.0, hi - lo)
    stairs(f, tag + "_st_ab", -400.0, zt, zm)
    stairs(f, tag + "_st_bc", 400.0, zm, zf)
    # Glass rails: the low deck's front edge in two runs, leaving the central stair
    # aisle open for the cove stair; both side edges per tier (stepped with the decks).
    glass_rail_along_y(f, tag + "_rail_front_n", LX1 - 12.0, AISLE, LYH - 16.0, zf)
    glass_rail_along_y(f, tag + "_rail_front_s", LX1 - 12.0, -LYH + 16.0, -AISLE, zf)
    # side rails stop at the slab edges (the upper slabs end 20 cm short), so every
    # post stands on pavers, never past the edge over a riser.
    side_rail_runs = ((-1176.0, -420.0), (-380.0, 380.0), (420.0, 1186.0))
    for k, (lx0, lx1) in enumerate(side_rail_runs):
        for s in (1.0, -1.0):
            glass_rail_along_x(f, f"{tag}_rail_side{k}", lx0, lx1, s * (LYH - 12.0), decks[k])
    # Back parapet with a gate gap at the aisle, lit gate piers flanking it.
    for s in (1.0, -1.0):
        ly0, ly1 = (AISLE, LYH - 14.0) if s > 0 else (-(LYH - 14.0), -AISLE)
        f.box(f"{tag}_par_back", "stone", LX0 + 12.0, (ly0 + ly1) / 2.0, zt, zt + 55.0, 24.0, ly1 - ly0)
        f.box(f"{tag}_parcap_back", "limestone", LX0 + 12.0, (ly0 + ly1) / 2.0, zt + 55.0, zt + 63.0, 32.0, ly1 - ly0)
        f.box(f"{tag}_pier", "stone", LX0 + 32.0, s * 250.0, zt, zt + 190.0, 60.0, 60.0)
        f.box(f"{tag}_piercap", "bulb", LX0 + 32.0, s * 250.0, zt + 190.0, zt + 200.0, 64.0, 64.0)


# ------------------------------------------------------------------ furniture
def pergola(f, tag, cx, cy, w, d, ztop):
    """Four dark posts, perimeter beams and open slats over a w x d area; warm strip under the front beam."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", cx + sx * w / 2.0, cy + sy * d / 2.0, ztop, ztop + 280.0, 14.0, 14.0)
    f.box(f"{tag}_beam_f", "blackmetal", cx + w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_b", "blackmetal", cx - w / 2.0, cy, ztop + 280.0, ztop + 296.0, 12.0, d + 20.0)
    f.box(f"{tag}_beam_l", "blackmetal", cx, cy + d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    f.box(f"{tag}_beam_r", "blackmetal", cx, cy - d / 2.0, ztop + 280.0, ztop + 296.0, w - 12.0, 12.0)
    x = cx - w / 2.0
    while x <= cx + w / 2.0:
        f.box(f"{tag}_slat", "darkmetal", x + 4.5, cy, ztop + 296.0, ztop + 304.0, 9.0, d + 20.0)
        x += 42.0
    f.box(f"{tag}_strip", "bulb", cx + w / 2.0, cy, ztop + 272.0, ztop + 279.0, 6.0, d - 40.0)


def sofa(f, tag, lx, ly, ztop, yaw=0.0):
    """A two-seat lounge sofa with cream cushions and a navy pillow, facing local +x turned yaw."""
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
    f.box(f"{tag}_top", "stonelight", lx, ly, ztop + 38.0, ztop + 44.0, 60.0, 110.0)
    for sx in (-22.0, 22.0):
        for sy in (-45.0, 45.0):
            f.box(f"{tag}_leg", "blackmetal", lx + sx, ly + sy, ztop, ztop + 38.0, 5.0, 5.0)


def lounger(f, tag, lx, ly, ztop, yaw=0.0, mk="cream"):
    """A sun lounger facing local +x turned yaw, with a raised backrest and a folded towel."""
    g = f.sub(lx, ly, yaw)
    g.box(f"{tag}_frame", "blackmetal", 0.0, 0.0, ztop + 18.0, ztop + 30.0, 190.0, 70.0)
    for dx in (-80.0, 80.0):
        for dy in (-30.0, 30.0):
            g.box(f"{tag}_leg", "blackmetal", dx, dy, ztop, ztop + 18.0, 4.0, 4.0)
    g.box(f"{tag}_cushion", mk, 25.0, 0.0, ztop + 30.0, ztop + 38.0, 130.0, 64.0)
    g.boxc(f"{tag}_back", mk, -62.0, 0.0, ztop + 52.0, 60.0, 64.0, 8.0, pitch=-40.0)
    g.rod(f"{tag}_hinge", "blackmetal", -35.0, 0.0, ztop + 40.0, 70.0, 3.0, roll=90.0)
    g.box(f"{tag}_towel", "teal", 55.0, 0.0, ztop + 38.0, ztop + 41.0, 70.0, 50.0)
    bump("loungers")


def side_table(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 6.0, 14.0)
    f.cyl(f"{tag}_stem", "blackmetal", lx, ly, ztop + 6.0, ztop + 42.0, 3.0)
    f.cyl(f"{tag}_top", "stonelight", lx, ly, ztop + 42.0, ztop + 46.0, 22.0)
    bump("side tables")


def umbrella(f, tag, lx, ly, ztop, mk):
    """A round poolside umbrella: weighted base, steel pole, hub and finial, eight drooping panels."""
    f.cyl(f"{tag}_base", "black", lx, ly, ztop, ztop + 8.0, 22.0)
    f.cyl(f"{tag}_pole", "steel", lx, ly, ztop + 8.0, ztop + 250.0, 2.5)
    f.cyl(f"{tag}_hub", "steel", lx, ly, ztop + 238.0, ztop + 252.0, 6.0)
    f.cyl(f"{tag}_finial", "steel", lx, ly, ztop + 248.0, ztop + 262.0, 4.0)
    for k in range(8):
        a = k * 45.0
        cx, cy = rel(lx, ly, a, 62.0, 0.0)
        f.boxc(f"{tag}_panel", mk, cx, cy, ztop + 232.0, 130.0, 100.0, 2.0, yaw=a, pitch=-16.0)
    bump("umbrellas")


def bollard(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_body", "black", lx, ly, ztop - 1.0, ztop + 70.0, 9.0)
    f.cyl(f"{tag}_glow", "bulb", lx, ly, ztop + 70.0, ztop + 84.0, 9.0)
    f.cyl(f"{tag}_cap", "black", lx, ly, ztop + 84.0, ztop + 90.0, 10.0)
    bump("bollards")


def palm_planter(f, tag, lx, ly, ztop):
    """A palm in the lathe-turned round planter scaled to r 95, soil under the rim."""
    rs = 95.0 / 61.0
    f.mesh(tag + "_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + 72.0, ztop + 76.0, 87.0)
    f.palm(tag + "_palm", lx, ly, ztop + 74.0, 0.85, yaw=float((int(lx * 3) + int(ly * 7)) % 360))


def shrub_planter(f, tag, lx, ly, ztop, big=False):
    """One real SM_ext_shrub in the round planter, soil just under the rim."""
    r = 85.0 if big else 58.0
    rs = r / 61.0
    rim = 50.0 * rs
    f.mesh(tag + "_pot", ROUND_PLANTER, "planter", lx, ly, ztop, rs, rs, rs)
    f.cyl(f"{tag}_soil", "soil", lx, ly, ztop + rim - 6.0, ztop + rim - 2.0, r - 10.0)
    f.shrub(f"{tag}_shrub", lx, ly, ztop + rim - 6.0, 1.02 if big else 0.78)
    bump("planters")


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


def telescope(f, tag, lx, ly, ztop):
    f.cyl(f"{tag}_foot", "blackmetal", lx, ly, ztop, ztop + 8.0, 24.0)
    f.cyl(f"{tag}_post", "blackmetal", lx, ly, ztop + 8.0, ztop + 142.0, 4.0)
    f.rod(f"{tag}_tube", "brass", lx, ly, ztop + 140.0, 70.0, 9.0, pitch=32.0)


# ------------------------------------------------------------------ top deck: DJ booth, dance floor, bar
def build_dj(f, tag, zt):
    """DJ booth against the back parapet: platform, counter with decks, speaker stacks, canopy, light bar."""
    cx, cy = -980.0, -450.0
    f.box(f"{tag}_dj_plat", "darkstone", cx, cy, zt, zt + 18.0, 420.0, 560.0)
    f.box(f"{tag}_dj_counter", "blackmetal", cx + 120.0, cy, zt + 18.0, zt + 118.0, 70.0, 420.0)
    f.box(f"{tag}_dj_top", "stonelight", cx + 120.0, cy, zt + 118.0, zt + 126.0, 90.0, 440.0)
    f.box(f"{tag}_dj_strip", "bulb", cx + 158.0, cy, zt + 40.0, zt + 46.0, 6.0, 380.0)
    for dy in (-110.0, 110.0):
        f.cyl(f"{tag}_dj_deck", "black", cx + 120.0, cy + dy, zt + 126.0, zt + 134.0, 26.0)
        f.cyl(f"{tag}_dj_label", "coollight", cx + 120.0, cy + dy, zt + 134.0, zt + 136.0, 8.0)
    f.box(f"{tag}_dj_mixer", "darkmetal", cx + 120.0, cy, zt + 126.0, zt + 140.0, 40.0, 90.0)
    for s in (1.0, -1.0):
        # speaker stacks on stands, flanking the booth, turned slightly toward the dance floor
        g = f.sub(cx + 60.0, cy + s * 330.0, -s * 12.0)
        g.box(f"{tag}_spk_stand", "blackmetal", 0.0, 0.0, zt + 18.0, zt + 110.0, 50.0, 50.0)
        g.box(f"{tag}_spk_lo", "black", 0.0, 0.0, zt + 110.0, zt + 220.0, 90.0, 70.0)
        g.box(f"{tag}_spk_hi", "black", 0.0, 0.0, zt + 220.0, zt + 300.0, 80.0, 62.0)
        g.cyl(f"{tag}_spk_cone", "darkmetal", 44.0, 0.0, zt + 150.0, zt + 180.0, 22.0)
        g.cyl(f"{tag}_spk_horn", "darkmetal", 41.0, 0.0, zt + 246.0, zt + 268.0, 14.0)
    # canopy posts stand on the DJ platform (which ends 10 cm inside the deck edge)
    pergola(f, tag + "_djcan", cx, cy, 400.0, 620.0, zt + 18.0)
    # light bar hung under the canopy's front beam: drop rods, a truss rod and four
    # cool lenses facing the dance floor
    for dy in (-200.0, 0.0, 200.0):
        f.cyl(f"{tag}_hangrod", "blackmetal", cx + 200.0, cy + dy, zt + 290.0, zt + 298.0, 2.5)
    f.rod(f"{tag}_lightbar", "blackmetal", cx + 200.0, cy, zt + 284.0, 480.0, 5.0, roll=90.0)
    for dy in (-180.0, -60.0, 60.0, 180.0):
        f.box(f"{tag}_parcan", "blackmetal", cx + 200.0, cy + dy, zt + 252.0, zt + 284.0, 18.0, 18.0)
        f.box(f"{tag}_parlens", "coollight", cx + 209.0, cy + dy, zt + 258.0, zt + 278.0, 4.0, 12.0)
    bump("DJ booths")


def build_dance_floor(f, tag, zt):
    """Dark dance floor with glow edges and corner uplights, right of the DJ booth."""
    cx, cy = -750.0, 450.0
    f.box(f"{tag}_floor", "darkstone", cx, cy, zt, zt + 8.0, 480.0, 480.0)
    f.box(f"{tag}_edge_n", "glow", cx, cy + 244.0, zt + 8.0, zt + 12.0, 488.0, 8.0)
    f.box(f"{tag}_edge_s", "glow", cx, cy - 244.0, zt + 8.0, zt + 12.0, 488.0, 8.0)
    f.box(f"{tag}_edge_e", "glow", cx + 244.0, cy, zt + 8.0, zt + 12.0, 8.0, 488.0)
    f.box(f"{tag}_edge_w", "glow", cx - 244.0, cy, zt + 8.0, zt + 12.0, 8.0, 488.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_uplight", "coollight", cx + sx * 270.0, cy + sy * 270.0, zt, zt + 10.0, 24.0, 24.0)
    bump("dance floors")


def build_top_bar(f, tag, zt):
    """Bar on the top deck's right side: counter, stools, back panel with lit bottle shelves."""
    cx, cy = -850.0, 1050.0
    f.box(f"{tag}_counter", "blackmetal", cx, cy - 150.0, zt, zt + 104.0, 90.0, 300.0)
    f.box(f"{tag}_ctop", "stonelight", cx, cy - 150.0, zt + 104.0, zt + 112.0, 104.0, 316.0)
    f.box(f"{tag}_cstrip", "bulb", cx + 47.0, cy - 150.0, zt + 20.0, zt + 26.0, 6.0, 260.0)
    for i, dy in enumerate((-260.0, -150.0, -40.0)):
        f.cyl(f"{tag}_stool_seat", "cream", cx + 120.0, cy + dy, zt + 72.0, zt + 80.0, 21.0)
        f.cyl(f"{tag}_stool_post", "blackmetal", cx + 120.0, cy + dy, zt + 8.0, zt + 72.0, 3.5)
        f.cyl(f"{tag}_stool_foot", "blackmetal", cx + 120.0, cy + dy, zt, zt + 8.0, 20.0)
    # back bar panel with two lit shelves of necked bottles and a glow strip
    f.box(f"{tag}_bb_panel", "darkstone", cx - 130.0, cy - 150.0, zt, zt + 230.0, 8.0, 340.0)
    for z in (zt + 90.0, zt + 150.0):
        f.box(f"{tag}_bb_shelf", "stonelight", cx - 106.0, cy - 150.0, z, z + 5.0, 40.0, 300.0)
        f.box(f"{tag}_bb_strip", "bulb", cx - 89.0, cy - 150.0, z - 6.0, z, 4.0, 260.0)
        for j in range(6):
            ly = cy - 270.0 + j * 48.0
            f.cyl(f"{tag}_bottle", "bottle", cx - 106.0, ly, z + 5.0, z + 32.0, 5.0)
            f.cyl(f"{tag}_neck", "bottle", cx - 106.0, ly, z + 32.0, z + 40.0, 2.0)
    f.box(f"{tag}_bb_glow", "glow", cx - 126.0, cy - 150.0, zt + 218.0, zt + 224.0, 8.0, 340.0)
    bump("top bars")


# ------------------------------------------------------------------ mid deck: pool and cabanas
def build_pool(f, tag, zm):
    """The club pool: tiled basin, water slab, submerged steps and bench, coping, glass front edge."""
    cx, cy, sx, sy = POOL["cx"], POOL["cy"], POOL["sx"], POOL["sy"]
    fx, fy = sx / 2.0, sy / 2.0
    # basin floor laps onto the deck strips round the shaft so the basin is sealed
    f.box(f"{tag}_basin_floor", "stonelight", cx, cy, zm + POOL_FLOOR - 25.0, zm + POOL_FLOOR, 632.0, 572.0)
    f.box(f"{tag}_basin_wall_bk", "stonelight", cx - fx, cy, zm + POOL_FLOOR - 25.0, zm - 2.0, 14.0, sy)
    for s in (1.0, -1.0):
        f.box(f"{tag}_basin_wall_sd", "stonelight", cx, cy + s * (fy - 7.0), zm + POOL_FLOOR - 25.0, zm - 2.0,
              sx - 14.0, 14.0)
    # water slab over the pale floor so steps and lights read through it
    f.box(f"{tag}_pool_water", "water", cx + 7.0, cy, zm + POOL_WBOT, zm + POOL_WTOP, sx - 14.0, sy - 14.0)
    # dark wet bands centred on the inside faces, crossing the waterline
    f.box(f"{tag}_wet_bk", "darkstone", cx - fx + 7.0, cy, zm - 30.0, zm - 14.0, 2.0, sy - 16.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_wet_sd", "darkstone", cx, cy + s * (fy - 14.0), zm - 30.0, zm - 14.0, sx - 16.0, 2.0)
    # glass front edge: frameless panel in place of the front wall, steel shoe and top clamp
    f.box(f"{tag}_inf_glass", "glass", cx + fx, cy, zm + POOL_FLOOR - 25.0, zm - 8.0, 8.0, sy - 14.0)
    f.box(f"{tag}_inf_shoe", "steel", cx + fx, cy, zm - 36.0, zm - 24.0, 16.0, sy - 14.0)
    f.box(f"{tag}_inf_clamp", "steel", cx + fx, cy, zm - 12.0, zm - 8.0, 16.0, sy - 14.0)
    # coping on the back and sides, butted at the corners, 6 cm proud of the pavers
    f.box(f"{tag}_coping_bk", "limestone", cx - fx - 6.0, cy, zm - 2.0, zm + 6.0, 80.0, sy + 80.0)
    for s in (1.0, -1.0):
        f.box(f"{tag}_coping_sd", "limestone", cx + 17.0, cy + s * (fy + 3.0), zm - 2.0, zm + 6.0, 586.0, 80.0)
    # submerged entry steps off the back wall and a bench ledge along the north side
    for k, top in enumerate((-20.0, -54.0, -88.0, -122.0)):
        f.box(f"{tag}_pool_step", "stonelight", cx - fx + 24.0 + k * 36.0, cy, zm + POOL_FLOOR, zm + top, 36.0, 300.0)
    f.box(f"{tag}_pool_ledge", "stonelight", cx - 60.0, cy + fy - 160.0, zm + POOL_FLOOR, zm - 52.0, 380.0, 120.0)
    # underwater lights: back-wall lenses clear of steps and ledge, side-wall lenses, floor uplights
    for ly in (-120.0, 180.0):
        f.box(f"{tag}_uw_rim", "steel", cx - fx + 7.0, cy + ly, zm - 74.0, zm - 62.0, 6.0, 36.0)
        f.box(f"{tag}_uw_lens", "coollight", cx - fx + 8.0, cy + ly, zm - 71.0, zm - 65.0, 8.0, 28.0)
    for s in (1.0, -1.0):
        for lx in (-150.0, 100.0):
            f.box(f"{tag}_uw_rim", "steel", cx + lx, cy + s * (fy - 14.0), zm - 74.0, zm - 62.0, 36.0, 6.0)
            f.box(f"{tag}_uw_lens", "coollight", cx + lx, cy + s * (fy - 15.0), zm - 71.0, zm - 65.0, 28.0, 8.0)
    for lx in (0.0, 180.0):
        for ly in (-180.0, -30.0):
            f.cyl(f"{tag}_uw_floor", "coollight", cx + lx, cy + ly, zm + POOL_FLOOR, zm + POOL_FLOOR + 2.0, 10.0)
    bump("underwater lights", 2 + 4 + 4)
    # steel ladder on the south side wall near the front
    for lx in (120.0, 200.0):
        f.cyl(f"{tag}_ladder_rail", "steel", cx + lx, cy - fy + 28.0, zm + POOL_FLOOR - 1.0, zm + 78.0, 2.6)
        f.rod(f"{tag}_ladder_grab", "steel", cx + lx, cy - fy + 69.0, zm + 78.0, 86.0, 2.6, roll=90.0)
        f.cyl(f"{tag}_ladder_post", "steel", cx + lx, cy - fy + 112.0, zm, zm + 78.0, 2.6)
    for z in (-112.0, -77.0, -42.0):
        f.rod(f"{tag}_ladder_rung", "steel", cx + 160.0, cy - fy + 28.0, zm + z, 80.0, 2.0, pitch=90.0)
    bump("pools")


def cabana(f, tag, lx, ly, ztop, mk_roof="cream"):
    """A curtained cabana: four posts, fabric roof with a glow strip, back and side curtains, daybed."""
    hw, hd = 140.0, 140.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_post", "blackmetal", lx + sx * hw, ly + sy * hd, ztop, ztop + 250.0, 12.0, 12.0)
    f.box(f"{tag}_roof", mk_roof, lx, ly, ztop + 250.0, ztop + 262.0, 2 * hw + 40.0, 2 * hd + 40.0)
    f.box(f"{tag}_rooftrim", "darkmetal", lx, ly + hd + 16.0, ztop + 250.0, ztop + 262.0, 2 * hw + 40.0, 8.0)
    f.box(f"{tag}_rooftrim_b", "darkmetal", lx, ly - hd - 16.0, ztop + 250.0, ztop + 262.0, 2 * hw + 40.0, 8.0)
    f.box(f"{tag}_strip", "bulb", lx, ly, ztop + 242.0, ztop + 249.0, 2 * hw - 60.0, 6.0)
    # curtains: back wall full, sides half-drawn so the daybed shows
    f.box(f"{tag}_curtain_bk", "navy", lx - hw + 4.0, ly, ztop + 60.0, ztop + 250.0, 6.0, 2 * hd - 20.0)
    f.box(f"{tag}_curtain_sd", "navy", lx, ly + hd - 4.0, ztop + 60.0, ztop + 250.0, hw - 20.0, 6.0)
    f.box(f"{tag}_curtain_sd2", "navy", lx + 40.0, ly - hd + 4.0, ztop + 120.0, ztop + 250.0, hw - 100.0, 6.0)
    # daybed: base, mattress, pillows, folded throw
    f.box(f"{tag}_bed_base", "blackmetal", lx + 10.0, ly, ztop, ztop + 40.0, 200.0, 220.0)
    f.box(f"{tag}_bed_top", "cream", lx + 10.0, ly, ztop + 40.0, ztop + 58.0, 192.0, 212.0)
    for dy in (-55.0, 55.0):
        f.box(f"{tag}_pillow", "teal", lx - 60.0, ly + dy, ztop + 58.0, ztop + 82.0, 40.0, 70.0)
    f.box(f"{tag}_throw", "navy", lx + 50.0, ly, ztop + 58.0, ztop + 64.0, 60.0, 150.0)
    bump("cabanas")


def build_mid_deck(f, tag, zm):
    """Pool on the left, two curtained cabanas on the right, loungers between them."""
    build_pool(f, tag + "_pool", zm)
    cabana(f, tag + "_cab_a", 0.0, 830.0, zm)
    cabana(f, tag + "_cab_b", 0.0, 1180.0, zm, mk_roof="teal")
    # loungers face the pool and the view, clear of the cabanas; side table and umbrella with them
    lounger(f, tag + "_lg0", -50.0, 300.0, zm, mk="cream")
    lounger(f, tag + "_lg1", -50.0, 520.0, zm, mk="navy")
    side_table(f, tag + "_st1", -50.0, 410.0, zm)
    umbrella(f, tag + "_umb1", -180.0, 410.0, zm, "cream")
    shrub_planter(f, tag + "_pm_pool", -320.0, -1050.0, zm)
    palm_planter(f, tag + "_pp_pool", -320.0, 1280.0, zm)


# ------------------------------------------------------------------ low deck: fire lounge, sign, cove stair
def build_fire_table(f, tag, lx, ly, ztop):
    """A low stone fire table: steel rim, glowing ember bed with dark logs, two sofas across it."""
    f.box(f"{tag}_base", "darkstone", lx, ly, ztop, ztop + 52.0, 95.0, 170.0)
    f.box(f"{tag}_rim_f", "steel", lx + 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_b", "steel", lx - 44.0, ly, ztop + 52.0, ztop + 60.0, 8.0, 176.0)
    f.box(f"{tag}_rim_l", "steel", lx, ly + 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_rim_r", "steel", lx, ly - 84.0, ztop + 52.0, ztop + 60.0, 80.0, 8.0)
    f.box(f"{tag}_embers", "bulb", lx, ly, ztop + 50.0, ztop + 56.0, 72.0, 148.0)
    for k in (-1.0, 0.0, 1.0):
        f.rod(f"{tag}_log", "darkstone", lx + k * 14.0, ly, ztop + 60.0, 120.0, 6.0, roll=90.0)
    sofa(f, tag + "_sofa_w", lx - 150.0, ly, ztop)
    sofa(f, tag + "_sofa_e", lx + 150.0, ly, ztop, yaw=180.0)


def build_low_deck(f, tag, zf, name):
    """Fire lounge left of the aisle, view loungers and telescope right, water-facing sign."""
    build_fire_table(f, tag + "_fire", 800.0, -700.0, zf)
    for i, ly in enumerate((350.0, 620.0, 890.0)):
        lounger(f, f"{tag}_vl{i}", 800.0, ly, zf)
    side_table(f, tag + "_st1", 800.0, 485.0, zf)
    side_table(f, tag + "_st2", 800.0, 755.0, zf)
    umbrella(f, tag + "_umb2", 930.0, 620.0, zf, "navy")
    telescope(f, tag + "_scope", 1050.0, 1180.0, zf)
    shrub_planter(f, tag + "_pf_l", 600.0, -1250.0, zf)
    shrub_planter(f, tag + "_pf_r", 600.0, 1250.0, zf, big=True)
    # sign: a stone blade wall just inside the front rail, lit name facing out over the cove
    f.box(f"{tag}_signwall", "stone", LX1 - 40.0, -1000.0, zf, zf + 230.0, 20.0, 520.0)
    f.text(f"{tag}_sign", name, LX1 - 26.0, -1000.0, zf + 135.0, 38.0, (255, 214, 160))


def build_cove_stair(f, tag, plan):
    """Stone stair from the low deck down past the front rail to a railed cove landing with a swim ladder."""
    zf = plan["zf"]
    line = plan["stair"]
    cove = plan["cove"]
    n, riser, run, x0 = cove["n"], cove["riser"], cove["run"], cove["x0"]
    for i in range(n):
        top = zf - (i + 1) * riser
        lx = x0 + (i + 0.5) * run
        # side piers stand into the slope (or the shore water) under each tread;
        # taller pairs stand wider and get steel trestle ties between them
        _, zc = line[min(len(line) - 1, int(i * len(line) / n))]
        pier_base = (zc - 80.0) if dry(zc) else (WATER_Z - 50.0)
        h = (top - 6.0) - pier_base
        pw = min(90.0, 36.0 + max(0.0, h) / 25.0)
        for s in (1.0, -1.0):
            f.box(f"{tag}_pier", "stone", lx, s * 150.0, pier_base, top - 6.0, run - 4.0, pw)
        f.box(f"{tag}_tread", "stonelight", lx, 0.0, top - 6.0, top, run - 2.0, 300.0)
        if h > 350.0:
            k = 1
            while k * 300.0 < h - 100.0:
                zy = pier_base + k * 300.0
                f.box(f"{tag}_tie", "darkmetal", lx, 0.0, zy - 6.0, zy + 6.0, 16.0, 300.0 - pw)
                k += 1
        for s in (1.0, -1.0):
            f.box(f"{tag}_srail_post", "steel", lx, s * 156.0, top, top + 100.0, 6.0, 6.0)
    slope = math.degrees(math.atan2(cove["drop"], n * run))
    for s in (1.0, -1.0):
        ln = math.hypot(n * run, cove["drop"])
        f.boxc(f"{tag}_srail", "steel", x0 + n * run / 2.0, s * 156.0,
               zf - cove["drop"] / 2.0 + 100.0, ln, 6.0, 6.0, pitch=-slope)
    # cove landing: stone slab on pier pairs with ties, glass rails on three sides
    endlx, endlvl = cove["endlx"], cove["endlvl"]
    _, zend = line[-1]
    land_base = (zend - 80.0) if dry(zend) else (WATER_Z - 50.0)
    lh = (endlvl - 5.0) - land_base
    lpw = min(90.0, 40.0 + max(0.0, lh) / 25.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box(f"{tag}_land_pier", "stone", endlx + sx * 100.0, sy * 120.0, land_base, endlvl - 5.0, 40.0, lpw)
    if lh > 350.0:
        k = 1
        while k * 300.0 < lh - 100.0:
            zy = land_base + k * 300.0
            for sx in (-1.0, 1.0):
                f.box(f"{tag}_land_tie", "darkmetal", endlx + sx * 100.0, 0.0, zy - 6.0, zy + 6.0, 16.0, 240.0 - lpw)
            k += 1
    f.box(f"{tag}_land_slab", "stone", endlx, 0.0, endlvl - 35.0, endlvl - 5.0, 320.0, 320.0)
    f.box(f"{tag}_land_pave", "stonelight", endlx, 0.0, endlvl - 5.0, endlvl, 310.0, 310.0)
    glass_rail_along_x(f, tag + "_land_rail_n", endlx - 150.0, endlx + 150.0, 148.0, endlvl)
    glass_rail_along_x(f, tag + "_land_rail_s", endlx - 150.0, endlx + 150.0, -148.0, endlvl)
    glass_rail_along_y(f, tag + "_land_rail_e", endlx + 149.0, -148.0, 148.0, endlvl)
    # swim ladder edge-mounted on the landing's front, outside the glass, down toward the water
    for ly in (-30.0, 30.0):
        f.cyl(f"{tag}_swim_rail", "steel", endlx + 158.0, ly, endlvl - 380.0, endlvl + 80.0, 2.6)
    for z in (-320.0, -240.0, -160.0, -80.0):
        f.rod(f"{tag}_swim_rung", "steel", endlx + 158.0, 0.0, endlvl + z, 60.0, 2.0, roll=90.0)
    bump("cove stairs")


def build_club(b, cand_tag, plan, name):
    """Queue one whole cliff beach club for a passed candidate. Nothing spawns until Batch.flush()."""
    f = Frame(b, plan["x"], plan["y"], plan["yaw"])
    zt, zm, zf = plan["zt"], plan["zm"], plan["zf"]
    build_shell(f, cand_tag, plan)
    build_dj(f, cand_tag + "_dj", zt)
    build_dance_floor(f, cand_tag + "_dance", zt)
    build_top_bar(f, cand_tag + "_tbar", zt)
    # top-deck dressing: gate sign facing the entry path, festoon loop, corner planting
    f.box(f"{cand_tag}_gate_signwall", "stone", LX0 + 40.0, 800.0, zt, zt + 200.0, 20.0, 460.0)
    f.text(f"{cand_tag}_gate_sign", name, LX0 + 26.0, 800.0, zt + 118.0, 34.0, (255, 214, 160), yaw=180.0)
    # festoon loop east of the DJ canopy (which fills the back-west corner), strung
    # over the dance floor's west edge and the deck
    festoon(f, cand_tag + "_fest_top", [(-700.0, -1250.0), (-700.0, 1250.0), (-100.0, 1250.0), (-100.0, -1250.0)], zt)
    shrub_planter(f, cand_tag + "_pt_l", -1050.0, -1150.0, zt, big=True)
    palm_planter(f, cand_tag + "_pt_r", -1050.0, 1150.0, zt)
    build_mid_deck(f, cand_tag + "_mid", zm)
    festoon(f, cand_tag + "_fest_pool", [(-300.0, -1250.0), (-300.0, 1250.0), (300.0, 1250.0), (300.0, -1250.0)], zm)
    build_low_deck(f, cand_tag + "_low", zf, name)
    festoon(f, cand_tag + "_fest_low", [(520.0, -1250.0), (520.0, 1250.0), (1100.0, 1250.0), (1100.0, -1250.0)], zf)
    build_cove_stair(f, cand_tag + "_cove", plan)
    # night lights: warm at the DJ booth, the bar and the fire lounge; cool over the pool
    f.light(f"{cand_tag}_dj_light", -980.0, -450.0, zt + 240.0, 1800.0, 2600.0)
    f.light(f"{cand_tag}_bar_light", -850.0, 900.0, zt + 250.0, 1200.0, 2200.0)
    f.light(f"{cand_tag}_pool_light", 0.0, -400.0, zm + 150.0, 600.0, 1800.0, (205, 230, 255))
    f.light(f"{cand_tag}_fire_light", 800.0, -700.0, zf + 150.0, 1200.0, 2000.0, (255, 170, 90))


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # The whole reach sits inside city_clear's bay-water rectangles, so allow_water=True
    # (the par_cliff_bars / par_cliff_pools precedent). Sites still need dry traced
    # ground at every deck sample and a real cliff drop; see evaluate().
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
    cands = bay_candidates()
    log(f"candidates: {len(cands)} bay-facing sites (headings every 15 deg x {len(BAY_RADII)} radii, channel excluded)")

    for cand in cands:
        if built >= MAXB:
            break
        plan = evaluate(clear, cand, centres)
        if plan is None:
            continue
        tag = f"c{built:02d}_"
        name = NAMES[built % len(NAMES)]
        hx = math.hypot(LX1 + STAIR_REACH - LX0, 2 * LYH) / 2.0 + 400.0  # rotated footprint box, plus margin
        x0, x1 = plan["x"] - hx, plan["x"] + hx
        y0, y1 = plan["y"] - hx, plan["y"] + hx
        z0, z1 = min(plan["zlo"], plan["cove"]["zbot"]), plan["zt"] + 900.0
        if not clear.is_clear(x0, x1, y0, y1, z0, z1, 50.0, what=f"{tag} {name} cliff club ({cand[3]})"):
            continue
        build_club(b, tag, plan, name)
        clear.claim(x0, x1, y0, y1, z0, z1)
        centres.append((plan["x"], plan["y"]))
        built += 1
        bump("built clubs")
        log(f"built {name} at ({plan['x']:.0f}, {plan['y']:.0f}) facing {plan['yaw']:.0f} deg "
            f"({cand[3]}; decks top/mid/low {plan['zt']:.0f}/{plan['zm']:.0f}/{plan['zf']:.0f}, "
            f"{plan['zf'] - WATER_Z:.0f} cm over the water, {plan['drops']}/3 cliff lines)")

    b.flush()
    log(f"done: {built} cliff beach clubs, {COUNT}")
    if not built:
        log("WARNING: no cliff site passed every check this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_CLIFF_CLUBS DONE")
