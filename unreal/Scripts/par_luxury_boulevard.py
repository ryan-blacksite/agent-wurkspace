"""par_luxury_boulevard: a Rodeo Drive-style luxury shopping boulevard in Uptown (job 555).

SWARM.md table row 555, word for word:
"| 555 | `par_luxury_boulevard` | A Rodeo Drive-style luxury shopping boulevard in Uptown: palm-lined median,
glass shopfronts with invented names, awnings, valet stands, flower planters | `plbx_` |
`City/Paradise/LuxuryBoulevard` |  | open |"

SWARM.md, "Utopia nights out (550-569, Dec 13): add-only", the lines that bind this job, word for word:
"Same rules as 418-423: additions only, your own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)`, skip and log where that finds nothing usable. Invented names, no
people, no real brands, no browns on furniture, never Ryan's tower, never inside another job's footprint,
and keep clear of every earlier paradise and hangout job's pieces (read their prefixes at run time).
[...] 555 keeps the boulevard's road and kerbs; pieces go on pavements and the median only. Every
RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by another AI family). No final
pass."

Photoreal pass (job 598, Dec 13), edited in place: same prefix, folder and placements. What changed:
- Materials and thickness: real construction layers instead of single slabs - a granite base course and a
  projecting stone coping on the median kerbs; a recessed entry with a stone step, brass threshold and a
  layered fascia with brass beads and a projecting cornice on the shopfronts; a granite plinth and a
  two-step cap on the boulevard signs.
- Lit glass: a warm ceiling cove, recessed downlight lenses, under-shelf light strips and a brass-drop
  chandelier inside each boutique; the entry is recessed behind its own frame with a threshold plate, kick
  plate, hinges and pull; glass domes over the pedestal items.
- No browns: the shop, valet and boulevard lettering moved from brown to warm champagne (255, 232, 190 /
  255, 220, 170 / 255, 220, 176). Every material is still an existing project asset (no new assets).
- Bugs fixed: the boulevard signs were blocked at their starting spot by the first east shopfront's
  claim, so each sign now scans along its run for the nearest flat, clear spot and logs where it lands;
  the shop roof, roof cap, plinth, apron and awning overhung the box checked with city_clear by up to
  30 cm and are trimmed to it; the valet canopy glow edge poked 3 cm past its claim; the awning valance
  ran through its poles.
- Clearance: the flower trough's claim now covers its rim (the rim was 4 cm wider than the checked box),
  and the median crown box uses the palm mesh's own bounds (height and crown radius read when it loads)
  instead of a guessed radius.
- Detail added: a striped awning with a brass front bar and a scalloped hem; a panelled back wall with a
  chair rail and brass reveals; a brass-edged rug; a counter with a register, foot rail, vase and flowers;
  a valet podium with a framed sign, bell and rail; an umbrella with ribs and a scalloped hem; a canopy
  fascia band, corner sleeves and downlights; a stone tree surround, a fuller flower ring and a
  brass-bezelled uplight in every median bed.
Nothing moved except the boulevard signs, which may shift along the pavement to a clear spot (logged).

Which boulevard, and why not job 68's Halcyon Boulevard: Halcyon (the cross street y 34500..37500) already
has job 68's topiary-and-hedge median, palms, lanterns and cafe terraces, and upl_ put its median palm
beds on Uptown's other cross streets (job 87, deliberately not the boulevard). The B-C avenue (x
-31330..-28330, centre -29830, one of the downtown avenues `outskirts_plan.NEW_AVENUES` carries north
through Uptown, picked at run time as the avenue nearest `district_plan.DISTRICTS["uptown"]["centre"]`)
has no median yet and its carriageway centre and pavements are job 34's only. So this job makes that
avenue the luxury shopping boulevard: a new palm-lined median down its centre line and glass shopfront
pavilions on its pavements, crossing Halcyon as a kept-clear junction (13 m of clear street at every
crossing, so no job 68 piece is touched). The boulevard's road and kerbs are never touched: every piece
stands either on a traced job-34 sidewalk top (`oroadx_walk_*` / `oroadx_base_course`, read with a short
downward trace the way job 68's `Site.under` does) or on a traced job-34 carriageway top in the centre
line (`oroadx_asph_*`, the median). A spot whose traced surface is not one of those is skipped and logged.
No cars: a parked car would stand on the road, which this job may not use.

What it builds (label prefix plbx_, folder City/Paradise/LuxuryBoulevard, existing materials only, no new
assets, no people, no real brands, nothing hidden, nothing removed except its own prefix):
- Glass shopfront pavilions on the back strip of both pavements (10 m long, about 2 m deep, 3.6 m tall, front
  glass at the pavement's street edge of the back strip, stone plinth and front apron sunk into the
  pavement grade): black mullions, a framed glass door with a brass pull, cream-stone back wall with two
  steel display shelves of boxed luxury goods, two display pedestals and a display table on a red rug,
  a sales counter,
  ceiling downlights and one warm point light inside, a striped cream/sage/navy awning on brass
  poles over a stone apron, and the boutique's invented name lit on the fascia. At most two per pavement
  side per run (12 in all), each with at least 18 m of clear pavement to the next.
- Valet stands on the pavement beside a shopfront (one per pavement side per run at most): black podium
  with stone top, lit VALET panel, umbrella, and a flat black canopy on four brass posts over it with a
  glowing front edge. No carpet to the kerb (a flat runner floats on the pitched sidewalk) and no car.
- Flower planters on the pavement furniture strip between job 34's trees: carved stone troughs with soil,
  white and gold flowers and leaves (at most four per pavement side per run).
- A palm-lined median: stone-edged beds (2.1 m wide) on the carriageway centre line every 12 m, each with
  a royal palm (SM_ext_palm, the mesh jobs 68/87 use), a flower ring, a stone tree surround and an
  in-grade uplight lens (a shadowless spot up the trunk every second palm). Beds stop 13 m short of every
  junction.
- Two "BOULEVARD MERIDIAN" stone signs on the east pavement at the boulevard's south and north ends.
Every footprint is checked with `city_clear.Clearance` before anything is built there and claimed after
(`Site.street_clear`: `Clearance.blocked_by` with job 68/87's street-slab exception - a pitched job-34
sidewalk or carriageway slab whose box tops out within 25 cm of the piece's foot is the surface the piece
stands on, not an obstacle; anything else in the box blocks). Blocked, steep or ungrounded spots are
skipped and logged. Repeated parts are instanced (one ISM actor per part, mesh and material); lights cast
no shadows.

Run in the live editor (PC session only, after jobs 34, 35 and 80):
    py "Scripts/par_luxury_boulevard.py"
Log: par_luxury_boulevard.txt next to this script. Safe to re-run: it destroys every plbx_ actor first
(after the existing-material check passes, so a missing material stops the run before anything is lost).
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

P = "plbx_"
FOLDER = "City/Paradise/LuxuryBoulevard"
LOG_PATH = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
PALM = "/Game/Exterior/Props/SM_ext_palm"        # ~9.5 m royal palm, pivot at the base (jobs 68/87)

SF = "/Game/City/Storefronts/"
SFM = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
# Existing materials only, first choice first. Every path was checked against unreal/Content on this
# branch. A key with no loadable path stops the run before anything is destroyed (RULES.md item 8).
MATS = {
    "stone": [SFM + "MI_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White", "/Game/City/Plazas/M_PLZ_Stone"],
    "paving": [SFM + "MI_SF_Paving", "/Game/City/Plazas/M_PLZ_Stone"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite", SFM + "MI_SF_Stone", "/Game/City/Grid/MI_Grid_Granite"],
    "kerb": ["/Game/City/Grid/MI_Grid_Granite", "/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": [SF + "M_SF_Glass"],
    "black": [SFM + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "steel": [LX + "M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "brass": [SFM + "MI_SF_BrassGold"],
    "cream": [SFM + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy", SFM + "MI_SF_AwningCream"],
    "sage": [LX + "M_Lifex_UmbSage", SFM + "MI_SF_AwningCream"],
    "stone_top": [LX + "M_Lifex_TableTop", SFM + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SFM + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA", LX + "M_Lifex_Leaf"],
    "bark": ["/Game/Bay/ParkDetail/MI_ParkX_BarkDark", LX + "MI_Lifex_BarkDark"],
    "flower_w": [LX + "M_Lifex_FlowerWhite"],
    "flower_g": [LX + "M_Lifex_FlowerGold"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", "/Game/City/Signage/M_SGN_GlowWarm"],
    "warmstrip": [SF + "M_SF_WarmStrip", LX + "M_Lifex_BulbWarm"],
    "warmdisc": [SFM + "MI_SF_WarmDisc", LX + "M_Lifex_BulbWarm"],
    "shelfglow": [LX + "M_Lifex_ShelfGlow", SF + "M_SF_WarmStrip"],
    "ceiling": [SFM + "MI_SF_Ceiling", SFM + "MI_SF_PaleStone"],
    "uplight": [LX + "M_Lifex_UplightLens", LX + "M_Lifex_BulbWarm"],
    "carpet": [LX + "M_Lifex_AwningRed", "/Game/City/RealBuildings/M_RBT_Awning2"],
}
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_PLAIN = "/Game/City/Storefronts/M_SF_Text"

# Invented boutique names (no real brands); at most twelve shopfronts are ever built, one name each.
SHOP_NAMES = ["MAISON VERRE", "ATELIER LUMIERE", "BOUTIQUE OPALE", "GALERIE SOLAIRE",
              "MAISON CRISTAL", "ATELIER MERIDIAN", "BOUTIQUE AURELIA", "MAISON VELMONT",
              "SALON LUMINA", "MAISON OCTAVE", "ATELIER BRUME", "BOUTIQUE SERINE"]
AWNINGS = ["cream", "sage", "navy"]              # awning fabric cycles with the shopfront number
GOODS = ("cream", "navy", "sage", "black", "brass", "stone_top")   # boxed goods on the shelves
BLVD_NAME = "BOULEVARD MERIDIAN"

# Job 34's street section (out_roads.py), measured from the street centre line.
D_WALK0 = 1025.0        # sidewalk concrete starts here (kerb face 1000 + kerb 25)
D_WALK1 = 1500.0        # block line (concrete to 1470, base course 1470..1500)
WALK_LABELS = ("oroadx_walk_x", "oroadx_walk_y", "oroadx_base_course",
               "oroadx_corner_pad", "oroadx_fillet_pad")
ASPH_LABEL = "oroadx_asph_"
STREET_LABELS = WALK_LABELS + (ASPH_LABEL,)
SURF_TOL = 25.0         # a street slab topping out within this of a piece's foot is its surface (job 68)

TRIM = 1300.0           # pavement and median pieces stop this far short of every junction carriageway
SHOP_LEN = 1000.0       # shopfront length along the boulevard
SHOP_BACK = 1500.0      # shopfront back wall on the block line (distance from the centre line)
SHOP_C = 1400.0         # shopfront frame centre (plinth 1300..1500, front glass at 1318, entirely on the pavement)
SHOP_APRON = 1230.0     # stone apron / awning poles reach this far into the pavement
SHOP_MAX_SIDE = 2       # at most two shopfronts per pavement side per run
SHOP_GAP = 1800.0       # clear pavement between two shopfronts on one side
SHOP_SPREAD = 30.0      # max pavement height spread under a shopfront (its plinth is sunk 30 cm)
VALET_C = 1385.0        # valet canopy centre, distance from the centre line (canopy spans 1270..1500)
VALET_SPREAD = 20.0
PLANTER_C = 1150.0      # flower troughs on the furniture strip (job 34's tree line), between the trees
PLANTER_MAX_SIDE = 4
PLANTER_SPREAD = 15.0
MED_HALF = 105.0        # median bed half width (2.1 m beds)
MED_LEN = 1000.0        # median bed length
MED_PITCH = 1200.0      # one palm bed every 12 m
MED_SPREAD = 60.0       # max carriageway fall under a bed (its kerb skirt reaches below the lowest point)
PALM_H0 = 950.0         # SM_ext_palm height at scale 1 (read from its bounds when it loads)
PALM_R0 = 230.0         # its crown radius at scale 1 (same)
PALM_SIZE = [PALM_H0, PALM_R0]
SIGN_C = 1370.0         # boulevard sign centre on the east pavement (260 wide: 1240..1500, on the pavement)
SIGN_SPREAD = 20.0
MAX_LIGHTS = 40         # real point lights (one per shopfront at most); the rest is emissive

LOG = []
COUNT = {}
SEQ = {"text": 0, "light": 0, "spot": 0}
M = {}
PALM_MESH = [None]
_text_mat = [None]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before anything is
    destroyed (RULES.md checklist item 8)."""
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
    for path in (CUBE, CYL, SPHERE):
        if unreal.load_asset(path) is None:
            raise RuntimeError(f"missing engine mesh (should always exist): {path}")
    PALM_MESH[0] = unreal.load_asset(PALM)
    if PALM_MESH[0] is None:
        log(f"palm mesh {PALM} not in the project; median palms use the built stand-in")
    else:
        try:
            bb = PALM_MESH[0].get_bounding_box()
            # sanely clamped: a bad pivot or an oversized bound must not cost the whole median
            PALM_SIZE[0] = min(max(bb.max.z - bb.min.z, 100.0), 3000.0)
            PALM_SIZE[1] = min(max(abs(bb.min.x), abs(bb.max.x), abs(bb.min.y), abs(bb.max.y), 50.0), 800.0)
            log(f"palm mesh: {PALM_SIZE[0]:.0f} cm tall, {PALM_SIZE[1]:.0f} cm crown radius at scale 1")
        except Exception as e:  # noqa: BLE001
            log(f"  palm bounds not read ({e}); assuming {PALM_SIZE[0]:.0f} tall, {PALM_SIZE[1]:.0f} crown")
    log(f"materials: {len(M)} existing assets loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns
        if _m is not None:
            base = _m.get_base_material() if hasattr(_m, "get_base_material") else None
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


NO_SHADOW = ("bulb", "uplight", "glow", "warmstrip", "warmdisc", "glass", "lens")


class Batch:
    """Queues instances by (part label, mesh, material key or None). A None material keeps the mesh's own
    materials (the palm). Sizes in cm. Texts, point lights and uplight spots ride along and merge."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []
        self.spots = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def mesh(self, label, mk, path, x, y, z, yaw=0.0, s=1.0):
        self._put(label, path, mk, xform(x, y, z, yaw, 0.0, 0.0, s, s, s))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def spot(self, label, x, y, z, intensity, radius, cone=18.0, rgb=(255, 196, 130)):
        self.spots.append((label, x, y, z, intensity, radius, cone, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights
        self.spots += other.spots

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]))):
            shadow = mk is None or not any(w in mk for w in NO_SHADOW)
            suffix = (mesh.rsplit("/", 1)[-1] if isinstance(mesh, str) else mesh.get_name())
            ism_actor(f"{label}_{mk}_{suffix}" if mk else f"{label}_{suffix}",
                      mesh, [M[mk]] if mk else [], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        for sp in self.spots:
            spot_now(*sp)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; "
            f"{len(self.lights)} point lights; {len(self.spots)} uplight spots")
        self.q, self.texts, self.lights, self.spots = {}, [], [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = eas.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if _text_mat[0] is None:
        _text_mat[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_PLAIN)
        if _text_mat[0] is None:
            log("  text materials missing: signs use the default text material")
    if _text_mat[0] is not None:
        c.set_editor_property("text_material", _text_mat[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("point lights", 0) >= MAX_LIGHTS:
        log(f"  point light cap reached ({MAX_LIGHTS}): {label} is emissive only")
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + f"{label}_{SEQ['light']}")
    SEQ["light"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("point lights")


def spot_now(label, x, y, z, intensity, radius, cone, rgb):
    """An upward spot for a median palm trunk (job 68's spot_up recipe), no shadows."""
    a = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, z),
                                   unreal.Rotator(roll=0.0, pitch=90.0, yaw=0.0))
    c = a.spot_light_component
    for prop, val in (("intensity", float(intensity)), ("attenuation_radius", float(radius)),
                      ("outer_cone_angle", float(cone)), ("inner_cone_angle", float(cone) * 0.5),
                      ("light_color", unreal.Color(r=int(rgb[0]), g=int(rgb[1]), b=int(rgb[2]), a=255)),
                      ("cast_shadows", False)):
        try:
            c.set_editor_property(prop, val)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: {prop} not set ({e})")
    a.set_actor_label(P + f"{label}_{SEQ['spot']}")
    SEQ["spot"] += 1
    a.set_folder_path(FOLDER + "/Lights")
    bump("uplight spots")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx toward the street (or along the avenue for the median), ly along the boulevard,
    z up from oz (the traced surface top at the piece's high corner)."""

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

    def cyl(self, label, mk, lx, ly, z0, z1, r, ry=None, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw, pitch, roll, ry)

    def rod(self, label, mk, lx, ly, zc, length, r, pitch=0.0, roll=0.0):
        """A cylinder of a given length along a local axis (pitch 90 = local x, roll 90 = local y)."""
        x, y = self.world(lx, ly)
        self.b.cyl(label, mk, x, y, self.oz + zc, length, r, self.yaw, pitch, roll)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, mk, path, lx, ly, zc, yaw=0.0, s=1.0):
        x, y = self.world(lx, ly)
        self.b.mesh(label, mk, path, x, y, self.oz + zc, self.yaw + yaw, s)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def spot(self, label, lx, ly, zc, intensity, radius, cone=18.0, rgb=(255, 196, 130)):
        x, y = self.world(lx, ly)
        self.b.spot(label, x, y, self.oz + zc, intensity, radius, cone, rgb)


# ------------------------------------------------------------------ street reading and clearance
class Site:
    """Reads job 34's street (the actor a downward trace stands on) and wraps city_clear for this run."""

    def __init__(self, clear):
        self.C = clear
        self._surf = {}
        self._ign = None
        self.world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

    def under(self, x, y, top):
        """Label of the actor whose top face is the surface at (x, y, top), or None. Short trace through
        that surface (job 68's recipe): city_clear's obstacle index leaves out every box under SURFACE_H,
        so job 34's sidewalk and carriageway slabs are read from the trace instead."""
        if self._ign is None:
            self._ign = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
        ignore = list(self._ign)
        for _ in range(6):
            r = unreal.SystemLibrary.line_trace_single(self.world, unreal.Vector(x, y, top + 20.0),
                                                       unreal.Vector(x, y, top - 20.0),
                                                       unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, ignore,
                                                       unreal.DrawDebugTrace.NONE, True)
            h = CC.hit_of(r)
            if h is None:
                return None
            t = h.to_tuple()
            if not t[0]:
                return None
            a = t[9] if len(t) > 9 else None
            if a is None:
                return None
            lab = a.get_actor_label()
            if "HLOD" in lab or a.get_class().get_name().startswith("Landscape"):
                ignore.append(a)
                continue
            return lab
        return None

    def surface(self, x, y):
        """(top z, actor label) at (x, y) on a 25 cm cache grid, or (None, None)."""
        k = (int(round(x / 25.0)) * 25.0, int(round(y / 25.0)) * 25.0)
        if k not in self._surf:
            g = self.C.ground(k[0], k[1])
            lab = self.under(k[0], k[1], g) if g is not None else None
            self._surf[k] = (g, lab)
        return self._surf[k]

    def tops(self, pts, labels):
        """Traced tops at pts if every point stands on a label starting with one of `labels`, else None.
        This is the pavement/median-only gate: a piece is built only where all its samples stand on a
        job-34 sidewalk (labels = WALK_LABELS) or on its carriageway centre line (labels = ASPH_LABEL)."""
        zs = []
        for (x, y) in pts:
            g, lab = self.surface(x, y)
            if g is None or lab is None or not lab.startswith(labels):
                return None
            zs.append(g)
        return zs

    def street_clear(self, x0, x1, y0, y1, z0, z1, what, quiet=False):
        """city_clear gate for a piece standing on job 34's street: `Clearance.blocked_by` (margin 10),
        with job 68/87's street-slab exception - a sidewalk or carriageway slab whose box tops out within
        SURF_TOL of the piece's foot is the surface it stands on (on a grade its pitched instance box
        stands taller than SURFACE_H and would otherwise block its own furniture). Anything else in the
        box blocks. False spots are skipped and logged; with quiet, the caller does the counting and
        logging (a scan for a spot) and nothing is written."""
        q = (min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))
        why = self.C.blocked_by(q[0], q[1], q[2], q[3], q[4], q[5], margin=10.0)
        if why is None:
            return True
        bad = why
        surface_only = False
        if str(why).startswith(STREET_LABELS):
            for i in self.C._hits(q, 10.0):
                b, who = self.C.boxes[i]
                if b is not None and str(who).startswith(STREET_LABELS) and b[5] <= q[4] + SURF_TOL:
                    continue
                bad = who
                break
            else:
                bad = None
                surface_only = True
        if quiet:
            return bad is None
        if bad is not None:
            self.C.skipped += 1
            log(f"skip {what}: blocked by {bad}"
                + ("" if not surface_only else " (job 34 street surface left out of the check)"))
            return False
        log(f"  {what}: only job 34 street slab(s) in the box ({why}); accepted on the traced surface")
        return True

    def claim(self, x0, x1, y0, y1, z0, z1):
        self.C.claim(x0, x1, y0, y1, z0, z1)


def build_module(B, fn, what):
    """Build one module into a sub-batch and merge it only if it queued cleanly; a builder error loses
    that module (logged), never the run. Returns True when merged."""
    sub = Batch()
    snap = dict(COUNT)
    try:
        fn(sub)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"FAILED {what}: {e}\n{traceback.format_exc()[-1200:]}")
        return False
    B.merge(sub)
    return True


# ------------------------------------------------------------------ parts (all in a Frame, z from the frame)
def shopfront(f, name, awning_mk, rng):
    """One glass shopfront pavilion on the pavement back strip: lx toward the street, ly along it.
    Plinth and front apron are sunk 30 cm so the pitched pavement never leaves a gap under them.

    Photoreal pass (598): a stone entry step and brass threshold, a recessed entry with its own frame,
    kick plate, hinges and pull, a layered fascia with brass beads and a projecting cornice, a panelled
    back wall with a chair rail, a lit ceiling cove with recessed downlights, lit shelves, a brass-drop
    chandelier, a brass-edged rug and glass domes on the pedestal items."""
    f.box("shop_plinth", "stone", 0.0, 0.0, -30.0, 10.0, 200.0, 1000.0)
    f.box("shop_floor", "paving", 0.0, 0.0, 10.0, 16.0, 170.0, 1000.0)
    f.box("shop_apron", "stone", 135.0, 0.0, -30.0, 8.0, 70.0, 1000.0)
    f.box("shop_step", "stone", 100.5, 0.0, 8.0, 16.0, 31.0, 260.0)
    f.box("shop_threshold", "brass", 80.0, 0.0, 16.0, 16.8, 10.0, 244.0)
    f.box("shop_back", "stone", -80.0, 0.0, 16.0, 330.0, 10.0, 1000.0)
    for sy in (-1.0, 1.0):
        f.box("shop_sideglass", "glass", 0.0, sy * 493.0, 16.0, 330.0, 160.0, 6.0)
        f.box("shop_post", "black", 0.0, sy * 494.0, 16.0, 330.0, 12.0, 12.0)
    # front: two display panes either side of a recessed entry bay
    for sy in (-1.0, 1.0):
        f.box("shop_frontglass", "glass", 82.0, sy * 310.0, 16.0, 330.0, 5.0, 360.0)
        f.box("shop_sill", "black", 82.0, sy * 310.0, 16.0, 30.0, 14.0, 360.0)
        f.box("shop_transom", "black", 82.0, sy * 310.0, 210.0, 218.0, 8.0, 360.0)
    f.box("shop_toprail", "black", 82.0, 0.0, 306.0, 330.0, 14.0, 1000.0)
    for ly in (-494.0, -250.0, 250.0, 494.0):
        f.box("shop_post", "black", 82.0, ly, 16.0, 330.0, 12.0, 12.0)
    for ly in (-494.0, -250.0, 0.0, 250.0, 494.0):
        f.box("shop_post", "black", -80.0, ly, 16.0, 330.0, 12.0, 12.0)
    # recessed entry: jambs and head, door glass and transom, stiles, kick plate, hinges, pull
    for sy in (-1.0, 1.0):
        f.box("shop_jamb", "black", 76.0, sy * 130.0, 16.0, 330.0, 18.0, 10.0)
    f.box("shop_doorhead", "black", 76.0, 0.0, 250.0, 258.0, 18.0, 250.0)
    f.box("shop_doorglass", "glass", 70.0, 0.0, 16.0, 250.0, 5.0, 250.0)
    f.box("shop_transomglass", "glass", 70.0, 0.0, 258.0, 330.0, 5.0, 250.0)
    for sy in (-1.0, 1.0):
        f.box("door_stile", "black", 70.0, sy * 116.0, 16.0, 250.0, 7.0, 8.0)
    for z0 in (16.0, 242.0):
        f.box("door_rail", "black", 70.0, 0.0, z0, z0 + 8.0, 7.0, 240.0)
    f.box("door_kick", "brass", 73.0, 0.0, 24.0, 40.0, 1.0, 224.0)
    for z0 in (56.0, 196.0):
        f.box("door_hinge", "brass", 71.5, -119.0, z0, z0 + 14.0, 2.0, 3.0)
    for z0 in (98.0, 172.0):
        f.box("door_pull_mount", "black", 75.0, 95.0, z0, z0 + 5.0, 8.0, 3.0)
    f.cyl("door_pull", "brass", 79.0, 95.0, 90.0, 190.0, 1.6)
    f.box("shop_mat", "black", 68.0, 0.0, 16.0, 17.2, 32.0, 200.0)
    # roof, layered fascia with brass beads, projecting cornice, lit name
    f.box("shop_roof", "black", 0.0, 0.0, 330.0, 352.0, 195.0, 1000.0)
    f.box("shop_roofcap", "stone", 0.0, 0.0, 352.0, 358.0, 185.0, 990.0)
    f.box("shop_signpanel", "glow", 99.0, 0.0, 324.0, 356.0, 6.0, 880.0)
    f.box("shop_signbead_b", "brass", 99.0, 0.0, 322.0, 324.0, 5.0, 884.0)
    f.box("shop_signbead_t", "brass", 99.0, 0.0, 356.0, 358.0, 5.0, 884.0)
    for sy in (-1.0, 1.0):
        f.box("shop_signbead_s", "brass", 99.0, sy * 442.0, 322.0, 358.0, 5.0, 4.0)
    f.box("shop_cornice", "stone", 0.0, 0.0, 358.0, 364.0, 200.0, 996.0)
    f.text("shop_sign", name, 104.0, 0.0, 340.0, 34.0, (255, 232, 190))
    # striped awning on two brass poles, with a brass front bar and a scalloped hem
    for i in range(8):
        f.boxc("shop_awning", awning_mk if i % 2 else "cream", 125.0, -437.5 + 125.0 * i, 308.5, 80.0,
               125.0, 3.0, pitch=-12.0)
    f.rod("awn_frontbar", "brass", 163.5, 0.0, 297.0, 1000.0, 1.2, roll=90.0)
    f.box("shop_valance", awning_mk, 166.0, 0.0, 286.0, 300.0, 2.5, 1000.0)
    for i in range(12):
        f.ell("awn_scallop", "cream", 166.0, -440.0 + 80.0 * i, 283.0, 1.4, 40.0, 7.0)
    for ly in (-460.0, 460.0):
        f.cyl("awn_base", "black", 160.0, ly, 8.0, 12.0, 10.0)
        f.cyl("awn_pole", "brass", 160.0, ly, 8.0, 300.0, 2.5)
    # interior: brass-edged rug, counter with register and rail, chandelier, ceiling cove, lit shelves
    f.box("shop_rug", "carpet", 0.0, 0.0, 16.0, 19.0, 90.0, 720.0)
    for sy in (-1.0, 1.0):
        f.box("rug_border", "brass", 0.0, sy * 363.0, 16.0, 19.5, 102.0, 6.0)
    for sx in (-1.0, 1.0):
        f.box("rug_border", "brass", sx * 48.0, 0.0, 16.0, 19.5, 6.0, 720.0)
    f.box("shop_counter", "black", -20.0, 430.0, 16.0, 104.0, 100.0, 90.0)
    f.box("counter_base", "brass", -20.0, 430.0, 16.0, 20.0, 104.0, 94.0)
    f.box("shop_countertop", "stone_top", -20.0, 430.0, 104.0, 110.0, 110.0, 102.0)
    for ly in (-40.0, 40.0):
        f.box("counter_rail_mount", "brass", 35.0, 430.0 + ly, 18.0, 22.0, 10.0, 3.0)
    f.rod("counter_rail", "brass", 40.0, 430.0, 20.0, 80.0, 1.4, roll=90.0)
    f.box("register", "black", -40.0, 430.0, 110.0, 140.0, 26.0, 30.0)
    f.box("register_screen", "glow", -26.5, 430.0, 120.0, 132.0, 1.0, 18.0)
    f.cyl("vase", "glass", -10.0, 390.0, 110.0, 140.0, 6.0)
    for k in range(5):
        a = math.radians(72.0 * k)
        f.ell("vase_flower", "flower_w" if k % 2 else "flower_g", -10.0 + 5.0 * math.cos(a),
              390.0 + 5.0 * math.sin(a), 146.0, 5.0, 5.0, 6.0)
    # ceiling panel and cove, recessed downlights, a brass-drop chandelier
    f.box("shop_ceiling", "ceiling", -14.5, 0.0, 320.0, 324.0, 109.0, 976.0)
    f.box("cove_glow", "warmstrip", 43.0, 0.0, 320.0, 324.0, 6.0, 980.0)
    f.box("cove_glow", "warmstrip", -72.0, 0.0, 320.0, 324.0, 6.0, 980.0)
    for ly in (-330.0, -110.0, 110.0, 330.0):
        f.cyl("down_housing", "black", -15.0, ly, 316.0, 320.0, 8.0)
        f.cyl("down_lens", "warmdisc", -15.0, ly, 315.0, 316.0, 6.0)
    f.cyl("chand_stem", "brass", -10.0, 0.0, 270.0, 320.0, 1.5)
    for k in range(8):
        a = 45.0 * k
        cx = -10.0 + 34.0 * math.cos(math.radians(a))
        cy = 34.0 * math.sin(math.radians(a))
        f.box("chand_arm", "brass", (-10.0 + cx) / 2.0, cy / 2.0, 269.0, 271.0, 34.0, 2.0, yaw=a)
        f.ell("chand_drop", "glass", cx, cy, 260.0, 3.0, 3.0, 9.0)
    # back wall: baseboard, chair rail, brass reveals; shelves with under-shelf light and goods
    f.box("wall_base", "black", -74.0, 0.0, 16.0, 24.0, 3.0, 1000.0)
    f.box("wall_rail", "brass", -74.0, 0.0, 108.0, 112.0, 3.0, 1000.0)
    for i in range(9):
        f.box("wall_reveal", "brass", -74.0, -440.0 + 110.0 * i, 24.0, 320.0, 2.0, 3.0)
    for z0 in (118.0, 196.0):
        f.box("shelf", "steel", -62.0, 0.0, z0, z0 + 6.0, 26.0, 820.0)
        f.box("shelf_glow", "shelfglow", -60.0, 0.0, z0 - 3.0, z0, 18.0, 800.0)
        for ly in (-350.0, -120.0, 120.0, 350.0):
            f.box("shelf_bracket", "black", -62.0, ly, z0 - 10.0, z0, 26.0, 4.0)
        cur = -390.0
        while cur < 390.0:
            w = rng.uniform(26.0, 42.0)
            if cur + w > 400.0:
                break
            h = rng.uniform(20.0, 34.0)
            f.box("goods", rng.choice(GOODS), -62.0, cur + w / 2.0, z0 + 6.0, z0 + 6.0 + h, 20.0, w)
            cur += w + rng.uniform(10.0, 22.0)
    for ly in (-340.0, 340.0):
        f.box("pedestal", "black", 10.0, ly, 19.0, 96.0, 44.0, 44.0)
        f.box("pedestal_top", "brass", 10.0, ly, 96.0, 100.0, 48.0, 48.0)
        f.box("pedestal_item", "cream", 10.0, ly, 100.0, 126.0, 30.0, 30.0)
        f.box("pedestal_item2", "navy", 10.0, ly, 126.0, 142.0, 20.0, 20.0, yaw=18.0)
        f.ell("pedestal_cloche", "glass", 10.0, ly, 122.0, 20.0, 20.0, 22.0)
    f.box("display_table", "black", -40.0, 0.0, 16.0, 78.0, 60.0, 200.0)
    f.box("display_top", "stone_top", -40.0, 0.0, 78.0, 84.0, 66.0, 212.0)
    for ly, mk in ((-60.0, "sage"), (0.0, "cream"), (60.0, "navy")):
        f.box("display_goods", mk, -40.0, ly, 84.0, 104.0, 36.0, 44.0)
    f.light("shop", 20.0, 0.0, 280.0, 500.0, 650.0)
    bump("shopfronts")


def valet_stand(f):
    """A valet podium with umbrella under a flat canopy on four brass posts (no carpet, no car: both
    would leave the pavement).

    Photoreal pass (598): a panelled podium with a brass foot rail, a bell and a brass-framed lit sign;
    an umbrella with ribs and a scalloped hem; a canopy with a brass fascia band, corner sleeves,
    downlights and its own warm light."""
    f.box("valet_plinth", "black", 0.0, 0.0, -25.0, 6.0, 70.0, 105.0)
    f.box("valet_body", "black", 0.0, 0.0, 6.0, 108.0, 60.0, 95.0)
    f.box("valet_top", "stone_top", 0.0, 0.0, 108.0, 114.0, 72.0, 107.0)
    for ly in (-44.0, 44.0):
        f.box("valet_panel", "brass", 30.5, ly, 12.0, 100.0, 1.0, 2.0)
    f.box("valet_glow", "glow", 32.0, 0.0, 60.0, 96.0, 3.0, 64.0)
    f.box("valet_glowframe", "brass", 33.5, 0.0, 58.0, 60.0, 1.0, 68.0)
    f.box("valet_glowframe", "brass", 33.5, 0.0, 96.0, 98.0, 1.0, 68.0)
    for ly in (-33.0, 33.0):
        f.box("valet_glowframe", "brass", 33.5, ly, 58.0, 98.0, 1.0, 2.0)
    f.text("valet_sign", "VALET", 36.0, 0.0, 79.0, 18.0, (255, 220, 170))
    for ly in (-30.0, 30.0):
        f.box("valet_rail_mount", "brass", 35.0, ly, 7.0, 9.0, 10.0, 2.0)
    f.rod("valet_rail", "brass", 40.0, 0.0, 8.0, 60.0, 1.2, roll=90.0)
    f.ell("valet_bell", "brass", 10.0, 0.0, 118.0, 8.0, 8.0, 5.0)
    f.cyl("valet_umbpole", "black", -18.0, 0.0, 114.0, 245.0, 2.2)
    f.cyl("valet_umbcollar", "brass", -18.0, 0.0, 244.0, 248.0, 3.0)
    f.boxc("valet_umb", "cream", -18.0, 0.0, 232.0, 170.0, 200.0, 2.5, pitch=-13.0)
    for k in range(5):
        f.boxc("valet_umbrib", "brass", -18.0, -80.0 + 40.0 * k, 229.0, 168.0, 1.4, 1.4, pitch=-13.0)
    for k in range(7):
        f.ell("valet_umbshell", "cream", 67.0, -90.0 + 30.0 * k, 212.0, 1.2, 15.0, 5.0)
    f.cyl("valet_finial", "brass", -18.0, 0.0, 245.0, 258.0, 3.5)
    for lx in (-100.0, 100.0):
        for ly in (-155.0, 155.0):
            f.cyl("valet_postbase", "black", lx, ly, -25.0, 4.0, 11.0)
            f.cyl("valet_post", "brass", lx, ly, 4.0, 316.0, 5.0)
            f.box("valet_bracket", "brass", lx, ly, 300.0, 316.0, 5.0, 5.0)
    f.box("valet_canopy", "black", 0.0, 0.0, 316.0, 332.0, 220.0, 360.0)
    f.box("valet_band", "brass", 0.0, 0.0, 332.0, 334.0, 220.0, 360.0)
    f.box("valet_cap", "black", 0.0, 0.0, 334.0, 338.0, 212.0, 352.0)
    f.box("valet_soffit", "bulb", 0.0, 0.0, 312.0, 316.0, 190.0, 320.0)
    for ly in (-100.0, 0.0, 100.0):
        f.cyl("valet_down", "warmdisc", 0.0, ly, 310.0, 312.0, 7.0)
    f.box("valet_edge", "glow", 111.0, 0.0, 314.0, 330.0, 2.0, 360.0)
    f.light("valet", 0.0, 0.0, 300.0, 260.0, 500.0)
    bump("valet stands")


def flower_planter(f):
    """A stone flower trough: four walls and rim round a soil bed (soil top 3 cm below the wall top),
    white and gold flowers with leaves on the soil."""
    f.box("trough_plinth", "planter", 0.0, 0.0, -20.0, 6.0, 75.0, 254.0)
    for lx in (-33.0, 33.0):
        f.box("trough_wall", "planter", lx, 0.0, 6.0, 52.0, 8.0, 254.0)
        f.box("trough_rim", "planter", lx, 0.0, 52.0, 58.0, 12.0, 230.0)
    for ly in (-123.0, 123.0):
        f.box("trough_wall", "planter", 0.0, ly, 6.0, 52.0, 58.0, 8.0)
    for ly in (-121.0, 121.0):
        f.box("trough_rim", "planter", 0.0, ly, 52.0, 58.0, 78.0, 12.0)
    f.box("trough_soil", "soil", 0.0, 0.0, 44.0, 49.0, 58.0, 238.0)
    ly, i = -100.0, 0
    while ly <= 100.0:
        f.ell("planter_leaf", "leaf", 0.0, ly, 54.0, 16.0, 16.0, 10.0)
        side = -14.0 if i % 2 == 0 else 14.0
        f.ell("planter_flower", "flower_w" if i % 2 == 0 else "flower_g", side, ly + 8.0, 57.0, 11.0, 11.0, 9.0)
        f.ell("planter_leaf", "leaf", -side, ly + 8.0, 53.0, 12.0, 12.0, 8.0)
        ly += 25.0
        i += 1
    bump("flower planters")


def median_palm(f, scale, yaw):
    """A royal palm in the bed (frame oz is the bed soil's underside datum: palm base at local z 13)."""
    if PALM_MESH[0] is not None:
        f.mesh("med_palm", None, PALM, 0.0, 0.0, 13.0, yaw=yaw, s=scale)
        return
    crown_z = 13.0 + PALM_SIZE[0] * scale
    fl = max(60.0, 2.0 * (PALM_SIZE[1] - 150.0)) * scale
    f.cyl("palm_trunk", "bark", 0.0, 0.0, 13.0, crown_z - 40.0, 17.0 * scale)
    for j in range(11):
        a = j * (360.0 / 11.0) + (yaw % 21.0)
        cx = 150.0 * scale * math.cos(math.radians(a))
        cy = 150.0 * scale * math.sin(math.radians(a))
        f.boxc("palm_frond", "leaf", cx, cy, crown_z - 30.0 * scale, fl, 34.0, 3.0, yaw=a, pitch=-22.0)
    f.ell("palm_crown", "leaf", 0.0, 0.0, crown_z, 42.0 * scale, 42.0 * scale, 32.0 * scale)


def median_bed(f, skirt, scale, yaw, idx):
    """A stone-edged median bed: kerb skirt from below the lowest carriageway sample to 15 cm over the
    highest, soil inside it, a palm, a flower ring and an uplight at the palm's foot.

    Photoreal pass (598): a granite base course, a projecting stone coping, a stone tree surround,
    a fuller flower ring with leaves and a brass-bezelled uplight."""
    for lx in (-97.0, 97.0):
        s = 1.0 if lx > 0 else -1.0
        f.box("med_base", "granite", lx - s * 3.0, 0.0, skirt, -6.0, 22.0, MED_LEN)
        f.box("med_kerb", "kerb", lx, 0.0, -6.0, 15.0, 16.0, MED_LEN)
        f.box("med_coping", "stone", lx - s * 2.0, 0.0, 15.0, 18.0, 20.0, MED_LEN)
    for ly in (-492.0, 492.0):
        s = 1.0 if ly > 0 else -1.0
        f.box("med_base", "granite", 0.0, ly - s * 3.0, skirt, -6.0, 166.0, 22.0)
        f.box("med_kerb", "kerb", 0.0, ly, -6.0, 15.0, 178.0, 16.0)
        f.box("med_coping", "stone", 0.0, ly - s * 2.0, 15.0, 18.0, 170.0, 20.0)
    f.box("med_soil", "soil", 0.0, 0.0, skirt + 3.0, 13.0, 178.0, 968.0)
    for lx in (-40.0, 40.0):
        f.box("med_grateframe", "stone", lx, 0.0, 13.0, 17.0, 20.0, 100.0)
    for ly in (-40.0, 40.0):
        f.box("med_grateframe", "stone", 0.0, ly, 13.0, 17.0, 60.0, 20.0)
    f.cyl("med_gratecollar", "black", 0.0, 0.0, 13.0, 14.0, 24.0)
    median_palm(f, scale, yaw)
    for k in range(12):
        a = math.radians(30.0 * k)
        rr = 52.0 + 4.0 * (k % 3)
        f.ell("med_leaf", "leaf", rr * math.cos(a), rr * math.sin(a), 18.0, 14.0, 14.0, 8.0)
        f.ell("med_flower", "flower_w" if k % 2 == 0 else "flower_g",
              (rr + 12.0) * math.cos(a + 0.2), (rr + 12.0) * math.sin(a + 0.2), 22.0, 8.0, 8.0, 7.0)
    f.cyl("med_uplight_rim", "black", 70.0, -260.0, 13.0, 15.0, 9.0)
    f.cyl("med_uplight_bezel", "brass", 70.0, -260.0, 15.0, 16.5, 8.0)
    f.cyl("med_uplight_lens", "uplight", 70.0, -260.0, 16.5, 18.0, 5.5)
    if idx % 2 == 0:
        f.spot("medpalm", 70.0, -260.0, 22.0, 180.0, 1300.0, cone=18.0)
    bump("median beds")
    bump("median palms")


def name_sign(f):
    """A stone boulevard sign monolith; the frame's +lx is the way it faces, text 2.5 cm proud.

    Photoreal pass (598): a granite plinth, a stepped cap, a brass band and a larger champagne name."""
    f.box("blvd_sign_base", "granite", 0.0, 0.0, -30.0, 4.0, 55.0, 260.0)
    f.box("blvd_sign_stone", "stone", 0.0, 0.0, 4.0, 96.0, 42.0, 250.0)
    f.box("blvd_sign_band", "brass", 21.5, 0.0, 88.0, 91.0, 2.0, 232.0)
    f.box("blvd_sign_cap", "stone", 0.0, 0.0, 96.0, 104.0, 48.0, 260.0)
    f.box("blvd_sign_cap2", "stone", 0.0, 0.0, 104.0, 110.0, 38.0, 244.0)
    f.text("blvd_sign", BLVD_NAME, 24.0, 0.0, 52.0, 18.0, (255, 220, 176))
    bump("boulevard signs")


# ------------------------------------------------------------------ which street, and its runs
def pick_avenue():
    """The boulevard: the north-south avenue in `outskirts_plan.NEW_AVENUES` that spans Uptown (rows
    N3..N5) and runs nearest Uptown's centre x. Returns (acx, runs) with runs [(y0, y1), ...] inside
    Uptown, split at every cross street and trimmed TRIM short of each junction, or None."""
    uptown = DP.theme_blocks("uptown")
    rects = [OP.block(b) for b in uptown]
    uy0 = min(r[2] for r in rects)
    uy1 = max(r[3] for r in rects)
    cx_ref = DP.DISTRICTS["uptown"]["centre"][0]
    tram_xs = sorted({p[0] for p in DP.TRAM_LOOP})
    cands = []
    for a in OP.NEW_AVENUES:
        if a[3] - a[2] <= a[1] - a[0]:
            continue                                   # runs along y only
        if a[2] > uy0 + 1.0 or a[3] < uy1 - 1.0:
            continue                                   # must span Uptown's rows
        acx = (a[0] + a[1]) / 2.0
        if any(abs(acx - tx) < 1.0 for tx in tram_xs):
            continue                                   # the tram roads keep their own medians
        cands.append(a)
    if not cands:
        log("no avenue spans Uptown in outskirts_plan.NEW_AVENUES; nothing built")
        return None
    ave = min(cands, key=lambda a: abs((a[0] + a[1]) / 2.0 - cx_ref))
    acx = (ave[0] + ave[1]) / 2.0
    ylo = max(ave[2], uy0)
    yhi = min(ave[3], uy1)
    log(f"boulevard: avenue x {ave[0]:.0f}..{ave[1]:.0f} (centre {acx:.0f}) through Uptown "
        f"y {ylo:.0f}..{yhi:.0f} - the avenue nearest Uptown's centre x {cx_ref:.0f} spanning rows N3..N5 "
        f"({len(cands)} such avenues); Halcyon Boulevard (job 68) keeps its own median and dressings")
    forb = []
    for r in list(OP.NEW_CROSS_STREETS) + list(CP.CROSS_STREETS):
        if r[0] - 1.0 <= acx <= r[1] + 1.0 and r[3] >= ylo - 3000.0 and r[2] <= yhi + 3000.0:
            forb.append((r[2] - TRIM, r[3] + TRIM))
    runs = []
    s = ylo
    for f0, f1 in sorted(forb):
        if f0 > s + 1.0:
            runs.append((s, min(f0, yhi)))
        s = max(s, f1)
        if s >= yhi:
            break
    if s < yhi - 1.0:
        runs.append((s, yhi))
    runs = [(a, b) for a, b in runs if b - a > 800.0]
    if not runs:
        log("no run between junctions fits; nothing built")
        return None
    log("runs between junctions (13 m clear of every crossing): " +
        ", ".join(f"y {a:.0f}..{b:.0f}" for a, b in runs))
    return acx, runs


# ------------------------------------------------------------------ dressing the pavements and the median
def dress_sidewalk(S, B, acx, run, sg, state):
    """Shopfronts, a valet stand and flower troughs on one pavement side (sg +1 east, -1 west) of one
    run. state carries the running shopfront count/name index across the whole boulevard."""
    lo, hi = run
    side = "east" if sg > 0 else "west"
    yaw = 180.0 if sg > 0 else 0.0           # local +lx toward the street (-x on the east side, +x on the west)
    x_back = acx + sg * SHOP_C
    x0, x1 = sorted((acx + sg * SHOP_APRON, acx + sg * SHOP_BACK))

    def walk_pts(cy, dists, dys):
        return [(acx + sg * d, cy + dy) for d in dists for dy in dys]

    placed = []
    y = lo + SHOP_LEN / 2.0 + 50.0
    fails = 0
    while y + SHOP_LEN / 2.0 <= hi - 50.0 and len(placed) < SHOP_MAX_SIDE and state["shops"] < len(SHOP_NAMES):
        zs = S.tops(walk_pts(y, (SHOP_APRON + 40.0, SHOP_BACK - 40.0), (-460.0, 0.0, 460.0)), WALK_LABELS)
        if zs is None or max(zs) - min(zs) > SHOP_SPREAD:
            fails += 1
            y += 250.0
            continue
        oz = max(zs)
        name = SHOP_NAMES[state["shops"]]
        if not S.street_clear(x0, x1, y - SHOP_LEN / 2.0, y + SHOP_LEN / 2.0, oz + 2.0, oz + 420.0,
                              f"shopfront {name} ({side} pavement y {y:.0f})"):
            fails += 1
            y += 250.0
            continue
        rng = random.Random(555100 + state["shops"] * 17)
        awning_mk = AWNINGS[state["shops"] % len(AWNINGS)]
        if build_module(B, lambda sub, cy=y, ozv=oz, n=name, a=awning_mk, r=rng:
                        shopfront(Frame(sub, x_back, cy, ozv, yaw), n, a, r),
                        f"shopfront {name}"):
            S.claim(x0, x1, y - SHOP_LEN / 2.0, y + SHOP_LEN / 2.0, oz + 2.0, oz + 420.0)
            log(f"shopfront {name} on the {side} pavement at y {y:.0f} (run y {lo:.0f}..{hi:.0f})")
            placed.append(y)
            state["shops"] += 1
            y += SHOP_LEN + SHOP_GAP
        else:
            fails += 1
            y += 250.0
    if fails:
        log(f"  {side} pavement y {lo:.0f}..{hi:.0f}: {fails} shopfront spots tried were not on a flat, "
            "clear job-34 sidewalk")
    # one valet stand beside a shopfront, on the same back strip
    valet_done = False
    for py in placed:
        if valet_done:
            break
        for cy in (py - 740.0, py + 740.0):
            if cy - 180.0 < lo or cy + 180.0 > hi:
                continue
            zs = S.tops(walk_pts(cy, (VALET_C - 60.0, VALET_C + 60.0), (-140.0, 0.0, 140.0)), WALK_LABELS)
            if zs is None or max(zs) - min(zs) > VALET_SPREAD:
                continue
            oz = max(zs)
            vx0, vx1 = sorted((acx + sg * (VALET_C - 115.0), acx + sg * (VALET_C + 115.0)))
            if not S.street_clear(vx0, vx1, cy - 180.0, cy + 180.0, oz + 2.0, oz + 345.0,
                                  f"valet stand ({side} pavement y {cy:.0f})"):
                continue
            if build_module(B, lambda sub, cyv=cy, ozv=oz: valet_stand(Frame(sub, acx + sg * VALET_C, cyv, ozv, yaw)),
                            "valet stand"):
                S.claim(vx0, vx1, cy - 180.0, cy + 180.0, oz + 2.0, oz + 345.0)
                log(f"valet stand on the {side} pavement at y {cy:.0f}")
                valet_done = True
                break
    if placed and not valet_done:
        log(f"  {side} pavement y {lo:.0f}..{hi:.0f}: no clear valet spot beside its shopfronts")
    # flower troughs on the furniture strip, between job 34's street trees
    made = 0
    y = lo + 150.0
    while y + 127.0 <= hi and made < PLANTER_MAX_SIDE:
        zs = S.tops(walk_pts(y, (PLANTER_C - 20.0, PLANTER_C + 20.0), (-100.0, 0.0, 100.0)), WALK_LABELS)
        if zs is None or max(zs) - min(zs) > PLANTER_SPREAD:
            y += 200.0
            continue
        oz = max(zs)
        px0, px1 = sorted((acx + sg * (PLANTER_C - 40.0), acx + sg * (PLANTER_C + 40.0)))
        if not S.street_clear(px0, px1, y - 127.0, y + 127.0, oz + 2.0, oz + 75.0,
                              f"flower planter ({side} pavement y {y:.0f})"):
            y += 200.0
            continue
        if build_module(B, lambda sub, cyv=y, ozv=oz: flower_planter(Frame(sub, acx + sg * PLANTER_C, cyv, ozv, yaw)),
                        "flower planter"):
            S.claim(px0, px1, y - 127.0, y + 127.0, oz + 2.0, oz + 75.0)
            made += 1
            y += 600.0
        else:
            y += 200.0
    if made:
        log(f"  {side} pavement y {lo:.0f}..{hi:.0f}: {made} flower planters")
    return placed


def dress_median(S, B, acx, run, state):
    """Palm beds on the centre line of one run, every 12 m where the traced carriageway is level enough
    and the bed, trunk and crown boxes are all clear (cars in the lanes included: a bed only goes where
    no car box meets it)."""
    lo, hi = run
    made = 0
    y = lo + MED_PITCH / 2.0
    while y + MED_LEN / 2.0 <= hi:
        idx = state["med_idx"]
        state["med_idx"] += 1
        scale = 1.30 + 0.03 * ((idx * 37) % 10)
        pts = [(acx, y - 450.0), (acx, y), (acx, y + 450.0), (acx - 60.0, y), (acx + 60.0, y)]
        zs = S.tops(pts, (ASPH_LABEL,))
        if zs is None or max(zs) - min(zs) > MED_SPREAD:
            y += MED_PITCH
            continue
        oz = max(zs)
        skirt = (min(zs) - oz) - 5.0
        crown_r = PALM_SIZE[1] * scale
        crown_top = oz + PALM_SIZE[0] * scale + 60.0
        what = f"median palm bed y {y:.0f}"
        if not (S.street_clear(acx - MED_HALF, acx + MED_HALF, y - MED_LEN / 2.0, y + MED_LEN / 2.0,
                               oz + 2.0, oz + 65.0, what + " bed") and
                S.street_clear(acx - 50.0, acx + 50.0, y - 50.0, y + 50.0, oz + 65.0, oz + 900.0,
                               what + " trunk") and
                S.street_clear(acx - crown_r, acx + crown_r, y - crown_r, y + crown_r, oz + 900.0,
                               crown_top, what + " crown")):
            y += MED_PITCH
            continue
        yaw = (idx * 47.0) % 360.0
        if build_module(B, lambda sub, cyv=y, ozv=oz, sk=skirt, sc=scale, yw=yaw, ix=idx:
                        median_bed(Frame(sub, acx, cyv, ozv, 0.0), sk, sc, yw, ix),
                        what):
            S.claim(acx - crown_r, acx + crown_r, y - MED_LEN / 2.0, y + MED_LEN / 2.0, oz + 2.0, crown_top)
            made += 1
        y += MED_PITCH
    log(f"  median y {lo:.0f}..{hi:.0f}: {made} palm beds")
    return made


def dress_signs(S, B, acx, runs):
    """The two boulevard name signs on the east pavement's back strip, facing traffic at each end.

    Photoreal pass (598): the run end is tried first, but the first east shopfront claims the same
    pavement box there, so each sign steps inward in 250 cm steps to the nearest flat, clear spot and
    logs where it lands. Nothing else moves."""
    x0, x1 = acx + SIGN_C - 130.0, acx + SIGN_C + 130.0
    for (rlo, rhi), step, yaw, which in ((runs[0], 250.0, 270.0, "south"),
                                        (runs[-1], -250.0, 90.0, "north")):
        edge = rlo if step > 0 else rhi
        placed = False
        tried = 0
        for i in range(24):
            cy = edge + step * (i + 1)
            if not (rlo + 140.0 <= cy <= rhi - 140.0):
                break
            tried += 1
            pts = [(acx + SIGN_C + d, cy + dy) for d in (-90.0, 90.0) for dy in (-110.0, 0.0, 110.0)]
            zs = S.tops(pts, WALK_LABELS)
            if zs is None or max(zs) - min(zs) > SIGN_SPREAD:
                continue
            oz = max(zs)
            if not S.street_clear(x0, x1, cy - 60.0, cy + 60.0, oz + 2.0, oz + 122.0,
                                  f"boulevard sign ({which} end y {cy:.0f})", quiet=True):
                continue
            if build_module(B, lambda sub, cyv=cy, ozv=oz, yw=yaw: name_sign(Frame(sub, acx + SIGN_C, cyv, ozv, yw)),
                            "boulevard sign"):
                S.claim(x0, x1, cy - 60.0, cy + 60.0, oz + 2.0, oz + 122.0)
                moved = "" if i == 0 else f", stepped {abs(cy - edge):.0f} cm in from the run end"
                log(f"boulevard sign at the {which} end (y {cy:.0f}{moved})")
                placed = True
                break
        if not placed:
            log(f"no flat, clear spot for the {which} boulevard sign ({tried} spots tried)")


# ------------------------------------------------------------------ run
def run():
    load_materials()  # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    got = pick_avenue()
    if got is None:
        return
    acx, runs = got
    clear = CC.Clearance(own_prefix=P, log=log)
    S = Site(clear)
    B = Batch()
    state = {"shops": 0, "med_idx": 0}
    for rn in runs:
        for sg in (-1.0, 1.0):
            try:
                dress_sidewalk(S, B, acx, rn, sg, state)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED pavement side {sg:+.0f} of run y {rn[0]:.0f}..{rn[1]:.0f}: {e}\n"
                    f"{traceback.format_exc()[-1500:]}")
        try:
            dress_median(S, B, acx, rn, state)
        except Exception as e:  # noqa: BLE001
            log(f"FAILED median of run y {rn[0]:.0f}..{rn[1]:.0f}: {e}\n{traceback.format_exc()[-1500:]}")
    try:
        dress_signs(S, B, acx, runs)
    except Exception as e:  # noqa: BLE001
        log(f"FAILED boulevard signs: {e}\n{traceback.format_exc()[-1500:]}")

    B.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
    log(f"shopfronts named: {state['shops']} of {len(SHOP_NAMES)}")
    log(f"clearance rejected {clear.skipped} candidate spot(s) or sub-box(es); "
        "spots with no flat job-34 surface were tried quietly and moved along")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(LOG_PATH, "w", encoding="utf-8") as _f:
        _f.write("\n".join(LOG))
except Exception:  # noqa: BLE001
    pass
