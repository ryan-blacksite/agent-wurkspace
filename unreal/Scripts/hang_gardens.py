"""hang_gardens: Hangout layer (add-only) in the Garden District (job 278 of the office swarm).

SWARM.md job table, row 278, word for word:
"Hangout layer (add-only): Garden District: garden restaurant terraces, a conservatory tea lounge, a cocktail garden."

SWARM.md, "Hangout layer (265-289, Dec 13)", the intro that governs this job, word for word:
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn out.
One job per district, plus downtown rooftops and a bay beach club."

Rules for every hangout job (SWARM.md, "Hangout layer (265-289)"), as they apply here:
- Additions only. Destroy only hgdx_ first. Never destroy, move or hide another job's actors. Removes: nothing.
- Find space with city_clear.Clearance(own_prefix="hgdx_"): block edges and corners inside the block line
  (EDGE_KEEP inside, pieces LINE_KEEP inside), never on the asphalt, crossings, doors or stairs. A block with no
  room logs that and ends cleanly.
- Each place is somewhere you'd want to sit and talk: seating clusters (lounge sofas, dining tables, bistro
  sets, bar stools at a counter), a bar with a back-bar and lit bottles, warm light (string lights, lanterns,
  bollards, point lights), shade (pergolas, market umbrellas), planting (garden trees, hedges, flower beds,
  topiaries, planter beds), a glass rail on every edge with a drop over 1 m, and a lit name sign with an
  invented name. Engine shapes and existing materials only, instanced one actor per part; no people, no real
  brands, no browns on facades (pale stone, white metal, black metal, brass, teak, greens and blooms).
- Mix the look by the district theme: glasshouse greens, conservatory whites, brass and warm glass.
- Aim for 6 to 12 places, at least two with a view: the conservatory tea lounge sits on a raised viewing deck
  and one cocktail garden gets a raised view deck, both with glass rails overlooking the planting.
- Self-review passes per RULES.md before handing in. No final pass (Ryan's hold).

What it builds (label prefix hgdx_, folder City/Hangout/Gardens; engine shapes and existing materials only):
one venue per Garden District block (H-I x S1-S6, ring 2 west), placed with the same seed-to-use mapping as
job 115 (r2_gardens.assign_uses) so each venue suits its block:
- garden_restaurant blocks: a restaurant terrace (pergola dining, bar counter with stools, back-bar, fire-pit
  lounge, string lights, planting).
- conservatory block: a conservatory tea lounge (glazed tea pavilion on a raised viewing deck with steps and
  glass rails, bistro sets, a serving counter, string lights).
- botanical_park blocks: a cocktail garden (bar with back-bar and lit bottles, fire-pit lounge circle,
  dining sets, a curtained daybed nook, garden trees and flower beds, festoon poles with string lights); the first one
  also gets a raised view deck.
- terrace_apartments blocks: a courtyard lounge (pergola sofas, bistro sets, hedges, topiaries, bollards).
- flower_market block: a cafe court (bistro sets under umbrellas, a serving counter, planter beds, lamps).
- parking blocks: skipped (job 311 replaces the garage with its own hangout plaza).

Photoreal pass (pass_hang_gardens, Dec 13, a different model family from the author: Muse Spark wrote
hang_gardens.py, so not a Muse worker): same venues in the same places (one lounge moved clear of the tea
deck, one daybed moved clear of the cocktail deck, both logged at run time too). Fixes: the fire pit no
longer floats (stones, coals, logs and flame sit on the deck, and the solid brass disc that capped the bowl
is a real rim ring); the bar body reaches the deck (the kick reads as a proud black base band, battens stay
on its face); the tea-deck lounge moves off the solid deck so no sofa is buried in it; the cocktail daybed
moves off its deck edge; bistro sets, lounge and fire pit on the raised decks stand on the deck, not 6 cm
above it; the cafe menu board stands on its counter; the back-bar light strip mounts to the back panel; the
daybed curtains meet the canopy roof; the two-ball topiary's stem reaches its top ball; flower-bed shrubs
and blooms sit in the soil instead of floating over it; the dining table foot and lounge rug sit 0.5-1 cm
into their surfaces; glass rails run post to post (no open corners) with the glass buried into shoe and rail;
glazing panes meet their mullions (no slits); string-wire pitch keeps the wire's true slope; duplicate sign
and light labels across same-kind venues get _2/_3 suffixes.

Run in the live editor (PC session only, after jobs 115 and 145):
    py "Scripts/hang_gardens.py"
Log: hang_gardens.txt next to this script.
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
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "hgdx_"
FOLDER = "City/Hangout/Gardens"
THEME = "gardens"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"
SG = "/Game/City/Signage/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_trim": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "plinth": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "plinth_cap": [RB + "M_RB_PathGranite", SF + "MI_SF_Stone"],
    "pavers": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "concrete": [PLZ + "M_PLZ_Concrete", PLZ + "M_PLZ_StoneDark"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_house": [RB + "M_RB_LobbyGlass", SF + "MI_SF_Glass"],
    "rail_glass": [SF + "MI_SF_Glass"],
    "window_lit": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_cafe"],
    "mullion": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "white_metal": [RB + "M_RB_LightMetal", LX + "M_Lifex_BrushedSteel"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", RB + "M_RB_LightMetal"],
    "brass": [SF + "MI_SF_BrassGold"],
    "teak": [LX + "M_Lifex_Teak", LX + "M_Lifex_WoodLight"],
    "rattan": [LX + "M_Lifex_Rattan", LX + "M_Lifex_Teak"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "umbrella_sage": [LX + "M_Lifex_UmbSage", SF + "MI_SF_AwningGreen"],
    "awning": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "table_top": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "chair": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "bench_wood": [LX + "M_Lifex_Teak", RB + "M_RB_LightMetal"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "lawn": [PD + "MI_ParkX_Grass", "/Game/Bay/MI_Bay_Lawn"],
    "leaf": [PD + "MI_ParkX_Leaf_plane", LX + "M_Lifex_LeafA"],
    "leaf2": [PD + "MI_ParkX_Leaf_lime", PD + "MI_ParkX_Leaf_plane"],
    "bloom": [PD + "M_ParkX_Bloom", LX + "M_Lifex_FlowerWhite"],
    "box_leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "hedge": [PD + "MI_ParkX_Leaf_shrub_b", PD + "MI_ParkX_Leaf_shrub_a"],
    "bark": [PD + "MI_ParkX_BarkDark", LX + "MI_Lifex_BarkDark"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "glow_warm": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow", SG + "M_SGN_GlowWarm"],
    "soffit_glow": ["/Game/Materials/Exterior/M_Ext_WarmDownlight", RB + "M_RB_DownlightDim"],
    "interior_warm": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_cafe"],
    "curtain": [SF + "MI_SF_DimCurtain", SF + "MI_SF_DimBlinds"],
}

LOG = []
COUNT = {}
SKIPPED = []
VENUES = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
Z_STEP = 20.0          # a plinth top sits this far above the highest ground under it (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0       # pieces stay this far inside the block line
WATER_TOL = 5.0        # ground this close to the bay's water height is water, not land
MAX_VENUES = 10        # hangout rule: 6 to 12 places per district
MAX_LIGHTS = 24        # shadowless point lights, budget for the whole job


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything is
    destroyed (RULES checklist item 8)."""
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
    log(f"materials: {len(M)} existing assets loaded, none created")


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()
_seen_labels = set()


def _unique(label):
    """A run-unique actor label: same-kind venues repeat sign and light names, and duplicate labels confuse
    selection and Map Check, so the second and later uses get _2, _3 suffixes. Cleared at the start of run()."""
    base = P + label
    if base not in _seen_labels:
        _seen_labels.add(base)
        return base
    i = 2
    while f"{base}_{i}" in _seen_labels:
        i += 1
    _seen_labels.add(f"{base}_{i}")
    return f"{base}_{i}"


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
    comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(_unique(label))
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "water", "jet", "lens", "glass", "bulb", "lantern", "curtain", "bloom")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A block builds into its own Batch, merged only if it succeeds."""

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
        """A cylinder centred on x, y, z, its axis along local z before the turn."""
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, r / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        if len(self.lights) >= MAX_LIGHTS:
            return
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        room = MAX_LIGHTS - len(self.lights)
        self.lights += other.lights[:max(0, room)]

    def count(self):
        return sum(len(ts) for ts in self.q.values())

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (the facade's outward normal)."""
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
    a.set_actor_label(_unique(label))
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
    a.set_actor_label(_unique(label))
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees, in world x, y."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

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
        """A cylinder centred at (lx, ly, zc); pitch 90 lays it along local x, roll 90 along local y."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw + yaw, pitch, roll)

    def cone(self, label, mk, lx, ly, z0, z1, r):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw)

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
        """A frame at a local spot, turned yaw degrees more."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, lots, plinths
def land(clear, x, y, z_top=60000.0):
    """Top z of the land at x, y: clear.ground, but None over water (ring 2 has not all been checked for land)."""
    z = clear.ground(x, y, z_top)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no land."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = land(clear, x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def find_lot(clear, spots, w, d, h, yaw, what, slope=None, quiet=False):
    """The first of spots (x, y) where a w x d footprint (turned yaw) and its plinth rim stand on ground that varies
    by no more than slope (OP.SLOPE_BUILD) and nothing is in the way up to h above the base. None (logged) if none."""
    slope = OP.SLOPE_BUILD if slope is None else slope
    reasons = {}
    for cx, cy in spots:
        gs = sample_ground(clear, cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
        if gs is None:
            why = "no land"
        elif gs[1] - gs[0] > slope:
            why = f"ground varies more than {slope:.0f} cm"
        else:
            mn, mx = gs
            base = mx + Z_STEP
            x0, x1, y0, y1 = rect_bounds(cx, cy, w + 2 * RIM, d + 2 * RIM, yaw)
            why = clear.blocked_by(x0, x1, y0, y1, mn - PLINTH_BELOW, base + h)
            if why is None:
                return {"cx": cx, "cy": cy, "mn": mn, "mx": mx, "base": base, "w": w, "d": d, "h": h, "yaw": yaw}
            why = f"blocked by {why}"
        reasons[why] = reasons.get(why, 0) + 1
    if not quiet:
        detail = "; ".join(f"{k} ({v} spots)" for k, v in sorted(reasons.items())) or "no spot"
        log(f"skip {what}: {detail}")
    return None


def claim_site(clear, s, margin=0.0):
    x0, x1, y0, y1 = rect_bounds(s["cx"], s["cy"], s["w"] + 2 * (RIM + margin), s["d"] + 2 * (RIM + margin), s["yaw"])
    clear.claim(x0, x1, y0, y1, s["mn"] - PLINTH_BELOW, s["base"] + s["h"])


def site_frame(b, s):
    return Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])


def plinth(f, s, mk="plinth", cap="plinth_cap"):
    """A stone plinth from under the lowest ground up to the base, with a 6 cm proud cap course on top."""
    w, d = s["w"] + 2 * RIM, s["d"] + 2 * RIM
    f.box("plinth", mk, 0.0, 0.0, s["mn"] - PLINTH_BELOW - s["base"], -6.0, w, d)
    f.box("plinth_cap", cap, 0.0, 0.0, -6.0, 0.5, w + 8.0, d + 8.0)


def deck_floor(f, w, d, mk="pavers", tile=220.0):
    """Paving tiles over the plinth cap (cap top is z 0.5, tiles sit 0.5..6.5, joints read as lines)."""
    nx = max(1, int(round(w / tile)))
    ny = max(1, int(round(d / tile)))
    tx, ty = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx, ly = -w / 2.0 + tx * (i + 0.5), -d / 2.0 + ty * (j + 0.5)
            f.box("deck_tile", mk, lx, ly, 0.5, 6.0, tx - 3.0, ty - 3.0)
    bump("deck tiles", nx * ny)


def glass_rail(f, w, d, h=105.0, inset=14.0):
    """A glass guard rail round a w x d deck, inset from its edge: black posts and shoe, a steel top rail and
    glass panes butted edge to edge between the posts (no gaps a child could slip through)."""
    hw, hd = w / 2.0 - inset, d / 2.0 - inset
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    placed = set()
    for k in range(4):
        p0, p1 = corners[k], corners[(k + 1) % 4]
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(2, int(round(ln / 150.0)) + 1)
        for i in range(n):
            t = i / float(n - 1)
            key = (round(p0[0] + (p1[0] - p0[0]) * t), round(p0[1] + (p1[1] - p0[1]) * t))
            if key in placed:   # corners belong to two sides: one post, not two in the same spot
                continue
            placed.add(key)
            f.box("rail_post", "dark_metal", p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                  0.0, h, 6.0, 6.0)
        for i in range(n - 1):
            # Post to post (not half a bay short of each end): the glass, shoe and top rail meet the corner
            # posts, so no gap a child could slip through and no floating rail ends.
            t0, t1 = i / (n - 1), (i + 1) / (n - 1)
            ax, ay = p0[0] + (p1[0] - p0[0]) * t0, p0[1] + (p1[1] - p0[1]) * t0
            bx, by = p0[0] + (p1[0] - p0[0]) * t1, p0[1] + (p1[1] - p0[1]) * t1
            mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
            erect = abs(by - ay) > abs(bx - ax)
            if erect:
                f.box("rail_shoe", "dark_metal", mx, my, 0.0, 12.0, 8.0, abs(by - ay) + 8.0)
                f.box("rail_top", "steel", mx, my, h - 7.0, h, 9.0, abs(by - ay) + 8.0)
                f.box("rail_glass", "rail_glass", mx, my, 10.0, h - 5.0, 1.4, abs(by - ay))
            else:
                f.box("rail_shoe", "dark_metal", mx, my, 0.0, 12.0, abs(bx - ax) + 8.0, 8.0)
                f.box("rail_top", "steel", mx, my, h - 7.0, h, abs(bx - ax) + 8.0, 9.0)
                f.box("rail_glass", "rail_glass", mx, my, 10.0, h - 5.0, abs(bx - ax), 1.4)
    bump("glass rails")


def steps_up(f, clear, s, face_x, out_sgn, width, rise, what="view steps"):
    """A solid staircase from the deck (top z 6.5) up to a raised platform face at local x = face_x, running
    out_sgn (away from the platform). Treads 34 cm, tops within 6 cm of the platform surface."""
    n = max(2, int(math.ceil(rise / 17.0)))
    run = 34.0 * n
    cx = face_x + out_sgn * run / 2.0
    x, y = f.world(cx, 0.0)
    gx0, gx1, gy0, gy1 = rect_bounds(x, y, run + 60.0, width + 40.0, f.yaw)
    if not clear.is_clear(gx0, gx1, gy0, gy1, s["base"] - 30.0, s["base"] + rise + 60.0, margin=0.0, what=what):
        return 0
    for k in range(n):
        lx = face_x + out_sgn * (17.0 + 34.0 * k)
        top = 6.5 + rise * (n - k) / n
        f.box("vstep", "plinth_cap", lx, 0.0, 0.0, top, 34.0, width)
    clear.claim(gx0, gx1, gy0, gy1, s["base"] - 30.0, s["base"] + rise + 60.0)
    bump("step flights")
    return n


# ------------------------------------------------------------------ small garden parts (job 115's look)
def garden_tree(f, rng, lx, ly, z0, h, kind="round"):
    """A garden tree: a tapering trunk with limbs and a layered crown of overlapping leaf masses."""
    r0 = 11.0 + h / 130.0
    f.cyl("tree_trunk", "bark", lx, ly, z0 - 20.0, z0 + h * 0.14, r0 * 1.35)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.12, z0 + h * 0.34, r0)
    f.cyl("tree_trunk", "bark", lx, ly, z0 + h * 0.32, z0 + h * 0.52, r0 * 0.68)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-20.0, 20.0)
        ln = h * rng.uniform(0.24, 0.34)
        dx, dy = rel(0.0, 0.0, a, ln * 0.35, 0.0)
        f.rod("tree_limb", "bark", lx + dx, ly + dy, z0 + h * rng.uniform(0.42, 0.54), ln, r0 * 0.34,
              yaw=a, pitch=-50.0 + rng.uniform(-10.0, 10.0))
    if kind == "bloom":
        for i in range(14):
            a = rng.uniform(0.0, 360.0)
            rr = rng.uniform(0.12, 0.62) * h * 0.30
            dx, dy = rel(0.0, 0.0, a, rr, 0.0)
            zc = z0 + h * rng.uniform(0.58, 0.95)
            sc = h * 0.085 * rng.uniform(0.8, 1.3)
            f.ell("tree_crown", "leaf2", lx + dx, ly + dy, zc, sc, sc, sc * 0.85, yaw=a)
            if i % 2 == 0:
                f.ell("tree_bloom", rng.choice(("bloom", "flower_white")), lx + dx, ly + dy, zc + sc * 0.6,
                      sc * 0.6, sc * 0.6, sc * 0.5)
    else:
        crown = h * 0.30
        for i in range(14):
            a = rng.uniform(0.0, 360.0)
            rr = rng.uniform(0.06, 0.68) * crown
            dx, dy = rel(0.0, 0.0, a, rr, 0.0)
            t = rng.uniform(0.55, 0.97)
            sc = crown * rng.uniform(0.30, 0.52) * (1.0 - 0.35 * t)
            f.ell("tree_crown", rng.choice(("leaf", "leaf2")), lx + dx, ly + dy, z0 + h * t, sc,
                  sc * rng.uniform(0.85, 1.1), sc * 0.70, yaw=a)
    bump("trees")


def shrub_clump(f, rng, lx, ly, z0, s=40.0, mk="box_leaf"):
    """A low garden shrub: three overlapping clipped masses."""
    for _ in range(3):
        f.ell("shrub", mk, lx + rng.uniform(-8.0, 8.0), ly + rng.uniform(-8.0, 8.0), z0 + s * 0.45,
              s * rng.uniform(0.7, 1.0), s * rng.uniform(0.7, 1.0), s * 0.55)
    bump("shrubs")


def hedge_run(f, rng, lx, ly, z0, length, width=70.0, height=85.0, yaw=0.0):
    """A clipped hedge: a solid body with a softly rounded top row."""
    hf = f.sub(lx, ly, yaw, z0)
    hf.box("hedge_body", "hedge", 0.0, 0.0, -5.0, height, length, width)
    n = max(2, int(length / 60.0))
    for i in range(n):
        u = -length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        hf.ell("hedge_top", "hedge", u, rng.uniform(-3.0, 3.0), height, 32.0, width * 0.60, width * 0.32)
    bump("hedges")


def flower_bed(f, rng, lx, ly, z0, length, width, yaw=0.0):
    """A low stone-edged flower bed: curb, soil, shrubs and drifts of white, red, gold and blooming flowers."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bed_curb", "planter", 0.0, 0.0, -5.0, 40.0, length, width)
    bf.box("bed_soil", "soil", 0.0, 0.0, 30.0, 39.0, length - 16.0, width - 16.0)
    n = max(3, int(length / 55.0))
    for i in range(n):
        u = -length / 2.0 + 28.0 + (length - 56.0) * i / max(1, n - 1)
        # Shrubs sit in the soil (bottoms buried), blooms nestle just over soil and shrub.
        bf.ell("bed_shrub", "box_leaf", u, rng.uniform(-width * 0.2, width * 0.2), 54.0, 24.0, 22.0, 18.0)
        for _ in range(3):
            bf.ell("bed_flower", rng.choice(("flower_white", "flower_red", "flower_gold", "bloom")),
                   u + rng.uniform(-16.0, 16.0), rng.uniform(-width * 0.28, width * 0.28),
                   rng.uniform(46.0, 56.0), 9.0, 8.0, 7.0)
    bump("flower beds")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter with a clipped box topiary: a ball, a cone or a two-ball stack."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    f.box("planter_body", "planter", lx, ly, z0 + 12.0, z0 + 72.0 * size, s, s)
    f.box("planter_lip", "planter", lx, ly, z0 + 72.0 * size, z0 + 82.0 * size, s + 12.0, s + 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 76.0 * size, z0 + 80.0 * size, s - 4.0, s - 4.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary", "box_leaf", lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary", "box_leaf", lx, ly, top - 5.0, top + 150.0 * size, 42.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 95.0 * size, 3.0)
        f.ell("topiary", "box_leaf", lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary", "box_leaf", lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="flower_white"):
    """A long low stone planter with clipped shrubs and a flower edge."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        f.ell("bed_shrub", "box_leaf", x, ly + rng.uniform(-8.0, 8.0), z0 + 72.0, 38.0, width * 0.36, 34.0)
        if i % 2 == 0:
            f.ell("bed_flower", flowers, x + 18.0, ly - width * 0.32, z0 + 50.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def bench(f, lx, ly, z0, yaw):
    """A park bench, 1.8 m: three seat slats, two back slats, cast end frames. It faces local -x of its turn."""
    bf = f.sub(lx, ly, yaw, z0)
    for k in range(3):
        bf.box("bench_slat", "bench_wood", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    bf.box("bench_back_a", "bench_wood", 22.0, 0.0, 58.0, 68.0, 3.0, 180.0)
    bf.box("bench_back_b", "bench_wood", 24.0, 0.0, 74.0, 84.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 45.0, 86.0, 5.0, 6.0)
    bump("benches")


def lamp_post(f, lx, ly, z0, h=420.0):
    """A classic black lamp post: a stepped base, a pole, a lantern with warm glass and a cap."""
    f.cyl("lamp_base", "black", lx, ly, z0 - 2.0, z0 + 40.0, 16.0)
    f.cyl("lamp_base", "black", lx, ly, z0 + 40.0, z0 + 60.0, 11.0)
    f.cyl("lamp_pole", "black", lx, ly, z0 + 58.0, z0 + h - 50.0, 6.0)
    f.cyl("lamp_collar", "brass", lx, ly, z0 + h - 52.0, z0 + h - 44.0, 8.0)
    f.box("lamp_lantern", "lantern", lx, ly, z0 + h - 44.0, z0 + h + 16.0, 30.0, 30.0)
    f.cone("lamp_cap", "black", lx, ly, z0 + h + 14.0, z0 + h + 44.0, 26.0)
    bump("lamps")


def garden_bollard(f, lx, ly, z0):
    """A low garden light bollard: dark body, a glowing band under an overhanging cap."""
    f.cyl("bollard_base", "dark_metal", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "dark_metal", lx, ly, z0 + 2.0, z0 + 76.0, 7.5)
    f.cyl("bollard_glow", "glow_warm", lx, ly, z0 + 74.0, z0 + 82.0, 6.8)
    f.cyl("bollard_cap", "dark_metal", lx, ly, z0 + 81.0, z0 + 86.0, 9.0)
    bump("bollards")


def bistro_set(f, rng, lx, ly, z0, umbrella="umbrella", chairs=2):
    """A round cafe table with bistro chairs facing it and, if umbrella, a square market umbrella over it."""
    f.cyl("cafe_top", "table_top", lx, ly, z0 + 72.0, z0 + 75.0, 36.0)
    f.cyl("cafe_stem", "black", lx, ly, z0, z0 + 72.0, 3.0)
    f.cyl("cafe_foot", "black", lx, ly, z0 - 1.0, z0 + 2.0, 24.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-10.0, 10.0)
        cf = f.sub(*rel(lx, ly, a, 62.0, 0.0), yaw=a + 180.0, z=z0)
        cf.box("chair_seat", "chair", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("chair_back", "chair", -20.0, 0.0, 48.0, 88.0, 3.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("chair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        f.cyl("umb_pole", "black", lx, ly, z0 + 75.0, z0 + 255.0, 2.5)
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(lx, ly, a, 70.0, 0.0)
            f.boxc("umb_panel", umbrella, cx, cy, z0 + 238.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        f.cyl("umb_finial", "black", lx, ly, z0 + 250.0, z0 + 266.0, 4.0)
    bump("cafe tables")


def pergola(f, rng, lx, ly, z0, w, d, h=300.0):
    """A white steel pergola over a terrace: posts, paired beams, cross slats, and climbing vines."""
    pf = f.sub(lx, ly, 0.0, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.box("perg_post", "white_metal", sx * (w / 2.0 - 8.0), sy * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
    for sy in (-1.0, 1.0):
        pf.box("perg_beam", "white_metal", 0.0, sy * (d / 2.0 - 8.0), h - 14.0, h, w, 10.0)
    n = max(3, int(w / 55.0))
    for i in range(n):
        x = -w / 2.0 + 25.0 + (w - 50.0) * i / (n - 1)
        pf.box("perg_slat", "white_metal", x, 0.0, h, h + 8.0, 6.0, d)
    for _ in range(7):
        x = rng.uniform(-w / 2.0, w / 2.0)
        for _ in range(4):
            pf.ell("perg_vine", "box_leaf", x + rng.uniform(-6.0, 6.0), rng.uniform(-d / 2.0, d / 2.0),
                   h + rng.uniform(0.0, 20.0), 16.0, 20.0, 10.0)
    bump("pergolas")


def string_lights(f, x0, y0, z0, x1, y1, z1, sag=60.0, bulbs=7):
    """A sagging string of small warm bulbs between two points (in the frame's local space)."""
    pts = []
    for i in range(bulbs + 1):
        t = i / float(bulbs)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for i in range(bulbs):
        ax, ay, az = pts[i]
        bx, by, bz = pts[i + 1]
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        # Negative: local +z tips toward +x under positive pitch, so a sloped wire needs the negative
        # angle to keep its high end at +z. (Every current span is level, where the sign is invisible.)
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        wx, wy = f.world((ax + bx) / 2.0, (ay + by) / 2.0)
        f.b.cyl("string_wire", "black", wx, wy, f.oz + (az + bz) / 2.0, ln, 0.8, yaw, pitch, 0.0)
        if i:
            f.ell("string_bulb", "lantern", ax, ay, az - 4.0, 3.2, 3.2, 4.5)
    bump("string spans")


def festoon_poles(f, rng, lx, ly, z0, w, d, h=320.0):
    """Slim black festoon poles at the corners of a w x d court, strung with warm lights across both diagonals."""
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.cyl("fest_base", "black", lx + sx * w / 2.0, ly + sy * d / 2.0, z0 - 2.0, z0 + 20.0, 12.0)
            f.cyl("fest_pole", "black", lx + sx * w / 2.0, ly + sy * d / 2.0, z0 + 18.0, z0 + h, 4.0)
            f.box("fest_cap", "brass", lx + sx * w / 2.0, ly + sy * d / 2.0, z0 + h, z0 + h + 10.0, 8.0, 8.0)
    string_lights(f, lx - w / 2.0, ly - d / 2.0, z0 + h - 6.0, lx + w / 2.0, ly + d / 2.0, z0 + h - 6.0,
                  sag=70.0, bulbs=9)
    string_lights(f, lx - w / 2.0, ly + d / 2.0, z0 + h - 6.0, lx + w / 2.0, ly - d / 2.0, z0 + h - 6.0,
                  sag=70.0, bulbs=9)
    bump("festoon courts")


def glass_wall_face(f, lx, ly, z0, yaw, width, h, glass="glass_house", mull="mullion", bay=180.0):
    """A glazed wall centred at (lx, ly) facing yaw: panes with slim mullions, a transom and a stone sill/head."""
    gf = f.sub(lx, ly, yaw, z0)
    nb = max(1, int(round(width / bay)))
    bw = width / nb
    gf.box("gw_sill", "stone_trim", 0.0, 0.0, -12.0, 0.0, 14.0, width + 30.0)
    gf.box("gw_head", "stone_trim", 0.0, 0.0, h, h + 14.0, 14.0, width + 30.0)
    for i in range(nb):
        u = -width / 2.0 + bw * (i + 0.5)
        # Pane edges bury 2 cm into the 6 cm mullions (no see-through slits, no coplanar faces).
        gf.box("gw_pane", glass, 4.0, u, 4.0, h - 4.0, 2.0, bw - 4.0)
    for i in range(nb + 1):
        gf.box("gw_mullion", mull, 6.0, -width / 2.0 + bw * i, 0.0, h, 8.0, 6.0)
    gf.box("gw_transom", mull, 6.0, 0.0, h * 0.62 - 3.0, h * 0.62 + 3.0, 7.0, width)
    bump("glass walls")


# ------------------------------------------------------------------ hangout furniture
def bar_counter(f, rng, lx, ly, z0, length=520.0, yaw=0.0):
    """A garden bar counter: a teak front from the deck to a pale stone top, a proud black base band, brass
    footrail, and stools facing it."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bar_body", "teak", 0.0, 0.0, 0.0, 104.0, 70.0, length)
    for i in range(max(2, int(length / 90.0))):
        u = -length / 2.0 + 45.0 + (length - 90.0) * i / max(1, max(2, int(length / 90.0)) - 1)
        bf.box("bar_batten", "rattan", 36.0, u, 12.0, 100.0, 2.0, 60.0)
    bf.box("bar_top", "table_top", 0.0, 0.0, 104.0, 110.0, 92.0, length + 12.0)
    bf.box("bar_footrail", "brass", 44.0, 0.0, 22.0, 27.0, 6.0, length - 20.0)
    bf.box("bar_kick", "black", 0.0, 0.0, 0.0, 8.0, 72.0, length - 12.0)
    n = max(3, int(length / 110.0))
    for i in range(n):
        u = -length / 2.0 + 55.0 + (length - 110.0) * i / max(1, n - 1)
        sf = bf.sub(78.0, u, 180.0, 0.0)   # stools face the counter (-x of the bar frame)
        sf.cyl("stool_stem", "black", 0.0, 0.0, 6.0, 76.0, 4.5)
        sf.cyl("stool_base", "black", 0.0, 0.0, 0.0, 7.0, 24.0)
        sf.cyl("stool_seat", "rattan", 0.0, 0.0, 76.0, 84.0, 21.0)
        sf.box("stool_back", "teak", -20.0, 0.0, 84.0, 108.0, 6.0, 40.0)
    bump("bars")


def back_bar(f, rng, lx, ly, z0, length=520.0, yaw=0.0):
    """A back-bar against the hedge line: dark end panels, three lit shelves and rows of glowing bottles."""
    bf = f.sub(lx, ly, yaw, z0)
    for sy in (-1.0, 1.0):
        bf.box("bb_end", "black", 0.0, sy * (length / 2.0 - 5.0), 0.0, 212.0, 40.0, 10.0)
    bf.box("bb_back", "black", -20.0, 0.0, 0.0, 212.0, 8.0, length)
    bf.box("bb_top", "teak", 0.0, 0.0, 206.0, 214.0, 44.0, length)
    # Mounted to the back panel's face (buried 1 cm), so the strip reads as fixed, not floating.
    bf.box("bb_uplight", "shelf_glow", -14.0, 0.0, 196.0, 199.0, 6.0, length - 20.0)
    for z in (58.0, 108.0, 158.0):
        bf.box("bb_shelf", "teak", 0.0, 0.0, z, z + 4.0, 34.0, length - 12.0)
        bf.box("bb_shelf_glow", "shelf_glow", 0.0, 0.0, z + 4.0, z + 6.0, 30.0, length - 12.0)
        n = max(4, int(length // 55))
        for i in range(n):
            u = -length / 2.0 + 28.0 + (length - 56.0) * i / max(1, n - 1) + rng.uniform(-6.0, 6.0)
            mk = rng.choice(("window_lit", "glow_warm", "lantern"))
            bf.box("bb_bottle", mk, 2.0, u, z + 4.0, z + rng.uniform(26.0, 36.0), 7.0, 7.0)
    bump("back-bars")


def lounge_cluster(f, rng, lx, ly, z0, yaw=0.0):
    """Two sofas facing each other across a coffee table, with side tables and a rug set into the deck."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("rug", "concrete", 0.0, 0.0, 0.0, 2.0, 420.0, 320.0)
    for sy in (-1.0, 1.0):
        sf = cf.sub(0.0, sy * 105.0, 90.0 if sy < 0 else -90.0, 0.0)   # each sofa faces the table
        sf.box("sofa_base", "rattan", 0.0, 0.0, 14.0, 38.0, 84.0, 210.0)
        sf.box("sofa_back", "rattan", -48.0, 0.0, 38.0, 82.0, 16.0, 210.0)
        for ey in (-1.0, 1.0):
            sf.box("sofa_arm", "rattan", 0.0, ey * 102.0, 38.0, 62.0, 84.0, 14.0)
        for cy in (-52.0, 52.0):
            sf.box("sofa_cushion", "umbrella_sage", 2.0, cy, 38.0, 52.0, 76.0, 96.0)
        sf.box("sofa_pillow", "flower_gold", -38.0, -52.0, 52.0, 70.0, 12.0, 40.0)
        sf.box("sofa_pillow", "flower_red", -38.0, 52.0, 52.0, 70.0, 12.0, 40.0)
        for sx, sy2 in ((-34.0, -92.0), (-34.0, 92.0), (34.0, -92.0), (34.0, 92.0)):
            sf.box("sofa_leg", "black", sx, sy2, 0.0, 14.0, 6.0, 6.0)
    cf.box("ctop", "teak", 0.0, 0.0, 40.0, 46.0, 124.0, 62.0)
    cf.box("cshelf", "teak", 0.0, 0.0, 12.0, 16.0, 108.0, 48.0)
    for sx in (-50.0, 50.0):
        for sy in (-20.0, 20.0):
            cf.box("cleg", "black", sx, sy, 0.0, 40.0, 5.0, 5.0)
    for sx in (-1.0, 1.0):
        cf.cyl("side_top", "table_top", sx * 260.0, 0.0, 52.0, 57.0, 30.0)
        cf.cyl("side_stem", "black", sx * 260.0, 0.0, 6.0, 52.0, 4.0)
        cf.cyl("side_base", "black", sx * 260.0, 0.0, 0.0, 6.0, 19.0)
    bump("lounge clusters")


def dining_set(f, rng, lx, ly, z0, yaw=0.0, umbrella=None):
    """A round stone dining table with four chairs facing it, optionally under a market umbrella."""
    df = f.sub(lx, ly, yaw, z0)
    df.cyl("dtable_top", "table_top", 0.0, 0.0, 72.0, 78.0, 58.0)
    df.cyl("dtable_ped", "black", 0.0, 0.0, 0.0, 72.0, 9.0)
    df.cyl("dtable_foot", "black", 0.0, 0.0, -1.0, 5.0, 30.0)
    for k in range(4):
        a = k * 90.0 + rng.uniform(-8.0, 8.0)
        cf = df.sub(*rel(0.0, 0.0, a, 92.0, 0.0), yaw=a + 180.0, z=0.0)
        cf.box("dchair_seat", "rattan", 0.0, 0.0, 44.0, 48.0, 42.0, 42.0)
        cf.box("dchair_back", "rattan", -20.0, 0.0, 48.0, 88.0, 4.0, 40.0)
        for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
            cf.box("dchair_leg", "black", dx, dy, 0.0, 44.0, 2.5, 2.5)
    if umbrella:
        df.cyl("umb_pole", "black", 0.0, 0.0, 78.0, 258.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(0.0, 0.0, a, 70.0, 0.0)
            df.boxc("umb_panel", umbrella, cx, cy, 241.0, 150.0, 210.0, 2.0, yaw=a, pitch=-14.0)
        df.cyl("umb_finial", "black", 0.0, 0.0, 253.0, 269.0, 4.0)
    bump("dining sets")


def fire_pit(f, rng, lx, ly, z0):
    """A round stone fire pit standing on the deck: a ring of blocks, glowing coals, logs and a flame cone,
    capped by a real brass rim ring (segments the flame rises through, not a solid disc over the bowl)."""
    ff = f.sub(lx, ly, 0.0, z0)
    for k in range(10):
        a = k * 36.0
        ff.boxc("fire_stone", "stone_trim", *rel(0.0, 0.0, a, 62.0, 0.0), 20.0, 34.0, 34.0, 40.0, yaw=a)
    ff.cyl("fire_coal", "glow_warm", 0.0, 0.0, 4.0, 16.0, 52.0)
    for a in (15.0, 75.0, 135.0):
        ff.rod("fire_log", "bark", 0.0, 0.0, 20.0, 68.0, 5.0, yaw=a, pitch=90.0)
    ff.cone("fire_flame", "glow_warm", 0.0, 0.0, 14.0, 92.0, 22.0)
    for k in range(12):
        a = k * 30.0
        ff.boxc("fire_rim", "brass", *rel(0.0, 0.0, a, 70.0, 0.0), 39.0, 14.0, 38.0, 6.0, yaw=a)
    bump("fire pits")


def daybed_nook(f, rng, lx, ly, z0, yaw=0.0):
    """A curtained daybed nook: four posts, a canopy roof, half-drawn curtains and a dressed daybed."""
    nf = f.sub(lx, ly, yaw, z0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            nf.box("nook_post", "dark_metal", sx * 112.0, sy * 86.0, 0.0, 232.0, 8.0, 8.0)
    nf.box("nook_roof", "awning", 0.0, 0.0, 232.0, 240.0, 256.0, 204.0)
    nf.box("nook_trim", "teak", 0.0, -102.0, 224.0, 232.0, 256.0, 6.0)
    # Curtain tops bury 1 cm into the canopy roof (no floating gap).
    nf.box("nook_curtain_back", "curtain", -104.0, 0.0, 24.0, 233.0, 4.0, 172.0)
    nf.box("nook_curtain_side", "curtain", -40.0, 78.0, 24.0, 233.0, 150.0, 4.0)
    nf.box("nook_base", "teak", 0.0, 0.0, 0.0, 18.0, 196.0, 144.0)
    nf.box("nook_bed", "table_top", 0.0, 0.0, 18.0, 30.0, 196.0, 144.0)
    nf.box("nook_mattress", "umbrella", 0.0, 0.0, 30.0, 43.0, 188.0, 136.0)
    nf.box("nook_pillow_a", "flower_white", -62.0, -34.0, 43.0, 52.0, 30.0, 52.0)
    nf.box("nook_pillow_b", "flower_white", -62.0, 34.0, 43.0, 52.0, 30.0, 52.0)
    bump("daybeds")


def venue_sign(f, name, lx, ly, z0, yaw):
    """A lit name sign: a dark stone panel on full-height brass posts, lettering just off its +x face."""
    clean = "".join(c if c.isalnum() else "_" for c in name.lower())[:24]
    size = min(52.0, 700.0 / max(1, len(name)))
    sf = f.sub(lx, ly, yaw, 0.0)
    sf.box("sign_panel", "black", 0.0, 0.0, z0, z0 + 96.0, 6.0, 420.0)
    for sy in (-150.0, 150.0):
        sf.cyl("sign_post", "brass", 0.0, sy, 0.0, z0 + 96.0, 4.0)
    sf.text(f"sign_{clean}", name, 5.0, 0.0, z0 + 48.0, size, (255, 214, 160), yaw=0.0)


# ------------------------------------------------------------------ venues
NAMES = {
    "terrace": ["VERDANT & VINE", "THE FERN BAR", "JASMINE TERRACE"],
    "tea": ["THE ORANGERY TEA ROOM"],
    "cocktail": ["BLOOM & BARREL", "THE TOPIARY CLUB", "LILY POND LOUNGE"],
    "court": ["MAGNOLIA COURT", "THE GARDEN LOUNGE", "ORCHID COURT"],
    "cafe": ["THE POTTING SHED"],
}


def edge_planting(f, rng, w, d, z0=6.0):
    """Hedges along the back edge, flower beds along the front, topiaries at the corners."""
    f2 = f.sub(0.0, 0.0, 0.0, z0)
    hedge_run(f2, rng, 0.0, -d / 2.0 + 60.0, 0.0, w - 240.0, yaw=0.0)
    flower_bed(f2, rng, -w / 4.0, d / 2.0 - 70.0, 0.0, w / 2.0 - 160.0, 110.0)
    flower_bed(f2, rng, w / 4.0, d / 2.0 - 70.0, 0.0, w / 2.0 - 160.0, 110.0)
    for sx in (-1.0, 1.0):
        topiary(f2, sx * (w / 2.0 - 80.0), -d / 2.0 + 70.0, 0.0, kind=0)
        topiary(f2, sx * (w / 2.0 - 80.0), d / 2.0 - 80.0, 0.0, kind=2)


def build_terrace(b, clear, rng, s, name):
    """A garden restaurant terrace: pergola dining, a bar with back-bar, a fire-pit lounge and string lights."""
    w, d = s["w"], s["d"]
    f = site_frame(b, s)
    plinth(f, s)
    deck_floor(f, w, d)
    pergola(f, rng, -700.0, 0.0, 6.0, 760.0, 900.0)
    dining_set(f, rng, -810.0, -140.0, 6.0, yaw=0.0)
    dining_set(f, rng, -810.0, 260.0, 6.0, yaw=0.0)
    bar_counter(f, rng, 800.0, -120.0, 6.0, length=520.0, yaw=0.0)
    back_bar(f, rng, 990.0, -120.0, 6.0, length=520.0, yaw=0.0)
    lounge_cluster(f, rng, -150.0, 150.0, 6.0, yaw=-90.0)
    fire_pit(f, rng, 350.0, -420.0, 6.0)
    bench(f, 420.0, -80.0, 6.0, yaw=180.0)
    planter_bed(f, rng, 120.0, -d / 2.0 + 70.0, 6.0, 420.0, 90.0)
    lamp_post(f, -w / 2.0 + 90.0, -d / 2.0 + 90.0, 6.0)
    lamp_post(f, w / 2.0 - 90.0, d / 2.0 - 90.0, 6.0)
    festoon_poles(f, rng, 450.0, 150.0, 6.0, 560.0, 460.0)
    edge_planting(f, rng, w, d)
    venue_sign(f, name, 0.0, d / 2.0 - 100.0, 120.0, yaw=-90.0)
    f.light("terrace_bar", 800.0, -120.0, 300.0, 90.0, 850.0)
    f.light("terrace_fire", 350.0, -420.0, 160.0, 65.0, 700.0, rgb=(255, 190, 120))
    claim_site(clear, s)
    return True


def build_tea(b, clear, rng, s, name):
    """A conservatory tea lounge on a raised viewing deck: a glazed pavilion, bistro sets, a serving counter,
    steps up and glass rails overlooking the planting. This is a view venue."""
    w, d = s["w"], s["d"]
    f = site_frame(b, s)
    plinth(f, s)
    deck_floor(f, w, d)
    rise = 150.0
    vw, vd = 1100.0, 800.0
    vx, vy = -w / 2.0 + 760.0, 40.0
    vf = f.sub(vx, vy, 0.0, 6.0)
    vf.box("view_deck", "stone_trim", 0.0, 0.0, 0.0, rise, vw, vd)
    vf.box("view_deck_cap", "pavers", 0.0, 0.0, rise, rise + 6.0, vw + 8.0, vd + 8.0)
    rf = vf.sub(0.0, 0.0, 0.0, rise + 6.0)
    glass_rail(rf, vw, vd)
    # Walls run along the frame's local y: the north wall spans x (yaw 90) and the side walls span y
    # (yaw 0). (They were turned a quarter round: the north wall sliced through the serving counter and
    # stuck 4.5 m past the deck, both side walls 3 m past it. Logged at run time too.)
    glass_wall_face(rf, 0.0, -vd / 2.0 + 40.0, 0.0, yaw=90.0, width=vw - 160.0, h=260.0)
    glass_wall_face(rf, -vw / 2.0 + 40.0, 0.0, 0.0, yaw=0.0, width=vd - 160.0, h=260.0)
    glass_wall_face(rf, vw / 2.0 - 40.0, 0.0, 0.0, yaw=0.0, width=vd - 160.0, h=260.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            rf.box("pav_post", "white_metal", sx * (vw / 2.0 - 50.0), sy * (vd / 2.0 - 50.0), 0.0, 300.0, 12.0, 12.0)
    rf.box("pav_roof", "white_metal", 0.0, 0.0, 300.0, 314.0, vw, vd)
    rf.box("pav_soffit", "soffit_glow", 0.0, 0.0, 296.0, 300.0, vw - 60.0, vd - 60.0)
    rf.box("pav_fascia", "brass", 0.0, vd / 2.0 - 2.0, 286.0, 318.0, vw + 4.0, 4.0)
    rf.text(f"pav_{''.join(c if c.isalnum() else '_' for c in name.lower())[:20]}", name, 0.0, vd / 2.0 + 2.0,
            302.0, 52.0, (255, 214, 160), yaw=90.0)
    bistro_set(rf, rng, -220.0, -120.0, 0.0, umbrella=None, chairs=2)
    bistro_set(rf, rng, 220.0, 120.0, 0.0, umbrella=None, chairs=3)
    rf.box("tea_counter", "teak", 0.0, -vd / 2.0 + 130.0, 0.0, 96.0, 300.0, 60.0)
    rf.box("tea_top", "table_top", 0.0, -vd / 2.0 + 130.0, 96.0, 102.0, 320.0, 76.0)
    for i in range(5):
        rf.box("tea_pot", "lantern", -120.0 + i * 60.0, -vd / 2.0 + 130.0, 102.0, 122.0, 12.0, 12.0)
    steps_up(f, clear, s, vx - vw / 2.0, -1.0, 220.0, rise + 6.0)
    bar_counter(f, rng, 800.0, 120.0, 6.0, length=420.0, yaw=0.0)
    back_bar(f, rng, 970.0, 120.0, 6.0, length=420.0, yaw=0.0)
    # Moved east: the lounge's west edge used to sit inside the solid view deck. Logged at run time too.
    lounge_cluster(f, rng, 480.0, -260.0, 6.0, yaw=90.0)
    planter_bed(f, rng, -100.0, -d / 2.0 + 70.0, 6.0, 500.0, 90.0)
    garden_tree(f, rng, -w / 2.0 + 120.0, -d / 2.0 + 120.0, 6.0, 420.0, kind="bloom")
    lamp_post(f, w / 2.0 - 100.0, -d / 2.0 + 100.0, 6.0)
    garden_bollard(f, vx + vw / 2.0 + 120.0, vy, 6.0)
    garden_bollard(f, -1000.0, 200.0, 6.0)
    string_lights(rf, -450.0, -300.0, 280.0, 450.0, 300.0, 280.0, sag=40.0, bulbs=8)
    string_lights(rf, -450.0, 300.0, 280.0, 450.0, -300.0, 280.0, sag=40.0, bulbs=8)
    venue_sign(f, name, 800.0, 420.0, 120.0, yaw=-90.0)
    f.light("tea_pavilion", vx, vy, rise + 260.0, 90.0, 900.0)
    f.light("tea_bar", 800.0, 120.0, 300.0, 80.0, 800.0)
    claim_site(clear, s)
    return True


def build_cocktail(b, clear, rng, s, name, view_deck=False):
    """A cocktail garden: a bar with a lit back-bar, a fire-pit lounge circle, dining sets, a curtained daybed
    nook, festoon lights and dense planting. With view_deck, the lounge sits on a raised glass-railed platform."""
    w, d = s["w"], s["d"]
    f = site_frame(b, s)
    plinth(f, s)
    deck_floor(f, w, d)
    bar_counter(f, rng, -w / 2.0 + 200.0, -80.0, 6.0, length=560.0, yaw=0.0)
    back_bar(f, rng, -w / 2.0 + 60.0, -80.0, 6.0, length=560.0, yaw=0.0)
    venue_sign(f, name, -w / 2.0 + 400.0, 300.0, 120.0, yaw=-90.0)
    f.light("cocktail_bar", -w / 2.0 + 200.0, -80.0, 300.0, 90.0, 850.0)
    if view_deck:
        rise = 120.0
        vw, vd = 1000.0, 760.0
        vx, vy = w / 2.0 - 700.0, 120.0
        vf = f.sub(vx, vy, 0.0, 6.0)
        vf.box("view_deck", "stone_trim", 0.0, 0.0, 0.0, rise, vw, vd)
        vf.box("view_deck_cap", "pavers", 0.0, 0.0, rise, rise + 6.0, vw + 8.0, vd + 8.0)
        rf = vf.sub(0.0, 0.0, 0.0, rise + 6.0)
        glass_rail(rf, vw, vd)
        # On the deck (z0 0.0): the lounge and fire pit stand on the platform, not 6 cm above it.
        lounge_cluster(rf, rng, -80.0, 0.0, 0.0, yaw=90.0)
        fire_pit(rf, rng, 280.0, 0.0, 0.0)
        rf.light("cocktail_view", 0.0, 0.0, 260.0, 70.0, 750.0, rgb=(255, 190, 120))
        steps_up(f, clear, s, vx - vw / 2.0, -1.0, 220.0, rise + 6.0)
        # Moved west: the nook's east curtain used to clip the deck's solid side. Logged at run time too.
        daybed_nook(f, rng, -160.0, 320.0, 6.0, yaw=180.0)
        dining_set(f, rng, 420.0, -450.0, 6.0, yaw=0.0, umbrella="umbrella_sage")
    else:
        lounge_cluster(f, rng, w / 2.0 - 420.0, 160.0, 6.0, yaw=90.0)
        fire_pit(f, rng, w / 2.0 - 420.0, -280.0, 6.0)
        daybed_nook(f, rng, -100.0, 300.0, 6.0, yaw=180.0)
        dining_set(f, rng, 420.0, -300.0, 6.0, yaw=0.0, umbrella="umbrella_sage")
        dining_set(f, rng, -100.0, -320.0, 6.0, yaw=0.0)
        f.light("cocktail_fire", w / 2.0 - 420.0, -280.0, 160.0, 65.0, 700.0, rgb=(255, 190, 120))
    festoon_poles(f, rng, 100.0, 0.0, 6.0, 1000.0, 800.0)
    flower_bed(f, rng, -w / 2.0 + 200.0, d / 2.0 - 80.0, 6.0, 560.0, 110.0)
    hedge_run(f, rng, w / 2.0 - 60.0, 0.0, 6.0, d - 240.0, yaw=90.0)
    garden_tree(f, rng, w / 2.0 - 120.0, -d / 2.0 + 120.0, 6.0, 460.0, kind="round")
    garden_tree(f, rng, -w / 2.0 + 480.0, d / 2.0 - 120.0, 6.0, 380.0, kind="bloom")
    topiary(f, -w / 2.0 + 560.0, d / 2.0 - 90.0, 6.0, kind=1)
    lamp_post(f, -w / 2.0 + 90.0, -d / 2.0 + 90.0, 6.0)
    claim_site(clear, s)
    return True


def build_court(b, clear, rng, s, name):
    """A courtyard lounge for the terrace apartments: pergola sofas, bistro sets, hedges and topiaries."""
    w, d = s["w"], s["d"]
    f = site_frame(b, s)
    plinth(f, s)
    deck_floor(f, w, d)
    pergola(f, rng, -200.0, 0.0, 6.0, 700.0, 800.0)
    lounge_cluster(f, rng, -200.0, -120.0, 6.0, yaw=0.0)
    lounge_cluster(f, rng, -200.0, 220.0, 6.0, yaw=180.0)
    bistro_set(f, rng, w / 2.0 - 280.0, -220.0, 6.0, umbrella="umbrella", chairs=3)
    bistro_set(f, rng, w / 2.0 - 280.0, 220.0, 6.0, umbrella="umbrella", chairs=2)
    bar_counter(f, rng, -w / 2.0 + 180.0, 120.0, 6.0, length=420.0, yaw=0.0)
    hedge_run(f, rng, w / 2.0 - 60.0, 0.0, 6.0, d - 240.0, yaw=90.0)
    hedge_run(f, rng, 0.0, -d / 2.0 + 60.0, 6.0, w - 240.0, yaw=0.0)
    for sx in (-1.0, 1.0):
        topiary(f, sx * (w / 2.0 - 80.0), -d / 2.0 + 80.0, 6.0, kind=2 if sx > 0 else 0)
    flower_bed(f, rng, 100.0, d / 2.0 - 80.0, 6.0, 480.0, 110.0)
    garden_tree(f, rng, -w / 2.0 + 120.0, -d / 2.0 + 120.0, 6.0, 400.0, kind="round")
    for lx in (-w / 2.0 + 160.0, w / 2.0 - 160.0):
        garden_bollard(f, lx, d / 2.0 - 120.0, 6.0)
    venue_sign(f, name, -w / 2.0 + 250.0, 420.0, 120.0, yaw=-90.0)
    string_lights(f, -500.0, -350.0, 282.0, 100.0, 350.0, 282.0, sag=30.0, bulbs=9)
    string_lights(f, -500.0, 350.0, 282.0, 100.0, -350.0, 282.0, sag=30.0, bulbs=9)
    f.light("court_lounge", -200.0, 50.0, 320.0, 80.0, 850.0)
    claim_site(clear, s)
    return True


def build_cafe(b, clear, rng, s, name):
    """A cafe court by the flower market: bistro sets under umbrellas, a serving counter and planter beds."""
    w, d = s["w"], s["d"]
    f = site_frame(b, s)
    plinth(f, s)
    deck_floor(f, w, d)
    bistro_set(f, rng, -w / 2.0 + 280.0, -180.0, 6.0, umbrella="umbrella_sage", chairs=3)
    bistro_set(f, rng, -w / 2.0 + 280.0, 200.0, 6.0, umbrella="umbrella", chairs=2)
    bistro_set(f, rng, 0.0, 0.0, 6.0, umbrella="umbrella_sage", chairs=4)
    bistro_set(f, rng, 0.0, -320.0, 6.0, umbrella=None, chairs=2)
    bf = f.sub(750.0, 60.0, 90.0, 6.0)
    bf.box("cafe_counter", "teak", 0.0, 0.0, 0.0, 96.0, 60.0, 420.0)
    bf.box("cafe_top", "table_top", 0.0, 0.0, 96.0, 102.0, 76.0, 440.0)
    # The menu board stands on the counter top (it used to float 18 cm above it).
    bf.box("cafe_menu", "black", 0.0, -80.0, 102.0, 200.0, 4.0, 200.0)
    bf.text("cafe_menu_text", "TEA - COFFEE - CAKE", 4.0, -80.0, 160.0, 18.0, (255, 214, 160), yaw=0.0)
    bf.box("cafe_shelf", "teak", -30.0, 0.0, 110.0, 114.0, 20.0, 380.0)
    for i in range(6):
        bf.box("cafe_jar", "lantern", -30.0, -150.0 + i * 60.0, 114.0, 134.0, 14.0, 14.0)
    venue_sign(f, name, 750.0, 420.0, 120.0, yaw=-90.0)
    planter_bed(f, rng, -100.0, -d / 2.0 + 70.0, 6.0, 520.0, 90.0, flowers="flower_gold")
    planter_bed(f, rng, -100.0, d / 2.0 - 70.0, 6.0, 520.0, 90.0, flowers="flower_red")
    hedge_run(f, rng, -w / 2.0 + 60.0, 0.0, 6.0, d - 240.0, yaw=90.0)
    garden_tree(f, rng, 700.0, -d / 2.0 + 110.0, 6.0, 380.0, kind="bloom")
    lamp_post(f, -w / 2.0 + 90.0, d / 2.0 - 90.0, 6.0)
    lamp_post(f, w / 2.0 - 90.0, -d / 2.0 + 90.0, 6.0)
    f.light("cafe_counter", w / 2.0 - 220.0, 60.0, 280.0, 80.0, 800.0)
    claim_site(clear, s)
    return True


# ------------------------------------------------------------------ district mapping (same seed map as job 115)
def assign_uses(blocks):
    """Whole blocks per use from DP.THEMES (each use with a share above zero gets one at least; the rest by
    largest remainder), placed by a fixed seed so this run matches job 115's map."""
    mix = DP.THEMES[THEME]
    n = len(blocks)
    exact = {k: v * n for k, v in mix.items() if v > 0}
    counts = {k: max(1, int(math.floor(x))) for k, x in exact.items()}
    while sum(counts.values()) > n:
        k = max((k for k in counts if counts[k] > 1), key=lambda k: counts[k] - exact[k])
        counts[k] -= 1
    while sum(counts.values()) < n:
        k = max(counts, key=lambda k: exact[k] - counts[k])
        counts[k] += 1
    uses = []
    for k in mix:
        uses += [k] * counts.get(k, 0)
    random.Random(OP.seed(THEME + "-uses")).shuffle(uses)
    return dict(zip(sorted(blocks, key=OP.seed), uses)), counts


def candidates(block, w, d):
    """Candidate venue centres on a 13 m grid over the block, kept so the footprint plus its plinth rim stays
    LINE_KEEP inside the block line. Ordered centre-out (empty blocks build in the middle, built blocks at an
    edge the clearance check finds)."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    lim_x = (x1 - x0) / 2.0 - LINE_KEEP - (w / 2.0 + RIM)
    lim_y = (y1 - y0) / 2.0 - LINE_KEEP - (d / 2.0 + RIM)
    out = []
    o = -2600.0
    while o <= 2600.0:
        p = -2600.0
        while p <= 2600.0:
            if abs(o) <= lim_x and abs(p) <= lim_y:
                out.append((cx + o, cy + p))
            p += 1300.0
        o += 1300.0
    out.sort(key=lambda pt: abs(pt[0] - cx) + abs(pt[1] - cy))
    return out


BUILDERS = {
    "garden_restaurant": (build_terrace, 2200.0, 1400.0, 620.0, "terrace"),
    "conservatory": (build_tea, 2200.0, 1500.0, 700.0, "tea"),
    "botanical_park": (build_cocktail, 2400.0, 1600.0, 620.0, "cocktail"),
    "terrace_apartments": (build_court, 2200.0, 1400.0, 600.0, "court"),
    "flower_market": (build_cafe, 2000.0, 1300.0, 600.0, "cafe"),
}


def run():
    load_materials()  # before anything is destroyed: a missing material stops the run with the old build intact
    _seen_labels.clear()  # text/sign/light labels from a previous run in this session don't carry suffixes over
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    blocks = DP.theme_blocks(THEME)
    uses, counts = assign_uses(blocks)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in blocks))
    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    used_names = set()
    view_done = [0]

    def take_name(kind):
        for nm in NAMES[kind]:
            if nm not in used_names:
                used_names.add(nm)
                return nm
        i = 2
        while f"{NAMES[kind][0]} {i}" in used_names:
            i += 1
        nm = f"{NAMES[kind][0]} {i}"
        used_names.add(nm)
        return nm

    for block in blocks:
        if len(VENUES) >= MAX_VENUES:
            break
        use = uses[block]
        if use == "parking":
            SKIPPED.append(f"{block} (parking: job 311 builds its hangout plaza)")
            continue
        if use not in BUILDERS:
            SKIPPED.append(f"{block} (unknown use {use})")
            continue
        fn, w, d, h, kind = BUILDERS[use]
        rng = random.Random(OP.seed(block + "-hangout"))
        tries = 2 if use == "botanical_park" else 1
        done = []  # centres already taken on this block (the second park venue keeps clear of the first)
        for _ in range(tries):
            if len(VENUES) >= MAX_VENUES:
                break
            s = None
            for ww, dd, syaw in ((w, d, 0.0), (d, w, 90.0)):
                for sx, sy in candidates(block, ww, dd):
                    if any(math.hypot(sx - qx, sy - qy) < max(w, d) for qx, qy in done):
                        continue
                    s = find_lot(clear, [(sx, sy)], ww, dd, h, syaw, f"{kind} on {block}", quiet=True)
                    if s is not None:
                        break
                if s is not None:
                    break
            if s is None:
                SKIPPED.append(f"{use} {block} (nothing fitted)")
                log(f"skip {kind} on {block}: no clear grid spot")
                break
            name = take_name(kind)
            local = Batch()
            try:
                if kind == "cocktail":
                    ok = fn(local, clear, rng, s, name, view_deck=(view_done[0] == 0))
                else:
                    ok = fn(local, clear, rng, s, name)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED {kind} on {block} ({name}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
                SKIPPED.append(f"{kind} {block} (error)")
                continue
            if ok:
                batch.merge(local)
                VENUES.append(f"{name} ({kind}) on {block} at ({s['cx']:.0f}, {s['cy']:.0f})")
                if kind in ("tea",) or (kind == "cocktail" and view_done[0] == 0):
                    view_done[0] += 1
                    VENUES[-1] += " [view]"
                log(f"  {name} ({kind}) on {block}")
                done.append((s["cx"], s["cy"]))
            else:
                SKIPPED.append(f"{kind} {block} (nothing fitted)")
                break
    batch.flush()
    log("photoreal pass: same venues in the same places (tea lounge moved off its deck, cocktail daybed off "
        "its deck edge); grounded fire pits/bars/furniture, real brass rim rings, post-to-post glass rails, "
        "sealed glazing, soil-seated planting, mounted light strips, unique sign/light labels")
    log("venues: " + ("; ".join(VENUES) if VENUES else "none"))
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
