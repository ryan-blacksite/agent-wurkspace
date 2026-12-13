"""398. par_overwater_dining (label prefix pwdx_, folder City/Paradise/OverwaterDining).

Job (unreal/Jobs/SWARM.md, table row 398, word for word): "Over-water dining decks on stilts
along the ship channel and quiet bay coves: tables, a glass-walled kitchen bar, lanterns,
steps down to a boat landing | pwdx_ | City/Paradise/OverwaterDining | | open"

Governing section "Play and wonder (386-395, Dec 13): add-only": still Ryan's utopia rule, in
new places only; additions only, own prefix and folder, `city_clear.Clearance` before every
piece, stand on `clear.ground(x, y)` (on the water's surface for over-water jobs, as 371-372 do),
and where that finds nothing usable skip the spot and log it; invented names, no people, no real
brands, no browns on furniture; never build on Ryan's tower or inside another job's footprint,
skip and log instead; stay off the River Walk keep-out (`rw_keepout.py`), shipping lanes, the
port piers and the marina berths. Every RULES.md pass holds (bug pass, cleanup pass, photoreal
bar, cross-check by another AI family).

Ryan's utopia rule (Dec 13), word for word: "We need to remember this needs to be utopia.
Tons of places to hang out like clubs, bars, pubs, lounges rooftop views (like Athens!).
Dubai + Vegas + Miami + bougie Chicago + Rodeo drive + Hawaii paradise ... all loaded with
places to hang out and enjoy the ambiance of that place while talking to others. This is a
virtual world!"

What it builds and where (runtime-checked, nothing guessed in advance): two over-water dining
decks on steel stilts, each a full restaurant terrace over open bay water.
  A "SALT & STILT" (preferred centre x 25500, y 22500, yaw -28): the big dining deck, 30 x 18 m,
    on the ship-channel approach (outside the channel wedge itself). Planked deck, glass-and-
    steel railings, a glass-walled kitchen bar pavilion (bar counter with stools, back bar with
    lit shelves and bottles, hood, pendants), nine bistro tables with chairs, a waterside bench
    pair, lantern posts and festoon strands, planted boxes, a lit name sign, and a stair of five
    steps down to a floating boat landing with guide piles, cleats, fenders and a moored tender.
  B "COVE & CURRENT" (preferred centre x 2500, y 9500, yaw 12): the quiet-cove deck, 18 x 12 m,
    in the north-west corner of the bay. Planked deck, railings, a small glass-fronted bar kiosk
    with counter, stools, back bar and bottles, three tables, two lounge chairs and a side table,
    lantern posts, planters, a lit name sign, and a stair down to a small landing float.

Where: both sites are in open bay water (tower_city_bay.py WATER_A: x >= 6500, y >= -9000;
WATER_B: -2500 <= x <= 6500, y >= 6500), clear of the marina, the moored boats, the three
par_island_clubs islands, the four par_party_barges, the port_entry island search, the far-shore
peninsulas and the ship channel wedge (city_ocean.py: heading 40 deg, half width 12 deg,
falloff 10 deg, ramp from 40000 cm). Each deck tries its preferred centre and then a list of
offsets; the first fully clear one wins and is claimed, the rest are logged and skipped. If no
candidate is clear, that deck is not built (the log says so).

Method: Clearance(own_prefix="pwdx_", allow_water=True, log=log) so the bay water does not
block but every real obstacle does; each deck's whole footprint (deck, rails, stairs, float,
tender) is one axis-aligned box checked with is_clear() before anything is queued, and claimed
after. The site is also checked against the River Walk keep-out and the ship-channel wedge and
a set of hard exclusion rectangles for the neighbouring jobs, so a Clearance gap cannot land
this deck on another job's work. Water surface z -3750 (tower_city_bay.WZ); the deck top is
140 cm over it, the landing float 30 cm.

Materials: reuse the bay kit on main; new flat ones only in /Game/City/Paradise/OverwaterDining.
Every reused mesh/material path below was checked under unreal/Content/ on this branch before
the old build was touched, so a missing asset aborts before anything is destroyed. No browns
anywhere: whites, light and mid greys, dark steel, dark tinted glass, warm lamps.
Everything is instanced: one ISM actor per part and material. No engine-cube look: planked
floors, layered rails, counter nosings, reveals and LED lines, hood and pendants in the bar.

Photoreal pass (job 444, pass_par_overwater_dining, edits this script in place; same prefix,
folder and placements except the one logged move below): real kit meshes replace the box-built
soft goods where the project has them, each with the old build as fallback: SM_f9_side_chair for
the bistro chairs, SM_f9_stool_back for the bar stools, SM_f9_pendant over both bars, the CEO
lounge chair on deck B, CEO wine/gin/champagne bottles on the back-bar shelves and CEO
wine/rocks glasses on the tables and counters, and SM_ext_shrub in every planter (was smooth
ellipsoid blobs). Deck planks are now butt-jointed ~3 m boards with staggered joints and two
close grey tones, ending flush at both edges (the north edge had a bare 16 cm steel strip).
Rail glass and pavilion glass now butt their posts and sit in their shoes/sills; duplicate
corner rail posts are gone. Bug fixes found on the pass: the bench backrest was a small panel
across the bench end, floating 3 cm over the seat (benches rebuilt facing in, back spanning the
seat width on posts); the sign's steel trim plate covered its whole front panel (trim is now a
backing plate showing as a rim); the bar nosing sat on the back edge (now the front edge);
reveals, footrail, LED, fridge fronts, back-bar mirror, menu board and roof ribs/LED floated
1-15 cm off their faces (all now touch, with footrail brackets and kiosk shelf posts added);
bottle liquid was sealed inside opaque bottle bodies (fallback bottles are now coloured lower
body, shoulder and neck, no hidden parts); the tender's centre rail ran through its console
(replaced by side grab rails on stanchions, with angled bow panels and a stem instead of the
square bow block, and the windscreen leaned the right way); the landing ladder's rungs were
inside its solid plate (now two rails and open rungs outside the float face); pendant bulbs
hung 1 cm below their shades. THE MOVE: deck B's side table sat behind the lounge chairs'
backs at (-600, 500); it now stands between them at (-600, 420). Sign text uses the lit
storefront text material. Materials and kit meshes now load before the old pwdx_* actors are
destroyed, so a load failure leaves the old decks standing.

Safety: the ONLY actors ever destroyed are pwdx_* from a previous run of this script; nothing
else is moved, hidden, re-materialled or deleted, and nothing is hidden.

Run in the live editor (PC session only):  py "Scripts/par_overwater_dining.py"
Log: par_overwater_dining.txt next to this script. Never saves. Safe to re-run.
Units are cm, z is up.
"""

import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import rw_keepout as RWK  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "pwdx_"
FOLDER = "City/Paradise/OverwaterDining"
ASSETS = "/Game/City/Paradise/OverwaterDining"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"   # the emissive copy of the engine text material (job 18)

# Real kit meshes for the photoreal pass (each checked at run time; missing ones leave the old build as fallback):
# - SM_f9_*: front faces +x at yaw 0, pivot at the floor (pendant: at the ceiling), per floor9_build.py.
# - kt_furn_ceo_*: faces +y at yaw 0, pivot at the floor (yaw_kt in floor8_build.py); slots pillow / velvet / black.
F9 = "/Game/FurnitureHQ/bsl_floor9/"
CEO = "/Game/FurnitureHQ/kt_furn_ceo/"
KIT_PATHS = {
    "stool": F9 + "SM_f9_stool_back",
    "chair": F9 + "SM_f9_side_chair",
    "pendant": F9 + "SM_f9_pendant",
    "lounge_chair": CEO + "kt_furn_ceo_lounge_chair",
    "bottle_wine": CEO + "kt_furn_ceo_bottle_wine",
    "bottle_gin": CEO + "kt_furn_ceo_bottle_gin",
    "bottle_champagne": CEO + "kt_furn_ceo_bottle_champagne",
    "glass_wine": CEO + "kt_furn_ceo_glass_wine",
    "glass_rocks": CEO + "kt_furn_ceo_glass_rocks",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",     # ~1 m strap-leaf shrub, pivot at the soil
}
KIT = {}                                     # key -> loaded StaticMesh (only the ones that exist)

WZ = -3750.0              # bay water surface (tower_city_bay.WZ)
DECK = WZ + 140.0         # main deck top: 1.4 m over the water
FLOAT_TOP = WZ + 30.0     # boat-landing float deck: 30 cm of freeboard
MARGIN = 50.0

# tower_city_bay.py WATER_A / WATER_B (the real water planes; city_clear's rectangles are coarser).
WATER_A = (6500.0, 400000.0, -9000.0, 400000.0)
WATER_B = (-2500.0, 6500.0, 6500.0, 400000.0)

# city_ocean.py: channel heading HC, half width HW, falloff HF, ramp R0.
SHIP_HEADING, SHIP_HALF, SHIP_FALLOFF, SHIP_RAMP = 40.0, 12.0, 10.0, 40000.0
SHIP_REFUSE_R = 36000.0   # par_boardwalk's conservative radius for "inside the widened wedge"

L = []
STAT = {}
TEXT_Q = []              # (label, words, x, y, z, yaw, size, color)
LIGHT_Q = []             # (label, x, y, z, intensity, radius)


def log(msg):
    L.append(str(msg))
    print("[pwdx] " + str(msg))


def count(key, n=1):
    STAT[key] = STAT.get(key, 0) + n


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    if isinstance(mat, (tuple, list)):          # one material per slot (a real kit mesh); None keeps its own
        for i, m in enumerate(mat):
            if m is not None:
                comp.set_material(i, m)
    elif mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    if not shadow:
        comp.set_editor_property("cast_shadow", False)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


NO_SHADOW = ("bulb", "wire", "led", "lens", "glow", "leaf", "vine", "lantern", "glass",
             "flame", "flower", "liquid", "mirror")


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at flush."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        if isinstance(mat, (tuple, list)):
            mname = "+".join(m.get_name() if m is not None else "~" for m in mat)
        else:
            mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self._add(key, sm, mat, xform(x, y, z, yaw, 0.0, s, s, s))

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if sx < 0.5 or sy < 0.5 or sz < 0.5:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) "
                    f"{sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0, roll))

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0, pitch=0.0, roll=0.0):
        h = abs(z1 - z0)
        if h < 0.5 or r < 0.5:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, yaw, pitch, r / 50.0, r / 50.0, h / 100.0, roll))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.5 or ry < 0.5 or rz < 0.5:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def flush(self):
        names = {}
        for (key, _mesh, _mname) in self.q:
            names[key] = names.get(key, 0) + 1
        used = set()
        n = 0
        for (key, mesh, mname), (mat, ts) in self.q.items():
            safe = re.sub(r"[^A-Za-z0-9_]", "_", mname)
            label = key if names[key] == 1 else f"{key}_{safe}"
            # kit meshes with their own materials all share mname "-": keep every actor label unique
            base, k = label, 2
            while label in used:
                label = f"{base}_{k}"
                k += 1
            used.add(label)
            ism_actor(label, mesh, mat, ts, shadow=not key.startswith(NO_SHADOW))
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}
        return n


class Frame:
    """A local frame: +x forward, +y to its left, z up from oz; yaw is the heading."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch, roll)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def rod(self, key, mat, a, b, w, h=None):
        """A straight bar of square section w (x h) from local point a to b (each (lx, ly, lz))."""
        h = w if h is None else h
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
        self.box(key, mat, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln, w, h, yaw, pitch)

    def text(self, label, words, lx, ly, lz, normal_deg, size, color):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, words, x, y, self.oz + lz, self.yaw + normal_deg, size, color))

    def mesh(self, key, sm, mat, lx, ly, lz, yaw=0.0, s=1.0):
        """A real kit mesh at a local spot: lz is the height of its pivot (the floor for furniture and bottles,
        the ceiling for the pendant), mat a material, None (its own) or one material per slot."""
        x, y = self.w(lx, ly)
        self.b.mesh(key, sm, mat, x, y, self.oz + lz, self.yaw + yaw, s)

    def aabb(self, lx0, lx1, ly0, ly1):
        pts = [self.w(a, b) for a in (lx0, lx1) for b in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)


def slot_mats(sm, slots):
    """Material per slot of a kit mesh, by slot name (a slot with no match keeps its own material)."""
    out = []
    for m in sm.static_materials:
        n = str(m.material_slot_name).lower()
        out.append(next((v for k, v in slots.items() if k in n), None))
    return tuple(out)


def world_rod(b, key, mat, p, q, w):
    Frame(b, 0.0, 0.0, 0.0).rod(key, mat, p, q, w)


WHITE_TEXT = unreal.Color(r=244, g=246, b=250, a=255)
WARM_TEXT = unreal.Color(r=255, g=238, b=210, a=255)


def spawn_texts():
    n = 0
    for label, words, x, y, z, yaw, size, color in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", words)
            except Exception:  # noqa: BLE001
                c.set_text(words)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", color)
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT):
                try:
                    c.set_editor_property("text_material", unreal.load_asset(TEXT_MAT))
                except Exception as e:  # noqa: BLE001
                    log(f"  text material not set for {label}: {e}")
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    count("texts", n)


def spawn_lights():
    n = 0
    for label, x, y, z, inten, rad in LIGHT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
            c = a.point_light_component
            c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
            c.set_editor_property("intensity", float(inten))
            c.set_editor_property("attenuation_radius", float(rad))
            c.set_editor_property("use_temperature", True)
            c.set_editor_property("temperature", 2700.0)
            c.set_editor_property("cast_shadows", False)
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Lights")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"light {label} not made: {e}")
    count("lights", n)


# ------------------------------------------------------------------ materials
# key: (existing asset or None, fallback name, rgb, roughness, metallic, emissive)
MAT_SPEC = {
    "deck": (None, "M_Pwdx_Deck", (0.60, 0.61, 0.62), 0.65, 0.0, 0.0),
    "deck_alt": (None, "M_Pwdx_DeckAlt", (0.53, 0.54, 0.55), 0.65, 0.0, 0.0),
    "mirror": (None, "M_Pwdx_Mirror", (0.72, 0.75, 0.78), 0.05, 1.0, 0.0),
    "deck_dark": (None, "M_Pwdx_DeckEdge", (0.10, 0.10, 0.11), 0.50, 0.60, 0.0),
    "steel": ("/Game/Bay/M_Bay_Steel", "M_Pwdx_Steel", (0.35, 0.36, 0.37), 0.30, 0.85, 0.0),
    "white": ("/Game/Bay/M_Bay_BoatWhite", "M_Pwdx_White", (0.86, 0.87, 0.88), 0.35, 0.0, 0.0),
    "glass": ("/Game/Bay/M_Bay_BoatGlass", "M_Pwdx_Glass", (0.03, 0.05, 0.07), 0.05, 0.30, 0.0),
    "stone": ("/Game/Bay/MI_Bay_StoneWhite", "M_Pwdx_Stone", (0.80, 0.80, 0.78), 0.35, 0.0, 0.0),
    "concrete": ("/Game/Bay/MI_Bay_ConcreteWhite", "M_Pwdx_Concrete", (0.72, 0.72, 0.70), 0.60, 0.0, 0.0),
    "black": ("/Game/Materials/Exterior/M_Ext_Black", "M_Pwdx_Black", (0.02, 0.02, 0.02), 0.40, 0.20, 0.0),
    "hull": ("/Game/Bay/M_Bay_ShipHull", "M_Pwdx_Hull", (0.05, 0.06, 0.07), 0.40, 0.40, 0.0),
    "marble": (None, "M_Pwdx_Marble", (0.88, 0.88, 0.86), 0.12, 0.0, 0.0),
    "granite": (None, "M_Pwdx_Granite", (0.06, 0.06, 0.065), 0.22, 0.10, 0.0),
    "cushion": (None, "M_Pwdx_Cushion", (0.78, 0.77, 0.73), 0.90, 0.0, 0.0),
    "canvas": (None, "M_Pwdx_Canvas", (0.84, 0.85, 0.86), 0.85, 0.0, 0.0),
    "leaf": (None, "M_Pwdx_Leaf", (0.035, 0.07, 0.03), 0.60, 0.0, 0.0),
    "soil": (None, "M_Pwdx_Soil", (0.030, 0.030, 0.030), 0.95, 0.0, 0.0),
    "bulb": (None, "M_Pwdx_Bulb", (1.0, 0.76, 0.46), 0.40, 0.0, 10.0),
    "led": (None, "M_Pwdx_LED", (1.0, 0.62, 0.30), 0.50, 0.0, 8.0),
    "rope": (None, "M_Pwdx_Rope", (0.72, 0.71, 0.68), 0.90, 0.0, 0.0),
    "fender": (None, "M_Pwdx_Fender", (0.75, 0.76, 0.77), 0.45, 0.0, 0.0),
    "sign": (None, "M_Pwdx_Sign", (0.03, 0.04, 0.06), 0.35, 0.20, 0.10),
    "bottle": (None, "M_Pwdx_Bottle", (0.05, 0.12, 0.09), 0.12, 0.0, 0.0),
    "liquid": (None, "M_Pwdx_Liquid", (0.55, 0.32, 0.08), 0.20, 0.0, 0.0),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        if not unreal.EditorAssetLibrary.does_directory_exist(ASSETS):
            unreal.EditorAssetLibrary.make_directory(ASSETS)
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception:  # noqa: BLE001
        pass
    try:
        m.set_editor_property("two_sided", True)
    except Exception:  # noqa: BLE001
        pass
    col = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0)
    col.set_editor_property("constant", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    mel.connect_material_property(col, "", MP.MP_BASE_COLOR)
    r = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 150)
    r.set_editor_property("r", float(rough))
    mel.connect_material_property(r, "", MP.MP_ROUGHNESS)
    mt = mel.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 250)
    mt.set_editor_property("r", float(metal))
    mel.connect_material_property(mt, "", MP.MP_METALLIC)
    if emit:
        e = mel.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 350)
        e.set_editor_property("constant", unreal.LinearColor(rgb[0] * emit, rgb[1] * emit, rgb[2] * emit, 1.0))
        mel.connect_material_property(e, "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    return m


def build_materials():
    M = {}
    reused = made = 0
    for key, (path, name, rgb, rough, metal, emit) in MAT_SPEC.items():
        mat = None
        if path and unreal.EditorAssetLibrary.does_asset_exist(path):
            mat = unreal.load_asset(path)
        if mat is None:
            if path:
                log(f"  material {key}: {path} missing, making {name}")
            mat = make_mat(name, rgb, rough, metal, emit)
            made += 1
        else:
            reused += 1
        M[key] = mat
    log(f"materials: {reused} reused from the bay kit, {made} made in {ASSETS}")
    return M


def load_kit():
    for key, path in KIT_PATHS.items():
        sm = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: {path} missing: {key} stays box-built")
        else:
            KIT[key] = sm
    log(f"real meshes: {len(KIT)} of {len(KIT_PATHS)} kit meshes loaded")


# ------------------------------------------------------------------ furniture
def glass_on(f, M, lx, ly, lz, kind="wine", yaw=0.0):
    """A CEO kit glass standing on a top at height lz (only where the mesh exists: additions have no stand-in)."""
    key = "glass_" + kind
    if key in KIT:
        f.mesh("glass", KIT[key], None, lx, ly, lz, yaw=yaw)
        count("kit_glass")


def bistro_chair(f, M, lx, ly, face):
    if "chair" in KIT:
        # SM_f9_side_chair: faces +x at yaw 0, pivot at the floor
        f.mesh("chair", KIT["chair"],
               slot_mats(KIT["chair"], {"grey": M["cushion"], "shell": M["cushion"],
                                        "black": M["black"], "fabric": M["cushion"], "leather": M["cushion"]}),
               lx, ly, 0.0, yaw=face)
        count("kit_chair")
        return
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-19.0, 19.0):
            g.box("chair_leg", M["steel"], sx, sy, 22.0, 2.2, 2.2, 44.0)
    for sy in (-19.0, 19.0):
        g.rod("chair_frame", M["steel"], (-18.0, sy, 15.0), (18.0, sy, 15.0), 1.6)
    for sx in (-18.0, 18.0):
        g.rod("chair_frame", M["steel"], (sx, -19.0, 15.0), (sx, 19.0, 15.0), 1.6)
    g.slab("chair_seat", M["cushion"], -21.0, 21.0, -21.0, 21.0, 44.0, 47.5)
    for sy in (-19.0, 19.0):
        g.rod("chair_back_frame", M["steel"], (-19.0, sy, 46.0), (-24.0, sy, 86.0), 2.2)
    g.box("chair_back", M["cushion"], -22.5, 0.0, 74.0, 2.0, 38.0, 20.0, pitch=7.0)
    g.box("chair_back_cap", M["steel"], -23.5, 0.0, 84.5, 2.6, 41.0, 2.6, pitch=7.0)


def table_round(f, M, lx, ly, r=38.0):
    g = f.sub(lx, ly)
    g.cyl("table_top", M["marble"], 0.0, 0.0, 72.0, 75.0, r)
    g.cyl("table_nosing", M["marble"], 0.0, 0.0, 73.6, 74.6, r + 0.8)
    g.cyl("table_stem", M["steel"], 0.0, 0.0, 2.0, 72.0, 3.4)
    g.box("table_foot", M["steel"], 0.0, 0.0, 1.2, r * 1.5, 6.0, 2.4)
    g.box("table_foot", M["steel"], 0.0, 0.0, 1.1, 6.0, r * 1.5, 2.2)
    # candle lantern at the centre: open steel cage (the flame stays visible), warm flame, steel rim
    for px, py in ((4.0, 0.0), (-4.0, 0.0), (0.0, 4.0), (0.0, -4.0)):
        g.box("table_candle_post", M["steel"], px, py, 82.75, 1.0, 1.0, 12.5)
    g.ell("candle_flame", M["bulb"], 0.0, 0.0, 82.0, 2.0, 2.0, 3.5)
    g.cyl("table_candle_rim", M["steel"], 0.0, 0.0, 89.0, 90.5, 5.0)
    g.cyl("table_candle_base", M["steel"], 0.0, 0.0, 75.0, 76.5, 5.5)


def table_set(f, M, lx, ly, seats=2, r=38.0):
    table_round(f, M, lx, ly, r)
    # place settings: a plate and a kit glass at each seat (top at z 75)
    if seats >= 2:
        f.cyl("table_plate", M["marble"], lx + r * 0.55, ly, 75.0, 76.5, 9.0)
        f.cyl("table_plate", M["marble"], lx - r * 0.55, ly, 75.0, 76.5, 9.0)
        glass_on(f, M, lx + r * 0.38, ly + 13.0, 75.0, "wine", yaw=40.0)
        glass_on(f, M, lx - r * 0.38, ly - 13.0, 75.0, "rocks", yaw=200.0)
        bistro_chair(f, M, lx + r + 33.0, ly, 180.0)
        bistro_chair(f, M, lx - r - 33.0, ly, 0.0)
    if seats >= 4:
        f.cyl("table_plate", M["marble"], lx, ly + r * 0.55, 75.0, 76.5, 9.0)
        f.cyl("table_plate", M["marble"], lx, ly - r * 0.55, 75.0, 76.5, 9.0)
        glass_on(f, M, lx - 13.0, ly + r * 0.38, 75.0, "rocks", yaw=110.0)
        glass_on(f, M, lx + 13.0, ly - r * 0.38, 75.0, "wine", yaw=290.0)
        bistro_chair(f, M, lx, ly + r + 33.0, -90.0)
        bistro_chair(f, M, lx, ly - r - 33.0, 90.0)
    count("tables")


def lounge_chair(f, M, lx, ly, face):
    """Lounge chair facing local +x (back on -x): the CEO kit chair when it exists (it faces +y at yaw 0,
    pivot at the floor, so face-90 here), else the box-built chair with padded arms on steel posts and a
    back cushion leaning back onto its frame (positive pitch leans the top toward -x)."""
    if "lounge_chair" in KIT:
        f.mesh("lounge_chair", KIT["lounge_chair"],
               slot_mats(KIT["lounge_chair"], {"pillow": M["cushion"], "velvet": M["cushion"], "black": M["black"]}),
               lx, ly, 0.0, yaw=face - 90.0)
        count("kit_lounge_chair")
        return
    g = f.sub(lx, ly, face)
    for sx in (-33.0, 33.0):
        for sy in (-31.0, 31.0):
            g.box("lounge_leg", M["steel"], sx, sy, 9.0, 5.0, 5.0, 18.0)
    g.slab("lounge_frame", M["steel"], -36.0, 36.0, -34.0, 34.0, 18.0, 22.0)
    g.slab("lounge_cushion", M["cushion"], -33.0, 34.0, -32.0, 32.0, 22.0, 38.0)
    for s in (-1.0, 1.0):
        g.box("lounge_arm_pad", M["cushion"], -1.0, s * 33.0, 55.0, 74.0, 12.0, 6.0)
        g.box("lounge_arm_post", M["steel"], 28.0, s * 33.0, 37.0, 5.0, 5.0, 30.0)
        g.box("lounge_arm_post", M["steel"], -30.0, s * 33.0, 37.0, 5.0, 5.0, 30.0)
    g.box("lounge_back", M["cushion"], -27.0, 0.0, 56.0, 14.0, 64.0, 44.0, pitch=12.0)
    g.box("lounge_backframe", M["steel"], -33.0, 0.0, 56.0, 2.4, 68.0, 46.0, pitch=12.0)


def side_table(f, M, lx, ly):
    g = f.sub(lx, ly)
    g.cyl("side_table_top", M["marble"], 0.0, 0.0, 44.0, 47.0, 26.0)
    g.cyl("side_table_apron", M["steel"], 0.0, 0.0, 39.0, 44.0, 20.0)
    g.cyl("side_table_stem", M["steel"], 0.0, 0.0, 2.0, 39.0, 2.8)
    g.cyl("side_table_foot", M["steel"], 0.0, 0.0, 0.0, 2.0, 16.0)
    glass_on(f, M, lx + 10.0, ly - 8.0, 47.0, "wine", yaw=70.0)


def bar_stool(f, M, lx, ly):
    """Bar stool facing local +x (toward the bar): the SM_f9_stool_back kit stool when it exists (its
    backrest sits on the -x side at yaw 0, pivot at the floor), else a pedestal stool raised to bar height."""
    if "stool" in KIT:
        f.mesh("stool", KIT["stool"],
               slot_mats(KIT["stool"], {"black": M["black"], "grey": M["cushion"], "leather": M["cushion"]}),
               lx, ly, 0.0, yaw=0.0)
        count("kit_stool")
        return
    g = f.sub(lx, ly)
    g.cyl("stool_base", M["steel"], 0.0, 0.0, 0.0, 2.5, 19.0)
    g.cyl("stool_stem", M["steel"], 0.0, 0.0, 2.5, 68.0, 2.6)
    g.cyl("stool_ring", M["steel"], 0.0, 0.0, 27.0, 29.5, 16.0)
    g.cyl("stool_seat", M["cushion"], 0.0, 0.0, 68.0, 73.5, 21.0)


def lantern(f, M, lx, ly, z, scale=1.0):
    g = f.sub(lx, ly)
    s = scale
    g.cyl("lantern_base", M["black"], 0.0, 0.0, z, z + 1.5 * s, 6.5 * s)
    g.cyl("lantern_glass", M["bulb"], 0.0, 0.0, z + 1.5 * s, z + 17.0 * s, 5.5 * s)
    for rx, ry in ((5.5, 0.0), (-5.5, 0.0), (0.0, 5.5), (0.0, -5.5)):     # cage ribs round the sleeve
        g.box("lantern_rib", M["black"], rx * s, ry * s, z + 9.25 * s, 1.1 * s, 1.1 * s, 15.5 * s)
    g.cyl("lantern_cap", M["black"], 0.0, 0.0, z + 17.0 * s, z + 18.5 * s, 5.0 * s)


def lantern_post(f, M, lx, ly, h=230.0):
    g = f.sub(lx, ly)
    g.cyl("lamp_base", M["black"], 0.0, 0.0, 0.0, 2.5, 12.0)
    g.cyl("lamp_post", M["black"], 0.0, 0.0, 2.5, h, 2.6)
    g.cyl("lamp_collar", M["steel"], 0.0, 0.0, h - 6.0, h - 2.0, 4.0)
    lantern(f, M, lx, ly, h, scale=1.25)
    count("lantern_posts")


def planter_box(f, M, lx, ly, length, tag, along="y"):
    """A hollow steel planter with stone coping on all four sides, soil set 8 cm below the rim, and a
    row of real SM_ext_shrub shrubs on the soil (inside the deck's checked box). Built along local +y;
    along="x" turns the sub-frame -90 so the length runs along the parent's x."""
    hw = length / 2.0
    g = f.sub(lx, ly, -90.0 if along == "x" else 0.0)
    for sx in (-18.0, 18.0):
        g.box("planter_wall", M["steel"], sx, 0.0, 28.0, 4.0, length, 56.0)
        g.box("planter_coping", M["stone"], sx, 0.0, 58.0, 7.0, length, 4.0)
    for sy in (-(hw - 2.0), hw - 2.0):
        g.box("planter_wall", M["steel"], 0.0, sy, 28.0, 32.0, 4.0, 56.0)
        g.box("planter_coping", M["stone"], 0.0, sy, 58.0, 29.0, 7.0, 4.0)
    g.slab("planter_soil", M["soil"], -16.0, 16.0, -hw + 4.0, hw - 4.0, 42.0, 48.0)
    seed = sum(ord(c) for c in tag)
    for i, fr in enumerate((-0.38, -0.19, 0.0, 0.19, 0.38)):
        dy = fr * length
        if "shrub" in KIT:
            g.mesh("shrub", KIT["shrub"], None, 0.0, dy, 48.0, yaw=float((seed * 37 + i * 83) % 360), s=0.42)
            count("kit_shrub")
        else:
            g.ell("leaf_shrub", M["leaf"], 0.0, dy, 66.0, 19.0, 19.0, 21.0, yaw=float((seed * 37 + i * 83) % 360))
    count("planters")


def bench(f, M, lx, ly, face):
    """Bench facing local +x, 136 cm wide along local y: steel frame, cushion seat, and a backrest
    spanning the seat width on two posts, leaning back (positive pitch tips the top toward -x)."""
    g = f.sub(lx, ly, face)
    for sx in (-18.0, 18.0):
        for sy in (-60.0, 60.0):
            g.box("bench_leg", M["steel"], sx, sy, 18.0, 5.0, 5.0, 36.0)
    g.slab("bench_frame", M["steel"], -24.0, 24.0, -70.0, 70.0, 36.0, 40.0)
    g.slab("bench_seat", M["cushion"], -22.0, 22.0, -68.0, 68.0, 40.0, 46.0)
    for sy in (-48.0, 48.0):
        g.rod("bench_back_post", M["steel"], (-20.0, sy, 38.0), (-30.0, sy, 92.0), 3.0)
    g.box("bench_back", M["cushion"], -27.0, 0.0, 68.0, 5.0, 136.0, 44.0, pitch=12.0)
    g.box("bench_backframe", M["steel"], -30.0, 0.0, 68.0, 2.4, 140.0, 46.0, pitch=12.0)


def bottle_row(f, M, z, pts, phase):
    """Bottles standing on a shelf at height z: the CEO kit bottles when they exist (pivot at the base,
    scaled to clear the shelf above), else a coloured lower body, shoulder and neck (nothing sealed inside)."""
    keys = ("bottle_wine", "bottle_gin", "bottle_champagne")
    for i, (lx, ly) in enumerate(pts):
        bk = keys[(i + phase) % 3]
        if bk in KIT:
            f.mesh("bottle", KIT[bk], None, lx, ly, z, yaw=float((i * 37 + phase * 91) % 360), s=0.85)
            count("kit_bottle")
        else:
            body = M["liquid"] if (i + phase) % 2 else M["bottle"]
            f.cyl("bottle_body", body, lx, ly, z, z + 16.0, 4.0)
            f.cyl("bottle_shoulder", M["bottle"], lx, ly, z + 16.0, z + 21.0, 2.6)
            f.cyl("bottle_neck", M["bottle"], lx, ly, z + 21.0, z + 29.0, 1.6)
            count("bottle")


def strand(b, M, f, a, c, top=250.0):
    ax, ay = f.w(*a)
    bx, by = f.w(*c)
    span = math.hypot(bx - ax, by - ay)
    sag = min(0.045 * span, 34.0)
    n = 12
    pts = []
    for j in range(n + 1):
        t = j / float(n)
        pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, f.oz + top - sag * 4.0 * t * (1.0 - t)))
    for j in range(n):
        world_rod(b, "wire", M["black"], pts[j], pts[j + 1], 0.7)
        if 0 < j < n:
            x, y, z = pts[j]
            b.ell("bulb", M["bulb"], x, y, z - 5.0, 3.0, 3.0, 4.2)
            b.cyl("bulb_socket", M["black"], x, y, z - 2.0, z + 0.6, 1.2)
            count("string_bulbs")


# ------------------------------------------------------------------ deck kit
def deck_floor(f, M, lx0, lx1, ly0, ly1):
    """Substructure, planks and edge fascia, all topped at z 0 of the frame. Planks are ~20 cm boards
    in ~3 m butt-jointed lengths with staggered joints and two close grey tones; the row pitch is the
    span divided evenly so the last board ends flush at ly1 (the old fixed pitch left a bare steel
    strip along the north edge)."""
    f.slab("deck_slab", M["steel"], lx0 + 6.0, lx1 - 6.0, ly0 + 6.0, ly1 - 6.0, -20.0, -4.0)
    span_y = ly1 - ly0
    n = max(1, int(math.ceil(span_y / 21.5)))
    pitch = span_y / n
    w = pitch - 1.5
    made = 0
    for i in range(n):
        ly = ly0 + (i + 0.5) * pitch
        start = lx0 - (i % 3) * 110.0
        j = 0
        while start < lx1:
            s0, s1 = max(start, lx0), min(start + 300.0, lx1)
            if s1 - s0 >= 40.0:
                mat = M["deck_alt"] if (i + j) % 3 == 0 else M["deck"]
                f.box("deck_plank", mat, (s0 + s1) / 2.0, ly, -2.0, s1 - s0, w, 4.0)
                made += 1
            start += 302.0
            j += 1
    count("deck_planks", made)
    f.box("deck_fascia", M["deck_dark"], (lx0 + lx1) / 2.0, ly1 + 2.0, -12.0, lx1 - lx0 + 8.0, 4.0, 20.0)
    f.box("deck_fascia", M["deck_dark"], (lx0 + lx1) / 2.0, ly0 - 2.0, -12.0, lx1 - lx0 + 8.0, 4.0, 20.0)
    f.box("deck_fascia", M["deck_dark"], lx1 + 2.0, (ly0 + ly1) / 2.0, -12.0, 4.0, ly1 - ly0, 20.0)
    f.box("deck_fascia", M["deck_dark"], lx0 - 2.0, (ly0 + ly1) / 2.0, -12.0, 4.0, ly1 - ly0, 20.0)


def deck_piles(f, M, lx0, lx1, ly0, ly1, step=450.0):
    z0, z1 = -(140.0 + 1200.0), -20.0
    n = 0
    x = lx0 + 40.0
    while x <= lx1 - 30.0:
        for y in (ly0 + 40.0, ly1 - 40.0):
            f.cyl("stilt_pile", M["steel"], x, y, z0, z1, 18.0)
            f.cyl("stilt_cap", M["black"], x, y, z1 - 14.0, z1 - 6.0, 22.0)
            n += 1
        x += step
    y = ly0 + step
    while y < ly1 - 60.0:
        for x in (lx0 + 40.0, lx1 - 40.0):
            f.cyl("stilt_pile", M["steel"], x, y, z0, z1, 18.0)
            f.cyl("stilt_cap", M["black"], x, y, z1 - 14.0, z1 - 6.0, 22.0)
            n += 1
        y += step
    for y in (ly0 + 40.0, ly1 - 40.0):
        f.box("ring_beam", M["steel"], (lx0 + lx1) / 2.0, y, -28.0, lx1 - lx0 - 70.0, 10.0, 12.0)
    for x in (lx0 + 40.0, lx1 - 40.0):
        f.box("ring_beam", M["steel"], x, (ly0 + ly1) / 2.0, -28.0, 10.0, ly1 - ly0 - 100.0, 12.0)
    count("stilt_piles", n)


def rail_run(f, M, a, b, skip_start=False, skip_end=False):
    """One railing run: posts, handrail, a bottom shoe on the deck, and glass panels butting the posts
    and seated in the shoe under the handrail. skip_start/skip_end drop a corner post that the
    neighbouring edge already placed (no two posts in the same spot)."""
    ax, ay = a
    bx, by = b
    ln = math.hypot(bx - ax, by - ay)
    if ln < 40.0:
        return
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, int(round(ln / 170.0)))
    for i in range(n + 1):
        if i == 0 and skip_start:
            continue
        if i == n and skip_end:
            continue
        t = i / float(n)
        f.box("rail_post", M["steel"], ax + (bx - ax) * t, ay + (by - ay) * t, 51.75, 5.0, 5.0, 103.5, yaw=ang)
    f.box("rail_top", M["steel"], (ax + bx) / 2.0, (ay + by) / 2.0, 106.0, ln - 6.5, 6.5, 5.0, yaw=ang)
    f.box("rail_shoe", M["steel"], (ax + bx) / 2.0, (ay + by) / 2.0, 5.0, ln - 6.5, 6.0, 10.0, yaw=ang)
    for i in range(n):
        t = (i + 0.5) / n
        f.box("glass_rail", M["glass"], ax + (bx - ax) * t, ay + (by - ay) * t, 56.75,
              ln / n - 5.0, 1.2, 93.5, yaw=ang)


def deck_rails(f, M, lx0, lx1, ly0, ly1, gaps=()):
    """Railings just inside the deck edge, with openings given as ((edge, lo, hi), ...)."""
    inset = 4.0
    edges = {
        "n": ((lx0 + inset, ly1 - inset), (lx1 - inset, ly1 - inset)),
        "s": ((lx0 + inset, ly0 + inset), (lx1 - inset, ly0 + inset)),
        "e": ((lx1 - inset, ly0 + inset), (lx1 - inset, ly1 - inset)),
        "w": ((lx0 + inset, ly0 + inset), (lx0 + inset, ly1 - inset)),
    }
    for edge, (a, b) in edges.items():
        cuts = sorted((lo, hi) for (e, lo, hi) in gaps if e == edge)
        if edge in ("n", "s"):
            span = (a[0], b[0])
            y = a[1]
            segs, cur = [], span[0]
            for lo, hi in cuts:
                if lo > cur:
                    segs.append((cur, lo))
                cur = max(cur, hi)
            if cur < span[1]:
                segs.append((cur, span[1]))
            for k, (s0, s1) in enumerate(segs):
                rail_run(f, M, (s0, y), (s1, y),
                         skip_end=(edge == "s" and k == len(segs) - 1))
        else:
            span = (a[1], b[1])
            x = a[0]
            segs, cur = [], span[0]
            for lo, hi in cuts:
                if lo > cur:
                    segs.append((cur, lo))
                cur = max(cur, hi)
            if cur < span[1]:
                segs.append((cur, span[1]))
            for k, (s0, s1) in enumerate(segs):
                rail_run(f, M, (x, s0), (x, s1),
                         skip_start=(edge == "w" and k == 0),
                         skip_end=(edge in ("e", "w") and k == len(segs) - 1))


def glass_wall(f, M, a, b, z0, z1, panel=120.0):
    """A run of glass between slim steel mullions, from local point a to b (same ly or lx)."""
    ax, ay = a
    bx, by = b
    ln = math.hypot(bx - ax, by - ay)
    if ln < 30.0:
        return
    ang = math.degrees(math.atan2(by - ay, bx - ax))
    n = max(1, int(round(ln / panel)))
    for i in range(n + 1):
        t = i / float(n)
        f.box("mullion", M["steel"], ax + (bx - ax) * t, ay + (by - ay) * t, (z0 + z1 - 4.0) / 2.0,
              4.0, 4.0, z1 - z0 - 4.0, yaw=ang)
    for i in range(n):
        t = (i + 0.5) / n
        f.box("glass_wall", M["glass"], ax + (bx - ax) * t, ay + (by - ay) * t, (z0 + z1) / 2.0,
              ln / n - 4.0, 1.2, z1 - z0 - 8.0, yaw=ang)
    f.box("wall_sill", M["steel"], (ax + bx) / 2.0, (ay + by) / 2.0, z0 + 2.0, ln - 4.0, 6.0, 4.0, yaw=ang)
    f.box("wall_head", M["steel"], (ax + bx) / 2.0, (ay + by) / 2.0, z1 - 2.0, ln - 4.0, 6.0, 4.0, yaw=ang)


def name_sign(f, M, lx, ly, face, words, tag, w=360.0):
    """Lit name sign facing local +x: posts behind, a steel backing plate showing as a rim round the
    dark panel, an LED strip on the panel face under the lettering (was: the trim plate sat in front
    of the panel and hid it)."""
    g = f.sub(lx, ly, yaw=face)
    g.box("sign_post", M["steel"], -3.0, -w / 2.0 + 18.0, 62.0, 8.0, 8.0, 124.0)
    g.box("sign_post", M["steel"], -3.0, w / 2.0 - 18.0, 62.0, 8.0, 8.0, 124.0)
    g.box("sign_trim", M["steel"], -0.5, 0.0, 148.0, 3.0, w + 6.0, 60.0)
    g.box("sign_panel", M["sign"], 2.0, 0.0, 148.0, 4.0, w, 56.0)
    g.box("sign_led", M["led"], 4.5, 0.0, 122.0, 1.0, w - 30.0, 1.6)
    g.text(f"{tag}_sign", words, 5.5, 0.0, 150.0, 0.0, 18.0, WARM_TEXT)
    g.box("sign_foot", M["stone"], 0.0, 0.0, 2.0, 34.0, w - 20.0, 4.0)
    count("name_signs")


def stair_down(f, M, lx_c, ly_edge, sgn, width=700.0, steps=5):
    """Steps from the deck edge (ly_edge) outward in the sgn direction (+1/-1 in ly) to the float."""
    rise = (DECK - FLOAT_TOP) / steps
    run = 32.0
    hw = width / 2.0
    for i in range(steps):
        top = -(i + 1) * rise
        ly = ly_edge + sgn * (i + 0.5) * run
        f.box("stair_tread", M["stone"], lx_c, ly, top - 5.0, width, run, 10.0)
        f.box("stair_riser", M["steel"], lx_c, ly - sgn * run / 2.0, top - 5.0 - (rise - 5.0) / 2.0,
              width, 3.0, rise - 5.0)
    for sx in (-hw + 6.0, hw - 6.0):
        f.rod("stair_stringer", M["steel"], (lx_c + sx, ly_edge, -6.0),
              (lx_c + sx, ly_edge + sgn * steps * run, -DECK + FLOAT_TOP - 6.0), 8.0, 16.0)
        f.box("stair_post", M["steel"], lx_c + sx, ly_edge + sgn * 8.0, 50.0, 5.0, 5.0, 100.0)
        f.box("stair_post", M["steel"], lx_c + sx, ly_edge + sgn * steps * run, -60.0, 5.0, 5.0, 100.0)
        f.rod("stair_rail", M["steel"], (lx_c + sx, ly_edge, 96.0),
              (lx_c + sx, ly_edge + sgn * steps * run, -14.0), 4.0, 4.0)
    count("stairs")


def landing_float(f, M, lx_c, ly0, ly1, width=900.0, tender=False):
    """A floating boat landing at FLOAT_TOP, with guide piles, cleats, fenders and an optional tender."""
    hw = width / 2.0
    f.slab("landing_float", M["concrete"], lx_c - hw, lx_c + hw, ly0, ly1, -145.0, -110.0)
    f.slab("landing_edge", M["fender"], lx_c - hw, lx_c + hw, ly1, ly1 + 8.0, -138.0, -112.0)
    f.slab("landing_edge", M["fender"], lx_c - hw, lx_c + hw, ly0 - 8.0, ly0, -138.0, -112.0)
    for ly in (ly0 + 40.0, ly1 - 40.0):
        for lx in (lx_c - hw + 40.0, lx_c + hw - 40.0):
            f.cyl("guide_pile", M["steel"], lx, ly, -900.0, -60.0, 14.0)
            f.cyl("guide_cap", M["black"], lx, ly, -60.0, -54.0, 17.0)
    for ly in (ly0 + 60.0, ly1 - 60.0):
        f.box("cleat", M["steel"], lx_c + hw - 18.0, ly, -107.5, 26.0, 6.0, 5.0)
        f.box("cleat", M["steel"], lx_c - hw + 18.0, ly, -107.5, 26.0, 6.0, 5.0)
    for sy in (-27.0, 27.0):     # swim ladder on the west face: two rails against the float, open rungs
        f.box("float_ladder", M["steel"], lx_c - hw - 1.5, (ly0 + ly1) / 2.0 + sy, -169.0, 3.0, 4.0, 118.0)
    for i in range(5):
        f.box("ladder_rung", M["steel"], lx_c - hw - 1.5, (ly0 + ly1) / 2.0, -225.0 + i * 21.0, 3.0, 50.0, 2.5)
    count("landing_floats")
    if tender:
        tender_boat(f, M, lx_c + hw + 300.0, (ly0 + ly1) / 2.0, -90.0)
        f.box("boarding_plank", M["deck"], lx_c + hw + 95.0, (ly0 + ly1) / 2.0, -108.0, 190.0, 44.0, 4.0)


def tender_boat(f, M, cx, cy, yaw):
    """A small open tender, bow +x, floating at the landing (inside the checked box)."""
    g = f.sub(cx, cy, yaw)
    g.box("tender_hull", M["white"], 0.0, 0.0, -128.0, 600.0, 220.0, 62.0)
    g.box("tender_sheer", M["steel"], 0.0, 0.0, -94.0, 604.0, 224.0, 8.0)
    g.box("tender_deck", M["stone"], 0.0, 0.0, -89.0, 560.0, 196.0, 6.0)
    g.box("tender_gunwale", M["steel"], 0.0, -105.0, -84.0, 560.0, 6.0, 12.0)
    g.box("tender_gunwale", M["steel"], 0.0, 105.0, -84.0, 560.0, 6.0, 12.0)
    for s in (-1.0, 1.0):     # angled bow panels meeting at a stem instead of a square bow block
        g.box("tender_bowpanel", M["white"], 305.0, s * 60.0, -100.0, 165.0, 5.0, 46.0, yaw=-s * 42.0)
    g.box("tender_stem", M["white"], 345.0, 0.0, -102.0, 50.0, 16.0, 50.0)
    g.box("tender_bowcleat", M["steel"], 285.0, 0.0, -92.0, 20.0, 5.0, 4.0)
    g.box("tender_console", M["black"], 60.0, 0.0, -60.0, 100.0, 120.0, 60.0)
    g.box("glass_screen", M["glass"], 110.0, 0.0, -20.0, 4.0, 116.0, 36.0, pitch=18.0)
    g.slab("tender_bench", M["cushion"], -260.0, -160.0, -80.0, 80.0, -86.0, -64.0)
    g.slab("tender_bench", M["cushion"], -60.0, 20.0, -80.0, 80.0, -86.0, -64.0)
    g.box("tender_motor", M["hull"], -320.0, 0.0, -120.0, 44.0, 46.0, 70.0)
    g.box("tender_skeg", M["hull"], -334.0, 0.0, -160.0, 12.0, 10.0, 40.0)
    for ly in (-112.0, 112.0):
        g.cyl("tender_fender", M["fender"], 150.0, ly, -110.0, -70.0, 9.0)
    for s in (-1.0, 1.0):     # side grab rails on stanchions (the old centre rail ran through the console)
        for px in (-200.0, 0.0, 200.0):
            g.cyl("tender_rail_post", M["steel"], px, s * 92.0, -86.0, -68.0, 1.2)
        g.box("tender_rail", M["steel"], 0.0, s * 92.0, -66.0, 520.0, 2.5, 2.5)
    count("tenders")


# ------------------------------------------------------------------ the kitchen bar
def kitchen_bar(f, M, tag):
    """Glass-walled kitchen bar on a raised plinth: open bar front, lit back bar, hood, pendants."""
    # plinth 8 cm proud of the deck (never coplanar with it)
    f.slab("bar_plinth", M["stone"], 660.0, 1400.0, -450.0, 450.0, 0.0, 8.0)
    # pavilion frame: corner and mid posts
    for lx in (660.0, 1390.0):
        for ly in (-440.0, 440.0):
            f.box("bar_post", M["steel"], lx, ly, 165.0, 8.0, 8.0, 314.0)
    for ly in (-440.0, 440.0):
        f.box("bar_beam", M["steel"], 1025.0, ly, 326.5, 720.0, 8.0, 9.0)
    for lx in (660.0, 1390.0):
        f.box("bar_beam", M["steel"], lx, 0.0, 326.5, 8.0, 880.0, 9.0)
    # glass on the three closed sides (the west face stays open over the bar)
    glass_wall(f, M, (660.0, 440.0), (1390.0, 440.0), 8.0, 322.0)
    glass_wall(f, M, (660.0, -440.0), (1390.0, -440.0), 8.0, 322.0)
    glass_wall(f, M, (1390.0, -440.0), (1390.0, 440.0), 8.0, 322.0)
    # roof with a deep overhang over the stools and a warm lit edge
    f.slab("bar_roof", M["white"], 600.0, 1450.0, -500.0, 500.0, 334.0, 346.0)
    f.slab("bar_roof_soffit", M["canvas"], 608.0, 1442.0, -492.0, 492.0, 331.0, 334.0)
    f.box("bar_roof_led", M["led"], 604.0, 0.0, 332.5, 1.4, 960.0, 3.0)
    for ly in (-360.0, 0.0, 360.0):
        f.box("roof_rib", M["steel"], 1025.0, ly, 329.0, 820.0, 6.0, 4.0)
    # interior floor tile band (8..10)
    f.slab("bar_floor", M["marble"], 662.0, 1390.0, -438.0, 438.0, 8.0, 10.0)
    # front bar counter, top, nosing, reveal, foot rail, LED (customer side is west, x < the front)
    f.box("bar_front", M["granite"], 730.0, 0.0, 59.5, 90.0, 720.0, 99.0)
    f.box("bar_top", M["marble"], 730.0, 0.0, 112.0, 120.0, 780.0, 6.0)
    f.box("bar_nosing", M["marble"], 674.0, 0.0, 107.0, 8.0, 790.0, 4.0)
    for ly in range(-330, 331, 45):
        f.box("bar_reveal", M["steel"], 684.0, float(ly), 58.0, 2.0, 3.0, 96.0)
    f.box("bar_footrail", M["steel"], 683.0, 0.0, 26.0, 3.0, 700.0, 3.0)
    for ly in range(-300, 301, 150):
        f.box("bar_footrail_bracket", M["steel"], 682.0, float(ly), 26.0, 7.0, 3.0, 3.0)
    f.box("bar_led", M["led"], 684.3, 0.0, 104.0, 1.4, 700.0, 1.8)
    # back bar: cabinet, top, shelves, mirror, bottles
    f.box("back_bar", M["granite"], 1240.0, 0.0, 58.0, 120.0, 700.0, 96.0)
    f.box("back_top", M["marble"], 1240.0, 0.0, 109.0, 140.0, 720.0, 6.0)
    for ly in (-350.0, 350.0):
        f.box("back_shelf_post", M["steel"], 1240.0, ly, 196.0, 5.0, 5.0, 168.0)
    for z in (150.0, 196.0):
        f.slab("back_shelf", M["glass"], 1226.0, 1254.0, -350.0, 350.0, z, z + 3.0)
    f.box("mirror_back", M["mirror"], 1255.0, 0.0, 175.0, 2.0, 660.0, 120.0)
    ys = [float(v) for v in range(-320, 321, 40)]
    bottle_row(f, M, 153.0, [(1240.0, y) for y in ys], 1)
    bottle_row(f, M, 199.0, [(1240.0, y) for y in ys], 2)
    # undercounter fridges and dishwasher front, with handles
    for ly in (-250.0, 0.0, 250.0):
        f.box("fridge_front", M["steel"], 1178.5, ly, 56.0, 3.0, 200.0, 92.0)
        f.box("fridge_handle", M["black"], 1175.5, ly, 80.0, 3.0, 80.0, 3.0)
    # cook line and hood
    f.box("range", M["black"], 1050.0, 0.0, 36.0, 200.0, 300.0, 52.0)
    f.box("range_top", M["steel"], 1050.0, 0.0, 64.0, 210.0, 310.0, 4.0)
    for ly in (-100.0, 0.0, 100.0):
        f.cyl("burner", M["black"], 1050.0, ly, 66.0, 68.0, 24.0)
    f.box("hood", M["steel"], 1050.0, 0.0, 240.0, 220.0, 340.0, 60.0)
    f.box("hood_lip", M["steel"], 1050.0, 0.0, 208.0, 240.0, 360.0, 8.0)
    f.box("hood_flue", M["steel"], 1050.0, 0.0, 300.5, 80.0, 80.0, 61.0)
    # pendants over the bar: the SM_f9_pendant kit mesh (pivot at the ceiling) or cord, shade and bulb
    for ly in (-230.0, 0.0, 230.0):
        if "pendant" in KIT:
            f.mesh("pendant", KIT["pendant"], None, 730.0, ly, 331.0)
            count("kit_pendant")
        else:
            f.rod("pendant_wire", M["black"], (730.0, ly, 331.0), (730.0, ly, 251.0), 1.2)
            f.ell("pendant_shade", M["steel"], 730.0, ly, 246.0, 13.0, 13.0, 5.0)
            f.ell("bulb_pendant", M["bulb"], 730.0, ly, 238.0, 5.0, 5.0, 4.0)
    # stools at the open front, with a glass on the counter at each
    for i, ly in enumerate((-240.0, -80.0, 80.0, 240.0)):
        bar_stool(f, M, 635.0, ly)
        glass_on(f, M, 700.0, ly, 115.0, "wine" if i % 2 else "rocks", yaw=float(i * 53))
    # menu board on the east glass
    f.box("menu_board", M["sign"], 1388.0, 0.0, 210.0, 3.0, 300.0, 80.0)
    f.text(f"{tag}_menu", "RAW BAR  /  GRILL  /  COLD PLATES", 1385.0, 0.0, 210.0, 180.0, 9.0, WHITE_TEXT)
    LIGHT_Q.append((f"bar_{tag}", f.w(1025.0, 0.0)[0], f.w(1025.0, 0.0)[1], DECK + 250.0, 700.0, 1200.0))
    count("kitchen_bars")


def bar_kiosk(f, M, tag):
    """A small glass-fronted bar kiosk for the cove deck."""
    f.slab("kiosk_plinth", M["stone"], 350.0, 850.0, -250.0, 250.0, 0.0, 8.0)
    for lx in (360.0, 840.0):
        for ly in (-240.0, 240.0):
            f.box("kiosk_post", M["steel"], lx, ly, 144.0, 7.0, 7.0, 272.0)
    glass_wall(f, M, (360.0, 240.0), (840.0, 240.0), 8.0, 280.0)
    glass_wall(f, M, (360.0, -240.0), (840.0, -240.0), 8.0, 280.0)
    glass_wall(f, M, (840.0, -240.0), (840.0, 240.0), 8.0, 280.0)
    f.slab("kiosk_roof", M["white"], 320.0, 880.0, -280.0, 280.0, 280.0, 292.0)
    f.box("kiosk_roof_led", M["led"], 324.0, 0.0, 279.2, 1.4, 540.0, 1.6)
    f.box("kiosk_counter", M["granite"], 410.0, 0.0, 57.0, 70.0, 420.0, 98.0)
    f.box("kiosk_top", M["marble"], 410.0, 0.0, 109.0, 100.0, 460.0, 6.0)
    f.box("kiosk_led", M["led"], 374.4, 0.0, 103.0, 1.2, 410.0, 1.8)
    f.box("kiosk_back", M["granite"], 790.0, 0.0, 57.0, 80.0, 420.0, 98.0)
    f.box("kiosk_back_top", M["marble"], 790.0, 0.0, 109.0, 100.0, 440.0, 6.0)
    for ly in (-200.0, 200.0):
        f.box("kiosk_shelf_post", M["steel"], 790.0, ly, 158.5, 5.0, 5.0, 93.0)
    for z in (140.0, 178.0):
        f.slab("kiosk_shelf", M["glass"], 776.0, 804.0, -200.0, 200.0, z, z + 3.0)
    ys = [float(v) for v in range(-180, 181, 40)]
    bottle_row(f, M, 143.0, [(790.0, y) for y in ys], 1)
    bottle_row(f, M, 181.0, [(790.0, y) for y in ys], 2)
    for ly in (-130.0, 130.0):
        if "pendant" in KIT:
            f.mesh("pendant", KIT["pendant"], None, 410.0, ly, 280.0)
            count("kit_pendant")
        else:
            f.rod("pendant_wire", M["black"], (410.0, ly, 280.0), (410.0, ly, 205.0), 1.2)
            f.ell("pendant_shade", M["steel"], 410.0, ly, 200.0, 13.0, 13.0, 5.0)
            f.ell("bulb_pendant", M["bulb"], 410.0, ly, 192.0, 5.0, 5.0, 4.0)
    for i, ly in enumerate((-130.0, 0.0, 130.0)):
        bar_stool(f, M, 320.0, ly)
        glass_on(f, M, 385.0, ly, 112.0, "rocks" if i % 2 else "wine", yaw=float(i * 71))
    LIGHT_Q.append((f"kiosk_{tag}", f.w(600.0, 0.0)[0], f.w(600.0, 0.0)[1], DECK + 240.0, 500.0, 900.0))
    count("bar_kiosks")


# ------------------------------------------------------------------ the two decks
def build_deck_a(b, M, x, y, yaw):
    f = Frame(b, x, y, DECK, yaw)
    lx0, lx1, ly0, ly1 = -1500.0, 1500.0, -900.0, 900.0
    deck_floor(f, M, lx0, lx1, ly0, ly1)
    deck_piles(f, M, lx0, lx1, ly0, ly1)
    deck_rails(f, M, lx0, lx1, ly0, ly1, gaps=(("s", -300.0, 500.0),))
    # tables fill the west half; the kitchen bar owns the east
    for lx in (-1250.0, -820.0, -390.0):
        for i, ly in enumerate((-560.0, 0.0, 560.0)):
            table_set(f, M, lx, ly, seats=4 if (i == 1 and lx == -820.0) else 2)
    # waterside bench pair on the west edge, facing in
    bench(f, M, -1420.0, -420.0, 0.0)
    bench(f, M, -1420.0, 420.0, 0.0)
    # kitchen bar
    kitchen_bar(f, M, "a")
    # planters along the north and south edges
    for lx in (-1100.0, -500.0, 150.0):
        planter_box(f, M, lx, 760.0, 260.0, f"a north {lx:.0f}")
        planter_box(f, M, lx, -760.0, 260.0, f"a south {lx:.0f}")
    for ly in (-450.0, 450.0):
        planter_box(f, M, 1430.0, ly, 240.0, f"a east {ly:.0f}")
    # lantern posts and festoon strands
    posts = ((-1440.0, -840.0), (1440.0, -840.0), (-1440.0, 840.0), (1440.0, 840.0),
             (-700.0, -840.0), (-700.0, 840.0), (700.0, -840.0), (700.0, 840.0))
    for lx, ly in posts:
        lantern_post(f, M, lx, ly)
    strand(b, M, f, (-1440.0, -840.0), (-700.0, -840.0), top=230.0)
    strand(b, M, f, (-700.0, -840.0), (700.0, -840.0), top=230.0)
    strand(b, M, f, (700.0, -840.0), (1440.0, -840.0), top=230.0)
    strand(b, M, f, (-1440.0, 840.0), (1440.0, 840.0), top=230.0)
    # name sign at the stair head, facing out over the water
    name_sign(f, M, 700.0, -880.0, -90.0, "SALT & STILT", "a", w=420.0)
    # stair + landing + tender
    stair_down(f, M, 100.0, -900.0, -1.0, width=760.0)
    landing_float(f, M, 100.0, -1560.0, -1060.0, width=900.0, tender=True)
    # warm lights
    px, py = f.w(-500.0, 0.0)
    LIGHT_Q.append(("dining_a", px, py, DECK + 320.0, 1000.0, 1800.0))
    px, py = f.w(0.0, -1300.0)
    LIGHT_Q.append(("landing_a", px, py, WZ + 260.0, 450.0, 800.0))


def build_deck_b(b, M, x, y, yaw):
    f = Frame(b, x, y, DECK, yaw)
    lx0, lx1, ly0, ly1 = -900.0, 900.0, -600.0, 600.0
    deck_floor(f, M, lx0, lx1, ly0, ly1)
    deck_piles(f, M, lx0, lx1, ly0, ly1, step=400.0)
    deck_rails(f, M, lx0, lx1, ly0, ly1, gaps=(("n", -200.0, 400.0),))
    table_set(f, M, -620.0, -300.0, seats=2)
    table_set(f, M, -620.0, 200.0, seats=2)
    table_set(f, M, -200.0, -60.0, seats=4)
    lounge_chair(f, M, -700.0, 420.0, -90.0)
    lounge_chair(f, M, -500.0, 420.0, -90.0)
    # photoreal pass move: the side table stood behind the loungers' backs at (-600, 500);
    # between them at (-600, 420) it serves both chairs
    log("deck B: side table moved from (-600, 500) to (-600, 420), between the lounge chairs")
    side_table(f, M, -600.0, 420.0)
    bar_kiosk(f, M, "b")
    for lx in (-820.0, 0.0):
        planter_box(f, M, lx, -460.0, 220.0, f"b south {lx:.0f}")
    planter_box(f, M, 820.0, -420.0, 200.0, "b east")
    for lx, ly in ((-860.0, -560.0), (860.0, -560.0), (-860.0, 560.0), (440.0, 560.0)):
        lantern_post(f, M, lx, ly, h=210.0)
    strand(b, M, f, (-860.0, 560.0), (440.0, 560.0), top=210.0)
    strand(b, M, f, (-860.0, -560.0), (860.0, -560.0), top=210.0)
    name_sign(f, M, 650.0, 500.0, 90.0, "COVE & CURRENT", "b", w=380.0)
    stair_down(f, M, 100.0, 600.0, 1.0, width=600.0)
    landing_float(f, M, 100.0, 760.0, 1160.0, width=760.0, tender=False)
    px, py = f.w(-200.0, 0.0)
    LIGHT_Q.append(("dining_b", px, py, DECK + 300.0, 800.0, 1500.0))


# ------------------------------------------------------------------ site selection
def rects_overlap(a, b, pad=0.0):
    return not (a[1] + pad < b[0] or b[1] + pad < a[0] or a[3] + pad < b[2] or b[3] + pad < a[2])


# hard exclusion rectangles for the neighbouring jobs (belt and braces on top of Clearance)
EXCL = (
    ("city_marina", 6400.0, 17500.0, 5500.0, 11900.0),
    ("par_island_clubs", 13000.0, 23000.0, -7000.0, 5200.0),
    ("par_party_barges", 19000.0, 23500.0, -8500.0, 6500.0),
    ("bay boats / west piers", 6500.0, 12000.0, -6000.0, 3000.0),
    ("boat 13000,3500", 11500.0, 14500.0, 2000.0, 5000.0),
    ("boat 16500,-2500", 15000.0, 18000.0, -4000.0, -1000.0),
    ("boat 19000,11000", 17500.0, 20500.0, 9500.0, 12500.0),
    ("port_entry search", 12000.0, 22000.0, 14000.0, 30000.0),
    ("far-shore peninsula E", 24000.0, 40000.0, -10000.0, 12000.0),
    ("far-shore peninsula N", -4000.0, 9000.0, 24000.0, 40000.0),
    ("par_boardwalk pier", 6400.0, 14000.0, 800.0, 5000.0),
)


def aabb_world(x, y, yaw, lx0, lx1, ly0, ly1):
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    pts = [(x + c * lx - s * ly, y + s * lx + c * ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts),
            min(p[1] for p in pts), max(p[1] for p in pts))


def rect_pts(x, y, yaw, lx0, lx1, ly0, ly1):
    """Perimeter + centre sample points of the real (rotated) footprint, not its AABB."""
    r = math.radians(yaw)
    c, s = math.cos(r), math.sin(r)
    out = []
    for lx in (lx0, (lx0 + lx1) / 2.0, lx1):
        for ly in (ly0, (ly0 + ly1) / 2.0, ly1):
            out.append((x + c * lx - s * ly, y + s * lx + c * ly))
    return out


def over_water(x, y):
    for r in (WATER_A, WATER_B):
        if r[0] <= x <= r[1] and r[2] <= y <= r[3]:
            return True
    return False


def in_ship_lane(x, y):
    r = math.hypot(x, y)
    if r < SHIP_REFUSE_R:
        return False
    d = abs(math.degrees(math.atan2(y, x)) - SHIP_HEADING)
    d = min(d, 360.0 - d)
    return d <= SHIP_HALF + SHIP_FALLOFF + 10.0


def site_ok(clear, what, x, y, yaw, lx0, lx1, ly0, ly1):
    rect = aabb_world(x, y, yaw, lx0, lx1, ly0, ly1)
    for (px, py) in rect_pts(x, y, yaw, lx0, lx1, ly0, ly1):
        if not over_water(px, py):
            log(f"skip {what} at ({x:.0f},{y:.0f}) yaw {yaw:.0f}: not over bay water at ({px:.0f},{py:.0f})")
            return False
        why = RWK.rw_keepout_why(px, py)
        if why:
            log(f"skip {what} at ({x:.0f},{y:.0f}) yaw {yaw:.0f}: River Walk keep-out "
                f"({'+'.join(why)}) at ({px:.0f},{py:.0f})")
            return False
        if in_ship_lane(px, py):
            log(f"skip {what} at ({x:.0f},{y:.0f}) yaw {yaw:.0f}: ship channel at ({px:.0f},{py:.0f})")
            return False
        gz = clear.ground(px, py, WZ + 400.0)
        if gz is not None and gz > WZ + 60.0:
            log(f"skip {what} at ({x:.0f},{y:.0f}) yaw {yaw:.0f}: ground {gz:.0f} stands above the water "
                f"at ({px:.0f},{py:.0f})")
            return False
    for name, ex0, ex1, ey0, ey1 in EXCL:
        if rects_overlap(rect, (ex0, ex1, ey0, ey1)):
            log(f"skip {what} at ({x:.0f},{y:.0f}) yaw {yaw:.0f}: touches {name}")
            return False
    if not clear.is_clear(rect[0], rect[1], rect[2], rect[3], WZ - 1200.0, DECK + 600.0,
                          margin=MARGIN, what=f"{what} at ({x:.0f},{y:.0f}) yaw {yaw:.0f}"):
        return False
    clear.claim(rect[0], rect[1], rect[2], rect[3], WZ - 1200.0, DECK + 600.0)
    return True


A_CANDS = (
    (25500.0, 22500.0, -28.0),
    (22500.0, 23500.0, -28.0),
    (26500.0, 19500.0, -20.0),
    (24500.0, 26000.0, -35.0),
    (20500.0, 27000.0, -15.0),
)
B_CANDS = (
    (2500.0, 9500.0, 12.0),
    (700.0, 10500.0, 12.0),
    (4300.0, 11500.0, 4.0),
    (1000.0, 7500.0, 22.0),
    (4500.0, 8200.0, 0.0),
)


def clean_old():
    mine = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in mine:
        ea.destroy_actor(a)
    return len(mine)


def main():
    # materials and kit meshes load first: if anything fails to load or make, the run aborts
    # with the previous run's decks still standing
    M = build_materials()
    load_kit()
    n_old = clean_old()
    log(f"destroyed {n_old} {P}* actors (earlier run); nothing else touched")
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)
    b = Batch()
    built = []

    for (x, y, yaw) in A_CANDS:
        if site_ok(clear, "deck A (SALT & STILT)", x, y, yaw, -1600.0, 1600.0, -1700.0, 1000.0):
            gz = clear.ground(x, y, WZ + 400.0)
            log(f"deck A site ({x:.0f},{y:.0f}) yaw {yaw:.0f}: ground trace {gz} (water surface {WZ:.0f})")
            build_deck_a(b, M, x, y, yaw)
            built.append("A")
            break
    if "A" not in built:
        log("deck A not built: no candidate site was clear")
    for (x, y, yaw) in B_CANDS:
        if site_ok(clear, "deck B (COVE & CURRENT)", x, y, yaw, -1000.0, 1000.0, -700.0, 1500.0):
            gz = clear.ground(x, y, WZ + 400.0)
            log(f"deck B site ({x:.0f},{y:.0f}) yaw {yaw:.0f}: ground trace {gz} (water surface {WZ:.0f})")
            build_deck_b(b, M, x, y, yaw)
            built.append("B")
            break
    if "B" not in built:
        log("deck B not built: no candidate site was clear")

    b.flush()
    spawn_texts()
    spawn_lights()
    log(f"built {len(built)} of 2 dining decks: {', '.join(built) or 'none'}; skipped {2 - len(built)}")
    for k in sorted(STAT):
        log(f"stat {k}: {STAT[k]}")
    log("nothing hidden, nothing moved, nothing removed except the previous run's pwdx_* actors")


try:
    _base = os.path.splitext(__file__)[0]
except NameError:
    _base = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()),
                         "Scripts", "par_overwater_dining")

try:
    main()
except Exception:  # noqa: BLE001
    L.append("ERROR:\n" + traceback.format_exc())
    print("[pwdx] ERROR\n" + traceback.format_exc())
    raise
finally:
    with open(_base + ".txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
