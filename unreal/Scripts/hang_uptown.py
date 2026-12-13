"""hang_uptown: Uptown luxury street hangouts, Rodeo Drive feel (job 272 of the office swarm).

SWARM.md row 272, word for word:
"Hangout layer (add-only): Uptown luxury street (Rodeo Drive): palm-lined boutique patios, a champagne bar,
awning cafes, valet stands with lux cars."

SWARM.md, "Hangout layer (265-289, Dec 13)", word for word (the parts that bind this job):
- "Additions only. Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find space
  with city_clear.Clearance(own_prefix="<prefix>"): empty lots, plaza edges, wide sidewalks (keep at least 3 m of
  clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line and the
  River Walk walkways. A district with no room logs that and ends cleanly."
- "Each place is somewhere you'd want to sit and talk: seating clusters (lounge sofas, bar stools at a counter,
  dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
  shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit
  name sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine
  cubes, no people, no real brands, no browns on facades."
- "Mix the looks by district theme: ... Rodeo Drive (palms, boutique patios) ..."
- "Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or
  skyline view. Log each place and where it went."

What it builds (label prefix hupx_, folder City/Hangout/Uptown, existing materials only, nothing created):
- Eight hangout places in Uptown (outskirts_plan district "north": blocks A/B/C/D x N3/N4/N5), all at street level
  in the 15 m forecourt band between each block's street wall (job 35, onorx_) and the block line, placed only where
  Clearance says the footprint is clear so the 3 m walking lane, doors, lamps, trees and cafe tables stay untouched:
  1. "Bulle d'Or" champagne bar patio (bar + back-bar with lit bottles, stools, pergola, string lights).
  2. "Maison Verlaine" boutique patio (awning, lounge set, planters, blade sign).
  3. "Cafe Orsolin" awning cafe (dining sets, umbrellas, planters, sign).
  4. "Halden Cigar Room" terrace (fire pits, armchairs, back-bar, pergola, lanterns).
  5. "Silverquay Jazz House" patio (small stage, stools, bar counter, string lights).
  6. "Harrow & Finch" valet lounge (valet stand, canopy, red carpet, lounge set, two lux saloons at the kerb).
  7. "Sunset Verre" skyline-view terrace on the east edge facing the Marina and the bay (glass windscreen, loungers).
  8. "Clair de Lune" skyline-view cocktail patio on the east edge (bar + stools facing the view, umbrellas).
- Places 7 and 8 are the two with a water/skyline view (east faces of the A-row blocks, looking over the Paseo to
  the Marina pad and the bay). No rooftop places: job 35's tower roofs carry a lit crown and mast over nearly the
  whole slab, leaving no 12 m x 12 m free roof; the view terraces meet the "roof or view" rule instead.
- Every place has seating, warm light (string bulbs, lanterns, embers; a few small no-shadow point
  lights), shade (pergola/awning/umbrellas), planting (clipped topiary in stone planters) and a lit invented-name
  sign. Whites, creams, glass, black metal, brass; no browns, no people, no real brands.
- Cars: two low luxury saloons parked at the kerb by the valet stand, checked clear of lanes and crossings first.

Rules this script keeps:
- Additions only. Destroys only hupx_* actors at the start; never moves, hides or edits anything else.
- Every footprint is checked with city_clear.Clearance(own_prefix="hupx_") before anything is placed and claimed
  after; blocked or steep spots are skipped and logged. Parts stand on the traced ground under them.
- Stays inside Uptown's blocks (inset from the block line, off job 34's sidewalks and asphalt except the two
  kerb-parked valet cars, clear of crossings, the tram line and stairs).
- Repeated parts are instanced (one ISM actor per part mesh and material).

Run in the live editor (PC session only, after jobs 35, 80 and 87):
    py "Scripts/hang_uptown.py"
Log: hang_uptown.txt next to this script.

Photoreal pass (pass_hang_uptown, Dec 13; edits this script in place, same hupx_ prefix, same
folder City/Hangout/Uptown). Every place stays in the spot the first pass chose; only plainly
wrong detail moves (logged here). No new assets, no new materials, no people, no brands:
  P1 (would break the run or fail Map Check):
  1. lounge_set used material key "candle", which is not in MATS: Batch._put raises KeyError at
     flush, so the whole run failed and nothing was ever placed. The candle glow uses "glow" now.
  2. Coffee table: the black base sat entirely inside the stone top (overlapping solids) and the
     legs stood outside the base. Legs now run 8..38 with the top butt-jointed on them at 38..44.
  3. Fire pit: the ring and inner tops were coplanar at z 46 (flicker). Inner top is 44 now, the
     ember bed mounds to 50.
  4. Planters were solid stone with the soil buried inside and shrubs starting above it. They are
     four walls round a visible soil bed 5 cm below the wall top now, shrubs seated on the soil;
     the cone shrub is three butt-jointed stepped slabs, and the twin-ball stems reach the soil.
  5. Blade-sign posts pierced the panel and the text plane, and size-44 names spilled past the
     220 cm panel. Panel is 400 cm now, posts stand outside it on base plates with tie arms, text
     is size 30 (longest name ~360 cm) 2 cm proud of the face.
  6. The VALET podium text spilled past its 60 cm sign; size 30 -> 18.
  7. The bar foot rail floated 14 cm off the bar front. It sits at 34 now on bracket arms off the
     body, with brass flutes butt-jointed along the bar front.
  8. View-terrace loungers faced sideways (yaw 90); they face the view now (yaw 180, raised back
     inland).
  9. Windscreen posts overlapped the glass and the rail missed them; posts stand 7 cm behind the
     glass with a widened rail covering both. Glass ("glass", covers dark_glass/car_glass) casts
     no shadow now, like the other lit/emissive keys.
  10. The JAZZ NIGHTLY text floated 12 cm off its panel; 3 cm now. The lux roof overlapped the
     glasshouse top and the sill overlapped the body; both butt-jointed now.
  11. Festoon end bulbs floated above the straight wire; every bulb hangs on a socket drop from
     the wire now. Removed the unused MATS key "interior".
  P2 (photoreal bar):
  12. Back-bar end posts, valet canopy lit front edge, awning pole base discs, dining chairs with
      slatted backs on stiles, twin speakers with glow dots flanking the jazz stage, and a bar-
      height cocktail table between the jazz stools.
  Moves logged: loungers rotate in place to face the view; windscreen posts shift 7 cm patio-side
  of the glass; blade-sign posts move out past the wider panel; stage text nudges 9 cm onto its
  panel face. Nothing else moves.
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

P = "hupx_"
FOLDER = "City/Hangout/Uptown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone": [SF + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "paving": [SF + "MI_SF_Paving", "/Game/City/Plazas/M_PLZ_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SF + "MI_SF_Stone"],
    "white": ["/Game/City/Plazas/M_PLZ_White", SF + "MI_SF_PaleStone"],
    "glass": [SF + "MI_SF_Glass"],
    "dark_glass": [TR + "M_Traf_Glass", SF + "MI_SF_Glass"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "green": ["/Game/City/Storefronts/M_SF_AwningGreen", LX + "M_Lifex_UmbSage"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", "/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "bark": ["/Game/Bay/ParkDetail/MI_ParkX_BarkDark", LX + "MI_Lifex_BarkDark"],
    "bulb": [LX + "M_Lifex_BulbWarm"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "soffit": ["/Game/City/RealBuildings/M_RB_DownlightDim", "/Game/Materials/Exterior/M_Ext_BlackMarble"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "backbar": [SF + "MI_SF_DrumGlow", SF + "MI_SF_Panel_restaurant"],
    "bottle": [SF + "MI_SF_Bottle", "/Game/City/Signage/M_SGN_GlowWarm"],
    "blade": ["/Game/City/Signage/M_SGN_Black", LX + "M_Lifex_Black"],
    "carpet": ["/Game/City/RealBuildings/M_RBT_Awning2", LX + "M_Lifex_AwningRed"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "marble": ["/Game/Materials/Exterior/M_Ext_BlackMarble", "/Game/City/Plazas/M_PLZ_Stone"],
    "paint_champagne": [TR + "M_Traf_Paint_champagne"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "car_glass": [TR + "M_Traf_Glass"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux", TR + "M_Traf_Chrome"],
    "head_lamp": [TR + "M_Traf_Head"],
    "tail_lamp": [TR + "M_Traf_Tail"],
}

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

BAND = 1500.0        # job 35's forecourt band: 15 m between the street wall and the block line
CORNER_KEEP = 1200.0  # no module within 12 m of a block corner (crossings and corner pads stay clear)


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    for key, paths in MATS.items():
        for i, path in enumerate(paths):
            if unreal.EditorAssetLibrary.does_asset_exist(path):
                mat = unreal.load_asset(path)
                if mat is not None:
                    M[key] = mat
                    if i:
                        log(f"material {key}: first choice missing, using {path}")
                    break
        else:
            raise RuntimeError(f"no existing material for '{key}' (tried {', '.join(paths)})")
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "uplight", "lantern", "glow", "backbar", "bottle", "soffit", "head_lamp", "tail_lamp",
             "glass")  # "glass" covers glass, dark_glass and car_glass: windscreens and glasshouses read as glass


class Batch:
    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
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
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, self.yaw + yaw, pitch, roll)

    def boxc(self, label, mk, lx, ly, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + zc, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, 0.0, 0.0, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def rect_bounds(cx, cy, w, d, yaw):
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


# ------------------------------------------------------------------ part builders (all in a Frame, z from the frame)
def deck_pad(f, w, d):
    """A pale stone patio pad: a granite base sunk 30 cm so sloped corners never float, paving on top."""
    f.box("pad_base", "granite", 0.0, 0.0, -30.0, 0.0, w + 24.0, d + 24.0)
    f.box("pad", "paving", 0.0, 0.0, 0.0, 6.0, w, d)
    bump("pads")


def lounge_set(f, rng, lx, ly, yaw, rug=True):
    """Two cream sofas facing each other over a stone coffee table, on a dark rug pad."""
    sf = f.sub(lx, ly, yaw)
    if rug:
        sf.box("rug", "marble", 0.0, 0.0, 6.0, 8.0, 420.0, 560.0)
    for sy in (-150.0, 150.0):
        sf.box("sofa_base", "cream", 0.0, sy, 8.0, 48.0, 200.0, 90.0)
        sf.box("sofa_back", "cream", -98.0, sy, 48.0, 108.0, 12.0, 90.0)
        for ex in (-80.0, 80.0):
            sf.box("sofa_arm", "cream", ex, sy, 48.0, 78.0, 14.0, 90.0)
        for cx in (-45.0, 45.0):
            sf.box("sofa_cushion", "green", cx, sy, 48.0, 60.0, 80.0, 84.0)
    sf.box("coffee_top", "table_top", 0.0, 0.0, 38.0, 44.0, 120.0, 60.0)
    for ex in (-40.0, 40.0):
        for ey in (-20.0, 20.0):
            sf.box("coffee_leg", "black", ex, ey, 8.0, 38.0, 4.0, 4.0)
    sf.box("coffee_candle", "glow", 0.0, 0.0, 44.0, 56.0, 14.0, 14.0)
    bump("lounge sets")


def armchair(f, lx, ly, yaw, z0=6.0):
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("chair_seat", "cream", 0.0, 0.0, 36.0, 44.0, 52.0, 52.0)
    cf.box("chair_back", "cream", -25.0, 0.0, 44.0, 92.0, 6.0, 50.0)
    for sy in (-24.0, 24.0):
        cf.box("chair_arm", "black", 0.0, sy, 44.0, 62.0, 48.0, 4.0)
    for dx, dy in ((-20.0, -20.0), (-20.0, 20.0), (20.0, -20.0), (20.0, 20.0)):
        cf.box("chair_leg", "black", dx, dy, 0.0, 36.0, 3.0, 3.0)
    bump("armchairs")


def dining_set(f, rng, lx, ly, yaw, umbrella=True, z0=6.0):
    """A round stone table with four chairs facing it, optionally under a cream umbrella."""
    df = f.sub(lx, ly, yaw, z0)
    df.cyl("table_top", "table_top", 0.0, 0.0, 70.0, 74.0, 55.0)
    df.cyl("table_stem", "black", 0.0, 0.0, 0.0, 70.0, 4.0)
    df.cyl("table_foot", "black", 0.0, 0.0, 0.0, 3.0, 30.0)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-8.0, 8.0)
        cf = df.sub(*rel(0.0, 0.0, a, 92.0, 0.0), yaw=a + 180.0)
        cf.box("dchair_seat", "rattan", 0.0, 0.0, 44.0, 48.0, 44.0, 44.0)
        for dz in (-19.0, 19.0):
            cf.box("dchair_stile", "rattan", -20.0, dz, 48.0, 94.0, 4.0, 4.0)
        for zb0, zb1 in ((58.0, 66.0), (80.0, 88.0)):
            cf.box("dchair_slat", "rattan", -20.0, 0.0, zb0, zb1, 4.0, 42.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("dchair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        df.cyl("umb_pole", "black", 0.0, 0.0, 74.0, 250.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(0.0, 0.0, a, 105.0, 0.0)
            df.boxc("umb_panel", "umbrella", cx, cy, 232.0, 150.0, 220.0, 2.5, yaw=a, pitch=-13.0)
        df.cyl("umb_finial", "brass", 0.0, 0.0, 246.0, 262.0, 4.0)
    bump("dining sets")


def bar_counter(f, lx, ly, yaw, length, z0=6.0):
    """A back-lit bar counter with a stone top, brass foot rail and four stools."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bar_body", "black", 0.0, 0.0, 0.0, 108.0, length, 60.0)
    bf.box("bar_glow", "glow", 0.0, 31.0, 8.0, 100.0, 2.0, length - 20.0)
    nfl = max(3, int(length / 60.0))
    for i in range(nfl):
        fx = -length / 2.0 + 30.0 + (length - 60.0) * i / max(1, nfl - 1)
        bf.box("bar_flute", "brass", fx, 31.0, 12.0, 96.0, 6.0, 2.0)
    bf.box("bar_top", "table_top", 0.0, 0.0, 108.0, 114.0, length + 20.0, 80.0)
    bf.rod("bar_rail", "brass", 0.0, 34.0, 24.0, length - 40.0, 1.8, pitch=90.0)
    nbr = max(2, int(length / 90.0))
    for i in range(nbr):
        bx = -length / 2.0 + 45.0 + (length - 90.0) * i / max(1, nbr - 1)
        bf.box("bar_bracket", "black", bx, 32.0, 14.0, 24.0, 5.0, 8.0)
    n = max(2, int(length / 130.0))
    for i in range(n):
        x = -length / 2.0 + 65.0 + (length - 130.0) * i / max(1, n - 1)
        bf.cyl("stool_seat", "cream", x, 110.0, 74.0, 80.0, 22.0)
        bf.cyl("stool_stem", "black", x, 110.0, 8.0, 74.0, 2.5)
        bf.cyl("stool_foot", "brass", x, 110.0, 8.0, 12.0, 18.0)
    bump("bars")


def back_bar(f, lx, ly, yaw, length, z0=6.0):
    """A back-bar: dark panel, two glass shelves of lit bottles, warm glow strip on top."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("back_panel", "backbar", 0.0, 0.0, 0.0, 250.0, length, 24.0)
    for ex in (-1.0, 1.0):
        bf.box("back_post", "black", ex * (length / 2.0 - 6.0), 0.0, 0.0, 250.0, 12.0, 28.0)
    bf.box("back_top", "glow", 0.0, 0.0, 250.0, 258.0, length, 26.0)
    for z in (90.0, 170.0):
        bf.box("back_shelf", "glass", 0.0, 16.0, z, z + 3.0, length - 30.0, 30.0)
        n = max(3, int((length - 60.0) / 22.0))
        for i in range(n):
            x = -(n - 1) * 11.0 + i * 22.0
            h = 22.0 + ((i * 37) % 14)
            bf.box("back_bottle", "bottle", x, 16.0, z + 3.0, z + 3.0 + h, 7.0, 7.0)
    bump("back-bars")


def fire_pit(f, lx, ly, z0=6.0):
    """A round stone fire pit with dark coals and a warm ember bed, four armchairs round it."""
    ff = f.sub(lx, ly, 0.0, z0)
    ff.cyl("fire_ring", "stone", 0.0, 0.0, 0.0, 46.0, 70.0)
    ff.cyl("fire_inner", "black", 0.0, 0.0, 38.0, 44.0, 56.0)
    ff.cyl("fire_ember", "glow", 0.0, 0.0, 42.0, 50.0, 48.0)
    for k in range(4):
        a = k * 90.0 + 45.0
        armchair(ff, *rel(0.0, 0.0, a, 170.0, 0.0), yaw=a + 180.0, z0=0.0)
    bump("fire pits")


def planter_topiary(f, lx, ly, kind=0, size=1.0, z0=6.0):
    """A carved stone planter with a clipped shrub ball, cone or two-ball stack."""
    pf = f.sub(lx, ly, 0.0, z0)
    s = 80.0 * size
    rim0 = 72.0 * size  # wall top; lip runs rim0..rim0+10, soil 5 cm below the wall top
    pf.box("planter_base", "planter", 0.0, 0.0, -2.0, 12.0, s + 16.0, s + 16.0)
    for sy in (-1.0, 1.0):
        pf.box("planter_wall", "planter", 0.0, sy * (s / 2.0 + 4.0), 12.0, rim0, s + 16.0, 8.0)
        pf.box("planter_lip", "planter", 0.0, sy * (s / 2.0 + 4.0), rim0, rim0 + 10.0, s + 16.0, 8.0)
    for sx in (-1.0, 1.0):
        pf.box("planter_wall", "planter", sx * (s / 2.0 + 4.0), 0.0, 12.0, rim0, 8.0, s)
        pf.box("planter_lip", "planter", sx * (s / 2.0 + 4.0), 0.0, rim0, rim0 + 10.0, 8.0, s)
    pf.box("planter_soil", "soil", 0.0, 0.0, rim0 - 12.0, rim0 - 5.0, s, s)
    if kind == 0:
        pf.ell("topiary", "leaf", 0.0, 0.0, rim0 + 37.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        step = 45.0 * size
        pf.box("topiary_step", "leaf", 0.0, 0.0, rim0 - 5.0, rim0 - 5.0 + step, 88.0 * size, 88.0 * size)
        pf.box("topiary_step", "leaf", 0.0, 0.0, rim0 - 5.0 + step, rim0 - 5.0 + 2.0 * step,
               62.0 * size, 62.0 * size)
        pf.box("topiary_step", "leaf", 0.0, 0.0, rim0 - 5.0 + 2.0 * step, rim0 - 5.0 + 2.9 * step,
               38.0 * size, 38.0 * size)
    else:
        pf.cyl("topiary_stem", "bark", 0.0, 0.0, rim0 - 5.0, rim0 + 90.0 * size, 3.0)
        pf.ell("topiary", "leaf", 0.0, 0.0, rim0 + 29.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        pf.ell("topiary", "leaf", 0.0, 0.0, rim0 + 82.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("planters")


def lantern_post(f, lx, ly, h=420.0, z0=6.0, lit=True):
    """A black lantern post: stepped base, pole, warm glass lantern, cap; optional uplight glow."""
    lf = f.sub(lx, ly, 0.0, z0)
    lf.cyl("lamp_base", "black", 0.0, 0.0, -2.0, 40.0, 16.0)
    lf.cyl("lamp_pole", "black", 0.0, 0.0, 38.0, h - 50.0, 6.0)
    lf.cyl("lamp_collar", "brass", 0.0, 0.0, h - 52.0, h - 44.0, 8.0)
    lf.box("lamp_glass", "lantern", 0.0, 0.0, h - 44.0, h + 16.0, 30.0, 30.0)
    lf.box("lamp_cap", "black", 0.0, 0.0, h + 14.0, h + 44.0, 52.0, 52.0)
    if lit:
        lf.light("lamp", 0.0, 0.0, h - 10.0, 700.0, 800.0)
    bump("lanterns")


def pergola(f, rng, lx, ly, yaw, w, d, lights=True, z0=6.0):
    """A black pergola: four posts, slatted top, warm string bulbs on catenary runs between posts."""
    pf = f.sub(lx, ly, yaw, z0)
    h = 320.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_post", "black", sx * (w / 2.0 - 15.0), sy * (d / 2.0 - 15.0), 0.0, h, 14.0, 14.0)
            pf.box("perg_foot", "stone", sx * (w / 2.0 - 15.0), sy * (d / 2.0 - 15.0), -2.0, 10.0, 40.0, 40.0)
    pf.box("perg_beam", "black", 0.0, d / 2.0 - 15.0, h, h + 16.0, w, 12.0)
    pf.box("perg_beam", "black", 0.0, -d / 2.0 + 15.0, h, h + 16.0, w, 12.0)
    n = max(3, int(w / 90.0))
    for i in range(n):
        x = -w / 2.0 + w * i / (n - 1)
        pf.box("perg_slat", "black", x, 0.0, h + 16.0, h + 22.0, 8.0, d)
    if lights:
        for sy in (-1.0, 1.0):
            y = sy * (d / 2.0 - 15.0)
            m = max(4, int(w / 40.0))
            for i in range(m + 1):
                x = -w / 2.0 + 15.0 + (w - 30.0) * i / m
                sag = 26.0 * math.sin(math.pi * i / m)
                bz = h - 40.0 - sag
                pf.cyl("festoon_drop", "black", x, y, bz + 4.0, h - 30.0, 1.2)
                pf.ell("festoon", "bulb", x, y, bz, 3.2, 3.2, 4.2)
            pf.rod("festoon_wire", "black", 0.0, y, h - 30.0, w - 30.0, 0.8, pitch=90.0)
        pf.light("pergola", 0.0, 0.0, h - 60.0, 900.0, 1100.0)
    bump("pergolas")


def awning(f, lx, ly, length, depth):
    """A cream awning: fabric sloping down toward the street on two brass front poles. length runs along the
    street (local y), depth reaches out toward the street (local x); the frame sits on the pad top."""
    af = f.sub(lx, ly, 0.0)
    af.box("awn_fabric", "cream", depth / 2.0, 0.0, 300.0, 346.0, depth + 30.0, length, pitch=-12.0)
    drop = (depth + 30.0) / 2.0 * 0.208
    for sy in (-1.0, 1.0):
        px, py = lx + depth - 5.0, ly + sy * (length / 2.0 - 20.0)
        f.cyl("awn_base", "black", px, py, 6.0, 10.0, 8.0)
        f.cyl("awn_pole", "brass", px, py, 10.0, 329.0 - drop, 3.0)
    bump("awnings")


def blade_sign(f, name, lx, ly, z0=6.0):
    """A lit sign board facing the street: black blade broad-face out, warm lettering, glow cap, brass posts."""
    sf = f.sub(lx, ly, 0.0, z0)
    for sy in (-1.0, 1.0):
        sf.cyl("sign_base", "black", 0.0, sy * 208.0, 0.0, 6.0, 14.0)
        sf.cyl("sign_post", "brass", 0.0, sy * 208.0, 6.0, 300.0, 3.5)
        sf.box("sign_arm", "brass", 0.0, sy * 204.0, 226.0, 234.0, 6.0, 16.0)
    sf.box("sign_blade", "blade", 0.0, 0.0, 170.0, 290.0, 8.0, 400.0)
    sf.box("sign_cap", "glow", 0.0, 0.0, 290.0, 296.0, 10.0, 404.0)
    sf.text("sign_" + name.lower().replace(" ", "_").replace("'", "")[:24], name, 6.0, 0.0, 230.0, 30.0,
            (255, 214, 170))
    bump("blade signs")


def valet_stand(f, lx, ly, yaw, z0=6.0):
    """A valet podium with a brass rail, umbrella and key cabinet."""
    vf = f.sub(lx, ly, yaw, z0)
    vf.box("valet_body", "black", 0.0, 0.0, 0.0, 110.0, 90.0, 60.0)
    vf.box("valet_top", "table_top", 0.0, 0.0, 110.0, 116.0, 100.0, 70.0)
    vf.box("valet_sign", "glow", 0.0, 31.0, 70.0, 100.0, 2.0, 60.0)
    vf.text("valet_sign", "VALET", 0.0, 33.0, 85.0, 18.0, (255, 214, 170))
    vf.cyl("valet_pole", "black", -30.0, 0.0, 116.0, 250.0, 2.5)
    vf.boxc("valet_umb", "umbrella", -30.0, 0.0, 232.0, 170.0, 200.0, 2.5, pitch=-13.0)
    bump("valet stands")


def lux_car(f, lx, ly, yaw, paint, z0=0.0):
    """A low luxury saloon at the kerb: shaped body, glasshouse, lit lamps, wheels with lux rims."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("car_body", paint, 0.0, 0.0, 22.0, 78.0, 500.0, 192.0)
    cf.box("car_body", paint, 160.0, 0.0, 70.0, 86.0, 160.0, 186.0, pitch=-3.0)
    cf.box("car_body", paint, -190.0, 0.0, 70.0, 90.0, 110.0, 186.0)
    cf.box("car_glass", "car_glass", -25.0, 0.0, 78.0, 128.0, 230.0, 168.0)
    cf.box("car_roof", paint, -35.0, 0.0, 128.0, 142.0, 170.0, 160.0)
    cf.box("car_sill", "black", 0.0, 0.0, 14.0, 22.0, 430.0, 196.0)
    for dx in (-160.0, 158.0):
        for dy in (-84.0, 84.0):
            cf.rod("car_tyre", "tyre", dx, dy, 36.0, 26.0, 36.0, roll=90.0)
            cf.rod("car_rim", "rim", dx, dy + (13.5 if dy > 0 else -13.5), 36.0, 1.5, 24.0, roll=90.0)
    for dy in (-70.0, 70.0):
        cf.box("car_head", "head_lamp", 250.5, dy, 60.0, 72.0, 2.0, 40.0)
        cf.box("car_tail", "tail_lamp", -250.5, dy, 66.0, 76.0, 2.0, 46.0)
    bump("valet cars")


def red_carpet(f, lx, ly, length, width=180.0, yaw=0.0, z0=6.0):
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("carpet", "carpet", 0.0, -length / 2.0, 0.5, 2.0, width, length)
    n = max(2, int(length / 180.0) + 1)
    for sx in (-1.0, 1.0):
        x = sx * (width / 2.0 + 30.0)
        for i in range(n):
            y = -length * i / (n - 1)
            cf.cyl("stanchion", "brass", x, y, 0.0, 4.0, 16.0)
            cf.cyl("stanchion", "brass", x, y, 4.0, 92.0, 2.6)
            cf.ell("stanchion", "brass", x, y, 96.0, 5.0, 5.0, 5.0)
            if i:
                cf.rod("rope", "carpet", x, y + length / (n - 1) / 2.0, 86.0, length / (n - 1) - 8.0, 1.8,
                       roll=90.0)
    bump("red carpets")


# ------------------------------------------------------------------ the eight places
# Each builder takes (b, f, rng, name) with f a Frame at the module centre, oz = patio pad top, +lx facing the
# street. Footprints (outward depth x along-street width) and heights include pergolas and signs.
def build_champagne_bar(b, f, rng, name):
    deck_pad(f, 1100.0, 1400.0)
    bar_counter(f, -140.0, -380.0, 0.0, 560.0)
    back_bar(f, -140.0, -620.0, 0.0, 560.0)
    pergola(f, rng, -140.0, -420.0, 0.0, 760.0, 560.0)
    lounge_set(f, rng, 200.0, 200.0, -90.0)
    dining_set(f, rng, 220.0, -420.0, 30.0)
    planter_topiary(f, -480.0, 620.0, 1)
    planter_topiary(f, 120.0, 620.0, 0)
    planter_topiary(f, -480.0, -620.0, 2)
    lantern_post(f, 480.0, 620.0)
    lantern_post(f, 480.0, -620.0, lit=False)
    blade_sign(f, name, 480.0, 0.0)


def build_boutique_patio(b, f, rng, name):
    deck_pad(f, 900.0, 1200.0)
    awning(f, -300.0, 0.0, 1100.0, 420.0)
    lounge_set(f, rng, -80.0, -260.0, 0.0)
    lounge_set(f, rng, -80.0, 320.0, 180.0)
    bar_counter(f, 260.0, -400.0, -90.0, 380.0)
    planter_topiary(f, -380.0, -520.0, 2)
    planter_topiary(f, -380.0, 520.0, 2)
    planter_topiary(f, 380.0, 520.0, 0)
    lantern_post(f, 380.0, -520.0)
    blade_sign(f, name, 380.0, 0.0)


def build_awning_cafe(b, f, rng, name):
    deck_pad(f, 1000.0, 1400.0)
    awning(f, -320.0, -350.0, 600.0, 420.0)
    awning(f, -320.0, 350.0, 600.0, 420.0)
    dining_set(f, rng, -140.0, -450.0, 0.0)
    dining_set(f, rng, -140.0, -150.0, 0.0, umbrella=False)
    dining_set(f, rng, -140.0, 150.0, 0.0)
    dining_set(f, rng, -140.0, 450.0, 0.0, umbrella=False)
    bar_counter(f, 300.0, 420.0, -90.0, 380.0)
    planter_topiary(f, 420.0, -620.0, 0)
    planter_topiary(f, 420.0, 620.0, 1)
    blade_sign(f, name, 420.0, 0.0)
    f.light("cafe", 0.0, 0.0, 280.0, 800.0, 1000.0)


def build_cigar_terrace(b, f, rng, name):
    deck_pad(f, 1000.0, 1300.0)
    fire_pit(f, -180.0, -300.0)
    fire_pit(f, -180.0, 320.0)
    back_bar(f, 320.0, 0.0, -90.0, 640.0)
    pergola(f, rng, 320.0, 0.0, 0.0, 300.0, 760.0)
    planter_topiary(f, -420.0, -570.0, 1)
    planter_topiary(f, -420.0, 570.0, 1)
    planter_topiary(f, 420.0, -570.0, 0)
    planter_topiary(f, 420.0, 570.0, 0)
    lantern_post(f, 120.0, -570.0)
    lantern_post(f, 120.0, 570.0, lit=False)
    blade_sign(f, name, 120.0, 0.0)


def build_jazz_patio(b, f, rng, name):
    deck_pad(f, 1100.0, 1400.0)
    f.box("stage", "granite", -280.0, -350.0, 6.0, 46.0, 420.0, 500.0)
    f.box("stage_back", "black", -480.0, -350.0, 46.0, 260.0, 420.0, 16.0)
    f.box("stage_glow", "glow", -470.0, -350.0, 200.0, 210.0, 400.0, 4.0)
    f.text("stage_" + name.lower().replace(" ", "_")[:20], "JAZZ  NIGHTLY", -469.0, -350.0, 150.0, 30.0,
           (255, 214, 170))
    for i, dx in enumerate((-360.0, -200.0)):
        f.cyl("stool_seat", "cream", dx, -80.0, 74.0, 80.0, 22.0)
        f.cyl("stool_stem", "black", dx, -80.0, 8.0, 74.0, 2.5)
    f.cyl("cocktail_top", "table_top", -280.0, -80.0, 96.0, 100.0, 30.0)
    f.cyl("cocktail_stem", "black", -280.0, -80.0, 8.0, 96.0, 3.0)
    f.cyl("cocktail_foot", "black", -280.0, -80.0, 8.0, 11.0, 20.0)
    for sx in (-420.0, -140.0):
        f.box("speaker", "black", sx, -350.0, 46.0, 166.0, 60.0, 60.0)
        f.box("speaker_dot", "glow", sx + 31.0, -350.0, 100.0, 112.0, 2.0, 24.0)
    bar_counter(f, 240.0, 380.0, -90.0, 460.0)
    pergola(f, rng, 180.0, 380.0, 0.0, 620.0, 480.0)
    dining_set(f, rng, -160.0, 420.0, -30.0)
    planter_topiary(f, -480.0, 620.0, 2)
    planter_topiary(f, 420.0, -620.0, 0)
    lantern_post(f, -480.0, -620.0)
    blade_sign(f, name, 420.0, 0.0)


def build_valet_lounge(b, f, rng, name):
    deck_pad(f, 1000.0, 1500.0)
    valet_stand(f, 300.0, -560.0, 0.0)
    red_carpet(f, 300.0, -280.0, 400.0, yaw=0.0)
    f.box("canopy", "black", 300.0, -280.0, 316.0, 338.0, 340.0, 620.0)
    f.box("canopy_soffit", "soffit", 300.0, -280.0, 314.0, 316.0, 310.0, 590.0)
    f.box("canopy_edge", "glow", 468.0, -280.0, 312.0, 316.0, 4.0, 600.0)
    for sx in (-1.0, 1.0):
        f.cyl("canopy_post", "brass", 300.0 + sx * 140.0, -560.0, 6.0, 316.0, 6.0)
    lounge_set(f, rng, -160.0, 300.0, 90.0)
    dining_set(f, rng, -180.0, -420.0, 20.0)
    planter_topiary(f, -420.0, 670.0, 1)
    planter_topiary(f, -420.0, -670.0, 1)
    lantern_post(f, 420.0, 670.0)
    blade_sign(f, name, 420.0, 0.0)


def build_view_terrace(b, f, rng, name):
    """Skyline-view terrace: low glass windscreen on the view side, loungers facing it, fire pit, bar."""
    deck_pad(f, 1000.0, 1400.0)
    f.box("screen_glass", "glass", 430.0, 0.0, 6.0, 116.0, 3.0, 1340.0)
    f.box("screen_rail", "brass", 426.5, 0.0, 116.0, 122.0, 12.0, 1340.0)
    for i in range(9):
        y = -600.0 + i * 150.0
        f.box("screen_post", "steel", 423.0, y, 6.0, 116.0, 5.0, 5.0)
    for i, y in enumerate((-420.0, -140.0, 140.0, 420.0)):
        lf = f.sub(180.0, y, 180.0, 6.0)
        lf.box("lounger", "cream", 0.0, 0.0, 30.0, 48.0, 170.0, 70.0)
        lf.box("lounger_back", "cream", 70.0, 0.0, 48.0, 110.0, 60.0, 70.0, pitch=-28.0)
        lf.box("lounger_frame", "black", 0.0, 0.0, 0.0, 30.0, 170.0, 70.0)
    fire_pit(f, -180.0, 0.0)
    bar_counter(f, -280.0, -420.0, 0.0, 400.0)
    pergola(f, rng, -280.0, -420.0, 0.0, 440.0, 300.0)
    planter_topiary(f, -420.0, 620.0, 2)
    planter_topiary(f, -420.0, -620.0, 2)
    lantern_post(f, 180.0, 620.0)
    blade_sign(f, name, -420.0, 0.0)


def build_view_cocktails(b, f, rng, name):
    """Skyline-view cocktail patio: bar and stools facing the water, umbrellas, lanterns."""
    deck_pad(f, 1000.0, 1300.0)
    f.box("screen_glass", "glass", 430.0, 0.0, 6.0, 116.0, 3.0, 1240.0)
    f.box("screen_rail", "brass", 426.5, 0.0, 116.0, 122.0, 12.0, 1240.0)
    for i in range(8):
        y = -525.0 + i * 150.0
        f.box("screen_post", "steel", 423.0, y, 6.0, 116.0, 5.0, 5.0)
    bar_counter(f, 180.0, 0.0, 90.0, 560.0)
    back_bar(f, -120.0, -420.0, 0.0, 440.0)
    pergola(f, rng, 40.0, -40.0, 0.0, 680.0, 560.0, lights=True)
    dining_set(f, rng, -280.0, 380.0, -40.0)
    planter_topiary(f, -420.0, 570.0, 0)
    planter_topiary(f, -420.0, -570.0, 1)
    lantern_post(f, 180.0, 570.0)
    blade_sign(f, name, -420.0, 0.0)


PLACES = [
    ("Bulle d'Or", build_champagne_bar, 1100.0, 1400.0, 480.0, False),
    ("Maison Verlaine", build_boutique_patio, 900.0, 1200.0, 480.0, False),
    ("Cafe Orsolin", build_awning_cafe, 1000.0, 1400.0, 480.0, False),
    ("Halden Cigar Room", build_cigar_terrace, 1000.0, 1300.0, 480.0, False),
    ("Silverquay Jazz House", build_jazz_patio, 1100.0, 1400.0, 480.0, False),
    ("Harrow & Finch", build_valet_lounge, 1000.0, 1500.0, 480.0, False),
    ("Sunset Verre", build_view_terrace, 1000.0, 1400.0, 480.0, True),
    ("Clair de Lune", build_view_cocktails, 1000.0, 1300.0, 480.0, True),
]


# ------------------------------------------------------------------ sites
def block_rect(name):
    col, row = name.split("-")
    x0, x1 = OP.ALL_COLS[col]
    y0, y1 = OP.ALL_ROWS[row]
    return x0, x1, y0, y1


def candidates(view_only):
    """Candidate module centres in the forecourt band, 9 m inside the block line (a 3.5 m walking lane stays
    clear on the street side), one per face. View places only on east faces of the A-row blocks (Marina/bay)."""
    out = []
    blocks = ["A-N3", "A-N4", "A-N5"] if view_only else \
        ["A-N3", "A-N4", "A-N5", "B-N3", "B-N4", "B-N5",
         "C-N3", "C-N4", "C-N5", "D-N3", "D-N4", "D-N5"]
    for block in blocks:
        x0, x1, y0, y1 = block_rect(block)
        faces = [("E", x1 - 900.0, None, 0.0)] if view_only else [
            ("E", x1 - 900.0, None, 0.0),
            ("W", x0 + 900.0, None, 180.0),
            ("N", None, y1 - 900.0, 90.0),
            ("S", None, y0 + 900.0, -90.0),
        ]
        for face, fx, fy, yaw in faces:
            if face in ("E", "W"):
                y = y0 + CORNER_KEEP + 700.0
                while y < y1 - CORNER_KEEP - 700.0:
                    out.append((fx, y, yaw, block, face))
                    y += 2200.0
            else:
                x = x0 + CORNER_KEEP + 700.0
                while x < x1 - CORNER_KEEP - 700.0:
                    out.append((x, fy, yaw, block, face))
                    x += 2200.0
    return out


def ground_ok(clear, cx, cy, yaw, w, d):
    """Level-enough ground under the module: centre plus four corners traced, spread under 60 cm."""
    zs = []
    for lx, ly in ((0.0, 0.0), (w / 2.0, d / 2.0), (w / 2.0, -d / 2.0),
                   (-w / 2.0, d / 2.0), (-w / 2.0, -d / 2.0)):
        wx, wy = rel(cx, cy, yaw, lx, ly)
        z = clear.ground(wx, wy)
        if z is None:
            return None
        zs.append(z)
    if max(zs) - min(zs) > 60.0:
        return None
    return sum(zs) / len(zs)


def try_valet_cars(b, clear, cx, cy, yaw, gz):
    """Two lux saloons parked at the kerb outside the valet lounge: on the street past the sidewalk, clear of
    lanes and crossings, or skipped."""
    placed = 0
    for i, (dy, paint) in enumerate(((-420.0, "paint_champagne"), (120.0, "paint_nero"))):
        lx, ly = 1700.0, dy
        wx, wy = rel(cx, cy, yaw, lx, ly)
        gz2 = clear.ground(wx, wy)
        if gz2 is None:
            log(f"skip valet car {i}: no ground at kerb")
            continue
        car_yaw = yaw + 90.0
        x0, x1, y0, y1 = rect_bounds(wx, wy, 520.0, 220.0, car_yaw)
        if not clear.is_clear(x0, x1, y0, y1, gz2 - 50.0, gz2 + 160.0, margin=30.0,
                              what=f"valet car {i} at kerb"):
            continue
        f = Frame(b, wx, wy, gz2 + 2.0, car_yaw)
        lux_car(f, 0.0, 0.0, 0.0, paint)
        clear.claim(x0, x1, y0, y1, gz2 - 50.0, gz2 + 160.0)
        placed += 1
    log(f"valet cars parked at kerb: {placed}/2")
    return placed


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    load_materials()
    clear = CC.Clearance(own_prefix=P, log=log)
    b = Batch()

    cands_all = candidates(False)
    cands_view = candidates(True)
    log(f"candidates: {len(cands_all)} forecourt spots, {len(cands_view)} view spots")

    valet_cx = valet_cy = valet_yaw = valet_gz = None
    for i, (name, builder, w, d, h, view) in enumerate(PLACES):
        cands = cands_view if view else cands_all
        seed = random.Random(272 + i)
        order = list(cands)
        seed.shuffle(order)
        found = None
        for cx, cy, yaw, block, face in order:
            gz = ground_ok(clear, cx, cy, yaw, w, d)
            if gz is None:
                continue
            x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
            if not clear.is_clear(x0, x1, y0, y1, gz - 50.0, gz + h, margin=50.0,
                                  what=f"{name} patio on {block} {face}"):
                continue
            found = (cx, cy, yaw, gz, block, face)
            break
        if found is None:
            SKIPPED.append(name)
            log(f"skip '{name}': no clear forecourt spot")
            continue
        cx, cy, yaw, gz, block, face = found
        f = Frame(b, cx, cy, gz + 6.0, yaw)
        builder(b, f, seed, name)
        x0, x1, y0, y1 = rect_bounds(cx, cy, w, d, yaw)
        clear.claim(x0, x1, y0, y1, gz - 50.0, gz + h)
        log(f"place '{name}' on {block} face {face} at ({cx:.0f},{cy:.0f},{gz:.0f}) yaw {yaw:.0f}")
        bump("places")
        if name == "Harrow & Finch":
            valet_cx, valet_cy, valet_yaw, valet_gz = cx, cy, yaw, gz

    if valet_cx is not None:
        try_valet_cars(b, clear, valet_cx, valet_cy, valet_yaw, valet_gz)

    b.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    if SKIPPED:
        log(f"skipped places: {SKIPPED}")
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
