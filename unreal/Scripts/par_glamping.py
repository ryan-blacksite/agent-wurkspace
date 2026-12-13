"""par_glamping: luxury glamping on the far coast (job 401).

SWARM.md job table, row 401, word for word:
"| 401 | `par_glamping` | Luxury glamping on the far coast: safari tents on decks, fire pits, hammocks, a lantern-lit bar tent, a path down to the beach | `pglx_` | `City/Paradise/Glamping` |  | open |"

Ryan (Dec 13, utopia rule, word for word): "We need to remember this needs to be utopia. Tons of
places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!). Dubai + Vegas +
Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with places to hang out and
enjoy the ambiance of that place while talking to others. This is a virtual world!"

SWARM.md, "### Water and Vegas touches (396-405, Dec 13): add-only", word for word (the part that
governs this job): "Still Ryan's utopia rule, in new places only. Additions only, your own prefix
and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)` (on the
water's surface for 397's platforms), and where that finds nothing usable, skip the spot and log
it. Invented names, no people, no real brands, no browns on furniture. Never build on Ryan's tower
or inside another job's footprint; skip and log instead. 396, 397, 398 and 401 stay off the River
Walk keep-out (`rw_keepout.py`), shipping lanes, the port piers and the marina berths, and never
cut a beach built by 318-323 or a pier from 392. ... Every RULES.md pass holds (bug pass, cleanup
pass, photoreal bar, cross-check by another AI family)."

Photoreal pass (job 519, SubQ Savant 1.4 Free). Same camp, same spots, raised to the bar. What
changed, at the top:
- Materials: no browns. The brown teak, dark wood and rattan keys are gone: decks are pale stone
  boards over a dark stone shadow gap, every frame, post, arm and rail is dark metal, cloth is
  ivory, cream, charcoal and navy linen, the fire is charred black with a brass rim. Every
  material is an existing project material (none created; all checked under unreal/Content).
- Real meshes: bar stools, the fire-lounge sofa and coffee table, the loungers, the bar bottles
  and glasses and the shrubs are the project's furniture-kit static meshes when they load
  (checked at run time; a box-built fallback stays otherwise). The palms were real already.
- Real thickness and lit glass: every slab, wall, roof, counter and shelf has a real section.
  Balustrades are glass panels in a metal shoe with a cap rail; the entrance sign and the bar
  face are warm lit glass behind frames; the lanterns are glass globes with brass caps.
- Bugs fixed: the ridge finial hung 40 cm past the ridge end and below it (now on the ridge
  end); the stepped gable ended 24% wide at the ridge (now exact, 18 slices); the deck
  "grooves" stood 2 cm proud of the deck (real plank gaps now); the deck stairs sank into the
  ground (their rise now comes from the traced ground, 1 to 6 steps); the bar shelves floated
  with no backboard; the lantern cap sat below its bulb; the fire pad ignored its sampled low
  ground; the view-deck ground samples were taken at the corners of a square 608 cm out, not on
  the 430 cm deck; the view deck could never build (it stood 7 m past the last dry step, in the
  water: the path now ends where the deck fits, 90 cm inside the waterline); the festoon wire
  segments were placed in camp-local coordinates instead of world; the path clearance box was
  shorter than the view-deck light.
- More detail: canvas seams, eave valances and a round ridge cap; a picture-frame deck border;
  beds with headboards, bedding layers, bedside tables and lamps; fluted bar front and brass
  foot-rail brackets; a glass wind guard round the fire; hammock hems and pillow; tapered
  planters; umbrella ribs and valance; path nosing and grass tufts; a view-deck glass rail and
  entry steps; softer, warmer practical lights.
- Kept where it was: every tent, the bar, the fire lounge, the hammocks, the sign, the walk,
  the lanterns, the palms and the path's line stay at the same camp-local spots. The view deck
  still ends the path, now where it actually fits (the old spot was always in the water); the
  last path treads it covers are dropped, and the view-deck lantern moved 35 cm inward to
  clear the new glass rail (logged at run time).

What it builds (label prefix pglx_, folder City/Paradise/Glamping; engine shapes, existing
project materials and existing kit meshes only, no new assets): up to 2 luxury glamping camps
on the far-coast hills. Each camp is a complete place to hang out: five safari tents on planked
decks (A-frame canvas roofs, half walls, verandas with glass railings, a dressed bed and a
hanging lantern inside), a big lantern-lit bar tent (counter, stools, lit back bar with bottles,
pendants, a BAR sign), a fire-pit lounge (stone ring, embers, benches, a sofa, festoon lights),
three hammocks, a lit entrance sign with an invented name, palms and planters, a lantern-lit
stone path down toward the water ending in a small view deck with loungers and an umbrella, and
warm shadowless night lights.

Where (found at run time, nothing guessed in advance): the far-coast terrain ring (the polar grid
tower_city_bay.py coast() builds, 41 km out and beyond). Each heading from -40 to 180 deg, except
within 26 deg of the ship-channel heading (city_ocean.py HC 40 deg: the shipping lane and job
322's coves), is marched outward from 38 km until traced ground comes out of the bay water; the
camp centre sits 55 m inland of that waterline, facing the water (toward the tower). A candidate
passes only with: River Walk keep-out clear at its centre and corners (rw_keepout.py), outside the
port box, dry traced ground at every footprint sample, ground range under 9 m, every sample at
least 1.5 m over the water, a beach reachable by a short path from its front edge, and clear
city_clear.Clearance boxes over the camp and its beach path (which also keeps it off the 318-323
beaches, the 392 pier, the coast villages and every other job's footprint). Built camps keep 12 km
apart; failures are logged and skipped.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with pglx_, and nothing
  else. It never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is
  nothing; it hides nothing. All materials and assets are checked before anything is destroyed.
- Every footprint is checked with city_clear.Clearance.is_clear before anything is placed for that
  site and claimed afterwards (allow_water=True, the beach_far_coast.py precedent: far-coast dry
  land sits inside city_clear's coarse bay-water plan rectangles; the dry-ground sampling above is
  the real water guard). Every deck top comes from traced ground only, never a guessed height, and
  every structure stands on its own sampled patch so nothing floats or sinks.
- No people, no real brands, invented names only, no browns (decks are stone boards on metal
  frames; cushions and cloth are cream, ivory, navy, sage, charcoal and grey). Point lights cast
  no shadows, and glass, lamp and bulb pieces cast none either.

Run in the live editor (PC session only):
    py "Scripts/par_glamping.py"
Log: par_glamping.txt next to this script. Safe to re-run (destroys only pglx_ first).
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

P = "pglx_"
FOLDER = "City/Paradise/Glamping"

WATER_Z = -3750.0
HC = 40.0                      # ship-channel heading, degrees (city_ocean.py)
CHANNEL_EXCL = 26.0            # deg around HC excluded on the spokes (12 cut + 10 falloff + margin)
HEADINGS = [float(h) for h in range(-40, 181, 10)
            if abs((h - HC + 180.0) % 360.0 - 180.0) >= CHANNEL_EXCL]
R_MARCH0, R_MARCH1, R_STEP = 38000.0, 72000.0, 1000.0
CAMP_INLAND = 5500.0           # camp centre this far inland of the marched waterline
LX0, LX1 = -2600.0, 2600.0     # camp footprint along the view (+lx faces the water)
LYH = 3600.0                   # camp footprint half-width along the shore
MAX_RANGE = 900.0              # max traced-ground range under a camp the post decks can step into
MIN_ABOVE = 150.0              # every sample must stand this far over the water
MAXB = 2                       # at most two camps; the brief is one glamping place, two if the coast allows
MIN_SPACING = 12000.0          # cm between built camp centres
PORT_BOX = (9000.0, 25000.0, 11000.0, 33000.0)   # district_plan.PORT_SEARCH grown by 3 km
PATH_REACH = 6000.0            # beach path samples this far past the front edge

NAMES = ["DUNE & CANVAS", "FAR COAST CAMP", "SABLE TENT CLUB",
         "MOONBAY GLAMP", "KAI HALA CAMP", "PALM SHADE CAMP"]

# Existing materials only, first choice first. A key with no loadable path stops the run before
# anything is destroyed (RULES checklist item 8). All paths below were checked under
# unreal/Content on this branch. No browns (pass rule): decks are stone, frames dark metal.
MATS = {
    "canvas": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "ivory": ["/Game/City/RiverWalk/Lounges/M_RWL_Ivory"],
    "linen": ["/Game/City/RiverWalk/Lounges/M_RWL_Linen"],
    "charcoal": ["/Game/City/RiverWalk/Lounges/M_RWL_Charcoal"],
    "sage": ["/Game/City/StreetLife/M_Lifex_UmbSage"],
    "navy": ["/Game/City/StreetLife/M_Lifex_UmbNavy"],
    "cushion": ["/Game/City/RiverWalk/Life/M_Rwx_CushionWhite"],
    "cushiondark": ["/Game/City/RiverWalk/Life/M_Rwx_CushionCharcoal"],
    "weave": ["/Game/City/RiverWalk/Life/M_Rwx_WeaveCream"],
    "deck": ["/Game/City/Plazas/M_PLZ_Stone"],
    "deckline": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "stone": ["/Game/City/Plazas/M_PLZ_Stone"],
    "stonedark": ["/Game/City/Plazas/M_PLZ_StoneDark"],
    "stonelight": ["/Game/City/Storefronts/M_SF_StoneLight"],
    "marble": ["/Game/City/RiverWalk/Life/M_Rwx_MarbleWhite"],
    "frame": ["/Game/City/Plazas/M_PLZ_DarkMetal"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black"],
    "brass": ["/Game/City/Storefronts/M_SF_BrassGold"],
    "glass": ["/Game/Materials/M_Glass"],
    "warm": ["/Game/City/Shops/M_SHOP_WarmGlass"],
    "lantern": ["/Game/City/RiverWalk/Streets/M_RWS_LanternCore"],
    "glow": ["/Game/City/StreetLife/M_Lifex_LampGlow"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_Leaf"],
    "leafb": ["/Game/City/StreetLife/M_Lifex_LeafA"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
}

PALM = "/Game/Exterior/Props/SM_ext_palm"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

# Real kit meshes for the photoreal pass, each checked at run time (missing ones leave the box
# build as fallback). Conventions from floor8_build.py / floor9_build.py / par_overwater_dining.py:
# - kt_furn_ceo_*: faces +y at yaw 0, pivot at the floor (so to face +x, yaw -90).
# - SM_f9_stool_back: backrest on -x at yaw 0, pivot at the floor (a sitter faces +x).
# - SM_ext_shrub: ~1 m strap-leaf shrub at scale 1, pivot at the soil.
F9 = "/Game/FurnitureHQ/bsl_floor9/"
CEO = "/Game/FurnitureHQ/kt_furn_ceo/"
EXT = "/Game/Exterior/Props/"
KIT_PATHS = {
    "stool": F9 + "SM_f9_stool_back",
    "lounge_chair": CEO + "kt_furn_ceo_lounge_chair",
    "sofa": CEO + "kt_furn_ceo_sofa",
    "coffee_table": CEO + "kt_furn_ceo_coffee_table",
    "side_table": CEO + "kt_furn_ceo_round_table",
    "bottle_wine": CEO + "kt_furn_ceo_bottle_wine",
    "bottle_gin": CEO + "kt_furn_ceo_bottle_gin",
    "bottle_champagne": CEO + "kt_furn_ceo_bottle_champagne",
    "glass_wine": CEO + "kt_furn_ceo_glass_wine",
    "glass_rocks": CEO + "kt_furn_ceo_glass_rocks",
    "shrub": EXT + "SM_ext_shrub",
}

# Material keys per kit-mesh slot, by slot name (a slot with no match keeps its own material).
# No browns: frames and legs go dark metal, upholstery cream or charcoal, tops stone.
SLOT_FRAME = {"black": "frame", "metal": "frame", "steel": "frame", "wood": "frame",
              "leg": "frame", "frame": "frame"}
SLOT_UPHOLSTER = {"pillow": "cushion", "velvet": "charcoal", "leather": "charcoal",
                  "fabric": "cushion", "cushion": "cushion", "seat": "cushion"}
KIT_SLOTS = {
    "stool": {**SLOT_FRAME, "grey": "cushion", "leather": "cushion"},
    "sofa": {**SLOT_FRAME, **SLOT_UPHOLSTER},
    "lounge_chair": {**SLOT_FRAME, **SLOT_UPHOLSTER},
    "coffee_table": {**SLOT_FRAME, "marble": "marble", "glass": "glass", "top": "marble"},
    "side_table": {**SLOT_FRAME, "marble": "marble", "glass": "glass", "top": "marble"},
}

M = {}
KIT = {}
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
    for path in (PALM, TEXT_MAT):
        if not eal.does_asset_exist(path):
            raise RuntimeError(f"required asset missing: {path}")
    for key, path in KIT_PATHS.items():
        if eal.does_asset_exist(path):
            KIT[key] = path
        else:
            log(f"  note: {path} missing on this branch: {key} stays box-built")
    log(f"materials: {len(M)} existing assets loaded, none created; palm and text material present; "
        f"kit meshes {len(KIT)} of {len(KIT_PATHS)}")


def kit_slots(key, slots):
    """Material keys per slot of a loaded kit mesh, by slot name (an unmatched slot keeps its own)."""
    sm = unreal.load_asset(KIT[key])
    out = []
    for smat in sm.static_materials:
        n = str(smat.material_slot_name).lower()
        out.append(next((v for k, v in slots.items() if k in n), None))
    return tuple(out)


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat is a Material, a tuple of Materials per slot (None keeps a slot's own), or None."""
    sm = unreal.load_asset(mesh)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pglx_ actor to clean up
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
        if isinstance(mat, (tuple, list)):
            for i, m in enumerate(mat):
                if m is not None:
                    comp.set_material(i, m)
        else:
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


NO_SHADOW = ("glow", "bulb", "sign", "warm", "glass", "lantern")


class Batch:
    """Queues instances by (part label, mesh, material key). flush() makes one ISM actor per queue."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if isinstance(mk, tuple):
            for k in mk:
                if k is not None and k not in MATS:
                    raise KeyError(f"material key {k!r} is not in MATS")
        elif mk is not None and mk not in MATS:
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

    def cone(self, label, mk, x, y, z0, z1, r0, r1, n=6, yaw=0.0, pitch=0.0, roll=0.0, ry0=None, ry1=None):
        """A tapered stack of n cylinders from (r0, ry0) at z0 to (r1, ry1) at z1: the engine cylinder
        can't taper, so a cone is a stack of short ones (umbrella canopies, flame, lamp shades)."""
        ry0 = r0 if ry0 is None else ry0
        ry1 = r1 if ry1 is None else ry1
        if z1 <= z0 or n < 1:
            return
        for i in range(n):
            t0, t1 = i / float(n), (i + 1) / float(n)
            za = z0 + (z1 - z0) * t0 - (0.5 if i else 0.0)
            zb = z0 + (z1 - z0) * t1 + (0.5 if i < n - 1 else 0.0)
            tm = (t0 + t1) / 2.0
            self.cyl(label, mk, x, y, (za + zb) / 2.0, zb - za, r0 + (r1 - r0) * tm,
                     yaw, pitch, roll, ry0 + (ry1 - ry0) * tm)

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
        """One instance of a real static mesh (a kit mesh path), pivot at x, y, z."""
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, s, s, s))

    def rodw(self, label, mk, ax, ay, az, bx, by, bz, r):
        """A thin cylinder from world point a to world point b (guy ropes, cords)."""
        dx, dy, dz = bx - ax, by - ay, bz - az
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1.0 or r < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        self.cyl(label, mk, (ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0, ln, r, yaw, pitch, 0.0)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda it: str(it[0])):
            keys = mk if isinstance(mk, tuple) else (mk,)
            shadow = not any(w in (k or "") for k in keys for w in NO_SHADOW)
            mkname = "slots" if isinstance(mk, tuple) else (mk or "own")
            if isinstance(mk, tuple):
                mat = tuple(M[k] if k is not None else None for k in mk)
            else:
                mat = M[mk] if mk is not None else None
            ism_actor(f"{label}_{mkname}_{mesh.rsplit('/', 1)[-1]}", mesh, mat, ts, shadow)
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

    def cone(self, label, mk, lx, ly, z0, z1, r0, r1, n=6, ry0=None, ry1=None):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, z0, z1, r0, r1, n, self.yaw, 0.0, 0.0, ry0, ry1)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mesh, mk, lx, ly, lz, yaw=0.0, s=1.0):
        """A real kit mesh at a local spot; lz is the pivot height (the floor for furniture), and the
        mesh's own yaw convention (kt_furn_ceo faces +y at 0, SM_f9 faces +x) is the caller's to turn."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, lz, self.yaw + yaw, 0.0, 0.0, s)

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
def find_shore(clear, heading):
    """March outward along heading from inside the bay; return the first dry radius after water."""
    r = math.radians(heading)
    seen_wet = False
    rr = R_MARCH0
    while rr <= R_MARCH1:
        z = clear.ground(rr * math.cos(r), rr * math.sin(r))
        wet = z is None or z <= WATER_Z + 60.0
        if wet:
            seen_wet = True
        elif seen_wet:
            return rr
        rr += R_STEP
    return None


def sample_grid(clear, ox, oy, yaw, lx0, lx1, ly0, ly1, nx=7, ny=7):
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


def patch_top(clear, f, cx, cy, hx, hy, lift=45.0, sink=80.0, what=""):
    """A level deck top over a structure patch: (top, zlo) from traced ground, or None on water/gaps."""
    zs, misses = sample_grid(clear, f.ox, f.oy, f.yaw, cx - hx, cx + hx, cy - hy, cy + hy, 3, 3)
    if misses:
        log(f"skip {what}: {misses}/9 patch samples water or no ground")
        return None
    return max(zs) + lift, min(zs) - sink


def ground_at(clear, f, lx, ly):
    """Traced ground under a camp-local point, or None on water/gaps."""
    x, y = f.world(lx, ly)
    z = clear.ground(x, y)
    if z is None or z <= WATER_Z + 60.0:
        return None
    return z


def world_aabb(ox, oy, yaw, lx0, lx1, ly0, ly1):
    """World axis-aligned bounds of a rotated rect (for the clearance box)."""
    xs, ys = [], []
    for lx in (lx0, lx1):
        for ly in (ly0, ly1):
            x, y = rel(ox, oy, yaw, lx, ly)
            xs.append(x)
            ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)


# ------------------------------------------------------------------ builders
def railing_run(g, tag, x0, y0, x1, y1, top):
    """A glass balustrade in a metal shoe with a cap rail and posts along a straight run (top = deck top)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 10.0:
        return
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    n = max(1, int(math.ceil(ln / 170.0)))
    for i in range(n + 1):
        t = i / float(n)
        g.box(f"{tag}_post", "frame", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
              top, top + 108.0, 5.0, 5.0, yaw=ang)
    g.box(f"{tag}_shoe", "frame", mx, my, top, top + 12.0, ln, 8.0, yaw=ang)
    g.box(f"{tag}_glass", "glass", mx, my, top + 12.0, top + 98.0, ln - 6.0, 1.2, yaw=ang)
    g.box(f"{tag}_cap", "frame", mx, my, top + 98.0, top + 108.0, ln + 8.0, 10.0, yaw=ang)


def deck_platform(clear, f, tag, cx, cy, w, d, top, zlo, yaw=0.0, rails=True, steps=True):
    """A plank deck on real posts: dark metal frame, stone boards with 1.2 cm shadow gaps over a dark
    sub-deck, a picture-frame border, a fascia band, glass balustrade and stairs that reach the ground."""
    g = f.sub(cx, cy, yaw)
    plank_t = 8.0
    frame_top = top - plank_t
    for px in (-(w / 2 - 70.0), 0.0, w / 2 - 70.0):
        for py in (-(d / 2 - 70.0), d / 2 - 70.0):
            g.cyl(f"{tag}_post", "frame", px, py, zlo, frame_top - 10.0, 10.0)
    # rim joist and a dark fascia band round the deck
    g.box(f"{tag}_rim_f", "frame", w / 2 - 5.0, 0.0, frame_top - 18.0, frame_top, 10.0, d)
    g.box(f"{tag}_rim_b", "frame", -(w / 2 - 5.0), 0.0, frame_top - 18.0, frame_top, 10.0, d)
    g.box(f"{tag}_rim_l", "frame", 0.0, d / 2 - 5.0, frame_top - 18.0, frame_top, w - 20.0, 10.0)
    g.box(f"{tag}_rim_r", "frame", 0.0, -(d / 2 - 5.0), frame_top - 18.0, frame_top, w - 20.0, 10.0)
    g.box(f"{tag}_subdeck", "stonedark", 0.0, 0.0, frame_top - 10.0, frame_top - 1.0, w - 24.0, d - 24.0)
    # the boards, real pitch and gap, inside a picture-frame border
    bord = 12.0
    inner_d = d - 2.0 * bord
    pitch, gap = 15.0, 1.2
    nb = max(1, int((inner_d + gap) / pitch))
    span = nb * pitch - gap
    for i in range(nb):
        yy = -span / 2.0 + i * pitch + (pitch - gap) / 2.0
        g.box(f"{tag}_plank", "deck", 0.0, yy, frame_top, top, w - 2.0 * bord, pitch - gap)
    g.box(f"{tag}_border_f", "deckline", w / 2 - bord / 2.0, 0.0, frame_top - 1.0, top + 0.8, bord, d)
    g.box(f"{tag}_border_b", "deckline", -(w / 2 - bord / 2.0), 0.0, frame_top - 1.0, top + 0.8, bord, d)
    g.box(f"{tag}_border_l", "deckline", 0.0, d / 2 - bord / 2.0, frame_top - 1.0, top + 0.8, w - 2.0 * bord, bord)
    g.box(f"{tag}_border_r", "deckline", 0.0, -(d / 2 - bord / 2.0), frame_top - 1.0, top + 0.8, w - 2.0 * bord, bord)
    # stairs down to the traced ground on the open (+lx) side: 1 to 4 solid treads with nosing
    if steps:
        gz = ground_at(clear, g, w / 2 + 80.0, 0.0)
        if gz is not None and top - gz > 12.0:
            h = top - gz
            n = max(1, min(6, int(math.ceil(h / 24.0))))
            rise = h / (n + 1.0)
            for k in range(1, n + 1):
                tx = w / 2 + 20.0 + 58.0 * (k - 0.5)
                tk = top - rise * k
                zb = max(gz - 12.0, tk - rise - 10.0)
                g.box(f"{tag}_step", "stonelight", tx, 0.0, zb, tk, 58.0, 250.0)
                g.box(f"{tag}_stepnose", "stonedark", tx + 26.0, 0.0, tk - 2.4, tk + 0.6, 6.0, 252.0)
            lx = w / 2 + 20.0 + 58.0 * n + 55.0
            lz = ground_at(clear, g, lx, 0.0)
            if lz is not None:
                g.box(f"{tag}_landing", "stone", lx, 0.0, lz - 10.0, lz + 4.0, 110.0, 300.0)
    if rails:
        railing_run(g, tag, -w / 2 + 8.0, d / 2 - 8.0, w / 2 - 8.0, d / 2 - 8.0, top)
        railing_run(g, tag, -w / 2 + 8.0, -(d / 2 - 8.0), w / 2 - 8.0, -(d / 2 - 8.0), top)
        railing_run(g, tag, -w / 2 + 8.0, -(d / 2 - 8.0), -w / 2 + 8.0, d / 2 - 8.0, top)
    bump("decks")


def safari_tent(clear, f, tag, cx, cy, top, zlo, yaw=0.0, w=600.0, l=700.0, e_h=170.0, r_h=390.0):
    """A safari tent on its own deck: A-frame canvas roof with seams and a valance, half walls with
    mesh windows, veranda, dressed bed, bedside tables and a lantern."""
    dw, dd = l + 420.0, w + 220.0
    deck_platform(clear, f, tag, cx, cy, dw, dd, top, zlo, yaw, rails=True)
    g = f.sub(cx, cy, yaw)
    eave, ridge = top + e_h, top + r_h
    half = w / 2.0
    run = half - 6.0
    rise = r_h - e_h
    plen = math.sqrt(run * run + rise * rise)
    ang = math.degrees(math.atan2(rise, run))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for sx in (-1.0, 1.0):
        for px in (-(l / 2 - 30.0), l / 2 - 30.0):
            g.cyl(f"{tag}_pole", "frame", px, sx * (half - 6.0), top, eave - 12.0, 7.0)
            g.cyl(f"{tag}_polecollar", "brass", px, sx * (half - 6.0), top + 30.0, top + 38.0, 9.0)
    for sgn, rl in ((1.0, -ang), (-1.0, ang)):
        zc = eave + rise / 2.0
        g.box(f"{tag}_roof", "canvas", 0.0, sgn * run / 2.0, zc - 4.0, zc + 4.0,
              l + 90.0, plen + 26.0, roll=rl)
        # seam battens along the slope (10 cm over the canvas, never coplanar with it)
        for xs in (-l / 2 + 70.0, -l / 4.0, 0.0, l / 4.0, l / 2 - 70.0):
            g.box(f"{tag}_seam", "navy", xs, sgn * (run / 2.0 + sa * 4.2), zc + ca * 4.2 - 0.8,
                  zc + ca * 4.2 + 0.8, 1.6, plen + 20.0, roll=rl)
        # eave valance hanging under the roof edge, with a dark trim line
        g.box(f"{tag}_valance", "canvas", 0.0, sgn * (run + 8.0), eave - 30.0, eave - 4.0, l + 90.0, 2.0)
        g.box(f"{tag}_valtrim", "navy", 0.0, sgn * (run + 8.5), eave - 32.0, eave - 27.0, l + 90.0, 2.4)
    # round ridge cap over the joint, with brass end finials on the ridge ends
    g.rod(f"{tag}_ridgecap", "navy", 0.0, 0.0, ridge + 4.0, l + 140.0, 12.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        g.ell(f"{tag}_finial", "brass", sgn * (l + 140.0) / 2.0, 0.0, ridge + 4.0, 10.0, 10.0, 10.0)
    g.box(f"{tag}_beam", "frame", 0.0, 0.0, ridge - 30.0, ridge - 8.0, l + 20.0, 15.0)
    g.box(f"{tag}_backwall", "canvas", -(l / 2 + 4.0), 0.0, top - 3.0, eave, 14.0, w - 20.0)
    g.box(f"{tag}_backband", "navy", -(l / 2 + 4.0), 0.0, top - 3.0, top + 40.0, 16.0, w - 20.0)
    # gable end: exact triangle in 18 slices (each slice width is the roof width at its height)
    nsl = 18
    for gi in range(nsl):
        t0, t1 = gi / float(nsl), (gi + 1) / float(nsl)
        wid = (w - 20.0) * (1.0 - (t0 + t1) / 2.0)
        g.box(f"{tag}_gable", "canvas", -(l / 2 + 4.0), 0.0, eave + rise * t0 - 1.0,
              eave + rise * t1 + 1.0, 14.0, wid)
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_sidewall", "canvas", 0.0, sgn * (half - 2.0), top - 3.0, top + 95.0, l - 20.0, 12.0)
        g.box(f"{tag}_sidecap", "frame", 0.0, sgn * (half - 2.0), top + 95.0, top + 104.0, l - 20.0, 20.0)
        # mesh window above the half wall, framed, with a warm gauze behind it
        g.box(f"{tag}_winframe", "frame", 0.0, sgn * (half - 1.0), top + 102.0, top + 148.0, 440.0, 4.0)
        g.box(f"{tag}_wingauze", "linen", 0.0, sgn * (half - 2.8), top + 105.0, top + 145.0, 430.0, 1.2)
        g.box(f"{tag}_winmullion", "frame", 0.0, sgn * (half - 0.4), top + 105.0, top + 145.0, 3.0, 3.0)
        # tied-back front curtains with brass ties
        g.box(f"{tag}_curtain", "canvas", l / 2 - 8.0, sgn * (half - 62.0), top, eave - 8.0, 2.0, 108.0)
        g.box(f"{tag}_tie", "brass", l / 2 - 8.0, sgn * (half - 62.0), top + 92.0, top + 100.0, 6.0, 112.0)
    # the front panel rolled up over the entrance, in its navy band
    g.rod(f"{tag}_frontroll", "canvas", l / 2 - 4.0, 0.0, eave - 14.0, w - 24.0, 11.0, roll=90.0)
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_frontrollband", "navy", l / 2 - 4.0, sgn * (half - 80.0),
              eave - 27.0, eave - 1.0, 26.0, 9.0)
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_frontstrap", "frame", l / 2 + 2.0, sgn * (half - 70.0), eave - 26.0, eave - 4.0, 4.0, 6.0)
    # a woven welcome mat on the veranda at the tent entrance
    g.box(f"{tag}_mat", "weave", l / 2 + 80.0, 0.0, top + 0.2, top + 2.2, 120.0, 76.0)
    g.box(f"{tag}_matborder", "sage", l / 2 + 80.0, 0.0, top + 2.0, top + 2.8, 126.0, 82.0)
    # guy ropes from the eave corners to brass stakes on the deck
    for ex, sx in ((l / 2 - 30.0, 1.0), (-(l / 2 - 30.0), 1.0),
                   (l / 2 - 30.0, -1.0), (-(l / 2 - 30.0), -1.0)):
        ax, ay = g.world(ex, sx * (half - 6.0))
        bx, by = g.world(ex + (60.0 if ex > 0 else -60.0), sx * (dd / 2 - 20.0))
        f.b.rodw(f"{tag}_rope", "frame", ax, ay, eave - 6.0, bx, by, top + 4.0, 2.0)
        g.cyl(f"{tag}_stake", "brass", ex + (60.0 if ex > 0 else -60.0), sx * (dd / 2 - 20.0),
              top, top + 10.0, 3.0)
        bump("ropes")
    # dressed bed: upholstered headboard, plinth, mattress, duvet, throw, pillows, bench
    bx = -60.0
    g.box(f"{tag}_headboard", "sage", -(l / 2 - 122.0), 0.0, top + 24.0, top + 128.0, 10.0, 250.0)
    g.box(f"{tag}_bedbase", "charcoal", bx, 0.0, top + 8.0, top + 34.0, 350.0, 210.0)
    g.box(f"{tag}_bedplinth", "frame", bx, 0.0, top, top + 10.0, 300.0, 170.0)
    g.box(f"{tag}_mattress", "ivory", bx, 0.0, top + 32.0, top + 54.0, 340.0, 200.0)
    g.box(f"{tag}_mattresstop", "ivory", bx, 0.0, top + 52.0, top + 60.0, 320.0, 184.0)
    g.box(f"{tag}_duvet", "canvas", bx + 42.0, 0.0, top + 58.0, top + 68.0, 226.0, 204.0)
    g.box(f"{tag}_throw", "navy", bx + 146.0, 0.0, top + 66.0, top + 72.0, 62.0, 206.0)
    for sgn in (-1.0, 1.0):
        g.ell(f"{tag}_pillow", "ivory", bx - 120.0, sgn * 52.0, top + 70.0, 36.0, 30.0, 12.0)
        g.ell(f"{tag}_pillow2", "navy", bx - 105.0, sgn * 50.0, top + 64.0, 28.0, 24.0, 9.0)
    # bedside tables with small lamps
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_nightstand", "frame", bx - 185.0, sgn * 150.0, top, top + 46.0, 46.0, 46.0)
        g.box(f"{tag}_nighttop", "marble", bx - 185.0, sgn * 150.0, top + 44.0, top + 50.0, 52.0, 52.0)
        g.cyl(f"{tag}_lampbase", "brass", bx - 185.0, sgn * 150.0, top + 48.0, top + 64.0, 7.0)
        g.cone(f"{tag}_lampshade", "lantern", bx - 185.0, sgn * 150.0, top + 62.0, top + 82.0, 16.0, 9.0, 3)
    # rug with a real border, and a bench at the foot
    g.box(f"{tag}_rug", "weave", 10.0, 0.0, top + 0.8, top + 3.4, 440.0, 300.0)
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_rugborder", "sage", 10.0, sgn * 146.0, top + 3.2, top + 3.8, 452.0, 10.0)
        g.box(f"{tag}_rugborder", "sage", 10.0 + sgn * 221.0, 0.0, top + 3.2, top + 3.8, 10.0, 302.0)
    g.box(f"{tag}_bench", "frame", bx + 210.0, 0.0, top, top + 42.0, 42.0, 170.0)
    g.box(f"{tag}_benchcushion", "cushion", bx + 210.0, 0.0, top + 40.0, top + 50.0, 38.0, 164.0)
    # hanging lantern under the ridge: cord, brass cap, lit glass globe, finial
    g.cyl(f"{tag}_cord", "frame", 80.0, 0.0, ridge - 86.0, ridge - 12.0, 1.6)
    g.cone(f"{tag}_lampcap", "brass", 80.0, 0.0, ridge - 98.0, ridge - 86.0, 12.0, 4.0, 3)
    g.ell(f"{tag}_lantern", "glass", 80.0, 0.0, ridge - 108.0, 10.0, 10.0, 12.0)
    g.ell(f"{tag}_lanternbulb", "bulb", 80.0, 0.0, ridge - 108.0, 4.0, 4.0, 6.0)
    g.ell(f"{tag}_lanternfin", "brass", 80.0, 0.0, ridge - 121.0, 3.0, 3.0, 4.0)
    bump("tents")


def bar_tent(clear, f, tag, cx, cy, top, zlo, yaw=0.0):
    """The lantern-lit bar tent: A-frame with seams and a valance, fluted counter with a stone top,
    kit stools, a lit mirror back bar with shelf lights, brass pendants and the BAR sign."""
    w, l, e_h, r_h = 900.0, 1000.0, 220.0, 460.0
    deck_platform(clear, f, tag, cx, cy, l + 420.0, w + 240.0, top, zlo, yaw, rails=True)
    g = f.sub(cx, cy, yaw)
    eave, ridge = top + e_h, top + r_h
    half = w / 2.0
    run = half - 6.0
    rise = r_h - e_h
    plen = math.sqrt(run * run + rise * rise)
    ang = math.degrees(math.atan2(rise, run))
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for sx in (-1.0, 1.0):
        for px in (-(l / 2 - 30.0), 0.0, l / 2 - 30.0):
            g.cyl(f"{tag}_pole", "frame", px, sx * (half - 6.0), top, eave - 12.0, 8.0)
            g.cyl(f"{tag}_polecollar", "brass", px, sx * (half - 6.0), top + 34.0, top + 42.0, 10.0)
    for sgn, rl in ((1.0, -ang), (-1.0, ang)):
        zc = eave + rise / 2.0
        g.box(f"{tag}_roof", "canvas", 0.0, sgn * run / 2.0, zc - 5.0, zc + 5.0, l + 120.0, plen + 30.0, roll=rl)
        for xs in (-l / 2 + 90.0, -l / 4.0, 0.0, l / 4.0, l / 2 - 90.0):
            g.box(f"{tag}_seam", "navy", xs, sgn * (run / 2.0 + sa * 5.2), zc + ca * 5.2 - 0.9,
                  zc + ca * 5.2 + 0.9, 1.8, plen + 24.0, roll=rl)
        g.box(f"{tag}_valance", "canvas", 0.0, sgn * (run + 10.0), eave - 36.0, eave - 10.0, l + 120.0, 2.4)
        g.box(f"{tag}_valtrim", "navy", 0.0, sgn * (run + 10.5), eave - 38.0, eave - 33.0, l + 120.0, 2.8)
    g.rod(f"{tag}_ridgecap", "navy", 0.0, 0.0, ridge + 5.0, l + 170.0, 14.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        g.ell(f"{tag}_finial", "brass", sgn * (l + 170.0) / 2.0, 0.0, ridge + 5.0, 11.0, 11.0, 11.0)
    g.box(f"{tag}_backwall", "sage", -(l / 2 + 4.0), 0.0, top - 3.0, eave, 14.0, w - 20.0)
    nsl = 22
    for gi in range(nsl):
        t0, t1 = gi / float(nsl), (gi + 1) / float(nsl)
        wid = (w - 20.0) * (1.0 - (t0 + t1) / 2.0)
        g.box(f"{tag}_gable", "sage", -(l / 2 + 4.0), 0.0, eave + rise * t0 - 1.0,
              eave + rise * t1 + 1.0, 14.0, wid)
    for sgn in (-1.0, 1.0):
        g.box(f"{tag}_sidewall", "canvas", 0.0, sgn * (half - 2.0), top - 3.0, top + 110.0, l - 20.0, 12.0)
        g.box(f"{tag}_sidecap", "frame", 0.0, sgn * (half - 2.0), top + 110.0, top + 119.0, l - 20.0, 20.0)
        g.box(f"{tag}_winframe", "frame", 0.0, sgn * (half - 1.0), top + 124.0, top + 184.0, 620.0, 4.0)
        g.box(f"{tag}_wingauze", "linen", 0.0, sgn * (half - 2.8), top + 126.0, top + 182.0, 610.0, 1.2)
        for wx in (-155.0, 155.0):
            g.box(f"{tag}_winmullion", "frame", wx, sgn * (half - 0.4), top + 126.0, top + 182.0, 3.0, 3.0)
    # counter near the front: fluted front, brass toe rail, stone top with a nosing and drip groove
    ccx = l / 2 - 200.0
    g.box(f"{tag}_counter", "charcoal", ccx, 0.0, top, top + 102.0, 86.0, 520.0)
    g.box(f"{tag}_countertoe", "frame", ccx, 0.0, top, top + 12.0, 78.0, 500.0)
    for i in range(26):
        g.box(f"{tag}_flute", "frame", ccx + 44.0, -247.5 + i * 19.8, top + 12.0, top + 100.0, 4.0, 5.0)
    g.box(f"{tag}_ctop", "stonelight", ccx, 0.0, top + 100.0, top + 112.0, 110.0, 540.0)
    g.box(f"{tag}_cdrip", "frame", ccx + 44.0, 0.0, top + 93.5, top + 99.5, 6.0, 522.0)
    g.rod(f"{tag}_footrail", "brass", ccx + 64.0, 0.0, top + 26.0, 480.0, 3.0, roll=90.0)
    for sgn in (-1.0, 1.0):
        g.rod(f"{tag}_footbracket", "brass", ccx + 53.0, sgn * 236.0, top + 26.0, 26.0, 2.2, pitch=90.0)
    # stools facing the counter (-lx), kit stools when loaded
    for i in range(4):
        ly = -195.0 + i * 130.0
        if "stool" in KIT:
            g.mesh(f"{tag}_stool", KIT["stool"], kit_slots("stool", KIT_SLOTS["stool"]),
                   ccx + 150.0, ly, top, yaw=180.0)
        else:
            g.cyl(f"{tag}_stoolbase", "frame", ccx + 150.0, ly, top, top + 8.0, 22.0)
            g.cyl(f"{tag}_stoolpost", "frame", ccx + 150.0, ly, top + 6.0, top + 70.0, 3.5)
            g.cyl(f"{tag}_stoolring", "brass", ccx + 150.0, ly, top + 26.0, top + 29.0, 17.0)
            g.cyl(f"{tag}_stoolseat", "cushion", ccx + 150.0, ly, top + 68.0, top + 78.0, 21.0)
            g.box(f"{tag}_stoolback", "frame", ccx + 172.0, ly, top + 78.0, top + 118.0, 5.0, 40.0)
    # back bar: cabinet, mirror, shelves with lit bottles and under-shelf light
    bbx = -(l / 2 - 130.0)
    g.box(f"{tag}_bb_cab", "charcoal", bbx, 0.0, top, top + 92.0, 60.0, 480.0)
    g.box(f"{tag}_bb_cabtoe", "frame", bbx, 0.0, top, top + 8.0, 54.0, 464.0)
    g.box(f"{tag}_bb_top", "stonelight", bbx, 0.0, top + 90.0, top + 98.0, 74.0, 492.0)
    g.box(f"{tag}_bb_back", "stonelight", bbx - 20.0, 0.0, top + 92.0, top + 290.0, 8.0, 460.0)
    g.box(f"{tag}_bb_mirror", "glass", bbx - 16.0, 0.0, top + 110.0, top + 282.0, 2.0, 440.0)
    for zi in range(3):
        z = top + 150.0 + zi * 50.0
        g.box(f"{tag}_bb_shelf", "stonelight", bbx + 6.5, 0.0, z, z + 8.0, 45.0, 450.0)
        g.box(f"{tag}_bb_shelflight", "glow", bbx + 24.0, 0.0, z - 3.0, z - 0.5, 6.0, 440.0)
        for j in range(8):
            mk = ("bulb", "warm", "glass")[(j + zi) % 3]
            bkey = ("bottle_wine", "bottle_gin", "bottle_champagne")[(j + zi) % 3]
            if bkey in KIT:
                g.mesh(f"{tag}_kitbottle", KIT[bkey], None, bbx + 6.5, -192.0 + j * 55.0, z + 8.0,
                       yaw=float((j * 41 + zi * 67) % 360), s=0.85)
            else:
                g.cyl(f"{tag}_bottle", mk, bbx + 6.5, -192.0 + j * 55.0, z + 8.0, z + 38.0, 5.0)
                g.cyl(f"{tag}_bottleneck", "brass", bbx + 6.5, -192.0 + j * 55.0, z + 36.0, z + 46.0, 2.0)
    # glasses, a tray and an ice bucket on the counter
    for i in range(4):
        key = "glass_wine" if i % 2 else "glass_rocks"
        if key in KIT:
            g.mesh(f"{tag}_cglass", KIT[key], None, ccx - 22.0 + (i % 2) * 16.0,
                   -150.0 + (i // 2) * 300.0, top + 111.5)
    g.box(f"{tag}_tray", "brass", ccx - 8.0, 120.0, top + 111.5, top + 114.0, 34.0, 64.0)
    g.box(f"{tag}_barmat", "black", ccx - 22.0, -150.0, top + 112.0, top + 112.6, 44.0, 90.0)
    for sy in (-150.0, 150.0):
        g.cyl(f"{tag}_candlebase", "brass", ccx - 30.0, sy, top + 112.0, top + 118.0, 5.0)
        g.cyl(f"{tag}_candle", "lantern", ccx - 30.0, sy, top + 116.0, top + 132.0, 4.0)
        g.cone(f"{tag}_candlecap", "brass", ccx - 30.0, sy, top + 130.0, top + 136.0, 6.0, 2.0, 2)
    g.cyl(f"{tag}_icebucket", "brass", ccx - 8.0, -120.0, top + 111.5, top + 136.0, 14.0)
    g.cone(f"{tag}_ice", "glass", ccx - 8.0, -120.0, top + 132.0, top + 142.0, 12.0, 8.0, 2)
    # brass pendants under the ridge
    for px in (-(l / 2 - 200.0), 0.0, l / 2 - 200.0):
        g.cyl(f"{tag}_pendcord", "frame", px, 0.0, top + 245.0, ridge - 14.0, 1.6)
        g.cone(f"{tag}_pendshade", "brass", px, 0.0, top + 240.0, top + 258.0, 18.0, 5.0, 4)
        g.ell(f"{tag}_pendbulb", "bulb", px, 0.0, top + 233.0, 6.0, 6.0, 8.0)
    # BAR sign outside the front on its own posts, lit panel in a frame, facing the beach (+lx)
    for sgn in (-1.0, 1.0):
        g.cyl(f"{tag}_signpost", "frame", l / 2 + 95.0, sgn * 150.0, top, top + 264.0, 6.0)
        g.cyl(f"{tag}_signfoot", "stonedark", l / 2 + 95.0, sgn * 150.0, top - 2.0, top + 8.0, 18.0)
    g.box(f"{tag}_signframe", "frame", l / 2 + 95.0, 0.0, top + 254.0, top + 334.0, 12.0, 380.0)
    g.box(f"{tag}_signpanel", "warm", l / 2 + 99.0, 0.0, top + 262.0, top + 326.0, 6.0, 360.0)
    g.text(f"{tag}_bar_sign", "BAR", l / 2 + 104.0, 0.0, top + 294.0, 40.0, (255, 214, 160))
    g.light(f"{tag}_bar_light", 0.0, 0.0, ridge - 40.0, 900.0, 2000.0)
    bump("bars")


def fire_lounge(clear, f, tag, cx, cy):
    """A fire-pit lounge: stone pad on its sampled low ground, a steel fire bowl with a brass rim,
    embers, charred logs and cone flames behind a glass wind guard, cushioned benches, a kit sofa
    on a rug with a coffee table, festoons and a warm light."""
    got = patch_top(clear, f, cx, cy, 750.0, 750.0, lift=30.0, sink=90.0, what=f"{tag} fire")
    if got is None:
        return None
    top, zlo = got
    g = f.sub(cx, cy, 0.0)
    # the pad drum reaches the sampled low ground (it used to stop 90 cm under the top)
    g.cyl(f"{tag}_pad", "stonedark", 0.0, 0.0, zlo, top, 520.0)
    g.cyl(f"{tag}_padedge", "stone", 0.0, 0.0, top - 34.0, top + 3.0, 536.0)
    for i in range(16):
        a = math.radians(i * 22.5)
        g.boxc(f"{tag}_padseam", "stonedark", 470.0 * math.cos(a), 470.0 * math.sin(a), top + 0.5,
               90.0, 2.0, 1.4, yaw=math.degrees(a))
    # fire bowl: steel drum, brass rim, char bed, stone ring, embers, charred logs, flames
    g.cyl(f"{tag}_bowl", "frame", 0.0, 0.0, top - 20.0, top + 26.0, 132.0)
    g.cyl(f"{tag}_bowlrim", "brass", 0.0, 0.0, top + 24.0, top + 31.0, 140.0)
    g.cyl(f"{tag}_bowlchar", "black", 0.0, 0.0, top + 26.0, top + 33.0, 120.0)
    for i in range(12):
        a = math.radians(i * 30.0 + 8.0)
        g.boxc(f"{tag}_ringstone", "stone", 168.0 * math.cos(a), 168.0 * math.sin(a), top + 12.0,
               50.0, 32.0, 26.0, yaw=math.degrees(a) + 90.0)
    for i in range(10):
        a = math.radians(i * 36.0 + 20.0)
        rr = 40.0 + 55.0 * ((i * 37) % 10) / 10.0
        g.ell(f"{tag}_ember", "bulb" if i % 2 else "warm", rr * math.cos(a), rr * math.sin(a),
              top + 34.0, 12.0, 9.0, 4.0, yaw=math.degrees(a))
    for i, (a, zz) in enumerate(((15.0, 38.0), (75.0, 44.0), (135.0, 41.0), (195.0, 47.0))):
        gg = g.sub(0.0, 0.0, a)
        gg.rod(f"{tag}_log", "black", 0.0, 0.0, top + zz, 210.0, 9.0, pitch=90.0)
        gg.rod(f"{tag}_logend", "warm", 106.0, 0.0, top + zz, 4.0, 7.0, pitch=90.0)
    g.cone(f"{tag}_flame", "glow", 0.0, 0.0, top + 32.0, top + 96.0, 22.0, 3.0, 5, ry0=16.0, ry1=2.0)
    g.cone(f"{tag}_flamein", "warm", 4.0, -4.0, top + 32.0, top + 76.0, 13.0, 2.0, 4, ry0=9.0, ry1=1.5)
    # curved glass wind guard in brass posts
    for i in range(6):
        a = math.radians(i * 60.0 + 30.0)
        g.box(f"{tag}_guardglass", "glass", 200.0 * math.cos(a), 200.0 * math.sin(a),
              top + 30.0, top + 78.0, 190.0, 1.2, yaw=math.degrees(a) + 90.0)
        pa = a - math.radians(30.0)
        g.cyl(f"{tag}_guardpost", "brass", 200.0 * math.cos(pa), 200.0 * math.sin(pa),
              top + 30.0, top + 80.0, 2.4)
    # three cushioned benches round the fire
    for ba in (90.0, 210.0, 330.0):
        gg = g.sub(0.0, 0.0, ba)
        gg.box(f"{tag}_benchseat", "charcoal", 300.0, 0.0, top + 20.0, top + 34.0, 52.0, 250.0)
        gg.box(f"{tag}_benchcushion", "cushion", 300.0, 0.0, top + 33.0, top + 42.0, 48.0, 242.0)
        gg.box(f"{tag}_benchback", "charcoal", 322.0, 0.0, top + 34.0, top + 78.0, 12.0, 250.0, pitch=-8.0)
        for se in (-90.0, 90.0):
            gg.box(f"{tag}_benchleg", "frame", 300.0, se, top - 3.0, top + 21.0, 30.0, 30.0)
        bump("benches")
    # the sofa side: rug, a two-seat sofa facing the fire (kit when loaded), coffee table, lantern
    sg = g.sub(420.0, 0.0, 180.0)
    sg.box(f"{tag}_rug", "weave", 60.0, 0.0, top + 0.6, top + 2.6, 340.0, 300.0)
    if "sofa" in KIT:
        sg.mesh(f"{tag}_sofa", KIT["sofa"], kit_slots("sofa", KIT_SLOTS["sofa"]), 0.0, 0.0, top, yaw=-90.0)
    else:
        sg.box(f"{tag}_sofa_base", "frame", 0.0, 0.0, top - 3.0, top + 38.0, 80.0, 210.0)
        sg.box(f"{tag}_sofa_back", "frame", -37.0, 0.0, top + 38.0, top + 85.0, 14.0, 210.0)
        sg.box(f"{tag}_sofa_seat", "cushion", 2.0, 0.0, top + 35.0, top + 54.0, 70.0, 196.0)
        sg.box(f"{tag}_sofa_cush", "cushiondark", -26.0, 0.0, top + 51.0, top + 80.0, 12.0, 180.0, pitch=-10.0)
    bump("sofas")
    if "coffee_table" in KIT:
        sg.mesh(f"{tag}_table", KIT["coffee_table"], kit_slots("coffee_table", KIT_SLOTS["coffee_table"]),
                120.0, 0.0, top, yaw=90.0)
    else:
        sg.box(f"{tag}_tabletop", "marble", 120.0, 0.0, top + 36.0, top + 42.0, 110.0, 60.0)
        sg.box(f"{tag}_tableleg", "frame", 120.0, 0.0, top, top + 36.0, 6.0, 6.0)
    g.cyl(f"{tag}_lantern", "lantern", 300.0, 250.0, top + 66.0, top + 92.0, 10.0)
    g.cone(f"{tag}_lanterncap", "brass", 300.0, 250.0, top + 90.0, top + 104.0, 14.0, 5.0, 3)
    g.cyl(f"{tag}_lanternpost", "frame", 300.0, 250.0, top, top + 66.0, 3.0)
    # a fire-tool stand on the pad edge: brass stand, poker and brush handles
    g.cyl(f"{tag}_toolstand", "brass", 360.0, 190.0, top, top + 54.0, 5.0)
    for k in range(2):
        g.rod(f"{tag}_tool", "frame", 360.0 + (k - 0.5) * 8.0, 190.0, top + 45.0, 80.0, 1.2,
              pitch=24.0 - k * 8.0)
    g.ell(f"{tag}_tooltip", "brass", 360.0, 190.0, top + 70.0, 3.0, 3.0, 4.0)
    corners = [(cx - 700.0, cy - 700.0), (cx - 700.0, cy + 700.0),
               (cx + 700.0, cy + 700.0), (cx + 700.0, cy - 700.0)]
    festoon_run(clear, f, f"{tag}fest_", corners, closed=True)
    g.light(f"{tag}_fire_light", 0.0, 0.0, top + 190.0, 700.0, 1600.0, rgb=(255, 150, 80))
    bump("firepits")
    return top


def festoon_run(clear, f, tag, corners, closed=True):
    """Dark poles on traced ground at corners, with sagging lit wires (round cable, globe bulbs)."""
    bases = []
    for (lx, ly) in corners:
        gz = ground_at(clear, f, lx, ly)
        if gz is None:
            log(f"skip {tag} festoon: corner ({lx:.0f}, {ly:.0f}) water or no ground")
            return False
        bases.append(gz)
    tops = []
    for ((lx, ly), gz) in zip(corners, bases):
        f.cyl(f"{tag}_pole_base", "frame", lx, ly, gz, gz + 24.0, 8.0)
        f.cyl(f"{tag}_pole", "frame", lx, ly, gz + 20.0, gz + 330.0, 4.5)
        f.cyl(f"{tag}_pole_cap", "brass", lx, ly, gz + 324.0, gz + 332.0, 6.0)
        f.ell(f"{tag}_pole_tip", "bulb", lx, ly, gz + 338.0, 4.0, 4.0, 5.0)
        tops.append((lx, ly, gz + 326.0))
        bump("string_poles")
    pairs = [(tops[i], tops[(i + 1) % len(tops)]) for i in range(len(tops))]
    if not closed:
        pairs = pairs[:-1]
    for pi, (p0, p1) in enumerate(pairs):
        span = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        sag = min(42.0, span * 0.05)
        segs = 6
        pts = [(p0[0] + (p1[0] - p0[0]) * k / segs,
                p0[1] + (p1[1] - p0[1]) * k / segs,
                p0[2] + (p1[2] - p0[2]) * k / segs - sag * math.sin(math.pi * k / segs))
               for k in range(segs + 1)]
        for k in range(segs):
            a, b = pts[k], pts[k + 1]
            ax, ay = f.world(a[0], a[1])
            bx, by = f.world(b[0], b[1])
            f.b.rodw(f"{tag}_wire{pi}", "frame", ax, ay, a[2], bx, by, b[2], 0.8)
        for t in (0.2, 0.4, 0.6, 0.8):
            wx = p0[0] + (p1[0] - p0[0]) * t
            wy = p0[1] + (p1[1] - p0[1]) * t
            wz = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
            f.cyl(f"{tag}_strand_cap", "frame", wx, wy, wz - 7.0, wz, 1.6)
            f.ell(f"{tag}_strand_bulb", "bulb", wx, wy, wz - 12.0, 4.0, 4.0, 5.0)
            bump("string_bulbs")
    return True


def hammock_at(clear, f, tag, cx, cy, yaw):
    """Two posts and a sagging cloth sling (gathered at the ends, a pillow at one), on its own patch."""
    got = patch_top(clear, f, cx, cy, 260.0, 130.0, lift=40.0, sink=60.0, what=f"{tag} hammock")
    if got is None:
        return
    top, zlo = got
    g = f.sub(cx, cy, yaw)
    for sgn in (-1.0, 1.0):
        g.cyl(f"{tag}_postbase", "stonedark", sgn * 175.0, 0.0, zlo, top + 16.0, 13.0)
        g.cyl(f"{tag}_post", "frame", sgn * 175.0, 0.0, top + 8.0, top + 138.0, 8.0)
        g.cyl(f"{tag}_hook", "brass", sgn * 167.0, 0.0, top + 118.0, top + 124.0, 3.0, ry=2.0)
        g.ell(f"{tag}_knob", "brass", sgn * 175.0, 0.0, top + 142.0, 10.0, 10.0, 10.0)
    segs = 12
    span = 330.0
    for i in range(segs):
        t0, t1 = i / float(segs), (i + 1) / float(segs)
        x0, x1 = -span / 2 + span * t0, -span / 2 + span * t1
        z0 = top + 120.0 - 62.0 * math.sin(math.pi * t0)
        z1 = top + 120.0 - 62.0 * math.sin(math.pi * t1)
        ln = math.hypot(x1 - x0, z1 - z0) + 8.0
        pitch = -math.degrees(math.asin(max(-1.0, min(1.0, (z1 - z0) / ln))))
        wid = 76.0 * max(0.25, math.sin(math.pi * (t0 + t1) / 2.0) ** 0.4)
        g.box(f"{tag}_cloth", "sage", (x0 + x1) / 2.0, 0.0, (z0 + z1) / 2.0 - 3.0,
              (z0 + z1) / 2.0 + 3.0, ln, wid, pitch=pitch)
        for se in (-1.0, 1.0):
            g.box(f"{tag}_hem", "navy", (x0 + x1) / 2.0, se * wid / 2.0, (z0 + z1) / 2.0 - 5.5,
                  (z0 + z1) / 2.0 - 2.5, ln, 3.0, pitch=pitch)
    g.ell(f"{tag}_pillow", "ivory", -span / 2 + 62.0, 0.0, top + 94.0, 20.0, 24.0, 10.0)
    bump("hammocks")


def lantern_post(f, tag, lx, ly, base, h=210.0):
    """A slim dark lantern post: stone foot, brass collars, an L arm with a brace and a hanging
    glass globe (lit) under a brass shade."""
    f.cyl(f"{tag}_foot", "stonedark", lx, ly, base - 6.0, base + 12.0, 18.0)
    f.cyl(f"{tag}_footcap", "brass", lx, ly, base + 10.0, base + 16.0, 12.0)
    f.cyl(f"{tag}_post", "frame", lx, ly, base + 14.0, base + h, 5.0)
    f.cyl(f"{tag}_collar", "brass", lx, ly, base + h - 18.0, base + h - 10.0, 8.0)
    f.box(f"{tag}_arm", "frame", lx + 45.0, ly, base + h - 6.0, base + h + 2.0, 90.0, 6.0)
    ax, ay = f.world(lx + 8.0, ly)
    bx, by = f.world(lx + 74.0, ly)
    f.b.rodw(f"{tag}_brace", "frame", ax, ay, base + h - 44.0, bx, by, base + h - 7.0, 2.0)
    px, py = f.world(lx + 78.0, ly)
    f.b.cyl(f"{tag}_cord", "frame", px, py, base + h - 24.0, 16.0, 1.5, f.yaw)
    f.b.cone(f"{tag}_shade", "brass", px, py, base + h - 46.0, base + h - 30.0, 14.0, 4.0, 3)
    f.b.ell(f"{tag}_globe", "glass", px, py, base + h - 54.0, 9.0, 9.0, 10.0)
    f.b.ell(f"{tag}_bulb", "bulb", px, py, base + h - 54.0, 4.0, 4.0, 5.0)
    f.b.ell(f"{tag}_finial", "brass", px, py, base + h - 64.0, 2.5, 2.5, 3.5)
    bump("lanterns")


def planter_shrub(f, tag, lx, ly, top, big=False):
    """A tapered stone planter with a rim and dark soil, a real shrub (kit mesh when loaded) and
    a small uplight."""
    r = 85.0 if big else 58.0
    for i in range(3):
        rr = r + 5.0 - i * 2.0
        f.cyl(f"{tag}_pot{i}", "planter", lx, ly, top + i * 17.0, top + (i + 1) * 17.0 + 1.0, rr)
    f.cyl(f"{tag}_rim", "stonelight", lx, ly, top + 48.0, top + 56.0, r + 5.0)
    f.cyl(f"{tag}_soil", "black", lx, ly, top + 52.0, top + 58.0, r - 8.0)
    if "shrub" in KIT:
        f.mesh(f"{tag}_shrub", KIT["shrub"], None, lx, ly, top + 57.0,
               yaw=float((int(lx) * 7 + 23) % 360), s=0.55 if big else 0.42)
    else:
        f.ell(f"{tag}_bush", "leaf", lx, ly, top + 105.0, r * 0.85, r * 0.85, 52.0)
        f.ell(f"{tag}_bush2", "leafb", lx + r * 0.3, ly - r * 0.2, top + 88.0, r * 0.5, r * 0.5, 34.0)
    f.ell(f"{tag}_uplight", "glow", lx + r * 0.45, ly, top + 60.0, 3.0, 3.0, 2.0)
    bump("planters")


def lounger(f, tag, lx, ly, top, yaw=0.0):
    """A sun lounger facing local +x: the kit lounge chair when loaded, else a framed lounger with
    a raised back; a lit candle lantern beside it on the deck."""
    g = f.sub(lx, ly, yaw)
    if "lounge_chair" in KIT:
        f.mesh(f"{tag}kit", KIT["lounge_chair"], kit_slots("lounge_chair", KIT_SLOTS["lounge_chair"]),
               lx, ly, top, yaw=yaw - 90.0)
    else:
        for sx in (-70.0, 70.0):
            for sy in (-26.0, 26.0):
                g.box(f"{tag}_leg", "frame", sx, sy, top - 3.0, top + 20.0, 5.0, 5.0)
        g.box(f"{tag}_frame", "frame", 0.0, 0.0, top + 18.0, top + 24.0, 180.0, 62.0)
        g.box(f"{tag}_bed", "cushion", 0.0, 0.0, top + 22.0, top + 38.0, 174.0, 56.0)
        g.box(f"{tag}_rest", "cushion", -66.0, 0.0, top + 38.0, top + 74.0, 56.0, 56.0, pitch=-28.0)
        g.box(f"{tag}_towel", "ivory", 30.0, 0.0, top + 37.0, top + 42.0, 70.0, 48.0)
    g.cyl(f"{tag}_candlebase", "brass", 20.0, 58.0, top, top + 26.0, 7.0)
    g.cyl(f"{tag}_candle", "lantern", 20.0, 58.0, top + 24.0, top + 42.0, 6.0)
    g.cone(f"{tag}_candlecap", "brass", 20.0, 58.0, top + 40.0, top + 48.0, 8.0, 3.0, 2)
    bump("loungers")


def umbrella_at(f, tag, lx, ly, top):
    """A market umbrella: stone base, dark pole with a brass crank, a ribbed cone canopy with a
    hanging valance and a brass finial."""
    f.cyl(f"{tag}_base", "stonedark", lx, ly, top - 3.0, top + 12.0, 44.0)
    f.cyl(f"{tag}_basecap", "stonelight", lx, ly, top + 10.0, top + 16.0, 36.0)
    f.cyl(f"{tag}_pole", "frame", lx, ly, top + 12.0, top + 250.0, 4.0)
    f.cyl(f"{tag}_crank", "brass", lx, ly, top + 96.0, top + 104.0, 7.0)
    f.cone(f"{tag}_canopy", "canvas", lx, ly, top + 206.0, top + 266.0, 172.0, 18.0, 10)
    ax, ay = f.world(lx, ly)
    for i in range(8):
        a = math.radians(i * 45.0)
        bx, by = f.world(lx + 168.0 * math.cos(a), ly + 168.0 * math.sin(a))
        f.b.rodw(f"{tag}_rib", "frame", ax, ay, top + 262.0, bx, by, top + 208.0, 1.2)
        mx, my = (ax + bx) / 2.0, (ay + by) / 2.0
        f.b.box(f"{tag}_valance", "canvas", mx, my, top + 200.0, 2.0, 132.0, 16.0,
                math.degrees(a) + 90.0)
    f.ell(f"{tag}_finial", "brass", lx, ly, top + 272.0, 7.0, 7.0, 9.0)
    bump("umbrellas")


def sign_blade(clear, f, tag, lx, ly, name):
    """The camp entrance sign: stone piers with brass-lit caps, a framed warm lit panel facing
    inland (-lx, where guests arrive), planters and two uplights at its feet."""
    got = patch_top(clear, f, lx, ly, 250.0, 420.0, lift=20.0, sink=80.0, what=f"{tag} sign")
    if got is None:
        return
    top, zlo = got
    for sgn in (-1.0, 1.0):
        f.box(f"{tag}_pier", "stone", lx, ly + sgn * 280.0, zlo, top + 250.0, 70.0, 70.0)
        f.box(f"{tag}_pierband", "stonedark", lx, ly + sgn * 280.0, top + 180.0, top + 196.0, 74.0, 74.0)
        f.box(f"{tag}_piercap", "stonelight", lx, ly + sgn * 280.0, top + 250.0, top + 266.0, 80.0, 80.0)
        f.ell(f"{tag}_pierlight", "bulb", lx, ly + sgn * 280.0, top + 271.0, 5.0, 5.0, 4.0)
    f.box(f"{tag}_panel_frame", "frame", lx, ly, top + 80.0, top + 260.0, 26.0, 540.0)
    f.box(f"{tag}_panel", "warm", lx - 10.0, ly, top + 96.0, top + 244.0, 10.0, 500.0)
    f.box(f"{tag}_panel_trim", "navy", lx - 16.0, ly, top + 80.0, top + 96.0, 4.0, 520.0)
    f.text(f"{tag}_name", name, lx - 18.0, ly, top + 185.0, 44.0, (255, 214, 160), yaw=180.0)
    f.text(f"{tag}_sub", "G L A M P I N G", lx - 18.0, ly, top + 128.0, 24.0, (230, 225, 210), yaw=180.0)
    for sgn in (-1.0, 1.0):
        f.cyl(f"{tag}_plantpot", "planter", lx + 70.0, ly + sgn * 380.0, zlo, top + 44.0, 34.0)
        f.ell(f"{tag}_plantshrub", "leaf", lx + 70.0, ly + sgn * 380.0, top + 70.0, 30.0, 30.0, 26.0)
        f.ell(f"{tag}_uplight", "glow", lx + 40.0, ly + sgn * 330.0, top + 9.0, 3.0, 3.0, 2.0)
    bump("entrance_signs")


def build_camp(b, clear, f, tag, name, path_lxs, path_zs):
    """The whole camp, each structure on its own sampled ground patch: tents, bar, fire, hammocks,
    sign, planting, festoons, and the path down to the beach."""
    tents = [(-1600.0, -2200.0), (-1600.0, 2200.0), (-200.0, -1500.0),
             (-200.0, 1500.0), (1300.0, -800.0)]
    for i, (cx, cy) in enumerate(tents):
        got = patch_top(clear, f, cx, cy, 660.0, 520.0, lift=45.0, sink=80.0, what=f"{tag} tent{i}")
        if got is None:
            log(f"camp {name}: tent {i} skipped, rest of the camp still builds")
            continue
        top, zlo = got
        safari_tent(clear, f, f"{tag}tent_", cx, cy, top, zlo)
    got = patch_top(clear, f, 1500.0, -2300.0, 810.0, 670.0, lift=45.0, sink=80.0, what=f"{tag} bar")
    if got is None:
        log(f"camp {name}: bar tent skipped, rest of the camp still builds")
    else:
        bar_tent(clear, f, f"{tag}bar_", 1500.0, -2300.0, got[0], got[1])
    fire_top = fire_lounge(clear, f, f"{tag}fire_", 1100.0, 1500.0)
    if fire_top is None:
        log(f"camp {name}: fire lounge skipped, rest of the camp still builds")
    for i, (hx, hy, hyaw) in enumerate(((-950.0, -850.0, 0.0), (-950.0, 850.0, 0.0),
                                       (2200.0, -600.0, 0.0))):
        hammock_at(clear, f, f"{tag}hammock_", hx, hy, hyaw)
    sign_blade(clear, f, f"{tag}gate_", -2500.0, 0.0, name)
    # the walk up the middle: chamfered stone discs from the gate to the front edge, on traced ground
    discs = 0
    for i in range(9):
        wx = -2200.0 + i * 550.0
        gz = ground_at(clear, f, wx, 0.0)
        if gz is None:
            continue
        f.cyl(f"{tag}_walkbase", "stonedark", wx, 0.0, gz - 4.0, gz + 12.0, 78.0)
        f.cyl(f"{tag}_walk", "stone", wx, 0.0, gz + 10.0, gz + 16.0, 72.0)
        discs += 1
    bump("walk_discs", discs)
    # lantern posts along the walk, alternating sides, each on traced ground
    for i, wx in enumerate((-1500.0, -500.0, 500.0, 1500.0)):
        gz = ground_at(clear, f, wx, 250.0 if i % 2 else -250.0)
        if gz is None:
            log(f"camp {name}: walk lantern {i} skipped (no ground)")
            continue
        lantern_post(f, f"{tag}walklamp_", wx, 250.0 if i % 2 else -250.0, gz)
    # palms on stone rings with uplights, and planters, at the camp corners (each on traced ground)
    for i, (px, py) in enumerate(((-2400.0, 3400.0), (-2400.0, -3400.0),
                                 (2400.0, 3400.0), (2400.0, -3400.0))):
        gz = ground_at(clear, f, px, py)
        if gz is None:
            log(f"camp {name}: corner palm {i} skipped (no ground)")
            continue
        f.cyl(f"{tag}_palmring{i}", "stonedark", px, py, gz - 2.0, gz + 10.0, 62.0)
        f.palm(f"{tag}_cornerpalm{i}", px, py, gz, 0.85)
        f.ell(f"{tag}_palmuplight{i}", "glow", px + 40.0, py, gz + 12.0, 4.0, 4.0, 3.0)
    for i, (px, py) in enumerate(((-2500.0, 900.0), (-2500.0, -900.0), (2500.0, 900.0))):
        gz = ground_at(clear, f, px, py)
        if gz is None:
            log(f"camp {name}: planter {i} skipped (no ground)")
            continue
        planter_shrub(f, f"{tag}plant{i}_", px, py, gz, big=(i == 0))
    # a warm light over the middle of the camp, hung in the air between the festoon poles
    midz = ground_at(clear, f, 0.0, 0.0)
    if midz is not None:
        f.light(f"{tag}mid_light", 0.0, 0.0, midz + 380.0, 600.0, 2000.0)
    # the path down to the beach, from the front edge toward the water
    end = build_path(clear, f, tag, path_lxs, path_zs)
    log(f"built camp {name}: tents, bar tent, fire lounge, hammocks, gate sign, beach path"
        f"{' with view deck' if end else ''}")
    bump("camps")


def build_path(clear, f, tag, lxs, zss):
    """Stone stair toward the water (treads with nosings, solid blocks, lanterns every fourth and
    grass tufts), then a view deck just inside the waterline: round stone drum, entry steps, glass
    rail, kit loungers, umbrella, side table and lantern."""
    if not lxs:
        return False
    # The path stops at the first wet sample, so a deck 7 m past the last dry step is normally in
    # the water (the old code never built one). Find the waterline ahead and stand the deck 90 cm
    # inside it, dropping the path steps the deck would cover.
    wet = None
    dd = lxs[-1] + 120.0
    while dd <= lxs[-1] + 7000.0:
        gx, gy = f.world(dd, 0.0)
        zz = clear.ground(gx, gy)
        if zz is None or zz <= WATER_Z + 60.0:
            wet = dd
            break
        dd += 120.0
    ex = lxs[-1] + 700.0 if wet is None else max(wet - 520.0, lxs[0] + 430.0)
    keep = [(sx, sz) for sx, sz in zip(lxs, zss) if sx <= ex - 490.0] or [(lxs[0], zss[0])]
    for i, (sx, sz) in enumerate(keep):
        wide = 210.0 if i % 3 == 0 else 170.0
        zb = min(sz, keep[i + 1][1] if i + 1 < len(keep) else sz - 60.0) - 26.0
        f.box(f"{tag}_stepblock", "stonedark", sx, 0.0, zb, sz + 6.0, 240.0, wide)
        f.box(f"{tag}_step", "stonelight", sx, 0.0, sz + 4.0, sz + 10.0, 244.0, wide)
        f.box(f"{tag}_stepnose", "stonedark", sx + 118.0, 0.0, sz - 3.0, sz + 10.6, 8.0, wide + 2.0)
        if i % 4 == 0:
            gz = ground_at(clear, f, sx, 170.0 if (i // 4) % 2 else -170.0)
            if gz is None:
                log(f"path lantern {i} skipped (no ground beside the step)")
            else:
                lantern_post(f, f"{tag}pathlamp_", sx, 170.0 if (i // 4) % 2 else -170.0, gz, h=170.0)
        if i % 5 == 2:
            for se in (-1.0, 1.0):
                gx, gy = sx, se * (wide / 2.0 + 45.0)
                gz2 = ground_at(clear, f, gx, gy)
                if gz2 is None:
                    continue
                for k in range(3):
                    f.cone("grass", "leaf", gx + (k - 1) * 6.0, gy + (k - 1) * 5.0,
                           gz2 - 2.0, gz2 + 26.0, 2.0, 0.6, 2)
    bump("path_steps", len(keep))
    flat = max(z for (_s, z) in keep[-3:]) - min(z for (_s, z) in keep[-3:]) <= 150.0 \
        and keep[-1][1] > WATER_Z + MIN_ABOVE
    if not flat:
        log("path ends on the slope: no view deck (ground too steep or too close to the water)")
        return False
    # the deck stands past the last step on untested ground: sample on the 430 cm circle, not its
    # bounding square's corners (those were 608 cm out), plus the centre
    ez = [ground_at(clear, f, ex + 430.0 * math.cos(math.radians(i * 45.0)),
                    430.0 * math.sin(math.radians(i * 45.0))) for i in range(8)]
    ez.append(ground_at(clear, f, ex, 0.0))
    if any(z is None for z in ez):
        log(f"path ends without a view deck (no ground under the deck site at lx {ex:.0f})")
        return False
    if max(ez) - min(ez) > 250.0 or min(ez) <= WATER_Z + MIN_ABOVE:
        log("path ends without a view deck (deck site too steep or too close to the water)")
        return False
    dtop = max(keep[-1][1], max(ez)) + 12.0
    dzlo = min(keep[-1][1], min(ez)) - 92.0
    g = f.sub(ex, 0.0, 0.0)
    # round stone drum: retaining base to the sampled low ground, a top slab, a paver border
    g.cyl(f"{tag}_vbase", "stonedark", 0.0, 0.0, dzlo, dtop - 14.0, 408.0)
    g.cyl(f"{tag}_vpad", "stonelight", 0.0, 0.0, dtop - 16.0, dtop, 430.0)
    for i in range(16):
        a = math.radians(i * 22.5)
        g.boxc(f"{tag}_vbord", "stonedark", 405.0 * math.cos(a), 405.0 * math.sin(a), dtop + 0.5,
               40.0, 118.0, 2.0, yaw=math.degrees(a))
    # entry steps from the last path tread down or up to the deck top
    drop = dtop - keep[-1][1]
    if abs(drop) > 8.0:
        nst = max(1, min(5, int(math.ceil(abs(drop) / 26.0))))
        for k in range(1, nst + 1):
            tx = ex - 430.0 - 58.0 * (k - 0.5)
            tk = dtop - drop * k / (nst + 1.0)
            tnext = dtop - drop * (k + 1) / (nst + 1.0)
            f.box(f"{tag}_vestep", "stonelight", tx, 0.0, min(tk, tnext) - 26.0, tk, 58.0, 230.0)
            f.box(f"{tag}_vestepnose", "stonedark", tx + 26.0, 0.0, tk - 3.0, tk + 0.6, 6.0, 232.0)
    # glass rail round everything but the entry side (-lx)
    nseg = 14
    a0, a1 = math.radians(-155.0), math.radians(155.0)
    for i in range(nseg):
        aa = a0 + (a1 - a0) * i / nseg
        ab = a0 + (a1 - a0) * (i + 1) / nseg
        p0 = (420.0 * math.cos(aa), 420.0 * math.sin(aa))
        p1 = (420.0 * math.cos(ab), 420.0 * math.sin(ab))
        mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        g.box(f"{tag}_vrailshoe", "frame", mx, my, dtop, dtop + 10.0, ln, 7.0, yaw=ang)
        g.box(f"{tag}_vrailglass", "glass", mx, my, dtop + 10.0, dtop + 82.0, ln - 4.0, 1.2, yaw=ang)
        g.box(f"{tag}_vrailcap", "frame", mx, my, dtop + 82.0, dtop + 90.0, ln + 4.0, 9.0, yaw=ang)
        g.box(f"{tag}_vrailpost", "frame", p0[0], p0[1], dtop, dtop + 90.0, 5.0, 5.0)
    g.box(f"{tag}_vrailpost", "frame", 420.0 * math.cos(a1), 420.0 * math.sin(a1), dtop, dtop + 90.0, 5.0, 5.0)
    # keep the furniture inside the rail: the lantern moves 35 cm in (logged), the rest already fits
    log("view deck: lantern moved from (330, -260) to (300, -240) so the new glass rail clears it")
    lounger(f, f"{tag}vl0_", ex - 120.0, -140.0, dtop, yaw=0.0)
    lounger(f, f"{tag}vl1_", ex - 120.0, 140.0, dtop, yaw=0.0)
    if "side_table" in KIT:
        g.mesh(f"{tag}_vtable", KIT["side_table"], kit_slots("side_table", KIT_SLOTS["side_table"]),
               -40.0, 0.0, dtop, yaw=30.0)
    umbrella_at(f, f"{tag}vumb_", ex + 180.0, 0.0, dtop)
    lantern_post(f, f"{tag}vend_", ex + 300.0, -240.0, dtop)
    g.light(f"{tag}_view_light", 0.0, 0.0, dtop + 320.0, 400.0, 1000.0)
    bump("view_decks")
    return True


# ------------------------------------------------------------------ run
def main():
    load_materials()
    # Far-coast dry land sits inside city_clear's coarse bay-water plan rectangles (the
    # beach_far_coast.py precedent), so allow_water=True; the dry-ground sampling below is the
    # real water guard, and nothing is ever built over water.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    removed = 0
    for a in ea.get_all_level_actors():
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
            removed += 1
    log(f"removed {removed} actors with prefix {P}")

    b = Batch()
    built = []
    for h in HEADINGS:
        if len(built) >= MAXB:
            break
        shore_r = find_shore(clear, h)
        if shore_r is None:
            log(f"skip heading {h:.0f}: no waterline found marching {R_MARCH0:.0f}..{R_MARCH1:.0f}")
            continue
        r = math.radians(h)
        cx, cy = (shore_r + CAMP_INLAND) * math.cos(r), (shore_r + CAMP_INLAND) * math.sin(r)
        yaw = (h + 180.0) % 360.0
        tag = f"c{len(built):02d}_"
        name = NAMES[len(built) % len(NAMES)]
        if any(math.hypot(cx - bx, cy - by) < MIN_SPACING for (bx, by) in built):
            log(f"skip heading {h:.0f} ({name}): within {MIN_SPACING / 100:.0f} m of a built camp")
            continue
        if RWK.rw_keepout(cx, cy):
            log(f"skip heading {h:.0f} ({name}): camp centre inside the River Walk keep-out")
            continue
        corners = [rel(cx, cy, yaw, lx, ly) for lx in (LX0, LX1) for ly in (-LYH, LYH)]
        if any(RWK.rw_keepout(px, py) for (px, py) in corners):
            log(f"skip heading {h:.0f} ({name}): a footprint corner inside the River Walk keep-out")
            continue
        if PORT_BOX[0] <= cx <= PORT_BOX[1] and PORT_BOX[2] <= cy <= PORT_BOX[3]:
            log(f"skip heading {h:.0f} ({name}): inside the port search box (piers and shipping)")
            continue
        zs, misses = sample_grid(clear, cx, cy, yaw, LX0, LX1, -LYH, LYH)
        if misses:
            log(f"skip heading {h:.0f} ({name}): {misses}/49 samples water or no ground")
            continue
        zmin, zmax = min(zs), max(zs)
        if zmin <= WATER_Z + MIN_ABOVE:
            log(f"skip heading {h:.0f} ({name}): ground reaches the surf (min {zmin:.0f})")
            continue
        if zmax - zmin > MAX_RANGE:
            log(f"skip heading {h:.0f} ({name}): too steep (range {zmax - zmin:.0f} cm over the camp)")
            continue
        # the beach path: sample from the front edge toward the water; every step stands on
        # traced ground and the path stops where the ground meets the water
        path_lxs, path_zs = [], []
        d = LX1 + 300.0
        while d <= LX1 + PATH_REACH:
            px, py = rel(cx, cy, yaw, d, 0.0)
            z = clear.ground(px, py)
            if z is None or z <= WATER_Z + 60.0:
                break
            path_lxs.append(d)
            path_zs.append(z)
            d += 350.0
        if len(path_lxs) < 3:
            log(f"skip heading {h:.0f} ({name}): no beach within reach (path found {len(path_lxs)} steps)")
            continue
        zlo = zmin - 80.0
        # the ridge is zmax + 45 + 460, the palms stand ~10 m: the box covers them (it used to be +700)
        ztop = zmax + 1600.0
        x0, x1, y0, y1 = world_aabb(cx, cy, yaw, LX0 - 300.0, LX1 + 300.0, -LYH - 300.0, LYH + 300.0)
        if not clear.is_clear(x0, x1, y0, y1, zlo, ztop, 50.0, what=f"{tag} {name} camp"):
            continue
        # the path box holds the view deck, its rail, umbrella and light: cover the tallest of them
        ptop = max(zmax, max(path_zs)) + 1500.0
        px0, px1, py0, py1 = world_aabb(cx, cy, yaw, LX1, LX1 + PATH_REACH + 1200.0, -500.0, 500.0)
        if not clear.is_clear(px0, px1, py0, py1, WATER_Z, ptop, 50.0,
                              what=f"{tag} {name} beach path"):
            continue
        f = Frame(b, cx, cy, yaw)
        build_camp(b, clear, f, tag, name, path_lxs, path_zs)
        clear.claim(x0, x1, y0, y1, zlo, ztop)
        clear.claim(px0, px1, py0, py1, WATER_Z, ptop)
        built.append((cx, cy))
        bump("camps_built")
        log(f"built {name} at ({cx:.0f}, {cy:.0f}) facing {yaw:.0f} deg "
            f"(heading {h:.0f}, waterline r {shore_r:.0f}, ground {zmin:.0f}..{zmax:.0f}, "
            f"{len(path_lxs)} path steps)")
    b.flush()
    log(f"done: {len(built)} camps, {COUNT}")
    if not built:
        log("WARNING: no glamping camp found a clear far-coast site this run; nothing was built")


try:
    main()
except Exception:
    log("ERROR")
    log(traceback.format_exc())
with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print("PAR_GLAMPING DONE")
