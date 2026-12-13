"""hang_music: Hangout layer (add-only) on Music Row (job 287 of the office swarm).

SWARM.md job table, row 287, word for word:
"| 287 | `hang_music` | Hangout layer (add-only): Music Row: a rooftop jazz terrace, bar patios outside the live rows, an outdoor stage lawn | `hmux_` | `City/Hangout/Music` | 196, 208 (PC order) | open |"

SWARM.md, "Hangout layer (265-289, Dec 13): add-only", word for word (the parts that bind this job):
"Ryan's design rule (top of this file): a utopia loaded with places to hang out, added in everywhere, nothing torn
out. ... Each script is `unreal/Scripts/hang_<key>.py`."
"- **Additions only.** Destroy only your own prefix first. Never destroy, move or hide another job's actors. Find space
with `city_clear.Clearance(own_prefix=\"<prefix>\")`: empty lots, plaza edges, wide sidewalks (keep at least 3 m of
clear walking width), waterfronts and roofs. Keep clear of lanes, crossings, doors, stairs, the tram line and the
River Walk walkways. A district with no room logs that and ends cleanly."
"- **Each place is somewhere you'd want to sit and talk:** seating clusters (lounge sofas, bar stools at a counter,
dining tables), a bar with a back-bar and lit bottles, warm light (string lights, lanterns, uplights, fire pits),
shade (umbrellas, pergolas, awnings), planting (palms, planters), glass rails on any edge over 1 m high, and a lit name
sign with an invented name. Meshes built at run time the way the other photoreal scripts do it; no engine cubes, no
people, no real brands, no browns on facades."
"- **Roofs** (Athens-style views): find them with a downward trace the way `city_rooftops.py` does. Use a flat free roof
at least 12 m x 12 m and at least 15 m up, keep 4 m from rooftop plant (`rtopx_`), cranes, helipads and hatches, and put
a glass rail round the edge. Never on Ryan's tower (the clearance check's protected area)."
"- **Mix the looks** by district theme ..." (Music Row: dark club glass and pale stone, black metal, brass, neon
marquee edges in amber, pink and cyan; colour only in neon, fabric, bottles, planting and awnings.)
"Aim for 6 to 12 places per district where space allows, at least two of them on a roof or with a water or skyline
view. Log each place and where it went."

What it builds (label prefix hmux_, folder City/Hangout/Music; engine shapes instanced at run time the way
hang_arts.py does it, existing materials only, no new assets). Inside the Music Row district blocks
(district_plan "music": J/K x S5-S8), six ground hangouts and two rooftop hangouts:
  ground: "The Brass Needle" bar patio outside the live rows, "Amber Static" bar patio with a fire pit,
      "The Offbeat Room" jazz club patio, "Wax & Wane" record cafe patio with crate stacks,
      "Coda Green" outdoor stage lawn (low stage with backdrop, glow strips, curtains and speakers,
      lawn beds, rug-and-cushion crowd seating, festoon lights), "Second Encore" plaza lounge.
  roofs: "High Note" rooftop jazz terrace bar, "Moonlight Riff" rooftop lounge (both with glass rails round
      their own deck, so they are safe wherever the roof edge is). If fewer than two flat free roofs are found,
      the missing rooftop is built as a raised belvedere deck (5 m up, stairs, glass rails) for the skyline view.
Each place: a stone deck on a skirt down to the ground, a bar with back-bar shelves and lit bottles (or a cafe
counter kiosk), lounge sofas and armchairs or bistro sets facing their table, bar stools at the counter, shade
(pergolas, shade sails, umbrellas, awnings), planting (planter beds, courtyard trees), warm light (string-light
bulbs, pendants over the bar, fire pits, 2-3 point lights with no shadows), and a lit invented-name sign
(marquee blade signs with neon edges for the music look).

Rules this script keeps:
- Additions only. Destroys only actors whose label starts with hmux_, nothing else. Hides nothing.
- Every venue footprint is checked with city_clear.Clearance before anything is placed (footprint plus margin and
  full height) and claimed after; roofs are checked as flat free rectangles at roof level first, with a 4 m ring
  check that skips rooftop plant (rtopx_). A spot with no ground, too steep, or in the way is skipped and logged.
- Stays inside the Music Row blocks, inset 22 m from the block lines (ring 3 streets and sidewalks stay clear).
  Never on Ryan's tower (protected area, far away anyway).
- Every piece stands on the venue's own level deck or on the traced roof under it; deck tops sit 0.5 cm or more above
  what they touch. No two surfaces share a height over the same ground.
- No people, no real brands; names avoid every invented name r3_music.py deals out. No browns on facades
  (timber-look tops only on furniture, as the other hangout scripts do).

Run in the live editor (PC session only, after jobs 196 r3_music and 208).
    py "Scripts/hang_music.py"
Log: hang_music.txt next to this script.

Photoreal pass (job 472, pass_hang_music): edits this script in place, same prefix hmux_, same folder
City/Hangout/Music. Every venue stays in the spot the first pass chose; only plainly wrong detail moves
(logged here), and sign text nudges a few cm proud of new backing panels:
  1. P1: every shade_sail(...) call was missing its yaw argument, so the first venue builder raised TypeError
     and nothing was ever flushed. All five calls pass yaw 0.0 now. Sail A's pitch was inverted too (it would
     have crossed its poles); both sails now pitch down toward their low poles.
  2. P1: sofa seat/back cushions were centred cw/2 too far left, poking through the left arm and leaving the
     right seat bare. Centred between the arms now.
  3. P1: the bar's brass flutes all sat at y 0 (duplicates in one spot) and 32 cm in front of the bar body,
     floating. They now step along the bar front, butt-jointed to it. The brass foot rail floated mid-air
     between bar and stools; it sits on bracket arms off the bar front now.
  4. P1: the stage's pink neon strip was buried inside the pelmet box; it is on the pelmet's front face now.
     Speaker stacks floated 10 cm apart and record crates 4 cm apart; both stack butt-jointed now.
  5. P1: the belvedere fallback stairs climbed outward away from the deck (top tread at deck level 10 m from
     the edge, lowest tread against it), the handrail pitched across the treads instead of along them, the
     cheek walls stood detached with flat tops, and the full glass rail blocked the stair entrance. Treads
     now descend outward from the deck edge, the rail rolls along the slope on three posts a side, the cheek
     walls are gone, and the -y glass run has a 180 cm stair opening.
  6. P1: blade-sign posts stood 48 cm clear of the sign panel and the "edge" neon sat at the panel centre.
     Posts now carry the panel at its ends (on base plates), neon frames the panel edges, and the panel is
     widened 260 -> 400 cm so the name text sits on it instead of spilling past both ends.
  7. P2: planters were solid stone blocks with the soil buried inside them; they are four walls now round a
     visible soil bed 5 cm below the rim, shrubs seated on the soil. The court-tree soil disc was coplanar
     with the pot top (flicker) and its limbs floated beside the trunk; the soil now sits 1 cm below the pot
     rim and limbs embed into the trunk. Crown balls are smaller leaf/shrub clumps (11 instead of 7, same
     envelope). Sofa/armchair seat cushions now reach their backrests (back cushions rested on air before),
     and armchairs stand on legs like the sofas (their bases floated 9 cm).
  8. P2: every text sign was floating glyphs (the plaza/roof sign posts crossed through the words). Bar,
     kiosk, plaza and roof-lounge signs get a dark backing panel on posts/the back-bar frame, text 2-3 cm
     proud of its face. The cafe kiosk's back board floated 34 cm over the counter; it stands on the counter
     now with a ledge the bottles sit on.
  9. P2: glass rail shoes poked 1 cm past the deck edge and overlapped at the corners (top rails too); shoes
     and rails are flush and butt-jointed now, with steel clamps on the shoe every ~2.8 m. Glass no longer
     casts a solid shadow. Festoon bulbs hang on sockets below the wire instead of sitting on it. Pergola,
     festoon, blade-sign and sail poles get base plates/discs. Dining chairs get a two-slat back.
  10. P2: no browns on the architecture: pergola slats are black metal (was rattan), lawn rugs cream fabric
     (was rattan), kiosk valance matches its red canopy. Rattan remains only on stool/chair/armchair
     furniture, as before. Fire logs sit in the coals and lawn cushions sit on their rugs (were floating).
  11. Moves logged: the Coda Green festoon poles stood inside its corner lawn beds; they move in to
     (+-800, +-520), clear of beds, blade sign and table, strings re-spanned to match. Nothing else moves.
  12. Cleanup: the own-prefix destroy loop logged nothing when a destroy failed (now logs the label); the
     back-bar end posts were asymmetric; unused material keys (pavers, art_white) and the unused NAMES list
     are removed. No new assets, no new materials, no people, no brands.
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
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

P = "hmux_"
FOLDER = "City/Hangout/Music"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
SG = "/Game/City/Signage/"
PK = "/Game/Bay/ParkDetail/"
OX = "/Game/City/Storefronts/"
# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed.
MATS = {
    "deck": [SF + "MI_SF_PaleStone", PK + "MI_ParkX_Pave"],
    "deck_band": [SF + "MI_SF_BlackStone", SF + "MI_SF_Paving"],
    "plinth": [SF + "MI_SF_StoneLight", SF + "MI_SF_PaleStone"],
    "wall_white": [SF + "MI_SF_PaleStone", PK + "MI_ParkX_Pave"],
    "counter": [SF + "MI_SF_BlackStone", LX + "M_Lifex_Black"],
    "counter_top": [SF + "MI_SF_PaleStone", LX + "M_Lifex_TableTop"],
    "backwall": [SF + "MI_SF_Panel_restaurant", SF + "MI_SF_Panel_boutique"],
    "glass": [SF + "MI_SF_Glass"],
    "bottle": [SF + "MI_SF_Bottle"],
    "shelf_glow": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb": [LX + "M_Lifex_BulbWarm", SG + "M_SGN_GlowWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber", LX + "M_Lifex_BulbWarm"],
    "sign": [SG + "M_SGN_GlowWarm", SG + "M_SGN_GlowWhite"],
    "sign_cool": [SG + "M_SGN_GlowCool", SG + "M_SGN_GlowWhite"],
    "sign_back": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel", SF + "MI_SF_BlackMetal"],
    "brass": [SF + "MI_SF_BrassGold", LX + "M_Lifex_Bronze"],
    "neon_amber": [OX + "M_SF_NeonAmber", SG + "M_SGN_GlowWarm"],
    "neon_pink": [OX + "M_SF_NeonPink", SG + "M_SGN_GlowWarm"],
    "neon_cyan": [OX + "M_SF_NeonCyan", SG + "M_SGN_GlowCool"],
    "fabric_cream": [SF + "MI_SF_AwningCream", LX + "M_Lifex_UmbCream"],
    "umbrella": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "awning_red": [OX + "M_SF_AwningRed", LX + "M_Lifex_UmbCream"],
    "linen_sage": [LX + "M_Lifex_UmbSage", SF + "MI_SF_Panel_boutique"],
    "linen_navy": [LX + "M_Lifex_UmbNavy", LX + "M_Lifex_Black"],
    "cloth_rust": [LX + "M_Lifex_Rattan", LX + "M_Lifex_TableTop"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_StoneLight"],
    "soil": [LX + "M_Lifex_Soil"],
    "leaf": [LX + "M_Lifex_LeafA", PK + "MI_ParkX_Leaf_shrub_a"],
    "shrub": [PK + "MI_ParkX_Leaf_shrub_a", LX + "M_Lifex_LeafA"],
    "bark": [LX + "MI_Lifex_BarkDark"],
    "lawn": [PK + "MI_ParkX_Grass"],
    "art_teal": [SF + "MI_SF_ArtB", SF + "MI_SF_Panel_boutique"],
    "art_ochre": [SF + "MI_SF_ArtC", SF + "MI_SF_Panel_restaurant"],
}

ROOF_NAMES = [
    ("High Note", "rooftop jazz terrace"),
    ("Moonlight Riff", "rooftop lounge"),
]

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

INSET = 2200.0        # venues stay this far inside the block lines (streets and sidewalks stay clear)
MARGIN = 100.0        # clearance margin round a venue footprint
SLOPE_OK = 400.0      # max ground variation under a ground deck
ROOF_MIN_UP = 1500.0  # a roof must stand this far above its block's street level
ROOF_FLAT = 80.0      # neighbours count as the same roof within this (cm)
ROOF_R = 700.0        # neighbour sampling radius for the flat test
ROOF_NEED = 7         # of the 8 neighbours that must match
ROOF_RING = 400.0     # ring kept clear of rooftop plant (rtopx_) round a roof deck


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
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
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("glow", "lit", "bulb", "water", "jet", "lens", "neon", "screen", "sign", "glass")


class Batch:
    """Queues instances by (part label, mesh, material key); flush() makes one ISM actor per queue."""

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
        self._put(label, CYL, mk,
                  xform(x, y, z, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, z, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, z, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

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
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top)."""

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


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=3):
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


# ------------------------------------------------------------------ small parts (all in a Frame, z from the frame)
def deck(f, w, d, skirt_dn, band=True):
    """A level stone deck: top at frame 0, a skirt down to skirt_dn, a dark band round the rim."""
    f.box("deck", "deck", 0.0, 0.0, -20.0, 0.0, w, d)
    if skirt_dn < -20.0:
        for sx in (-1.0, 1.0):  # four skirt walls down toward the ground
            f.box("deck_skirt", "plinth", sx * (w / 2.0 - 10.0), 0.0, skirt_dn, -20.0, 20.0, d)
            f.box("deck_skirt", "plinth", 0.0, sx * (d / 2.0 - 10.0), skirt_dn, -20.0, w - 40.0, 20.0)
    if band:
        for sx in (-1.0, 1.0):
            f.box("deck_band", "deck_band", sx * (w / 2.0 - 15.0), 0.0, -20.0, 0.5, 30.0, d)
            f.box("deck_band", "deck_band", 0.0, sx * (d / 2.0 - 15.0), -20.0, 0.5, w - 60.0, 30.0)
    bump("decks")


def glass_rail(f, w, d, h=110.0, stair_gap=0.0):
    """A glass balustrade round a w x d rectangle: steel shoes and top rails, glass panels clamped to the
    shoe every ~2.8 m, posts at corners. Shoes and rails sit flush with the deck edge and butt at the
    corners (no protrusion, no overlap); stair_gap leaves a centred opening in the -y run for belvedere stairs."""
    gap = stair_gap or 0.0
    for s in (-1.0, 1.0):
        # shoes: outer face flush with the deck edge, ends butt into the cross shoes at the corners
        f.box("rail_shoe", "steel", s * (w / 2.0 - 5.0), 0.0, 0.0, 10.0, 10.0, d - 20.0)
        if s < 0.0 and gap:
            seg = (w - 20.0 - gap) / 2.0
            for side in (-1.0, 1.0):
                f.box("rail_shoe", "steel", side * (gap / 2.0 + seg / 2.0), s * (d / 2.0 - 5.0), 0.0, 10.0, seg, 10.0)
        else:
            f.box("rail_shoe", "steel", 0.0, s * (d / 2.0 - 5.0), 0.0, 10.0, w - 20.0, 10.0)
        # glass panels and their top rails: ends butt the corner posts, no corner overlap
        f.box("rail_glass", "glass", s * (w / 2.0 - 4.0), 0.0, 10.0, h, 3.0, d - 16.0)
        f.box("rail_top", "steel", s * (w / 2.0 - 4.0), 0.0, h, h + 6.0, 8.0, d - 16.0)
        if s < 0.0 and gap:
            seg = (w - 16.0 - gap) / 2.0
            for side in (-1.0, 1.0):
                cx = side * (gap / 2.0 + seg / 2.0)
                f.box("rail_glass", "glass", cx, s * (d / 2.0 - 4.0), 10.0, h, seg, 3.0)
                f.box("rail_top", "steel", cx, s * (d / 2.0 - 4.0), h, h + 6.0, seg, 8.0)
        else:
            f.box("rail_glass", "glass", 0.0, s * (d / 2.0 - 4.0), 10.0, h, w - 16.0, 3.0)
            f.box("rail_top", "steel", 0.0, s * (d / 2.0 - 4.0), h, h + 6.0, w - 16.0, 8.0)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("rail_post", "steel", px * (w / 2.0 - 4.0), py * (d / 2.0 - 4.0), 0.0, h + 6.0, 8.0, 8.0)
    if gap:  # end posts capping the glass at the stair opening
        for side in (-1.0, 1.0):
            f.box("rail_post", "steel", side * gap / 2.0, -(d / 2.0 - 4.0), 0.0, h + 6.0, 8.0, 8.0)
    # steel clamps gripping each glass panel to its shoe at the panel joints
    for s in (-1.0, 1.0):
        ny = max(1, int(round((d - 16.0) / 280.0)))
        for i in range(1, ny):
            y = -(d / 2.0 - 8.0) + i * (d - 16.0) / ny
            f.box("rail_clamp", "steel", s * (w / 2.0 - 4.0), y, 10.0, 32.0, 9.0, 6.0)
        nx = max(1, int(round((w - 16.0) / 280.0)))
        for i in range(1, nx):
            x = -(w / 2.0 - 8.0) + i * (w - 16.0) / nx
            if s < 0.0 and gap and abs(x) < gap / 2.0 + 10.0:
                continue
            f.box("rail_clamp", "steel", x, s * (d / 2.0 - 4.0), 10.0, 32.0, 6.0, 9.0)
    segs = max(2, int(round(w / 280.0)) + int(round(d / 280.0)))
    bump("glass rails", segs)


def bar_unit(f, z, length, rng, name, kind="club"):
    """A bar counter along local y, customers at +x, with a gantry, pendants, back bar and lit bottles."""
    hl = length / 2.0
    f.box("bar_plinth", "black", -32.0, 0.0, z, z + 8.0, 58.0, length)
    f.box("bar_body", "counter", -35.0, 0.0, z + 8.0, z + 101.0, 63.0, length)
    nf = max(2, int(length / 60.0))
    for i in range(nf):  # brass battens stepping along the bar front, butt-jointed to the body face (-3.5)
        y = -hl + (i + 0.5) * length / nf
        f.box("bar_flute", "brass", -2.0, y, z + 14.0, z + 96.0, 3.0, 5.0)
    f.box("bar_top", "counter_top", -2.0, 0.0, z + 101.0, z + 106.0, 76.0, length + 6.0)
    f.box("bar_glow", "shelf_glow", 34.5, 0.0, z + 98.0, z + 100.0, 2.0, length - 20.0)
    # foot rail hard against the bar front on bracket arms (it floated between bar and stools before)
    f.rod("bar_rail", "brass", 12.0, 0.0, z + 24.0, length - 30.0, 2.5, roll=90.0)
    nb = max(2, int(length / 140.0))
    for i in range(nb):
        y = -hl + 30.0 + i * (length - 60.0) / max(1, nb - 1) if nb > 1 else 0.0
        f.box("bar_rail_arm", "brass", 4.0, y, z + 20.0, z + 28.0, 18.0, 4.0)
    # gantry: two posts and a beam over the counter, three pendants under it
    for sy in (-1.0, 1.0):
        f.box("bar_post", "black", -2.0, sy * (hl - 15.0), z + 106.0, z + 300.0, 10.0, 10.0)
    f.box("bar_beam", "black", -2.0, 0.0, z + 290.0, z + 300.0, 12.0, length - 20.0)
    for i in range(3):
        y = -hl + (i + 0.5) * length / 3.0
        f.cyl("pend_cord", "black", -2.0, y, z + 232.0, z + 290.0, 0.8)
        f.cyl("pend_shade", "brass", -2.0, y, z + 210.0, z + 232.0, 13.0)
        f.ell("pend_bulb", "bulb", -2.0, y, z + 206.0, 5.0, 5.0, 5.0)
    # back bar against an implied wall at local x -185: cabinet, glass, three lit shelves of bottles
    f.box("back_cab", "black", -157.0, 0.0, z, z + 92.0, 56.0, length)
    f.box("back_top", "counter_top", -157.0, 0.0, z + 92.0, z + 96.0, 60.0, length + 4.0)
    f.box("back_glass", "glass", -184.0, 0.0, z + 96.0, z + 236.0, 3.0, length)
    nb = int((length - 30.0) / 11.0)
    for k, sz in enumerate((132.0, 172.0, 212.0)):
        f.box("back_shelf", "glass", -170.0, 0.0, z + sz, z + sz + 2.0, 26.0, length - 20.0)
        f.box("back_strip", "shelf_glow", -182.0, 0.0, z + sz - 1.5, z + sz, 2.0, length - 20.0)
        for i in range(nb):
            if rng.random() < 0.15:
                continue
            y = -hl + 15.0 + i * 11.0
            hb = rng.uniform(24.0, 31.0)
            f.cyl("bottle", "bottle", -170.0 + rng.uniform(-4.0, 4.0), y, z + sz + 2.0, z + sz + 2.0 + hb, 3.6)
            f.cyl("bottle", "bottle", -170.0, y, z + sz + 2.0 + hb, z + sz + 10.0 + hb, 1.3)
            bump("bottles")
    f.box("back_post", "black", -157.0, -(hl - 2.0), z, z + 288.0, 56.0, 4.0)
    f.box("back_post", "black", -157.0, hl - 2.0, z, z + 288.0, 56.0, 4.0)
    f.box("back_sign", "sign_back", -184.0, 0.0, z + 240.0, z + 288.0, 6.0, length - 8.0)
    # stools facing the counter (backs away from it)
    k = max(2, int((length - 40.0) / 70.0))
    for i in range(k):
        y = -hl + 20.0 + (i + 0.5) * (length - 40.0) / k
        stool(f.sub(86.0, y, 180.0), z)
    f.text("sign_" + slug(name), name, -178.0, 0.0, z + 264.0, 48.0, (255, 214, 170), yaw=0.0)
    f.light("bar_light_" + slug(name), 0.0, 0.0, z + 260.0, 1200.0, 1400.0)
    bump("bars")


def cafe_kiosk(f, z, w, rng, name):
    """A cafe counter kiosk: three-sided counter, back shelf, striped awning, menu board and the name sign."""
    f.box("kiosk_plinth", "black", 0.0, 0.0, z, z + 8.0, w, 300.0)
    f.box("kiosk_body", "counter", 0.0, 0.0, z + 8.0, z + 101.0, w - 6.0, 294.0)
    f.box("kiosk_top", "counter_top", 0.0, 0.0, z + 101.0, z + 106.0, w, 300.0)
    f.box("kiosk_back", "backwall", -20.0, -120.0, z + 106.0, z + 220.0, 8.0, 60.0)  # stands on the counter
    f.box("kiosk_ledge", "backwall", -8.0, -120.0, z + 168.0, z + 172.0, 28.0, 60.0)
    for i in range(4):
        f.cyl("bottle", "bottle", -8.0, -140.0 + i * 14.0, z + 172.0, z + 198.0, 3.6)
        bump("bottles")
    for sx in (-1.0, 1.0):  # awning posts and sloped striped canopy over the front
        f.cyl("awn_post", "black", w / 2.0 + 60.0, sx * 150.0, z, z + 290.0, 4.0)
    f.box("awn_canopy", "awning_red", w / 2.0 + 30.0, 0.0, z + 292.0, z + 298.0, 200.0, 330.0, pitch=-12.0)
    f.box("awn_valance", "awning_red", w / 2.0 + 128.0, 0.0, z + 252.0, z + 270.0, 3.0, 330.0)
    f.box("menu_board", "sign_back", w / 2.0 - 4.0, -100.0, z + 130.0, z + 200.0, 3.0, 70.0)
    # freestanding sign frame in front of the kiosk: posts on the deck, panel over the awning front edge
    for sy in (-1.0, 1.0):
        f.box("sign_post", "black", w / 2.0 + 124.0, sy * 210.0, z, z + 344.0, 8.0, 8.0)
        f.box("sign_base", "black", w / 2.0 + 124.0, sy * 210.0, z, z + 3.0, 22.0, 22.0)
    f.box("kiosk_sign", "sign_back", w / 2.0 + 124.0, 0.0, z + 268.0, z + 344.0, 6.0, 460.0)
    f.text("sign_" + slug(name), name, w / 2.0 + 130.0, 0.0, z + 306.0, 44.0, (255, 214, 170), yaw=0.0)
    f.light("kiosk_light_" + slug(name), w / 2.0 + 30.0, 0.0, z + 270.0, 900.0, 1100.0)
    bump("kiosks")


def stool(sf, z):
    """A backless bar stool facing local +x."""
    sf.cyl("stool_base", "black", 0.0, 0.0, z, z + 2.0, 21.0)
    sf.cyl("stool_stem", "steel", 0.0, 0.0, z + 2.0, z + 70.0, 2.5)
    sf.cyl("stool_ring", "steel", 0.0, 0.0, z + 24.0, z + 26.0, 16.0)
    sf.cyl("stool_seat", "cloth_rust", 0.0, 0.0, z + 70.0, z + 77.0, 19.0)
    bump("stools")


def chair(cf, z, seat="cloth_rust"):
    """A dining chair facing local +x."""
    for dx, dy in ((-18.0, -18.0), (-18.0, 18.0), (18.0, -18.0), (18.0, 18.0)):
        cf.box("chair_leg", "black", dx, dy, z, z + 44.0, 3.0, 3.0)
    cf.box("chair_seat", seat, 0.0, 0.0, z + 44.0, z + 50.0, 44.0, 44.0)
    cf.box("chair_back", seat, -20.5, 0.0, z + 50.0, z + 68.0, 3.0, 42.0)
    cf.box("chair_back", seat, -20.5, 0.0, z + 72.0, z + 94.0, 3.0, 42.0)
    bump("chairs")


def sofa(sf, z, length, cloth, depth=92.0):
    """A sofa facing local +x: seat, cushion gaps, back and arms on slim metal legs."""
    hl, hd = length / 2.0, depth / 2.0
    for dx, dy in ((-hd + 6.0, -hl + 6.0), (-hd + 6.0, hl - 6.0), (hd - 6.0, -hl + 6.0), (hd - 6.0, hl - 6.0)):
        sf.box("sofa_leg", "steel", dx, dy, z, z + 9.0, 4.0, 4.0)
    sf.box("sofa_base", cloth, 0.0, 0.0, z + 9.0, z + 32.0, depth, length)
    n = max(1, int(round((length - 36.0) / 80.0)))
    cw = (length - 36.0) / n
    for i in range(n):
        y = -hl + 18.0 + (i + 0.5) * cw
        sf.box("sofa_cush", cloth, 0.0, y, z + 32.0, z + 46.0, depth - 20.0, cw - 1.0)
        sf.box("sofa_cush", cloth, -hd + 9.0, y, z + 46.0, z + 76.0, 15.0, cw - 1.0)
    sf.box("sofa_back", cloth, -hd + 1.0, 0.0, z + 32.0, z + 80.0, 9.0, length - 36.0)
    for sgn in (-1.0, 1.0):
        sf.box("sofa_arm", cloth, 0.0, sgn * (hl - 9.0), z + 32.0, z + 62.0, depth, 18.0)
    bump("sofas")


def seating_group(f, lx, ly, z, yaw, cloth, accent, rng):
    """A sofa, two armchairs round a low table on a rug, with a side table and a floor lamp."""
    gf = f.sub(lx, ly, yaw, z)
    gf.box("rug", "linen_navy", 0.0, 0.0, 0.3, 1.3, 340.0, 300.0)
    sofa(gf.sub(120.0, 0.0, 180.0), 0.0, 220.0, cloth)
    for sgn in (-1.0, 1.0):
        arm = gf.sub(-115.0, sgn * 60.0, 0.0)
        for dx, dy in ((-37.0, -38.0), (-37.0, 38.0), (37.0, -38.0), (37.0, 38.0)):
            arm.box("arm_leg", "steel", dx, dy, 0.0, 9.0, 4.0, 4.0)
        arm.box("arm_base", accent, 0.0, 0.0, 9.0, 34.0, 86.0, 88.0)
        arm.box("arm_cush", accent, 2.0, 0.0, 34.0, 46.0, 74.0, 72.0)
        arm.box("arm_back", accent, -39.0, 0.0, 34.0, 80.0, 8.0, 88.0)
        for s2 in (-1.0, 1.0):
            arm.box("arm_side", accent, 0.0, s2 * 40.0, 34.0, 62.0, 86.0, 8.0)
    gf.box("low_top", "table_top", -30.0, 0.0, 36.0, 40.0, 120.0, 62.0)
    gf.box("low_base", "black", -30.0, 0.0, 0.0, 36.0, 90.0, 40.0)
    gf.cyl("side_top", "table_top", 120.0, 140.0, 48.0, 52.0, 22.0)
    gf.cyl("side_stem", "black", 120.0, 140.0, 0.0, 48.0, 3.0)
    gf.cyl("lamp_base", "black", 120.0, -142.0, 0.0, 2.0, 16.0)
    gf.cyl("lamp_pole", "black", 120.0, -142.0, 2.0, 135.0, 1.4)
    gf.cyl("lamp_shade", "fabric_cream", 120.0, -142.0, 131.0, 165.0, 22.0)
    gf.ell("lamp_glow", "bulb", 120.0, -142.0, 129.0, 20.0, 20.0, 3.0)
    bump("seating groups")


def bistro_set(f, lx, ly, z, yaw, rng, umbrella=True):
    """A round cafe table with two chairs facing it, and a market umbrella over it."""
    bf = f.sub(lx, ly, yaw, z)
    bf.cyl("cafe_top", "table_top", 0.0, 0.0, 72.0, 76.0, 40.0)
    bf.cyl("cafe_stem", "black", 0.0, 0.0, 0.0, 72.0, 3.0)
    bf.cyl("cafe_foot", "black", 0.0, 0.0, 0.0, 3.0, 24.0)
    for k in range(2):
        a = k * 180.0 + rng.uniform(-8.0, 8.0)
        cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
        chf = bf.sub(cx, cy, a + 180.0)
        chair(chf, 0.0)
    if umbrella:
        bf.cyl("umb_pole", "black", 0.0, 0.0, 76.0, 256.0, 2.5)
        for k in range(4):
            a = k * 90.0 + 45.0
            cx, cy = rel(0.0, 0.0, a, 74.0, 0.0)
            bf.boxc("umb_panel", "umbrella", cx, cy, 238.0, 160.0, 220.0, 2.0, yaw=a, pitch=-14.0)
        bf.cyl("umb_finial", "black", 0.0, 0.0, 250.0, 266.0, 4.0)
    bump("bistro sets")


def pergola(f, lx, ly, z, yaw, w, d, h=300.0):
    """Four black posts, two beams and a slatted top; string lights hang under it."""
    pf = f.sub(lx, ly, yaw, z)
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            pf.box("perg_post", "black", px * (w / 2.0 - 8.0), py * (d / 2.0 - 8.0), 0.0, h, 12.0, 12.0)
            pf.box("perg_base", "black", px * (w / 2.0 - 8.0), py * (d / 2.0 - 8.0), 0.0, 3.0, 26.0, 26.0)
    for py in (-1.0, 1.0):
        pf.box("perg_beam", "black", 0.0, py * (d / 2.0 - 8.0), h, h + 14.0, w, 10.0)
    for px in (-1.0, 1.0):  # side beams butt between the front/back beams; the string ends tie to these
        pf.box("perg_beam", "black", px * (w / 2.0 - 8.0), 0.0, h, h + 14.0, 10.0, d - 26.0)
    n = max(2, int(w / 45.0))
    for i in range(n):
        x = -w / 2.0 + (i + 0.5) * w / n
        pf.box("perg_slat", "black", x, 0.0, h + 14.0, h + 19.0, 8.0, d)
    string_lights(pf, -w / 2.0 + 8.0, w / 2.0 - 8.0, 0.0, h - 12.0, 3)
    for px in (-1.0, 1.0):
        for yy in (-90.0, 0.0, 90.0):
            pf.cyl("perg_hanger", "black", px * (w / 2.0 - 8.0), yy, h - 12.0, h, 1.2)
    bump("pergolas")


def shade_sail(f, lx, ly, z, yaw, w, d):
    """Four poles of two heights and two sloped fabric sails between them."""
    sf2 = f.sub(lx, ly, yaw, z)
    hs = [330.0, 270.0, 330.0, 270.0]
    pts = [(-w / 2.0, -d / 2.0), (w / 2.0, -d / 2.0), (w / 2.0, d / 2.0), (-w / 2.0, d / 2.0)]
    for (px, py), h in zip(pts, hs):
        sf2.cyl("sail_pole", "steel", px, py, 0.0, h, 5.0)
        sf2.cyl("sail_base", "steel", px, py, 0.0, 3.0, 11.0)
    sf2.boxc("sail_a", "fabric_cream", 0.0, -d / 4.0, 305.0, w - 20.0, d / 2.0 - 10.0, 2.0, pitch=-8.0)
    sf2.boxc("sail_b", "fabric_cream", 0.0, d / 4.0, 295.0, w - 20.0, d / 2.0 - 10.0, 2.0, pitch=-8.0)
    bump("shade sails")


def string_lights(pf, x0, x1, y, z, rows=1):
    """Catenary bulb strings: small warm bulbs every 60 cm along a sagging wire between two points."""
    import math as _m

    for r in range(rows):
        yy = y - (r - (rows - 1) / 2.0) * 90.0
        n = max(4, int((x1 - x0) / 60.0))
        for i in range(n + 1):
            t = i / n
            sag = 42.0 * 4.0 * t * (1.0 - t)
            pf.boxc("fest_socket", "black", x0 + t * (x1 - x0), yy, z - sag - 3.0, 3.0, 3.0, 6.0)
            pf.ell("fest_bulb", "bulb", x0 + t * (x1 - x0), yy, z - sag - 9.0, 4.0, 4.0, 5.0)
            bump("string bulbs")
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            xa = x0 + t0 * (x1 - x0)
            xb = x0 + t1 * (x1 - x0)
            za = z - 42.0 * 4.0 * t0 * (1.0 - t0)
            zb = z - 42.0 * 4.0 * t1 * (1.0 - t1)
            ln = _m.hypot(xb - xa, zb - za)
            pf.boxc("fest_wire", "black", (xa + xb) / 2.0, yy, (za + zb) / 2.0, ln + 4.0, 1.2, 1.2,
                    pitch=_m.degrees(_m.atan2(zb - za, xb - xa)))


def planter_bed(f, lx, ly, z, yaw, length, width, rng):
    """A low stone planter with clipped shrubs and a flower edge."""
    pf = f.sub(lx, ly, yaw, z)
    # four stone walls round a soil bed whose top sits 5 cm below the rim (butt-jointed at the corners)
    pf.box("bed_wall", "planter", 0.0, width / 2.0 - 6.0, 0.0, 45.0, length, 12.0)
    pf.box("bed_wall", "planter", 0.0, -(width / 2.0 - 6.0), 0.0, 45.0, length, 12.0)
    pf.box("bed_wall", "planter", length / 2.0 - 6.0, 0.0, 0.0, 45.0, 12.0, width - 24.0)
    pf.box("bed_wall", "planter", -(length / 2.0 - 6.0), 0.0, 0.0, 45.0, 12.0, width - 24.0)
    pf.box("bed_soil", "soil", 0.0, 0.0, 34.0, 40.0, length - 24.0, width - 24.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = -length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        pf.ell("bed_shrub", "shrub", x, rng.uniform(-8.0, 8.0), 72.0, 38.0, width * 0.36, 34.0)
        pf.ell("bed_shrub2", "leaf", x + 22.0, rng.uniform(-6.0, 6.0), 62.0, 26.0, width * 0.28, 24.0)
        if i % 2 == 0:
            pf.ell("bed_bloom", "linen_sage", x + 18.0, -width * 0.32, 44.0, 14.0, 12.0, 8.0)
    bump("planter beds")


def court_tree(f, lx, ly, z, rng, h=420.0):
    """A small courtyard tree in a round stone planter: trunk, limbs, layered leaf clumps."""
    tf = f.sub(lx, ly, 0.0, z)
    tf.cyl("tree_pot", "planter", 0.0, 0.0, 0.0, 62.0, 55.0)
    tf.cyl("tree_soil", "soil", 0.0, 0.0, 58.0, 61.0, 50.0)
    tf.cyl("tree_trunk", "bark", 0.0, 0.0, 60.0, 60.0 + h * 0.45, 12.0)
    for k in range(3):
        a = k * 120.0 + rng.uniform(-20.0, 20.0)
        dx, dy = rel(0.0, 0.0, a, h * 0.10, 0.0)
        tf.rod("tree_limb", "bark", dx, dy, 60.0 + h * 0.48, h * 0.3, 6.0, yaw=a, pitch=-50.0)
    for i in range(11):
        a = rng.uniform(0.0, 360.0)
        rr = rng.uniform(20.0, 110.0)
        dx, dy = rel(0.0, 0.0, a, rr, 0.0)
        s = rng.uniform(38.0, 72.0)
        tf.ell("tree_crown", "leaf" if i % 2 == 0 else "shrub", dx, dy,
               60.0 + h * rng.uniform(0.55, 0.95), s, s * 0.9, s * 0.7, yaw=a)
    bump("court trees")


def fire_pit(f, lx, ly, z, rng):
    """A round stone fire bowl with embers and logs, stools round it facing the fire."""
    ff = f.sub(lx, ly, 0.0, z)
    ff.cyl("fire_wall", "plinth", 0.0, 0.0, 0.0, 45.0, 95.0)
    ff.cyl("fire_coal", "bulb", 0.0, 0.0, 40.0, 48.0, 70.0)
    for k in range(3):
        ff.rod("fire_log", "bark", 0.0, 0.0, 50.0, 90.0, 6.0, yaw=k * 60.0 + 15.0, pitch=90.0)
    for k in range(5):
        a = k * 72.0 + rng.uniform(-6.0, 6.0)
        cx, cy = rel(0.0, 0.0, a, 150.0, 0.0)
        stool(ff.sub(cx, cy, a + 180.0), 0.0)
    ff.light("fire_light", 0.0, 0.0, 120.0, 700.0, 900.0, (255, 170, 110))
    bump("fire pits")


def blade_sign(f, lx, ly, z, name, rng, neon="neon_amber"):
    """A music-row marquee blade: two posts, a dark panel with neon edge strips, the name on both faces."""
    bf = f.sub(lx, ly, 0.0)
    for sy in (-1.0, 1.0):  # posts at the panel ends, on base plates, carrying the panel
        bf.box("blade_post", "black", 0.0, sy * 180.0, z, z + 500.0, 8.0, 8.0)
        bf.box("blade_base", "black", 0.0, sy * 180.0, z, z + 3.0, 24.0, 24.0)
    bf.box("blade_panel", "sign_back", 0.0, 0.0, z + 300.0, z + 500.0, 14.0, 400.0)
    for sy in (188.0, -188.0):
        bf.box("blade_neon", neon, 0.0, sy, z + 310.0, z + 490.0, 16.0, 5.0)
    bf.box("blade_cap", "sign", 0.0, 0.0, z + 500.0, z + 512.0, 18.0, 404.0)
    bf.text("sign_" + slug(name) + "_a", name, 9.0, 0.0, z + 400.0, 44.0, (255, 214, 170), yaw=0.0)
    bf.text("sign_" + slug(name) + "_b", name, -9.0, 0.0, z + 400.0, 44.0, (255, 214, 170), yaw=180.0)
    bump("blade signs")


def lawn_stage(f, lx, ly, z, yaw, w, rng, name):
    """A low outdoor stage: platform, back wall with glow strips, side curtains, footlights, speakers, mic."""
    st = f.sub(lx, ly, yaw, z)
    st.box("stage_floor", "counter_top", 0.0, 0.0, 0.0, 90.0, 900.0, 700.0)
    st.box("stage_skirt", "black", 0.0, 0.0, -14.0, 0.0, 896.0, 696.0)
    st.box("stage_back", "wall_white", -430.0, 0.0, 90.0, 700.0, 40.0, 700.0)
    for sy in (-200.0, 0.0, 200.0):
        st.box("stage_glow", "sign_cool", -408.0, sy, 150.0, 640.0, 3.0, 120.0)
    for sx in (-1.0, 1.0):  # side curtains in deep navy cloth
        st.box("stage_curtain", "linen_navy", -380.0, sx * 320.0, 90.0, 640.0, 60.0, 60.0)
    st.box("stage_pelmet", "sign_back", -380.0, 0.0, 640.0, 700.0, 60.0, 700.0)
    st.box("stage_neon", "neon_pink", -348.0, 0.0, 646.0, 656.0, 4.0, 680.0)
    for i in range(5):  # footlights along the front lip
        u = -280.0 + i * 140.0
        st.box("stage_foot", "black", 430.0, u, 90.0, 104.0, 30.0, 24.0)
        st.ell("stage_foot_glow", "bulb_amber", 430.0, u, 108.0, 9.0, 9.0, 6.0)
    for sx in (-1.0, 1.0):  # speaker stacks flanking the stage
        sp = st.sub(560.0, sx * 480.0, 0.0)
        for k in range(3):
            sp.box("stage_speaker", "black", 0.0, 0.0, k * 100.0, k * 100.0 + 100.0, 90.0, 90.0)
            sp.box("stage_cone", "sign_back", 46.0, 0.0, k * 100.0 + 25.0, k * 100.0 + 75.0, 3.0, 60.0)
    st.cyl("mic_stand", "steel", 60.0, 0.0, 90.0, 230.0, 2.0)  # mic stand centre stage
    st.rod("mic_boom", "steel", 90.0, 0.0, 222.0, 60.0, 1.5, pitch=90.0)
    st.ell("mic_head", "black", 118.0, 0.0, 222.0, 6.0, 6.0, 8.0)
    stool(st.sub(-120.0, -180.0, 90.0), 90.0)  # a stool for the sit-in player, facing the crowd
    bump("stages")


def rug_row(f, lx, ly, z, yaw, rng, rugs=3):
    """Lawn crowd seating: rugs with cushions in a row, facing local -x (the stage)."""
    rf = f.sub(lx, ly, yaw, z)
    for i in range(rugs):
        y = (i - (rugs - 1) / 2.0) * 320.0
        rf.box("lawn_rug", "fabric_cream", 0.0, y, 0.3, 1.3, 220.0, 260.0)
        rf.ell("lawn_cush", "linen_sage", -30.0, y, 12.0, 55.0, 60.0, 14.0)
        rf.ell("lawn_cush", "linen_navy", 45.0, y, 10.0, 45.0, 55.0, 12.0)
    bump("rug rows")


def crate_stack(f, lx, ly, z, rng):
    """Record crates: stacked timber-look boxes with dark sleeves standing on top."""
    cf = f.sub(lx, ly, 0.0, z)
    for k in range(3):
        cf.box("crate", "table_top", 0.0, 0.0, k * 38.0, k * 38.0 + 38.0, 120.0, 80.0)
    for i in range(6):
        u = -50.0 + i * 20.0
        cf.box("crate_sleeve", "sign_back", 0.0, u, 114.0, 148.0, 100.0, 3.0)
    cf.box("crate_sleeve", "art_teal", 0.0, 45.0, 114.0, 148.0, 100.0, 3.0)
    cf.box("crate_sleeve", "art_ochre", 0.0, -45.0, 114.0, 148.0, 100.0, 3.0)
    bump("crate stacks")


def long_table(f, lx, ly, z, yaw, seats=4):
    """A long harvest table with stools down both sides, every stool facing the table."""
    tf = f.sub(lx, ly, yaw, z)
    tf.box("feast_top", "table_top", 0.0, 0.0, 71.0, 76.0, 260.0, 100.0)
    for sx in (-1.0, 1.0):
        tf.box("feast_leg", "black", sx * 110.0, 0.0, 0.0, 71.0, 8.0, 84.0)
    per = max(1, seats // 2)
    for sgn in (-1.0, 1.0):
        for i in range(per):
            x = -75.0 + i * (150.0 / per) if per > 1 else 0.0
            stool(tf.sub(x, sgn * 86.0, -90.0 if sgn > 0 else 90.0), 0.0)
    bump("feast tables")


# ------------------------------------------------------------------ venue builders (f is a Frame at deck top 0)
def build_bar_patio(b, f, w, d, rng, name):
    bar_unit(f.sub(-w / 2.0 + 260.0, 0.0, 0.0), 0.0, 560.0, rng, name)
    seating_group(f, w / 2.0 - 330.0, -d / 2.0 + 300.0, 0.0, 90.0, "linen_sage", "linen_navy", rng)
    pergola(f, w / 2.0 - 330.0, -d / 2.0 + 300.0, 0.0, 0.0, 460.0, 420.0)
    seating_group(f, w / 2.0 - 330.0, d / 2.0 - 300.0, 0.0, 90.0, "linen_navy", "linen_sage", rng)
    shade_sail(f, w / 2.0 - 330.0, d / 2.0 - 300.0, 0.0, 0.0, 460.0, 420.0)
    planter_bed(f, -w / 2.0 + 250.0, -d / 2.0 + 120.0, 0.0, 0.0, 240.0, 90.0, rng)
    planter_bed(f, -w / 2.0 + 250.0, d / 2.0 - 120.0, 0.0, 0.0, 240.0, 90.0, rng)
    blade_sign(f, -w / 2.0 + 130.0, d / 2.0 - 450.0, 0.0, name, rng)
    court_tree(f, 100.0, -d / 2.0 + 130.0, 0.0, rng)
    f.light("venue_light_" + slug(name), 0.0, 0.0, 320.0, 1000.0, 1500.0)


def build_bar_fire(b, f, w, d, rng, name):
    bar_unit(f.sub(-w / 2.0 + 260.0, 0.0, 0.0), 0.0, 480.0, rng, name, kind="club")
    bistro_set(f, 60.0, -d / 2.0 + 260.0, 0.0, 20.0, rng, True)
    bistro_set(f, 60.0, 0.0, 0.0, -15.0, rng, True)
    bistro_set(f, 60.0, d / 2.0 - 260.0, 0.0, 35.0, rng, True)
    shade_sail(f, 60.0, 0.0, 0.0, 0.0, 520.0, 560.0)
    fire_pit(f, w / 2.0 - 300.0, 0.0, 0.0, rng)
    blade_sign(f, -w / 2.0 + 130.0, -d / 2.0 + 200.0, 0.0, name, rng, neon="neon_pink")
    planter_bed(f, -w / 2.0 + 180.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    planter_bed(f, w / 2.0 - 180.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    f.light("venue_light_" + slug(name), 320.0, -320.0, 300.0, 1000.0, 1500.0)


def build_jazz_patio(b, f, w, d, rng, name):
    cafe_kiosk(f.sub(-w / 2.0 + 220.0, 0.0, 0.0), 0.0, 220.0, rng, name)
    bistro_set(f, 60.0, -d / 2.0 + 220.0, 0.0, 20.0, rng, True)
    bistro_set(f, 60.0, 220.0, 0.0, -15.0, rng, True)
    bistro_set(f, w / 2.0 - 260.0, -140.0, 0.0, 75.0, rng, False)
    bistro_set(f, w / 2.0 - 260.0, 140.0, 0.0, -60.0, rng, False)
    blade_sign(f, -w / 2.0 + 130.0, d / 2.0 - 250.0, 0.0, name, rng, neon="neon_cyan")
    planter_bed(f, -w / 2.0 + 180.0, -d / 2.0 + 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    court_tree(f, w / 2.0 - 120.0, d / 2.0 - 130.0, 0.0, rng)
    f.light("venue_light_" + slug(name), 60.0, 0.0, 300.0, 900.0, 1300.0)


def build_record_patio(b, f, w, d, rng, name):
    cafe_kiosk(f.sub(-w / 2.0 + 220.0, 0.0, 0.0), 0.0, 200.0, rng, name)
    crate_stack(f, 40.0, -d / 2.0 + 220.0, 0.0, rng)
    crate_stack(f, 40.0, -d / 2.0 + 360.0, 0.0, rng)
    bistro_set(f, 60.0, 60.0, 0.0, 10.0, rng, True)
    bistro_set(f, 420.0, -100.0, 0.0, 80.0, rng, False)
    bistro_set(f, 420.0, 180.0, 0.0, -70.0, rng, False)
    shade_sail(f, 160.0, 40.0, 0.0, 0.0, 480.0, 520.0)
    blade_sign(f, -w / 2.0 + 130.0, d / 2.0 - 250.0, 0.0, name, rng)
    planter_bed(f, -w / 2.0 + 180.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 90.0, rng)
    court_tree(f, w / 2.0 - 120.0, -d / 2.0 + 130.0, 0.0, rng)
    f.light("venue_light_" + slug(name), 100.0, 0.0, 270.0, 900.0, 1300.0)


def build_stage_lawn(b, f, w, d, rng, name):
    # lawn beds with stone kerbs at the deck corners, clear of the stage, speakers, rugs and table
    for bx, by, bl, bd in ((-920.0, 600.0, 150.0, 250.0), (-920.0, -600.0, 150.0, 250.0),
                           (640.0, 645.0, 230.0, 150.0), (640.0, -645.0, 230.0, 150.0)):
        f.box("lawn_kerb", "plinth", bx, by, 0.0, 6.0, bl, bd)
        f.box("lawn_bed", "lawn", bx, by, 6.5, 10.5, bl - 40.0, bd - 40.0)
    lawn_stage(f, -w / 2.0 + 700.0, 0.0, 0.0, 0.0, 900.0, rng, name)
    rug_row(f, 480.0, 0.0, 0.0, 0.0, rng, 4)
    long_table(f, 800.0, 0.0, 0.0, 0.0, 4)
    for ex in (-800.0, 800.0):  # festoon poles clear of beds, blade and table (they stood inside the corner beds)
        for ey in (-520.0, 520.0):
            f.box("fest_post", "black", ex, ey, 0.0, 350.0, 8.0, 8.0)
            f.box("fest_base", "black", ex, ey, 0.0, 3.0, 22.0, 22.0)
    string_lights(f.sub(0.0, 0.0, 0.0, 350.0), -800.0, 800.0, -520.0, 0.0, 1)
    string_lights(f.sub(0.0, 0.0, 0.0, 350.0), -800.0, 800.0, 520.0, 0.0, 1)
    blade_sign(f, 830.0, -380.0, 0.0, name, rng, neon="neon_pink")
    f.light("stage_light_" + slug(name), -w / 2.0 + 700.0, 0.0, 750.0, 1500.0, 1800.0, (170, 210, 255))
    f.light("venue_light_" + slug(name), 680.0, 0.0, 320.0, 900.0, 1400.0)


def build_plaza_lounge(b, f, w, d, rng, name):
    seating_group(f, -80.0, -d / 2.0 + 300.0, 0.0, 0.0, "linen_sage", "cloth_rust", rng)
    seating_group(f, -80.0, d / 2.0 - 300.0, 0.0, 0.0, "cloth_rust", "linen_sage", rng)
    pergola(f, -80.0, -d / 2.0 + 300.0, 0.0, 0.0, 460.0, 420.0)
    shade_sail(f, -80.0, d / 2.0 - 300.0, 0.0, 0.0, 460.0, 420.0)
    fire_pit(f, w / 2.0 - 320.0, 0.0, 0.0, rng)
    crate_stack(f, w / 2.0 - 320.0, -d / 2.0 + 170.0, 0.0, rng)
    planter_bed(f, -w / 2.0 + 280.0, 0.0, 0.0, 0.0, 300.0, 90.0, rng)
    for sy in (-1.0, 1.0):  # the name sign: a panel on two end posts behind it, facing the deck (+x)
        f.box("sign_post", "black", -w / 2.0 + 118.0, sy * 220.0, 0.0, 384.0, 8.0, 8.0)
        f.box("sign_base", "black", -w / 2.0 + 118.0, sy * 220.0, 0.0, 3.0, 22.0, 22.0)
    f.box("plaza_sign", "sign_back", -w / 2.0 + 124.0, 0.0, 296.0, 384.0, 6.0, 500.0)
    f.text("sign_" + slug(name), name, -w / 2.0 + 130.0, 0.0, 340.0, 52.0, (255, 214, 170), yaw=0.0)
    f.light("venue_light_" + slug(name), -80.0, 0.0, 320.0, 1000.0, 1500.0)


def build_roof_jazz(b, f, w, d, rng, name):
    glass_rail(f, w, d)
    bar_unit(f.sub(-w / 2.0 + 260.0, 0.0, 0.0), 0.0, 480.0, rng, name)
    seating_group(f, w / 2.0 - 330.0, -d / 2.0 + 290.0, 0.0, 90.0, "linen_navy", "linen_sage", rng)
    shade_sail(f, w / 2.0 - 330.0, -d / 2.0 + 290.0, 0.0, 0.0, 440.0, 400.0)
    st = f.sub(60.0, d / 2.0 - 230.0, 0.0)  # a corner set: low riser, mic stand and stools
    st.box("roof_riser", "counter_top", 0.0, 0.0, 0.0, 40.0, 360.0, 300.0)
    st.cyl("mic_stand", "steel", 40.0, 0.0, 40.0, 180.0, 2.0)
    st.ell("mic_head", "black", 40.0, 0.0, 182.0, 6.0, 6.0, 8.0)
    stool(st.sub(-80.0, -60.0, 90.0), 40.0)
    stool(st.sub(-80.0, 60.0, 270.0), 40.0)
    planter_bed(f, -w / 2.0 + 200.0, -d / 2.0 + 110.0, 0.0, 0.0, 260.0, 80.0, rng)
    planter_bed(f, -w / 2.0 + 200.0, d / 2.0 - 110.0, 0.0, 0.0, 260.0, 80.0, rng)
    blade_sign(f, -w / 2.0 + 140.0, 0.0, 0.0, name, rng, neon="neon_cyan")
    for ex in (-520.0, 520.0):  # poles holding the festoon wire ends
        for ey in (-45.0, 45.0):
            f.box("fest_post", "black", ex, ey, 0.0, 350.0, 8.0, 8.0)
            f.box("fest_base", "black", ex, ey, 0.0, 3.0, 22.0, 22.0)
    string_lights(f.sub(0.0, 0.0, 0.0, 350.0), -520.0, 520.0, 0.0, 0.0, 2)
    f.light("venue_light_" + slug(name), 0.0, 0.0, 320.0, 1100.0, 1600.0)


def build_roof_lounge(b, f, w, d, rng, name):
    glass_rail(f, w, d)
    seating_group(f, -120.0, 0.0, 0.0, 0.0, "linen_sage", "linen_navy", rng)
    pergola(f, -120.0, 0.0, 0.0, 0.0, 440.0, 420.0)
    fire_pit(f, w / 2.0 - 300.0, 0.0, 0.0, rng)
    crate_stack(f, w / 2.0 - 300.0, -d / 2.0 + 170.0, 0.0, rng)
    planter_bed(f, -w / 2.0 + 180.0, -d / 2.0 + 100.0, 0.0, 0.0, 240.0, 80.0, rng)
    planter_bed(f, -w / 2.0 + 180.0, d / 2.0 - 100.0, 0.0, 0.0, 240.0, 80.0, rng)
    for sy in (-1.0, 1.0):  # the name sign: a panel on two end posts behind it, facing the deck (+x)
        f.box("sign_post", "black", -w / 2.0 + 118.0, sy * 220.0, 0.0, 344.0, 8.0, 8.0)
        f.box("sign_base", "black", -w / 2.0 + 118.0, sy * 220.0, 0.0, 3.0, 22.0, 22.0)
    f.box("roof_sign", "sign_back", -w / 2.0 + 124.0, 0.0, 256.0, 344.0, 6.0, 500.0)
    f.text("sign_" + slug(name), name, -w / 2.0 + 130.0, 0.0, 300.0, 52.0, (255, 214, 170), yaw=0.0)
    f.light("venue_light_" + slug(name), -120.0, 0.0, 320.0, 1000.0, 1500.0)


def slug(name):
    return "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_")


# ------------------------------------------------------------------ site finding
def music_blocks():
    return DP.theme_blocks("music")


def find_ground_spot(clear, block, w, d, yaw, what, top_extra=600.0):
    x0, x1, y0, y1 = OP.block(block)
    cx0, cx1 = x0 + INSET + w / 2.0, x1 - INSET - w / 2.0
    cy0, cy1 = y0 + INSET + d / 2.0, y1 - INSET - d / 2.0
    if cx0 > cx1 or cy0 > cy1:
        return None
    nx, ny = max(1, int((cx1 - cx0) / 1200.0) + 1), max(1, int((cy1 - cy0) / 1200.0) + 1)
    for i in range(nx):
        for j in range(ny):
            cx = cx0 + (i + 0.5) * (cx1 - cx0) / nx
            cy = cy0 + (j + 0.5) * (cy1 - cy0) / ny
            gs = sample_ground(clear, cx, cy, w + 2 * MARGIN, d + 2 * MARGIN, yaw, 3)
            if gs is None:
                continue
            mn, mx = gs
            if mx - mn > SLOPE_OK:
                continue
            base = mx + 20.0
            bx0, bx1, by0, by1 = rect_bounds(cx, cy, w + 2 * MARGIN, d + 2 * MARGIN, yaw)
            if not clear.is_clear(bx0, bx1, by0, by1, mn - 150.0, base + top_extra, margin=0.0, what=what):
                continue
            clear.claim(bx0, bx1, by0, by1, mn - 150.0, base + top_extra)
            return {"cx": cx, "cy": cy, "mn": mn, "base": base, "w": w, "d": d, "yaw": yaw}
    return None


def find_roof_spot(clear, block, w, d, yaw, what):
    """A flat free roof: lattice trace, 15 m+ above the block's street level, flat 12 m+ across, clear above."""
    x0, x1, y0, y1 = OP.block(block)
    pts = []
    nx = max(2, int((x1 - x0 - 2 * INSET) / 1200.0) + 1)
    ny = max(2, int((y1 - y0 - 2 * INSET) / 1200.0) + 1)
    for i in range(nx):
        for j in range(ny):
            x = x0 + INSET + i * (x1 - x0 - 2 * INSET) / max(1, nx - 1)
            y = y0 + INSET + j * (y1 - y0 - 2 * INSET) / max(1, ny - 1)
            z = clear.ground(x, y)
            if z is not None:
                pts.append((x, y, z))
    if not pts:
        return None
    street = min(z for _, _, z in pts)
    for x, y, z in pts:
        if z - street < ROOF_MIN_UP:
            continue
        ok = 0
        for k in range(8):
            a = k * 45.0
            nx2, ny2 = x + math.cos(math.radians(a)) * ROOF_R, y + math.sin(math.radians(a)) * ROOF_R
            z2 = clear.ground(nx2, ny2)
            if z2 is not None and abs(z2 - z) <= ROOF_FLAT:
                ok += 1
        if ok < ROOF_NEED:
            continue
        bx0, bx1, by0, by1 = rect_bounds(x, y, w + 200.0, d + 200.0, yaw)
        if not clear.is_clear(bx0, bx1, by0, by1, z, z + 600.0, margin=0.0, what=what):
            continue
        # keep 4 m from rooftop plant: a wider ring check that only rooftop plant can fail
        rx0, rx1, ry0, ry1 = rect_bounds(x, y, w + 2 * ROOF_RING, d + 2 * ROOF_RING, yaw)
        why = clear.blocked_by(rx0, rx1, ry0, ry1, z, z + 600.0, margin=0.0)
        if why is not None and why.startswith("rtopx_"):
            log(f"skip {what}: rooftop plant {why} inside the 4 m ring")
            continue
        clear.claim(bx0, bx1, by0, by1, z, z + 600.0)
        return {"cx": x, "cy": y, "mn": z, "base": z + 21.0, "w": w, "d": d, "yaw": yaw, "roof": z}
    return None


def build_belvedere(b, clear, f, s, rng, name, w=1200.0, d=1000.0):
    """Fallback view deck: a 5 m raised platform on columns with a solid stepped stair mass and glass rails."""
    deck_h = 500.0
    skirt_abs = s["mn"] - 150.0 - (s["base"] + 500.0)  # frame oz sits 500 above the ground deck
    for px in (-1.0, 1.0):
        for py in (-1.0, 1.0):
            f.box("bel_col", "plinth", px * (w / 2.0 - 60.0), py * (d / 2.0 - 60.0), -520.0, 0.0, 40.0, 40.0)
    f.box("bel_beam", "plinth", 0.0, 0.0, -60.0, 0.0, w, d)
    glass_rail(f, w, d, stair_gap=180.0)
    # solid stepped stair mass down the -y side: treads descend outward from the deck edge (k=0 at the deck,
    # one rise below deck top), each tread solid to the ground, so nothing floats on slopes; the ground deck
    # top is the last step down. The handrail rolls along the slope (up toward the deck, +y) on posts.
    n = 30
    rise, run = deck_h / n, 34.0
    run_total = (n - 1) * run + run + 2.0
    for k in range(n - 1):
        f.box("bel_step", "plinth", 0.0, -d / 2.0 - run * (k + 0.5), skirt_abs, -(k + 1) * rise, 150.0, run + 2.0)
    slope = deck_h / run_total
    for sgn in (-1.0, 1.0):
        f.rod("bel_rail", "steel", sgn * 80.0, -d / 2.0 - run_total / 2.0, -160.0,
              math.hypot(run_total, deck_h) + 40.0, 3.0,
              roll=math.degrees(math.atan2(run_total, deck_h)))
        for dist in (170.0, 510.0, 850.0):  # rail posts from the ground deck up to the rail underside
            ry = -d / 2.0 - dist
            rz = 90.0 - dist * slope
            f.box("bel_railpost", "steel", sgn * 80.0, ry, -510.0, rz - 1.0, 5.0, 5.0)
    bar_unit(f.sub(-w / 2.0 + 260.0, 60.0, 0.0), 0.0, 420.0, rng, name)
    seating_group(f, w / 2.0 - 330.0, 60.0, 0.0, 90.0, "linen_navy", "linen_sage", rng)
    f.light("venue_light_" + slug(name), 0.0, 60.0, 320.0, 1000.0, 1500.0)


GROUND_PLAN = [
    ("The Brass Needle", "bar patio outside the live rows", 1600.0, 1200.0, build_bar_patio),
    ("Amber Static", "bar patio with a fire pit", 1400.0, 1200.0, build_bar_fire),
    ("The Offbeat Room", "jazz club patio", 1200.0, 1000.0, build_jazz_patio),
    ("Wax & Wane", "record cafe patio", 1200.0, 1000.0, build_record_patio),
    ("Coda Green", "outdoor stage lawn", 2000.0, 1500.0, build_stage_lawn),
    ("Second Encore", "plaza lounge", 1400.0, 1200.0, build_plaza_lounge),
]


def main():
    b = Batch()
    clear = CC.Clearance(own_prefix=P, log=log)
    rng_global = random.Random(287273)
    blocks = sorted(music_blocks(), key=lambda n: OP.seed(n))
    log(f"music blocks: {len(blocks)} ({', '.join(blocks)})")
    built = []
    used_roof_blocks = set()

    for name, kind, w, d, builder in GROUND_PLAN:
        rng = random.Random(OP.seed(name))
        done = False
        for block in blocks:
            yaw = rng_global.uniform(-12.0, 12.0)
            top_extra = 1000.0 if kind == "outdoor stage lawn" else 600.0
            s = find_ground_spot(clear, block, w, d, yaw, f"{name} ({kind}) on {block}",
                                 top_extra=top_extra)
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, w, d, s["mn"] - 150.0 - s["base"])
            builder(b, f, w, d, rng, name)
            log(f"built {name} ({kind}) on {block} at ({s['cx']:.0f}, {s['cy']:.0f}) base {s['base']:.0f}")
            built.append((name, block, s["cx"], s["cy"], s["base"], False))
            bump("venues")
            done = True
            break
        if not done:
            SKIPPED.append(name)
            log(f"skip {name} ({kind}): no clear ground spot in any music block")

    for name, kind in ROOF_NAMES:
        rng = random.Random(OP.seed(name))
        done = False
        order = [bl for bl in blocks if bl not in used_roof_blocks] + [bl for bl in blocks if bl in used_roof_blocks]
        for block in order:
            w, d = 1400.0, 1200.0
            yaw = 0.0
            s = find_roof_spot(clear, block, w, d, yaw, f"{name} ({kind}) roof on {block}")
            if s is None:
                continue
            f = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
            deck(f, w, d, -20.0)
            if kind == "rooftop jazz terrace":
                build_roof_jazz(b, f, w, d, rng, name)
            else:
                build_roof_lounge(b, f, w, d, rng, name)
            log(f"built {name} ({kind}) on {block} roof at ({s['cx']:.0f}, {s['cy']:.0f}) roof {s['roof']:.0f}")
            built.append((name, block, s["cx"], s["cy"], s["base"], True))
            used_roof_blocks.add(block)
            bump("venues")
            bump("rooftop venues")
            done = True
            break
        if not done:
            # fallback: a raised belvedere deck on the ground for the skyline view (stair runs -y, so the
            # footprint is deeper; the claim covers the 5 m deck, rails and bar gantry above it too)
            w, d = 1200.0, 1000.0
            for block in blocks:
                yaw = 0.0
                s = find_ground_spot(clear, block, w + 400.0, d + 2400.0, yaw,
                                     f"{name} ({kind}) belvedere on {block}", top_extra=950.0)
                if s is None:
                    continue
                f = Frame(b, s["cx"], s["cy"] + 700.0, s["base"] + 500.0, s["yaw"])
                deck(f, w, d, s["mn"] - 150.0 - s["base"] - 500.0)
                bf = Frame(b, s["cx"], s["cy"], s["base"], s["yaw"])
                deck(bf, w + 400.0, d + 2400.0, s["mn"] - 150.0 - s["base"])
                build_belvedere(b, clear, f, s, rng, name)
                log(f"built {name} ({kind}) as belvedere on {block} at ({s['cx']:.0f}, {s['cy']:.0f})")
                built.append((name, block, s["cx"], s["cy"], s["base"], False))
                bump("venues")
                bump("belvedere fallbacks")
                done = True
                break
        if not done:
            SKIPPED.append(name)
            log(f"skip {name} ({kind}): no clear roof or belvedere spot in any music block")

    b.flush()
    log(f"venues built: {len(built)}; skipped: {SKIPPED or 'none'}")
    for name, block, cx, cy, base, roof in built:
        log(f"  {name} on {block} ({cx:.0f}, {cy:.0f}) base {base:.0f}{' ROOF' if roof else ''}")
    log(f"counts: {dict(sorted(COUNT.items()))}; clearance skips: {clear.skipped}")


try:
    load_materials()
    for _a in list(ea.get_all_level_actors()):
        try:
            if _a.get_actor_label().startswith(P):
                ea.destroy_actor(_a)
        except Exception as _e:  # noqa: BLE001
            log(f"cleanup: could not destroy own {_a.get_actor_label()}: {_e}")
    log(f"cleanup: destroyed own prefix {P} actors")
    main()
except Exception:
    traceback.print_exc()
    LOG.append(traceback.format_exc())

out = os.path.splitext(__file__)[0] + ".txt"
with open(out, "w") as fh:
    fh.write("\n".join(LOG) + "\n")
print(f"log written to {out}")
