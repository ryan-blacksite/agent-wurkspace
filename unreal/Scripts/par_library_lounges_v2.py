"""par_library_lounges_v2 (job 1013): double-height library reading lounges in Uptown, the Arts District and
Northwest, with book walls, armchairs and a coffee bar.

SWARM.md job table row 1013, word for word:
"| 1013 | `par_library_lounges_v2` | Library lounges (requeued): double-height reading lounges with book walls,
armchairs and a coffee bar | `pll2x_` | `City/Paradise/LibraryLounges2` |  | open |"

The governing text (RULES.md and SWARM.md, Dec 11-14; quoted where it binds):
- RULES.md, "City build-out rules (Dec 11, jobs 24-33)": "Additions only. Never replace, move, hide or delete anything
  already built..." "The only actors you destroy are your own prefix's, at the start of your run." "Check every spot
  first. Import `unreal/Scripts/city_clear.py`, make one `Clearance(own_prefix=P, log=log)` at the start, and call
  `is_clear(...)` before you place each piece (or each group). If it isn't clear, skip it and log what was in the way.
  After you place something big, `claim(...)` its box. Stand things on `clear.ground(x, y)`, never on a guessed height."
  "Stay in your job's places..." "Scripts only, one shared checkout... Don't add big files... build from engine shapes
  and the existing materials."
- RULES.md, "Two rules, then build" (Ryan, Dec 14): "we don't need very much in terms of guardrails for the city. We
  just want to build the motherfucker out." Rule 1: never delete or rename a file. Rule 2: never change or destroy
  anything that isn't yours; spawn and change only actors whose label starts with your job's prefix.
- SWARM.md top (Dec 13, Ryan): "We need to remember this needs to be utopia. Tons of places to hang out like clubs, bars,
  pubs, lounges rooftop views (like Athens!)... all loaded with places to hang out and enjoy the ambiance of that place
  while talking to others." So this job adds places to sit, read and talk; it never tears anything out.
- SWARM.md, "Wave 2" layer rules: additions only, never save, destroy only your own prefix, `Clearance(own_prefix=...)`,
  no people, no real brands, invented names.
- SWARM.md, "Outside cleanup" look: "whites, greys, glass, brushed and dark metal, no browns, real proportions,
  invented names."

Where it builds: this row has no "Where" line, so the job's places are fixed here, one lounge per district, tried in
this order: Uptown (ring 1 north, x A-D x N3-N5), the Arts District (ring 1 west, E-G x N2,N1,S1-S3) and Northwest
(E-G x N3-N5). Every site is a whole 90 m block from `district_plan.theme_blocks(...)`, and every footprint stays at
least 5 m inside that block's line, so nothing ever lands in a street, on a sidewalk or in another district. The
districts are all classy, grown-up places where a reading lounge belongs (Uptown is cigar-and-jazz money, the Arts
District is galleries, Northwest is quiet neighbourhood pubs). This follows the accepted pattern of
`par_whiskey_lounges.py` (one lounge per district, tried in a fixed order).

What it builds (label prefix pll2x_, folder City/Paradise/LibraryLounges2; engine shapes and existing materials only,
no new assets, nothing hidden, nothing removed except its own prefix):
- Up to three reading lounges, one per district on the first block with a clear, flat 32 x 25 m site.
- Each lounge is a dressed library pavilion: a paved pad with a kerb ring and a planting apron; a double-height hall
  (13 x 7 m, 7.2 m to the roof with a 6.9 m ceiling) with stone end and back walls, a full-height glass front in slim
  black mullions with brass-capped posts and glazed double doors, a deep roof slab with a lit name band, parapet
  and roof plant, and a dark ceiling with beams and recessed downlights.
- Inside: a floor-to-ceiling book wall on the back wall (dark uprights, brass caps, nine shelf levels, hundreds of
  book spines in non-brown colours, shelf glow strips) with a rolling library ladder; a coffee bar along the west end
  (dark stone fluted front, pale stone top, brass foot rail, back bar with cups, glasses, espresso machine, pastry
  case, menu board and three stools); a long reading table with four chairs, table lamps and book stacks; two
  armchair nooks with facing chairs, side tables and floor lamps (one on a rug); a card catalogue, a brass globe and
  a window seat with a framed print; tall warm-lit windows high on the end walls; a brass chandelier ring and hanging
  drum pendants.
- Outside: a reading terrace in front with cafe tables and chairs under a freestanding cream awning pergola, an
  armchair pair and side table, stone planters, two lantern posts with a festoon-light span, a bench, and an entry
  walk with a flat canopy and a double-sided blade sign carrying the lounge's invented name.
- Every text is an invented name or a generic menu line: no real brand, no person, no brown furniture.
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material. The few real
  point lights cast no shadows; bulbs, glow strips, lantern glass and window panels are emissive materials.

Self-review (as asked for this hand-in; RULES.md Dec 14 says the checklist is help, not a gate):
- Pass 1, bugs: line by line against RULES.md's 8-point checklist (start from main; sky/ground skipped by
  city_clear; floor traces from just above the floor; every name defined; no overlaps or coplanar surfaces; right
  facing; Map Check clean; every asset path exists on main).
- Pass 2, cleanup to the photoreal bar: would every piece pass for a photo of a real high-end reading room seen up
  close? Real thickness everywhere, no floating trim, no z-fighting, no cartoon proportions.
- Pass 3, fresh-eyes read of the whole file.
Both `python -m py_compile` and `python -m pyflakes` pass clean.

Run in the live editor (PC session only, after the districts it sits in):
    py "Scripts/par_library_lounges_v2.py"
Log: par_library_lounges_v2.txt next to this script. Safe to re-run: it destroys every pll2x_ actor first.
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

P = "pll2x_"
FOLDER = "City/Paradise/LibraryLounges2"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is
# destroyed (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone", PLZ + "M_PLZ_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone", PLZ + "M_PLZ_White"],
    "stone_dark": [PLZ + "M_PLZ_StoneDark", PLZ + "M_PLZ_Stone"],
    "pave": [PD + "MI_ParkX_Pave", LX + "M_Lifex_PaverField"],
    "field": [LX + "M_Lifex_PaverField"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black", PLZ + "M_PLZ_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal", PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", PLZ + "M_PLZ_Steel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "glass_upper": [SF + "MI_SF_GlassUpper"],
    "shelf": [SF + "MI_SF_IntDark", SF + "MI_SF_BlackStone"],
    "counter": [SF + "MI_SF_BlackStone"],
    "int_floor": [RB + "M_RB_PathGranite"],
    "window_lit": [SF + "MI_SF_Panel_upper"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "drum_glow": [SF + "MI_SF_DrumGlow"],
    "counter_glow": [LX + "M_Lifex_CounterGlow"],
    "shelf_glow": [LX + "M_Lifex_ShelfGlow"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "charcoal": [SG + "M_SGN_Charcoal"],
    "fabric_cream": [LX + "M_Lifex_UmbCream"],
    "fabric_sage": [LX + "M_Lifex_UmbSage"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "flower_gold": [LX + "M_Lifex_FlowerGold"],
    "book_cream": [LX + "M_Lifex_FlowerWhite"],
    "book_red": [LX + "M_Lifex_FlowerRed"],
    "book_sage": [LX + "M_Lifex_UmbSage"],
    "book_navy": [LX + "M_Lifex_UmbNavy"],
    "book_gold": [SF + "MI_SF_BrassGold"],
    "book_grey": [PLZ + "M_PLZ_Concrete"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_green": [SF + "MI_SF_AwningGreen"],
    "lantern": [RB + "M_RB_Lantern"],
    "kerb": [PD + "MI_ParkX_Kerb"],
    "grass": [PD + "MI_ParkX_Grass"],
}

# Invented names only (never a real business or street).
LOUNGE_NAMES = ["The Vellum Lounge", "Margin House", "The Long Room", "Folio & Fern",
                "The Quiet Hour", "Dewey's Rest", "The Reading Salon", "Between the Lines"]
LOUNGE_STEMS = ["Vellum", "Margin", "Quarto", "Folio", "Lantern", "Morrow", "Dewey", "Sable",
                "Wren", "Alder", "Kestrel", "Hollis"]
LOUNGE_TAILS = ["Reading Room", "Lounge", "Library Bar", "House", "Salon"]

BOOK_KEYS = ("book_cream", "book_red", "book_sage", "book_navy", "book_gold", "book_grey", "charcoal")

DISTRICT_ORDER = ["uptown", "arts", "northwest"]
MAX_LOUNGES = 3
MAX_LIGHTS = 30

# The site: the pad is 27 x 20 m, the checked footprint (pad + planting apron) 32 x 25 m. Kept 5 m inside a
# 90 m block's line, so the street and its sidewalk are never touched.
SITE_HW, SITE_HD = 1350.0, 1000.0
GRASS = 250.0
FLAT_TOL = 250.0          # max ground fall under a site (cm)
WATER_TOL = 5.0
HALL_H = 720.0           # double-height hall: 7.2 m to the ceiling
KEEP_BLOCK = 500.0       # every site stays this far inside its block line

LOG = []
COUNT = {}
SKIPPED = []
M = {}
SEQ = {"text": 0, "light": 0}
_capped = [False]
_lights = [0]

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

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
    """Existing materials only. A key with nothing loadable stops the run before anything is destroyed."""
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


class Names:
    """Invented names that never run dry and never repeat (seeded, so a re-run matches)."""

    def __init__(self, pool, stems, tails, tag):
        self.pool = list(pool)
        random.Random(OP.seed(tag + "-names")).shuffle(self.pool)
        self.stems, self.tails = list(stems), list(tails)
        self.rng = random.Random(OP.seed(tag + "-more"))
        self.used = set()

    def pop(self):
        while self.pool:
            n = self.pool.pop()
            if n not in self.used:
                self.used.add(n)
                return n
        for _ in range(1000):
            n = f"The {self.rng.choice(self.stems)} {self.rng.choice(self.tails)}"
            if n not in self.used:
                self.used.add(n)
                return n
        raise RuntimeError("no free lounge name")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        raise RuntimeError(f"mesh for {label} did not load: {mesh}")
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
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "wire", "bloom", "flower", "lantern", "drum", "counter", "shelf")


class Batch:
    """Queues instances by (part label, mesh, material key, shadow), plus text signs and lights.
    flush() makes one ISM actor per queue. A lounge builds into its own Batch, merged only when it succeeds."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t, shadow=True):
        if mk is not None and mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk, bool(shadow)), []).append(t)

    def box(self, label, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cyl(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def cone(self, label, mk, x, y, z, length, r, yaw=0.0, pitch=0.0):
        if r < 0.3 or length < 0.3:
            return
        self._put(label, CONE, mk, xform(x, y, z, yaw, pitch, 0.0, r / 50.0, r / 50.0, length / 100.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0),
                  shadow=not any(w in mk for w in NO_SHADOW))

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder stretched from world point p0 to p1 (festoon wires between bulb points)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0,
                                       (p0[2] + p1[2]) / 2.0, yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0),
                  shadow=False)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 195, 130)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk, shadow), ts in sorted(
                self.q.items(), key=lambda kv: (kv[0][0], kv[0][1], str(kv[0][2]), kv[0][3])):
            ism_actor(f"{label}_{mk or 'own'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 = +x, 90 = +y)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if _lights[0] >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
        return
    _lights[0] += 1
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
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
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above the frame)."""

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

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 195, 130)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    z = clear.ground(x, y)
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def in_block(block, x0, x1, y0, y1, keep=KEEP_BLOCK):
    """True when the box is inside its own block, `keep` cm inside the block line (never in a street)."""
    r = OP.block(block)
    return (x0 >= r[0] + keep and x1 <= r[1] - keep and y0 >= r[2] + keep and y1 <= r[3] - keep)


# ================================================================== small parts (in a Frame, z from frame oz)
def planter(f, rng, lx, ly, z0, width=150.0):
    """A stone planter: body, lip overlapping it 0.5 cm, soil below the lip top, leaves and blooms."""
    pf = f.sub(lx, ly, 0.0, z0)
    pf.box("pl_body", "planter", 0.0, 0.0, -2.0, 40.0, 44.0, width)
    pf.box("pl_lip", "stone_white", 0.0, 0.0, 39.5, 46.0, 50.0, width + 8.0)
    pf.box("pl_soil", "soil", 0.0, 0.0, 42.0, 45.5, 36.0, width - 12.0)
    n = max(2, int(width / 28.0))
    for i in range(n):
        u = -width / 2.0 + 14.0 + (width - 28.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        pf.ell("pl_leaf", "leaf", rng.uniform(-4.0, 4.0), u, zz, 14.0, 14.0, 10.0)
        if i % 2 == 0:
            pf.ell("pl_flower", "flower_red" if (i // 2) % 2 else "flower_white", 0.0, u, zz + 6.0,
                   7.0, 7.0, 6.0)
    bump("planters")


def bollard(f, lx, ly, z0):
    """A short black bollard with a brass cap."""
    f.cyl("bd_post", "black", lx, ly, z0 - 2.0, z0 + 80.0, 7.0)
    f.cyl("bd_cap", "brass", lx, ly, z0 + 80.0, z0 + 86.0, 8.0)
    f.ell("bd_top", "brass", lx, ly, z0 + 87.0, 8.0, 8.0, 3.0)
    bump("bollards")


def festoon(f, p0, p1, sag=45.0, step=220.0):
    """A sagging wire with warm bulbs between two frame-local points (x, y, z above f.oz)."""
    p0w = f.world(p0[0], p0[1])
    p1w = f.world(p1[0], p1[1])
    z0, z1 = f.oz + p0[2], f.oz + p1[2]
    ln = math.hypot(p1w[0] - p0w[0], p1w[1] - p0w[1])
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0w[0] + (p1w[0] - p0w[0]) * t, p0w[1] + (p1w[1] - p0w[1]) * t,
                    z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        f.b.seg("fst_wire", "wire", a, c, 0.5)
    for i, p in enumerate(pts[1:-1]):
        f.b.cyl("fst_holder", "black", p[0], p[1], p[2] - 2.0, 4.0, 1.5)
        f.b.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


def armchair(f, lx, ly, z0, yaw=0.0, cushion="fabric_cream"):
    """A reading armchair facing +x of its frame: charcoal frame, pale fabric cushions, brass studs."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx, dy in ((-30.0, -28.0), (-30.0, 28.0), (30.0, -28.0), (30.0, 28.0)):
        cf.box("ac_leg", "black", dx, dy, -2.0, 14.0, 4.0, 4.0)
    cf.box("ac_seat", "charcoal", 0.0, 0.0, 14.0, 34.0, 78.0, 74.0)
    cf.box("ac_cushion", cushion, 4.0, 0.0, 34.0, 44.0, 60.0, 60.0)
    cf.box("ac_back", "charcoal", -36.0, 0.0, 34.0, 104.0, 14.0, 74.0, pitch=-8.0)
    cf.box("ac_back_pad", cushion, -28.0, 0.0, 44.0, 96.0, 9.0, 58.0, pitch=-8.0)
    for sy in (-1.0, 1.0):
        cf.box("ac_side", "charcoal", 2.0, sy * 40.0, 14.0, 62.0, 70.0, 12.0)
        cf.box("ac_side_top", cushion, 2.0, sy * 40.0, 62.0, 68.0, 72.0, 14.0)
    for i in range(5):
        cf.ell("ac_stud", "brass", -43.5, -24.0 + i * 12.0, 96.0, 1.6, 1.6, 1.6)
    bump("armchairs")


def side_table(f, lx, ly, z0, rng):
    """A small round side table: dark pedestal, pale stone top, a book stack and a cup."""
    tf = f.sub(lx, ly, 0.0, z0)
    tf.cyl("st_foot", "black", 0.0, 0.0, -2.0, 2.0, 24.0)
    tf.cyl("st_stem", "black", 0.0, 0.0, 2.0, 52.0, 3.0)
    tf.cyl("st_top", "stone_white", 0.0, 0.0, 52.0, 57.0, 30.0)
    tf.cyl("st_rim", "brass", 0.0, 0.0, 50.5, 53.0, 31.0)
    tf.box("st_book1", rng.choice(BOOK_KEYS), -6.0, 4.0, 57.0, 60.5, 22.0, 16.0, yaw=rng.uniform(-12.0, 12.0))
    tf.box("st_book2", rng.choice(BOOK_KEYS), -6.0, 4.0, 60.5, 63.5, 18.0, 13.0, yaw=rng.uniform(-12.0, 12.0))
    tf.cyl("st_cup", "book_cream", 14.0, -10.0, 57.0, 64.0, 3.5)
    bump("side tables")


def floor_lamp(f, lx, ly, z0):
    """A floor lamp: dark base and stem, glowing drum shade, warm bulb inside."""
    f.cyl("fl_base", "black", lx, ly, z0 - 2.0, z0 + 3.0, 16.0)
    f.cyl("fl_stem", "dark_metal", lx, ly, z0 + 3.0, z0 + 150.0, 2.2)
    f.cyl("fl_shade", "drum_glow", lx, ly, z0 + 148.0, z0 + 176.0, 20.0)
    f.cyl("fl_cap", "black", lx, ly, z0 + 176.0, z0 + 180.0, 20.5)
    f.ell("fl_bulb", "bulb_warm", lx, ly, z0 + 160.0, 4.0, 4.0, 6.0)
    bump("floor lamps")


def bistro_chair(ff):
    """A bistro chair facing +x of its frame: seat, back, back rail and four legs into the seat."""
    ff.box("ch_seat", "black", 0.0, 0.0, 43.0, 46.0, 42.0, 40.0)
    ff.box("ch_back", "black", -19.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "black", dx, dy, 0.0, 43.5, 2.5, 2.5)


def cafe_table(ff, rng, chairs=2):
    """A round terrace table with chairs facing it, a plate and a bottle on the pale stone top."""
    ff.cyl("ct_top", "stone_white", 0.0, 0.0, 69.5, 73.5, 38.0)
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    ff.cyl("ct_candle", "bulb_amber", 10.0, 8.0, 73.0, 77.0, 2.2)
    ff.cyl("ct_plate", "stone_white", -12.0, 14.0, 73.0, 75.0, 11.0)
    ff.cyl("ct_bottle", "glass", 16.0, -14.0, 73.0, 97.0, 4.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)
        bistro_chair(cf)
    bump("cafe tables")


def lantern_post(f, lx, ly, h=300.0):
    """A classic black lantern post; returns its lantern top for a festoon span."""
    f.cyl("lp_base", "black", lx, ly, -2.0, 40.0, 16.0)
    f.cyl("lp_base", "black", lx, ly, 40.0, 60.0, 11.0)
    f.cyl("lp_pole", "black", lx, ly, 58.0, h - 50.0, 6.0)
    f.cyl("lp_collar", "brass", lx, ly, h - 52.0, h - 44.0, 8.0)
    f.box("lp_lantern", "lantern", lx, ly, h - 42.0, h + 14.0, 26.0, 26.0)
    f.box("lp_frame", "black", lx, ly, h - 46.0, h - 42.0, 32.0, 32.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f.box("lp_frame", "black", lx + sx * 13.5, ly + sy * 13.5, h - 44.0, h + 16.0, 3.0, 3.0)
    f.box("lp_frame", "black", lx, ly, h + 14.0, h + 18.0, 31.0, 31.0)
    f.cone("lp_cap", "black", lx, ly, h + 16.0, h + 46.0, 26.0)
    f.cyl("lp_finial", "brass", lx, ly, h + 42.0, h + 52.0, 4.0)
    bump("lantern posts")
    return lx, ly, h + 10.0


def bench(f, lx, ly, yaw):
    """A street bench: dark-metal seat slats on two end frames, its back at local +x (faces -x)."""
    bf = f.sub(lx, ly, yaw)
    for k in range(3):
        bf.box("bench_slat", "dark_metal", -18.0 + k * 14.0, 0.0, 42.0, 46.0, 11.0, 180.0)
    for k in range(2):
        bf.box("bench_backslat", "dark_metal", 22.0 + k * 2.0, 0.0, 58.0 + k * 16.0, 68.0 + k * 16.0, 3.0, 180.0)
    for sy in (-80.0, 80.0):
        bf.box("bench_frame", "black", 0.0, sy, 0.0, 46.0, 46.0, 6.0)
        bf.box("bench_frame", "black", 24.0, sy, 46.0, 86.0, 5.0, 6.0)
    bump("benches")


def awning_pergola(f, rng, cx, cy, length, mk):
    """A freestanding awning over terrace tables: four dark posts into a flat cloth roof,
    a scalloped valance and warm bulbs under its front edge (no facade is touched)."""
    for sx in (-1.0, 1.0):
        for py in (30.0, 240.0):
            x = cx + sx * (length / 2.0 - 20.0)
            f.cyl("perg_post", "dark_metal", x, cy + py, -2.0, 252.0, 5.0)
            f.cyl("perg_foot", "black", x, cy + py, -3.0, 5.0, 10.0)
            f.cyl("perg_collar", "brass", x, cy + py, 240.0, 250.0, 8.0)
    y_mid = cy + 135.0
    f.boxc("perg_roof", mk, cx, y_mid, 251.25, length + 60.0, 280.0, 2.5)
    f.box("perg_ridge", "dark_metal", cx, cy + 240.0, 251.5, 257.5, length + 40.0, 8.0)
    y_edge = cy + 12.0
    f.box("perg_valance", mk, cx, y_edge, 224.0, 252.0, length + 40.0, 2.5)
    n = max(4, int(length / 55.0))
    for i in range(n):
        x = cx - length / 2.0 + 25.0 + (length - 50.0) * i / (n - 1)
        f.ell("perg_scallop", mk, x, y_edge, 220.0, 24.0, 1.5, 12.0)
        f.cyl("perg_holder", "black", x, y_edge + 5.0, 211.0, 226.0, 0.8)
        f.ell("perg_bulb", "bulb_warm" if i % 2 else "bulb_amber", x, y_edge + 5.0, 209.0, 3.2, 3.2, 4.0)
    bump("awning pergolas")


# ================================================================== library parts
def shelf_wall(f, rng, lx, ly, z0, length, yaw=0.0, height=620.0):
    """A tall book wall facing +y of its turn, its back against a wall: dark uprights with brass caps,
    nine shelf levels, shelf glow strips and rows of book spines in non-brown colours."""
    sf = f.sub(lx, ly, yaw, z0)
    DEPTH = 34.0
    nsec = max(2, int(length / 120.0))
    sec = length / nsec
    for s in range(nsec + 1):
        x = -length / 2.0 + s * sec
        sf.box("bw_upright", "shelf", x, 0.0, -2.0, height, 6.0, DEPTH + 4.0)
        sf.box("bw_upright_cap", "brass", x, 0.0, height, height + 6.0, 8.0, DEPTH + 6.0)
    sf.box("bw_plinth", "charcoal", 0.0, 0.0, -2.0, 14.0, length, DEPTH + 6.0)
    sf.box("bw_back", "shelf", 0.0, -DEPTH / 2.0 + 2.0, 12.0, height, length, 3.0)
    sf.box("bw_cornice", "brass", 0.0, 0.0, height, height + 8.0, length + 6.0, DEPTH + 8.0)
    levels = [16.0 + k * 66.0 for k in range(9)]
    for lv in levels:
        sf.box("bw_board", "shelf", 0.0, 0.0, lv - 3.0, lv, length, DEPTH - 4.0)
        if lv > levels[0]:
            sf.box("bw_strip", "shelf_glow", 0.0, 4.0, lv - 5.0, lv - 3.0, length - 20.0, DEPTH - 14.0)
    for s in range(nsec):
        x0 = -length / 2.0 + s * sec + 6.0
        for lv in levels:
            x = x0 + rng.uniform(0.0, 4.0)
            while x < x0 + sec - 14.0:
                bw = rng.uniform(3.5, 6.5)
                bh = rng.uniform(19.0, 31.0)
                bd = rng.uniform(16.0, 22.0)
                by = rng.uniform(0.0, 4.0)
                lean = rng.choice((0.0, 0.0, 0.0, 6.0))
                sf.box("bw_book", rng.choice(BOOK_KEYS), x + bw / 2.0, by, lv - 0.5, lv + bh, bw, bd,
                       pitch=lean)
                x += bw + rng.uniform(0.2, 1.6)
                if rng.random() < 0.06:      # an occasional gap, so runs never read as a solid bar
                    x += rng.uniform(4.0, 10.0)
    bump("book walls")


def library_ladder(f, lx, ly):
    """A rolling library ladder leaning on the book wall: brass rails, rungs and a top hook.
    Built in a frame turned 90 so its local +x points at the book wall (the rails lean that way)."""
    lf = f.sub(lx, ly, 90.0)
    pitch = 5.0
    lean = math.tan(math.radians(pitch))
    for sy in (-28.0, 28.0):
        lf.rod("ld_rail", "brass", 320.0 * math.sin(math.radians(pitch)), sy, 310.0, 640.0, 2.2, pitch=pitch)
    for i in range(12):
        h = 55.0 + i * 46.0
        lf.rod("ld_rung", "brass", h * lean, 0.0, h, 58.0, 1.6, roll=90.0)
    lf.box("ld_hook", "brass", 620.0 * lean, 0.0, 600.0, 618.0, 8.0, 64.0)
    lf.rod("ld_wheel", "black", 0.0, -34.0, 7.0, 10.0, 2.8, roll=90.0)
    lf.rod("ld_wheel", "black", 0.0, 34.0, 7.0, 10.0, 2.8, roll=90.0)
    bump("library ladders")


def reading_table(f, lx, ly, z0, rng):
    """A long reading table: pale top, dark apron and legs, four chairs facing it, two table lamps,
    book stacks and a cup."""
    tf = f.sub(lx, ly, 0.0, z0)
    W, D = 200.0, 85.0
    tf.box("rt_top", "stone_white", 0.0, 0.0, 72.0, 78.0, W, D)
    tf.box("rt_apron", "black", 0.0, 0.0, 60.0, 72.0, W - 24.0, D - 24.0)
    tf.box("rt_trim", "brass", 0.0, 0.0, 70.0, 72.0, W - 10.0, D - 10.0)
    for dx in (-W / 2.0 + 12.0, W / 2.0 - 12.0):
        for dy in (-D / 2.0 + 10.0, D / 2.0 - 10.0):
            tf.box("rt_leg", "black", dx, dy, 0.0, 72.0, 6.0, 6.0)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf = tf.sub(sx * 55.0, sy * (D / 2.0 + 30.0), yaw=-sy * 90.0)
            bistro_chair(cf)
    for sx in (-58.0, 58.0):
        tf.cyl("rt_lamp_base", "black", sx, 0.0, 78.0, 80.0, 10.0)
        tf.cyl("rt_lamp_stem", "brass", sx, 0.0, 80.0, 108.0, 1.2)
        tf.cyl("rt_lamp_shade", "drum_glow", sx, 0.0, 104.0, 118.0, 10.0)
        tf.ell("rt_lamp_bulb", "bulb_warm", sx, 0.0, 106.0, 2.5, 2.5, 3.5)
    tf.box("rt_stack1", rng.choice(BOOK_KEYS), 10.0, -10.0, 78.0, 83.0, 26.0, 18.0, yaw=6.0)
    tf.box("rt_stack2", rng.choice(BOOK_KEYS), 10.0, -10.0, 83.0, 87.0, 22.0, 15.0, yaw=-8.0)
    tf.cyl("rt_cup", "book_cream", -14.0, 18.0, 78.0, 85.0, 3.4)
    bump("reading tables")


def bar_stool(f, lx, ly, z0):
    """A counter stool: charcoal seat, dark stem, brass foot ring."""
    f.cyl("bs_seat", "charcoal", lx, ly, z0 + 62.0, z0 + 68.0, 16.0)
    f.cyl("bs_stem", "black", lx, ly, z0 - 2.0, z0 + 62.0, 2.6)
    f.cyl("bs_foot", "brass", lx, ly, z0 + 12.0, z0 + 15.0, 13.0)
    f.cyl("bs_plate", "black", lx, ly, z0 - 2.0, z0 + 1.0, 18.0)
    bump("bar stools")


def coffee_bar(f, rng, lx, ly, z0):
    """The coffee bar along a west wall, its front facing local +x: fluted dark counter with a pale
    top and brass rail, back bar with cups, glasses, espresso machine and pastry case, menu board
    and three stools."""
    cf = f.sub(lx, ly, 0.0, z0)
    W = 460.0
    cf.box("cb_toe", "black", 0.0, 0.0, -2.0, 6.0, 54.0, W - 20.0)
    cf.box("cb_body", "counter", 0.0, 0.0, 6.0, 96.0, 60.0, W)
    for i in range(7):
        yy = -W / 2.0 + 40.0 + i * ((W - 80.0) / 6.0)
        cf.box("cb_flute", "black", 31.0, yy, 10.0, 92.0, 3.0, 12.0)
    cf.box("cb_top", "stone_white", 0.0, 0.0, 96.0, 104.0, 78.0, W + 40.0)
    cf.box("cb_top_edge", "brass", 0.0, 0.0, 94.0, 96.0, 74.0, W + 36.0)
    cf.rod("cb_rail", "brass", 48.0, 0.0, 22.0, W - 40.0, 2.0, roll=90.0)
    for yy in (-W / 2.0 + 50.0, W / 2.0 - 50.0):
        cf.rod("cb_rail_post", "brass", 38.0, yy, 22.0, 22.0, 1.6, pitch=90.0)
    # back bar: cabinet, top, shelves, back panel and menu board
    cf.box("cb_back_base", "shelf", -150.0, 0.0, -2.0, 100.0, 50.0, W)
    cf.box("cb_back_top", "stone_white", -150.0, 0.0, 100.0, 106.0, 56.0, W + 10.0)
    cf.box("cb_back_panel", "shelf", -172.0, 0.0, 106.0, 300.0, 3.0, W)
    for lv in (160.0, 210.0):
        cf.box("cb_shelf", "shelf", -160.0, 0.0, lv - 3.0, lv, 28.0, W - 30.0)
        cf.box("cb_shelf_light", "shelf_glow", -146.0, 0.0, lv - 5.0, lv - 3.0, 1.2, W - 40.0)
        for i in range(9):
            yy = -W / 2.0 + 40.0 + i * ((W - 80.0) / 8.0)
            if rng.random() < 0.55:
                cf.cyl("cb_cup", rng.choice(("book_cream", "book_red", "book_grey")), -160.0, yy,
                       lv, lv + 9.0, 3.6)
            else:
                cf.cyl("cb_glass", "glass", -160.0, yy, lv, lv + 14.0, 3.0)
    cf.box("cb_menu", "black", -173.0, 0.0, 220.0, 284.0, 2.0, 300.0)
    cf.box("cb_menu_edge", "brass", -173.0, 0.0, 216.0, 220.0, 2.5, 304.0)
    cf.text("cb_menu_text", "ESPRESSO  POUR-OVER  PASTRY", -175.0, 0.0, 252.0, 7.0, (255, 226, 186), yaw=0.0)
    # espresso machine and pastry case on the counter
    cf.box("cb_machine", "steel", 8.0, -110.0, 104.0, 134.0, 46.0, 70.0)
    cf.box("cb_machine_top", "black", 8.0, -110.0, 134.0, 138.0, 40.0, 62.0)
    for yy in (-128.0, -92.0):
        cf.rod("cb_group", "brass", 26.0, yy, 122.0, 8.0, 5.0, roll=90.0)
        cf.cyl("cb_porta", "black", 34.0, yy, 112.0, 118.0, 2.6)
    cf.cyl("cb_steam", "steel", 4.0, -146.0, 104.0, 150.0, 1.6)
    for i in range(3):
        cf.cyl("cb_machine_cup", "book_cream", 8.0, -130.0 + i * 18.0, 138.0, 143.0, 3.0)
    cf.box("cb_case_base", "black", 8.0, 130.0, 104.0, 112.0, 40.0, 90.0)
    cf.box("cb_case_glass", "glass", 8.0, 130.0, 112.0, 150.0, 40.0, 90.0)
    cf.box("cb_case_top", "brass", 8.0, 130.0, 150.0, 153.0, 44.0, 94.0)
    for i, mk in enumerate(("book_cream", "book_red", "book_gold")):
        cf.cyl("cb_cake", mk, 8.0, 100.0 + i * 26.0, 112.0, 122.0, 8.0)
    for yy in (-150.0, 0.0, 150.0):
        bar_stool(f, lx + 55.0, ly + yy, z0)
    # pendants on long cords from the high ceiling
    for yy in (-120.0, 120.0):
        cf.cyl("cb_cord", "black", -20.0, yy, 300.0, HALL_H - 27.0, 1.0)
        cf.cyl("cb_shade", "brass", -20.0, yy, 280.0, 302.0, 20.0)
        cf.ell("cb_bulb", "bulb_warm", -20.0, yy, 274.0, 4.0, 4.0, 6.0)
    bump("coffee bars")


def chandelier_ring(f, lx, ly, z):
    """A brass ring chandelier hung from the ceiling on four chains, with warm globe bulbs.
    The ring is 24 short brass segments round a 90 cm radius (no solid disc)."""
    f.cyl("ch_hub", "brass", lx, ly, z + 6.0, z + 12.0, 14.0)
    for k in range(24):
        a = math.radians(k * 15.0)
        px, py = lx + math.cos(a) * 90.0, ly + math.sin(a) * 90.0
        f.box("ch_ring", "brass", px, py, z, z + 5.0, 23.4, 3.5, yaw=math.degrees(a) + 90.0)
    for k in range(4):
        a = math.radians(k * 90.0 + 45.0)
        px, py = lx + math.cos(a) * 70.0, ly + math.sin(a) * 70.0
        f.b.seg("ch_chain", "brass", (f.world(px, py)[0], f.world(px, py)[1], f.oz + z + 5.0),
                (f.world(lx, ly)[0], f.world(lx, ly)[1], f.oz + HALL_H - 27.0), 0.7)
    for k in range(8):
        a = math.radians(k * 45.0)
        px, py = lx + math.cos(a) * 90.0, ly + math.sin(a) * 90.0
        f.cyl("ch_cup", "brass", px, py, z - 8.0, z + 1.0, 4.0)
        f.ell("ch_bulb", "bulb_warm", px, py, z - 14.0, 4.0, 4.0, 5.0)
    bump("chandeliers")


def pendant(f, lx, ly, z_bottom, r=18.0):
    """A drum pendant on a long cord from the ceiling; z_bottom is the shade's bottom."""
    f.cyl("pd_cord", "black", lx, ly, z_bottom + 24.0, HALL_H - 27.0, 1.0)
    f.cyl("pd_shade", "drum_glow", lx, ly, z_bottom, z_bottom + 24.0, r)
    f.cyl("pd_cap", "brass", lx, ly, z_bottom + 24.0, z_bottom + 27.0, r + 1.0)
    f.ell("pd_bulb", "bulb_warm", lx, ly, z_bottom + 8.0, 4.0, 4.0, 5.0)
    bump("pendants")


def globe_stand(f, lx, ly, z0):
    """A brass globe on a dark tripod stand."""
    f.cyl("gb_foot", "black", lx, ly, z0 - 2.0, z0 + 3.0, 18.0)
    f.cyl("gb_stem", "brass", lx, ly, z0 + 3.0, z0 + 62.0, 2.2)
    f.cyl("gb_meridian", "brass", lx, ly, z0 + 82.0, z0 + 87.0, 24.0, ry=2.0)
    f.ell("gb_sphere", "book_navy", lx, ly, z0 + 84.0, 22.0, 22.0, 22.0)
    f.cyl("gb_cap", "brass", lx, ly, z0 + 105.0, z0 + 109.0, 4.0)
    bump("globes")


def card_catalog(f, lx, ly, z0):
    """A low card catalogue: dark cabinet, brass pulls, pale top with a small lamp and a plant."""
    cf = f.sub(lx, ly, 0.0, z0)
    cf.box("cc_body", "shelf", 0.0, 0.0, -2.0, 104.0, 60.0, 90.0)
    cf.box("cc_top", "stone_white", 0.0, 0.0, 104.0, 110.0, 66.0, 96.0)
    for i in range(4):
        z = 8.0 + i * 24.0
        cf.box("cc_drawer", "black", 31.0, 0.0, z, z + 20.0, 2.0, 80.0)
        cf.rod("cc_pull", "brass", 33.0, 0.0, z + 10.0, 20.0, 3.0, roll=90.0)
    cf.cyl("cc_lamp_base", "black", 0.0, 0.0, 110.0, 112.0, 8.0)
    cf.cyl("cc_lamp_stem", "brass", 0.0, 0.0, 112.0, 138.0, 1.2)
    cf.cyl("cc_lamp_shade", "drum_glow", 0.0, 0.0, 134.0, 148.0, 9.0)
    cf.ell("cc_lamp_bulb", "bulb_warm", 0.0, 0.0, 136.0, 2.5, 2.5, 3.5)
    bump("card catalogues")


def tall_window(f, lx, ly, z0, z1, width, yaw=0.0):
    """A tall warm-lit window panel set 1 cm proud of a wall face: black frame, mullions, transom and
    a glow strip at the head (reads as a lit window from inside; the wall behind is untouched)."""
    wf = f.sub(lx, ly, yaw)
    wf.box("tw_panel", "window_lit", 1.0, 0.0, z0, z1, 2.0, width)
    wf.box("tw_sill", "black", 2.0, 0.0, z0 - 8.0, z0, 4.0, width + 12.0)
    wf.box("tw_head", "black", 2.0, 0.0, z1, z1 + 8.0, 4.0, width + 12.0)
    for sy in (-1.0, 1.0):
        wf.box("tw_jamb", "black", 2.0, sy * (width / 2.0 + 4.0), z0, z1, 4.0, 8.0)
    wf.box("tw_mull", "black", 2.5, 0.0, z0, z1, 3.0, 7.0)
    wf.box("tw_transom", "black", 2.5, 0.0, z0 + (z1 - z0) * 0.55, z0 + (z1 - z0) * 0.55 + 6.0, 3.0, width)
    wf.box("tw_glow", "glow_warm", 2.0, 0.0, z1 - 6.0, z1 - 2.0, 1.5, width - 8.0)
    bump("windows")


# ================================================================== the hall
def hall(f, name, rng):
    """The double-height reading hall: shell, glass front, book wall, coffee bar, reading table,
    two armchair nooks, catalogue, globe, chandelier and pendants. f is the hall centre on the pad."""
    W, D, H = 1300.0, 700.0, HALL_H
    # floor slab sunk into the pad, then the interior stone floor
    f.box("hall_floor", "stone", 0.0, 0.0, -6.5, 0.5, W + 120.0, D + 120.0)
    f.box("hall_floor_in", "int_floor", 0.0, 0.0, 0.5, 4.0, W, D)
    # roof: deep slab with a perimeter edge band, brass cap, a ceiling just under the wall tops and beams
    f.box("hall_roof", "concrete", 0.0, 0.0, H, H + 36.0, W + 160.0, D + 160.0)
    for (mx, my, sx, sy) in ((0.0, D / 2.0 + 50.0, W + 160.0, 60.0), (0.0, -(D / 2.0 + 50.0), W + 160.0, 60.0),
                            (W / 2.0 + 50.0, 0.0, 60.0, D), (-(W / 2.0 + 50.0), 0.0, 60.0, D)):
        f.box("hall_roof_edge", "black", mx, my, H - 27.0, H + 1.0, sx, sy)
    # parapet ring with a brass coping, and a little roof plant (seen from the campus buildings)
    for (mx, my, sx, sy) in ((0.0, D / 2.0 + 70.0, W + 180.0, 20.0), (0.0, -(D / 2.0 + 70.0), W + 180.0, 20.0),
                            (W / 2.0 + 70.0, 0.0, 20.0, D + 120.0), (-(W / 2.0 + 70.0), 0.0, 20.0, D + 120.0)):
        f.box("hall_parapet", "dark_metal", mx, my, H + 1.0, H + 56.0, sx, sy)
        f.box("hall_coping", "brass", mx, my, H + 56.0, H + 60.0, sx, sy)
    f.box("roof_hvac", "steel", 250.0, 100.0, H + 36.0, H + 96.0, 200.0, 120.0)
    for i in range(4):
        f.box("roof_louvre", "black", 250.0, 39.0, H + 48.0 + i * 10.0, H + 54.0 + i * 10.0, 180.0, 2.0)
    f.box("roof_hvac_top", "black", 250.0, 100.0, H + 96.0, H + 100.0, 190.0, 110.0)
    f.cyl("roof_stack", "dark_metal", -350.0, 150.0, H + 36.0, H + 110.0, 8.0)
    f.cyl("roof_stack_cap", "brass", -350.0, 150.0, H + 110.0, H + 116.0, 11.0)
    f.box("hall_ceiling", "black", 0.0, 0.0, H - 27.0, H - 25.0, W, D - 8.0)
    for bx in (-400.0, 0.0, 400.0):
        f.box("hall_beam", "dark_metal", bx, 0.0, H - 37.0, H - 27.0, 22.0, D - 120.0)
        f.box("hall_beam_light", "counter_glow", bx, 0.0, H - 39.0, H - 37.0, 16.0, D - 160.0)
    for dx in (-500.0, -200.0, 200.0, 500.0):
        for dy in (-200.0, 0.0, 200.0):
            f.cyl("hall_downlight", "glow_warm", dx, dy, H - 30.0, H - 27.0, 7.0)
    # front fascia, lit name band and the sign (south face)
    f.box("hall_fascia", "black", 0.0, -(D / 2.0 + 70.0), H - 80.0, H - 27.0, W - 120.0, 6.0)
    f.box("hall_band", "glow_warm", 0.0, -(D / 2.0 + 73.5), H - 68.0, H - 36.0, W - 200.0, 1.5)
    f.text("hall_name", name, 0.0, -(D / 2.0 + 76.0), H - 52.0, 18.0, (66, 40, 14), yaw=-90.0)
    f.box("hall_fascia_back", "black", 0.0, D / 2.0 + 70.0, H - 80.0, H - 27.0, W - 120.0, 6.0)
    # back wall (pale stone) with a black plinth and brass cap
    f.box("hall_plinth", "black", 0.0, D / 2.0 - 30.0, 4.0, 16.0, W, 66.0)
    f.box("hall_back", "stone_white", 0.0, D / 2.0 - 30.0, 16.0, H - 26.0, W, 60.0)
    f.box("hall_back_cap", "brass", 0.0, D / 2.0 - 30.0, H - 40.0, H - 26.0, W + 4.0, 64.0)
    f.box("hall_back_band", "stone_light", 0.0, D / 2.0 + 1.5, 300.0, 312.0, W, 3.0)
    for sx in (-1.0, 1.0):
        f.box("hall_corner_bead", "brass", sx * (W / 2.0), D / 2.0, 16.0, H - 26.0, 6.0, 6.0)
    # end walls (stone) with wainscot veneer, brass rail and caps
    for sx in (-1.0, 1.0):
        x = sx * (W / 2.0 - 30.0)
        f.box("hall_end_plinth", "black", x, 0.0, 4.0, 16.0, 66.0, D - 120.0)
        f.box("hall_end", "stone", x, 0.0, 16.0, H - 26.0, 60.0, D - 120.0)
        f.box("hall_end_cap", "brass", x, 0.0, H - 40.0, H - 26.0, 64.0, D - 116.0)
        f.box("hall_wainscot", "shelf", x - sx * 31.0, 0.0, 16.0, 108.0, 2.0, D - 160.0)
        f.box("hall_chair_rail", "brass", x - sx * 32.5, 0.0, 104.0, 108.0, 3.0, D - 156.0)
    # glass front: sill, head, mullions with brass caps, mid rail, and glazed double doors
    gy = -(D / 2.0 - 4.0)
    f.box("hall_glass", "glass", 0.0, gy, 4.0, H - 26.0, W - 120.0, 3.0)
    f.box("hall_sill", "black", 0.0, gy, 4.0, 22.0, W - 120.0, 8.0)
    f.box("hall_head", "black", 0.0, gy, H - 46.0, H - 26.0, W - 120.0, 8.0)
    f.box("hall_mid_rail", "brass", 0.0, gy, 300.0, 306.0, W - 120.0, 5.0)
    n = 8
    for i in range(n + 1):
        mx = -W / 2.0 + 60.0 + i * ((W - 120.0) / n)
        if i == n // 2:
            continue                    # the centre mullion would sit inside the meeting door post
        f.box("hall_mull", "black", mx, gy, 22.0, H - 46.0, 10.0, 8.0)
        f.box("hall_mull_cap", "brass", mx, gy - 5.0, 22.0, H - 46.0, 6.0, 2.0)
    f.box("hall_door_l", "glass_upper", -46.0, gy - 2.0, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_r", "glass_upper", 46.0, gy - 2.0, 4.0, 290.0, 84.0, 3.0)
    f.box("hall_door_post", "brass", 0.0, gy - 2.0, 4.0, 296.0, 8.0, 8.0)
    f.box("hall_door_frame", "brass", 0.0, gy - 2.0, 290.0, 296.0, 188.0, 8.0)
    f.box("hall_door_thresh", "dark_metal", 0.0, gy - 2.0, 0.0, 4.5, 200.0, 14.0)
    for dx in (-76.0, 76.0):
        f.box("hall_pull", "brass", dx, gy - 5.0, 120.0, 220.0, 4.0, 4.0)
    # tall warm windows high on both end walls (above the bar shelves on the west)
    for sy in (-150.0, 150.0):
        tall_window(f, -(W / 2.0 - 60.0), sy, 360.0, 620.0, 220.0, yaw=0.0)
    tall_window(f, W / 2.0 - 60.0, 0.0, 230.0, 640.0, 480.0, yaw=180.0)
    # the book wall on the back wall, and the rolling ladder in front of it
    shelf_wall(f, rng, 0.0, D / 2.0 - 77.0, 4.0, 1000.0, yaw=180.0)
    library_ladder(f, -250.0, 200.0)
    # sconces on the book-wall uprights
    for sx in (-300.0, 0.0, 300.0):
        f.box("sc_plate", "brass", sx, D / 2.0 - 95.0, 400.0, 412.0, 10.0, 3.0)
        f.cyl("sc_arm", "brass", sx, D / 2.0 - 103.0, 406.0, 408.0, 1.4)
        f.ell("sc_globe", "bulb_warm", sx, D / 2.0 - 109.0, 406.0, 5.0, 5.0, 7.0)
    # the rug and furniture
    f.box("hall_rug", "charcoal", -140.0, -225.0, 4.0, 5.5, 360.0, 230.0)
    for dx, dy, sx, sy in ((0.0, 112.0, 364.0, 6.0), (0.0, -112.0, 364.0, 6.0),
                          (179.0, 0.0, 6.0, 218.0), (-179.0, 0.0, 6.0, 218.0)):
        f.box("hall_rug_trim", "brass", -140.0 + dx, -225.0 + dy, 5.0, 6.0, sx, sy)
    coffee_bar(f, rng, -418.0, -40.0, 4.0)
    reading_table(f, 60.0, -20.0, 4.0, rng)
    armchair(f, -230.0, -240.0, 6.0, yaw=0.0)
    armchair(f, -50.0, -240.0, 6.0, yaw=180.0)
    side_table(f, -140.0, -240.0, 6.0, rng)
    floor_lamp(f, -300.0, -330.0, 6.0)
    armchair(f, 280.0, 190.0, 4.0, yaw=0.0)
    armchair(f, 440.0, 190.0, 4.0, yaw=180.0, cushion="fabric_sage")
    side_table(f, 360.0, 190.0, 4.0, rng)
    floor_lamp(f, 520.0, 210.0, 4.0)
    card_catalog(f, 450.0, -120.0, 4.0)
    globe_stand(f, 500.0, -280.0, 4.0)
    # window seat under the tall east window, with a framed print above it
    f.box("ws_seat", "stone_white", 560.0, 0.0, 4.0, 44.0, 60.0, 360.0)
    f.box("ws_cushion", "fabric_sage", 555.0, 0.0, 44.0, 50.0, 50.0, 340.0)
    for sy in (-120.0, 120.0):
        f.box("ws_pillow", "fabric_cream", 548.0, sy, 50.0, 68.0, 12.0, 44.0, yaw=8.0)
    f.box("art_back", "book_navy", 589.0, 0.0, 110.0, 200.0, 2.0, 180.0)
    f.box("art_frame_t", "brass", 587.5, 0.0, 196.0, 204.0, 3.0, 196.0)
    f.box("art_frame_b", "brass", 587.5, 0.0, 106.0, 114.0, 3.0, 196.0)
    f.box("art_frame_l", "brass", 587.5, -94.0, 110.0, 200.0, 3.0, 8.0)
    f.box("art_frame_r", "brass", 587.5, 94.0, 110.0, 200.0, 3.0, 8.0)
    # upper dressing: chandelier ring and drum pendants
    chandelier_ring(f, 0.0, 0.0, 520.0)
    pendant(f, 60.0, -20.0, 440.0)
    pendant(f, -140.0, -240.0, 430.0)
    pendant(f, 360.0, 190.0, 450.0)
    # three real lights; everything else is emissive
    f.light("hall_light_bar", -418.0, -40.0, 300.0, 220.0, 900.0, (255, 195, 130))
    f.light("hall_light_read", 60.0, -20.0, 320.0, 190.0, 850.0, (255, 200, 140))
    f.light("hall_light_back", 300.0, 200.0, 320.0, 170.0, 800.0, (255, 190, 125))
    bump("halls")


# ================================================================== the terrace and entry
def terrace(f, name, rng):
    """The reading terrace in front of the hall: stone deck, awning pergola with cafe tables,
    an armchair pair, planters, lantern posts with a festoon span and a bench."""
    f.box("ter_stone", "stone_light", 0.0, 0.0, 0.5, 4.0, 1600.0, 560.0)
    f.box("ter_band", "field", 0.0, -250.0, 4.0, 6.0, 1600.0, 60.0)
    awning_pergola(f, rng, -380.0, -120.0, 820.0, rng.choice(("awning_cream", "awning_green")))
    for lx in (-560.0, -260.0):
        cafe_table(f.sub(lx, 40.0, rng.choice((0.0, 90.0)), 4.0), rng, chairs=2)
    armchair(f, 470.0, 30.0, 4.0, yaw=90.0)
    armchair(f, 470.0, 170.0, 4.0, yaw=-90.0)
    side_table(f, 470.0, 100.0, 4.0, rng)
    floor_lamp(f, 600.0, -100.0, 4.0)
    for px, py in ((-740.0, 200.0), (740.0, 200.0), (-740.0, -200.0), (740.0, -200.0)):
        planter(f, rng, px, py, 4.0, width=140.0)
    tops = []
    for lx in (-640.0, 640.0):
        tops.append(lantern_post(f, lx, -250.0, h=280.0))
    festoon(f, tops[0], tops[1], sag=50.0)
    bench(f.sub(0.0, 0.0, 0.0, 4.0), 160.0, -180.0, 180.0)
    f.light("ter_light", -380.0, -120.0, 230.0, 160.0, 900.0, (255, 195, 130))
    bump("terraces")


def entry(f, name):
    """The entry walk from the pad edge to the hall doors: paved strip, flat canopy on two posts,
    downlights and a double-sided blade sign."""
    f.box("ent_walk", "field", 0.0, 0.0, -7.0, 3.0, 700.0, 360.0)
    f.box("ent_band", "stone_white", 0.0, 0.0, 3.0, 4.5, 660.0, 320.0)
    for bx in (-380.0, 380.0):
        bollard(f, bx, -200.0, 0.0)
    for lx in (-220.0, 220.0):
        for ly in (-120.0, 120.0):
            f.cyl("ent_post", "dark_metal", lx, ly, -2.0, 290.0, 5.0)
            f.cyl("ent_post_cap", "brass", lx, ly, 280.0, 288.0, 7.0)
    f.box("ent_roof", "black", 0.0, 0.0, 288.0, 296.0, 560.0, 300.0)
    f.box("ent_roof_edge", "brass", 0.0, 0.0, 296.0, 300.0, 556.0, 296.0)
    for lx in (-170.0, -60.0, 60.0, 170.0):
        for ly in (-90.0, 90.0):
            f.cyl("ent_downlight", "glow_warm", lx, ly, 286.0, 288.5, 8.0)
    # blade sign on two posts beside the walk, lettering on both faces
    sf = f.sub(-520.0, -90.0)
    for sy in (-110.0, 110.0):
        sf.box("blade_post", "black", 0.0, sy, -2.0, 250.0, 10.0, 10.0)
    sf.box("blade_board", "black", 0.0, 0.0, 240.0, 320.0, 260.0, 10.0)
    for sy in (-1.0, 1.0):
        sf.box("blade_face", "glow_warm", 0.0, sy * 6.0, 248.0, 312.0, 246.0, 1.1)
        sf.text("blade_name", name, 0.0, sy * 7.0, 280.0, 13.0, (66, 40, 14), yaw=sy * 90.0)
    bump("entry canopies")


# ================================================================== one lounge
def slab(b, label, mk, x0, x1, y0, y1, z0, z1):
    """An axis-aligned box from its two corners (Batch.box takes a centre and sizes)."""
    b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
          x1 - x0, y1 - y0, z1 - z0)


def pad(b, cx, cy, gz, zbase, hw, hd):
    """Paved pad, kerb ring and a planting apron outside it. Returns the pad top."""
    gx, gd = hw + GRASS, hd + GRASS
    for (x0, x1, y0, y1) in ((cx - gx, cx + gx, cy + hd + 30.0, cy + gd),
                            (cx - gx, cx + gx, cy - gd, cy - hd - 30.0),
                            (cx - gx, cx - hw - 30.0, cy - hd - 30.0, cy + hd + 30.0),
                            (cx + hw + 30.0, cx + gx, cy - hd - 30.0, cy + hd + 30.0)):
        slab(b, "apron_soil", "soil", x0, x1, y0, y1, zbase, gz + 4.0)
        slab(b, "apron_grass", "grass", x0, x1, y0, y1, gz + 4.0, gz + 10.0)
    slab(b, "pad_body", "soil", cx - hw, cx + hw, cy - hd, cy + hd, zbase, gz + 10.0)
    slab(b, "pad_bed", "stone_dark", cx - hw, cx + hw, cy - hd, cy + hd, gz + 10.0, gz + 15.0)
    tile = 300.0
    nx = max(1, int(round(2 * hw / tile)))
    ny = max(1, int(round(2 * hd / tile)))
    fx, fy = 2 * hw / nx, 2 * hd / ny
    for ix in range(nx):
        for iy in range(ny):
            tx = cx - hw + (ix + 0.5) * fx
            ty = cy - hd + (iy + 0.5) * fy
            h = (ix * 7 + iy * 13 + ix * iy) % 23
            mk = "stone_white" if h == 0 else ("field" if h in (5, 17) else "pave")
            b.box("pad_tile", mk, tx, ty, gz + 15.75, fx - 1.0, fy - 1.0, 1.5)
    for (mx, my, sx, sy) in ((cx, cy + hd + 15.0, 2 * hw + 60.0, 30.0), (cx, cy - hd - 15.0, 2 * hw + 60.0, 30.0),
                            (cx - hw - 15.0, cy, 30.0, 2 * hd), (cx + hw + 15.0, cy, 30.0, 2 * hd)):
        b.box("kerb_base", "kerb", mx, my, (zbase + gz + 12.0) / 2.0, sx, sy, gz + 12.0 - zbase)
    for (mx, my, sx, sy) in ((cx, cy + hd + 17.0, 2 * hw + 64.0, 34.0), (cx, cy - hd - 17.0, 2 * hw + 64.0, 34.0),
                            (cx - hw - 17.0, cy, 34.0, 2 * hd), (cx + hw + 17.0, cy, 34.0, 2 * hd)):
        b.box("kerb_cap", "kerb", mx, my, gz + 15.25, sx, sy, 6.5)
    return gz + 16.5


def build_lounge(b, cx, cy, pz, yaw, name, rng):
    """The whole lounge on its pad (centre cx, cy, pad top pz, turned yaw)."""
    f = Frame(b, cx, cy, pz, yaw)
    hall(f.sub(0.0, 300.0), name, rng)
    terrace(f.sub(0.0, -330.0), name, rng)
    entry(f.sub(0.0, -790.0), name)
    for px, py in ((-1180.0, 760.0), (1180.0, 760.0), (-1180.0, -760.0), (1180.0, -760.0)):
        planter(f, rng, px, py, 0.0, width=150.0)
    bump("lounges")


def try_block(b, clear, block, district, name, rng):
    """Try a clear, flat site in the block (several offsets and both turns). Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx0, cy0 = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w0, d0 = 2.0 * (SITE_HW + GRASS), 2.0 * (SITE_HD + GRASS)
    for ox, oy, yaw in ((0.0, 0.0, 0.0), (-800.0, 0.0, 90.0), (800.0, 0.0, 90.0),
                       (0.0, -800.0, 0.0), (0.0, 800.0, 0.0), (-800.0, -800.0, 90.0),
                       (800.0, 800.0, 90.0)):
        cx, cy = cx0 + ox, cy0 + oy
        w, d = (w0, d0) if yaw % 180.0 == 0.0 else (d0, w0)
        xa, xb, ya, yb = cx - w / 2.0, cx + w / 2.0, cy - d / 2.0, cy + d / 2.0
        if not in_block(block, xa, xb, ya, yb):
            continue
        pts = [(xa, ya), (xb, ya), (xa, yb), (xb, yb), (cx, cy), (cx, ya), (cx, yb), (xa, cy), (xb, cy)]
        zs = []
        for (qx, qy) in pts:
            z = land(clear, qx, qy)
            if z is None:
                zs = None
                break
            zs.append(z)
        if zs is None:
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): no land (water or nothing under it)")
            continue
        if max(zs) - min(zs) > FLAT_TOL:
            log(f"skip {block} ({district}) at ({cx:.0f}, {cy:.0f}): ground varies {max(zs) - min(zs):.0f} cm")
            continue
        gz, zbase = max(zs), min(zs) - 40.0
        top = gz + HALL_H + 140.0
        if not clear.is_clear(xa, xb, ya, yb, zbase, top, margin=10.0,
                              what=f"lounge {block} ({district}) at ({cx:.0f}, {cy:.0f})"):
            continue
        hw, hd = (SITE_HW, SITE_HD) if yaw % 180.0 == 0.0 else (SITE_HD, SITE_HW)
        local = Batch()
        snap = dict(COUNT)
        try:
            pz = pad(local, cx, cy, gz, zbase, hw, hd)
            build_lounge(local, cx, cy, pz, yaw, name, rng)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            log(f"lounge FAILED on {block} ({district}), nothing from it kept: {e}\n"
                f"{traceback.format_exc()[-1200:]}")
            continue
        clear.claim(xa, xb, ya, yb, zbase, top)
        b.merge(local)
        log(f"built '{name}' on {block} ({district}) at ({cx:.0f}, {cy:.0f}) yaw {yaw:.0f} "
            f"(pad {pz:.0f}, ground {gz:.0f}, base {zbase:.0f})")
        return cx, cy
    return None


# ================================================================== run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    names = Names(LOUNGE_NAMES, LOUNGE_STEMS, LOUNGE_TAILS, "pll2x")
    built = []
    for district in DISTRICT_ORDER:
        if len(built) >= MAX_LOUNGES:
            break
        try:
            blocks = DP.theme_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            SKIPPED.append(f"{district} (no blocks)")
            continue
        placed = False
        for block in sorted(blocks, key=OP.seed):
            rng = random.Random(OP.seed(P + block))
            name = names.pop()
            try:
                at = try_block(batch, clear, block, district, name, rng)
            except Exception as e:  # noqa: BLE001
                log(f"FAILED site hunt on {block} ({district}): {e}\n{traceback.format_exc()[-1200:]}")
                SKIPPED.append(f"{block} ({district}, error)")
                continue
            if at is not None:
                built.append((district, block, name, at[0], at[1]))
                placed = True
                break
        if not placed:
            SKIPPED.append(f"{district} (nothing fitted)")
            log(f"{district}: no block had room for a reading lounge")
    batch.flush()
    log(f"libraries built: {len(built)}/{MAX_LOUNGES} " +
        (", ".join(f"'{n}' on {b} ({d})" for d, b, n, _, _ in built) or "none"))
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())) or "nothing"))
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
