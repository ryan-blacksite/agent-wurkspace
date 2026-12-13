"""hang_neon: job 269 of the office swarm. Neon District hangouts (add-only).

SWARM.md job 269, word for word:
"Neon District: rooftop lounges, canal-side bars, club terraces round the globe."

Ryan (Dec 13): "We need to remember this needs to be utopia. Tons of places to hang out like clubs, bars,
pubs, lounges rooftop views ... all loaded with places to hang out and enjoy the ambiance of that place while
talking to others."

What it builds (label prefix hnex_, folder City/Hangout/Neon, new materials only in
/Game/City/Hangout/Neon): eight gathering places on the east pad (bay_slab_e, x 24000..40000, y -10000..12000),
read at run time from job 42's bayx_east_blocks.json, never copied:
- Four canal-side bars, one on each canal promenade (both banks, both sides of Lumen Avenue): a stone deck, a
  bar counter with stools, a lit back bar with bottles, lounge and dining seating, a black-steel pergola with
  string lights, palms and shrubs in stone planters, a fire pit, a glass wind screen on the canal side, and a lit
  invented-name sign. Names: TEAL CURRENT, PINK TIDE, GLOWTIDE DECK, NEON DRIFT.
- Two club terraces round the globe on the NE (globe) block, clear of job 69's plaza circle: open-air terraces
  with a DJ booth, lounge sofas, bar tables and stools, lantern posts, planting and lit signs facing the globe
  and the canal. Names: ORRERY OVERLOOK, MERIDIAN COURT.
- Two rooftop lounges on flat bxet_ roofs at least 14 m over the lot (the podium catwalk terraces), found by a
  downward trace the way city_rooftops.py does, 4 m clear of roof plant: a deck lounge with sofas, a bar, a
  pergola, planters, a glass rail and a lit sign with the skyline view. Names: SKYLINE TEAL, PINK HORIZON.
Every place seats people to sit and talk: lounge sofas, bar stools, dining tables, a bar with a lit back bar,
warm light (string lights, lanterns, fire pits), shade (pergolas, umbrellas), planting (palms, shrubs), glass
rails on edges over 1 m, and a lit name sign. Neon-district look: white steel, dark metal, glass, teal and pink
neon, warm bulbs; no browns, no people, no real brands.

Rules kept:
- Additions only. Destroys only its own hnex_* actors at the start. Removes, hides, moves nothing else.
- Every footprint is checked first with city_clear.Clearance(own_prefix="hnex_", allow_water=True) (the whole
  pad sits inside city_clear's coarse bay-water rectangle) and claimed after; blocked spots are skipped and
  logged. Nothing goes in the canal corridor (y -1000..1000), on streets, crossings or the globe plaza.
- Promenades keep at least 3 m of clear walking width; rooftop spots keep 4 m from roof plant and stairs.
- Ground-following: every place stands on clear.ground(x, y); a spot with no ground is skipped and logged.
- Repeated parts are instanced: one actor per part and material. No light actors with shadows.

Photoreal pass (job 474, pass_hang_neon) over this script, same prefix hnex_, same folder, same eight
places at the same centres (one planter shuffle, logged below; no place moved):
- P1 bug fix: every Batch call passes (label, material, ...) but the Batch methods took a material key
  first, so the first deck piece raised TypeError (float(material)) and nothing was ever built. Batch now
  takes the (label, material, ...) form the calls use, groups instances by (material, mesh, shadow),
  and gains seg() (a cylinder between two points, the night_ring2.py wire convention). The rooftop
  sign call also dropped its yaw argument (TypeError on the first roof), and the bar lounge sofa
  intersected the counter's east end; both fixed in place.
- P1 orientation fix: the piece builders face local +y (bar stools, glass screen and deck neon all sit at
  +ly), so a place's yaw is its view direction minus 90 degrees. The site yaws were the view directions
  themselves, turning every bar 90 degrees across the promenade (decks jutting 3 m into the canal band,
  MERIDIAN COURT's corner inside the globe plaza circle). Site/roof yaws now follow the builders, and
  every is_clear/claim box is the world bounding box of the rotated footprint.
- P2 detail, all inside the footprints already checked and claimed: planked decks with grooves,
  counter battens and an LED strip, back-bar shelf lights and bottle necks, chair backs on the dining
  and bar stools, sofa arms with the backrests seated on the bases and soft seat cushions, a framed DJ
  screen on end posts with turntables and speaker cones that protrude from the boxes, pergola side
  beams with rafters centred over the deck (they were centred at the side beams, hanging past the
  deck edge) and sagging cylinder wires with bulbs hung under them, planter rim frames with soil, uplights
  and dwarf palms/shrubs sized to their planters, a rimmed fire bowl with slab benches, glass-screen
  clamp posts, roof-rail mid rails and corner posts, and the missing fourth roof planter.
- Moves (plainly wrong, logged): the two west canal-bar planters shift east/north-south clear of the
  pergola corner posts and the back bar, and the two east canal-bar planters shift east clear of the
  fire-pit benches. Nothing else moves.

Run in the live editor (PC session only, after jobs 42, 43 and 69):
    py "Scripts/hang_neon.py"
Log: hang_neon.txt next to this script.
"""

import json
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402  (adds-only guard: every spot checked before anything is placed)

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()

P = "hnex_"
FOLDER = "City/Hangout/Neon"
ASSETS = "/Game/City/Hangout/Neon"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"
PALM = "/Game/Exterior/Props/SM_ext_palm"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_NEON = "/Game/City/Storefronts/M_SF_TextNeon"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
BLOCKS_JSON = os.path.join(HERE, "bayx_east_blocks.json")

# existing materials reused as-is (all on main)
BLACK = "/Game/City/StreetLife/M_Lifex_Black"
STEEL = "/Game/City/StreetLife/M_Lifex_BrushedSteel"
PLANTER = "/Game/City/StreetLife/M_Lifex_PlanterStone"
BULB = "/Game/City/StreetLife/M_Lifex_BulbWarm"
GLASS = "/Game/City/Storefronts/M_SF_Glass"

L = []
CNT = {}
SHRUB_OK = True       # cleared in run() if SM_ext_shrub is missing, so no empty shrub instances are queued


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    CNT[key] = CNT.get(key, 0) + n


def tf(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=1.0, sz=1.0):
    return unreal.Transform(unreal.Vector(float(x), float(y), float(z)),
                            unreal.Rotator(roll=float(roll), pitch=float(pitch), yaw=float(yaw)),
                            unreal.Vector(float(sx), float(sy), float(sz)))


def loc_xy(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


_sds = [None]


def ism_actor(label, sm, mats, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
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
    for i, m_ in enumerate(mats):
        if m_ is not None:
            comp.set_material(i, m_)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)  # root must match the static ISM, or PIE aborts
    for _m in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (material, mesh, shadow); each queue becomes one ISM actor. Sizes in cm.

    Every call passes (label, material, ...): the label is only a readability hint, instances group by
    the material object itself. (The pre-pass methods took a material key first while every call site
    passed a label and a material, so the first piece raised TypeError and nothing was built.)"""

    def __init__(self):
        self.q = {}
        self.mats = {}          # material path name -> material object (the queue keys)

    def _key(self, mat, mesh, shadow):
        if isinstance(mat, str):
            mat = M.get(mat)
        mk = None
        if mat is not None:
            mk = mat.get_path_name() if hasattr(mat, "get_path_name") else str(mat)
            self.mats[mk] = mat
        return (mk, mesh, bool(shadow))

    def add(self, mat, mesh, t, shadow=True):
        self.q.setdefault(self._key(mat, mesh, shadow), []).append(t)

    def box(self, name, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if sx < 0.1 or sy < 0.1 or sz < 0.1:
            return                                      # never a zero-size piece
        self.add(mat, CUBE, tf(x, y, z, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def obox(self, name, mat, x, y, z, yaw, lx, ly, lz, shadow=True, pitch=0.0):
        """A box centred at x, y, z: lx along its yaw direction, ly across it, lz up."""
        if lx < 0.1 or ly < 0.1 or lz < 0.1:
            return
        self.add(mat, CUBE, tf(x, y, z, yaw, pitch, 0.0, lx / 100.0, ly / 100.0, lz / 100.0), shadow)

    def cyl(self, name, mat, x, y, z0, z1, r, shadow=True):
        h = abs(z1 - z0)
        if h < 0.1 or r < 0.05:
            return
        self.add(mat, CYL, tf(x, y, (z0 + z1) / 2.0, 0.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def seg(self, name, mat, p0, p1, r, shadow=False):
        """A thin cylinder stretched between two world points (a festoon/string wire)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r <= 0.01:
            return
        # the engine cylinder's long axis is +z: pitch it by acos(dz/ln) so +z turns onto the segment
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self.add(mat, CYL, tf((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                              yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0), shadow)

    def sph(self, name, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self.add(mat, SPHERE, tf(x, y, z, yaw, 0.0, 0.0, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def cone(self, name, mat, x, y, z, r, h, yaw=0.0, shadow=True):
        if h < 0.1 or r < 0.05:
            return
        self.add(mat, CONE, tf(x, y, z, yaw, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0), shadow)

    def mesh(self, name, path, x, y, z, yaw=0.0, s=1.0, sz=None, shadow=True):
        self.add(None, path, tf(x, y, z, yaw, 0.0, 0.0, s, s, s if sz is None else sz), shadow)

    def flush(self):
        n = 0
        for (mk, mesh, shadow), ts in sorted(self.q.items(), key=lambda kv: (str(kv[0][0]), kv[0][1], kv[0][2])):
            short = mesh.split("/")[-1].replace("SM_", "")
            mname = "own"
            if mk is not None:
                mname = self.mats[mk].get_name() if hasattr(self.mats[mk], "get_name") else str(mk)
                for pre in ("M_Hnex_", "M_Lifex_", "M_SF_", "M_"):
                    if mname.startswith(pre):
                        mname = mname[len(pre):]
                        break
                mname = mname.lower()
            label = f"{mname}_{short}" + ("" if shadow else "_ns")
            ism_actor(label, mesh, [self.mats[mk]] if mk else [], ts, shadow)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        self.q = {}
        self.mats = {}


B = Batch()
M = {}

# ------------------------------------------------------------------ materials
NEW_MATS = {  # key: (asset name, rgb, roughness, metallic, emissive gain or None)
    "deck": ("M_Hnex_Deck", (0.42, 0.42, 0.43), 0.70, 0.0, None),
    "deck_b": ("M_Hnex_DeckB", (0.33, 0.33, 0.34), 0.75, 0.0, None),
    "deck_edge": ("M_Hnex_DeckEdge", (0.16, 0.16, 0.17), 0.50, 0.2, None),
    "white": ("M_Hnex_White", (0.82, 0.83, 0.82), 0.35, 0.1, None),
    "teal": ("M_Hnex_NeonTeal", (0.0, 0.95, 0.85), 0.4, 0.0, 9.0),
    "pink": ("M_Hnex_NeonPink", (1.0, 0.10, 0.55), 0.4, 0.0, 9.0),
    "violet": ("M_Hnex_NeonViolet", (0.55, 0.25, 1.0), 0.4, 0.0, 7.0),
    "lamp": ("M_Hnex_Lamp", (1.0, 0.80, 0.58), 0.4, 0.0, 6.0),
    "fire": ("M_Hnex_Fire", (1.0, 0.45, 0.10), 0.5, 0.0, 5.0),
    "fabric_a": ("M_Hnex_FabricTeal", (0.05, 0.28, 0.30), 0.90, 0.0, None),
    "fabric_b": ("M_Hnex_FabricPink", (0.38, 0.06, 0.20), 0.90, 0.0, None),
    "fabric_c": ("M_Hnex_FabricGrey", (0.30, 0.31, 0.33), 0.90, 0.0, None),
    "bottle_g": ("M_Hnex_BottleGreen", (0.08, 0.38, 0.14), 0.15, 0.0, 0.9),
    "bottle_a": ("M_Hnex_BottleAmber", (0.85, 0.45, 0.10), 0.15, 0.0, 0.9),
}


def make_mat(name, rgb, rough, metal, emit):
    path = f"{ASSETS}/{name}"
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError(f"could not create material {path}")
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log(f"  note: {name}: used_with_instanced_static_meshes not set ({e})")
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


def load_materials():
    for key, path in (("black", BLACK), ("steel", STEEL), ("planter", PLANTER),
                      ("bulb", BULB), ("glass", GLASS),
                      ("tabletop", "/Game/City/StreetLife/M_Lifex_TableTop"),
                      ("soil", "/Game/City/StreetLife/M_Lifex_Soil"),
                      ("wiremat", "/Game/City/StreetLife/M_Lifex_Wire")):
        a = unreal.load_asset(path)
        if a is None:
            raise RuntimeError(f"missing existing material (all should be on main): {path}")
        M[key] = a
    for key, (name, rgb, rough, metal, emit) in NEW_MATS.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log(f"materials: {len(M)} ready")


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, color=(255, 190, 130)):
    lamp = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = lamp.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(cd))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    c.set_editor_property("cast_shadows", False)
    lamp.set_actor_label(P + label)
    lamp.set_folder_path(FOLDER + "/Lights")
    count("lights")
    return lamp


_TEXT = [None]


def text_at(label, text, x, y, z, yaw, size, color=(180, 255, 245)):
    """A lit TextRender (its own actor); it reads from the side its +x faces."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    c = a.text_render
    try:
        c.set_editor_property("text", text)
    except Exception:  # noqa: BLE001
        c.set_text(text)
    c.set_editor_property("world_size", float(size))
    c.set_editor_property("text_render_color", unreal.Color(r=color[0], g=color[1], b=color[2], a=255))
    try:
        c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
        c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    except Exception as e:  # noqa: BLE001
        log(f"  text alignment not set for {label}: {e}")
    if _TEXT[0] is None:
        _TEXT[0] = unreal.load_asset(TEXT_NEON) or unreal.load_asset(TEXT_MAT)
        if _TEXT[0] is None:
            log("  text materials missing: signs use the default text material")
    if _TEXT[0] is not None:
        c.set_editor_property("text_material", _TEXT[0])
    try:
        c.set_editor_property("cast_shadow", False)
    except Exception:  # noqa: BLE001
        pass
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    count("signs")
    return a


# ------------------------------------------------------------------ the plan (all from bayx_east_blocks.json)
def load_blocks():
    if not os.path.exists(BLOCKS_JSON):
        raise RuntimeError("bayx_east_blocks.json is missing: job 42 (bayx_east_streets) must be merged and run first")
    with open(BLOCKS_JSON, encoding="utf-8") as f:
        return json.load(f)


# A place: (name, sign text, neon key, fabric key, kind, cx, cy, yaw, w, d).
# The builders face local +y (stools, glass screen and the deck's neon strip all sit at +ly), so yaw
# here is the view direction minus 90 degrees: north canal bars face south to the canal (view -90,
# yaw 180), south canal bars face north (view +90, yaw 0), globe terraces face south (yaw 180).
# (The pre-pass yaws were the view directions themselves, turning every place 90 degrees across the
# promenade.) Canal bars sit on the promenade strips (|y| 1000..2000) and keep 3 m of walk canal-side.
SITES = [
    ("canal_nw", "TEAL CURRENT", "teal", "fabric_a", "bar", 27650.0, 1600.0, 180.0, 1800.0, 600.0),
    ("canal_sw", "PINK TIDE", "pink", "fabric_b", "bar", 27650.0, -1600.0, 0.0, 1800.0, 600.0),
    ("canal_ne", "GLOWTIDE DECK", "teal", "fabric_c", "bar", 36100.0, 1600.0, 180.0, 1800.0, 600.0),
    ("canal_se", "NEON DRIFT", "violet", "fabric_a", "bar", 36100.0, -1600.0, 0.0, 1800.0, 600.0),
    ("terrace_globe_w", "ORRERY OVERLOOK", "pink", "fabric_b", "terrace", 34300.0, 9200.0, 180.0, 1600.0, 1000.0),
    ("terrace_globe_e", "MERIDIAN COURT", "teal", "fabric_c", "terrace", 37600.0, 9100.0, 180.0, 1600.0, 1000.0),
]

# job 69's globe plaza must stay clear: the NE (globe) block's plaza circle (centre, radius),
# recomputed here the way neon_globe.site() does (canal side, plaza r 3200 set 100 inside the line).
GLOBE_R = 3200.0


def globe_plaza(blocks):
    """The NE block's plaza circle (centre x, y), recomputed here the way neon_globe.site() does."""
    b = next((b for b in blocks if b["name"] == "NE"), None)
    if b is None:
        raise RuntimeError("bayx_east_blocks.json has no NE block: cannot keep clear of the globe plaza")
    cx, cy = (b["x0"] + b["x1"]) / 2.0, (b["y0"] + b["y1"]) / 2.0
    side = next((s for s, v in b.get("faces", {}).items() if v == "canal_promenade"), "S")
    d = GLOBE_R + 100.0
    if side == "S":
        cy = b["y0"] + d
    elif side == "N":
        cy = b["y1"] - d
    elif side == "W":
        cx = b["x0"] + d
    else:
        cx = b["x1"] - d
    return cx, cy


def rect_hits_circle(x0, x1, y0, y1, cx, cy, r):
    return math.hypot(min(max(cx, x0), x1) - cx, min(max(cy, y0), y1) - cy) < r


def world_bbox(cx, cy, yaw, w, d):
    """(x0, x1, y0, y1) of a w x d footprint centred at cx, cy and turned by yaw.

    Clearance checks and claims must cover the rotated footprint, not an axis-aligned guess:
    at yaw 180 a w x d box and a d x w box are different ground."""
    r = math.radians(yaw)
    ex = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    ey = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - ex, cx + ex, cy - ey, cy + ey


# ------------------------------------------------------------------ piece builders (local frame: x along the place, y across, z up from deck top)
def deck(B_, cx, cy, z, yaw, w, d, neon):
    hw, hd = w / 2.0, d / 2.0
    B_.obox("deck_edge", M["deck_edge"], cx, cy, z + 0.5, yaw, w + 12.0, d + 12.0, 5.0)
    # planked top: boards run along the place's length with 3 cm grooves down to the dark edge slab,
    # alternating two greys so the deck reads as decking at eye level, not one flat slab
    n = max(1, int(d // 62.0))
    pw = d / n
    for i in range(n):
        ly = -hd + pw * (i + 0.5)
        wx, wy = loc_xy(cx, cy, yaw, 0.0, ly)
        B_.obox("deck_plank", M["deck" if i % 2 == 0 else "deck_b"], wx, wy, z + 5.0, yaw, w, pw - 3.0, 6.0)
    # neon toe strip round three sides (open on the entry side); side strips stop short so no two
    # top faces share a plane at the corners
    for lx, ly, llx, lly in ((0.0, hd - 8.0, w - 6.0, 3.0), (-hw + 8.0, 0.0, 3.0, d - 22.0),
                             (hw - 8.0, 0.0, 3.0, d - 22.0)):
        wx, wy = loc_xy(cx, cy, yaw, lx, ly)
        B_.obox("deck_neon", M[neon], wx, wy, z + 8.5, yaw, llx, lly, 1.5, shadow=False)


def bar_unit(B_, cx, cy, z, yaw, neon, fabric):
    """A 6 m bar counter with stools, back bar with lit shelves and bottles."""
    B_.obox("bar_counter", M["black"], *loc_xy(cx, cy, yaw, 0.0, 0.0), z + 55.0, yaw, 600.0, 70.0, 110.0)
    B_.obox("bar_top", M["tabletop"], *loc_xy(cx, cy, yaw, 0.0, 0.0), z + 112.0, yaw, 620.0, 84.0, 4.0)
    # vertical battens on the counter front; the foot rail sits on their faces, and a neon LED strip
    # under the top's overhang lights the front without floating in front of the counter
    for k in range(12):
        wx, wy = loc_xy(cx, cy, yaw, -275.0 + k * 50.0, 37.0)
        B_.obox("bar_batten", M["steel"], wx, wy, z + 52.0, yaw, 6.0, 4.0, 104.0)
    lx_, ly_ = loc_xy(cx, cy, yaw, 0.0, 40.0)
    B_.obox("bar_led", M[neon], lx_, ly_, z + 109.0, yaw, 600.0, 3.0, 2.0, shadow=False)
    B_.obox("bar_foot", M["steel"], *loc_xy(cx, cy, yaw, 0.0, 42.0), z + 18.0, yaw, 560.0, 6.0, 6.0)
    # back bar: a thin back panel, shelves projecting toward the bar, bottles lit on each shelf
    bx, by = loc_xy(cx, cy, yaw, 0.0, -160.0)
    B_.obox("backbar", M["black"], bx, by, z + 110.0, yaw, 560.0, 12.0, 220.0)
    for i, sz in enumerate((70.0, 140.0, 210.0)):
        sx, sy = loc_xy(cx, cy, yaw, 0.0, -132.0)
        B_.obox("backbar_shelf", M["steel"], sx, sy, z + sz, yaw, 560.0, 56.0, 3.0)
        ex, ey = loc_xy(cx, cy, yaw, 0.0, -106.0)
        B_.obox("shelf_led", M["lamp"], ex, ey, z + sz - 2.5, yaw, 560.0, 3.0, 2.0, shadow=False)
        for k in range(9):
            lx = -240.0 + k * 60.0 + ((k * 7 + i * 3) % 5 - 2) * 2.0
            wx, wy = loc_xy(sx, sy, yaw, lx, 0.0)
            mat = "bottle_g" if (k + i) % 2 == 0 else "bottle_a"
            B_.cyl("bottle", M[mat], wx, wy, z + sz + 1.5, z + sz + 21.0, 6.5, shadow=False)
            B_.cyl("bottle_neck", M[mat], wx, wy, z + sz + 21.0, z + sz + 30.0, 2.3, shadow=False)
    # neon cap seated on the back panel's top face (it floated 2.5 cm above it before)
    B_.obox("backbar_neon", M[neon], bx, by, z + 221.5, yaw, 560.0, 14.0, 3.0, shadow=False)
    for k in range(5):
        wx, wy = loc_xy(cx, cy, yaw, -240.0 + k * 120.0, 95.0)
        B_.cyl("stool_base", M["steel"], wx, wy, z + 0.0, z + 2.5, 14.0)
        B_.cyl("stool_leg", M["steel"], wx, wy, z + 2.5, z + 72.0, 3.0)
        B_.cyl("stool_seat", M[fabric], wx, wy, z + 72.0, z + 80.0, 22.0)
        # low back pad on two posts at the seat's outer edge, facing the counter
        for px in (-13.0, 13.0):
            ex, ey = loc_xy(wx, wy, yaw, px, 16.0)
            B_.cyl("stool_back_post", M["steel"], ex, ey, z + 72.0, z + 100.0, 1.8)
        B_.obox("stool_back", M[fabric], *loc_xy(wx, wy, yaw, 0.0, 17.0), z + 100.0, yaw, 40.0, 5.0, 16.0)


def table_set(B_, cx, cy, z, yaw, lx, ly, fabric, umbrella=False):
    """A dining table with four chairs, or an umbrella over it."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B_.cyl("table_base", M["steel"], wx, wy, z + 0.0, z + 3.0, 26.0)
    B_.cyl("table_leg", M["steel"], wx, wy, z + 3.0, z + 72.0, 4.0)
    B_.cyl("table_apron", M["steel"], wx, wy, z + 66.0, z + 72.0, 44.0)
    B_.cyl("table_top", M["tabletop"], wx, wy, z + 72.0, z + 76.0, 55.0)
    for dx, dy in ((75.0, 0.0), (-75.0, 0.0), (0.0, 75.0), (0.0, -75.0)):
        sx, sy = loc_xy(wx, wy, yaw, dx, dy)
        B_.cyl("stool_base", M["steel"], sx, sy, z + 0.0, z + 2.5, 13.0)
        B_.cyl("stool_leg", M["steel"], sx, sy, z + 2.5, z + 60.0, 3.0)
        B_.cyl("stool_seat", M[fabric], sx, sy, z + 60.0, z + 67.0, 20.0)
        # chair back on the side away from the table: two posts and a pad square to the seat
        ux, uy = dx / 75.0, dy / 75.0
        tx, ty = -uy, ux
        for s in (-1.0, 1.0):
            px, py = loc_xy(sx, sy, yaw, ux * 17.0 + tx * s * 13.0, uy * 17.0 + ty * s * 13.0)
            B_.cyl("chair_back_post", M["steel"], px, py, z + 62.0, z + 92.0, 1.6)
        bx, by = loc_xy(sx, sy, yaw, ux * 19.0, uy * 19.0)
        tang = math.degrees(math.atan2(uy, ux)) + 90.0
        B_.obox("chair_back", M[fabric], bx, by, z + 90.0, yaw + tang, 38.0, 5.0, 20.0)
    if umbrella:
        B_.cyl("umb_pole", M["steel"], wx, wy, z + 0.0, z + 250.0, 3.0)
        B_.cone("umb_canopy", M[fabric], wx, wy, z + 250.0, 130.0, 45.0)
        B_.cyl("umb_tip", M["steel"], wx, wy, z + 268.0, z + 282.0, 1.5)
        B_.sph("umb_finial", M["steel"], wx, wy, z + 284.0, 4.0, 4.0, 4.0)


def sofa_set(B_, cx, cy, z, yaw, lx, ly, fabric):
    """A lounge group: two sofas facing over a low table on a rug, with a lantern."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B_.obox("rug", M["deck_edge"], wx, wy, z + 0.6, yaw, 340.0, 240.0, 1.0, shadow=False)
    for s in (-1.0, 1.0):
        sx, sy = loc_xy(wx, wy, yaw, 0.0, s * 75.0)
        B_.obox("sofa_base", M[fabric], sx, sy, z + 22.0, yaw, 220.0, 70.0, 44.0)
        # backrest seated on the base's outer rear edge (it hung off the base before), arms on the
        # base top at both ends, and soft ellipsoid seat cushions instead of sharp white blocks
        ox, oy = loc_xy(sx, sy, yaw, 0.0, s * 26.0)
        B_.obox("sofa_back", M[fabric], ox, oy, z + 64.0, yaw, 220.0, 18.0, 40.0)
        for px in (-70.0, 70.0):
            px_, py_ = loc_xy(sx, sy, yaw, px, -s * 10.0)
            B_.sph("sofa_cushion", M["white"], px_, py_, z + 50.0, 30.0, 20.0, 7.0, yaw=yaw)
        for px in (-101.0, 101.0):
            ax_, ay_ = loc_xy(sx, sy, yaw, px, 0.0)
            B_.obox("sofa_arm", M[fabric], ax_, ay_, z + 60.0, yaw, 18.0, 70.0, 32.0)
    B_.obox("lounge_table", M["black"], wx, wy, z + 16.0, yaw, 110.0, 60.0, 32.0)
    B_.obox("lounge_table_top", M["white"], wx, wy, z + 33.5, yaw, 116.0, 66.0, 3.0)
    lx_, ly_ = loc_xy(wx, wy, yaw, 190.0, 90.0)
    B_.cyl("lantern_post", M["black"], lx_, ly_, z + 0.0, z + 170.0, 3.0)
    B_.sph("lantern_glow", M["lamp"], lx_, ly_, z + 178.0, 12.0, 12.0, 14.0, shadow=False)


def dj_booth(B_, cx, cy, z, yaw, lx, ly, neon):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B_.obox("dj_desk", M["black"], wx, wy, z + 47.0, yaw, 220.0, 80.0, 94.0)
    B_.obox("dj_top", M["steel"], wx, wy, z + 95.5, yaw, 230.0, 90.0, 3.0)
    # turntables and a mixer on the desk top (top face z + 97)
    for px_ in (-55.0, 55.0):
        tx, ty = loc_xy(wx, wy, yaw, px_, 0.0)
        B_.cyl("dj_platter", M["black"], tx, ty, z + 97.0, z + 99.5, 15.0)
        B_.cyl("dj_label", M["white"], tx, ty, z + 99.5, z + 100.5, 6.0)
    B_.obox("dj_mixer", M["steel"], wx, wy, z + 99.0, yaw, 36.0, 18.0, 4.0)
    # screen in a black frame, held by two posts behind it standing on the desk (the posts used to
    # stand clear of the screen at its sides and touched nothing)
    fx, fy = loc_xy(wx, wy, yaw, 0.0, -3.0)
    B_.obox("dj_screen_frame", M["black"], fx, fy, z + 133.0, yaw, 188.0, 2.0, 42.0)
    B_.obox("dj_screen", M[neon], wx, wy, z + 133.0, yaw, 180.0, 4.0, 34.0, shadow=False)
    for s in (-1.0, 1.0):
        px, py = loc_xy(wx, wy, yaw, s * 80.0, -5.0)
        B_.obox("dj_post", M["black"], px, py, z + 118.0, yaw, 6.0, 6.0, 48.0)
    for s in (-1.0, 1.0):
        px, py = loc_xy(wx, wy, yaw, -140.0, s * 60.0)
        B_.obox("dj_speaker", M["black"], px, py, z + 75.0, yaw, 60.0, 60.0, 150.0)
        # woofer and tweeter domes on the speaker's front face (+ly); centred on the box before,
        # the cone sphere sat wholly inside it and never showed
        dx_, dy_ = loc_xy(px, py, yaw, 0.0, 24.0)
        B_.sph("dj_cone", M["deck_edge"], dx_, dy_, z + 82.0, 17.0, 17.0, 17.0, shadow=False)
        tx, ty = loc_xy(px, py, yaw, 0.0, 28.0)
        B_.sph("dj_tweeter", M["steel"], tx, ty, z + 128.0, 6.0, 6.0, 6.0, shadow=False)


def pergola(B_, cx, cy, z, yaw, w, d, neon):
    """Black-steel posts and beams over the deck, with a sagging string-light grid."""
    hw, hd = w / 2.0 - 60.0, d / 2.0 - 60.0
    for sx in (-hw, hw):
        for sy in (-hd, hd):
            wx, wy = loc_xy(cx, cy, yaw, sx, sy)
            B_.obox("perg_post", M["black"], wx, wy, z + 132.0, yaw, 12.0, 12.0, 264.0)
    # longitudinal beams under the rafters, so the middle rafters land on a beam at each end
    for sy in (-hd, hd):
        wx, wy = loc_xy(cx, cy, yaw, 0.0, sy)
        B_.obox("perg_side_beam", M["black"], wx, wy, z + 257.0, yaw, 2 * hw + 24.0, 14.0, 14.0)
    for k in range(5):
        lx = -hw + 2 * hw * k / 4.0
        wx, wy = loc_xy(cx, cy, yaw, lx, 0.0)
        B_.obox("perg_beam", M["black"], wx, wy, z + 271.0, yaw, 14.0, 2 * hd + 24.0, 14.0)
    # string lights: sagging runs across under the rafters, bulbs hung just under the wire.
    # The wire is a cylinder between bulb tops (seg), so it follows the sag instead of stepping
    # horizontally through the air between bulb centres.
    for k in range(5):
        lx = -hw + 2 * hw * k / 4.0
        prev = None
        for s in range(9):
            t = s / 8.0
            ly = -hd + 16.0 + 2.0 * (hd - 16.0) * t   # ends hang under the rafters, clear of the side beams
            sag = 26.0 * math.sin(math.pi * t)
            wx, wy = loc_xy(cx, cy, yaw, lx, ly)
            wz = z + 264.0 - sag
            B_.sph("bulb", M["bulb"], wx, wy, wz - 5.0, 5.0, 5.0, 5.0, shadow=False)
            if prev is not None:
                B_.seg("wire", M["wiremat"], prev, (wx, wy, wz), 0.6)
            prev = (wx, wy, wz)


def planter_palm(B_, cx, cy, z, yaw, lx, ly, palm=True):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B_.obox("planter", M["planter"], wx, wy, z + 22.0, yaw, 120.0, 120.0, 44.0)
    # rim frame (four strips) standing proud of the box, soil recessed inside it
    for rx, ry, slx, sly in ((0.0, 58.0, 128.0, 12.0), (0.0, -58.0, 128.0, 12.0),
                             (58.0, 0.0, 12.0, 104.0), (-58.0, 0.0, 12.0, 104.0)):
        ex, ey = loc_xy(wx, wy, yaw, rx, ry)
        B_.obox("planter_rim", M["planter"], ex, ey, z + 46.0, yaw, slx, sly, 4.0)
    B_.obox("planter_soil", M["soil"], wx, wy, z + 45.0, yaw, 104.0, 104.0, 3.0)
    # a small uplight in the deck on the planter side facing the place centre (a fixed corner
    # offset would land off the deck for the corner planters)
    toward = -72.0 if lx > 0.0 else 72.0
    ux, uy = loc_xy(wx, wy, yaw, toward, 0.0)
    B_.cyl("planter_uplight", M["steel"], ux, uy, z + 0.0, z + 3.0, 6.0)
    B_.cyl("planter_uplight_lens", M["lamp"], ux, uy, z + 3.0, z + 4.5, 4.0, shadow=False)
    # dwarf planting sized to a 1.2 m planter (a scale-0.9 palm is 4.2 m of crown through the
    # pergola beams); yaw varies by planter so the crowns do not all repeat the same turn
    vary = float(int(lx * 0.37 + ly * 0.73) % 360)
    if palm:
        B_.mesh("palm", PALM, wx, wy, z + 46.0, yaw=yaw + 20.0 + vary, s=0.45)
    elif SHRUB_OK:
        B_.mesh("shrub", SHRUB, wx, wy, z + 46.0, yaw=yaw + vary, s=1.05)


def firepit(B_, cx, cy, z, yaw, lx, ly):
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B_.cyl("fire_bowl", M["black"], wx, wy, z + 0.0, z + 42.0, 55.0)
    # steel rim disc whose top face rings the coal disc sitting on it (a rim disc under the coals
    # would read as a lid from above), then a cone flame instead of a solid ellipsoid egg
    B_.cyl("fire_rim", M["steel"], wx, wy, z + 42.0, z + 45.0, 58.0)
    B_.cyl("fire_coals", M["fire"], wx, wy, z + 45.0, z + 48.0, 44.0, shadow=False)
    B_.cone("flame", M["fire"], wx, wy, z + 69.0, 19.0, 42.0, shadow=False)
    # stone slab benches on steel legs, in the place's own frame so the ring turns with the deck
    for k in range(4):
        a = math.radians(45.0 + k * 90.0)
        bx, by = 110.0 * math.cos(a), 110.0 * math.sin(a)
        tx, ty = -math.sin(a), math.cos(a)
        sx, sy = loc_xy(wx, wy, yaw, bx, by)
        B_.obox("fire_bench", M["planter"], sx, sy, z + 33.0, yaw + math.degrees(a) + 90.0, 96.0, 42.0, 6.0)
        for s in (-1.0, 1.0):
            gx, gy = loc_xy(wx, wy, yaw, bx + tx * s * 32.0, by + ty * s * 32.0)
            B_.obox("fire_bench_leg", M["steel"], gx, gy, z + 15.0, yaw + math.degrees(a) + 90.0, 12.0, 32.0, 30.0)


def glass_screen(B_, cx, cy, z, yaw, w, lx, ly):
    """A glass wind screen with a steel cap and clamp posts, centred on the place's local (lx, ly)."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    B_.obox("screen", M["glass"], wx, wy, z + 53.0, yaw, w, 2.0, 106.0, shadow=False)
    B_.obox("screen_cap", M["steel"], wx, wy, z + 108.0, yaw, w, 6.0, 5.0)
    n = max(2, int(w // 350.0))
    for k in range(n + 1):
        px, py = loc_xy(wx, wy, yaw, -w / 2.0 + w * k / n, 0.0)
        B_.obox("screen_clamp", M["steel"], px, py, z + 53.0, yaw, 5.0, 5.0, 106.0)


def sign_panel(B_, cx, cy, z, yaw, lx, ly, neon):
    """A dark sign blade across the view on two posts, with a neon underline and a lit name each side.

    Returns the two TextRender spots (front and back), 6 cm off each blade face so the text never sits
    inside the blade."""
    wx, wy = loc_xy(cx, cy, yaw, lx, ly)
    for s in (-1.0, 1.0):
        px, py = loc_xy(wx, wy, yaw, 0.0, s * 130.0)
        B_.obox("sign_post", M["black"], px, py, z + 122.0, yaw, 10.0, 10.0, 244.0)
        B_.sph("sign_finial", M["steel"], px, py, z + 247.0, 5.0, 5.0, 5.0)
    B_.obox("sign_blade", M["black"], wx, wy, z + 200.0, yaw, 8.0, 420.0, 90.0)
    B_.obox("sign_neon", M[neon], wx, wy, z + 153.5, yaw, 10.0, 420.0, 3.0, shadow=False)
    fx, fy = loc_xy(wx, wy, yaw, 6.0, 0.0)
    kx, ky = loc_xy(wx, wy, yaw, -6.0, 0.0)
    return (fx, fy, z + 200.0, yaw), (kx, ky, z + 200.0, yaw + 180.0)


# ------------------------------------------------------------------ place assembly
def build_bar(name, text, neon, fabric, cx, cy, yaw, w, d, gz):
    """A canal-side bar on the promenade: deck, counter, back bar, seating, pergola, planting, fire pit."""
    hw, hd = w / 2.0, d / 2.0
    deck(B, cx, cy, gz, yaw, w, d, neon)
    bar_unit(B, *loc_xy(cx, cy, yaw, -w / 2.0 + 420.0, 0.0), gz + 8.0, yaw, neon, fabric)
    sofa_set(B, cx, cy, gz + 8.0, yaw, 80.0, -80.0, fabric)   # clear of the counter's east end
    table_set(B, cx, cy, gz + 8.0, yaw, -100.0, 170.0, fabric, umbrella=False)
    table_set(B, cx, cy, gz + 8.0, yaw, 550.0, 100.0, fabric, umbrella=True)
    firepit(B, cx, cy, gz + 8.0, yaw, 550.0, -170.0)
    # pergola over the bar and lounge half only, so the umbrella stands clear of its beams and lights
    px, py = loc_xy(cx, cy, yaw, -250.0, 0.0)
    pergola(B, px, py, gz + 8.0, yaw, 1200.0, d - 60.0, neon)
    # west planters moved east clear of the pergola corner posts (they stood on them) and, on the
    # back-bar side, south clear of the back bar; east planters moved east clear of the fire benches
    planter_palm(B, cx, cy, gz + 8.0, yaw, -hw + 240.0, -hd + 70.0, palm=True)
    planter_palm(B, cx, cy, gz + 8.0, yaw, -hw + 240.0, hd - 90.0, palm=False)
    planter_palm(B, cx, cy, gz + 8.0, yaw, hw - 140.0, hd - 90.0, palm=True)
    planter_palm(B, cx, cy, gz + 8.0, yaw, hw - 140.0, -hd + 90.0, palm=False)
    # glass wind screen on the canal side (local +y, the view side)
    glass_screen(B, cx, cy, gz + 8.0, yaw, w - 300.0, 0.0, hd - 20.0)
    tsize = min(55.0, 620.0 / len(text))
    for i, (tx, ty, tz, tyaw) in enumerate(sign_panel(B, cx, cy, gz + 8.0, yaw, hw - 60.0, 0.0, neon)):
        text_at(f"sign_{name}" + ("_r" if i else ""), text, tx, ty, tz, tyaw, tsize)
    point_light(f"{name}_bar", *loc_xy(cx, cy, yaw, -w / 2.0 + 420.0, 0.0), gz + 320.0, 60.0, 1500.0)
    point_light(f"{name}_lounge", *loc_xy(cx, cy, yaw, 400.0, 0.0), gz + 300.0, 45.0, 1300.0)
    count("places")
    log(f"place {name} '{text}' canal-side bar at ({cx:.0f},{cy:.0f},{gz:.0f}) yaw {yaw:.0f}")


def build_terrace(name, text, neon, fabric, cx, cy, yaw, w, d, gz):
    """A club terrace by the globe: DJ booth, lounge groups, bar tables, lanterns, planting."""
    hw, hd = w / 2.0, d / 2.0
    deck(B, cx, cy, gz, yaw, w, d, neon)
    dj_booth(B, cx, cy, gz + 8.0, yaw, -hw + 320.0, 0.0, neon)
    sofa_set(B, cx, cy, gz + 8.0, yaw, 100.0, -hd + 220.0, fabric)
    sofa_set(B, cx, cy, gz + 8.0, yaw, 100.0, hd - 220.0, fabric)
    table_set(B, cx, cy, gz + 8.0, yaw, 580.0, -120.0, fabric, umbrella=True)
    table_set(B, cx, cy, gz + 8.0, yaw, 580.0, 140.0, fabric, umbrella=True)
    firepit(B, cx, cy, gz + 8.0, yaw, 100.0, 0.0)
    pergola(B, cx, cy, gz + 8.0, yaw, 900.0, d - 100.0, neon)
    for lx, ly, plm in ((-hw + 90.0, -hd + 90.0, True), (-hw + 90.0, hd - 90.0, False),
                        (hw - 90.0, -hd + 90.0, True), (hw - 90.0, hd - 90.0, False)):
        planter_palm(B, cx, cy, gz + 8.0, yaw, lx, ly, palm=plm)
    tsize = min(55.0, 620.0 / len(text))
    for i, (tx, ty, tz, tyaw) in enumerate(sign_panel(B, cx, cy, gz + 8.0, yaw, hw - 40.0, 0.0, neon)):
        text_at(f"sign_{name}" + ("_r" if i else ""), text, tx, ty, tz, tyaw, tsize)
    point_light(f"{name}_dj", *loc_xy(cx, cy, yaw, -hw + 320.0, 0.0), gz + 340.0, 70.0, 1600.0,
                color=(255, 160, 220))
    point_light(f"{name}_lounge", *loc_xy(cx, cy, yaw, 300.0, 0.0), gz + 300.0, 45.0, 1400.0)
    count("places")
    log(f"place {name} '{text}' club terrace at ({cx:.0f},{cy:.0f},{gz:.0f}) yaw {yaw:.0f}")


def build_roof(name, text, neon, fabric, cx, cy, yaw, gz):
    """A rooftop lounge on a traced bxet_ roof: sofas, a bar, pergola, planters, glass rail, sign."""
    w, d = 1600.0, 1200.0
    hw, hd = w / 2.0, d / 2.0
    # the same planked deck as the ground places (its neon toe strip was previously a lit line
    # across the middle of the lounge, under the furniture)
    deck(B, cx, cy, gz, yaw, w, d, neon)
    bar_unit(B, *loc_xy(cx, cy, yaw, -w / 2.0 + 420.0, 0.0), gz + 8.0, yaw, neon, fabric)
    sofa_set(B, cx, cy, gz + 8.0, yaw, 300.0, -150.0, fabric)
    sofa_set(B, cx, cy, gz + 8.0, yaw, 300.0, 200.0, fabric)
    firepit(B, cx, cy, gz + 8.0, yaw, 620.0, 0.0)
    pergola(B, cx, cy, gz + 8.0, yaw, 1000.0, d - 100.0, neon)
    planter_palm(B, cx, cy, gz + 8.0, yaw, -hw + 90.0, -hd + 90.0, palm=True)
    planter_palm(B, cx, cy, gz + 8.0, yaw, -hw + 90.0, hd - 90.0, palm=False)
    planter_palm(B, cx, cy, gz + 8.0, yaw, hw - 90.0, hd - 90.0, palm=True)
    planter_palm(B, cx, cy, gz + 8.0, yaw, hw - 90.0, -hd + 90.0, palm=False)   # the missing 4th corner
    # glass rail round the lounge's own edge: corner posts, a mid rail and the cap
    for px_ in (-hw + 10.0, hw - 10.0):
        for py_ in (-hd + 10.0, hd - 10.0):
            wx, wy = loc_xy(cx, cy, yaw, px_, py_)
            B.obox("roof_rail_post", M["steel"], wx, wy, gz + 53.0, yaw, 5.0, 5.0, 106.0)
    for lx, ly, along in ((0.0, hd - 10.0, w), (0.0, -hd + 10.0, w), (hw - 10.0, 0.0, d), (-hw + 10.0, 0.0, d)):
        wx, wy = loc_xy(cx, cy, yaw, lx, ly)
        ryaw = yaw if along == w else yaw + 90.0
        B.obox("roof_rail", M["glass"], wx, wy, gz + 53.0, ryaw, along, 2.0, 106.0, shadow=False)
        B.obox("roof_rail_mid", M["steel"], wx, wy, gz + 56.0, ryaw, along, 3.0, 3.0)
        B.obox("roof_rail_cap", M["steel"], wx, wy, gz + 108.0, ryaw, along, 6.0, 5.0)
    for i, (tx, ty, tz, tyaw) in enumerate(sign_panel(B, cx, cy, gz + 8.0, yaw, hw - 40.0, 0.0, neon)):
        text_at(f"sign_{name}" + ("_r" if i else ""), text, tx, ty, tz, tyaw, min(55.0, 620.0 / len(text)))
    point_light(f"{name}_bar", *loc_xy(cx, cy, yaw, -w / 2.0 + 420.0, 0.0), gz + 320.0, 60.0, 1500.0)
    point_light(f"{name}_lounge", *loc_xy(cx, cy, yaw, 300.0, 0.0), gz + 300.0, 45.0, 1300.0)
    count("places")
    log(f"place {name} '{text}' rooftop lounge at ({cx:.0f},{cy:.0f},{gz:.0f}) yaw {yaw:.0f}")


# ------------------------------------------------------------------ rooftop scan
def roof_at(clear, x, y, ignore):
    """(top z, actor label) under x, y, looking past HLOD stand-ins and hidden actors."""
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                    unreal.Vector(x, y, -20000.0),
                                                    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                    True, ignore, unreal.DrawDebugTrace.NONE, True)
        h = CC.hit_of(r)
        if h is None:
            return None, ""
        t = h.to_tuple()
        if not t[0]:
            return None, ""
        actor = t[9] if len(t) > 9 and isinstance(t[9], unreal.Actor) else next(
            (v for v in t if isinstance(v, unreal.Actor)), None)
        if actor is not None and ("HLOD" in actor.get_actor_label()
                                  or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def find_roofs(clear, blocks, lot_z):
    """Flat bxet_ roofs at least 14 m over the lot: lattice trace, 6 of 8 neighbours level, and the
    1600 x 1200 lounge footprint's four inset corners traced level at pick time."""
    cands = []
    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for b in blocks:
        if b["name"] not in ("SW", "SE", "NW"):
            continue
        x = b["x0"] + 2000.0
        while x < b["x1"] - 2000.0:
            y = b["y0"] + 2000.0
            while y < b["y1"] - 2000.0:
                z, who = roof_at(clear, x, y, list(ignore))
                if z is not None and z >= lot_z + 1400.0 and who.startswith("bxet_"):
                    good = 0
                    for k in range(8):
                        a = math.radians(k * 45.0)
                        zn, w2 = roof_at(clear, x + 320.0 * math.cos(a), y + 320.0 * math.sin(a), list(ignore))
                        if zn is not None and abs(zn - z) <= 60.0 and w2.startswith("bxet_"):
                            good += 1
                    if good >= 6:
                        cands.append((z, x, y))
                y += 1000.0
            x += 1000.0
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log(f"roof candidates: {len(cands)} flat bxet_ points at least 14 m over the lot")
    picks = []
    for (z, x, y) in cands:
        if len(picks) >= 2:
            break
        if any(math.hypot(x - px, y - py) < 8000.0 for _, px, py in picks):
            continue
        # the lounge footprint is 1600 x 1200 turned to face the district centre (builders face
        # local +y, so yaw = view - 90); trace its four inset corners level before trusting it
        yaw_c = math.degrees(math.atan2(1000.0 - y, 32000.0 - x)) - 90.0
        corners_ok = True
        for ox, oy in ((-650.0, -450.0), (650.0, -450.0), (-650.0, 450.0), (650.0, 450.0)):
            wx, wy = loc_xy(x, y, yaw_c, ox, oy)
            zn, w2 = roof_at(clear, wx, wy, list(ignore))
            if zn is None or abs(zn - z) > 60.0 or not w2.startswith("bxet_"):
                corners_ok = False
                break
        if not corners_ok:
            continue
        bx0, bx1, by0, by1 = world_bbox(x, y, yaw_c, 1600.0, 1200.0)
        if clear.is_clear(bx0, bx1, by0, by1, z + 1.0, z + 500.0,
                           margin=400.0, what=f"rooftop lounge at ({x:.0f},{y:.0f},{z:.0f})"):
            picks.append((z, x, y))
    return picks


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    data = load_blocks()
    lot_z = -3720.0
    try:
        lot_z = float(data["levels"]["lot_top"])
    except (KeyError, TypeError, ValueError):
        pass
    gx, gy = globe_plaza(data["blocks"])
    log(f"globe plaza circle at ({gx:.0f},{gy:.0f}) r {GLOBE_R:.0f}: terraces keep 100 cm clear of it")

    clear = CC.Clearance(own_prefix=P, allow_water=True, log=log)
    load_materials()

    if unreal.EditorAssetLibrary.does_asset_exist(PALM):
        log(f"palm mesh ok: {PALM}")
    else:
        raise RuntimeError(f"missing palm mesh (should be on main): {PALM}")
    global SHRUB_OK
    SHRUB_OK = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    if not SHRUB_OK:
        log(f"  note: {SHRUB} missing: shrubs skipped")
    if unreal.load_asset(CONE) is None:
        raise RuntimeError("missing engine cone mesh (/Engine/BasicShapes/Cone)")

    # ground sites: keep out of the canal corridor (|y| under 1000), keep terraces clear of the
    # globe plaza circle, then check the whole rotated footprint first, build and claim it
    for (name, text, neon, fabric, kind, cx, cy, yaw, w, d) in SITES:
        bx0, bx1, by0, by1 = world_bbox(cx, cy, yaw, w, d)
        if kind == "bar" and by0 < 1000.0 and by1 > -1000.0:
            log(f"skip {name}: footprint would enter the canal corridor")
            continue
        if kind == "terrace" and rect_hits_circle(bx0, bx1, by0, by1, gx, gy, GLOBE_R + 100.0):
            log(f"skip {name}: footprint overlaps the globe plaza circle")
            continue
        gz = clear.ground(cx, cy)
        if gz is None:
            log(f"skip {name}: no ground at ({cx:.0f},{cy:.0f})")
            continue
        if not clear.is_clear(bx0, bx1, by0, by1, gz + 1.0, gz + 500.0,
                               what=f"{name} {kind} at ({cx:.0f},{cy:.0f},{gz:.0f})"):
            continue
        if kind == "bar":
            build_bar(name, text, neon, fabric, cx, cy, yaw, w, d, gz)
        else:
            build_terrace(name, text, neon, fabric, cx, cy, yaw, w, d, gz)
        clear.claim(bx0, bx1, by0, by1, gz + 1.0, gz + 500.0)

    # rooftop lounges on traced bxet_ roofs
    try:
        roofs = find_roofs(clear, data["blocks"], lot_z)
    except Exception as e:  # noqa: BLE001
        log(f"roof scan failed ({e}): no rooftop lounges")
        roofs = []
    roofs.sort(key=lambda c: c[1])   # west roof first, so the labels match the places
    roof_names = [("roof_west", "SKYLINE TEAL", "teal", "fabric_a"),
                  ("roof_east", "PINK HORIZON", "pink", "fabric_b")]
    for (rz, rx, ry), (name, text, neon, fabric) in zip(roofs, roof_names):
        # builders face local +y, so yaw is the view direction (to the district centre) minus 90
        yaw = math.degrees(math.atan2(1000.0 - ry, 32000.0 - rx)) - 90.0
        build_roof(name, text, neon, fabric, rx, ry, yaw, rz)
        bx0, bx1, by0, by1 = world_bbox(rx, ry, yaw, 1600.0, 1200.0)
        clear.claim(bx0, bx1, by0, by1, rz + 1.0, rz + 500.0)
    if not roofs:
        log("no flat bxet_ roof with room: rooftop lounges skipped")

    B.flush()
    log("placed: " + (", ".join(f"{k} {v}" for k, v in sorted(CNT.items())) or "nothing"))
    log(f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
